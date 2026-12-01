"""Gestao de dados (Etapa 06): CRUD de 4 tabelas, procedimentos, funcoes e triggers, sobre o schema mock (sinteticos)."""
from datetime import date, datetime

import pandas as pd
import streamlit as st

from src.app import gestao_dados as G
from src.core.papeis import GERENCIAR_DADOS

usuario = st.session_state.get("usuario")
if not usuario or not usuario.pode(GERENCIAR_DADOS):         # o banco reconfere a cada gravacao
    st.error("Somente super administradores podem alterar os dados.", icon=":material/lock:")
    st.stop()
admin = usuario.email

st.info("Estas telas alteram **apenas os dados estatísticos** (schema `mock`). Os dados reais (CNES, IBGE, PEC) não podem ser editados aqui. "
        "Toda gravação passa por funções do banco que conferem se você é super administrador, e as mudanças ficam no log de auditoria.",
        icon=":material/science:")

TRI = {None: "Não perguntado", True: "Sim", False: "Não"}


def tentar(acao, sucesso: str):
    """Executa a acao e mostra o resultado; devolve True se deu certo."""
    try:
        acao()
    except G.DadoInvalido as erro:
        st.error(str(erro), icon=":material/error:")
        return False
    st.toast(sucesso, icon=":material/check:")
    return True


def data_ou_none(v):
    return None if v is None or pd.isna(v) else pd.Timestamp(v).date()


def indice(lista, valor, vazio_primeiro=True):
    alvo = [None] + lista if vazio_primeiro else lista
    return alvo.index(valor) if valor in alvo else 0


def acao_crud(chave: str) -> str:
    return st.segmented_control("Ação", ["Criar", "Editar", "Excluir"], default="Criar", key=f"acao_{chave}", required=True)


# ---------------------------------------------------------------- unidades
def crud_unidades():
    busca = st.text_input("Buscar por CNES ou nome", key="b_uni")
    st.dataframe(G.listar_unidades(busca), hide_index=True, height=240, alt="Unidades de saúde do schema mock")
    acao = acao_crud("uni")
    distritos = G.opcoes("distrito_sanitario", "codigo")
    atual = None
    if acao != "Criar":
        cnes = st.selectbox("Unidade (CNES)", G.codigos_unidades(), key="sel_uni")
        atual = G.obter("unidade_saude", cnes) if cnes else None
    if acao == "Excluir":
        if atual and st.button("Excluir unidade", type="primary", icon=":material/delete:", key="del_uni"):
            if tentar(lambda: G.excluir_unidade(admin, atual["cnes"]), "Unidade excluída"):
                st.rerun()
        return
    if acao == "Editar" and not atual:
        return
    a = atual or {}
    with st.form(f"f_uni_{acao}_{a.get('cnes', '')}", border=True):
        cnes = st.text_input("CNES", value=a.get("cnes", ""), disabled=acao == "Editar")
        nome = st.text_input("Nome fantasia", value=a.get("nome_fantasia") or "")
        bairro = st.text_input("Bairro", value=a.get("bairro") or "")
        distrito = st.selectbox("Distrito sanitário", [None] + distritos, index=indice(distritos, a.get("distrito")))
        tipo = st.text_input("Tipo de estabelecimento", value=a.get("tipo_estabelecimento") or "")
        if st.form_submit_button("Salvar", type="primary", icon=":material/save:"):
            if tentar(lambda: G.salvar_unidade(admin, acao == "Criar", cnes, nome, bairro, distrito, tipo), "Unidade salva"):
                st.rerun()


# ---------------------------------------------------------------- equipes
def crud_equipes():
    busca = st.text_input("Buscar por código ou nome", key="b_eqp")
    st.dataframe(G.listar_equipes(busca), hide_index=True, height=240, alt="Equipes de saúde do schema mock")
    acao = acao_crud("eqp")
    unidades = G.codigos_unidades()
    atual = None
    if acao != "Criar":
        cod = st.selectbox("Equipe (INE)", G.codigos_equipes(), key="sel_eqp")
        atual = G.obter("equipe_saude", cod) if cod else None
    if acao == "Excluir":
        if atual and st.button("Excluir equipe", type="primary", icon=":material/delete:", key="del_eqp"):
            if tentar(lambda: G.excluir_equipe(admin, atual["codigo_equipe"]), "Equipe excluída"):
                st.rerun()
        return
    if acao == "Editar" and not atual:
        return
    a = atual or {}
    with st.form(f"f_eqp_{acao}_{a.get('codigo_equipe', '')}", border=True):
        cod = st.text_input("Código (INE)", value=a.get("codigo_equipe", ""), disabled=acao == "Editar")
        nome = st.text_input("Nome da equipe", value=a.get("nome_equipe") or "")
        tipo = st.text_input("Tipo de equipe", value=a.get("tipo_equipe") or "ESF - EQUIPE DE SAUDE DA FAMILIA")
        cnes = st.selectbox("Unidade (CNES)", [None] + unidades, index=indice(unidades, a.get("cnes_unidade")))
        ativ = st.date_input("Data de ativação", value=data_ou_none(a.get("data_ativacao")), format="DD/MM/YYYY")
        desat = st.date_input("Data de desativação", value=data_ou_none(a.get("data_desativacao")), format="DD/MM/YYYY")
        if st.form_submit_button("Salvar", type="primary", icon=":material/save:"):
            if tentar(lambda: G.salvar_equipe(admin, acao == "Criar", cod, nome, tipo, cnes, ativ, desat), "Equipe salva"):
                st.rerun()


# ---------------------------------------------------------------- pessoas
def crud_pessoas():
    equipes = G.codigos_equipes()
    filtro = st.selectbox("Filtrar por equipe", [""] + equipes, format_func=lambda e: e or "Todas", key="f_pes")
    st.dataframe(G.listar_pessoas(filtro), hide_index=True, height=240, alt="Pessoas cadastradas (mais recentes primeiro)")
    acao = acao_crud("pes")
    atual = None
    if acao != "Criar":
        id_ = st.number_input("ID da pessoa", min_value=1, step=1, key="id_pes")
        atual = G.obter("pessoa", int(id_))
        if not atual:
            st.caption("Nenhuma pessoa com este ID.")
            return
    if acao == "Excluir":
        if st.button("Excluir pessoa", type="primary", icon=":material/delete:", key="del_pes"):
            if tentar(lambda: G.excluir_pessoa(admin, int(atual["id_pessoa"])), "Pessoa excluída"):
                st.rerun()
        return
    a = atual or {}
    racas, oris, gens = G.opcoes("raca_cor"), G.opcoes("orientacao_sexual"), G.opcoes("identidade_genero")
    with st.form(f"f_pes_{acao}_{a.get('id_pessoa', '')}", border=True):
        equipe = st.selectbox("Equipe", equipes, index=equipes.index(a["id_equipe"]) if a.get("id_equipe") in equipes else 0)
        c1, c2 = st.columns(2)
        nasc = c1.date_input("Data de nascimento", value=data_ou_none(a.get("data_nascimento")) or date(1990, 1, 1),
                             min_value=date(1900, 1, 1), format="DD/MM/YYYY")
        coleta = c2.date_input("Data da coleta", value=data_ou_none(a.get("data_coleta")) or date.today(), format="DD/MM/YYYY")
        raca = st.selectbox("Raça/cor", [None] + racas, index=indice(racas, a.get("raca_cor")))
        deficiencia = st.selectbox("Tem deficiência", list(TRI), format_func=TRI.get, index=list(TRI).index(a.get("tem_deficiencia")))
        c3, c4 = st.columns(2)
        quer_o = c3.selectbox("Deseja informar orientação sexual", list(TRI), format_func=TRI.get, index=list(TRI).index(a.get("quer_orientacao")))
        ori = c3.selectbox("Orientação sexual", [None] + oris, index=indice(oris, a.get("orientacao_sexual")))
        quer_g = c4.selectbox("Deseja informar identidade de gênero", list(TRI), format_func=TRI.get, index=list(TRI).index(a.get("quer_genero")))
        gen = c4.selectbox("Identidade de gênero", [None] + gens, index=indice(gens, a.get("identidade_genero")))
        social = st.text_input("Nome social", value=a.get("nome_social") or "")
        st.caption("Para menores de 10 anos o banco apaga orientação, gênero e nome social sozinho (trigger). Veja na aba *Triggers e auditoria*.")
        if st.form_submit_button("Salvar", type="primary", icon=":material/save:"):
            alvo = None if acao == "Criar" else int(a["id_pessoa"])
            if tentar(lambda: G.salvar_pessoa(admin, alvo, equipe, nasc, coleta, raca, deficiencia, quer_o, ori, quer_g, gen, social),
                      "Pessoa salva"):
                st.rerun()


# ---------------------------------------------------------------- atendimentos
def crud_atendimentos():
    equipes = G.codigos_equipes()
    filtro = st.selectbox("Filtrar por equipe", [""] + equipes, format_func=lambda e: e or "Todas", key="f_atd")
    st.dataframe(G.listar_atendimentos(filtro), hide_index=True, height=240, alt="Atendimentos (mais recentes primeiro)")
    acao = acao_crud("atd")
    atual = None
    if acao != "Criar":
        id_ = st.number_input("ID do atendimento", min_value=1, step=1, key="id_atd")
        atual = G.obter("atendimento", int(id_))
        if not atual:
            st.caption("Nenhum atendimento com este ID.")
            return
    if acao == "Excluir":
        if st.button("Excluir atendimento", type="primary", icon=":material/delete:", key="del_atd"):
            if tentar(lambda: G.excluir_atendimento(admin, int(atual["id_atendimento"])), "Atendimento excluído"):
                st.rerun()
        return
    a = atual or {}
    tipos, profs, turnos = G.opcoes("tipo_atendimento"), G.opcoes("tipo_profissional"), G.opcoes("atendimento", "turno_atendimento")
    with st.form(f"f_atd_{acao}_{a.get('id_atendimento', '')}", border=True):
        pessoa = st.number_input("ID da pessoa", min_value=1, step=1, value=int(a.get("id_pessoa") or 1))
        equipe = st.selectbox("Equipe", equipes, index=equipes.index(a["id_equipe"]) if a.get("id_equipe") in equipes else 0)
        tipo = st.selectbox("Tipo de atendimento", [None] + tipos, index=indice(tipos, a.get("tipo_atendimento")))
        prof = st.selectbox("Profissional", [None] + profs, index=indice(profs, a.get("profissional")))
        turno = st.selectbox("Turno", [None] + turnos, index=indice(turnos, a.get("turno_atendimento")))
        c1, c2 = st.columns(2)
        dia = c1.date_input("Data", value=data_ou_none(a.get("data_hora_atendimento")) or date.today(), format="DD/MM/YYYY")
        hora = c2.time_input("Hora", value=pd.Timestamp(a["data_hora_atendimento"]).time() if a.get("data_hora_atendimento") else datetime.now().time().replace(second=0, microsecond=0))
        idade = st.number_input("Idade no atendimento", min_value=0, max_value=120, value=int(a.get("idade") or 30))
        if st.form_submit_button("Salvar", type="primary", icon=":material/save:"):
            alvo = None if acao == "Criar" else int(a["id_atendimento"])
            if tentar(lambda: G.salvar_atendimento(admin, alvo, int(pessoa), equipe, tipo, prof, turno, datetime.combine(dia, hora), int(idade)),
                      "Atendimento salvo"):
                st.rerun()


# ---------------------------------------------------------------- procedimentos
def aba_procedimentos():
    st.subheader("sp_atualizar_atendimento")
    st.caption("Atualiza data, tipo, turno, raça/cor e deficiência de um atendimento pelo ID. Campos vazios substituem por vazio, "
               "exceto a data (vazia mantém a atual).")
    with st.form("f_sp_atd", border=True):
        id_ = st.number_input("ID do atendimento", min_value=1, step=1, key="sp_id")
        c1, c2 = st.columns(2)
        data = c1.date_input("Nova data (opcional)", value=None, format="DD/MM/YYYY", key="sp_data")
        turno = c2.selectbox("Turno", [None] + G.opcoes("atendimento", "turno_atendimento"), key="sp_turno")
        tipo = c1.selectbox("Tipo de atendimento", [None] + G.opcoes("tipo_atendimento"), key="sp_tipo")
        raca = c2.selectbox("Raça/cor", [None] + G.opcoes("raca_cor"), key="sp_raca")
        defic = st.selectbox("Deficiência", [None, "Nenhuma"] + G.opcoes("deficiencia"), key="sp_def")
        if st.form_submit_button("Executar procedimento", type="primary", icon=":material/play_arrow:"):
            if tentar(lambda: G.executar_atualizar_atendimento(admin, int(id_), data, tipo, turno, raca, defic), "Procedimento executado"):
                st.success(f"Atendimento {int(id_)} atualizado. Situação atual:", icon=":material/check_circle:")
                st.dataframe(pd.DataFrame([G.obter("atendimento", int(id_))]).astype(str), hide_index=True)

    st.subheader("sp_planejar_capacitacao_com_cursor")
    st.caption("Substitui o plano de capacitação: percorre as equipes por menor completude de raça/cor e aloca sessões "
               "respeitando as vagas de cada distrito.")
    vagas = st.slider("Vagas (sessões) por distrito", 0, 30, 6)
    c1, c2 = st.columns(2)
    if c1.button("Gerar plano", type="primary", icon=":material/play_arrow:"):
        try:
            st.session_state["plano"] = G.planejar_capacitacao(admin, vagas)
        except G.DadoInvalido as erro:
            st.error(str(erro), icon=":material/error:")
    plano = st.session_state.get("plano")
    if plano is None:
        plano = G.plano_capacitacao()
    if plano.empty:
        st.caption("Nenhum plano gerado ainda.")
    else:
        k1, k2, k3 = st.columns(3)
        k1.metric("Equipes no plano", len(plano), border=True)
        k2.metric("Alocadas", int((plano["status_alocacao"] == "Alocado").sum()), border=True)
        k3.metric("Sem vagas", int((plano["status_alocacao"] != "Alocado").sum()), border=True)
        filtro = st.multiselect("Distrito", sorted(plano["distrito"].unique()), placeholder="Todos", key="pl_dist")
        st.dataframe(plano if not filtro else plano[plano["distrito"].isin(filtro)], hide_index=True,
                     column_config={"completude_raca_cor_pct": st.column_config.ProgressColumn("Raça/cor", min_value=0, max_value=100, format="%.0f%%"),
                                    "gerado_em": st.column_config.DatetimeColumn("Gerado em", format="DD/MM/YYYY HH:mm", timezone="America/Recife")},
                     alt="Plano de capacitação das equipes por distrito")


# ---------------------------------------------------------------- funcoes
def aba_funcoes():
    st.subheader("fn_classificar_completude")
    st.caption("Classifica um percentual de completude em Baixa (< 50), Moderada (< 80) ou Alta. Valores fora de 0 a 100 são recusados.")
    pct = st.number_input("Percentual de completude", value=65.0, step=5.0, key="fn_pct")
    try:
        r = G.classificar_completude(pct)
        st.metric("Faixa", r, border=True)
    except G.DadoInvalido as erro:
        st.error(str(erro), icon=":material/error:")

    st.subheader("fn_percentual_preto_ou_pardo_distrito")
    st.caption("Entre os atendimentos do distrito com raça/cor informada, qual a parcela de pretos e pardos.")
    distrito = st.selectbox("Distrito sanitário", G.opcoes("distrito_sanitario", "codigo"), key="fn_dist")
    v = G.percentual_preto_pardo(distrito)
    st.metric("Pretos ou pardos", "sem dados" if v is None else f"{v:.1f}%".replace(".", ","), border=True)


# ---------------------------------------------------------------- triggers e auditoria
def aba_triggers():
    st.subheader("Trigger: menores de 10 anos ficam fora da análise LGBTQIAPN+")
    st.caption("O botão grava uma criança de 5 anos **com** orientação, identidade de gênero e nome social preenchidos. "
               "O trigger `trg_limpar_dados_lgbtqiapn_menor_10` apaga esses campos antes de gravar. Depois a pessoa de teste é removida.")
    if st.button("Executar demonstração", type="primary", icon=":material/play_arrow:"):
        try:
            st.session_state["demo_trigger"] = G.demonstrar_trigger_menor_10(admin)
        except G.DadoInvalido as erro:
            st.error(str(erro), icon=":material/error:")
    demo = st.session_state.get("demo_trigger")
    if demo:
        campos = ["data_nascimento", "deseja_informar_orientacao_sexual", "id_orientacao_sexual",
                  "deseja_informar_identidade_genero", "id_identidade_genero", "nome_social"]
        tabela = pd.DataFrame({"Campo": campos, "Enviado": [demo["enviado"].get(c) for c in campos],
                               "Gravado pelo banco": [demo["gravado"].get(c) for c in campos]}).astype(str)
        st.dataframe(tabela, hide_index=True, alt="Valores enviados e valores gravados após o trigger")
        st.success("O trigger limpou orientação, gênero e nome social: o dado de um menor de 10 anos não é guardado.", icon=":material/verified:")

    st.subheader("Trigger de auditoria (log_auditoria)")
    st.caption("Toda criação, alteração e exclusão em unidades, equipes, pessoas e atendimentos grava a imagem anterior e a posterior. "
               "Faça uma alteração na aba *Cadastros* e atualize abaixo.")
    c1, c2 = st.columns([2, 1])
    tabela = c1.selectbox("Tabela", [None, "unidade_saude", "equipe_saude", "pessoa", "atendimento"], format_func=lambda t: t or "Todas")
    limite = c2.number_input("Linhas", 10, 500, 50, step=10)
    try:
        log = G.ler_auditoria(admin, tabela, int(limite))
    except G.DadoInvalido as erro:
        st.error(str(erro), icon=":material/error:")
        return
    if log.empty:
        st.caption("Sem registros.")
        return
    log = log.assign(dados_anteriores=log["dados_anteriores"].astype(str), dados_novos=log["dados_novos"].astype(str))
    st.dataframe(log, hide_index=True, column_config={"registrado_em": st.column_config.DatetimeColumn("Quando", format="DD/MM/YYYY HH:mm:ss", timezone="America/Recife")},
                 alt="Registros mais recentes do log de auditoria")


abas = st.tabs(["Cadastros (CRUD)", "Procedimentos", "Funções", "Triggers e auditoria"])
with abas[0]:
    tabela = st.segmented_control("Tabela", ["Unidades", "Equipes", "Pessoas", "Atendimentos"], default="Unidades", required=True, key="crud_tabela")
    {"Unidades": crud_unidades, "Equipes": crud_equipes, "Pessoas": crud_pessoas, "Atendimentos": crud_atendimentos}[tabela]()
with abas[1]:
    aba_procedimentos()
with abas[2]:
    aba_funcoes()
with abas[3]:
    aba_triggers()
