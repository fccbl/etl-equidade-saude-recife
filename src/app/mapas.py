"""Mapas (pydeck): coropletico por Distrito Sanitario (GeoJSON real da Prefeitura) e pontos das unidades de saude.

Os dois usam mapa-base claro (Carto, sem chave) para o Recife ficar reconhecivel. O que esta fora do filtro fica apagado,
e o mapa aproxima do que foi escolhido.
"""
import json
import math
import unicodedata
from functools import lru_cache
from pathlib import Path

import pandas as pd
import pydeck as pdk

_BRONZE = Path(__file__).resolve().parents[2] / "data" / "bronze" / "dados_recife"
GEOJSON = sorted(_BRONZE.glob("distritos_sanitarios_*.json"))[-1]
_LISTAS_DE_BAIRROS = sorted(_BRONZE.glob("distritos_bairros_*.json"))
BAIRROS = _LISTAS_DE_BAIRROS[-1] if _LISTAS_DE_BAIRROS else None       # bairro -> distrito (sem geometria de bairro); opcional
COR_TEXTO = [45, 35, 85, 235]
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


def _chave(nome: str) -> str:
    """Nome sem acento, em maiusculas e sem espaco repetido: casa 'POCO DA PANELA' (CNES) com 'Poço da Panela' (Dados Recife)."""
    sem_acento = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode()
    return " ".join(sem_acento.upper().split())


def _nome_proprio(nome: str) -> str:
    """Primeira letra maiuscula em cada palavra, menos de/da/do/dos/das/e: 'ALTO DO MANDU' -> 'Alto do Mandu'."""
    liga = {"de", "da", "do", "dos", "das", "e"}
    palavras = str(nome).lower().split()
    return " ".join(p if (i and p in liga) else p.capitalize() for i, p in enumerate(palavras))


# O CNES e os Dados Recife trazem os bairros sem acento; esta tabela da a grafia correta aos que levam acento.
ACENTOS = {"AGUA FRIA": "Água Fria", "BRASILIA TEIMOSA": "Brasília Teimosa",
    "CORREGO DO JENIPAPO": "Córrego do Jenipapo", "ESTANCIA": "Estância", "GRACAS": "Graças",
    "HIPODROMO": "Hipódromo", "JIQUIA": "Jiquiá", "LAGOA DO ARACA": "Lagoa do Araçá",
    "POCO DA PANELA": "Poço da Panela", "SANTO ANTONIO": "Santo Antônio", "SAO JOSE": "São José",
    "SETUBAL": "Setúbal", "SITIO DOS PINTOS": "Sítio dos Pintos", "TORREAO": "Torreão", "TORROES": "Torrões",
    "VARZEA": "Várzea", "JORDAO": "Jordão", "JORDAO ALTO": "Jordão Alto", "JORDAO BAIXO": "Jordão Baixo",
    "DOIS IRMAOS": "Dois Irmãos", "CAXANGA": "Caxangá", "BOMBA DO HEMETERIO": "Bomba do Hemetério",
    "CIDADE UNIVERSITARIA": "Cidade Universitária", "JARDIM SAO PAULO": "Jardim São Paulo",
    "ALTO JOSE BONIFACIO": "Alto José Bonifácio", "ALTO JOSE DO PINHO": "Alto José do Pinho", "TOTO": "Totó",
    "MORRO DA CONCEICAO": "Morro da Conceição", "TEJIPIO": "Tejipió", "FUNDAO": "Fundão"}


def _lista_de_bairros() -> list[dict]:
    """Bairros e distritos (Dados Recife). Se o arquivo nao estiver disponivel, devolve vazio: os mapas continuam funcionando,
    so sem a lista de bairros no balao e sem a grafia oficial (nao pode derrubar a pagina)."""
    return json.loads(BAIRROS.read_text(encoding="utf-8")) if BAIRROS is not None and BAIRROS.exists() else []


@lru_cache(maxsize=1)
def _nomes_oficiais() -> dict[str, str]:
    """chave do bairro -> nome oficial (com acento), da lista de bairros dos Dados Recife."""
    return {_chave(r["bairro"]): str(r["bairro"]) for r in _lista_de_bairros()}


def nome_do_bairro(nome) -> str | None:
    """Nome do bairro bem escrito: o oficial quando existe; senao, o do cadastro com a capitalizacao corrigida."""
    if nome is None or pd.isna(nome) or not str(nome).strip():
        return None
    chave = _chave(nome)
    return ACENTOS.get(chave) or _nomes_oficiais().get(chave) or _nome_proprio(nome)


def _bairros_por_distrito() -> tuple[dict[str, str], dict[str, list[str]]]:
    """(codigo -> 'DS I', codigo -> bairros do distrito), a partir da lista de bairros dos Dados Recife."""
    nomes: dict[str, str] = {}
    bairros: dict[str, list[str]] = {}
    for r in _lista_de_bairros():
        cod = f"{int(r['distrito_sanitario']):02d}"
        nomes[cod] = r["descricao_distrito"]
        bairros.setdefault(cod, []).append(nome_do_bairro(r["bairro"]))
    return nomes, {c: sorted(b) for c, b in bairros.items()}


def _camada_texto(dados: pd.DataFrame, coluna: str, tamanho: int, deslocamento: int = 0) -> pdk.Layer:
    """Rotulos de texto legiveis sobre o mapa claro (fundo branco translucido). dados: longitude, latitude e a coluna do texto.

    O TextLayer so desenha ASCII por padrao (acentos somem: "Sao Jose"), e o pydeck so aceita o conjunto de caracteres como
    expressao JavaScript: por isso passamos um texto entre aspas com os caracteres usados (sem aspas, barra e crase).
    `character_set="auto"` nao serve: apaga todos os rotulos.
    """
    usados = set("".join(dados[coluna].astype(str))) | {chr(c) for c in range(32, 127)}
    conjunto = "".join(sorted(usados - set(chr(34) + chr(39) + chr(92) + chr(96))))
    return pdk.Layer("TextLayer", dados, pickable=False, get_position=["longitude", "latitude"], get_text=coluna,
                     get_size=tamanho, get_color=COR_TEXTO, get_pixel_offset=[0, deslocamento],
                     background=True, get_background_color=[255, 255, 255, 215], background_padding=[3, 1],
                     character_set=chr(34) + conjunto + chr(34))


def _sem_sobreposicao(rotulos: pd.DataFrame, coluna: str, zoom: float, peso: str = "peso", fonte_px: int = 11) -> pd.DataFrame:
    """Escolhe quais nomes mostrar para nenhum cobrir outro no zoom informado (mais importantes primeiro).

    Aproxima cada rotulo por um retangulo em pixels (largura pelo numero de letras) e descarta o que bate num ja escolhido.
    A escolha vale para o zoom inicial do mapa; com filtro por distrito o mapa aproxima e cabem mais nomes.
    """
    graus_por_px = 360 / (512 * 2 ** zoom)                       # grau de longitude por pixel (tiles de 512 px)
    escolhidos: list[int] = []
    caixas: list[tuple[float, float, float, float]] = []         # centro x, centro y, largura, altura (px)
    for i, linha in rotulos.sort_values(peso, ascending=False).iterrows():
        x = float(linha["longitude"]) / graus_por_px
        y = float(linha["latitude"]) / (graus_por_px * math.cos(math.radians(float(linha["latitude"]))))
        w, h = 0.62 * fonte_px * len(str(linha[coluna])) + 10, fonte_px * 2.2
        if all(abs(x - cx) >= (w + cw) / 2 or abs(y - cy) >= (h + ch) / 2 for cx, cy, cw, ch in caixas):
            caixas.append((x, y, w, h))
            escolhidos.append(i)
    return rotulos.loc[escolhidos]


def _geo() -> dict:
    return json.loads(GEOJSON.read_text(encoding="utf-8"))


def _codigo(feature: dict) -> str:
    return f"{int(feature['properties']['cdistscodi']):02d}"


def mapa_distritos(df: pd.DataFrame, valor: str, rotulo: str, formato: str = "{:.1f}%", altura: int = 360,
                   selecionados: list[str] | None = None) -> pdk.Deck:
    """df: colunas `distrito` ('01'..'08'), `valor`, e opcional `ok` (n suficiente). Distritos sem n ficam cinza.
    `selecionados`: se informado, so esses distritos ficam coloridos (os demais apagados) e o mapa aproxima deles."""
    geo = _geo()
    _, bairros = _bairros_por_distrito()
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
        if cod in bairros:
            f["properties"]["rotulo"] += f"\nBairros: {', '.join(bairros[cod])}"
    camada = pdk.Layer("GeoJsonLayer", geo, pickable=True, stroked=True, filled=True, get_fill_color="properties.cor",
                       get_line_color=[255, 255, 255], line_width_min_pixels=1, auto_highlight=True)
    rotulos = []
    for f in geo["features"]:
        lat, lon = _centro(_pontos(f["geometry"]))
        rotulos.append({"latitude": lat, "longitude": lon, "texto": f"Distrito {int(_codigo(f))}"})   # numero arabico: mais facil de ler que DS IV
    texto = _camada_texto(pd.DataFrame(rotulos), "texto", 14)
    return pdk.Deck(layers=[camada, texto], initial_view_state=_visao(escolhidos if selecionados else []),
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
    pontos["bairro"] = pontos["bairro"].map(nome_do_bairro) if "bairro" in pontos else None
    pontos["rotulo"] = (pontos["unidade"].fillna("Unidade") + " · " + pontos["bairro"].fillna("bairro n/d") + " · Distrito "
                        + pontos["distrito"].fillna("?") + "\n"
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
    # Nome de cada bairro, na posicao media das unidades dele (nao ha poligono de bairro na fonte), sem um cobrir o outro
    nomes_bairro = (pontos.dropna(subset=["bairro"]).groupby("bairro")
                    .agg(latitude=("latitude", "mean"), longitude=("longitude", "mean"), peso=("atendimentos", "sum")).reset_index())
    texto = _camada_texto(_sem_sobreposicao(nomes_bairro, "bairro", visao.zoom), "bairro", 11, deslocamento=-12)
    return pdk.Deck(layers=[fundo, camada, texto], initial_view_state=visao, tooltip={"text": "{rotulo}"}, map_style="light", height=altura)
