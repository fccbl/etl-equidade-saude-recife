"""Gestao das chaves da API.

  python -m src.api.cli criar "Tela do cliente" --por admin@exemplo.com   (mostra a chave UMA vez)
  python -m src.api.cli criar "Carga PEC" --por admin@exemplo.com --importar-como admin@exemplo.com
        (chave que tambem importa lotes, em nome desse administrador)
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
    c.add_argument("--importar-como", metavar="EMAIL", help="adiciona o escopo importar, agindo em nome deste administrador")
    sub.add_parser("listar")
    r = sub.add_parser("revogar")
    r.add_argument("prefixo")
    a = p.parse_args(argv)
    engine = obter_engine("api", "v2_importador")
    if a.cmd == "criar":
        escopos = (chaves.ESCOPO_LEITURA, chaves.ESCOPO_IMPORTAR) if a.importar_como else (chaves.ESCOPO_LEITURA,)
        try:
            chave = chaves.criar(engine, a.nome, a.por, escopos, a.importar_como)
        except ValueError as erro:
            print(f"Erro: {erro}")
            return 1
        print("Guarde esta chave agora; ela nao sera mostrada de novo:\n" + chave)
    elif a.cmd == "listar":
        for k in chaves.listar(engine):
            print(f"{k['prefixo']}  {'ativa ' if k['ativo'] else 'revog.'}  {k['nome']}  {k['escopos']}  por {k['criado_por']}"
                  + (f"  importa como {k['usuario_email']}" if k.get("usuario_email") else ""))
    else:
        print("Revogada." if chaves.revogar(engine, a.prefixo) else "Chave nao encontrada ou ja revogada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
