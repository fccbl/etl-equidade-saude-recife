"""Gera docs/ml/GUIA_MODELOS_ML.pdf: guia (para estudo e validacao) dos dois modelos de ML do EquiDados.

Uso:  pip install reportlab ; python -m scripts.guia_modelos_ml
Os numeros vem de data/ml/resultados (holdout.csv, calibracao.csv, meta.json, kpi_*.csv): se o ML for refeito, rode de novo.
"""
import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "data" / "ml" / "resultados"
FIG = RAIZ / "docs" / "relatorio" / "figuras"
SAIDA = RAIZ / "docs" / "ml" / "GUIA_MODELOS_ML.pdf"

FONTES = Path("C:/Windows/Fonts")
if (FONTES / "arial.ttf").exists():
    pdfmetrics.registerFont(TTFont("Corpo", str(FONTES / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("Corpo-B", str(FONTES / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("Corpo-I", str(FONTES / "ariali.ttf")))
    pdfmetrics.registerFontFamily("Corpo", normal="Corpo", bold="Corpo-B", italic="Corpo-I", boldItalic="Corpo-B")
    F, FB, FI = "Corpo", "Corpo-B", "Corpo-I"
else:                                   # fora do Windows: Helvetica (sem alguns simbolos)
    F, FB, FI = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

TEAL, CORAL, DARK, MIST, GREY = colors.HexColor("#0F7C8C"), colors.HexColor("#E4572E"), colors.HexColor("#0B3C49"), colors.HexColor("#EEF4F5"), colors.HexColor("#6B7B84")
base = getSampleStyleSheet()
P = ParagraphStyle("P", parent=base["Normal"], fontName=F, fontSize=10.5, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
PS = ParagraphStyle("PS", parent=P, fontSize=9, leading=12.5, alignment=0, textColor=GREY)
H1 = ParagraphStyle("H1", parent=P, fontName=FB, fontSize=19, leading=23, textColor=DARK, spaceBefore=4, spaceAfter=10, alignment=0)
H2 = ParagraphStyle("H2", parent=P, fontName=FB, fontSize=13, leading=17, textColor=TEAL, spaceBefore=10, spaceAfter=5, alignment=0)
B = ParagraphStyle("B", parent=P, leftIndent=14, bulletIndent=2, spaceAfter=3, alignment=0)
CEL = ParagraphStyle("CEL", parent=P, fontSize=9, leading=12, alignment=0, spaceAfter=0)
CELB = ParagraphStyle("CELB", parent=CEL, fontName=FB, textColor=colors.white)
CAIXA = ParagraphStyle("CAIXA", parent=P, fontSize=10, leading=14, alignment=0, spaceAfter=0)


def n3(x): return f"{x:.3f}".replace(".", ",")
def pct(x, c=1): return f"{100 * x:.{c}f}%".replace(".", ",")


def bullets(itens): return [Paragraph(t, B, bulletText="•") for t in itens]


def caixa(titulo, linhas, cor=TEAL):
    corpo = [Paragraph(f"<b>{titulo}</b>", ParagraphStyle("t", parent=CAIXA, textColor=cor, fontName=FB, spaceAfter=3))] + [Paragraph(l, CAIXA) for l in linhas]
    t = Table([[corpo]], colWidths=[16.4 * cm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), MIST), ("BOX", (0, 0), (-1, -1), 0.6, cor), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def tabela(cab, linhas, larguras, destaque=None):
    dados = [[Paragraph(c, CELB) for c in cab]] + [[Paragraph(str(c), CEL) for c in l] for l in linhas]
    t = Table(dados, colWidths=[w * cm for w in larguras], repeatRows=1)
    est = [("BACKGROUND", (0, 0), (-1, 0), DARK), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, MIST]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
           ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C9D6DA")), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if destaque is not None:
        est.append(("BACKGROUND", (0, destaque + 1), (-1, destaque + 1), colors.HexColor("#FBE3DA")))
    t.setStyle(TableStyle(est))
    return t


def figura(nome, largura, legenda):
    from PIL import Image as PI
    w, h = PI.open(FIG / nome).size
    return KeepTogether([Image(str(FIG / nome), width=largura * cm, height=largura * cm * h / w), Paragraph(legenda, PS)])


def rodape(canvas, doc):
    canvas.saveState(); canvas.setFont(F, 8); canvas.setFillColor(GREY)
    canvas.drawString(2 * cm, 1.2 * cm, "EquiDados · Guia dos dois modelos de ML · dados sintéticos")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"{doc.page}")
    canvas.restoreState()


def montar():
    hold = pd.read_csv(RES / "holdout.csv")
    cal = pd.read_csv(RES / "calibracao.csv")
    meta = json.loads((RES / "meta.json").read_text(encoding="utf-8"))
    kv = pd.read_csv(RES / "kpi_validade.csv")
    cmp_ = meta["comparacao_rankings"]
    g = {r["modelo"]: r for _, r in hold.iterrows()}
    media = hold[hold["modelo"].str.startswith("Média histórica")].iloc[0]
    persist = hold[hold["modelo"].str.startswith("Persistência")].iloc[0]
    logit = hold[hold["tipo"] == "escolhido"].iloc[0]
    S = []

    # ------------------------------------------------------------ capa / visao geral
    S += [Paragraph("Guia dos dois modelos de Machine Learning", ParagraphStyle("T", parent=H1, fontSize=26, leading=30, spaceAfter=4)),
          Paragraph("EquiDados · Equidade em saúde no Recife", ParagraphStyle("S", parent=P, fontSize=13, textColor=TEAL, alignment=0)),
          Paragraph("Documento de estudo e de validação: o que cada modelo pergunta, como foi construído, o que deu, o que não dá para afirmar e como conferir. "
                    "Todos os números vêm dos resultados versionados em <font name='%s'>data/ml/resultados</font> e os atendimentos são <b>sintéticos</b>." % F, P), Spacer(1, 8)]
    S += [Paragraph("1. Os dois modelos em um minuto", H1)]
    S += [tabela(["", "Modelo A · Risco", "Modelo B · KPI justo"], [
        ["Pergunta", "Quais equipes terão <b>baixo preenchimento</b> (índice &lt; 50%) <b>no mês seguinte</b>?", "Quanto cada equipe está <b>acima ou abaixo do esperado para o seu contexto</b>?"],
        ["Tipo de problema", "Classificação binária supervisionada (prever o futuro)", "Estimação e ajuste estatístico (medir o presente com justiça)"],
        ["Técnica", "Regressão logística (escolhida entre 6 modelos), validação temporal", "Regressão linear de contexto + resíduo ponderado + encolhimento empírico-Bayes + IC 95%"],
        ["Saída", "Probabilidade de baixo preenchimento por equipe e lista priorizada", "Diferença em pontos percentuais para o esperado, com intervalo e faixa (abaixo/dentro/acima)"],
        ["Onde aparece", "Página <b>Risco (ML)</b> do app e dashboard de ML offline", "Aba <b>KPI justo</b> do dashboard de ML offline e notebook 02"],
        ["Resultado", f"AUC {n3(logit['auc'])}, mas a média histórica da equipe faz {n3(media['auc'])}: <b>não supera</b>", f"Spearman {n3(cmp_['spearman_postos'])} com o ranking bruto: <b>quase não muda a ordem</b>"],
    ], [3.0, 6.7, 6.7])]
    S += [Spacer(1, 8), caixa("Frase para guardar", [
        "Os dois modelos funcionam como <b>demonstração de técnica</b> sobre dados estatísticos. O resultado honesto é negativo para o ganho do ML "
        "(o histórico da equipe basta) e neutro para o KPI (mais justo conceitualmente, igual na prática). Isso é um achado, não uma falha: "
        "no mock a desigualdade entre equipes é persistente por construção."], CORAL)]

    # ------------------------------------------------------------ dados
    S += [Paragraph("2. Os dados: o painel equipe × mês", H1),
          Paragraph("Os dois modelos partem da mesma tabela: <b>uma linha por equipe de Saúde da Família e por mês</b>. Cada linha resume os atendimentos "
                    "daquela equipe naquele mês (cerca de 8 a 25 atendimentos por equipe e mês, 415 equipes).", P)]
    S += bullets([
        "<b>Índice composto</b> da equipe no mês = média das taxas de pergunta de raça/cor, deficiência, orientação sexual e identidade de gênero (os dois últimos só entre pessoas com 10 anos ou mais). Vai de 0 a 1.",
        "<b>Faixas</b> (mesmas da função <font name='%s'>fn_classificar_completude</font> do banco): Baixa &lt; 50%%, Moderada 50 a 80%%, Alta ≥ 80%%." % F,
        f"<b>Período</b>: treino nos meses {meta['meses_treino'][0]} a {meta['meses_treino'][-1]} e teste em {meta['meses_teste'][0]} a {meta['meses_teste'][-1]}; o mês previsto na tela é setembro de 2026.",
        f"<b>Prevalência</b> de equipes baixas no mês seguinte: {pct(meta['prevalencia_treino'])} no treino e {pct(meta['prevalencia_teste'])} no teste.",
        "<b>Fonte</b>: base de dados estatísticos (54.406 atendimentos), calibrada com CNES, Censo 2022 e PNS 2019. Não são pessoas nem o Recife real."])

    # ------------------------------------------------------------ modelo A
    S += [Paragraph("3. Modelo A · Risco de baixo preenchimento", H1),
          Paragraph("3.1 Passo a passo", H2)]
    S += bullets([
        "<b>Alvo (y)</b>: 1 se o índice composto da equipe no <b>mês seguinte</b> for &lt; 0,50; 0 caso contrário.",
        "<b>Variáveis (X)</b>, todas conhecidas até o mês atual: índice atual (<i>comp_t</i>), do mês anterior (<i>comp_t1</i>), média dos últimos 3 meses (<i>comp_ult3</i>), média histórica (<i>comp_hist</i>), "
        "taxas históricas por campo (<i>raca_hist, defi_hist, ori_hist, gen_hist</i>), volume de atendimentos, proporção de ACS, de idosos e de crianças, e o distrito.",
        "<b>Modelos comparados</b>: regressão logística, árvore de decisão, Random Forest, AdaBoost, KNN e gradient boosting (o <i>HGB</i> das telas).",
        "<b>Escolha</b>: a regressão logística foi escolhida <b>antes de olhar o teste</b>, por ser simples e interpretável e empatar com os demais.",
        "<b>Hiperparâmetros</b>: busca em grade e aleatória com validação cruzada temporal. No notebook, a logística usa C = 0,01; a tela Risco usa C = 1 (diferença de 0,001 de AUC)."])
    S += [Paragraph("3.2 Por que a validação é temporal", H2),
          Paragraph("Os dados são uma série no tempo. Se embaralhássemos linhas entre treino e teste, o modelo \"veria o futuro\" e o resultado seria otimista. "
                    "Por isso: <b>treino em meses anteriores, teste em meses posteriores</b>, e validação cruzada de <b>janela expansível</b> (3 janelas: cada uma treina em tudo "
                    "o que veio antes e testa no mês seguinte). O intervalo de confiança da AUC usa <i>bootstrap por equipe</i>, porque linhas da mesma equipe não são independentes.", P),
          Paragraph("3.3 Contra o que o modelo foi comparado (baselines)", H2),
          Paragraph("Um modelo só vale se vencer regras simples. Três referências: <b>prevalência</b> (chute sem informação, AUC 0,5), "
                    f"<b>persistência</b> (risco = 1 − índice do último mês, AUC {n3(persist['auc'])}) e <b>média histórica</b> (risco = 1 − média da equipe até o mês, AUC {n3(media['auc'])}).", P)]
    linhas = []
    destaque = None
    ordem = hold.sort_values("auc", ascending=False).reset_index(drop=True)
    for i, r in ordem.iterrows():
        linhas.append([r["modelo"].split(":")[0], "referência" if r["tipo"] == "baseline" else ("escolhido" if r["tipo"] == "escolhido" else "modelo"),
                       n3(r["auc"]), f"{n3(r['auc_ic_baixo'])} a {n3(r['auc_ic_alto'])}", n3(r["pr_auc"]), n3(r["recall_top20"]), n3(r["precisao_top20"]),
                       "" if pd.isna(r["brier"]) else n3(r["brier"])])
        if r["tipo"] == "escolhido":
            destaque = i
    S += [KeepTogether([Paragraph("3.4 Resultado no teste (julho e agosto de 2026)", H2),
          tabela(["Modelo / referência", "Tipo", "AUC", "IC 95%", "PR-AUC", "Recall top 20%", "Precisão top 20%", "Brier"], linhas, [4.0, 2.0, 1.4, 2.7, 1.5, 1.7, 1.8, 1.3], destaque),
          Paragraph("<b>Como ler</b>: AUC 1,0 = ordena perfeitamente as equipes que ficarão baixas; 0,5 = acaso. <i>Top 20%</i> = as 83 equipes de maior risco por mês (a capacidade de apoio é um parâmetro). "
                    "<i>Brier</i> menor = probabilidades mais bem calibradas.", PS)]), Spacer(1, 4)]
    S += [caixa("A conclusão que o professor pode perguntar", [
        f"Nenhum modelo supera a <b>média histórica</b> da equipe ({n3(media['auc'])}); os modelos ficam entre {n3(hold[hold['tipo'] != 'baseline']['auc'].min())} e {n3(hold[hold['tipo'] != 'baseline']['auc'].max())}, "
        "e os intervalos de confiança se sobrepõem, então são <b>estatisticamente empatados</b>. O ganho sobre a persistência é de cerca de 0,02. "
        "Motivo: no mock, \"equipe ruim continua ruim\" por construção, e a média histórica já captura isso."], CORAL), Spacer(1, 6)]
    S += [figura("mod_calibracao.png", 16.2, "Figura 1 · Esquerda: calibração (previsto × observado por faixa de risco). Direita: importância por permutação no notebook (queda de AUC ao embaralhar a variável). "
                 "Importância não é causa.")]
    previsto = [pct(cal.loc[i, "previsto"]) for i in range(len(cal))]
    observado = [pct(cal.loc[i, "observado"]) for i in range(len(cal))]
    S += [Paragraph("3.5 Calibração e controle negativo", H2),
          Paragraph("<b>Calibração</b>: das cinco faixas de risco, previsto × observado foi " + "; ".join(f"{a} × {b}" for a, b in zip(previsto, observado)) +
                    ". Boa nas pontas, otimista nas faixas médias. Para priorizar por <i>ranking</i> isso não pesa; para usar a probabilidade como valor absoluto, seria preciso recalibrar.", P),
          Paragraph("<b>Controle negativo</b>: o mesmo pipeline num cenário <i>sem</i> desigualdade persistente entre equipes deu AUC médio de 0,51. Se o pipeline vazasse informação do futuro, o AUC seria alto. "
                    "Há também um teste automático garantindo que o mês previsto nunca entra nas variáveis.", P),
          Paragraph("3.6 Como a tela Risco usa o modelo", H2)]
    S += bullets([
        "O comando <font name='%s'>python -m src.ml.executar --fonte mock</font> treina a regressão logística e grava <b>métricas, importâncias e uma previsão por equipe</b> nas tabelas "
        "<font name='%s'>app.ml_execucao</font> e <font name='%s'>app.ml_predicao_equipe</font> (a execução também é registrada no MLflow)." % (F, F, F),
        "A página <b>Risco (ML)</b> só <b>lê</b> essa última execução (<font name='%s'>dados.ml_execucao</font> e <font name='%s'>dados.ml_predicoes</font>); nada é calculado na tela." % (F, F),
        "Conferido no banco de produção: execução de 22/11/2026, modelo <i>logit-1.0</i>, 415 equipes, 83 em risco alto, AUC 0,963, mesmas equipes e mesmo mês previsto (2026-09) dos resultados do notebook.",
        "<b>Atenção</b>: a migração 016 já está no main e o dataset, os resultados, os notebooks e o relatório foram regerados com a versão dos dados aula09-2026.2 (28/11/2026; os resultados de ML não mudaram). A execução gravada no banco (a que a página Risco lê) continua sendo a de 22/11 e só muda ao rodar o treino no banco de produção.",
        "O app não carrega o modelo do MLflow; usa previsões gravadas no Postgres. Isso evita depender do servidor MLflow em produção."])

    # ------------------------------------------------------------ modelo B
    S += [Paragraph("4. Modelo B · KPI justo de completude", H1),
          Paragraph("4.1 A ideia", H2),
          Paragraph("Ranquear equipes pelo percentual bruto é injusto: uma equipe com mais ACS (que perguntam menos em todos os campos), com mais crianças "
                    "(orientação e gênero só valem para 10+) ou com poucos atendimentos no mês tem índice mais baixo ou mais ruidoso por <b>contexto</b>, não por desempenho. "
                    "O KPI compara cada equipe com o que seria <b>esperado para o seu contexto</b>.", P),
          Paragraph("4.2 Passo a passo", H2)]
    S += bullets([
        "<b>1. Modelo de contexto</b> (regressão linear, equipe × mês): índice ≈ % ACS + % idosos + % crianças + log(volume) + tendência do mês. A equipe <b>não</b> entra no modelo; o que sobra é o efeito da equipe.",
        "<b>2. Resíduo da equipe</b> = média dos resíduos mensais, ponderada pelo volume de atendimentos (observado − esperado).",
        "<b>3. Encolhimento empírico-Bayes</b>: equipes com poucos atendimentos têm o resíduo puxado para 0 por um fator B = variância entre equipes ÷ (variância entre equipes + ruído ÷ atendimentos). Muitos atendimentos → B perto de 1 (confia no dado); poucos → B menor.",
        "<b>4. Intervalo de 95%</b> do KPI e faixa: <i>abaixo do esperado</i> só se o intervalo inteiro fica abaixo de 0; <i>acima</i> só se fica acima; senão <i>dentro</i>."])
    S += [Spacer(1, 4), figura("mod_kpi.png", 16.2, "Figura 2 · Esquerda: efeito do contexto sobre o índice (pontos percentuais por unidade da variável): ACS e crianças puxam o índice para baixo. "
                              "Direita: KPI ajustado por equipe (vermelho = abaixo do esperado, verde = acima, cinza = dentro).")]
    S += [Paragraph("4.3 Resultado", H2)]
    S += bullets([
        f"Coeficientes de contexto: ACS −0,103; crianças −0,034; idosos ≈ 0; log(volume) ≈ 0; mês +0,010. O contexto explica <b>pouco</b>.",
        f"Ranking bruto × ajustado: Spearman <b>{n3(cmp_['spearman_postos'])}</b>; apenas 2 equipes saem e 2 entram do grupo das 83 de menor preenchimento.",
        f"Com intervalo de 95%: {cmp_['equipes_abaixo_do_esperado']} equipes abaixo e {cmp_['equipes_acima_do_esperado']} acima do esperado.",
        "Erro-padrão típico do KPI ≈ 0,02 (2 pontos percentuais)."])
    linhas_kv = [[r.iloc[0], n3(r["auc"]) if "auc" in kv.columns else ""] for _, r in kv.iterrows()] if "auc" in kv.columns else []
    if linhas_kv:
        S += [KeepTogether([Paragraph("4.4 Validade preditiva: o KPI prevê melhor?", H2),
              tabela(["Medida usada para prever o baixo preenchimento futuro", "AUC"], linhas_kv, [12.0, 2.5]),
              Paragraph("O KPI ajustado <b>não prevê melhor</b> que a média bruta; seu valor é conceitual (comparação mais justa e incerteza explícita).", PS)])]

    # ------------------------------------------------------------ comparacao
    S += [Paragraph("5. Como os dois se complementam", H1),
          tabela(["", "A · Risco", "B · KPI justo"], [
              ["Olha para", "o futuro (próximo mês)", "o presente/passado (período observado)"],
              ["Usa o histórico da equipe?", "sim: é o sinal principal", "sim, mas separando contexto de efeito da equipe"],
              ["Quem usa e para quê", "gestão: priorizar apoio antes da falha", "gestão: comparar equipes com justiça, sem punir contexto"],
              ["Incerteza", "IC da AUC por bootstrap; calibração", "IC 95% por equipe; encolhimento"],
              ["Risco de uso indevido", "tratar probabilidade como diagnóstico", "usar o ranking para avaliar pessoas"],
              ["Resultado", "não supera a média histórica", "ordem quase igual à bruta"]], [4.0, 6.2, 6.2]),
          Spacer(1, 8),
          Paragraph("O uso correto é sempre <b>priorizar apoio e capacitação de equipes</b>, nunca avaliar profissionais ou pessoas atendidas.", P)]

    # ------------------------------------------------------------ glossario
    S += [Paragraph("6. Glossário rápido", H1),
          tabela(["Termo", "Significado simples"], [
              ["AUC", "Chance de o modelo dar risco maior a uma equipe que ficará baixa do que a uma que não ficará. 1 = perfeito; 0,5 = acaso."],
              ["PR-AUC", "Parecida com a AUC, mas foca nas equipes baixas (a classe rara); sensível ao desbalanceamento."],
              ["Recall (revocação) top 20%", "Das equipes que de fato ficaram baixas, que fração estava entre as 20% sinalizadas."],
              ["Precisão top 20%", "Das 20% sinalizadas, que fração de fato ficou baixa."],
              ["Brier", "Erro quadrático médio das probabilidades; menor é melhor."],
              ["Calibração", "As probabilidades previstas batem com a frequência observada? (previsto 20% → cerca de 20% acontecem)."],
              ["Baseline", "Regra simples que o modelo precisa superar para valer a pena."],
              ["Vazamento", "Usar, no treino, informação que não existiria na hora de prever (por exemplo, o mês previsto)."],
              ["Validação temporal / janela expansível", "Treinar no passado e testar no futuro; repetir aumentando o passado."],
              ["Bootstrap por equipe", "Reamostrar equipes (não linhas) para estimar o intervalo de confiança, respeitando a dependência."],
              ["Controle negativo", "Teste em que a resposta certa é 'sem efeito': se o modelo 'acha' efeito, há vazamento."],
              ["Permutation importance", "Queda de desempenho ao embaralhar uma variável; mede dependência do modelo, não causa."],
              ["Resíduo", "Observado − esperado."],
              ["Encolhimento (shrinkage)", "Puxar estimativas ruidosas para o centro, em proporção à incerteza."],
              ["Spearman", "Correlação entre posições (ranking); 1 = mesma ordem."]], [5.0, 11.4])]

    # ------------------------------------------------------------ perguntas
    S += [PageBreak(), Paragraph("7. Perguntas prováveis e respostas curtas", H1)]
    QA = [
        ("Qual é o problema de ML e por que é classificação?", "Prever, por equipe, se o índice do próximo mês ficará abaixo de 50%. O alvo é binário."),
        ("Por que não separar treino e teste aleatoriamente?", "É série temporal: embaralhar vazaria o futuro. Treino em meses anteriores, teste em posteriores, e validação de janela expansível."),
        ("Como evitou vazamento?", "Variáveis só até o mês atual, teste automático contra o mês previsto e controle negativo com AUC 0,51."),
        ("Por que AUC e não acurácia?", "Classes desbalanceadas (cerca de 19 a 25% positivos). AUC mede ordenação; complementei com PR-AUC, recall e precisão no top 20%, Brier e calibração."),
        ("Qual é o melhor modelo?", "Estão empatados (os ICs se sobrepõem). Escolhi a regressão logística por simplicidade e interpretabilidade, antes de ver o teste."),
        ("Algum modelo bate o baseline?", f"Não. A média histórica da equipe faz {n3(media['auc'])}, acima de todos. O ganho sobre a persistência é de cerca de 0,02."),
        ("Isso não é um fracasso?", "É um achado: no mock, a desigualdade entre equipes é persistente por construção, então o histórico basta. Com dado real o resultado pode mudar."),
        ("Os dados são reais?", "Não. São sintéticos, calibrados com CNES, Censo 2022 e PNS 2019. Mostram que o pipeline funciona; não são achado sobre o Recife."),
        ("Por que a tela usa C = 1 e o notebook C = 0,01?", "Mesma família de modelo; o notebook fez busca de hiperparâmetros. A diferença de AUC é 0,001. A tela pode ser alinhada se desejado."),
        ("O modelo está calibrado?", "Razoavelmente: bom nos extremos, otimista nas faixas médias (previsto 26% × observado 18%). Para priorizar por ranking, não é crítico."),
        ("Como o KPI justo difere do ranking bruto?", f"Ajusta pelo contexto e encolhe equipes com poucos atendimentos, com IC. Spearman {n3(cmp_['spearman_postos'])}: o contexto do mock quase não muda a ordem."),
        ("O app usa o MLflow?", "O MLflow guarda 5 experimentos e 3 modelos registrados (Render). A tela Risco lê as previsões gravadas no Postgres pela mesma execução, que também é rastreada no MLflow."),
        ("O que faria com dado real do PEC?", "Importar um lote, refazer o treino e a comparação com os baselines, verificar se o ML passa a superar a média histórica e recalibrar."),
        ("E a questão ética?", "O objeto é a equipe, não a pessoa. O modelo serve para priorizar apoio e capacitação; não deve ser usado para avaliar profissionais nem decidir sobre pacientes."),
    ]
    for i, (q, a) in enumerate(QA, 1):
        S += [KeepTogether([Paragraph(f"<b>{i}. {q}</b>", ParagraphStyle("q", parent=P, textColor=DARK, alignment=0, spaceAfter=1)), Paragraph(a, ParagraphStyle("a", parent=P, leftIndent=12, spaceAfter=8))])]

    # ------------------------------------------------------------ limites e checklist
    S += [Paragraph("8. O que não dá para afirmar", H1)]
    S += bullets([
        "Que o modelo funciona no Recife real (dados sintéticos, sem PEC).",
        "Que o ML supera um método simples (a média histórica ganha).",
        "Que o KPI justo identifica equipes melhor que o bruto (validade preditiva igual; só é mais justo conceitualmente).",
        "Causalidade: importância por permutação não é causa; coeficiente de contexto não é efeito.",
        "Que a execução gravada no banco reflete o banco de hoje (é de 22/11, versão aula09-2026.1; o dataset e os resultados já estão em aula09-2026.2).",
        "Qualquer conclusão sobre pessoas: por equipe e mês há só 8 a 25 atendimentos."])
    S += [Paragraph("9. Checklist de validação (para conferir depois)", H1)]
    S += bullets([
        "Abrir a página <b>Risco (ML)</b> do app e conferir: mês previsto 2026-09, 83 de 415 equipes em risco alto, AUC 0,96, aviso de que empata com a média histórica.",
        "Abrir o MLflow (equidados-mlflow.onrender.com): 5 experimentos e 3 modelos registrados (<i>equidados-risco-logit</i>, <i>-hgb</i>, <i>-melhor</i>).",
        "Rodar <font name='%s'>docker compose up --build</font> e abrir o dashboard de ML (porta 8501): abas Previsões, Modelos e métricas, KPI justo, Métricas do Projeto 3, Sobre." % F,
        "Abrir os notebooks <i>01_eda</i> e <i>02_modelagem</i> e conferir que os gráficos e o texto batem com este guia.",
        "Depois do merge da migração 016: regenerar com <font name='%s'>python -m src.ml.executar --fonte mock</font>, <font name='%s'>python -m src.ml.exportar_dataset</font>, "
        "<font name='%s'>python -m src.ml.exportar_resultados</font>, reexecutar os notebooks, o relatório e este guia (<font name='%s'>python -m scripts.guia_modelos_ml</font>)." % (F, F, F, F)])
    # ------------------------------------------------------------ parte 2: MLflow
    mono = lambda t: "<font name='%s'>%s</font>" % (F, t)
    S += [PageBreak(), Paragraph("Parte 2 · Como usar e validar o MLflow", ParagraphStyle("T2", parent=H1, fontSize=22, leading=26)),
          Paragraph("O MLflow guarda os experimentos de ML (parâmetros, métricas, gráficos) e o Model Registry (modelos versionados). Aqui ele serve para <b>mostrar que o ML é reprodutível e rastreado</b>.", P)]
    S += [Paragraph("10. Online (Render)", H2),
          Paragraph("Link: <b>https://equidados-mlflow.onrender.com</b>. Não há login; os atendimentos usados são sintéticos.", P),
          caixa("Atenção", ["O plano gratuito dorme quando fica parado: a primeira abertura leva 30 a 60 segundos. Abra alguns minutos antes de apresentar."], AMBAR if "AMBAR" in globals() else TEAL),
          Paragraph("Roteiro de validação (o que você deve ver)", H2)]
    S += [tabela(["Onde clicar", "O que conferir"], [
        ["Aba Experiments", "5 experimentos além do Default: risco-baixo-preenchimento, ml-1-validacao-cruzada, ml-2-busca-hiperparametros, ml-3-avaliacao-holdout, ml-4-kpi-justo"],
        ["ml-1-validacao-cruzada", "6 runs (um por modelo). Coluna auc_medio: regressão logística ≈ 0,964; gradient boosting ≈ 0,954"],
        ["ml-2-busca-hiperparametros", "Cerca de 80 runs (uma por combinação testada); auc_medio entre ≈ 0,87 (árvore) e 0,965"],
        ["ml-3-avaliacao-holdout", "9 runs (6 modelos + 3 referências). Logística auc ≈ 0,964; a referência Média histórica ≈ 0,966 é a maior (o resultado honesto)"],
        ["ml-4-kpi-justo", "1 run. coef_acs ≈ −0,103; coef_crianca ≈ −0,034 (efeito do contexto)"],
        ["risco-baixo-preenchimento", "6 runs do pipeline que alimenta a página Risco (ML): logística (auc ≈ 0,963), gradient boosting (≈ 0,962), 3 referências e o run 'mock · prevê 2026-09'"],
        ["Aba Models", "3 modelos registrados, versão 1: equidados-risco-melhor, -logit e -hgb"]], [4.6, 11.8])]
    S += [Paragraph("Como comparar modelos na tela", H2)] + bullets([
        "Abra um experimento, marque 2 ou mais runs (caixas à esquerda) e clique em <b>Compare</b>.",
        "Escolha <b>Chart view</b> (gráficos) ou <b>Parallel coordinates</b> para ver parâmetros × AUC.",
        "Em um run, a aba <b>Artifacts</b> mostra gráficos e arquivos; <b>Model metrics</b> mostra as métricas.",
        "Em <b>Models → equidados-risco-melhor → Version 1</b> estão a origem (o run), a assinatura (variáveis de entrada) e os arquivos do modelo."])
    S += [Paragraph("11. Ligação entre o app e o MLflow", H2),
          Paragraph("A página <b>Risco (ML)</b> tem a seção <b>Rastreio no MLflow</b>: busca no servidor o run 'mock · prevê &lt;mês&gt;' e compara 7 métricas "
                    "(AUC, PR-AUC, revocação, precisão, Brier, prevalência e controle negativo) com as da tela, com a coluna <i>Confere</i>, e tem botões para abrir o run, "
                    "os experimentos e os modelos. Se o servidor dormir, a página segue funcionando e mostra só os links.", P),
          Paragraph("O app <b>não</b> carrega o modelo do MLflow: lê as previsões gravadas no Postgres pela mesma execução, para não depender do servidor MLflow em produção. "
                    "O endereço vem de " + mono("MLFLOW_PUBLIC_URL") + " (vazio desliga a consulta). Os modelos são salvos em formato skops (mais seguro que pickle).", P)]
    S += [Paragraph("12. Limitação conhecida", H2),
          Paragraph("O servidor do Render guarda os artefatos em disco local. Pela interface web tudo abre. Mas carregar o modelo de fora com " + mono("mlflow.sklearn.load_model('models:/equidados-risco-melhor/1')") +
                    " falha (\"No such artifact\"), porque o servidor não faz proxy dos artefatos. Para carregar o modelo, use o MLflow local.", P)]
    S += [Paragraph("13. Rodar localmente (sem internet e sem banco)", H2),
          Paragraph("Com Docker: " + mono("docker compose up --build") + " (MLflow em http://localhost:5000, dashboard em http://localhost:8501).", P),
          Paragraph("Só o servidor MLflow: " + mono("docker build -f Dockerfile.mlflow -t equidados-mlflow .") + " e depois " + mono("docker run --rm -p 5000:5000 equidados-mlflow") + ".", P),
          Paragraph("Sem Docker: " + mono("pip install -r requirements-ml.txt") + "; " + mono("python -m src.ml.semear_mlflow") + "; " + mono("mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db") + " (abre http://127.0.0.1:5000).", P)]
    return S


def main():
    doc = BaseDocTemplate(str(SAIDA), pagesize=A4, leftMargin=2.3 * cm, rightMargin=2.3 * cm, topMargin=2.2 * cm, bottomMargin=2.2 * cm,
                          title="Guia dos dois modelos de ML · EquiDados", author="Equipe EquiDados")
    quadro = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="q")
    doc.addPageTemplates([PageTemplate(id="p", frames=[quadro], onPage=rodape)])
    doc.build(montar())
    print("gerado", SAIDA)


if __name__ == "__main__":
    main()
