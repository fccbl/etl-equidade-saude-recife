# EquiDados v2 — Equidade em Saúde (Recife)

Versão 2 do pipeline, **separada da v1**: pasta, repositório git e banco próprios. A v1 (`etl-equidade-saude-recife`) permanece como entrega da disciplina e não é alterada por este projeto.

- Plano completo: [docs/PLANO_V2.md](docs/PLANO_V2.md)
- README e decisões da v1 (referência): [docs/LEGADO_V1.md](docs/LEGADO_V1.md)

## Ideia central
O dashboard e o agente leem de **três fontes selecionáveis**, com o mesmo contrato de dados:

| Fonte | Schema | O que é |
|---|---|---|
| `api` | `api` | Dados públicos (CNES, IBGE, Dados Recife): território e linha de base |
| `mock` | `mock` | Atendimentos **sintéticos** com proporções do Censo/PNS (nunca representam pessoas reais) |
| `pec` | `pec` | Dado real importado pelo gerente (sensível, LGPD) |

## Banco (Neon)
- Database **`equidade_v2`**, papel dono `v2_owner`. Não acessa nenhuma tabela da v1 (`neondb`).
- Schemas: `api`, `mock`, `pec` (contrato idêntico) e `app` (fontes, usuários, lotes de importação).
- O app consulta apenas as views `v_atendimentos` e `v_equipes`.
- Papéis de grupo: `v2_leitura` (SELECT) e `v2_importador` (escrita em lotes).

## Estrutura

```
equidade-saude-recife-v2/
├── docs/                 PLANO_V2.md, LEGADO_V1.md
├── params/               parâmetros estatísticos únicos (aula 9, hipóteses H1–H9)
├── src/
│   ├── core/             config.py (fontes), datasource.py (engine por fonte)
│   ├── db/               migrar.py + migracoes/ (SQL versionado)
│   ├── extract/          extração das APIs públicas (CNES, IBGE, Dados Recife)
│   ├── etl/              carregar_api.py (bronze → schema api); demais arquivos são legado da v1
│   ├── mock_service/     gerador, cenários, validação, carga no schema mock e API HTTP (gerador_legado.py = v1)
│   ├── importer/         importação do gerente: lotes, staging, validação   [a implementar]
│   ├── ml/               classificação de equipes de baixa completude       [a implementar]
│   ├── app/              Streamlit (hoje: dashboard_legado.py)
│   ├── agent/            agente de perguntas (Ollama)
│   └── utils/            testes de conexão e utilitários
├── validacao/            scripts 01–04 e relatório de validação (professor)  [a incluir]
├── tests/                pytest (contrato do banco etc.)
├── data/bronze/          dados brutos extraídos
└── .github/workflows/    CI e extração agendada                              [a implementar]
```

Itens `*_legado` e `src/etl` vêm da v1 e serão reescritos nas fases do plano.

## Nomenclatura
- Código, pastas e tabelas em `snake_case`, em português, sem acento.
- Migrações: `NNN_nome.sql` (global) e `NNN_nome.por_fonte.sql` (aplicada em cada schema de fonte).
- Categorias seguem a ficha do e-SUS (ex.: "Homem transgênero", "Não-Binário", "Travesti").
- Papéis do banco com prefixo `v2_`.

## Como rodar
```bash
python -m venv venv
venv\Scripts\activate                      # Windows
pip install -r requirements.txt
copy .env.example .env                     # preencher NEON_DATABASE_URL da v2
python -m src.db.migrar                    # cria/atualiza schemas e contrato
python -m src.etl.carregar_api            # dados públicos -> schema api
python -m src.mock_service.carregar_mock --cenario base --seed 2026   # mock -> schema mock
python -m pytest -q tests                  # params, gerador, API do mock e contrato do banco
uvicorn src.mock_service.api:app --reload  # endpoint do mock em http://127.0.0.1:8000/docs
```

Cenários do mock: `base`, `anomalia_d03`, `equipe_com_salto`, `baixa_adesao_acs`, `completo`.

## Segurança
- `.env` nunca é versionado e **não deve reutilizar a string da v1**.
- Nenhuma credencial em código ou chat; rotacionar se exposta.
- Dado de fonte `mock` sempre rotulado como SINTÉTICO.
