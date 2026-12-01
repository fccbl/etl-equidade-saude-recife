# Apresentações do EquiDados

Seis apresentações de cerca de 10 minutos cada, no mesmo visual (logo oficial, rodapé e notas do apresentador em cada slide), com um roteiro de fala para cada uma.

## Estrutura
```
docs/apresentacao/
├── LEIAME.md
├── slides/      os 6 arquivos .pptx
├── roteiros/    um roteiro por apresentação, em .md e .pdf (fala por slide, tempo e perguntas prováveis)
└── gerador/     código que gera os slides e os PDFs (base.py, gerar_*.py) e img/ (prints do painel)
```

## As apresentações
| # | Slides | Roteiro | Público | Slides (n) | Assunto |
|---|---|---|---|---|---|
| 00 | `slides/00_Apresentacao_Geral_Cliente.pptx` | `roteiros/00_Geral_Cliente` | Cliente (Secretaria de Saúde) | 11 | Visão geral com pouco jargão: velocidade e segurança |
| 01 | `slides/01_Solucao_Cliente.pptx` | `roteiros/01_Solucao_Cliente` | Secretaria e professora | 10 | Problema, solução, fontes, papéis, as 5 telas e importação |
| 02 | `slides/02_Estatistica.pptx` | `roteiros/02_Estatistica` | Professor de Inferência Estatística | 10 | Estrutura de dados: geração dos dados e demonstração estatística, pipeline, bancos, algoritmos de ML e outras soluções |
| 03 | `slides/03_ML_MLflow.pptx` | `roteiros/03_ML_MLflow` | Professora | 10 | Modelo de risco, KPI justo e como o MLflow guarda e se integra |
| 04 | `slides/04_Banco_Neon.pptx` | `roteiros/04_Banco_Neon` | Professora | 10 | Esquemas, views, regras, segurança, migrações e Neon |
| 05 | `slides/05_Render_API_Aplicacao.pptx` | `roteiros/05_Render_API_Aplicacao` | Professora | 10 | Serviços no Render, API, login, CI/CD e plano gratuito |

Os roteiros não indicam quem fala em cada slide: marque a divisão entre os integrantes.

## Pendências antes de apresentar
- Integrantes lidos da página Equipe do Google Sites (https://sites.google.com/cesar.school/equidados/equipe). "Anna Clara F." fica abreviada, como no site (capa em `gerador/base.py`).
- Conferir os números citados se os dados forem regerados (`data/ml/resultados`, `docs/projeto/VALIDACAO_LOCAL.md`) e atualizar os roteiros.

## Regenerar (rode da raiz do repositório)
```powershell
pip install python-pptx reportlab
python -m docs.apresentacao.gerador.gerar_00_geral
python -m docs.apresentacao.gerador.gerar_01_solucao
python -m docs.apresentacao.gerador.gerar_02_estatistica
python -m docs.apresentacao.gerador.gerar_03_ml
python -m docs.apresentacao.gerador.gerar_04_banco
python -m docs.apresentacao.gerador.gerar_05_render
python -m docs.apresentacao.gerador.gerar_roteiros_pdf   # PDFs dos roteiros (fonte Calibri do Windows)
```
`gerador/base.py` tem a paleta e os blocos comuns. Os prints do painel estão em `gerador/img/` (tirados com o app local, fonte Dados estatísticos); as figuras de estatística e ML vêm de `docs/relatorio/figuras/`.
