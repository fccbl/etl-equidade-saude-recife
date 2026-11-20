"""O verificador de pre-push reconhece corretamente as URLs do GitHub (a consulta de visibilidade em si depende da rede)."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("checar_push", Path(__file__).resolve().parents[1] / "scripts" / "checar_antes_do_push.py")
checar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checar)


@pytest.mark.parametrize("url,esperado", [
    ("https://github.com/Rodrigo300511/Equidados-v2.git", ("Rodrigo300511", "Equidados-v2")),
    ("https://github.com/Rodrigo300511/Equidados-v2", ("Rodrigo300511", "Equidados-v2")),
    ("https://github.com/Rodrigo300511/Equidados-v2/", ("Rodrigo300511", "Equidados-v2")),
    ("git@github.com:org/repo.name.git\n", ("org", "repo.name")),
    ("https://gitlab.com/x/y.git", None),
    ("", None),
])
def test_reconhece_repositorio_do_github(url, esperado):
    assert checar.repositorio_do_github(url) == esperado
