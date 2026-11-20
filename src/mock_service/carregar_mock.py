"""Gera o mock e carrega no schema `mock` do Neon da v2.

- Territorio e Censo sao copiados do schema `api` (o mock se ancora nas equipes reais do CNES).
- Atendimentos, pessoas e microareas sao SINTETICOS (params/ + cenario + semente).
- Idempotente: apaga e recarrega o schema `mock` numa unica transacao.

Uso (raiz do projeto):  python -m src.mock_service.carregar_mock --cenario base --seed 2026
"""
import argparse
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import create_engine, text

from params import modelo_aula09 as P
from src.core.config import database_url
from src.mock_service.cenarios import CENARIOS
from src.mock_service.gerador import gerar

# Referencia ILUSTRATIVA por distrito, herdada da v1. Nao e estatistica oficial.
PCT_NEGRA_SIMULADO = {"01": 0.42, "02": 0.55, "03": 0.58, "04": 0.68,
                      "05": 0.71, "06": 0.50, "07": 0.63, "08": 0.74}
APAGAR_ANTES = ["atendimento", "pessoa_deficiencia", "pessoa", "microarea", "ref_populacao_negra_distrito",
                "equipe_saude", "unidade_saude", "distrito_sanitario", "censo_raca_cor", "censo_deficiencia"]
COPIAR_DA_API = ["distrito_sanitario", "unidade_saude", "equipe_saude", "censo_raca_cor", "censo_deficiencia"]


def _nulos(df: pd.DataFrame) -> pd.DataFrame:
    """pandas NA -> None (o driver nao adapta pd.NA)."""
    return df.astype(object).where(df.notna(), None)


def _mapa(con, tabela: str, coluna_id: str) -> dict[str, int]:
    return {r[0]: r[1] for r in con.execute(text(f"SELECT descricao, {coluna_id} FROM mock.{tabela}"))}


def _inserir(con, df: pd.DataFrame, tabela: str) -> None:
    df.to_sql(tabela, con, schema="mock", if_exists="append", index=False, method="multi", chunksize=4000)
    print(f"  mock.{tabela}: {len(df)} linhas")


def carregar(cenario: str = "base", seed: int = 2026) -> None:
    engine = create_engine(database_url())
    with engine.begin() as con:
        n_api = con.execute(text("SELECT count(*) FROM api.equipe_saude")).scalar()
        if not n_api:
            raise RuntimeError("Schema api vazio. Rode antes: python -m src.etl.carregar_api")
        equipes = pd.read_sql(text(
            "SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM api.v_equipes "
            "WHERE tipo_equipe = 'ESF - EQUIPE DE SAUDE DA FAMILIA' AND data_desativacao IS NULL "
            "AND distrito_sanitario_codigo IS NOT NULL"), con)
        res = gerar(equipes, cenario, seed)
        a = res.atendimentos
        print(f"Gerados {len(a)} atendimentos sinteticos ({len(equipes)} equipes, cenario={cenario}, seed={seed})")

        # carga em massa nao e auditada (a auditoria cobre as alteracoes posteriores)
        for trg, tab in (("trg_auditar_pessoa", "pessoa"), ("trg_auditar_atendimento", "atendimento")):
            con.exec_driver_sql(f"ALTER TABLE mock.{tab} DISABLE TRIGGER {trg}")
        for t in APAGAR_ANTES:
            con.exec_driver_sql(f"DELETE FROM mock.{t}")
        for t in COPIAR_DA_API:
            con.exec_driver_sql(f"INSERT INTO mock.{t} SELECT * FROM api.{t}")
        _inserir(con, pd.DataFrame([{"distrito_sanitario_codigo": d, "pct_esperado": v, "fonte_referencia": "SIMULADO"}
                                    for d, v in PCT_NEGRA_SIMULADO.items()]), "ref_populacao_negra_distrito")

        # microareas
        micro = res.microareas.rename(columns={"codigo_equipe": "id_equipe"})
        _inserir(con, micro, "microarea")
        mapa_micro = {(r[1], r[2]): r[0] for r in con.execute(text("SELECT id_microarea, id_equipe, codigo FROM mock.microarea"))}

        raca = _mapa(con, "raca_cor", "id_raca_cor")
        ori = _mapa(con, "orientacao_sexual", "id_orientacao_sexual")
        gen = _mapa(con, "identidade_genero", "id_identidade_genero")
        deff = _mapa(con, "deficiencia", "id_deficiencia")
        tipo = _mapa(con, "tipo_atendimento", "id_tipo_atendimento")
        prof = _mapa(con, "tipo_profissional", "id_tipo_profissional")

        data = a["data_hora_atendimento"].dt.normalize()
        nasc = pd.Series(pd.NaT, index=a.index, dtype="datetime64[ns]")
        for k in a["idade"].unique():                       # idade em anos exatos no calendario
            m = a["idade"] == k
            nasc[m] = data[m] - pd.DateOffset(years=int(k)) - pd.to_timedelta(a.loc[m, "_rnd_nascimento"], unit="D")
        pessoa = pd.DataFrame({
            "id_pessoa": a["id_atendimento"],
            "id_raca_cor": a["raca_cor"].map(raca),
            "deseja_informar_orientacao_sexual": a["deseja_informar_orientacao_sexual"],
            "id_orientacao_sexual": a["orientacao_sexual"].map(ori),
            "deseja_informar_identidade_genero": a["deseja_informar_identidade_genero"],
            "id_identidade_genero": a["identidade_genero"].map(gen),
            "id_microarea": [mapa_micro[(e, m)] for e, m in zip(a["codigo_equipe"], a["codigo_microarea"])],
            "id_equipe": a["codigo_equipe"],
            "data_coleta": data.dt.date,
            "tem_deficiencia": a["tem_deficiencia"],
            "nome_social": a["nome_social"],
            "data_nascimento": nasc.dt.date,
        })
        _inserir(con, _nulos(pessoa), "pessoa")

        d = a[a["deficiencia_ficha"].notna()]
        _inserir(con, pd.DataFrame({"id_pessoa": d["id_atendimento"],
                                    "id_deficiencia": d["deficiencia_ficha"].map(deff)}).drop_duplicates(),
                 "pessoa_deficiencia")
        _inserir(con, pd.DataFrame({
            "id_atendimento": a["id_atendimento"], "id_pessoa": a["id_atendimento"], "id_equipe": a["codigo_equipe"],
            "id_tipo_atendimento": a["tipo_atendimento"].map(tipo), "id_tipo_profissional": a["profissional_tipo"].map(prof),
            "turno_atendimento": a["turno_atendimento"], "data_hora_atendimento": a["data_hora_atendimento"],
            "idade_no_atendimento": a["idade"],
        }), "atendimento")

        # o trigger da regra etaria nao pode ter alterado nada: contagens do banco = contagens geradas
        no_banco = con.execute(text("SELECT count(id_orientacao_sexual), count(id_identidade_genero), count(nome_social) FROM mock.pessoa")).one()
        esperado = (int(a["orientacao_sexual"].notna().sum()), int(a["identidade_genero"].notna().sum()), int(a["nome_social"].notna().sum()))
        if tuple(no_banco) != esperado:
            raise RuntimeError(f"Trigger de idade alterou dados na carga: banco={tuple(no_banco)} gerado={esperado}")
        for trg, tab in (("trg_auditar_pessoa", "pessoa"), ("trg_auditar_atendimento", "atendimento")):
            con.exec_driver_sql(f"ALTER TABLE mock.{tab} ENABLE TRIGGER {trg}")

        for seq, tab, col in (("pessoa_id_pessoa_seq", "pessoa", "id_pessoa"),
                              ("atendimento_id_atendimento_seq", "atendimento", "id_atendimento")):
            con.exec_driver_sql(f"SELECT setval('mock.{seq}', (SELECT max({col}) FROM mock.{tab}))")

        con.execute(text(
            "UPDATE app.fonte_metadados SET extraido_em = :t, referencia = :r, versao_parametros = :v, "
            "cenario = :c, semente = :s, atualizado_em = now() WHERE fonte = 'mock'"),
            {"t": datetime.now(timezone.utc), "r": "SINTETICO sobre equipes CNES; " + (
                con.execute(text("SELECT referencia FROM app.fonte_metadados WHERE fonte='api'")).scalar() or ""),
             "v": P.VERSAO_PARAMETROS, "c": cenario, "s": seed})
    print("schema mock carregado")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cenario", default="base", choices=list(CENARIOS))
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    carregar(args.cenario, args.seed)
