"""Consultas do app. Sempre pelas views do contrato, com o papel de leitura do banco.

Cada funcao recebe a FONTE (api, mock ou pec) como texto, que entra na chave do cache:
trocar de fonte nunca devolve dado de outra fonte.
"""
import os

import pandas as pd
import streamlit as st
from sqlalchemy import text

from src.core import conciliacao as _conciliacao
from src.core import frescor as _frescor
from src.core.datasource import metadados as _metadados
from src.core.datasource import obter_engine

PAPEL_LEITURA = os.getenv("EQUIDADOS_PAPEL_LEITURA", "v2_leitura")
TTL = 600


def _periodo(alias: str = "") -> str:
    """Condicao SQL do periodo (datas em :ini e :fim, ambas inclusivas). Sem datas (None), nao filtra nada."""
    c = f"{alias}." if alias else ""
    return (f"(CAST(:ini AS date) IS NULL OR {c}data_atendimento >= CAST(:ini AS date)) "
            f"AND (CAST(:fim AS date) IS NULL OR {c}data_atendimento <= CAST(:fim AS date))")


def _ler(fonte: str, sql: str, **params) -> pd.DataFrame:
    with obter_engine(fonte, PAPEL_LEITURA).connect() as con:
        return pd.read_sql(text(sql), con, params=params)


@st.cache_data(ttl=TTL, show_spinner=False)
def metadados(fonte: str) -> dict:
    return _metadados(fonte)


@st.cache_data(ttl=TTL, show_spinner=False)
def total_atendimentos(fonte: str) -> int:
    return int(_ler(fonte, "SELECT count(*) AS n FROM v_atendimentos")["n"][0])


@st.cache_data(ttl=TTL, show_spinner=False)
def intervalo_datas(fonte: str):
    """(primeira, ultima) data de atendimento da fonte, ou None se nao ha atendimentos. Limites do filtro de periodo."""
    d = _ler(fonte, "SELECT min(data_atendimento) AS ini, max(data_atendimento) AS fim FROM v_atendimentos").iloc[0]
    return None if pd.isna(d["ini"]) else (d["ini"], d["fim"])


# ---------------------------------------------------------------- contexto estrutural (todas as fontes)
@st.cache_data(ttl=TTL, show_spinner=False)
def territorio(fonte: str) -> dict:
    d = _ler(fonte, """
        SELECT (SELECT count(*) FROM unidade_saude) AS unidades,
               (SELECT count(*) FROM unidade_saude WHERE distrito_sanitario_codigo IS NULL) AS unidades_sem_distrito,
               (SELECT count(*) FROM equipe_saude) AS equipes,
               (SELECT count(*) FROM v_equipes WHERE tipo_equipe LIKE 'ESF%' AND data_desativacao IS NULL
                   AND distrito_sanitario_codigo IS NOT NULL) AS esf_ativas,
               (SELECT count(*) FROM distrito_sanitario) AS distritos""")
    return {k: int(v) for k, v in d.iloc[0].items()}


@st.cache_data(ttl=TTL, show_spinner=False)
def unidades_por_distrito(fonte: str) -> pd.DataFrame:
    return _ler(fonte, """
        SELECT d.codigo AS distrito, count(u.cnes) AS unidades
        FROM distrito_sanitario d LEFT JOIN unidade_saude u ON u.distrito_sanitario_codigo = d.codigo
        GROUP BY d.codigo ORDER BY d.codigo""")


@st.cache_data(ttl=TTL, show_spinner=False)
def equipes_por_tipo(fonte: str) -> pd.DataFrame:
    return _ler(fonte, """
        SELECT split_part(tipo_equipe, ' - ', 1) AS tipo, count(*) AS equipes
        FROM equipe_saude GROUP BY 1 ORDER BY 2 DESC""")


@st.cache_data(ttl=TTL, show_spinner=False)
def censo_raca(fonte: str) -> pd.DataFrame:
    return _ler(fonte, "SELECT raca_cor, populacao, ano FROM censo_raca_cor ORDER BY populacao DESC")


@st.cache_data(ttl=TTL, show_spinner=False)
def censo_deficiencia(fonte: str) -> pd.DataFrame:
    return _ler(fonte, "SELECT tipo_dificuldade, populacao, ano, e_total FROM censo_deficiencia ORDER BY e_total DESC, populacao DESC")


@st.cache_data(ttl=TTL, show_spinner=False)
def unidades_sem_distrito(fonte: str) -> pd.DataFrame:
    return _ler(fonte, """
        SELECT cnes, COALESCE(nome_fantasia, nome_empresarial) AS unidade, tipo_estabelecimento, bairro
        FROM unidade_saude WHERE distrito_sanitario_codigo IS NULL ORDER BY tipo_estabelecimento, unidade""")


# ---------------------------------------------------------------- equidade e qualidade do cadastro
# Definicoes (alinhadas as visoes da Etapa 04):
#   perguntou_X  = campo "deseja informar" preenchido (Sim OU Nao): a equipe PERGUNTOU
#   recusou_X    = deseja informar = Nao   (resposta valida, nao e falta de preenchimento)
#   orientacao e genero so valem para idade >= 10
_AGREGADOS = """
    count(*)                                                         AS atendimentos,
    count(raca_cor)                                                  AS perguntou_raca,
    count(deficiencia_tipo)                                          AS perguntou_deficiencia,
    count(*) FILTER (WHERE idade >= 10)                              AS atendimentos_10_mais,
    count(deseja_informar_orientacao_sexual) FILTER (WHERE idade >= 10)  AS perguntou_orientacao,
    count(*) FILTER (WHERE idade >= 10 AND NOT deseja_informar_orientacao_sexual) AS recusou_orientacao,
    count(deseja_informar_identidade_genero) FILTER (WHERE idade >= 10)  AS perguntou_genero,
    count(*) FILTER (WHERE idade >= 10 AND NOT deseja_informar_identidade_genero) AS recusou_genero
"""


@st.cache_data(ttl=TTL, show_spinner=False)
def resumo(fonte: str, ini: str | None = None, fim: str | None = None) -> dict:
    d = _ler(fonte, f"SELECT {_AGREGADOS} FROM v_atendimentos WHERE {_periodo()}", ini=ini, fim=fim)
    return {k: int(v) for k, v in d.iloc[0].items()}


@st.cache_data(ttl=TTL, show_spinner=False)
def por_profissional(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    return _ler(fonte, f"SELECT profissional_tipo AS profissional, {_AGREGADOS} FROM v_atendimentos WHERE {_periodo()} "
                       f"GROUP BY 1 ORDER BY 1", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def por_distrito(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    return _ler(fonte, f"""
        SELECT distrito_sanitario_codigo AS distrito, {_AGREGADOS},
               count(raca_cor) FILTER (WHERE raca_cor IN ('Preta', 'Parda')) AS pretos_pardos,
               count(*) FILTER (WHERE deficiencia_tipo IS NOT NULL AND deficiencia_tipo <> 'Nenhuma' AND idade >= 2) AS com_deficiencia,
               count(*) FILTER (WHERE deficiencia_tipo IS NOT NULL AND idade >= 2) AS deficiencia_base,
               count(*) FILTER (WHERE orientacao_sexual IS NOT NULL AND orientacao_sexual <> 'Heterossexual') AS lgb_ou_outra,
               count(*) FILTER (WHERE identidade_genero IN ('Homem transgênero', 'Mulher transgênero', 'Travesti', 'Não-Binário'))
                   AS trans_ou_nb
        FROM v_atendimentos WHERE distrito_sanitario_codigo IS NOT NULL AND {_periodo()} GROUP BY 1 ORDER BY 1""", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def raca_por_distrito(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    return _ler(fonte, f"""
        SELECT distrito_sanitario_codigo AS distrito, raca_cor, count(*) AS registros
        FROM v_atendimentos WHERE raca_cor IS NOT NULL AND distrito_sanitario_codigo IS NOT NULL AND {_periodo()}
        GROUP BY 1, 2 ORDER BY 1, 2""", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def evolucao_mensal(fonte: str, profissional: str | None = None, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    return _ler(fonte, f"""
        SELECT to_char(date_trunc('month', data_atendimento), 'YYYY-MM') AS mes, {_AGREGADOS}
        FROM v_atendimentos WHERE (CAST(:p AS text) IS NULL OR profissional_tipo = :p) AND {_periodo()}
        GROUP BY 1 ORDER BY 1""", p=profissional, ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def distribuicao_categoria(fonte: str, coluna: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    if coluna not in {"identidade_genero", "orientacao_sexual", "raca_cor"}:
        raise ValueError(coluna)
    return _ler(fonte, f"SELECT {coluna} AS categoria, count(*) AS registros FROM v_atendimentos "
                       f"WHERE {coluna} IS NOT NULL AND {_periodo()} GROUP BY 1 ORDER BY 2 DESC", ini=ini, fim=fim)


# ---------------------------------------------------------------- equipes
@st.cache_data(ttl=TTL, show_spinner=False)
def equipes(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    """Equipes ESF com atendimentos. Sem periodo: vw_completude_por_equipe. Com periodo: as mesmas colunas, calculadas no periodo."""
    if ini is not None or fim is not None:
        return _equipes_no_periodo(fonte, ini, fim)
    return _ler(fonte, """
        SELECT codigo_equipe, nome_equipe, cnes_unidade, unidade, distrito_sanitario_codigo AS distrito,
               total_atendimentos, atendimentos_com_10_anos_ou_mais AS atendimentos_10_mais,
               completude_raca_cor_pct, completude_deficiencia_pct,
               taxa_pergunta_orientacao_10_mais_pct, taxa_pergunta_identidade_genero_10_mais_pct,
               fn_classificar_completude(completude_raca_cor_pct) AS faixa_raca_cor,
               data_ultimo_atendimento
        FROM vw_completude_por_equipe
        WHERE total_atendimentos > 0 AND tipo_equipe LIKE 'ESF%' AND distrito_sanitario_codigo IS NOT NULL""")


def _equipes_no_periodo(fonte: str, ini: str | None, fim: str | None) -> pd.DataFrame:
    """Mesmas colunas e regras de vw_completude_por_equipe (taxas arredondadas a 1 casa), so com os atendimentos do periodo."""
    return _ler(fonte, f"""
        WITH x AS (
            SELECT e.codigo_equipe, e.nome_equipe, e.cnes_unidade, e.unidade, e.distrito_sanitario_codigo AS distrito,
                   count(*) AS total_atendimentos,
                   count(*) FILTER (WHERE a.idade >= 10) AS atendimentos_10_mais,
                   round(100.0 * count(a.raca_cor) / count(*), 1) AS completude_raca_cor_pct,
                   round(100.0 * count(a.deficiencia_tipo) / count(*), 1) AS completude_deficiencia_pct,
                   round(100.0 * count(a.deseja_informar_orientacao_sexual) FILTER (WHERE a.idade >= 10)
                         / NULLIF(count(*) FILTER (WHERE a.idade >= 10), 0), 1) AS taxa_pergunta_orientacao_10_mais_pct,
                   round(100.0 * count(a.deseja_informar_identidade_genero) FILTER (WHERE a.idade >= 10)
                         / NULLIF(count(*) FILTER (WHERE a.idade >= 10), 0), 1) AS taxa_pergunta_identidade_genero_10_mais_pct,
                   max(a.data_atendimento) AS data_ultimo_atendimento
            FROM v_atendimentos a JOIN v_equipes e ON e.codigo_equipe = a.codigo_equipe
            WHERE e.tipo_equipe LIKE 'ESF%' AND e.distrito_sanitario_codigo IS NOT NULL AND {_periodo("a")}
            GROUP BY e.codigo_equipe, e.nome_equipe, e.cnes_unidade, e.unidade, e.distrito_sanitario_codigo)
        SELECT codigo_equipe, nome_equipe, cnes_unidade, unidade, distrito, total_atendimentos, atendimentos_10_mais,
               completude_raca_cor_pct, completude_deficiencia_pct, taxa_pergunta_orientacao_10_mais_pct,
               taxa_pergunta_identidade_genero_10_mais_pct, fn_classificar_completude(completude_raca_cor_pct) AS faixa_raca_cor,
               data_ultimo_atendimento
        FROM x""", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def unidades_mapa(fonte: str) -> pd.DataFrame:
    """Unidades com coordenadas (CNES) e numero de equipes ESF ativas. So cadastro: nada de atendimento."""
    return _ler(fonte, """
        SELECT cnes, unidade, bairro, distrito_sanitario_codigo AS distrito, latitude, longitude, equipes_esf
        FROM v_unidades_mapa ORDER BY distrito_sanitario_codigo, unidade""")


@st.cache_data(ttl=TTL, show_spinner=False)
def equipe_mensal(fonte: str, codigo_equipe: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    return _ler(fonte, f"""
        SELECT to_char(date_trunc('month', data_atendimento), 'YYYY-MM') AS mes, {_AGREGADOS}
        FROM v_atendimentos WHERE codigo_equipe = :e AND {_periodo()} GROUP BY 1 ORDER BY 1""", e=codigo_equipe, ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def equipes_para_exemplo(fonte: str = "pec", quantas: int = 3) -> list[str]:
    """Codigos (INE) de equipes ativas do cadastro, para o exemplo de importacao ser valido de verdade."""
    d = _ler(fonte, "SELECT codigo_equipe FROM v_equipes WHERE tipo_equipe LIKE 'ESF%' AND data_desativacao IS NULL "
                    "ORDER BY codigo_equipe LIMIT :n", n=quantas)
    return d["codigo_equipe"].tolist()


@st.cache_data(ttl=TTL, show_spinner=False)
def equipes_por_profissional(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    """% de atendimentos de ACS por equipe (contexto para a tabela de equipes)."""
    return _ler(fonte, f"""
        SELECT codigo_equipe, round(100.0 * count(*) FILTER (WHERE profissional_tipo = 'ACS') / count(*), 1) AS pct_acs
        FROM v_atendimentos WHERE {_periodo()} GROUP BY 1""", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def equipe_mes(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    """Contagens por equipe ESF ativa e mes (base da pagina Estatistica: medidas, distribuicoes e correlacoes)."""
    return _ler(fonte, f"""
        SELECT a.codigo_equipe, e.nome_equipe, a.distrito_sanitario_codigo AS distrito,
               to_char(date_trunc('month', a.data_atendimento), 'YYYY-MM') AS mes, {_AGREGADOS},
               count(*) FILTER (WHERE a.profissional_tipo = 'ACS') AS atend_acs,
               count(*) FILTER (WHERE a.idade >= 60) AS atend_idosos
        FROM v_atendimentos a JOIN v_equipes e ON e.codigo_equipe = a.codigo_equipe
        WHERE e.tipo_equipe LIKE 'ESF%' AND a.distrito_sanitario_codigo IS NOT NULL AND {_periodo("a")}
        GROUP BY 1, 2, 3, 4 ORDER BY 1, 4""", ini=ini, fim=fim)


@st.cache_data(ttl=TTL, show_spinner=False)
def atendimentos_para_validacao(fonte: str) -> pd.DataFrame:
    """Colunas minimas de v_atendimentos para a validacao estatistica (nivel de pessoa/atendimento)."""
    return _ler(fonte, """
        SELECT idade, raca_cor, deficiencia_tipo, deseja_informar_orientacao_sexual, orientacao_sexual,
               deseja_informar_identidade_genero, identidade_genero
        FROM v_atendimentos""")


# ---------------------------------------------------------------- ML
@st.cache_data(ttl=TTL, show_spinner=False)
def ml_execucao(fonte: str) -> dict | None:
    d = _ler(fonte, "SELECT * FROM app.ml_execucao WHERE fonte = :f ORDER BY id_execucao DESC LIMIT 1", f=fonte)
    return None if d.empty else d.iloc[0].to_dict()


@st.cache_data(ttl=TTL, show_spinner=False)
def ml_predicoes(fonte: str, id_execucao: int) -> pd.DataFrame:
    return _ler(fonte, """
        SELECT p.posicao, p.codigo_equipe, e.nome_equipe, e.unidade, e.distrito_sanitario_codigo AS distrito,
               p.probabilidade, p.risco_alto, p.comp_ultimo
        FROM app.ml_predicao_equipe p LEFT JOIN v_equipes e ON e.codigo_equipe = p.codigo_equipe
        WHERE p.id_execucao = :i ORDER BY p.posicao""", i=id_execucao)


@st.cache_data(ttl=TTL, show_spinner=False)
def ml_kpi_justo(fonte: str, id_execucao: int) -> pd.DataFrame:
    """KPI justo de cada equipe na execucao de ML (vazio se a execucao e anterior a migracao 019)."""
    return _ler(fonte, """
        SELECT k.codigo_equipe, e.nome_equipe, e.unidade, e.distrito_sanitario_codigo AS distrito, k.atendimentos, k.meses,
               k.observado, k.esperado, k.kpi_ajustado, k.ic_baixo, k.ic_alto, k.situacao, k.posicao_bruta, k.posicao_ajustada
        FROM app.ml_kpi_equipe k LEFT JOIN v_equipes e ON e.codigo_equipe = k.codigo_equipe
        WHERE k.id_execucao = :i ORDER BY k.posicao_ajustada""", i=id_execucao)


# ---------------------------------------------------------------- atualizacao dos dados publicos
@st.cache_data(ttl=300, show_spinner=False)
def atualizacoes() -> pd.DataFrame:
    """Idade e situacao (ok | defasado | sem_registro) de cada conjunto de dados publicos."""
    with obter_engine("api", PAPEL_LEITURA).connect() as con:
        return _frescor.avaliar(_frescor.carregar_ultimas(con))


# ---------------------------------------------------------------- conciliacao com o relatorio e populacao territorial
@st.cache_data(ttl=TTL, show_spinner=False)
def conciliacao() -> pd.DataFrame:
    with obter_engine("api", PAPEL_LEITURA).connect() as con:
        return _conciliacao.para_dataframe(_conciliacao.montar(con))


@st.cache_data(ttl=TTL, show_spinner=False)
def populacao_distrito() -> pd.DataFrame:
    return _ler("api", "SELECT * FROM v_populacao_distrito ORDER BY 1")


@st.cache_data(ttl=TTL, show_spinner=False)
def equidade_distrital(fonte: str, ini: str | None = None, fim: str | None = None) -> pd.DataFrame:
    """vw_equidade_distrital (view da Etapa 04): unidades, equipes, atendimentos e raca/cor por distrito.

    Com periodo, os numeros de atendimento sao recalculados no periodo; unidades, equipes e a referencia do Censo vem da view.
    """
    if ini is None and fim is None:
        return _ler(fonte, "SELECT * FROM vw_equidade_distrital ORDER BY 1")
    return _ler(fonte, f"""
        WITH a AS (
            SELECT distrito_sanitario_codigo, count(*) AS total, count(raca_cor) AS com_raca,
                   count(*) FILTER (WHERE raca_cor IN ('Preta', 'Parda')) AS pretos_pardos,
                   count(*) FILTER (WHERE idade >= 10) AS dez_mais
            FROM v_atendimentos WHERE distrito_sanitario_codigo IS NOT NULL AND {_periodo()}
            GROUP BY distrito_sanitario_codigo)
        SELECT v.distrito_sanitario_codigo, v.total_unidades, v.total_equipes,
               COALESCE(a.total, 0) AS total_atendimentos,
               v.atendimentos_ultimos_90_dias,
               COALESCE(a.com_raca, 0) AS registros_com_raca_cor,
               round(100.0 * COALESCE(a.com_raca, 0) / NULLIF(a.total, 0), 1) AS completude_raca_cor_pct,
               round(100.0 * a.pretos_pardos / NULLIF(a.com_raca, 0), 1) AS percentual_preto_ou_pardo_observado,
               v.percentual_preto_ou_pardo_referencia,
               v.referencia_simulada,
               round(v.percentual_preto_ou_pardo_referencia - 100.0 * a.pretos_pardos / NULLIF(a.com_raca, 0), 1)
                   AS diferenca_referencia_observado_pontos_percentuais,
               COALESCE(a.dez_mais, 0) AS atendimentos_com_10_anos_ou_mais
        FROM vw_equidade_distrital v LEFT JOIN a ON a.distrito_sanitario_codigo = v.distrito_sanitario_codigo
        ORDER BY 1""", ini=ini, fim=fim)
