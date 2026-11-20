"""Catalogo dos conjuntos de dados publicos: de onde vem, como validar e quando considerar defasado.

Fonte unica de verdade para o runner de atualizacao (atualizar_api.py) e para o alerta de defasagem (core/frescor.py).
"""
from dataclasses import dataclass
from typing import Any, Callable


def _lista(x: Any) -> int:
    return len(x)


def _geojson(x: Any) -> int:
    return len(x.get("features", []))


def _bairros(x: Any) -> int:
    return len(x.get("bairros", []))


def _sidra(x: Any) -> int:
    return max(0, len(x) - 1)          # o primeiro elemento e o cabecalho


@dataclass(frozen=True)
class Dataset:
    nome: str
    descricao: str
    pasta: str                  # subpasta de data/bronze
    prefixo: str                # arquivos: <prefixo>_<AAAA-MM-DD>.json
    script: str                 # extrator em src/extract/
    contar: Callable[[Any], int]
    limite_dias: int | None     # acima disso o conjunto e considerado DEFASADO (None = nao alerta)
    depende_de: str | None = None
    queda_max: float = 0.10     # queda aceitavel de registros em relacao ao arquivo anterior


# A ordem importa: os dependentes leem o arquivo mais recente dos anteriores.
CATALOGO: list[Dataset] = [
    Dataset("cnes_estabelecimentos", "Estabelecimentos de saúde do Recife (CNES)", "cnes", "estabelecimentos_recife",
            "cnes_estabelecimentos.py", _lista, 45),
    Dataset("cnes_estabelecimentos_detalhe", "Detalhe dos estabelecimentos que atendem SUS (CNES)", "cnes",
            "estabelecimentos_detalhe_recife", "cnes_estabelecimentos_detalhe.py", _lista, 45, "cnes_estabelecimentos"),
    Dataset("cnes_equipes", "Equipes de saúde vinculadas às unidades (CNES)", "cnes", "equipes_recife",
            "cnes_equipes.py", _lista, 45, "cnes_estabelecimentos"),
    Dataset("ibge_censo_raca_cor", "População por raça/cor (Censo, SIDRA)", "ibge", "censo_raca_cor_recife",
            "ibge_censo_raca_cor.py", _sidra, 365),
    Dataset("ibge_censo_deficiencia", "Pessoas com deficiência por tipo (Censo, SIDRA)", "ibge",
            "censo_deficiencia_tipo_recife", "ibge_censo_deficiencia.py", _sidra, 365),
    Dataset("ibge_censo_bairros", "Censo 2022 por bairro: população por Distrito Sanitário (IBGE)", "ibge", "censo_bairros_recife",
            "ibge_censo_bairros.py", _bairros, 365),
    Dataset("dados_recife_distritos_geometria", "Limites dos Distritos Sanitários (Dados Recife)", "dados_recife",
            "distritos_sanitarios", "dados_recife_distritos_geometria.py", _geojson, 365),
    Dataset("dados_recife_distritos_bairros", "Bairros por Distrito Sanitário (Dados Recife)", "dados_recife",
            "distritos_bairros", "dados_recife_distritos_bairros.py", _lista, 365),
]
POR_NOME = {d.nome: d for d in CATALOGO}
