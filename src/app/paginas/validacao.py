import altair as alt
import pandas as pd
import streamlit as st

from params import modelo_aula09 as P
from src.app import dados, ui
from src.app.estatistica import formatar_dec, formatar_int
from src.mock_service.validacao import preparar_da_view, validar, validar_negra_por_distrito

fonte = ui.fonte_atual()
ui.exigir_atendimentos(fonte)

st.caption("Os dados reproduzem as proporções de referência (PNS 2019, Censo 2022, Spizzirri et al. 2021)? Por categoria: "
           "estimativa, intervalo de Wilson, teste z e tolerância; por variável: qui-quadrado de aderência.")
if fonte != "mock":
    st.info("Esta comparação foi pensada para os **dados estatísticos**, que devem reproduzir as referências. Em dado real, quem busca "
            "atendimento na Atenção Básica **não** é igual à população residente: diferenças aqui são informação, não erro.",
            icon=":material/info:", title="Leia com cuidado")

confianca = st.segmented_control("Nível de confiança", [0.95, 0.99], default=0.95, required=True, key="val_conf",
                                 format_func=lambda c: f"{int(c * 100)}%")
testes, globais = validar(preparar_da_view(dados.atendimentos_para_validacao(fonte)), confianca=float(confianca))

territorial = dados.metadados(fonte).get("cenario") == "base_territorial"
if territorial:
    st.info("Neste cenário a raça/cor de cada distrito segue o Censo 2022 por bairro, e não a proporção do Recife inteiro. "
            "Por isso o teste municipal de raça/cor não se aplica (a mistura dos distritos depende de onde há equipes) e é trocado pelo "
            "teste **por distrito**, mais abaixo.", icon=":material/map:", title="Cenário territorial")
    testes = testes[testes["variavel"] != "Raça/cor"]
    globais = globais[globais["variavel"] != "Raça/cor"]

fora = testes[~testes["dentro_tolerancia"]]
rejeitados = int((testes["p_valor"] < 1 - confianca).sum())
esperado_acaso = len(testes) * (1 - confianca)
with st.container(horizontal=True):
    st.metric("Testes por categoria", len(testes), border=True)
    st.metric("Fora da tolerância", len(fora), border=True,
              help="Referência ≥ 5%: diferença de até 1 p.p. Referência < 5%: a referência deve estar dentro do IC.")
    st.metric("Rejeições de H₀", rejeitados, border=True,
              help=f"Só pelo acaso, esperam-se cerca de {formatar_dec(esperado_acaso, 1)} em {len(testes)} testes.")
    st.metric("Registros analisados", formatar_int(len(dados.atendimentos_para_validacao(fonte))), border=True)

st.warning("Com n grande, qualquer diferença minúscula vira \"significativa\" (aula 10). Por isso a tabela mostra a diferença em "
           "**pontos percentuais** ao lado do p-valor, e a decisão de tolerância usa a diferença prática.", icon=":material/balance:",
           title="Significativo não é o mesmo que importante")

st.subheader("Por categoria")
tabela = testes.assign(
    referencia=100 * testes["referencia"], estimativa=100 * testes["estimativa"],
    IC=[f"{100 * a:.2f}% a {100 * b:.2f}%".replace(".", ",") for a, b in zip(testes["ic_baixo"], testes["ic_alto"])],
    status=testes["dentro_tolerancia"].map({True: "Dentro", False: "Fora"}))
st.dataframe(
    tabela[["variavel", "categoria", "referencia", "estimativa", "dif_pp", "IC", "n", "p_valor", "status"]].rename(columns={
        "variavel": "Variável", "categoria": "Categoria", "referencia": "Referência", "estimativa": "Estimativa",
        "dif_pp": "Diferença (p.p.)", "p_valor": "p-valor", "status": "Tolerância"}),
    hide_index=True, alt="Resultado dos testes por categoria: referência, estimativa, diferença, intervalo, n, p-valor e tolerância",
    column_config={"Referência": st.column_config.NumberColumn(format="%.3f%%"), "Estimativa": st.column_config.NumberColumn(format="%.3f%%"),
                   "Diferença (p.p.)": st.column_config.NumberColumn(format="%+.3f"), "p-valor": st.column_config.NumberColumn(format="%.3f"),
                   "n": st.column_config.NumberColumn(format="%d")})
st.download_button("Baixar resultados (CSV)", testes.to_csv(index=False).encode("utf-8"), f"validacao_{fonte}.csv", "text/csv",
                   icon=":material/download:")

with st.container(border=True):
    graf = testes.assign(rotulo=testes["variavel"] + " · " + testes["categoria"], status=testes["dentro_tolerancia"].map({True: "Dentro", False: "Fora"}))
    st.altair_chart(
        alt.Chart(graf).mark_bar().encode(
            y=alt.Y("rotulo:N", sort=None, title=None), x=alt.X("dif_pp:Q", title="Diferença (estimativa − referência), p.p."),
            color=alt.Color("status:N", title="Tolerância", scale=alt.Scale(domain=["Dentro", "Fora"], range=["#00796B", "#D81B60"])),
            tooltip=["variavel", "categoria", alt.Tooltip("dif_pp:Q", format="+.3f"), alt.Tooltip("p_valor:Q", format=".3f")]),
        alt="Diferença em pontos percentuais entre a estimativa e a referência de cada categoria")
    st.caption("Barras curtas = os dados estatísticos estão próximos da referência. Uma barra \"Fora\" isolada é esperada pelo acaso; várias, não.")

st.subheader("Por variável: qui-quadrado de aderência")
st.dataframe(
    globais.rename(columns={"variavel": "Variável", "qui2": "χ²", "gl": "gl", "p_valor": "p-valor", "menor_esperado": "Menor esperado",
                            "aproximacao_valida": "Esperado ≥ 5"}),
    hide_index=True, alt="Testes qui-quadrado de aderência por variável",
    column_config={"χ²": st.column_config.NumberColumn(format="%.2f"), "p-valor": st.column_config.NumberColumn(format="%.3f"),
                   "Menor esperado": st.column_config.NumberColumn(format="%.1f"), "n": st.column_config.NumberColumn(format="%d")})
st.caption("A aproximação do qui-quadrado exige esperado ≥ 5 em toda categoria (aula 10); se falhar, agrupe categorias.")

with st.expander("Referências e hipóteses usadas"):
    st.markdown(f"Parâmetros v{P.VERSAO_PARAMETROS}. Categorias sem contrapartida no Censo (TEA, Outra) ficam fora da validação de deficiência.")
    st.table({"Hipótese": list(P.HIPOTESES), "Descrição": [d for d, _ in P.HIPOTESES.values()]})


if territorial:
    st.subheader("Pretos e pardos por distrito")
    por_dist, pop = dados.por_distrito(fonte), dados.populacao_distrito()
    contagens = pd.DataFrame({"distrito": por_dist["distrito"], "k": por_dist["pretos_pardos"], "n": por_dist["perguntou_raca"]})
    referencia = {r.distrito_sanitario_codigo: r.pretos_pardos / r.com_cor_declarada for r in pop.itertuples()}
    por_distrito = validar_negra_por_distrito(contagens, referencia, confianca=float(confianca))
    st.metric("Distritos compatíveis com o Censo", f"{int(por_distrito['dentro_tolerancia'].sum())} de {len(por_distrito)}", border=True,
              help="A referência do distrito (Censo 2022 por bairro) está dentro do intervalo de confiança da estimativa.")
    st.dataframe(
        por_distrito.assign(referencia=100 * por_distrito["referencia"], estimativa=100 * por_distrito["estimativa"])
        [["categoria", "referencia", "estimativa", "dif_pp", "n", "p_valor", "dentro_tolerancia"]]
        .rename(columns={"categoria": "Distrito", "referencia": "Censo (%)", "estimativa": "Dados estatísticos (%)", "dif_pp": "Diferença (p.p.)",
                         "p_valor": "p-valor", "dentro_tolerancia": "Dentro do IC"}),
        hide_index=True, alt="Pretos e pardos por distrito: proporção do Censo 2022 e dos dados estatísticos, com diferença e p-valor",
        column_config={"Censo (%)": st.column_config.NumberColumn(format="%.1f"), "Dados estatísticos (%)": st.column_config.NumberColumn(format="%.1f"),
                       "Diferença (p.p.)": st.column_config.NumberColumn(format="%+.2f"), "p-valor": st.column_config.NumberColumn(format="%.3f")})
    st.caption("Por distrito o n é de alguns milhares: a tolerância de 1 p.p. do relatório vale para o município. Para subgrupos o critério "
               "é a referência estar dentro do intervalo de confiança.")
