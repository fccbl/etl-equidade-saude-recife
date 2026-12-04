"""Conciliacao com o relatorio do professor, extrator do Censo por bairro e populacao por distrito."""
import os

import pytest

from src.core import conciliacao as C
from src.etl.carregar_api import mapear_distrito

BANCO = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")


# ---------------------------------------------------------------- regra de classificacao (pura)
def test_igual_bate_e_diferente_usa_a_situacao_pedida():
    assert C._l("b", "i", 10, 10, "o").situacao == C.BATE
    assert C._l("b", "i", 10, 11, "o").situacao == C.ABERTO
    assert C._l("b", "i", 10, 11, "o", senao=(C.CONHECIDA, "porque sim")).situacao == C.CONHECIDA
    assert C._l("b", "i", 10.001, 10.0, "o", tol=0.005).situacao == C.BATE


def test_situacao_fixa_e_diferenca_so_quando_ambos_sao_numeros():
    assert C._l("b", "i", 60.79, 63.4, "o", fixa=C.METODO).situacao == C.METODO
    sem_fonte = C._l("b", "i", 2.5, None, "o", fixa=C.EXTERNA)
    assert sem_fonte.diferenca is None and sem_fonte.situacao == C.EXTERNA
    assert C._l("b", "i", 10, 13, "o").diferenca == 3.0


# ---------------------------------------------------------------- mapeamento bairro -> distrito
def test_mapear_distrito_exato_sem_acento_e_pelo_nome_antes_do_hifen():
    mapa = {"boa vista": "01", "sitio dos pintos": "03"}
    assert mapear_distrito("Boa Vista", mapa) == "01"
    assert mapear_distrito("Sítio dos Pintos - São Brás", mapa) == "03"       # nome composto do IBGE


def test_mapear_distrito_falha_em_vez_de_adivinhar():
    with pytest.raises(ValueError, match="sem Distrito Sanitario"):
        mapear_distrito("Bairro Inexistente", {"boa vista": "01"})


# ---------------------------------------------------------------- extrator do IBGE (sem rede)
def test_extrator_converte_numeros_e_filtra_o_recife(monkeypatch):
    from src.extract import ibge_censo_bairros as E
    monkeypatch.setattr(E, "descobrir_arquivos", lambda: {"basico": "b.zip", "demografia": "d.zip", "cor": "c.zip"})
    tabelas = {
        "b.zip": [{"CD_BAIRRO": "1", "NM_BAIRRO": "A", "NM_SUBDIST": "RPA 01", "CD_MUN": "2611606", "v0001": "1.234"},
                  {"CD_BAIRRO": "2", "NM_BAIRRO": "Fora", "NM_SUBDIST": "X", "CD_MUN": "2600000", "v0001": "9"}],
        "d.zip": [{"CD_BAIRRO": "1", "V01007": "500", "V01008": "700", "V01034": "100", "V01035": "200"}],
        "c.zip": [{"CD_BAIRRO": "1", "V01317": "10", "V01318": "20", "V01320": "30", "V01319": ".", "V01321": "X"}],
    }
    monkeypatch.setattr(E, "baixar_tabela", lambda nome: tabelas[nome])
    d = E.montar()
    assert len(d["bairros"]) == 1                                      # so o Recife
    b = d["bairros"][0]
    assert b["nm_bairro"] == "A" and b["homens"] == 500 and b["p_15_19"] == 100 and b["preta"] == 20
    assert b["amarela"] is None and b["indigena"] is None             # "." e "X" = dado ausente/sigiloso
    assert "20+ + 40%" in d["fonte"]["aproximacao"]


def test_extrator_rejeita_zip_com_caminho_suspeito(monkeypatch):
    import io, zipfile
    from src.extract import ibge_censo_bairros as E
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../fora.csv", "a;b\n1;2\n")

    class Resp:
        content = buf.getvalue()
        def raise_for_status(self): pass
    monkeypatch.setattr(E.requests, "get", lambda *a, **k: Resp())
    with pytest.raises(RuntimeError, match="suspeito"):
        E.baixar_tabela("x.zip")


# ---------------------------------------------------------------- com o banco
@BANCO
class TestComBanco:
    @pytest.fixture(scope="class")
    def linhas(self):
        from src.core.datasource import obter_engine
        with obter_engine("api", "v2_leitura").connect() as con:
            return C.montar(con)

    def test_adultos_por_distrito_reproduzem_o_relatorio_na_unidade(self, linhas):
        adultos = [l for l in linhas if l.indicador.startswith("Adultos 18+: ")]
        assert len(adultos) == 9                                       # 8 distritos + total
        assert all(l.situacao == C.BATE and l.diferenca == 0 for l in adultos), [(l.indicador, l.diferenca) for l in adultos]

    def test_numeros_centrais_do_censo_batem(self, linhas):
        por = {l.indicador: l for l in linhas}
        for nome in C.PROFESSOR_RACA:
            assert por[f"Raça/cor: {nome}"].situacao == C.BATE
        assert por["População total"].situacao == por["Pessoas com deficiência"].situacao == C.BATE
        assert por["Razão de sexo (homens por 100 mulheres)"].situacao == C.BATE

    def test_pendencias_conhecidas_estao_registradas_sem_perguntas_ao_professor(self, linhas):
        abertos = {l.indicador for l in linhas if l.situacao == C.ABERTO}
        assert abertos == {"Dificuldade permanente: enxergar", "LGB no Brasil (PNS 2019)"}
        assert all(l.nota for l in linhas if l.situacao == C.ABERTO)                         # explicadas na tabela
        assert not any("PERGUNTA" in l.nota or "professor" in l.nota.lower() for l in linhas)  # a tela não traz perguntas ao professor
        conhecidas = {l.indicador for l in linhas if l.situacao == C.CONHECIDA}
        assert conhecidas == {"Soma das 5 categorias × total oficial", "Adultos 18+ no município: aproximação × valor exato"}

    def test_toda_linha_diz_de_onde_vem(self, linhas):
        assert all(l.origem and l.indicador and l.bloco for l in linhas)
        assert all(l.nota for l in linhas if l.situacao in (C.CONHECIDA, C.METODO, C.ABERTO))     # nada sem explicacao

    def test_referencia_racial_por_distrito_varia_e_o_relatorio_usou_valor_unico(self, linhas):
        d = [l for l in linhas if l.situacao == C.METODO]
        assert len(d) == 8 and len({l.professor for l in d}) == 1       # o relatorio: um valor para todos
        valores = [l.fonte for l in d]
        assert max(valores) - min(valores) > 25                         # o Censo por bairro: 39,9% a 71,5%

    def test_populacao_territorial_fecha_com_o_municipio(self):
        from sqlalchemy import text
        from src.core.datasource import obter_engine
        for fonte in ("api", "mock", "pec"):                           # a tabela existe e e igual nas tres fontes
            with obter_engine(fonte, "v2_leitura").connect() as c:
                total, n, distritos = c.execute(text(
                    "SELECT sum(populacao), count(*), count(DISTINCT distrito_sanitario_codigo) FROM populacao_bairro")).one()
                assert (int(total), n, distritos) == (1_488_920, 94, 8), fonte
                assert c.execute(text("SELECT count(*) FROM populacao_bairro b LEFT JOIN distrito_sanitario d "
                                      "ON d.codigo = b.distrito_sanitario_codigo WHERE d.codigo IS NULL")).scalar() == 0
