"""Testes de integracao do importador no schema `pec` do Neon da v2.

Tudo roda sob o papel de banco `v2_importador` (SET ROLE), provando que as permissoes
concedidas bastam e as fronteiras seguram. Os dados de teste sao marcados (usuarios
*.teste@exemplo.invalid, ids SINT-*) e REMOVIDOS ao final: nada de real e tocado.
"""
import os
import threading

import pandas as pd
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")

GERENTE, ANALISTA = "gerente.teste@exemplo.invalid", "analista.teste@exemplo.invalid"


@pytest.fixture(scope="module")
def eng():
    from src.core.datasource import obter_engine
    return {"dono": obter_engine("pec"), "imp": obter_engine("pec", "v2_importador"),
            "leitor": obter_engine("pec", "v2_leitura"), "api": obter_engine("api")}


def _limpar(dono):
    """Remove SOMENTE o que os testes criaram (lotes dos usuarios de teste e seus registros)."""
    with dono.begin() as c:
        lotes = [r[0] for r in c.execute(text(
            "SELECT id_lote FROM app.import_lote WHERE usuario_email LIKE '%.teste@exemplo.invalid'"))]
        if lotes:
            ids_p = [r[0] for r in c.execute(text("SELECT id_pessoa FROM pessoa WHERE id_lote = ANY(:l)"), {"l": lotes})]
            ids_a = [r[0] for r in c.execute(text("SELECT id_atendimento FROM atendimento WHERE id_lote = ANY(:l)"), {"l": lotes})]
            c.execute(text("DELETE FROM atendimento WHERE id_lote = ANY(:l)"), {"l": lotes})
            c.execute(text("DELETE FROM pessoa_deficiencia WHERE id_pessoa = ANY(:p)"), {"p": ids_p})
            c.execute(text("DELETE FROM pessoa WHERE id_lote = ANY(:l)"), {"l": lotes})
            c.execute(text("DELETE FROM log_auditoria WHERE (tabela = 'pessoa' AND id_registro = ANY(:p)) "
                           "OR (tabela = 'atendimento' AND id_registro = ANY(:a))"),
                      {"p": [str(i) for i in ids_p], "a": [str(i) for i in ids_a]})
            c.execute(text("DELETE FROM app.import_lote WHERE id_lote = ANY(:l)"), {"l": lotes})
        c.execute(text("DELETE FROM microarea m WHERE NOT EXISTS (SELECT 1 FROM pessoa p WHERE p.id_microarea = m.id_microarea)"))
        c.execute(text("DELETE FROM app.usuario_papel WHERE email LIKE '%.teste@exemplo.invalid'"))


@pytest.fixture()
def ambiente(eng):
    _limpar(eng["dono"])
    with eng["dono"].begin() as c:
        c.execute(text("INSERT INTO app.usuario_papel (email, papel) VALUES (:g, 'gerente'), (:a, 'analista')"),
                  {"g": GERENTE, "a": ANALISTA})
    yield eng
    _limpar(eng["dono"])


@pytest.fixture(scope="module")
def equipes(eng):
    with eng["api"].connect() as c:
        return pd.read_sql(text(
            "SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes "
            "WHERE tipo_equipe = 'ESF - EQUIPE DE SAUDE DA FAMILIA' AND data_desativacao IS NULL "
            "AND distrito_sanitario_codigo IS NOT NULL"), c)


def csv_sintetico(equipes, n=120, seed=1, prefixo="SINT"):
    from src.importer.amostra import gerar_csv_sintetico
    return gerar_csv_sintetico(equipes, n, seed, prefixo)


def n_visiveis(eng) -> int:
    with eng["leitor"].connect() as c:
        return c.execute(text("SELECT count(*) FROM v_atendimentos")).scalar()


def test_somente_gerente_importa(ambiente, equipes):
    from src.importer import servico as S
    dados = csv_sintetico(equipes)
    with pytest.raises(S.PermissaoNegada):
        S.receber_arquivo(ambiente["imp"], dados, "a.csv", ANALISTA)
    with pytest.raises(S.PermissaoNegada):
        S.receber_arquivo(ambiente["imp"], dados, "a.csv", "desconhecido.teste@exemplo.invalid")
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM app.import_lote WHERE hash_arquivo IS NOT NULL "
                              "AND usuario_email LIKE '%.teste@exemplo.invalid'")).scalar() == 0


def test_fluxo_completo_receber_publicar_ler_reverter(ambiente, equipes):
    from src.importer import servico as S
    antes = n_visiveis(ambiente)
    r = S.receber_arquivo(ambiente["imp"], csv_sintetico(equipes, 120), "lote1.csv", GERENTE)
    assert r["ok"] and r["status"] == "validado" and r["total_linhas"] == 120
    assert n_visiveis(ambiente) == antes                              # validado ainda nao aparece
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM app.import_staging WHERE id_lote = :i"), {"i": r["id_lote"]}).scalar() == 120

    p = S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)
    assert p["status"] == "publicado" and p["atendimentos"] == 120
    assert n_visiveis(ambiente) == antes + 120                        # so lote ativo e visivel
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM app.import_staging WHERE id_lote = :i"), {"i": r["id_lote"]}).scalar() == 0
        assert c.execute(text("SELECT count(*) FROM atendimento WHERE id_lote = :i AND id_externo LIKE 'SINT-A%'"),
                         {"i": r["id_lote"]}).scalar() == 120
        assert c.execute(text("SELECT count(*) FROM log_auditoria WHERE tabela = 'atendimento' AND operacao = 'INSERT' "
                              "AND id_registro IN (SELECT id_atendimento::text FROM atendimento WHERE id_lote = :i)"),
                         {"i": r["id_lote"]}).scalar() == 120        # auditoria funcionou mesmo para o importador

    S.reverter_lote(ambiente["imp"], r["id_lote"], GERENTE)
    assert n_visiveis(ambiente) == antes                              # reverter = desativar
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM atendimento WHERE id_lote = :i"), {"i": r["id_lote"]}).scalar() == 120   # nada apagado
        assert c.execute(text("SELECT status, ativo FROM app.import_lote WHERE id_lote = :i"), {"i": r["id_lote"]}).one() == ("revertido", False)


def test_mesmo_arquivo_nao_entra_duas_vezes(ambiente, equipes):
    from src.importer import servico as S
    dados = csv_sintetico(equipes, 30)
    a = S.receber_arquivo(ambiente["imp"], dados, "x.csv", GERENTE)
    b = S.receber_arquivo(ambiente["imp"], dados, "x-copia.csv", GERENTE)
    assert b["duplicado"] and b["id_lote"] == a["id_lote"] and not b["ok"]
    S.descartar_lote(ambiente["imp"], a["id_lote"], GERENTE)


def test_arquivo_invalido_e_rejeitado_sem_staging(ambiente, equipes):
    from src.importer import servico as S
    ruim = csv_sintetico(equipes, 10).replace(b"nome_social", b"nome_completo")
    r = S.receber_arquivo(ambiente["imp"], ruim, "ruim.csv", GERENTE)
    assert r["status"] == "rejeitado" and r["erros"][0]["codigo"] == "coluna_identificavel"
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM app.import_staging WHERE id_lote = :i"), {"i": r["id_lote"]}).scalar() == 0
        assert c.execute(text("SELECT erros -> 'erros' -> 0 ->> 'codigo' FROM app.import_lote WHERE id_lote = :i"),
                         {"i": r["id_lote"]}).scalar() == "coluna_identificavel"
    with pytest.raises(S.LoteInvalido):
        S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)


def test_reenvio_corrigido_depois_de_reverter(ambiente, equipes):
    from src.importer import servico as S
    v1 = csv_sintetico(equipes, 40, seed=3)
    r1 = S.receber_arquivo(ambiente["imp"], v1, "v1.csv", GERENTE)
    S.publicar_lote(ambiente["imp"], r1["id_lote"], GERENTE)
    # mesmos ids, conteudo diferente, com o lote 1 ainda ativo: bloqueado
    v2 = v1.replace(b",Retorno,", b",Primeira consulta,", 1)
    assert v2 != v1
    r2 = S.receber_arquivo(ambiente["imp"], v2, "v2.csv", GERENTE)
    assert r2["status"] == "rejeitado" and r2["erros"][0]["codigo"] == "ja_publicado"
    # reverte o lote 1: as chaves ficam livres e o reenvio corrigido entra
    antes = n_visiveis(ambiente)
    S.reverter_lote(ambiente["imp"], r1["id_lote"], GERENTE)
    v3 = v1.replace(b",Retorno,", b",Primeira consulta,", 2)
    r3 = S.receber_arquivo(ambiente["imp"], v3, "v3.csv", GERENTE)
    assert r3["ok"], r3
    S.publicar_lote(ambiente["imp"], r3["id_lote"], GERENTE)
    assert n_visiveis(ambiente) == antes - 40 + 40
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM atendimento WHERE id_externo LIKE '%#rev%'")).scalar() >= 40


def test_publicar_duas_vezes_e_publicar_lote_inexistente(ambiente, equipes):
    from src.importer import servico as S
    r = S.receber_arquivo(ambiente["imp"], csv_sintetico(equipes, 20, seed=5), "p.csv", GERENTE)
    S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)
    with pytest.raises(S.LoteInvalido):
        S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)
    with pytest.raises(S.LoteInvalido):
        S.publicar_lote(ambiente["imp"], 10**9, GERENTE)
    with pytest.raises(S.LoteInvalido):
        S.reverter_lote(ambiente["imp"], 10**9, GERENTE)


def test_pessoa_com_varios_atendimentos_e_pessoa_existente(ambiente, equipes):
    from src.importer import servico as S
    base = csv_sintetico(equipes, 10, seed=7).decode().splitlines()
    cab, l1 = base[0], base[1].split(",")
    cols = cab.split(",")
    def linha(id_a, dia):
        v = list(l1); v[cols.index("id_externo_atendimento")] = id_a
        v[cols.index("id_externo_pessoa")] = "SINT-PX"
        v[cols.index("data_hora_atendimento")] = f"2026-06-{dia:02d} 10:00"
        return ",".join(v)
    arq1 = "\n".join([cab, linha("SINT-AX1", 3), linha("SINT-AX2", 9)]).encode()
    r1 = S.receber_arquivo(ambiente["imp"], arq1, "px1.csv", GERENTE)
    assert r1["ok"], r1
    S.publicar_lote(ambiente["imp"], r1["id_lote"], GERENTE)
    arq2 = "\n".join([cab, linha("SINT-AX3", 20)]).encode()                     # mesma pessoa, outro lote
    r2 = S.receber_arquivo(ambiente["imp"], arq2, "px2.csv", GERENTE)
    S.publicar_lote(ambiente["imp"], r2["id_lote"], GERENTE)
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM pessoa WHERE id_externo = 'SINT-PX'")).scalar() == 1
        assert c.execute(text("SELECT count(DISTINCT id_pessoa) FROM atendimento WHERE id_externo LIKE 'SINT-AX%'")).scalar() == 1
        assert c.execute(text("SELECT count(*) FROM atendimento WHERE id_externo LIKE 'SINT-AX%'")).scalar() == 3


def test_regra_de_idade_vale_no_dado_importado(ambiente, equipes):
    from src.importer import servico as S
    base = csv_sintetico(equipes, 5, seed=11).decode().splitlines()
    cols = base[0].split(",")
    v = base[1].split(",")
    v[cols.index("id_externo_atendimento")], v[cols.index("id_externo_pessoa")] = "SINT-KID", "SINT-KIDP"
    v[cols.index("data_hora_atendimento")], v[cols.index("data_nascimento")] = "2026-06-10 10:00", "2020-01-01"
    v[cols.index("deseja_informar_orientacao_sexual")], v[cols.index("orientacao_sexual")] = "Sim", "Gay"
    r = S.receber_arquivo(ambiente["imp"], "\n".join([base[0], ",".join(v)]).encode(), "kid.csv", GERENTE)
    assert r["ok"] and r["total_avisos"] == 1 and r["avisos"][0]["codigo"] == "menor_de_10_sera_limpo"
    S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT id_orientacao_sexual, deseja_informar_orientacao_sexual FROM pessoa "
                              "WHERE id_externo = 'SINT-KIDP'")).one() == (None, None)


def test_trava_impede_publicacao_simultanea(ambiente, equipes):
    from src.importer import servico as S
    r = S.receber_arquivo(ambiente["imp"], csv_sintetico(equipes, 15, seed=13), "t.csv", GERENTE)
    with ambiente["dono"].connect() as segura:          # outra sessao segura a trava de publicacao
        segura.execute(text("SELECT pg_advisory_lock(:k)"), {"k": S.CHAVE_TRAVA_PUBLICACAO})
        try:
            with pytest.raises(S.ImportacaoEmAndamento):
                S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)
            with pytest.raises(S.ImportacaoEmAndamento):
                S.reverter_lote(ambiente["imp"], r["id_lote"], GERENTE)
        finally:
            segura.execute(text("SELECT pg_advisory_unlock(:k)"), {"k": S.CHAVE_TRAVA_PUBLICACAO})
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT status FROM app.import_lote WHERE id_lote = :i"), {"i": r["id_lote"]}).scalar() == "validado"
    S.publicar_lote(ambiente["imp"], r["id_lote"], GERENTE)         # liberada a trava, publica normalmente


def test_corrida_real_dois_lotes_com_os_mesmos_atendimentos(ambiente, equipes):
    """Dois arquivos DIFERENTES com os MESMOS atendimentos, ambos validos quando recebidos.
    Publicados ao mesmo tempo, exatamente UM pode publicar; o outro e barrado, sem dado parcial."""
    from src.importer import servico as S
    a = csv_sintetico(equipes, 60, seed=17)
    b = a.replace(b",Retorno,", b",Primeira consulta,", 3)
    assert a != b
    ra = S.receber_arquivo(ambiente["imp"], a, "a.csv", GERENTE)
    rb = S.receber_arquivo(ambiente["imp"], b, "b.csv", GERENTE)
    assert ra["ok"] and rb["ok"]                                      # nenhum publicado ainda: ambos validam

    resultados, barreira = {}, threading.Barrier(2)

    def publicar(chave, id_lote):
        barreira.wait()
        try:
            resultados[chave] = S.publicar_lote(ambiente["imp"], id_lote, GERENTE)["status"]
        except S.ErroImportacao as ex:
            resultados[chave] = type(ex).__name__

    ts = [threading.Thread(target=publicar, args=("a", ra["id_lote"])), threading.Thread(target=publicar, args=("b", rb["id_lote"]))]
    [t.start() for t in ts]; [t.join() for t in ts]

    assert sorted(resultados.values())[1] == "publicado" and list(resultados.values()).count("publicado") == 1, resultados
    perdedor = next(k for k, v in resultados.items() if v != "publicado")
    assert resultados[perdedor] in ("ImportacaoEmAndamento", "LoteInvalido")
    with ambiente["dono"].connect() as c:
        assert c.execute(text("SELECT count(*) FROM atendimento WHERE id_externo LIKE 'SINT-A%'")).scalar() == 60   # sem duplicata nem parcial
        assert c.execute(text("SELECT count(*) FROM app.import_lote WHERE status = 'publicado' AND usuario_email = :u"),
                         {"u": GERENTE}).scalar() == 1
    if resultados[perdedor] == "ImportacaoEmAndamento":               # se perdeu so pela trava, tentar de novo e barrado por conflito
        with pytest.raises(S.LoteInvalido):
            S.publicar_lote(ambiente["imp"], ra["id_lote"] if perdedor == "a" else rb["id_lote"], GERENTE)


def test_fronteiras_de_permissao_dos_papeis(ambiente):
    with ambiente["imp"].connect() as c:
        for tabela in ("mock.pessoa", "api.pessoa"):                  # importador nao escreve fora do pec
            with pytest.raises(DBAPIError, match="permission denied"):
                c.execute(text(f"INSERT INTO {tabela} (id_equipe) VALUES ('x')"))
            c.rollback()
        with pytest.raises(DBAPIError, match="permission denied"):    # nem le a auditoria (dado sensivel)
            c.execute(text("SELECT * FROM log_auditoria"))
        c.rollback()
        with pytest.raises(DBAPIError, match="permission denied"):    # nem apaga atendimentos
            c.execute(text("DELETE FROM atendimento"))
        c.rollback()
    with ambiente["leitor"].connect() as c:
        with pytest.raises(DBAPIError, match="permission denied"):    # leitor nao escreve em lugar nenhum
            c.execute(text("INSERT INTO app.import_lote (hash_arquivo, nome_arquivo, usuario_email) VALUES ('h','n','u')"))
        c.rollback()
        with pytest.raises(DBAPIError, match="permission denied"):
            c.execute(text("SELECT * FROM log_auditoria"))
        c.rollback()
        assert c.execute(text("SELECT count(*) FROM v_atendimentos")).scalar() >= 0
