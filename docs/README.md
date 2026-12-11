# Documentação do EquiDados v2

O projeto está organizado em **quatro áreas**. Cada uma tem uma pasta de documentação com um `README.md` que diz o que é a área, onde está o código, como rodar, como testar e o que cuidar antes de mexer.

| Área | Pergunta que responde | Documentação | Código principal |
|---|---|---|---|
| **Machine Learning** | Quais equipes têm risco de baixo preenchimento no mês seguinte? | [ml/](../ml/README.md) | `ml/` (módulos, `dashboard/`, `notebooks/`, `data/`, `docs/`) |
| **Banco de dados** | Como os dados são organizados, protegidos e carregados? | [banco_de_dados/](../banco_de_dados/README.md) | `src/db/`, `src/importer/`, `src/etl/`, `src/extract/`, `src/core/datasource.py` |
| **Inferência estatística** | Os números são confiáveis? O dado estatístico reproduz as referências? | [inferencia/](../inferencia/README.md) | `inferencia/`, `params/`, `src/mock_service/`, `src/app/estatistica.py` |
| **Cloud** | Onde cada peça roda e como o código chega ao ar? | [cloud/](../cloud/README.md) | `Dockerfile*`, `render.yaml`, `.github/workflows/`, `src/api/`, `web/` |

Para rodar o projeto, ver a API e a publicação, veja a [referência técnica](REFERENCIA_TECNICA.md). Quem vai **alterar o código** deve ler primeiro o [guia de contribuição](CONTRIBUINDO.md) e o [CLAUDE.md](../CLAUDE.md), que explica em detalhe como cada peça funciona.

## Outras pastas

| Pasta | O que tem |
|---|---|
| [projeto/](projeto/) | Documentos gerais: plano original ([PLANO_V2](projeto/PLANO_V2.md)), checagem da Etapa 06 ([ENTREGA_ETAPA_06](projeto/ENTREGA_ETAPA_06.md)) roteiro de conferência local ([VALIDACAO_LOCAL](projeto/VALIDACAO_LOCAL.md)) e o quadro de tarefas do Monday, encerrado, em PDF ([Monday_EquiDados_quadro](projeto/Monday_EquiDados_quadro.pdf)) |
| [manual/](manual/) | Manual do usuário final dos sites (md e PDF) e o guia de primeiro acesso, passo a passo, via e-mail ou com conta de demonstração ([PDF](manual/EquiDados_Primeiro_acesso.pdf)) |
| [relatorio/](relatorio/LEIAME.md) | Relatório no formato SBC (PDF e DOCX) e como regenerar |
| [apresentacao/](apresentacao/LEIAME.md) | 6 apresentações (PPTX), roteiros de fala e o gerador |
| [site/](site/) | Google Site do projeto: roteiro de atualização das páginas ([ATUALIZACAO_FINAL_GOOGLE_SITE](site/ATUALIZACAO_FINAL_GOOGLE_SITE.md)), entrega para a Secretaria com endereço e acesso ([ENTREGA_GOOGLE_SITE](site/ENTREGA_GOOGLE_SITE.md)), documentação no Google Drive, privada com só o PDF do Monday público ([DOCUMENTACAO_GOOGLE_DRIVE](site/DOCUMENTACAO_GOOGLE_DRIVE.md)) e prints das telas (`prints/`) |

## Como o sistema se encaixa

```
Fontes públicas (CNES, IBGE, Dados Recife) ─► src/extract ─► src/etl ─┐
Gerador sintético (params + mock_service) ───────────────────────────┤
Importação do PEC (admin, lotes validados) ─► src/importer ───────────┤
                                                                      ▼
                                          Neon Postgres: schemas api | mock | pec | app
                                          (mesmo contrato de views nos três primeiros)
                                                   │
                       ┌───────────────────────────┼─────────────────────────┐
                       ▼                           ▼                         ▼
              ml (treina e grava     src/app (painel Streamlit)   src/api (FastAPI /v1)
              em app.ml_*, rastreia                                          │
              no MLflow)                                                     ▼
                                                                       web/ (site do cliente)
```

Tudo roda no Render (app, API, site, MLflow) e no Neon (banco). O GitHub Actions testa cada push e atualiza as fontes públicas todo mês.
