"""Testes de fumaca das paginas do app (AppTest, headless). Leem o banco da v2 (somente SELECT)."""
import os
from pathlib import Path

import pytest
from sqlalchemy import text
from streamlit.testing.v1 import AppTest

from src.app.estatistica import formatar_int
from src.core.datasource import obter_engine

pytestmark = pytest.mark.skipif(not os.getenv("NEON_DATABASE_URL"), reason="sem NEON_DATABASE_URL")
PAGINAS = Path(__file__).resolve().parents[1] / "src" / "app" / "paginas"


def abrir(pagina: str, fonte: str = "mock", **estado) -> AppTest:
    at = AppTest.from_file(str(PAGINAS / pagina), default_timeout=120)
    at.session_state["fonte"] = fonte
    for k, v in estado.items():
        at.session_state[k] = v
    return at.run()


@pytest.mark.parametrize("pagina", ["visao_geral.py", "equidade.py", "equipes.py", "estatistica.py", "metodologia.py"])
def test_paginas_rodam_sem_excecao_na_fonte_mock(pagina):
    at = abrir(pagina)
    assert not at.exception, [e.value for e in at.exception]


def test_visao_geral_funciona_em_todas_as_fontes():
    for fonte in ("api", "mock", "pec"):
        at = abrir("visao_geral.py", fonte)
        assert not at.exception
        # a pagina mostra as unidades da PROPRIA fonte (o mock so e atualizado quando e regerado, depois do CNES)
        with obter_engine(fonte, "v2_leitura").connect() as con:
            esperado = con.execute(text("SELECT count(*) FROM unidade_saude")).scalar()
        assert any(formatar_int(esperado) in m.value for m in at.metric)       # fonte publica: cartao de unidades; com atendimentos: 'equipes · unidades'


def test_equidade_na_fonte_publica_explica_e_para():
    at = abrir("equidade.py", "api")
    assert not at.exception and not at.metric
    assert "sem atendimentos" in at.info[0].body.lower()


def test_equidade_sem_lote_pec_orienta_a_importar():
    at = abrir("equidade.py", "pec")
    assert not at.exception and not at.metric
    assert "importar" in at.info[0].body.lower()


def test_kpis_de_equidade_usam_taxa_de_pergunta_e_n():
    at = abrir("equidade.py")
    rotulos = [m.label for m in at.metric]
    assert "Raça/cor" in rotulos and any("Recusaram" in r for r in rotulos)
    raca = next(m for m in at.metric if m.label == "Raça/cor")
    assert raca.value.endswith("%") and "atendimentos" in raca.help        # numero + denominador visivel


def test_equipes_aplica_filtros_e_nao_quebra_sem_resultado():
    at = abrir("equipes.py", eqp_min=500)                  # nenhuma equipe tem 500 atendimentos
    assert not at.exception


def test_importar_bloqueia_quem_nao_e_admin():
    at = abrir("importar.py", usuario=None)
    assert at.error and "administradores" in at.error[0].value.lower()
    assert not at.get("file_uploader")


def test_usuarios_bloqueia_quem_nao_e_admin():
    from src.app.acesso import Usuario
    for quem in (None, Usuario("analista.teste@exemplo.invalid", "analista")):
        at = abrir("usuarios.py", usuario=quem)
        assert at.error and "administradores" in at.error[0].value.lower()
        assert not at.get("form")


def test_pagina_de_validacao_na_simulacao():
    at = abrir("validacao.py")
    assert not at.exception, [e.value for e in at.exception]
    rotulos = [m.label for m in at.metric]
    assert {"Testes por categoria", "Fora da tolerância", "Rejeições de H₀"} <= set(rotulos)
    fora = next(m for m in at.metric if m.label == "Fora da tolerância")
    total = next(m for m in at.metric if m.label == "Testes por categoria")
    assert int(fora.value) <= max(3, int(0.15 * int(total.value)))        # poucas "fora", como o acaso permite


def test_pagina_de_validacao_avisa_em_dado_nao_simulado_e_para_sem_atendimentos():
    assert at_info("validacao.py", "api")


def test_metodologia_lista_rastreabilidade_e_scripts():
    at = abrir("metodologia.py")
    assert not at.exception
    assert any("Etapa 04" in str(t.value) for t in at.table) or any("Etapa 04" in str(t) for t in at.table)


def at_info(pagina, fonte):
    at = abrir(pagina, fonte)
    return not at.exception and bool(at.info)


def test_pagina_de_conciliacao_mostra_situacoes_sem_perguntas_ao_professor():
    at = abrir("conciliacao.py")
    assert not at.exception, [e.value for e in at.exception]
    valores = {m.label: int(m.value) for m in at.metric}
    assert valores["Bate"] >= 24 and valores["Em aberto"] == 2 and valores["Método diferente"] == 8
    texto = " ".join(m.value for m in at.markdown)
    assert "Perguntas para o professor" not in texto and "PERGUNTA" not in texto
    assert len(at.dataframe) >= 2                                       # conciliacao e populacao por distrito


def test_validacao_no_cenario_territorial_troca_o_teste_de_raca_pelo_distrital(monkeypatch):
    from src.app import dados
    original = dados.metadados("mock")
    monkeypatch.setattr(dados, "metadados", lambda fonte: {**original, "cenario": "base_territorial"})
    at = abrir("validacao.py")
    assert not at.exception, [e.value for e in at.exception]
    assert any("Cenário territorial" in (i.proto.title or "") for i in at.info)
    assert "Distritos compatíveis com o Censo" in {m.label for m in at.metric}
    assert "Pretos e pardos por distrito" in [h.value for h in at.subheader]


def _rotulos_download(at) -> list[str]:
    return [b.proto.label for b in at.get("download_button")]


def test_importar_mostra_exemplo_e_guia_para_o_admin():
    from src.app.acesso import Usuario
    at = abrir("importar.py", usuario=Usuario("admin.teste@exemplo.invalid", "admin"))
    assert not at.exception, [e.value for e in at.exception]
    rotulos = _rotulos_download(at)
    assert any("exemplo (CSV)" in r for r in rotulos) and any("Excel" in r for r in rotulos)
    assert any("Como preencher" in e.label for e in at.expander)


def test_equipes_filtros_em_cascata_e_excel():
    at = abrir("equipes.py")
    assert not at.exception, [e.value for e in at.exception]
    todas = len(at.multiselect(key="eqp_unidade").options)
    primeiro = at.multiselect(key="eqp_distrito").options[0]
    at.multiselect(key="eqp_distrito").set_value([primeiro]).run()
    assert not at.exception, [e.value for e in at.exception]
    assert len(at.multiselect(key="eqp_unidade").options) < todas        # so as unidades do distrito escolhido
    assert any("Excel" in r for r in _rotulos_download(at))


@pytest.mark.parametrize("pagina,chave", [("consultas.py", "cons_distrito_sanitario_codigo"), ("risco.py", "risco_distrito")])
def test_consultas_e_risco_filtram_por_distrito_e_exportam_excel(pagina, chave):
    at = abrir(pagina)
    assert not at.exception, [e.value for e in at.exception]
    if chave not in [w.key for w in at.multiselect]:          # risco sem modelo treinado nao tem filtro
        pytest.skip("sem execucao de ML nesta fonte")
    opcoes = at.multiselect(key=chave).options
    at.multiselect(key=chave).set_value([opcoes[0]]).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("Excel" in r for r in _rotulos_download(at))


def test_assistente_responde_pergunta_digitada_e_nao_quebra_com_texto_estranho():
    at = abrir("assistente.py")
    assert not at.exception, [e.value for e in at.exception]
    at.text_input(key="ass_texto").set_value("quais equipes têm menor preenchimento de raça e cor?")
    at.button[0].click().run()                                    # botao 'Perguntar' do formulario
    assert not at.exception, [e.value for e in at.exception]
    assert any("menor preenchimento" in s.value.lower() for s in at.subheader)
    assert any("Excel" in r for r in _rotulos_download(at))
    at.text_input(key="ass_texto").set_value("'; DROP TABLE atendimento; --")
    at.button[0].click().run()
    assert not at.exception and at.warning                       # nao entendeu: orienta em vez de executar algo


def test_assistente_na_fonte_publica_avisa_que_precisa_de_atendimentos():
    at = abrir("assistente.py", "api")
    at.text_input(key="ass_texto").set_value("quais equipes têm menor preenchimento?")
    at.button[0].click().run()
    assert not at.exception and any("precisa de atendimentos" in i.value for i in at.info)


def test_mapas_rodam_nas_fontes_com_e_sem_atendimentos():
    for fonte in ("mock", "api"):
        at = abrir("mapas.py", fonte)
        assert not at.exception, (fonte, [e.value for e in at.exception])


def test_mapas_indicador_atendimentos_nao_duplica_coluna():
    at = abrir("mapas.py", "mock")
    at.session_state["mapa_indicador"] = "Atendimentos"
    at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_mapa_de_unidades_so_oferece_unidades_com_atendimentos():
    """Fonte com atendimentos: o filtro de Unidade nao lista as unidades do cadastro que nao tem dado nenhum."""
    from src.app import dados
    at = abrir("mapas.py", "mock", mapa_visao="Unidades de saúde")
    assert not at.exception, [e.value for e in at.exception]
    opcoes = next(m.options for m in at.multiselect if m.label == "Unidade")
    cadastro = len(dados.unidades_mapa("mock"))
    com_dado = dados.equipes("mock")["cnes_unidade"].nunique()
    assert 0 < len(opcoes) <= com_dado <= cadastro


def test_mapa_de_distritos_so_oferece_distritos_com_atendimentos():
    at = abrir("mapas.py", "mock")
    assert not at.exception, [e.value for e in at.exception]
    opcoes = next(m.options for m in at.multiselect if m.label == "Distrito")
    from src.app import dados
    d = dados.equidade_distrital("mock")
    assert set(opcoes) == set(d.loc[d["total_atendimentos"] > 0, "distrito_sanitario_codigo"])


def test_equidade_ignora_escolhas_de_outra_fonte():
    """Trocar de fonte nao pode quebrar por uma escolha antiga (indicador) que a nova fonte nao oferece."""
    at = abrir("equidade.py", "mock", eq_indicador="Indicador que nao existe")
    assert not at.exception, [e.value for e in at.exception]


def test_datas_mostradas_no_fuso_de_recife():
    """criado_em etc. vem do banco em UTC (timestamptz): toda coluna de data da tela tem que declarar o fuso de Recife."""
    import re
    from pathlib import Path
    for f in (Path(__file__).resolve().parents[1] / "src" / "app" / "paginas").glob("*.py"):
        for trecho in re.findall(r"DatetimeColumn\([^()]*\)", f.read_text(encoding="utf-8")):
            assert 'timezone="America/Recife"' in trecho, f"{f.name}: {trecho}"


# ---------------------------------------------------------------- melhorias de Estatistica e Equidade (dezembro/2026)
def test_estatistica_eixos_da_correlacao_nunca_sao_iguais():
    at = abrir("estatistica.py", est_x="acs_pct", est_y="acs_pct")          # estado invalido guardado: tem de se corrigir
    assert not at.exception, [e.value for e in at.exception]
    x, y = at.selectbox(key="est_x"), at.selectbox(key="est_y")
    assert x.value != y.value
    assert y.value not in x.options and x.value not in y.options              # cada eixo nao oferece o que o outro usa


def test_estatistica_correlacao_abre_em_deficiencia_por_raca_cor_e_nao_no_pct_de_acs():
    at = abrir("estatistica.py")
    assert not at.exception, [e.value for e in at.exception]
    assert (at.selectbox(key="est_x").value, at.selectbox(key="est_y").value) == ("deficiencia_pct", "raca_pct")
    at = abrir("estatistica.py", est_indicador="deficiencia")                 # Y = deficiencia: o X padrao vira raca/cor
    assert (at.selectbox(key="est_x").value, at.selectbox(key="est_y").value) == ("raca_pct", "deficiencia_pct")
    assert "% atend. de ACS" in at.selectbox(key="est_x").options             # segue escolhivel (rotulo), so nao e o padrao


def test_estatistica_rosca_mostra_tabela_da_faixa_e_volta():
    at = abrir("estatistica.py", est_faixa="Baixa (< 50%)")
    assert not at.exception, [e.value for e in at.exception]
    assert any("Voltar ao gráfico" in b.label for b in at.button)
    voltar = next(b for b in at.button if "Voltar ao gráfico" in b.label)
    at = voltar.click().run()
    assert not at.exception and "est_faixa" not in at.session_state
    assert not any("Voltar ao gráfico" in b.label for b in at.button)


def test_equidade_nao_compara_tipos_de_profissional():
    """O dado por tipo de profissional nao tem base real no mock (hipotese H10): a tela nao mostra essa comparacao."""
    at = abrir("equidade.py")
    assert not at.exception, [e.value for e in at.exception]
    assert not any("profissional" in s.value.lower() for s in at.subheader)
    assert not any("rofissional" in (c.label or "") for c in at.segmented_control)
    assert "Evolução mensal" in [s.value for s in at.subheader]


def test_equipes_cartoes_contam_equipes_e_o_ranking_bate_com_a_tabela():
    at = abrir("equipes.py", eqp_faixas=["Baixa"])
    assert not at.exception, [e.value for e in at.exception]
    rotulos = [m.label for m in at.metric]
    assert {"Equipes na faixa baixa", "Equipes na faixa moderada", "Equipes na faixa alta", "Equipes mostradas no ranking"} <= set(rotulos)
    mostradas = int(next(m for m in at.metric if m.label == "Equipes mostradas no ranking").value.replace(".", ""))
    baixa = int(next(m for m in at.metric if m.label == "Equipes na faixa baixa").value.replace(".", ""))
    assert mostradas == baixa == len(at.dataframe[0].value)
    assert "% atend. de ACS" not in at.dataframe[0].value.columns


# ---------------------------------------------------------------- linguagem neutra (sem "melhor"/"pior")
def test_assistente_mostra_a_situacao_dos_distritos():
    at = abrir("assistente.py")
    at.text_input(key="ass_texto").set_value("quais distritos precisam de atenção?")
    at.button[0].click().run()
    assert not at.exception, [e.value for e in at.exception]
    situacao = set(at.dataframe[0].value["Situação"])
    assert situacao and situacao <= {"precisa de atenção", "dentro do esperado", "n insuficiente"}


def test_kpi_justo_do_risco_fala_em_atencao_e_dentro_do_esperado():
    at = abrir("risco.py")
    assert not at.exception, [e.value for e in at.exception]
    tabelas = [d.value for d in at.dataframe if "KPI ajustado (p.p.)" in d.value.columns]
    if not tabelas:
        pytest.skip("sem KPI justo nesta execucao")
    situacoes = set(tabelas[0]["Situação"])
    assert situacoes and situacoes <= {"precisa de atenção", "dentro do esperado"}
    rotulos = [m.label for m in at.metric]
    assert "Precisam de atenção" in rotulos and "Dentro do esperado" in rotulos
    assert list(at.multiselect(key="kpi_situacao").options) == ["precisa de atenção", "dentro do esperado"]
