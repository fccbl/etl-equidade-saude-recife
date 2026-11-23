"""Gestao das chaves da API.

  python -m src.api.cli criar "Tela do cliente" --por admin@exemplo.com   (mostra a chave UMA vez)
  python -m src.api.cli listar
  python -m src.api.cli revogar <prefixo>
"""
import argparse

from src.api import chaves
from src.core.datasource import obter_engine


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("criar")
    c.add_argument("nome")
    c.add_argument("--por", required=True, help="e-mail de quem cria (registro)")
    sub.add_parser("listar")
    r = sub.add_parser("revogar")
    r.add_argument("prefixo")
    a = p.parse_args(argv)
    engine = obter_engine("api", "v2_importador")
    if a.cmd == "criar":
        print("Guarde esta chave agora; ela nao sera mostrada de novo:\n" + chaves.criar(engine, a.nome, a.por))
    elif a.cmd == "listar":
        for k in chaves.listar(engine):
            print(f"{k['prefixo']}  {'ativa ' if k['ativo'] else 'revog.'}  {k['nome']}  {k['escopos']}  por {k['criado_por']}")
    else:
        print("Revogada." if chaves.revogar(engine, a.prefixo) else "Chave nao encontrada ou ja revogada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
