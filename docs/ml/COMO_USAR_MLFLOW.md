# Como usar e validar o MLflow do EquiDados

O MLflow guarda os experimentos de ML (parâmetros, métricas, gráficos) e o Model Registry (modelos versionados). Aqui ele serve para **mostrar que o ML é reprodutível e rastreado**.

## 1. Online (Render)

Link: **https://equidados-mlflow.onrender.com**

> O plano gratuito dorme quando fica parado: a primeira abertura pode levar 30 a 60 segundos. Abra alguns minutos antes de apresentar.

Não há login. Os atendimentos usados são sintéticos.

### Roteiro de validação (o que você deve ver)

| Onde clicar | O que conferir |
|---|---|
| Aba **Experiments** (menu à esquerda) | 5 experimentos (além do *Default*): `equidados-risco-baixo-preenchimento`, `equidados-ml-1-validacao-cruzada`, `equidados-ml-2-busca-hiperparametros`, `equidados-ml-3-avaliacao-holdout`, `equidados-ml-4-kpi-justo` |
| `equidados-ml-1-validacao-cruzada` | 6 runs (um por modelo no padrão). Coluna `auc_medio`: regressão logística ≈ 0,964, gradient boosting ≈ 0,954 |
| `equidados-ml-2-busca-hiperparametros` | cerca de 80 runs (uma por combinação testada na busca em grade/aleatória); `auc_medio` entre ≈ 0,87 (árvore) e 0,965 |
| `equidados-ml-3-avaliacao-holdout` | 9 runs (6 modelos + 3 referências). Regressão logística `auc` ≈ 0,964; **a referência "Média histórica" ≈ 0,966 é a maior** (o resultado honesto do projeto) |
| `equidados-ml-4-kpi-justo` | 1 run. Métricas `coef_acs` ≈ −0,103, `coef_crianca` ≈ −0,034 (efeito do contexto) |
| `equidados-risco-baixo-preenchimento` | 6 runs do pipeline que alimenta a página **Risco (ML)** do app: logística (modelo principal, `auc` ≈ 0,963), gradient boosting (≈ 0,962), as 3 referências e o run `mock · prevê 2026-09` |
| Aba **Models** | 3 modelos registrados, versão 1: `equidados-risco-melhor`, `equidados-risco-logit`, `equidados-risco-hgb` |

### Como comparar modelos na tela

1. Abra um experimento, marque 2 ou mais runs (caixas à esquerda) e clique em **Compare**.
2. Escolha a visão **Chart view** (gráficos) ou **Parallel coordinates** para ver parâmetros × AUC.
3. Em um run, a aba **Artifacts** mostra os gráficos e os arquivos; a aba **Model metrics** mostra as métricas.
4. Em **Models → equidados-risco-melhor → Version 1** estão a origem (o run que o gerou), a assinatura (variáveis de entrada) e os arquivos do modelo (`MLmodel`, `model.skops`).

## 2. Limitação conhecida

O servidor do Render guarda os artefatos em disco local. Pela **interface web** tudo abre (métricas, gráficos, arquivos do modelo). Mas **carregar o modelo de fora** com `mlflow.sklearn.load_model("models:/equidados-risco-melhor/1")` a partir de outra máquina falha ("No such artifact"), porque o servidor não faz proxy dos artefatos. O app em produção também não carrega o modelo do MLflow: a página Risco lê as previsões gravadas no Postgres. Para carregar o modelo, use o MLflow local (seção 3), onde o arquivo existe na própria máquina.

## 3. Local (sem internet e sem banco)

Opção mais fácil, com Docker:

```bash
docker compose up --build        # MLflow em http://localhost:5000, dashboard em http://localhost:8501
```

Só o servidor MLflow já populado:

```bash
docker build -f Dockerfile.mlflow -t equidados-mlflow .
docker run --rm -p 5000:5000 equidados-mlflow
```

Sem Docker (Python):

```bash
pip install -r requirements-ml.txt
python -m src.ml.semear_mlflow                                   # treina e registra no MLflow local
mlflow ui --backend-store-uri sqlite:///mlflow/mlflow.db         # abre http://127.0.0.1:5000
```

Para registrar de novo só a comparação de modelos: `python -m src.ml.comparar_modelos --mlflow`. O KPI justo é registrado pelo `semear_mlflow`; `python -m src.ml.kpi_justo` só imprime os resultados no terminal.

## 4. O que dizer ao professor sobre o MLflow

- O MLflow **rastreia** cada treino: parâmetros, métricas por janela de validação, gráficos e o modelo, em 5 experimentos que seguem as entregas da disciplina.
- O **Model Registry** guarda o modelo escolhido pela validação cruzada (`equidados-risco-melhor`) e os dois comparados (`-logit`, `-hgb`).
- A página **Risco (ML)** do app tem a seção **Rastreio no MLflow**: ela busca no servidor o run `mock · prevê <mês>` do experimento `equidados-risco-baixo-preenchimento` e compara 7 métricas (AUC, PR-AUC, revocação, precisão, Brier, prevalência e controle negativo) com as da tela, com a coluna *Confere*, e tem botões para abrir o run, os experimentos e os modelos. Se o servidor dormir, a página segue funcionando e mostra só os links.
- O app **não** carrega o modelo do MLflow: lê as previsões gravadas no Postgres pela mesma execução. Isso evita depender do servidor MLflow em produção.
- O endereço vem de `MLFLOW_PUBLIC_URL` (padrão: o MLflow do Render; vazio desliga a consulta).
- Os modelos registrados são salvos em formato `skops` (não `pickle`), mais seguro para carregar.
