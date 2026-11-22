"""O mock e removivel: nada do app de producao importa src.mock_service (so a pagina Validacao, do modulo academico, e os jobs
de geracao). Se este teste falhar, alguem acoplou o app ao mock e a versao final deixa de poder apagar src/mock_service."""
import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PERMITIDOS = {"src/app/paginas/validacao.py", "src/app/dashboard_legado.py"}      # modulo academico e legado


def _importa_mock(arquivo: Path) -> bool:
    for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
        if isinstance(no, ast.ImportFrom) and (no.module or "").startswith("src.mock_service"):
            return True
        if isinstance(no, ast.Import) and any(a.name.startswith("src.mock_service") for a in no.names):
            return True
    return False


def test_app_e_core_nao_dependem_do_mock():
    donos = []
    for pasta in ("src/app", "src/core", "src/importer", "src/db"):
        for f in (RAIZ / pasta).rglob("*.py"):
            rel = f.relative_to(RAIZ).as_posix()
            if rel not in PERMITIDOS and _importa_mock(f):
                donos.append(rel)
    assert donos == [], f"importam src.mock_service: {donos}"


def test_fonte_desabilitada_na_url_cai_na_padrao(monkeypatch):
    """?fonte=mock com o mock desligado nao mostra dado sintetico: ui.fonte_atual() volta para a fonte padrao."""
    from streamlit.testing.v1 import AppTest
    monkeypatch.setenv("EQUIDADOS_FONTES", "api,pec")

    def app():
        import streamlit as st
        from src.app import ui
        st.session_state["resultado"] = ui.fonte_atual()

    at = AppTest.from_function(app)
    at.session_state["fonte"] = "mock"
    at.run()
    assert not at.exception and at.session_state["resultado"] == "api"
    at.session_state["fonte"] = "pec"
    at.run()
    assert at.session_state["resultado"] == "pec"
