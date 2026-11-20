"""Mapa coropletico por Distrito Sanitario (pydeck) a partir do GeoJSON real da Prefeitura."""
import json
from pathlib import Path

import pandas as pd
import pydeck as pdk

GEOJSON = sorted((Path(__file__).resolve().parents[2] / "data" / "bronze" / "dados_recife").glob("distritos_sanitarios_*.json"))[-1]
VAZIO = [200, 200, 200, 120]
# do claro ao escuro (sequencial, um tom so)
ESCALA = [(237, 231, 246), (179, 157, 219), (126, 87, 194), (69, 39, 160), (36, 0, 102)]   # do claro ao indigo do tema


def _cor(v: float, vmin: float, vmax: float) -> list[int]:
    if pd.isna(v):
        return VAZIO
    t = 0.5 if vmax == vmin else (v - vmin) / (vmax - vmin)
    pos = max(0.0, min(1.0, t)) * (len(ESCALA) - 1)
    i = min(int(pos), len(ESCALA) - 2)
    f = pos - i
    return [int(ESCALA[i][k] + (ESCALA[i + 1][k] - ESCALA[i][k]) * f) for k in range(3)] + [190]


def mapa_distritos(df: pd.DataFrame, valor: str, rotulo: str, formato: str = "{:.1f}%", altura: int = 360) -> pdk.Deck:
    """df: colunas `distrito` ('01'..'08'), `valor`, e opcional `ok` (n suficiente). Distritos sem n ficam cinza."""
    geo = json.loads(GEOJSON.read_text(encoding="utf-8"))
    por_dist = df.set_index("distrito")
    base = df[df["ok"]] if "ok" in df else df
    validos = base[valor].dropna()
    vmin, vmax = (float(validos.min()), float(validos.max())) if len(validos) else (0.0, 1.0)
    for f in geo["features"]:
        cod = f"{int(f['properties']['cdistscodi']):02d}"
        linha = por_dist.loc[cod] if cod in por_dist.index else None
        usavel = linha is not None and (bool(linha["ok"]) if "ok" in por_dist.columns else True) and pd.notna(linha[valor])
        f["properties"]["cor"] = _cor(float(linha[valor]), vmin, vmax) if usavel else VAZIO
        f["properties"]["rotulo"] = (f"Distrito {cod}: {formato.format(float(linha[valor]))}" if usavel
                                     else f"Distrito {cod}: n insuficiente") + f"\n{rotulo}"
    camada = pdk.Layer("GeoJsonLayer", geo, pickable=True, stroked=True, filled=True, get_fill_color="properties.cor",
                       get_line_color=[255, 255, 255], line_width_min_pixels=1, auto_highlight=True)
    return pdk.Deck(layers=[camada], initial_view_state=pdk.ViewState(latitude=-8.05, longitude=-34.92, zoom=10.2),
                    tooltip={"text": "{rotulo}"}, map_style=None, height=altura)
