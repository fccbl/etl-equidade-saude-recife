"""Minimizacao de dados pessoais nos dados brutos do CNES (LGPD, principio da necessidade).

A API publica do CNES devolve, junto do cadastro do estabelecimento, o CPF do diretor clinico, e-mail e telefone.
O projeto NAO usa esses campos (sao dados pessoais) e, por isso, nao os guarda: sao removidos na extracao.
O "bronze" continua sendo o dado como veio da fonte, MENOS os campos pessoais.

Uso para limpar arquivos ja existentes:  python -m src.extract.lgpd --limpar-bronze
"""
import json
import re
import sys
from pathlib import Path

CAMPOS_PESSOAIS = ("cpfDiretorCln", "noEmail", "nuTelefone")
PADRAO_PESSOAL = re.compile(r"cpf|mail|telefone|fone|fax|celular", re.I)
PESSOA_FISICA = "1"                      # tpPessoa: no CNES, estabelecimento de pessoa fisica guarda o CPF no campo cnpj


def minimizar(registro: dict) -> dict:
    """Copia do registro sem campos pessoais. O campo cnpj so e removido se guardar CPF (pessoa fisica)."""
    limpo = {k: v for k, v in registro.items() if k not in CAMPOS_PESSOAIS and not PADRAO_PESSOAL.search(k)}
    doc = re.sub(r"\D", "", str(limpo.get("cnpj") or ""))
    if limpo.get("tpPessoa") == PESSOA_FISICA or len(doc) == 11:
        limpo.pop("cnpj", None)
    return limpo


def minimizar_lista(registros: list[dict]) -> list[dict]:
    return [minimizar(r) for r in registros]


def tem_dado_pessoal(registros: list[dict]) -> dict[str, int]:
    """Campos pessoais ainda preenchidos (nome do campo -> quantidade). Vazio = limpo."""
    achados: dict[str, int] = {}
    for r in registros:
        for k, v in r.items():
            if PADRAO_PESSOAL.search(k) and v not in (None, "", " "):
                achados[k] = achados.get(k, 0) + 1
    return achados


def limpar_arquivo(caminho: Path) -> int:
    """Reescreve o arquivo JSON (lista de registros) sem campos pessoais. Devolve quantos registros foram alterados."""
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, list) or not all(isinstance(r, dict) for r in dados):
        return 0
    novos = minimizar_lista(dados)
    alterados = sum(1 for a, b in zip(dados, novos) if a != b)
    if alterados:
        caminho.write_text(json.dumps(novos, ensure_ascii=False, indent=2), encoding="utf-8")
    return alterados


if __name__ == "__main__":
    if "--limpar-bronze" not in sys.argv:
        sys.exit(__doc__)
    raiz = Path(__file__).resolve().parents[2] / "data" / "bronze" / "cnes"
    for arq in sorted(raiz.glob("*.json")):
        print(f"{arq.name}: {limpar_arquivo(arq)} registros alterados")
