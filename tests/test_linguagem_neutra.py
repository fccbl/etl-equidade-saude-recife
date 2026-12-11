"""Linguagem neutra no painel: dizer o que precisa de atencao e o que esta dentro do esperado, sem "melhor" e "pior".

Pedido do Rodrigo (07/12/2026): esses termos trazem juizo e emocao para a analise. As palavras-chave do Assistente nao
aparecem na tela e podem conter "melhor"/"pior", para quem digitar assim ainda ser atendido. Sem banco.
"""
import ast
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
JUIZO = re.compile(r"\b(melhor|melhores|pior|piores|melhora\w*|piora\w*)\b", re.IGNORECASE)


def _textos_da_tela(arquivo: Path):
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
    fora = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant):                     # docstrings
            fora.add(id(no.value))
        if isinstance(no, ast.Call) and getattr(no.func, "id", None) == "Pergunta":              # palavras-chave do Assistente
            if len(no.args) > 2:
                fora.add(id(no.args[2]))
            fora.update(id(k.value) for k in no.keywords if k.arg == "palavras")
    for no in ast.walk(arvore):
        if isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in fora:
            yield no.lineno, no.value


def test_textos_do_painel_nao_usam_melhor_nem_pior():
    achados = [f"{a.relative_to(RAIZ)}:{linha} {texto[:70]!r}" for a in sorted((RAIZ / "src/app").rglob("*.py"))
               for linha, texto in _textos_da_tela(a) if JUIZO.search(texto)]
    assert not achados, achados


def test_kpi_justo_mostra_so_precisa_de_atencao_e_dentro_do_esperado():
    # O treino (ml/kpi_justo.py) grava abaixo/dentro/acima do esperado; a tela traduz para as duas situacoes neutras.
    from src.app import ui
    assert ui.SITUACAO_DO_KPI == {"abaixo do esperado": "precisa de atenção", "dentro do esperado": "dentro do esperado",
                                  "acima do esperado": "dentro do esperado"}
    textos = " ".join(t for _, t in _textos_da_tela(RAIZ / "src/app/paginas/risco.py"))
    assert "abaixo do esperado" not in textos.lower() and "acima do esperado" not in textos.lower()
