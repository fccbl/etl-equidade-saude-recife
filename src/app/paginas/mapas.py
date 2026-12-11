"""Mapas: por distrito sanitario (indicador a escolha) e por unidade de saude (cor = faixa de preenchimento de raca/cor)."""
import pandas as pd
import streamlit as st

from src.app import dados, exportar, filtros, ui
from src.app.estatistica import N_MINIMO, formatar_int
from src.app.mapas import FAIXA_COR, faixa, mapa_distritos, mapa_unidades

fonte = ui.fonte_atual()
tem_atendimentos = dados.total_atendimentos(fonte) > 0

st.caption("Onde estão as unidades e como cada território preenche os campos de equidade. Escolha um filtro e o mapa "
           "**apaga o resto e aproxima do que foi escolhido**. Passe o mouse sobre o mapa para ver os valores.")
LEGENDA = {"Baixa": "red", "Moderada": "orange", "Alta": "green", "Sem atendimentos": "gray"}
visao = st.segmented_control("Ver", ["Por distrito sanitário", "Unidades de saúde"], default="Por distrito sanitário", required=True,
                             key="mapa_visao", label_visibility="collapsed")
ini, fim = ui.filtro_periodo(fonte, "mapas") if tem_atendimentos else (None, None)     # vale para as duas visoes
if tem_atendimentos:
    ui.exigir_periodo(fonte, ini, fim)
aba_distritos, aba_unidades = st.container(), st.container()

# ---------------------------------------------------------------- por distrito
with aba_distritos:
    if visao != "Por distrito sanitário":
        pass
    elif not tem_atendimentos:
        st.info("A fonte pública não tem atendimentos. Escolha **Dados estatísticos** ou **PEC** na barra lateral para ver os indicadores "
                "por distrito. O mapa das unidades (outra visão) funciona nesta fonte.", icon=":material/info:")
    else:
        d = dados.equidade_distrital(fonte, ini, fim)
        d = d[d["total_atendimentos"] > 0]          # so os distritos que a fonte consegue mostrar (o filtro nao oferece os vazios)
        indicadores = {
            "Completude de raça/cor (%)": ("completude_raca_cor_pct", "{:.1f}%", "Mais escuro = mais atendimentos com raça/cor registrada."),
            "Pretos e pardos observado (%)": ("percentual_preto_ou_pardo_observado", "{:.1f}%",
                                              "Entre os atendimentos com raça/cor registrada."),
            "Diferença para a referência (p.p.)": ("diferenca_referencia_observado_pontos_percentuais", "{:+.1f} p.p.",
                                                    "Observado menos referência do Censo; mais escuro = diferença maior."),
            "Atendimentos": ("total_atendimentos", "{:,.0f}", "Volume por distrito (não compare distritos pela contagem, e sim pela taxa)."),
        }
        escolha = st.segmented_control("Indicador", list(indicadores), default=list(indicadores)[0], required=True,
                                       key="mapa_indicador", width="stretch")
        coluna, formato, dica = indicadores[escolha]
        sel = filtros.cascata(d, [("Distrito", "distrito_sanitario_codigo")], "mapa_d")
        escolhidos = sel["distrito_sanitario_codigo"].tolist() if len(sel) < len(d) else None
        dm = d.assign(distrito=d["distrito_sanitario_codigo"], ok=d["total_atendimentos"] >= N_MINIMO)
        col_mapa, col_tab = st.columns([1.3, 1])
        with col_mapa, st.container(border=True):
            st.pydeck_chart(mapa_distritos(dm, coluna, escolha, formato, altura=480, selecionados=escolhidos), height=480,
                            alt=f"Mapa dos distritos sanitários do Recife: {escolha}")
            ui.legenda(f"o indicador **{escolha}** em cada distrito sanitário. {dica}",
                       "quanto mais escuro, maior o valor; passe o mouse sobre o distrito para ver o número exato. A tabela ao lado traz os mesmos valores.",
                       "cinza = menos de 30 atendimentos (n insuficiente); distritos fora do filtro ficam apagados.")
        with col_tab, st.container(border=True):
            # Se o indicador escolhido ja e o volume, nao repete a coluna (nomes duplicados quebram o st.dataframe).
            colunas = ["distrito_sanitario_codigo", coluna] + ([] if coluna == "total_atendimentos" else ["total_atendimentos"])
            tabela = sel[colunas].rename(columns={"distrito_sanitario_codigo": "Distrito", coluna: escolha, "total_atendimentos": "Atendimentos"})
            st.dataframe(tabela, hide_index=True, alt=f"Valores de {escolha} por distrito")
            exportar.botao_excel("Baixar Excel", tabela, "mapa_distritos", fonte, chave="mapa_d_excel")

# ---------------------------------------------------------------- por unidade
with aba_unidades:
    if visao != "Unidades de saúde":
        st.stop()
    un = dados.unidades_mapa(fonte)
    if un.empty:
        st.info("Nenhuma unidade com coordenadas nesta fonte.", icon=":material/location_off:")
        st.stop()
    fora = dados.territorio(fonte)["unidades"] - len(un)
    if fora > 0:
        st.caption(f"{formatar_int(fora)} de {formatar_int(dados.territorio(fonte)['unidades'])} unidades não aparecem no mapa: "
                   "o cadastro do CNES não traz coordenada ou traz uma fora do Recife.")
    if tem_atendimentos:
        eq = dados.equipes(fonte, ini, fim)
        eq = eq.assign(raca=eq["completude_raca_cor_pct"] * eq["total_atendimentos"])
        por_un = eq.groupby("cnes_unidade").agg(atendimentos=("total_atendimentos", "sum"), raca=("raca", "sum"),
                                                equipes_com_dado=("codigo_equipe", "count")).reset_index()
        por_un["completude"] = (por_un["raca"] / por_un["atendimentos"]).where(por_un["atendimentos"] > 0)
        un = un.merge(por_un[["cnes_unidade", "atendimentos", "completude", "equipes_com_dado"]], left_on="cnes", right_on="cnes_unidade",
                      how="left").drop(columns="cnes_unidade")
    else:
        un = un.assign(atendimentos=0, completude=float("nan"), equipes_com_dado=0)
        st.caption("Fonte pública: sem atendimentos, as unidades aparecem em cinza.")
    un["atendimentos"] = un["atendimentos"].fillna(0)
    if tem_atendimentos:                            # com atendimentos, so as unidades que tem dado (os filtros nao oferecem as vazias)
        sem_dado = int((un["atendimentos"] == 0).sum())
        un = un[un["atendimentos"] > 0]
        if sem_dado:
            st.caption(f"{formatar_int(sem_dado)} unidades do cadastro não têm atendimentos nesta fonte e não aparecem aqui.")
        if un.empty:
            st.info("Nenhuma unidade com atendimentos nesta fonte.", icon=":material/location_off:")
            st.stop()
    un["faixa"] = un["completude"].map(faixa)

    vista = filtros.cascata(un, [("Distrito", "distrito"), ("Unidade", "unidade")], "mapa_u")
    faixas = st.pills("Faixa de raça/cor", list(FAIXA_COR), selection_mode="multi", default=list(FAIXA_COR), key="mapa_faixas",
                      help="Baixa < 50%, Moderada < 80%, Alta a partir de 80% (as mesmas faixas da página Equipes).")
    if faixas:
        vista = vista[vista["faixa"].isin(faixas)]
    ativo = len(vista) < len(un)

    with st.container(horizontal=True):
        st.metric("Unidades no mapa", formatar_int(len(vista)), border=True)
        st.metric("Equipes ESF", formatar_int(int(vista["equipes_esf"].sum())), border=True)
        st.metric("Faixa baixa", formatar_int(int((vista["faixa"] == "Baixa").sum())), border=True)
        st.metric("Atendimentos", formatar_int(int(vista["atendimentos"].sum())), border=True)
    with st.container(border=True):
        if vista.empty:
            st.info("Nenhuma unidade com esses filtros.", icon=":material/search_off:")
        else:
            st.pydeck_chart(mapa_unidades(vista, aproximar=ativo), height=520,
                            alt="Mapa das unidades de saúde do Recife, coloridas pela faixa de preenchimento de raça/cor")
        st.markdown("  ".join(f":{cor}[●] {nome}" for nome, cor in LEGENDA.items()))
        ui.legenda("cada ponto é uma unidade de saúde. A cor é a faixa de preenchimento de raça/cor (Baixa < 50%, Moderada < 80%, Alta ≥ 80%) "
                   "e o tamanho é o volume de atendimentos.",
                   "procure pontos vermelhos grandes: são unidades com muito atendimento e pouco preenchimento, as que precisam de atenção primeiro.",
                   "a faixa é a média das equipes da unidade, ponderada por atendimentos; é um critério ilustrativo, não meta oficial.")
    tabela_u = vista[["cnes", "unidade", "bairro", "distrito", "equipes_esf", "atendimentos", "completude", "faixa"]].rename(columns={
        "cnes": "CNES", "unidade": "Unidade", "bairro": "Bairro", "distrito": "Distrito", "equipes_esf": "Equipes ESF",
        "atendimentos": "Atendimentos", "completude": "Raça/cor (%)", "faixa": "Faixa"})
    st.dataframe(tabela_u, hide_index=True, alt="Unidades de saúde exibidas no mapa",
                 column_config={"Raça/cor (%)": st.column_config.NumberColumn(format="%.1f")})
    exportar.botao_excel("Baixar Excel (unidades filtradas)", tabela_u, "mapa_unidades", fonte, chave="mapa_u_excel")
