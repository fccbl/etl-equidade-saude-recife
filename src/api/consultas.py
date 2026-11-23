"""Consultas da API: so as views do contrato, com o papel de leitura, e com supressao de contagens pequenas.

Regra LGPD: celulas com menos de MIN_N atendimentos nao devolvem percentuais (null), para nao expor poucos individuos.
"""
import pandas as pd
from sqlalchemy import text

from src.core.datasource import metadados as _metadados
from src.core.datasource import obter_engine

MIN_N = 10


def _ler(fonte: str, sql: str, **params) -> pd.DataFrame:
    with obter_engine(fonte, "v2_leitura").connect() as con:
        return pd.read_sql(text(sql), con, params=params)


def registros(df: pd.DataFrame) -> list[dict]:
    return df.astype(object).where(df.notna(), None).to_dict("records")


def suprimir(df: pd.DataFrame, coluna_n: str, colunas: list[str], minimo: int = MIN_N) -> pd.DataFrame:
    """Anula `colunas` onde `coluna_n` < minimo e marca a linha como `suprimido`."""
    df = df.copy()
    pequeno = df[coluna_n] < minimo
    df[colunas] = df[colunas].astype(object)
    df.loc[pequeno, colunas] = None
    df["suprimido"] = pequeno
    return df


def fonte_info(fonte: str) -> dict:
    m = _metadados(fonte)
    return {"fonte": fonte, "rotulo": m.get("rotulo"), "sintetico": bool(m.get("sintetico")),
            "data_referencia": m.get("data_referencia")}


def territorio(fonte: str) -> dict:
    d = _ler(fonte, """
        SELECT (SELECT count(*) FROM unidade_saude) AS unidades, (SELECT count(*) FROM equipe_saude) AS equipes,
               (SELECT count(*) FROM distrito_sanitario) AS distritos""")
    return {k: int(v) for k, v in d.iloc[0].items()}


def _pct(num: str, den: str) -> str:
    return f"round(100.0 * {num} / nullif({den}, 0), 1)"


def _num(v):
    return None if pd.isna(v) else float(v)


def resumo(fonte: str) -> dict:
    d = _ler(fonte, f"""
        SELECT count(*) AS atendimentos,
               {_pct('count(raca_cor)', 'count(*)')} AS completude_raca_cor_pct,
               {_pct('count(deficiencia_tipo)', 'count(*)')} AS completude_deficiencia_pct
        FROM v_atendimentos""")
    r = d.iloc[0]
    return {"atendimentos": int(r["atendimentos"]), "completude_raca_cor_pct": _num(r["completude_raca_cor_pct"]),
            "completude_deficiencia_pct": _num(r["completude_deficiencia_pct"])}


def distritos(fonte: str) -> list[dict]:
    d = _ler(fonte, f"""
        SELECT distrito_sanitario_codigo AS distrito, count(*) AS atendimentos,
               {_pct('count(raca_cor)', 'count(*)')} AS completude_raca_cor_pct,
               {_pct('count(deficiencia_tipo)', 'count(*)')} AS completude_deficiencia_pct
        FROM v_atendimentos WHERE distrito_sanitario_codigo IS NOT NULL GROUP BY 1 ORDER BY 1""")
    return registros(suprimir(d, "atendimentos", ["completude_raca_cor_pct", "completude_deficiencia_pct"]))


def equipes(fonte: str, distrito: str | None = None) -> list[dict]:
    d = _ler(fonte, """
        SELECT codigo_equipe, nome_equipe, unidade, distrito_sanitario_codigo AS distrito, total_atendimentos AS atendimentos,
               completude_raca_cor_pct, completude_deficiencia_pct, data_ultimo_atendimento
        FROM vw_completude_por_equipe
        WHERE total_atendimentos > 0 AND tipo_equipe LIKE 'ESF%' AND distrito_sanitario_codigo IS NOT NULL
        ORDER BY distrito_sanitario_codigo, codigo_equipe""")
    if distrito is not None:
        d = d[d["distrito"] == distrito]
    return registros(suprimir(d, "atendimentos", ["completude_raca_cor_pct", "completude_deficiencia_pct"]))


def risco(fonte: str) -> dict | None:
    """Ultima execucao do modelo de risco de baixo preenchimento e a lista de equipes."""
    ex = _ler(fonte, "SELECT * FROM app.ml_execucao WHERE fonte = :f ORDER BY id_execucao DESC LIMIT 1", f=fonte)
    if ex.empty:
        return None
    id_execucao = int(ex.iloc[0]["id_execucao"])
    pred = _ler(fonte, """
        SELECT p.posicao, p.codigo_equipe, eq.nome_equipe, eq.unidade, eq.distrito_sanitario_codigo AS distrito,
               p.probabilidade, p.risco_alto
        FROM app.ml_predicao_equipe p LEFT JOIN v_equipes eq ON eq.codigo_equipe = p.codigo_equipe
        WHERE p.id_execucao = :i ORDER BY p.posicao""", i=id_execucao)
    return {"id_execucao": id_execucao, "equipes": registros(pred)}


def atualizacoes() -> list[dict]:
    from src.core import frescor
    with obter_engine("api", "v2_leitura").connect() as con:
        d = frescor.avaliar(frescor.carregar_ultimas(con))
    return registros(d)
