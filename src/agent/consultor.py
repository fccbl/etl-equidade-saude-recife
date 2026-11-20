"""Agente de perguntas em linguagem natural sobre as views do contrato (v2).

O modelo local (Ollama) so GERA SQL. A seguranca NAO depende do modelo:
  * so SELECT, uma unica instrucao, sem comentarios;
  * so objetos da lista permitida (views e tabelas de referencia), sem funcoes perigosas;
  * executado com o papel de leitura, em transacao somente-leitura e com tempo limite;
  * resposta limitada em linhas.
O codigo de validacao e testado sem o modelo (tests/test_agente_consultor.py).
"""
import os
import re
from decimal import Decimal

from sqlalchemy import text

from src.core.datasource import obter_engine

MODELO = os.getenv("EQUIDADOS_MODELO_OLLAMA", "llama3.2")
LIMITE_LINHAS = 200
TEMPO_LIMITE_MS = 8000

OBJETOS_PERMITIDOS = {
    "v_atendimentos", "v_equipes", "vw_equidade_distrital", "vw_completude_por_equipe",
    "unidade_saude", "equipe_saude", "distrito_sanitario", "censo_raca_cor", "censo_deficiencia",
}
PALAVRAS_PROIBIDAS = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy|call|do|execute|set|reset|vacuum|"
    r"pg_[a-z_]+|information_schema|log_auditoria|usuario_papel|import_lote|import_staging|dblink|lo_[a-z_]+)\b", re.I)
FUNCOES_PROIBIDAS = re.compile(r"\b(pg_sleep|set_config|current_setting|query_to_xml|txid_[a-z_]+)\s*\(", re.I)

SCHEMA = """
Banco PostgreSQL. Use SOMENTE estas relacoes:

v_atendimentos(id_atendimento, codigo_equipe, cnes_unidade, distrito_sanitario_codigo, data_atendimento DATE,
  tipo_atendimento, profissional_tipo, turno_atendimento, idade INT, raca_cor, deficiencia_tipo,
  deseja_informar_orientacao_sexual BOOLEAN, orientacao_sexual, deseja_informar_identidade_genero BOOLEAN,
  identidade_genero, nome_social)
v_equipes(codigo_equipe, nome_equipe, tipo_equipe, cnes_unidade, unidade, distrito_sanitario_codigo, data_ativacao, data_desativacao)
vw_equidade_distrital(distrito_sanitario_codigo, total_unidades, total_equipes, total_atendimentos,
  atendimentos_ultimos_90_dias, registros_com_raca_cor, completude_raca_cor_pct, percentual_preto_ou_pardo_observado,
  atendimentos_com_10_anos_ou_mais)
vw_completude_por_equipe(codigo_equipe, nome_equipe, unidade, distrito_sanitario_codigo, total_atendimentos,
  completude_raca_cor_pct, completude_deficiencia_pct, taxa_pergunta_orientacao_10_mais_pct,
  taxa_pergunta_identidade_genero_10_mais_pct)
unidade_saude(cnes, nome_fantasia, nome_empresarial, bairro, distrito_sanitario_codigo, tipo_estabelecimento)
equipe_saude(codigo_equipe, nome_equipe, tipo_equipe, cnes_unidade, data_ativacao, data_desativacao)
distrito_sanitario(codigo, nome)
censo_raca_cor(raca_cor, populacao, ano)
censo_deficiencia(tipo_dificuldade, populacao, ano, e_total BOOLEAN)   -- e_total = linha do total oficial; NAO some os tipos

Regras de dominio (obrigatorias):
- distrito_sanitario_codigo e texto com 2 digitos: '01'=Distrito I ... '08'=Distrito VIII.
- 'Perguntou' um campo = deseja_informar_* IS NOT NULL (Sim OU Nao). deseja_informar_* = FALSE significa que a pessoa
  recusou informar: e resposta valida, NAO e falta de preenchimento.
- Orientacao sexual e identidade de genero so valem para idade >= 10 (denominador: WHERE idade >= 10).
- raca_cor e deficiencia_tipo NULL = nao coletado. deficiencia_tipo = 'Nenhuma' = coletado, sem deficiencia.
- "Populacao negra" = raca_cor IN ('Preta','Parda').
- Pergunta sobre pessoas trans: identidade_genero IN ('Homem transgênero','Mulher transgênero','Travesti').
- Prefira TAXAS a contagens ao comparar distritos ou equipes.
- Sempre inclua LIMIT. Responda com UMA instrucao SELECT, sem explicacao.
"""


class ConsultaInsegura(Exception):
    pass


def validar_sql(sql: str) -> str:
    """Devolve o SQL normalizado ou levanta ConsultaInsegura."""
    limpo = sql.strip().strip("`").strip()
    limpo = re.sub(r"^sql\s*\n", "", limpo, flags=re.I).strip()
    limpo = limpo.rstrip(";").strip()
    if not limpo:
        raise ConsultaInsegura("Consulta vazia.")
    if ";" in limpo:
        raise ConsultaInsegura("Somente uma instrucao e permitida.")
    if "--" in limpo or "/*" in limpo:
        raise ConsultaInsegura("Comentarios nao sao permitidos.")
    if '"' in limpo:
        raise ConsultaInsegura("Identificadores entre aspas nao sao permitidos.")
    if not re.match(r"^(select|with)\b", limpo, re.I):
        raise ConsultaInsegura("Somente consultas SELECT sao permitidas.")
    if PALAVRAS_PROIBIDAS.search(limpo) or FUNCOES_PROIBIDAS.search(limpo):
        raise ConsultaInsegura("A consulta usa comandos ou objetos nao permitidos.")
    # FROM dentro de extract()/substring()/trim() nao e referencia a objeto
    sem_funcoes = re.sub(r"\b(extract|substring|trim|overlay)\s*\([^()]*\)", "", limpo, flags=re.I)
    if re.search(r"\b(from|join)\s+[\w.]+(\s+(as\s+)?\w+)?\s*,", sem_funcoes, re.I):
        raise ConsultaInsegura("Use JOIN explicito; juncao por virgula nao e permitida.")
    if re.search(r"\b(from|join)\s+\w+\.", sem_funcoes, re.I):
        raise ConsultaInsegura("Nao use schema explicito; a fonte ja esta selecionada.")
    ctes = {c.lower() for c in re.findall(r"\b(\w+)\s+as\s*\(", limpo, re.I)}
    usados = {m.lower() for m in re.findall(r"\b(?:from|join)\s+([a-z_][a-z0-9_]*)", sem_funcoes, re.I)}
    estranhos = {u for u in usados - ctes if u not in OBJETOS_PERMITIDOS}
    if estranhos:
        raise ConsultaInsegura(f"Objetos nao permitidos: {', '.join(sorted(estranhos))}.")
    return limpo


def _limitar(sql: str) -> str:
    return f"SELECT * FROM ({sql}) AS consulta_limitada LIMIT {LIMITE_LINHAS}"


def executar(fonte: str, sql: str) -> tuple[list[str], list[tuple]]:
    seguro = validar_sql(sql)
    with obter_engine(fonte, "v2_leitura").connect() as con:
        con.exec_driver_sql("SET TRANSACTION READ ONLY")
        con.exec_driver_sql(f"SET LOCAL statement_timeout = {TEMPO_LIMITE_MS}")
        r = con.execute(text(_limitar(seguro)))
        return list(r.keys()), [tuple(l) for l in r.fetchall()]


def formatar_numero_br(v) -> str:
    if isinstance(v, (int, Decimal)) and not isinstance(v, bool) and Decimal(v) == int(v):
        return f"{int(v):,}".replace(",", ".")
    return f"{float(v):,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_sql(pergunta: str) -> str:
    import ollama
    prompt = f"{SCHEMA}\nPergunta: {pergunta}\nSQL:"
    r = ollama.chat(model=MODELO, messages=[{"role": "user", "content": prompt}], options={"temperature": 0})
    return r["message"]["content"]


def responder(fonte: str, pergunta: str) -> dict:
    sql = gerar_sql(pergunta)
    colunas, linhas = executar(fonte, sql)
    texto = None
    if len(linhas) == 1 and len(colunas) == 1 and isinstance(linhas[0][0], (int, float, Decimal)):
        texto = f"A resposta é {formatar_numero_br(linhas[0][0])}."
    return {"sql": validar_sql(sql), "colunas": colunas, "linhas": linhas, "texto": texto}
