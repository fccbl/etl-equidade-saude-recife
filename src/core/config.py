"""Configuracao central da v2: variaveis de ambiente e registro das fontes de dados."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Fonte:
    """Uma das tres fontes selecionaveis. O nome e tambem o schema no Neon."""
    chave: str
    rotulo: str
    sintetico: bool
    descricao: str


FONTES: dict[str, Fonte] = {
    "api": Fonte("api", "Dados publicos (CNES, IBGE, Dados Recife)", False,
                 "Territorio e linha de base. Nao contem atendimentos."),
    "mock": Fonte("mock", "Simulacao (dados SINTETICOS)", True,
                  "Atendimentos simulados com proporcoes do Censo/PNS. Nao representa pessoas reais."),
    "pec": Fonte("pec", "PEC/e-SUS (importado)", False,
                 "Dado real importado pelo gerente. Sensivel (LGPD)."),
}
FONTE_PADRAO = "mock"


def database_url() -> str:
    url = os.getenv("NEON_DATABASE_URL")
    if not url:
        raise RuntimeError("Defina NEON_DATABASE_URL no .env da v2 (veja .env.example).")
    return url
