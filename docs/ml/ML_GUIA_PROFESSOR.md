# Validação Risco ↔ ML e guia de estudo (para a conversa com o professor)

## 1. Veredito: a tela Risco ESTÁ ligada ao ML de verdade

Fluxo real: `python -m src.ml.executar --fonte mock` → treina (`src/ml/modelo.py`, regressão logística `logit-1.0`, C=1, padronização + imputação) → grava em `app.ml_execucao` (métricas, importâncias, meses, parâmetros) e `app.ml_predicao_equipe` (415 equipes) → `dados.ml_execucao()` / `dados.ml_predicoes()` (`src/app/dados.py:213-225`) leem a última execução da fonte → `src/app/paginas/risco.py` só exibe. Nada é calculado "de cabeça" na tela. A execução também é registrada no MLflow (`parametros.mlflow_run_id = a0b3913d…`).

Evidências (banco de produção, só SELECT):
- `app.ml_execucao` tem 2 linhas, ambas `fonte='mock'` (ids 6 e 18); a tela usa a 18 (treinada em 22/11/2026 01:41 UTC), `versao_modelo = logit-1.0`, `sintetico = true`, `mes_previsto = 2026-09`, treino 2026-03..06, teste 2026-07..08.
- `app.ml_predicao_equipe` da execução 18: 415 equipes, 83 em risco alto (= 20% de 415, a capacidade).
- Métricas gravadas: AUC 0,963 (logit), 0,962 (HGB), persistência 0,943, média histórica 0,966, controle negativo 0,510 (sementes 0,498 / 0,605 / 0,427). Batem com `data/ml/resultados/holdout.csv` (logit 0,964; HGB 0,962; persistência 0,943; média histórica 0,966).
- Previsões do banco × `previsao_proximo_mes.csv`: mesmas 415 equipes, mesmo mês previsto (2026-09), correlação das probabilidades 0,991, 79 das 83 equipes do top 20% coincidem.
- A tela já avisa que o modelo "praticamente empata" com a média histórica (`risco.py:47-54`): é coerente com o relatório e o dashboard offline. Não há contradição de mensagem.

## 2. Problemas encontrados (nada quebrado; 3 pontos de atenção)

1. **Execução gravada no banco defasada (atualizado em 28/11/2026).** A migração 016 está no main; `data/ml`, `data/ml/resultados`, o notebook de EDA e o relatório SBC foram regerados em `aula09-2026.2` e os resultados de ML não mudaram (só o dataset, com deficiência por faixa etária). Falta apenas `python -m src.ml.executar --fonte mock`, que grava no banco de produção e atualiza a página Risco. Texto original do problema: O mock de produção foi atualizado em 23/11/2026 23:51 UTC (`versao_parametros = aula09-2026.2`, idade média 37,6, migração 016 aplicada), mas a execução de ML (22/11) e o dataset `data/ml/atendimentos_mock.csv.gz` foram feitos com `aula09-2026.1` (idade média 40,6; `parametros.versao_parametros = aula09-2026.1`). Mesmo número de atendimentos (54.406), então os resultados mudam pouco, mas a tela de Risco e o relatório descrevem dados que não são exatamente os de hoje. **Correção:** depois de mergear `pessoa-ficha-ci` e o CI ficar verde, rodar `python -m src.ml.executar --fonte mock`, `python -m src.ml.exportar_dataset`, `python -m src.ml.exportar_resultados`, reexecutar os notebooks e regerar o relatório (já está na lista de pendências). Atenção: `tests/test_dataset_ml` e `tests/test_relatorio` conferem números; vão exigir ajuste se os resultados mudarem (ex.: faixa 0,957–0,965 em `scripts/relatorio_sbc/conteudo.py` e `tests/test_relatorio.py:50-52`).
2. **A tela Risco e o ML de comparação usam o mesmo tipo de modelo, mas hiperparâmetros diferentes.** Risco: logit com C=1 (AUC 0,963, `src/ml/modelo.py:46`). Notebook/relatório: logit com C=0,01 escolhido por busca em validação cruzada temporal (AUC 0,964). O modelo registrado como `equidados-risco-melhor` no MLflow é o do notebook, não o que alimenta a tela. Diferença é desprezível (0,001), mas é preciso saber explicar. **Correção opcional:** trocar `C=1.0` por `C=0.01` em `modelo.py:46` e reexecutar; ou apenas explicar. Não alterar sem refazer testes.
3. **A tela não lê o Model Registry do MLflow**; lê previsões já gravadas no Postgres. É uma escolha válida (o app em produção não depende do servidor MLflow), mas se o professor perguntar "o app usa o modelo do MLflow?": não carrega o artefato; usa as previsões gravadas pela mesma execução que o MLflow rastreou (o `mlflow_run_id` fica em `parametros`).
4. Só existe execução para `fonte='mock'`. Para `pec` a tela mostra "Sem execução de ML" (comportamento previsto, ainda não há PEC real) e para `api` a página nem abre (sem atendimentos). Isso é esperado, não é erro.

## 3. Guia de estudo: os dois modelos

### Números-chave (de `data/ml/resultados`)
- Painel equipe×mês: 415 equipes, treino 2026-03..06 (1.660 linhas), teste 2026-07..08 (830 linhas). Prevalência de "baixo preenchimento" (índice composto < 0,50 no mês seguinte): 25,5% no treino, 19,4% no teste.
- Holdout (AUC): logit 0,964 (IC 95% 0,951–0,976); Random Forest 0,965; AdaBoost 0,965; KNN 0,962; HGB 0,962; Árvore 0,957. Baselines: prevalência 0,500; persistência 0,943; **média histórica 0,966 (supera todos os modelos)**.
- Validação cruzada temporal (3 janelas): logit 0,964 ± 0,003; Random Forest 0,961; AdaBoost 0,957; KNN 0,936; HGB 0,954; Árvore 0,806. Busca de hiperparâmetros (melhores): logit C=0,01 (0,965), RF 0,965, AdaBoost 0,964, KNN 0,963, HGB 0,963, Árvore 0,956.
- Top 20% (83 equipes): recall 0,80 e precisão 0,78 no logit; Brier 0,061.
- Calibração (5 faixas de 166): previsto 0,4%/1,9%/6,5%/26,1%/76,1% × observado 0%/0%/1,2%/18,1%/77,7%. Boa nas pontas, otimista nas faixas médias (4: previsto 26% vs observado 18%).
- Importância por permutação (logit, na tela): raca_hist 0,030; comp_hist 0,024; gen_hist 0,021; defi_hist 0,015; ori_hist 0,011 (queda de AUC).
- Controle negativo (cenário sem desigualdade entre equipes): AUC média 0,510 (0,498/0,605/0,427; prevalência ~3%). Confirma que o pipeline não vaza informação.

### (A) Modelo de risco de baixo preenchimento
- **Pergunta:** com o que se sabe até o mês t, quais equipes terão índice composto < 50% em t+1? Para priorizar apoio a **equipes**, não avaliar pessoas.
- **Alvo:** binário, índice composto de t+1 (média das taxas de pergunta de raça/cor, deficiência, orientação, gênero) < 0,50 (faixa "Baixa" de `fn_classificar_completude`).
- **Variáveis:** só passado: índice atual, média histórica e dos últimos 3 meses, taxas históricas por campo, volume (n), proporção de ACS, idosos, crianças, distrito (dummies), índice do mês. O mês previsto nunca entra (teste anti-vazamento).
- **Validação:** temporal (treino em meses anteriores, teste em meses posteriores) e CV de janela expansível; nunca embaralhar no tempo. IC por bootstrap por equipe (agrupado), porque as linhas da mesma equipe não são independentes.
- **Resultado honesto:** nenhum modelo supera a média histórica da própria equipe (0,966). O sinal no mock é "equipe ruim continua ruim" (desigualdade persistente por construção). O ML acrescenta pouco além de olhar o histórico.
- **Logit vs HGB:** logit é mais simples, interpretável (coeficientes) e igual ou melhor em AUC/Brier com pouca amostra; HGB não ganha (0,962 vs 0,964). Escolha feita antes de olhar o teste.

### (B) KPI justo de completude das equipes
- **Ideia:** equipes atendem públicos diferentes (mais ACS, idosos, crianças, volume). Comparar o índice bruto é injusto. O KPI mede quanto a equipe está **acima ou abaixo do esperado para o seu contexto**.
- **Método:** (1) regressão OLS do índice mensal em variáveis de contexto (`acs`, `idoso`, `crianca`, `ln_n`, `indice_mes`) → índice esperado; (2) resíduo = observado − esperado, ponderado pelos atendimentos; (3) encolhimento empírico-Bayes: equipes com poucos atendimentos têm o resíduo puxado para zero por um fator de confiança (ex.: 0,985 com 129 atendimentos); (4) IC 95% do KPI (erro-padrão ≈ 0,02); situação = abaixo / dentro / acima do esperado.
- **Coeficientes de contexto:** acs −0,103; crianças −0,034; idosos ≈ 0; ln(n) ≈ 0; índice do mês +0,010. Contexto explica pouco → ranking praticamente igual.
- **Comparação de rankings:** Spearman 0,9992 entre posição bruta e ajustada; 2 equipes saem e 2 entram do top 83; 153 equipes abaixo do esperado e 180 acima (os IC não cruzam zero).
- **Validade preditiva:** AUC de prever o baixo preenchimento futuro: KPI ajustado 0,9664, média bruta 0,9664, último mês 0,9429. O KPI ajustado **não prevê melhor** que a média bruta, só é mais justo conceitualmente.

### Doze perguntas prováveis e respostas curtas e honestas
1. **Qual o problema de ML e por que é classificação?** Prever, por equipe, se o índice de completude do próximo mês será < 50%. Alvo binário.
2. **Por que não usar aleatório train/test split?** Dados em série temporal: embaralhar vazaria o futuro. Treino em meses anteriores, teste em posteriores, CV de janela expansível.
3. **Como evitou vazamento?** Variáveis só até o mês t; teste automático garante que o mês previsto não entra; controle negativo deu AUC 0,51.
4. **Por que AUC e não acurácia?** Classes desbalanceadas (19–25% positivos); AUC mede ordenação; complementamos com PR-AUC, recall e precisão no top 20% (capacidade de apoio), Brier e calibração.
5. **Qual modelo é o melhor?** Estatisticamente empatados: ICs de AUC se sobrepõem (logit 0,951–0,976). Escolhi o logit por simplicidade/interpretabilidade, antes de olhar o teste.
6. **Algum modelo bate o baseline?** Não: a média histórica da equipe tem AUC 0,966, maior que todos (0,957–0,965). O ganho sobre a persistência (0,943) é pequeno, ~0,02.
7. **Isso não é um fracasso?** É um achado: nos dados estatísticos, a desigualdade entre equipes é persistente por construção, então o histórico basta. Reportamos assim; com PEC real o resultado pode ser outro.
8. **Os dados são reais?** Não. O mock é sintético, calibrado com CNES e Censo 2022. Mostra que o pipeline funciona; não é achado sobre o Recife.
9. **Por que sua tela de Risco usa logit C=1 e o notebook C=0,01?** São a mesma família; o notebook faz busca de hiperparâmetros. Diferença de AUC 0,001. A tela pode ser alinhada ao C=0,01 se desejado.
10. **O modelo está calibrado?** Razoavelmente: bom nos extremos; nas faixas médias superestima (26% previsto vs 18% observado). Para priorizar por ranking não é crítico; para usar a probabilidade como valor absoluto, recalibrar.
11. **Como o KPI justo difere do ranking bruto?** Ajusta pelo contexto e encolhe equipes com poucos atendimentos, com IC. Resultado: Spearman 0,999 com o bruto, ou seja, o contexto do mock quase não muda a ordem.
12. **O app usa MLflow?** Os experimentos e modelos ficam no MLflow (5 experimentos, 3 modelos no Registry, hospedado no Render). A tela de Risco lê as previsões gravadas no Postgres pela mesma execução (com o `mlflow_run_id`).

### O que NÃO dá para afirmar
- Que o modelo funciona no Recife real (dados sintéticos; sem PEC).
- Que o ML supera um método simples (a média histórica ganha).
- Que o KPI justo identifica equipes melhor que o bruto (a validade preditiva é igual; só é mais justo conceitualmente e com incerteza explícita).
- Causalidade: importância por permutação não é causa; coeficiente de contexto não é efeito.
- Que a execução atual reflete o banco de hoje (a execução no banco é de 22/11, `aula09-2026.1`; dataset e resultados já estão em `aula09-2026.2`).
- Qualquer conclusão sobre pessoas: o objeto é a equipe; por equipe/mês há só ~8 a 25 atendimentos.
