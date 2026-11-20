"""Defasagem dos dados publicos: a idade de cada conjunto, medida da ultima verificacao bem-sucedida.

Uso (alerta em CI/cron; sai com codigo 1 se algo estiver defasado):
    python -m src.core.frescor --verificar
"""
import sys
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import text

from src.etl.catalogo import CATALOGO

STATUS_ATUALIZADO = ("ok", "sem_mudanca")


def avaliar(ultimas: pd.DataFrame, agora: datetime | None = None) -> pd.DataFrame:
    """ultimas: colunas dataset, ultima_ok (timestamptz), ultimo_status, ultima_tentativa.
    Devolve uma linha por conjunto do catalogo com idade em dias e situacao: ok | defasado | sem_registro."""
    agora = agora or datetime.now(timezone.utc)
    por_nome = ultimas.set_index("dataset") if len(ultimas) else pd.DataFrame()
    linhas = []
    for d in CATALOGO:
        reg = por_nome.loc[d.nome] if d.nome in por_nome.index else None
        ultima_ok = None if reg is None or pd.isna(reg["ultima_ok"]) else pd.Timestamp(reg["ultima_ok"]).to_pydatetime()
        if ultima_ok is None:
            situacao, idade = "sem_registro", None
        else:
            if ultima_ok.tzinfo is None:
                ultima_ok = ultima_ok.replace(tzinfo=timezone.utc)
            idade = (agora - ultima_ok).days
            situacao = "defasado" if (d.limite_dias is not None and idade > d.limite_dias) else "ok"
        linhas.append({"dataset": d.nome, "descricao": d.descricao, "atualizado_em": ultima_ok, "idade_dias": idade,
                       "limite_dias": d.limite_dias, "situacao": situacao,
                       "ultimo_status": None if reg is None else reg["ultimo_status"],
                       "ultima_tentativa": None if reg is None else reg["ultima_tentativa"]})
    return pd.DataFrame(linhas)


SQL_ULTIMAS = """
    SELECT dataset,
           max(executado_em) FILTER (WHERE status IN ('ok', 'sem_mudanca')) AS ultima_ok,
           (array_agg(status ORDER BY executado_em DESC))[1]               AS ultimo_status,
           max(executado_em)                                               AS ultima_tentativa
    FROM app.fonte_atualizacao GROUP BY dataset"""


def carregar_ultimas(con) -> pd.DataFrame:
    return pd.read_sql(text(SQL_ULTIMAS), con)


def resumo_alerta(av: pd.DataFrame) -> str | None:
    """Texto curto do problema, ou None se esta tudo em dia."""
    ruins = av[av["situacao"].isin(["defasado", "sem_registro"])]
    if ruins.empty:
        return None
    itens = [f"{r.dataset} ({'sem registro' if r.situacao == 'sem_registro' else f'{r.idade_dias} dias, limite {r.limite_dias}'})"
             for r in ruins.itertuples()]
    return "; ".join(itens)


if __name__ == "__main__":
    from src.core.datasource import obter_engine
    with obter_engine("api", "v2_leitura").connect() as con:
        av = avaliar(carregar_ultimas(con))
    print(av[["dataset", "atualizado_em", "idade_dias", "limite_dias", "situacao", "ultimo_status"]].to_string(index=False))
    alerta = resumo_alerta(av)
    if alerta:
        print(f"\nALERTA: dados publicos defasados -> {alerta}", file=sys.stderr)
        sys.exit(1 if "--verificar" in sys.argv else 0)
    print("\nTudo em dia.")
