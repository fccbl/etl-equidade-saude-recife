# Área: Inferência estatística

Responde a três perguntas: **como está o preenchimento**, **quão confiável é cada número** e **o dado estatístico se parece com as referências?**

## 1. Geração dos dados (dados estatísticos)
O app mostra o dado sintético como **"Dados estatísticos"** (fonte `mock` no código).

- **Parâmetros únicos:** `params/modelo_aula09.py` (versão `aula09-2026.2`) guarda as hipóteses **H1 a H10**, cada uma com fonte e valor (a H10, efeito do tipo de profissional, é premissa sem fonte empírica). Fontes: PNS 2019, Censo 2022 (SIDRA 10125 e 10127, 17 faixas etárias) e Spizzirri 2021.
- **Território real:** as 415 equipes do CNES em 8 distritos; o sorteio de atendimentos parte delas.
- **Gerador:** `src/mock_service/` (`gerador.py`, `cenarios.py`, `territorial.py`, `amostra.py`, `carregar_mock.py`). Resultado base: 54.406 atendimentos, de 1º de janeiro a 28 de agosto de 2026.
- **Cenários:** `base`, `base_territorial`, `anomalia_d03`, `equipe_com_salto`, `baixa_adesao_acs`, `sem_efeito_equipe` (controle negativo do ML) e `completo`.

## 2. Validação (demonstração com inferência)
Comparar o dado estatístico com a referência:
- **Teste z por categoria**, com intervalo de Wilson e tolerância.
- **Qui-quadrado de aderência** por variável.
- Resultado: 26 testes, 1 fora da tolerância (Deficiência Auditiva, p ≈ 0,04), o que é esperado (26 testes a 5% rejeitam cerca de 1,3 por acaso); os 4 testes globais não rejeitam.

Onde está: `src/mock_service/validacao.py`, página **Validação** do app (Modo técnico), e os scripts do professor em `inferencia/validacao/` (cópia fiel, **não altere**).

## 3. Estatística das equipes
- **Descritiva:** média, mediana, moda, variância, desvio padrão amostral (n − 1), coeficiente de variação, distribuições, correlações e tendência: `src/app/descritiva.py`, `src/app/estatistica.py`, página **Estatística**.
- **Incerteza:** toda taxa é k/n com **intervalo de Wilson a 95%**; abaixo de 30 atendimentos a taxa é marcada como "n insuficiente".
- **Faixas do índice composto:** Baixa (< 50%), Moderada (50% a < 80%) e Alta (≥ 80%).
- **Conciliação:** `src/core/conciliacao.py` e página **Conciliação** comparam 40 números do relatório do professor com os obtidos dos órgãos. Resumo em [PARA_O_PROFESSOR.md](PARA_O_PROFESSOR.md).

## Onde está o código
| Caminho | O que faz |
|---|---|
| `params/modelo_aula09.py` | Parâmetros e hipóteses H1–H10 |
| `src/mock_service/` | Gerador sintético, cenários, carga no schema `mock`, API HTTP do mock |
| `src/mock_service/validacao.py` | Testes z e qui-quadrado contra a referência |
| `inferencia/validacao/` | Scripts 01 a 04 do professor (cópia fiel) |
| `inferencia/sql/consultas_avancadas.sql` | As 4 consultas avançadas da Etapa 04, como rodam no Neon (o teste `tests/test_inferencia_sql.py` confere que batem com o app) |
| `src/app/descritiva.py`, `estatistica.py` | Estatística descritiva e análises da tela Estatística |
| `src/core/conciliacao.py` | Conciliação com o relatório |
| `scripts/relatorio_sbc/` | Gera o relatório SBC (ver [relatorio/LEIAME.md](../docs/relatorio/LEIAME.md)) |

## Como rodar
```powershell
python -m src.mock_service.carregar_mock --cenario base --seed 2026   # gera e carrega o mock
python -m pytest -q tests/test_params.py tests/test_gerador.py tests/test_conciliacao.py
```

## Testes
`tests/test_params.py`, `test_gerador.py`, `test_cenario_territorial.py`, `test_mock_api.py`, `test_conciliacao.py`, `test_app_estatistica.py`, `test_app_descritiva.py`, `test_modularidade_mock.py`, `test_relatorio.py`.

## Antes de mexer
- **Parâmetros mudam em um lugar só** (`params/modelo_aula09.py`). Alterou? Regere o mock, rode a validação e atualize os números em `docs/apresentacao/roteiros/02_Estatistica.md` e no relatório.
- **Não regere o mock de produção** sem refazer os ajustes de idade (migrações 016 e 017 convivem com ele).
- **Correlação não é causalidade**, e o dado é sintético: nunca apresente um número do mock como estatística do Recife.
- O app não pode depender do mock: `tests/test_modularidade_mock.py` garante isso. Para a versão final, `EQUIDADOS_FONTES=api,pec` esconde a fonte.
