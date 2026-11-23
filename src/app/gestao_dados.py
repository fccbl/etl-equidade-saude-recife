"""Gestao de dados do schema mock (Etapa 06): CRUD de 4 tabelas, procedimentos, funcoes e triggers da Etapa 05.

Leitura: engine do papel de leitura. Escrita: SOMENTE funcoes mock.gd_* (migracao 012), que reconferem no banco que
quem pede e administrador ativo. Nenhum login da aplicacao tem INSERT/UPDATE/DELETE direto nas tabelas.
"""
from datetime import date, datetime

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError

from src.core.datasource import obter_engine

FONTE = "mock"


class DadoInvalido(Exception):
    """Pedido recusado pelo banco (sem permissao, referencia inexistente, restricao violada)."""


def leitura() -> Engine:
    return obter_engine(FONTE, "v2_leitura")


def escrita() -> Engine:
    return obter_engine(FONTE, "v2_importador")


def _mensagem(erro: Exception) -> str:
    """Mensagem do banco, mesmo quando o pandas embrulha a excecao (pandas.errors.DatabaseError)."""
    atual = erro
    while atual is not None and not isinstance(atual, DBAPIError):
        atual = atual.__cause__ or atual.__context__
    if atual is None:
        return str(erro).splitlines()[0]
    diag = getattr(atual.orig, "diag", None)
    return str((diag and diag.message_primary) or atual.orig).splitlines()[0]


def _chamar(sql: str, params: dict):
    try:
        with escrita().begin() as con:
            return con.execute(text(sql), params).scalar()
    except DBAPIError as erro:
        raise DadoInvalido(_mensagem(erro)) from erro


def _ler(sql: str, **params) -> pd.DataFrame:
    with leitura().connect() as con:
        return pd.read_sql(text(sql), con, params=params)


# ---------------------------------------------------------------- listas de apoio
def opcoes(tabela: str, coluna: str = "descricao") -> list[str]:
    if (tabela, coluna) not in {("raca_cor", "descricao"), ("orientacao_sexual", "descricao"), ("identidade_genero", "descricao"),
                                ("tipo_atendimento", "descricao"), ("tipo_profissional", "descricao"),
                                ("distrito_sanitario", "codigo"), ("atendimento", "turno_atendimento"),
                                ("deficiencia", "descricao")}:
        raise ValueError("Lista nao permitida")
    return _ler(f"SELECT DISTINCT {coluna} FROM {tabela} WHERE {coluna} IS NOT NULL ORDER BY 1")[coluna].tolist()


def codigos_unidades() -> list[str]:
    return _ler("SELECT cnes FROM unidade_saude ORDER BY cnes")["cnes"].tolist()


def codigos_equipes() -> list[str]:
    return _ler("SELECT codigo_equipe FROM equipe_saude ORDER BY codigo_equipe")["codigo_equipe"].tolist()


# ---------------------------------------------------------------- listagens (consultas fixas, sem SQL vindo da tela)
def listar_unidades(busca: str = "", limite: int = 200) -> pd.DataFrame:
    return _ler("""SELECT cnes, nome_fantasia, bairro, distrito_sanitario_codigo AS distrito, tipo_estabelecimento
                   FROM unidade_saude WHERE :b = '' OR cnes ILIKE '%' || :b || '%' OR nome_fantasia ILIKE '%' || :b || '%'
                   ORDER BY cnes LIMIT :n""", b=busca.strip(), n=limite)


def listar_equipes(busca: str = "", limite: int = 200) -> pd.DataFrame:
    return _ler("""SELECT codigo_equipe, nome_equipe, tipo_equipe, cnes_unidade, data_ativacao, data_desativacao
                   FROM equipe_saude WHERE :b = '' OR codigo_equipe ILIKE '%' || :b || '%' OR nome_equipe ILIKE '%' || :b || '%'
                   ORDER BY codigo_equipe LIMIT :n""", b=busca.strip(), n=limite)


def listar_pessoas(equipe: str = "", limite: int = 200) -> pd.DataFrame:
    return _ler("""SELECT p.id_pessoa, p.id_equipe, p.data_nascimento, p.data_coleta, rc.descricao AS raca_cor, p.tem_deficiencia,
                          p.deseja_informar_orientacao_sexual AS quer_orientacao, os.descricao AS orientacao_sexual,
                          p.deseja_informar_identidade_genero AS quer_genero, ig.descricao AS identidade_genero, p.nome_social
                   FROM pessoa p LEFT JOIN raca_cor rc USING (id_raca_cor)
                        LEFT JOIN orientacao_sexual os USING (id_orientacao_sexual)
                        LEFT JOIN identidade_genero ig USING (id_identidade_genero)
                   WHERE :e = '' OR p.id_equipe = :e ORDER BY p.id_pessoa DESC LIMIT :n""", e=equipe, n=limite)


def listar_atendimentos(equipe: str = "", limite: int = 200) -> pd.DataFrame:
    return _ler("""SELECT a.id_atendimento, a.id_pessoa, a.id_equipe, ta.descricao AS tipo_atendimento, tp.descricao AS profissional,
                          a.turno_atendimento, a.data_hora_atendimento, a.idade_no_atendimento AS idade
                   FROM atendimento a LEFT JOIN tipo_atendimento ta USING (id_tipo_atendimento)
                        LEFT JOIN tipo_profissional tp USING (id_tipo_profissional)
                   WHERE :e = '' OR a.id_equipe = :e ORDER BY a.id_atendimento DESC LIMIT :n""", e=equipe, n=limite)


def obter(tabela: str, chave) -> dict | None:
    """Uma linha para preencher o formulario de edicao."""
    consultas = {
        "unidade_saude": ("SELECT cnes, nome_fantasia, bairro, distrito_sanitario_codigo AS distrito, tipo_estabelecimento "
                          "FROM unidade_saude WHERE cnes = :k"),
        "equipe_saude": "SELECT * FROM equipe_saude WHERE codigo_equipe = :k",
        "pessoa": ("SELECT p.id_pessoa, p.id_equipe, p.data_nascimento, p.data_coleta, rc.descricao AS raca_cor, p.tem_deficiencia, "
                   "p.deseja_informar_orientacao_sexual AS quer_orientacao, os.descricao AS orientacao_sexual, "
                   "p.deseja_informar_identidade_genero AS quer_genero, ig.descricao AS identidade_genero, p.nome_social "
                   "FROM pessoa p LEFT JOIN raca_cor rc USING (id_raca_cor) LEFT JOIN orientacao_sexual os USING (id_orientacao_sexual) "
                   "LEFT JOIN identidade_genero ig USING (id_identidade_genero) WHERE p.id_pessoa = :k"),
        "atendimento": ("SELECT a.id_atendimento, a.id_pessoa, a.id_equipe, ta.descricao AS tipo_atendimento, tp.descricao AS profissional, "
                        "a.turno_atendimento, a.data_hora_atendimento, a.idade_no_atendimento AS idade FROM atendimento a "
                        "LEFT JOIN tipo_atendimento ta USING (id_tipo_atendimento) LEFT JOIN tipo_profissional tp USING (id_tipo_profissional) "
                        "WHERE a.id_atendimento = :k"),
    }
    d = _ler(consultas[tabela], k=chave)
    if d.empty:
        return None
    linha = d.iloc[0].astype(object)
    return {k: (None if pd.isna(v) else v) for k, v in linha.items()}


# ---------------------------------------------------------------- escrita (CRUD)
def salvar_unidade(admin: str, criar: bool, cnes: str, nome: str | None, bairro: str | None, distrito: str | None, tipo: str | None) -> None:
    _chamar("SELECT mock.gd_salvar_unidade(:a, :c, :cnes, :n, :b, :d, :t)",
            {"a": admin, "c": criar, "cnes": cnes, "n": nome or None, "b": bairro or None, "d": distrito, "t": tipo or None})


def excluir_unidade(admin: str, cnes: str) -> None:
    _chamar("SELECT mock.gd_excluir_unidade(:a, :k)", {"a": admin, "k": cnes})


def salvar_equipe(admin: str, criar: bool, codigo: str, nome: str | None, tipo: str | None, cnes: str | None,
                  ativacao: date | None, desativacao: date | None) -> None:
    _chamar("SELECT mock.gd_salvar_equipe(:a, :c, :cod, :n, :t, :u, :ia, :id)",
            {"a": admin, "c": criar, "cod": codigo, "n": nome or None, "t": tipo or None, "u": cnes,
             "ia": ativacao, "id": desativacao})


def excluir_equipe(admin: str, codigo: str) -> None:
    _chamar("SELECT mock.gd_excluir_equipe(:a, :k)", {"a": admin, "k": codigo})


def salvar_pessoa(admin: str, id_pessoa: int | None, equipe: str, nascimento: date | None, coleta: date | None, raca: str | None,
                  tem_deficiencia: bool | None, quer_orientacao: bool | None, orientacao: str | None,
                  quer_genero: bool | None, genero: str | None, nome_social: str | None) -> int:
    return _chamar("SELECT mock.gd_salvar_pessoa(:a, :i, :e, :n, :c, :r, :d, :qo, :o, :qg, :g, :s)",
                   {"a": admin, "i": id_pessoa, "e": equipe, "n": nascimento, "c": coleta, "r": raca, "d": tem_deficiencia,
                    "qo": quer_orientacao, "o": orientacao, "qg": quer_genero, "g": genero, "s": nome_social or None})


def excluir_pessoa(admin: str, id_pessoa: int) -> None:
    _chamar("SELECT mock.gd_excluir_pessoa(:a, :k)", {"a": admin, "k": id_pessoa})


def salvar_atendimento(admin: str, id_atendimento: int | None, pessoa: int, equipe: str, tipo: str | None, profissional: str | None,
                       turno: str | None, data_hora: datetime, idade: int | None) -> int:
    return _chamar("SELECT mock.gd_salvar_atendimento(:a, :i, :p, :e, :t, :pr, :tu, :dh, :id)",
                   {"a": admin, "i": id_atendimento, "p": pessoa, "e": equipe, "t": tipo, "pr": profissional, "tu": turno,
                    "dh": data_hora, "id": idade})


def excluir_atendimento(admin: str, id_atendimento: int) -> None:
    _chamar("SELECT mock.gd_excluir_atendimento(:a, :k)", {"a": admin, "k": id_atendimento})


# ---------------------------------------------------------------- procedimentos, funcoes e triggers
def executar_atualizar_atendimento(admin: str, id_atendimento: int, data: date | None, tipo: str | None, turno: str | None,
                                   raca: str | None, deficiencia: str | None) -> None:
    _chamar("SELECT mock.gd_executar_atualizar_atendimento(:a, :i, :d, :t, :tu, :r, :df)",
            {"a": admin, "i": id_atendimento, "d": data, "t": tipo, "tu": turno, "r": raca, "df": deficiencia})


def planejar_capacitacao(admin: str, vagas: int) -> pd.DataFrame:
    _chamar("SELECT mock.gd_executar_planejar_capacitacao(:a, :v)", {"a": admin, "v": vagas})
    return plano_capacitacao()


def plano_capacitacao() -> pd.DataFrame:
    return _ler("""SELECT distrito_sanitario_codigo AS distrito, codigo_equipe, completude_raca_cor_pct, sessoes_necessarias,
                          sessoes_alocadas, status_alocacao, gerado_em
                   FROM plano_capacitacao_equipes ORDER BY distrito_sanitario_codigo, completude_raca_cor_pct, codigo_equipe""")


def classificar_completude(pct: float) -> str:
    """fn_classificar_completude (funcao do banco); percentual fora de 0 a 100 levanta DadoInvalido."""
    try:
        with leitura().connect() as con:
            return con.execute(text("SELECT fn_classificar_completude(CAST(:p AS numeric))"), {"p": pct}).scalar()
    except DBAPIError as erro:
        raise DadoInvalido(_mensagem(erro)) from erro


def percentual_preto_pardo(distrito: str) -> float | None:
    with leitura().connect() as con:
        v = con.execute(text("SELECT fn_percentual_preto_ou_pardo_distrito(:d)"), {"d": distrito}).scalar()
    return None if v is None else float(v)


def demonstrar_trigger_menor_10(admin: str) -> dict:
    return _chamar("SELECT mock.gd_demonstrar_trigger_menor_10(:a)", {"a": admin})


def ler_auditoria(admin: str, tabela: str | None = None, limite: int = 50) -> pd.DataFrame:
    try:
        with escrita().connect() as con:
            return pd.read_sql(text("SELECT * FROM mock.gd_ler_auditoria(:a, :t, :n)"), con, params={"a": admin, "t": tabela, "n": limite})
    except (DBAPIError, pd.errors.DatabaseError) as erro:
        raise DadoInvalido(_mensagem(erro)) from erro


def equidade_distrital() -> pd.DataFrame:
    """vw_equidade_distrital (view da Etapa 04), em todas as colunas."""
    return _ler("SELECT * FROM vw_equidade_distrital ORDER BY 1")
