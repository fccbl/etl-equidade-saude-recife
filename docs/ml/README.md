# Área: Machine Learning

## O problema
**Prever quais equipes de Saúde da Família terão baixo preenchimento (índice composto abaixo de 50%) no mês seguinte**, para priorizar apoio. A unidade é a **equipe**, nunca a pessoa ou o profissional.

Os dados são **sintéticos** (o dado real do PEC é sigiloso), gerados sobre as 415 equipes reais do CNES. É demonstração da técnica, não achado sobre o Recife.

## Resultado atual (resumo)
- Modelo escolhido: **regressão logística** (entre 6 modelos comparados, com validação cruzada temporal).
- AUC 0,964, praticamente empatado com a baseline "média histórica da equipe" (0,966). O índice de um mês explica quase tudo do mês seguinte (correlação 0,87), então a tela Risco avisa que é uma demonstração.
- Controle negativo (cenário sem efeito de equipe): AUC 0,51, como esperado.
- **KPI justo:** índice ajustado pelo contexto da equipe (por exemplo, o percentual de ACS), para não punir equipes só por terem mais ACS.

## Onde está o código
| Caminho | O que faz |
|---|---|
| `src/ml/painel.py` | Monta o painel equipe × mês (features e alvo) |
| `src/ml/modelo.py` | Treino e avaliação, com validação temporal (treina no passado, testa no futuro) |
| `src/ml/comparar_modelos.py` | Compara os modelos, com busca de hiperparâmetros, e grava 3 experimentos no MLflow |
| `src/ml/kpi_justo.py` | KPI justo por equipe (inclui o cenário de simulação controlada) |
| `src/ml/executar.py` | Pipeline completo: treina, grava no banco (`app.ml_execucao`, `app.ml_predicao_equipe`) e registra no MLflow |
| `src/ml/rastreio.py`, `src/app/mlflow_rastreio.py` | Rastreio no MLflow; a tela Risco confere as métricas por REST |
| `src/ml/semear_mlflow.py` | Treina e registra tudo no MLflow **sem banco** (usado na imagem do MLflow) |
| `src/ml/exportar_dataset.py`, `exportar_resultados.py` | Geram `data/ml/` e os resultados de `data/ml/resultados` |
| `src/app/paginas/risco.py` | Tela Risco: **só lê** o último resultado gravado, nada treina ao abrir |
| `app_ml/dashboard.py` | Dashboard de ML offline, sem banco |
| `notebooks/01_eda.ipynb`, `02_modelagem.ipynb` | Análise exploratória e modelagem, sem banco |
| `data/ml/` | Dataset: `atendimentos_mock.csv.gz` e `painel_equipe_mes.csv` |
| `mlflow/` | Banco local do MLflow (SQLite) e artefatos |

## Como rodar
```powershell
pip install -r requirements.txt -r requirements-ml.txt -r requirements-notebooks.txt
python -m src.ml.exportar_dataset           # regenera data/ml/ (sem banco)
python -m src.ml.comparar_modelos --mlflow  # compara modelos e grava 3 experimentos (~1 min)
python -m src.ml.kpi_justo                  # KPI justo por equipe
python -m src.ml.semear_mlflow              # treina e registra no MLflow local (sem banco)
python -m src.ml.executar --fonte mock      # treina, GRAVA NO BANCO e registra (exige o mock carregado)
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db
docker compose up --build                   # MLflow :5000, dashboard :8501, notebooks :8888
```
O treino **não é agendado**: quem quiser atualizar a previsão na tela Risco roda `executar` manualmente.

## MLflow
- 5 experimentos: `equidados-ml-1-validacao-cruzada`, `equidados-ml-2-busca-hiperparametros`, `equidados-ml-3-avaliacao-holdout`, `equidados-ml-4-kpi-justo` e `equidados-risco-baixo-preenchimento`.
- Model Registry: `equidados-risco-melhor`, `equidados-risco-logit` e `equidados-risco-hgb`.
- No Render, o `equidados-mlflow` **treina na construção da imagem** (`Dockerfile.mlflow`), sem banco e sem segredos. Cada deploy refaz os experimentos.
- O app lê do Postgres, não do MLflow: se o MLflow estiver dormindo (plano gratuito), a tela avisa e oferece "Tentar de novo".

## Documentos desta pasta
- [COMO_USAR_MLFLOW.md](COMO_USAR_MLFLOW.md): roteiro de conferência no MLflow.
- [ML_GUIA_PROFESSOR.md](ML_GUIA_PROFESSOR.md): guia dos modelos para a avaliação.
- [GUIA_MODELOS_ML.pdf](GUIA_MODELOS_ML.pdf): guia de estudo dos dois modelos (gerado por `scripts/guia_modelos_ml.py`).

## Testes
`tests/test_ml.py`, `test_ml_comparacao.py`, `test_ml_rastreio.py`, `test_mlflow_rastreio.py`, `test_kpi_justo.py`, `test_dataset_ml.py`, `test_dashboard_ml.py`, `test_app_risco.py`.

## Antes de mexer
- **Não misture meses ao acaso na validação:** o índice sobe ao longo do tempo; use sempre validação temporal.
- **Compare com as baselines** (persistência e média histórica) antes de dizer que o modelo "funciona".
- Se alterar features ou modelo, regenere `data/ml/` e confira os números citados em `docs/apresentacao/roteiros/03_ML_MLflow.md` e no relatório.
- O ML lê pela view `vw_completude_por_equipe` e grava só no schema `app` (migração 007).
