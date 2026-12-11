import pandas as pd
import streamlit as st

from src.app import gestao_usuarios as G
from src.core.datasource import obter_engine
from src.core.papeis import ADMIN, ANALISTA, GERENCIAR_USUARIOS, SUPER_ADMIN

usuario = st.session_state.get("usuario")
if usuario and usuario.demo:            # super admin de demonstracao: ve o aviso, nao a lista de contas (o banco tambem recusa)
    st.info("A conta de demonstração não pode criar nem alterar contas de usuário. Para cadastrar alguém, fale com a "
            "equipe EquiDados.", icon=":material/info:")
    st.stop()
if not usuario or not usuario.pode(GERENCIAR_USUARIOS):        # o banco reconfere a cada gravacao
    st.error("Somente super administradores podem gerenciar usuários.", icon=":material/lock:")
    st.stop()

engine = obter_engine("pec", "v2_importador")
ROTULO = {ANALISTA: "Analista (só consulta o painel)", ADMIN: "Admin (gerente: consulta e importa dados)",
          SUPER_ADMIN: "Super Admin (tudo: parte técnica, gestão de dados e usuários)"}

st.caption("Só quem está nesta lista, e ativo, entra no sistema. Cada alteração fica registrada com o nome de quem a fez.")

with st.form("novo_usuario", border=True, clear_on_submit=True):
    st.markdown("**Cadastrar ou alterar**")
    email = st.text_input("E-mail da conta Google", placeholder="nome@instituicao.org")
    papel = st.radio("Papel", list(ROTULO), format_func=ROTULO.get, horizontal=True)
    ativo = st.toggle("Ativo", value=True, help="Desativar impede o acesso sem apagar o histórico.")
    if st.form_submit_button("Salvar", type="primary", icon=":material/person_add:"):
        try:
            G.salvar(engine, usuario.email, email, papel, ativo)
            st.toast(f"{email.strip().lower()} salvo como {papel}" + ("" if ativo else " (inativo)"), icon=":material/check:")
        except G.UsuarioInvalido as erro:
            st.error(str(erro), icon=":material/error:")

st.subheader("Usuários")
dados = pd.DataFrame(G.listar(engine))
st.dataframe(dados.rename(columns={"email": "E-mail", "papel": "Papel", "ativo": "Ativo", "criado_em": "Cadastrado em"}),
             hide_index=True, column_config={"Cadastrado em": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm", timezone="America/Recife")},
             alt="Usuários autorizados, com papel e situação")
