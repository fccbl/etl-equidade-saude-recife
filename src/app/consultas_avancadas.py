"""As 4 consultas avancadas da Etapa 04, adaptadas ao esquema da v2 e mostradas na pagina "Consultas avancadas".

O SQL fica aqui, em texto explicito, e vai ao banco pelo papel de leitura (sem ORM). A pagina mostra o mesmo texto que roda.
  1. ANTI JOIN              equipes ativas sem atendimento na janela   (LEFT JOIN ... IS NULL)
  2. FULL OUTER JOIN        distritos do cadastro x distritos com atendimento
  3. SUBCONSULTA ESCALAR    equipes com volume acima da media das equipes
  4. SUBCONSULTA ESCALAR    distritos acima da proporcao municipal de uma categoria de raca/cor
Cada consulta recebe parametros ligados (:dias, :categorias), nunca texto colado no SQL.
"""
import pandas as pd
import streamlit as st

from src.app.dados import TTL, _ler

CATEGORIAS_RACA = ["Branca", "Preta", "Parda", "Amarela", "Indígena"]

SQL_ANTI_JOIN = """
SELECT e.codigo_equipe,
       e.nome_equipe,
       e.tipo_equipe,
       e.cnes_unidade,
       e.unidade,
       e.distrito_sanitario_codigo
FROM v_equipes e
LEFT JOIN v_atendimentos a
       ON a.codigo_equipe = e.codigo_equipe
      AND a.data_atendimento >= CURRENT_DATE - CAST(:dias AS integer)
      AND a.data_atendimento <= CURRENT_DATE
WHERE e.data_desativacao IS NULL
  AND a.id_atendimento IS NULL
ORDER BY e.distrito_sanitario_codigo, e.codigo_equipe
"""

SQL_FULL_OUTER_JOIN = """
WITH unidades_por_distrito AS (
    SELECT distrito_sanitario_codigo, COUNT(DISTINCT cnes) AS total_unidades
    FROM unidade_saude
    WHERE distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
),
atendimentos_por_distrito AS (
    SELECT distrito_sanitario_codigo, COUNT(*) AS atendimentos_na_janela
    FROM v_atendimentos
    WHERE data_atendimento >= CURRENT_DATE - CAST(:dias AS integer)
      AND data_atendimento <= CURRENT_DATE
      AND distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
)
SELECT COALESCE(u.distrito_sanitario_codigo, a.distrito_sanitario_codigo) AS distrito_sanitario_codigo,
       COALESCE(u.total_unidades, 0)       AS total_unidades,
       COALESCE(a.atendimentos_na_janela, 0) AS atendimentos_na_janela,
       CASE WHEN u.distrito_sanitario_codigo IS NULL THEN 'Somente atendimentos'
            WHEN a.distrito_sanitario_codigo IS NULL THEN 'Somente cadastro (CNES)'
            ELSE 'Cadastro (CNES) e atendimentos' END AS origem_dos_registros
FROM unidades_por_distrito u
FULL OUTER JOIN atendimentos_por_distrito a
             ON a.distrito_sanitario_codigo = u.distrito_sanitario_codigo
ORDER BY 1
"""

SQL_SUBCONSULTA_MEDIA = """
WITH atendimentos_por_equipe AS (
    SELECT codigo_equipe, COUNT(*) AS total_atendimentos
    FROM v_atendimentos
    WHERE codigo_equipe IS NOT NULL
    GROUP BY codigo_equipe
)
SELECT e.codigo_equipe,
       e.nome_equipe,
       e.unidade,
       e.distrito_sanitario_codigo,
       a.total_atendimentos,
       (SELECT ROUND(AVG(m.total_atendimentos), 1) FROM atendimentos_por_equipe m) AS media_das_equipes
FROM atendimentos_por_equipe a
JOIN v_equipes e ON e.codigo_equipe = a.codigo_equipe
WHERE a.total_atendimentos > (SELECT AVG(m.total_atendimentos) FROM atendimentos_por_equipe m)
ORDER BY a.total_atendimentos DESC, e.codigo_equipe
"""

SQL_SUBCONSULTA_PROPORCAO = """
WITH por_distrito AS (
    SELECT distrito_sanitario_codigo,
           COUNT(raca_cor) AS registros_com_raca_cor,
           COUNT(*) FILTER (WHERE raca_cor = ANY(CAST(:categorias AS text[]))) AS registros_na_categoria
    FROM v_atendimentos
    WHERE distrito_sanitario_codigo IS NOT NULL
    GROUP BY distrito_sanitario_codigo
)
SELECT distrito_sanitario_codigo,
       registros_com_raca_cor,
       registros_na_categoria,
       ROUND(100.0 * registros_na_categoria / NULLIF(registros_com_raca_cor, 0), 1) AS percentual_distrital,
       (SELECT ROUND(100.0 * COUNT(*) FILTER (WHERE raca_cor = ANY(CAST(:categorias AS text[]))) / NULLIF(COUNT(raca_cor), 0), 1)
          FROM v_atendimentos) AS percentual_municipal
FROM por_distrito
WHERE registros_com_raca_cor > 0
  AND 1.0 * registros_na_categoria / registros_com_raca_cor > (
      SELECT 1.0 * COUNT(*) FILTER (WHERE raca_cor = ANY(CAST(:categorias AS text[]))) / NULLIF(COUNT(raca_cor), 0)
      FROM v_atendimentos)
ORDER BY percentual_distrital DESC
"""


@st.cache_data(ttl=TTL, show_spinner=False)
def sem_atendimento(fonte: str, dias: int) -> pd.DataFrame:
    return _ler(fonte, SQL_ANTI_JOIN, dias=int(dias))


@st.cache_data(ttl=TTL, show_spinner=False)
def distritos_cadastro_x_atendimento(fonte: str, dias: int) -> pd.DataFrame:
    return _ler(fonte, SQL_FULL_OUTER_JOIN, dias=int(dias))


@st.cache_data(ttl=TTL, show_spinner=False)
def equipes_acima_da_media(fonte: str) -> pd.DataFrame:
    return _ler(fonte, SQL_SUBCONSULTA_MEDIA)


@st.cache_data(ttl=TTL, show_spinner=False)
def distritos_acima_da_proporcao(fonte: str, categorias: tuple[str, ...]) -> pd.DataFrame:
    return _ler(fonte, SQL_SUBCONSULTA_PROPORCAO, categorias=list(categorias))
