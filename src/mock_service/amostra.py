"""Gera um CSV de importacao SINTETICO no formato do contrato, a partir do gerador do mock.

Serve para testar o importador e para o administrador ver o formato esperado.
NAO contem pessoas reais: todos os identificadores comecam com SINT-.
"""
import io
from pathlib import Path

import pandas as pd

from src.importer.contrato import COLUNAS
from src.mock_service.gerador import calcular_nascimento, gerar


def _sim_nao(v) -> str:
    return "" if pd.isna(v) else ("Sim" if v else "Não")


def gerar_csv_sintetico(equipes: pd.DataFrame, n_linhas: int = 300, seed: int = 2026,
                        prefixo: str = "SINT") -> bytes:
    a = gerar(equipes, "base", seed).atendimentos.head(n_linhas).copy()
    a["data_nascimento"] = calcular_nascimento(a).dt.strftime("%Y-%m-%d")
    out = pd.DataFrame({
        "id_externo_atendimento": [f"{prefixo}-A{i}" for i in a["id_atendimento"]],
        "id_externo_pessoa": [f"{prefixo}-P{i}" for i in a["id_atendimento"]],
        "codigo_equipe": a["codigo_equipe"],
        "data_hora_atendimento": a["data_hora_atendimento"].dt.strftime("%Y-%m-%d %H:%M"),
        "tipo_atendimento": a["tipo_atendimento"],
        "profissional_tipo": a["profissional_tipo"],
        "turno_atendimento": a["turno_atendimento"],
        "data_nascimento": a["data_nascimento"],
        "codigo_microarea": a["codigo_microarea"],
        "raca_cor": a["raca_cor"].fillna(""),
        "deficiencia": [("" if pd.isna(t) else ("Nenhuma" if not t else (f or ""))) for t, f in
                        zip(a["tem_deficiencia"], a["deficiencia_ficha"])],
        "deseja_informar_orientacao_sexual": a["deseja_informar_orientacao_sexual"].map(_sim_nao),
        "orientacao_sexual": a["orientacao_sexual"].fillna(""),
        "deseja_informar_identidade_genero": a["deseja_informar_identidade_genero"].map(_sim_nao),
        "identidade_genero": a["identidade_genero"].fillna(""),
        "nome_social": a["nome_social"].fillna(""),
    })[COLUNAS]
    buf = io.StringIO()
    out.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


if __name__ == "__main__":
    # Gera um CSV SINTETICO de exemplo para testar a tela "Importar dados":
    #   python -m src.mock_service.amostra --saida amostra_importacao.csv --linhas 200
    import argparse

    from sqlalchemy import text

    from src.core.datasource import obter_engine

    ap = argparse.ArgumentParser(description="Gera um CSV sintetico no formato de importacao do PEC.")
    ap.add_argument("--saida", default="amostra_importacao.csv")
    ap.add_argument("--linhas", type=int, default=200)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    with obter_engine("api", "v2_leitura").connect() as con:
        equipes = pd.read_sql(text("SELECT codigo_equipe, cnes_unidade, distrito_sanitario_codigo FROM v_equipes WHERE tipo_equipe LIKE 'ESF%' "
                                   "AND data_desativacao IS NULL AND distrito_sanitario_codigo IS NOT NULL"), con)
    Path(a.saida).write_bytes(gerar_csv_sintetico(equipes, a.linhas, a.seed))
    print(f"{a.linhas} linhas SINTETICAS (ids SINT-*) gravadas em {a.saida}")
