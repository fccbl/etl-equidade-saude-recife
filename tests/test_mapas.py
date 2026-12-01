"""Mapas (pydeck): faixas, destaque do filtro e estrutura dos mapas. Sem banco."""
import json

import pandas as pd

from src.app import mapas as M


def test_faixas_acompanham_as_do_banco():
    assert M.faixa(49.9) == "Baixa" and M.faixa(50) == "Moderada" and M.faixa(79.9) == "Moderada" and M.faixa(80) == "Alta"
    assert M.faixa(None) == "Sem atendimentos" and M.faixa(float("nan")) == "Sem atendimentos"


def _distritos() -> pd.DataFrame:
    return pd.DataFrame({"distrito": [f"{i:02d}" for i in range(1, 9)], "valor": [60, 70, 80, 90, 55, 65, 75, 85.0],
                         "ok": [True] * 7 + [False]})


def _features(deck) -> dict:
    camada = json.loads(deck.to_json())["layers"][0]
    return {f"{int(f['properties']['cdistscodi']):02d}": f["properties"] for f in camada["data"]["features"]}


def test_mapa_de_distritos_tem_os_8_distritos_e_cinza_quando_n_e_insuficiente():
    props = _features(M.mapa_distritos(_distritos(), "valor", "Indicador"))
    assert len(props) == 8
    assert props["08"]["cor"] == M.VAZIO and "n insuficiente" in props["08"]["rotulo"]
    assert props["01"]["cor"] != M.VAZIO and "60,0%" in props["01"]["rotulo"].replace(".", ",")


def test_distritos_fora_do_filtro_ficam_apagados_e_o_mapa_aproxima():
    todos = M.mapa_distritos(_distritos(), "valor", "Indicador")
    filtrado = M.mapa_distritos(_distritos(), "valor", "Indicador", selecionados=["03"])
    props = _features(filtrado)
    assert props["03"]["cor"] != M.APAGADO and all(props[c]["cor"] == M.APAGADO for c in props if c != "03")
    assert "fora do filtro" in props["01"]["rotulo"]
    assert filtrado.initial_view_state.zoom > todos.initial_view_state.zoom           # aproximou
    assert abs(filtrado.initial_view_state.latitude - M.RECIFE[0]) < 0.2              # e continua no Recife


def test_mapas_usam_mapa_base_claro_sem_chave():
    for deck in (M.mapa_distritos(_distritos(), "valor", "x"), M.mapa_unidades(_unidades())):
        assert "cartocdn.com" in deck.map_style and "positron" in deck.map_style       # Carto: gratuito, sem token


def _unidades() -> pd.DataFrame:
    return pd.DataFrame({
        "cnes": ["1", "2", "3"], "unidade": ["US A", "US B", None], "distrito": ["01", "02", None],
        "latitude": [-8.05, -8.10, -8.00], "longitude": [-34.90, -34.95, -34.88],
        "atendimentos": [500, 40, 0], "completude": [85.0, 30.0, float("nan")]}).assign(
        faixa=lambda d: d["completude"].map(M.faixa))


def test_mapa_de_unidades_tem_um_ponto_por_unidade_colorido_pela_faixa():
    deck = M.mapa_unidades(_unidades())
    pontos = json.loads(deck.to_json())["layers"][1]["data"]
    assert len(pontos) == 3
    por_cor = {tuple(p["cor"]) for p in pontos}
    assert por_cor == {tuple(M.FAIXA_COR[f]) for f in ("Alta", "Baixa", "Sem atendimentos")}
    assert any("500 atendimentos" in p["rotulo"] and "85% de raça/cor" in p["rotulo"] for p in pontos)


def test_unidade_sem_nome_nao_quebra_o_mapa_e_filtro_aproxima():
    inteiro = M.mapa_unidades(_unidades())
    perto = M.mapa_unidades(_unidades().head(1), aproximar=True)
    assert perto.initial_view_state.zoom > inteiro.initial_view_state.zoom
    assert abs(perto.initial_view_state.latitude - (-8.05)) < 1e-6


def test_geojson_dos_distritos_esta_dentro_do_recife():
    geo = json.loads(M.GEOJSON.read_text(encoding="utf-8"))
    pontos = [p for f in geo["features"] for p in M._pontos(f["geometry"])]
    lon, lat = zip(*pontos)
    assert -35.1 < min(lon) and max(lon) < -34.8 and -8.25 < min(lat) and max(lat) < -7.9
    assert len(geo["features"]) == 8


# ---------------------------------------------------------------- nomes dos bairros no mapa
def test_nome_do_bairro_corrige_acento_e_capitalizacao():
    assert M.nome_do_bairro("POCO DA PANELA") == "Poço da Panela"
    assert M.nome_do_bairro("SAO JOSE") == "São José"
    assert M.nome_do_bairro("ALTO DO MANDU") == "Alto do Mandu"            # "do" fica minusculo
    assert M.nome_do_bairro("  casa   amarela ") == "Casa Amarela"
    assert M.nome_do_bairro(None) is None and M.nome_do_bairro(float("nan")) is None and M.nome_do_bairro("  ") is None


def test_rotulos_de_bairro_nao_se_sobrepoem():
    # tres bairros praticamente no mesmo ponto: so o mais importante (maior peso) aparece no zoom da cidade
    juntos = pd.DataFrame({"bairro": ["Boa Vista", "Santo Amaro", "Recife"], "latitude": [-8.0600, -8.0601, -8.0602],
                           "longitude": [-34.8800, -34.8801, -34.8802], "peso": [10, 500, 50]})
    assert M._sem_sobreposicao(juntos, "bairro", 10.2)["bairro"].tolist() == ["Santo Amaro"]
    # muito longe um do outro: cabem todos
    longe = juntos.assign(latitude=[-8.00, -8.10, -8.20])
    assert len(M._sem_sobreposicao(longe, "bairro", 10.2)) == 3


def test_mapas_tem_camada_de_nomes():
    assert [c.type for c in M.mapa_distritos(_distritos(), "valor", "Indicador").layers][-1] == "TextLayer"
    un = pd.DataFrame({"cnes": ["1"], "unidade": ["USF A"], "bairro": ["POCO DA PANELA"], "distrito": ["03"], "latitude": [-8.04],
                       "longitude": [-34.91], "equipes_esf": [2], "atendimentos": [100], "completude": [70.0], "faixa": ["Moderada"]})
    deck = M.mapa_unidades(un)
    assert [c.type for c in deck.layers] == ["GeoJsonLayer", "ScatterplotLayer", "TextLayer"]
    assert "Poço da Panela" in json.dumps(deck.layers[1].data, ensure_ascii=False, default=str)


def test_mapas_funcionam_sem_o_arquivo_de_bairros(monkeypatch):
    """O arquivo da lista de bairros ficou de fora da imagem do Docker e derrubou a pagina em producao: nao pode mais derrubar."""
    monkeypatch.setattr(M, "BAIRROS", None)
    M._nomes_oficiais.cache_clear()
    try:
        assert M.nome_do_bairro("SAO JOSE") == "São José"                    # a tabela de acentos continua valendo
        assert M.nome_do_bairro("ALTO DO MANDU") == "Alto do Mandu"
        deck = M.mapa_distritos(_distritos(), "valor", "Indicador")
        assert [c.type for c in deck.layers][-1] == "TextLayer"              # os nomes DS I..VIII vem do mesmo arquivo: caem no rotulo padrao
    finally:
        M._nomes_oficiais.cache_clear()


def test_o_arquivo_de_bairros_vai_na_imagem_do_docker():
    """Regra do .dockerignore: o que os mapas leem em execucao nao pode estar excluido."""
    from pathlib import Path
    ignorado = (Path(__file__).resolve().parents[1] / ".dockerignore").read_text(encoding="utf-8")
    assert "distritos_bairros" not in ignorado and "distritos_sanitarios" not in ignorado
