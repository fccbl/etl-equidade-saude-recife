from pathlib import Path

import streamlit as st

from src.app import ui
from src.core.config import FONTES, fontes_habilitadas
from params import modelo_aula09 as P

st.caption("Definições, fontes e limites. Leia antes de usar qualquer número do painel.")

st.subheader("Fontes de dados")
for f in (FONTES[c] for c in fontes_habilitadas()):
    with st.container(border=True):
        st.markdown(f"**{f.rotulo}**" + ("  \n:material/science: *dados sintéticos*" if f.sintetico else ""))
        st.write(f.descricao)

st.subheader("Definições")
st.markdown(ui.DEFINICOES)
st.markdown(
    "- **Menores de 10 anos**: ficam fora da análise de orientação sexual e identidade de gênero (regra da Secretaria); "
    "o banco descarta esses campos automaticamente.\n"
    "- **Comparar distritos**: sempre por taxa, com intervalo de confiança e n mínimo. Contagens absolutas refletem o tamanho do distrito.\n"
    "- **Equipes, não pessoas**: os indicadores apoiam priorização de capacitação e não avaliam profissionais.\n"
    "- **Referência racial**: o Censo 2022 é municipal. Não existe referência oficial por distrito neste painel.")

st.subheader("Como os dados estatísticos são gerados")
st.markdown(
    "Os atendimentos estatísticos sorteiam raça/cor, deficiência, orientação sexual e identidade de gênero com proporções "
    "documentadas (PNS 2019, Censo 2022, Spizzirri et al. 2021). Quem pergunta cada campo varia por equipe, distrito, tipo de "
    "profissional e mês. **Imitam proporções, não pessoas**: correlações com idade, renda ou território não existem até serem "
    "modeladas de forma explícita.")
with st.expander(f"Hipóteses do modelo (parâmetros v{P.VERSAO_PARAMETROS})"):
    st.table({"Hipótese": list(P.HIPOTESES), "Descrição": [d for d, _ in P.HIPOTESES.values()]})
    st.caption("Hipóteses sem fonte direta são os primeiros candidatos à análise de sensibilidade.")

st.subheader("Privacidade")
st.markdown("Orientação sexual e deficiência são dados pessoais sensíveis (LGPD, art. 5º, II). O importador aceita somente arquivos "
            "desidentificados e rejeita colunas de identificação. \"Não\" continua sendo uma opção sem custo para quem responde.")

st.subheader("Rastreabilidade: do que a disciplina pede ao que está no sistema")
st.table({
    "Entrega": ["Etapa 04 · esquema relacional", "Etapa 04 · índices", "Etapa 04 · visões", "Etapa 04 · funções",
                "Etapa 04 · procedimentos", "Etapa 04 · triggers", "Aula 9 · base proxy", "Aula 9/10 · validação estatística"],
    "Onde está": ["migrações 002 (contrato, FKs e CHECKs)", "migrações 002 e 003 (data, equipe e data)",
                  "vw_equidade_distrital, vw_completude_por_equipe (003)", "fn_classificar_completude, fn_percentual_preto_ou_pardo_distrito (003)",
                  "sp_atualizar_atendimento, sp_planejar_capacitacao_com_cursor (003)",
                  "trg_limpar_dados_lgbtqiapn_menor_10 (regra de idade) e auditoria em log_auditoria (003)",
                  "params/modelo_aula09.py e src/mock_service/", "página Validação e src/mock_service/validacao.py"],
    "Diferença em relação ao original": ["FKs para distrito e categorias; modelo pessoa/atendimento", "(data, distrito) vira derivado do território",
                                         "leem v_atendimentos; taxa de pergunta no lugar de \"Sim\"", "sem mudança de regra (faixas 50% e 80%)",
                                         "operam no modelo normalizado", "idade pela data de nascimento", "H9 acrescentada; 5 cenários",
                                         "diferença em p.p. junto do p-valor"]})

pasta = Path(__file__).resolve().parents[3] / "validacao"
with st.expander("Scripts do relatório de validação (originais, sem alteração)"):
    st.caption("Material original do relatório \"Validação dos dados sintéticos\". Rodavam na branch `ajuste-proporcoes-aula9` do Neon da v1.")
    for arq in sorted(pasta.glob("0*.*")):
        st.download_button(arq.name, arq.read_bytes(), arq.name, key=f"dl_{arq.name}", icon=":material/download:")
