"""Mapas (pydeck): coropletico por Distrito Sanitario (GeoJSON real da Prefeitura) e pontos das unidades de saude.

Os dois usam mapa-base claro (Carto, sem chave) para o Recife ficar reconhecivel. O que esta fora do filtro fica apagado,
e o mapa aproxima do que foi escolhido.
"""
import json
from pathlib import Path

import pandas as pd
import pydeck as pdk

GEOJSON = sorted((Path(__file__).resolve().parents[2] / "data" / "bronze" / "dados_recife").glob("distritos_sanitarios_*.json"))[-1]
VAZIO = [200, 200, 200, 120]
APAGADO = [225, 225, 225, 70]            # distrito fora do filtro
# do claro ao escuro (sequencial, um tom so)
ESCALA = [(237, 231, 246), (179, 157, 219), (126, 87, 194), (69, 39, 160), (36, 0, 102)]   # do claro ao indigo do tema
RECIFE = (-8.05, -34.92)                 # latitude, longitude do centro
FAIXA_COR = {"Baixa": [198, 40, 40, 225], "Moderada": [239, 145, 0, 225], "Alta": [46, 125, 50, 225],
             "Sem atendimentos": [150, 150, 150, 200]}
LIMITE_BAIXA, LIMITE_MODERADA = 50.0, 80.0     # mesmas faixas de fn_classificar_completude (banco)


def faixa(pct: float | None) -> str:
    if pct is None or pd.isna(pct):
        return "Sem atendimentos"
    return "Baixa" if pct < LIMITE_BAIXA else "Moderada" if pct < LIMITE_MODERADA else "Alta"


def _cor(v: float, vmin: float, vmax: float) -> list[int]:
    if pd.isna(v):
        return VAZIO
    t = 0.5 if vmax == vmin else (v - vmin) / (vmax - vmin)
    pos = max(0.0, min(1.0, t)) * (len(ESCALA) - 1)
    i = min(int(pos), len(ESCALA) - 2)
    f = pos - i
    return [int(ESCALA[i][k] + (ESCALA[i + 1][k] - ESCALA[i][k]) * f) for k in range(3)] + [190]


def _pontos(geometria: dict) -> list[tuple[float, float]]:
    """Todos os pares (lon, lat) de um Polygon ou MultiPolygon."""
    def achatar(x):
        if x and isinstance(x[0], (int, float)):
            yield tuple(x[:2])
        else:
            for y in x:
                yield from achatar(y)
    return list(achatar(geometria["coordinates"]))


def _centro(pontos: list[tuple[float, float]]) -> tuple[float, float]:
    lon = [p[0] for p in pontos]
    lat = [p[1] for p in pontos]
    return (min(lat) + max(lat)) / 2, (min(lon) + max(lon)) / 2


def _visao(features: list[dict], zoom_cidade: float = 10.2) -> pdk.ViewState:
    """Aproxima dos distritos escolhidos; sem escolha (ou todos), mostra a cidade."""
    if not features:
        return pdk.ViewState(latitude=RECIFE[0], longitude=RECIFE[1], zoom=zoom_cidade)
    lat, lon = _centro([p for f in features for p in _pontos(f["geometry"])])
    return pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom_cidade + (1.6 if len(features) == 1 else 0.8))


def _geo() -> dict:
    return json.loads(GEOJSON.read_text(encoding="utf-8"))


def _codigo(feature: dict) -> str:
    return f"{int(feature['properties']['cdistscodi']):02d}"


def mapa_distritos(df: pd.DataFrame, valor: str, rotulo: str, formato: str = "{:.1f}%", altura: int = 360,
                   selecionados: list[str] | None = None) -> pdk.Deck:
    """df: colunas `distrito` ('01'..'08'), `valor`, e opcional `ok` (n suficiente). Distritos sem n ficam cinza.
    `selecionados`: se informado, so esses distritos ficam coloridos (os demais apagados) e o mapa aproxima deles."""
    geo = _geo()
    por_dist = df.set_index("distrito")
    base = df[df["ok"]] if "ok" in df else df
    validos = base[valor].dropna()
    vmin, vmax = (float(validos.min()), float(validos.max())) if len(validos) else (0.0, 1.0)
    escolhidos = [f for f in geo["features"] if not selecionados or _codigo(f) in selecionados]
    for f in geo["features"]:
        cod = _codigo(f)
        linha = por_dist.loc[cod] if cod in por_dist.index else None
        usavel = linha is not None and (bool(linha["ok"]) if "ok" in por_dist.columns else True) and pd.notna(linha[valor])
        f["properties"]["cor"] = _cor(float(linha[valor]), vmin, vmax) if usavel else VAZIO
        f["properties"]["rotulo"] = (f"Distrito {cod}: {formato.format(float(linha[valor]))}" if usavel
                                     else f"Distrito {cod}: n insuficiente") + f"\n{rotulo}"
        if selecionados and cod not in selecionados:
            f["properties"]["cor"] = APAGADO
            f["properties"]["rotulo"] = f"Distrito {cod} (fora do filtro)"
    camada = pdk.Layer("GeoJsonLayer", geo, pickable=True, stroked=True, filled=True, get_fill_color="properties.cor",
                       get_line_color=[255, 255, 255], line_width_min_pixels=1, auto_highlight=True)
    return pdk.Deck(layers=[camada], initial_view_state=_visao(escolhidos if selecionados else []),
                    tooltip={"text": "{rotulo}"}, map_style="light", height=altura)


def mapa_unidades(unidades: pd.DataFrame, aproximar: bool = False, altura: int = 520) -> pdk.Deck:
    """unidades: colunas cnes, unidade, distrito, latitude, longitude, atendimentos, completude (pct ou NaN), faixa.
    Cor = faixa de raca/cor da unidade; tamanho = atendimentos. Contorno dos distritos por baixo.
    `aproximar`: ha filtro ativo, entao o mapa centraliza nos pontos que sobraram."""
    geo = _geo()
    for f in geo["features"]:
        f["properties"]["rotulo"] = f"Distrito {_codigo(f)}"
    fundo = pdk.Layer("GeoJsonLayer", geo, stroked=True, filled=True, get_fill_color=[255, 255, 255, 10],
                      get_line_color=[90, 70, 140, 140], line_width_min_pixels=1, pickable=False)
    pontos = unidades.dropna(subset=["latitude", "longitude"]).copy()
    pontos["cor"] = pontos["faixa"].map(FAIXA_COR)
    pontos["raio"] = (pontos["atendimentos"].fillna(0).clip(lower=0) ** 0.5).clip(lower=2)
    pontos["rotulo"] = (pontos["unidade"].fillna("Unidade") + " · Distrito " + pontos["distrito"].fillna("?") + "\n"
                        + pontos["faixa"] + pontos["completude"].map(lambda v: "" if pd.isna(v) else f" ({v:.0f}% de raça/cor)")
                        + "\n" + pontos["atendimentos"].fillna(0).astype(int).astype(str) + " atendimentos")
    camada = pdk.Layer("ScatterplotLayer", pontos[["longitude", "latitude", "cor", "raio", "rotulo"]], pickable=True,
                       get_position=["longitude", "latitude"], get_fill_color="cor", get_radius="raio", radius_scale=6,
                       radius_min_pixels=4, radius_max_pixels=16, stroked=True, get_line_color=[255, 255, 255], line_width_min_pixels=1)
    if aproximar and len(pontos):
        n = len(pontos)
        visao = pdk.ViewState(latitude=float(pontos["latitude"].mean()), longitude=float(pontos["longitude"].mean()),
                              zoom=10.6 if n > 60 else 11.6 if n > 8 else 12.6)
    else:
        visao = _visao([])
    return pdk.Deck(layers=[fundo, camada], initial_view_state=visao, tooltip={"text": "{rotulo}"}, map_style="light", height=altura)
