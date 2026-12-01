# inferencia/validacao/

Material de validação dos dados sintéticos, para apresentação ao professor.

## Conteúdo
| Arquivo | Origem | O que é |
|---|---|---|
| `01_ajuste_proporcoes.sql` | diretório `codigo_equidade_saude_recife` | Sorteia de novo gênero, orientação, raça/cor e deficiência da `mock_pec_atendimentos` seguindo as referências |
| `02_modelo_relacional.sql` | idem | Modelo relacional (pessoa, atendimento, microárea) a partir da mock |
| `03_testes_validacao.py` | idem | Teste z, IC de Wilson, tolerância e qui-quadrado de aderência |
| `04_testes_microarea.sql` | idem | Qui-quadrado de independência por microárea, com p-valor por permutação |
| `LEIA-ME_original.md` | idem | Texto original que acompanha os scripts |

Os quatro scripts são **cópias idênticas** das originais (conferidas com `cmp`). Não foram alterados.

## Como se relaciona com a v2
- Os scripts 01 a 04 rodavam na **branch `ajuste-proporcoes-aula9` do Neon da v1**, que deve ficar congelada como evidência dos números do relatório.
- Na v2, a mesma lógica está em `params/modelo_aula09.py` (probabilidades), `src/mock_service/` (gerador) e `src/mock_service/validacao.py`
  (os testes do script 03), e aparece na página **Validação** do app.
- `python inferencia/inferencia/validacao/03_testes_validacao.py` (com `PYTHONUTF8=1` no Windows) reproduz as tabelas do relatório a partir das contagens da branch.

## Diferenças entre o script 03 original e a validação da v2
- A v2 valida os **dados que estão no banco** (pela view `v_atendimentos`), não contagens digitadas.
- A diferença em pontos percentuais aparece ao lado do p-valor, e o nível de confiança é escolhido na tela.
- A validação de deficiência pela view usa as categorias da ficha (Visual, Auditiva, Física, Intelectual/Cognitiva); TEA e Outra não têm contrapartida no Censo.
