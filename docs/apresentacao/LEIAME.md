# Apresentações do EquiDados

Seis apresentações de cerca de 10 minutos cada, no mesmo visual (logo oficial, rodapé e notas do apresentador em cada slide).

| Arquivo | Público | Slides | Assunto |
|---|---|---|---|
| `00_Apresentacao_Geral_Cliente.pptx` | Cliente (Secretaria de Saúde) | 11 | Visão geral com pouco jargão: velocidade e segurança |
| `01_Solucao_Cliente.pptx` | Secretaria e professora | 10 | Problema, solução, fontes, papéis, as 5 telas e importação |
| `02_Estatistica.pptx` | Professora | 10 | Estatística descritiva, incerteza e validação do dado simulado |
| `03_ML_MLflow.pptx` | Professora | 10 | Modelo de risco, KPI justo e como o MLflow guarda e se integra |
| `04_Banco_Neon.pptx` | Professora | 10 | Esquemas, views, regras, segurança, migrações e Neon |
| `05_Render_API_Aplicacao.pptx` | Professora | 10 | Serviços no Render, API, login, CI/CD e plano gratuito |

`EquiDados_Apresentacao.pptx` é a versão antiga (menu em grupos); fica só como histórico.

## Pendências antes de apresentar
- Integrantes: lidos da página Equipe do Google Sites (https://sites.google.com/cesar.school/equidados/equipe). "Anna Clara F." está abreviada no site: completar o sobrenome em `capa` (`base.py`).
- Conferir os números citados se os dados forem regerados (`data/ml/resultados`, `docs/VALIDACAO_LOCAL.md`).

## Regenerar
```powershell
pip install python-pptx
python -m docs.apresentacao.gerar_00_geral       # rode da raiz do repositório
python -m docs.apresentacao.gerar_01_solucao
python -m docs.apresentacao.gerar_02_estatistica
python -m docs.apresentacao.gerar_03_ml
python -m docs.apresentacao.gerar_04_banco
python -m docs.apresentacao.gerar_05_render
```
`base.py` tem a paleta e os blocos comuns. Os prints do painel estão em `img/` (tirados com o app local, fonte Simulação); as figuras de estatística e ML vêm de `docs/relatorio/figuras/`.
