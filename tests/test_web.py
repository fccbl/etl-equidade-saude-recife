"""Tela web (web/): a chave da API nao pode ir para o repositorio e o config.js e gerado no build."""
import re
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ / "web"


def test_config_js_e_ignorado_pelo_git():
    assert "web/config.js" in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_nenhum_arquivo_da_web_tem_chave_real():
    chave = re.compile(r"eqd_[0-9a-f]{8}_[A-Za-z0-9_-]{20,}")
    for arq in WEB.iterdir():
        if arq.is_file():
            assert not chave.search(arq.read_text(encoding="utf-8")), arq.name


def test_app_js_nao_usa_innerhtml():
    """Texto vindo da API entra so por textContent (sem injecao de HTML)."""
    assert "innerHTML" not in (WEB / "app.js").read_text(encoding="utf-8")


@pytest.mark.skipif(subprocess.run(["sh", "-c", "true"], capture_output=True).returncode != 0, reason="sem sh")
def test_gerar_config_exige_variaveis_e_escreve_o_arquivo(tmp_path):
    (tmp_path / "web").mkdir()
    (tmp_path / "web" / "gerar_config.sh").write_bytes((WEB / "gerar_config.sh").read_bytes().replace(b"\r\n", b"\n"))
    sem = subprocess.run(["sh", "web/gerar_config.sh"], cwd=tmp_path, capture_output=True, env={"PATH": "/usr/bin:/bin"})
    assert sem.returncode != 0
    ok = subprocess.run(["sh", "web/gerar_config.sh"], cwd=tmp_path, capture_output=True,
                        env={"PATH": "/usr/bin:/bin", "EQUIDADOS_WEB_API_URL": "https://x.invalid", "EQUIDADOS_WEB_API_KEY": "eqd_teste"})
    assert ok.returncode == 0
    conteudo = (tmp_path / "web" / "config.js").read_text(encoding="utf-8")
    assert 'apiUrl: "https://x.invalid"' in conteudo and 'apiKey: "eqd_teste"' in conteudo
