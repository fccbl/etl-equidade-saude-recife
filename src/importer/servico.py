"""Servico de importacao do PEC: receber -> validar -> (staging) -> publicar | descartar | reverter.

Garantias:
  * so admin ativo (app.usuario_papel) executa qualquer operacao;
  * o mesmo arquivo (SHA-256) nunca entra duas vezes;
  * a publicacao e UMA transacao, protegida por trava no banco (pg_try_advisory_xact_lock):
    entre varias sessoes/processos, apenas uma publica por vez; as demais recebem
    ImportacaoEmAndamento. Ultima barreira: indice unico em id_externo;
  * o app le somente lotes ATIVOS (ver v_atendimentos); reverter = desativar o lote;
  * o staging guarda a linha crua so ate publicar/descartar (dado sensivel nao fica duplicado).
"""
import hashlib
import json

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.exc import IntegrityError

from src.core.papeis import ADMIN, SUPER_ADMIN
from src.importer import contrato as C
from src.importer import validador as V

CHAVE_TRAVA_PUBLICACAO = 7_654_321
MAX_PROBLEMAS_GUARDADOS = 200


class ErroImportacao(Exception):
    pass


class PermissaoNegada(ErroImportacao):
    pass


class ImportacaoEmAndamento(ErroImportacao):
    pass


class LoteInvalido(ErroImportacao):
    pass


# ---------------------------------------------------------------------------
# Auxiliares
# ---------------------------------------------------------------------------
def exigir_admin(con: Connection, email: str) -> None:
    papel = con.execute(text("SELECT papel, ativo FROM app.usuario_papel WHERE lower(email) = lower(:e)"),
                        {"e": email}).first()
    if not papel or not papel.ativo or papel.papel not in (ADMIN, SUPER_ADMIN):
        raise PermissaoNegada("Somente administradores ativos podem importar dados.")


def _nulos(df: pd.DataFrame) -> pd.DataFrame:
    return df.astype(object).where(df.notna(), None)


def _dominios(con: Connection) -> V.Dominios:
    col = lambda tabela: {r[0] for r in con.execute(text(f"SELECT descricao FROM {tabela}"))}
    return V.Dominios(
        raca_cor=col("raca_cor"), identidade_genero=col("identidade_genero"),
        orientacao_sexual=col("orientacao_sexual"), deficiencia=col("deficiencia"),
        tipo_atendimento=col("tipo_atendimento"), tipo_profissional=col("tipo_profissional"),
        equipes={r[0] for r in con.execute(text("SELECT codigo_equipe FROM equipe_saude"))},
        ids_atendimento_publicados={r[0] for r in con.execute(text(
            "SELECT id_externo FROM atendimento WHERE id_externo IS NOT NULL"))},
    )


def sincronizar_territorio(engine: Engine) -> None:
    """Copia do schema api o territorio que ainda nao existe no pec (idempotente, nunca apaga)."""
    with engine.begin() as con:
        for t in ("distrito_sanitario", "unidade_saude", "equipe_saude"):
            con.exec_driver_sql(f"INSERT INTO pec.{t} SELECT * FROM api.{t} ON CONFLICT DO NOTHING")


def _guardar_problemas(rel: V.Relatorio) -> dict:
    return {"total_erros": len(rel.erros), "total_avisos": len(rel.avisos),
            "erros": [p.como_dict() for p in rel.erros[:MAX_PROBLEMAS_GUARDADOS]],
            "avisos": [p.como_dict() for p in rel.avisos[:MAX_PROBLEMAS_GUARDADOS]]}


def _fechar_lote(con: Connection, id_lote: int, status: str, problemas: dict, total: int | None) -> None:
    con.execute(text("UPDATE app.import_lote SET status = :s, erros = CAST(:e AS jsonb), total_linhas = :t, "
                     "total_avisos = :a WHERE id_lote = :i"),
                {"s": status, "e": json.dumps(problemas), "t": total, "a": problemas.get("total_avisos", 0), "i": id_lote})
    con.execute(text("DELETE FROM app.import_staging WHERE id_lote = :i"), {"i": id_lote})


# ---------------------------------------------------------------------------
# 1) Receber: registra, valida e (se valido) guarda no staging
# ---------------------------------------------------------------------------
def receber_arquivo(engine: Engine, conteudo: bytes, nome_arquivo: str, usuario: str) -> dict:
    with engine.begin() as con:
        exigir_admin(con, usuario)
        hash_arquivo = hashlib.sha256(conteudo).hexdigest()
        novo = con.execute(text(
            "INSERT INTO app.import_lote (hash_arquivo, nome_arquivo, usuario_email) VALUES (:h, :n, :u) "
            "ON CONFLICT (hash_arquivo) DO NOTHING RETURNING id_lote"),
            {"h": hash_arquivo, "n": nome_arquivo, "u": usuario}).scalar()
        if novo is None:
            existente = con.execute(text("SELECT id_lote, status FROM app.import_lote WHERE hash_arquivo = :h"),
                                    {"h": hash_arquivo}).one()
            return {"id_lote": existente.id_lote, "status": existente.status, "duplicado": True, "ok": False,
                    "mensagem": f"Arquivo ja recebido (lote {existente.id_lote}, status {existente.status})."}
        id_lote = int(novo)

    sincronizar_territorio(engine)
    df, problemas_leitura = V.ler_csv(conteudo)
    with engine.begin() as con:
        if df is None:
            rel = V.Relatorio(erros=problemas_leitura)
            _fechar_lote(con, id_lote, "rejeitado", _guardar_problemas(rel), None)
            return {"id_lote": id_lote, "status": "rejeitado", "duplicado": False, "ok": False,
                    "total_erros": len(rel.erros), "erros": [p.como_dict() for p in rel.erros][:20]}
        rel, _ = V.validar(df, _dominios(con))
        problemas = _guardar_problemas(rel)
        if not rel.ok:
            _fechar_lote(con, id_lote, "rejeitado", problemas, len(df))
            return {"id_lote": id_lote, "status": "rejeitado", "duplicado": False, "ok": False,
                    "total_erros": problemas["total_erros"], "total_avisos": problemas["total_avisos"],
                    "erros": problemas["erros"][:20]}
        linhas = [{"i": id_lote, "l": int(l), "d": json.dumps(dict(r), ensure_ascii=False)}
                  for l, r in df.iterrows()]
        for ini in range(0, len(linhas), 5000):
            con.execute(text("INSERT INTO app.import_staging (id_lote, linha, dados) VALUES (:i, :l, CAST(:d AS jsonb))"),
                        linhas[ini:ini + 5000])
        con.execute(text("UPDATE app.import_lote SET status = 'validado', total_linhas = :t, total_avisos = :a, "
                         "erros = CAST(:e AS jsonb) WHERE id_lote = :i"),
                    {"t": len(df), "a": problemas["total_avisos"], "e": json.dumps(problemas), "i": id_lote})
    return {"id_lote": id_lote, "status": "validado", "duplicado": False, "ok": True, "total_linhas": len(df),
            "total_avisos": problemas["total_avisos"], "avisos": problemas["avisos"][:20]}


# ---------------------------------------------------------------------------
# 2) Publicar: uma transacao, uma trava
# ---------------------------------------------------------------------------
def _idade_em_anos(dh: pd.Series, nasc: pd.Series) -> pd.Series:
    n = pd.to_datetime(nasc)
    antes = (dh.dt.month < n.dt.month) | ((dh.dt.month == n.dt.month) & (dh.dt.day < n.dt.day))
    return (dh.dt.year - n.dt.year - antes.astype(int)).astype(int)


def _ids(con: Connection, sequencia: str, n: int) -> list[int]:
    if n == 0:
        return []
    return [r[0] for r in con.execute(text(f"SELECT nextval('{sequencia}') FROM generate_series(1, :n)"), {"n": n})]


def _gravar(con: Connection, df: pd.DataFrame, tabela: str) -> None:
    if len(df):
        _nulos(df).to_sql(tabela, con, schema="pec", if_exists="append", index=False, method="multi", chunksize=4000)


def _publicar_dados(con: Connection, id_lote: int, df: pd.DataFrame) -> None:
    mapa = lambda tabela, col: {r[0]: r[1] for r in con.execute(text(f"SELECT descricao, {col} FROM {tabela}"))}
    raca, ori = mapa("raca_cor", "id_raca_cor"), mapa("orientacao_sexual", "id_orientacao_sexual")
    gen, deff = mapa("identidade_genero", "id_identidade_genero"), mapa("deficiencia", "id_deficiencia")
    tipo, prof = mapa("tipo_atendimento", "id_tipo_atendimento"), mapa("tipo_profissional", "id_tipo_profissional")

    # microareas citadas (cria as que faltam)
    pares = df.loc[df["codigo_microarea"] != "", ["codigo_equipe", "codigo_microarea"]].drop_duplicates()
    if len(pares):
        con.execute(text("INSERT INTO microarea (id_equipe, codigo) VALUES (:e, :c) ON CONFLICT DO NOTHING"),
                    [{"e": e, "c": c} for e, c in pares.itertuples(index=False)])
    micro = {(r[1], r[2]): r[0] for r in con.execute(text("SELECT id_microarea, id_equipe, codigo FROM microarea"))}

    # pessoas: ja existentes (id_externo conhecido) so ganham atendimento; as novas sao criadas
    df = df.sort_values("data_hora").copy()
    ext = df.loc[df["id_externo_pessoa"] != "", "id_externo_pessoa"].unique().tolist()
    existentes = {r[0]: r[1] for r in con.execute(
        text("SELECT id_externo, id_pessoa FROM pessoa WHERE id_externo = ANY(:l)"), {"l": ext})} if ext else {}
    df["_chave"] = [e if e else f"__linha_{i}" for i, e in zip(df.index, df["id_externo_pessoa"])]
    novas = df[~df["id_externo_pessoa"].isin(existentes)].drop_duplicates("_chave", keep="last")   # dado mais recente
    ids_novas = _ids(con, "pessoa_id_pessoa_seq", len(novas))
    id_por_chave = dict(zip(novas["_chave"], ids_novas))
    id_por_chave.update(existentes)

    def tem_def(lista):
        return None if not lista else (False if lista == ["Nenhuma"] else True)

    pessoas = pd.DataFrame({
        "id_pessoa": ids_novas,
        "id_externo": [e or None for e in novas["id_externo_pessoa"]],
        "id_raca_cor": novas["raca_cor"].map(raca),
        "deseja_informar_orientacao_sexual": novas["deseja_informar_orientacao_sexual"],
        "id_orientacao_sexual": novas["orientacao_sexual"].map(ori),
        "deseja_informar_identidade_genero": novas["deseja_informar_identidade_genero"],
        "id_identidade_genero": novas["identidade_genero"].map(gen),
        "id_microarea": [micro.get((e, m)) if m else None for e, m in zip(novas["codigo_equipe"], novas["codigo_microarea"])],
        "id_equipe": novas["codigo_equipe"].to_numpy(),
        "data_coleta": novas["data_hora"].dt.date.to_numpy(),
        "tem_deficiencia": [tem_def(l) for l in novas["deficiencia"]],
        "nome_social": [v or None for v in novas["nome_social"]],
        "data_nascimento": novas["nascimento"].to_numpy(),
        "id_lote": id_lote,
    })
    _gravar(con, pessoas, "pessoa")        # o trigger de idade < 10 age aqui

    pd_rows = [{"id_pessoa": pid, "id_deficiencia": deff[d]}
               for pid, lista in zip(ids_novas, novas["deficiencia"]) for d in lista if d != "Nenhuma"]
    _gravar(con, pd.DataFrame(pd_rows, columns=["id_pessoa", "id_deficiencia"]), "pessoa_deficiencia")

    ids_atend = _ids(con, "atendimento_id_atendimento_seq", len(df))
    atend = pd.DataFrame({
        "id_atendimento": ids_atend,
        "id_pessoa": [id_por_chave[c] for c in df["_chave"]],
        "id_equipe": df["codigo_equipe"].to_numpy(),
        "id_tipo_atendimento": df["tipo_atendimento"].map(tipo).to_numpy(),
        "id_tipo_profissional": df["profissional_tipo"].map(prof).to_numpy(),
        "turno_atendimento": [t or None for t in df["turno_atendimento"]],
        "data_hora_atendimento": df["data_hora"].to_numpy(),
        "idade_no_atendimento": _idade_em_anos(df["data_hora"], df["nascimento"]).to_numpy(),
        "id_lote": id_lote,
        "id_externo": df["id_externo_atendimento"].to_numpy(),
    })
    _gravar(con, atend, "atendimento")


def publicar_lote(engine: Engine, id_lote: int, usuario: str) -> dict:
    try:
        with engine.begin() as con:
            exigir_admin(con, usuario)
            if not con.execute(text("SELECT pg_try_advisory_xact_lock(:k)"), {"k": CHAVE_TRAVA_PUBLICACAO}).scalar():
                raise ImportacaoEmAndamento("Ha outra importacao em andamento. Tente novamente em instantes.")
            lote = con.execute(text("SELECT status FROM app.import_lote WHERE id_lote = :i FOR UPDATE"),
                               {"i": id_lote}).first()
            if lote is None or lote.status != "validado":
                raise LoteInvalido(f"O lote {id_lote} nao esta pronto para publicar (status: {lote.status if lote else 'inexistente'}).")
            linhas = con.execute(text("SELECT linha, dados FROM app.import_staging WHERE id_lote = :i ORDER BY linha"),
                                 {"i": id_lote}).all()
            bruto = pd.DataFrame([d for _, d in linhas], index=[l for l, _ in linhas], dtype=str)[C.COLUNAS]
            # revalida DENTRO da trava: outro lote pode ter publicado os mesmos atendimentos desde a validacao
            rel, df = V.validar(bruto, _dominios(con))
            if not rel.ok:
                raise LoteInvalido("Conflito detectado na publicacao: " + rel.erros[0].mensagem)
            _publicar_dados(con, id_lote, df)
            con.execute(text("UPDATE app.import_lote SET status = 'publicado', ativo = true, publicado_em = now(), "
                             "publicado_por = :u WHERE id_lote = :i"), {"u": usuario, "i": id_lote})
            con.execute(text("DELETE FROM app.import_staging WHERE id_lote = :i"), {"i": id_lote})
            return {"id_lote": id_lote, "status": "publicado", "atendimentos": len(df)}
    except LoteInvalido as ex:
        with engine.begin() as con:     # fora da transacao desfeita: registra o motivo
            st = con.execute(text("SELECT status FROM app.import_lote WHERE id_lote = :i"), {"i": id_lote}).scalar()
            if st == "validado":
                _fechar_lote(con, id_lote, "rejeitado", {"total_erros": 1, "total_avisos": 0,
                                                         "erros": [{"linha": None, "coluna": None, "codigo": "conflito", "mensagem": str(ex)}],
                                                         "avisos": []}, None)
        raise
    except IntegrityError as ex:
        raise LoteInvalido("Conflito de concorrencia na publicacao (registro ja existente). Nada foi gravado.") from ex


# ---------------------------------------------------------------------------
# 3) Descartar e reverter
# ---------------------------------------------------------------------------
def descartar_lote(engine: Engine, id_lote: int, usuario: str) -> None:
    with engine.begin() as con:
        exigir_admin(con, usuario)
        st = con.execute(text("SELECT status FROM app.import_lote WHERE id_lote = :i FOR UPDATE"), {"i": id_lote}).scalar()
        if st != "validado":
            raise LoteInvalido(f"So lotes validados podem ser descartados (status atual: {st}).")
        _fechar_lote(con, id_lote, "rejeitado", {"total_erros": 0, "total_avisos": 0, "erros": [], "avisos": [],
                                                  "motivo": f"descartado por {usuario}"}, None)


def reverter_lote(engine: Engine, id_lote: int, usuario: str) -> None:
    """Desativa o lote: o app deixa de enxergar os atendimentos. Nada e apagado (auditavel).
    As chaves externas do lote ganham o sufixo #rev<lote>, liberando o reenvio corrigido."""
    with engine.begin() as con:
        exigir_admin(con, usuario)
        if not con.execute(text("SELECT pg_try_advisory_xact_lock(:k)"), {"k": CHAVE_TRAVA_PUBLICACAO}).scalar():
            raise ImportacaoEmAndamento("Ha outra importacao em andamento. Tente novamente em instantes.")
        st = con.execute(text("SELECT status FROM app.import_lote WHERE id_lote = :i FOR UPDATE"), {"i": id_lote}).scalar()
        if st != "publicado":
            raise LoteInvalido(f"So lotes publicados podem ser revertidos (status atual: {st}).")
        con.execute(text("UPDATE app.import_lote SET status = 'revertido', ativo = false, revertido_em = now(), "
                         "revertido_por = :u WHERE id_lote = :i"), {"u": usuario, "i": id_lote})
        # libera as chaves externas para o reenvio corrigido, mantendo a rastreabilidade (nada e apagado)
        for tabela in ("atendimento", "pessoa"):
            con.execute(text(f"UPDATE {tabela} SET id_externo = id_externo || '#rev' || CAST(:i AS text) "
                             "WHERE id_lote = :i AND id_externo IS NOT NULL"), {"i": id_lote})


def listar_lotes(engine: Engine, limite: int = 50) -> list[dict]:
    with engine.connect() as con:
        return [dict(r) for r in con.execute(text(
            "SELECT id_lote, nome_arquivo, usuario_email, status, ativo, total_linhas, total_avisos, criado_em, "
            "publicado_em, revertido_em FROM app.import_lote ORDER BY id_lote DESC LIMIT :n"), {"n": limite}).mappings()]
