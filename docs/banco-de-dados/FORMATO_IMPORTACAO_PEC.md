# Formato do arquivo de importação do PEC

Para quem exporta os dados. O arquivo é **desidentificado**: nenhum nome, documento, telefone ou endereço. Orientação sexual e deficiência são dados pessoais sensíveis (LGPD, art. 5º, II).

## Regras gerais
- CSV em **UTF-8**, separador vírgula ou ponto e vírgula, **uma linha por atendimento**, cabeçalho na linha 1.
- Até 200.000 linhas por arquivo (divida em lotes se passar).
- **Somente as colunas abaixo.** Qualquer outra coluna rejeita o arquivo inteiro. Colunas com nome que sugira identificação (nome, CPF, CNS, telefone, e-mail, endereço…) geram um erro específico de LGPD.
- Campo **vazio** = "não coletado / não perguntado". É diferente de "Não" (a pessoa foi perguntada e preferiu não informar), que é uma resposta válida.
- Modelo de cabeçalho: [modelo_importacao_pec.csv](modelo_importacao_pec.csv).

## Colunas

| Coluna | Obrig. | Valores |
|---|---|---|
| `id_externo_atendimento` | sim | Código **pseudonimizado** do atendimento, único no arquivo e entre lotes. **Nunca CPF/CNS** (11 ou 15 dígitos são rejeitados). |
| `id_externo_pessoa` | não | Código pseudonimizado da pessoa. Agrupa vários atendimentos da mesma pessoa. Sem ele, cada atendimento vira uma pessoa. |
| `codigo_equipe` | sim | INE da equipe, como no CNES (a equipe precisa existir no cadastro). |
| `data_hora_atendimento` | sim | `AAAA-MM-DD` ou `AAAA-MM-DD HH:MM[:SS]`. Não pode estar no futuro. |
| `tipo_atendimento` | sim | `Primeira consulta` ou `Retorno` |
| `profissional_tipo` | sim | `ACS`, `Enfermeiro` ou `Médico` |
| `data_nascimento` | sim | `AAAA-MM-DD`. Define a idade (máx. 120) e a regra de menores de 10 anos. |
| `turno_atendimento` | não | `Manhã`, `Tarde` ou `Noite` *(a confirmar com a Secretaria)* |
| `codigo_microarea` | não | Ex.: `01` |
| `raca_cor` | não | `Amarela`, `Branca`, `Indígena`, `Parda`, `Preta` |
| `deficiencia` | não | `Nenhuma`, ou categorias separadas por `;`: `Auditiva`, `Visual`, `Física`, `Intelectual/Cognitiva`, `TEA`, `Outra`. `Nenhuma` não se combina com outra. |
| `deseja_informar_orientacao_sexual` | não | `Sim`, `Não` ou vazio |
| `orientacao_sexual` | não | Só se o campo anterior for `Sim` (e obrigatória nesse caso): `Assexual`, `Bissexual`, `Gay`, `Heterossexual`, `Lésbica`, `Outro`, `Pansexual` |
| `deseja_informar_identidade_genero` | não | `Sim`, `Não` ou vazio |
| `identidade_genero` | não | Só se o campo anterior for `Sim` (e obrigatória nesse caso): `Homem cisgênero`, `Homem transgênero`, `Mulher cisgênero`, `Mulher transgênero`, `Não-Binário`, `Outro`, `Travesti` |
| `nome_social` | não | **Somente a marca `Preenchido`.** O nome social em si não deve constar no arquivo. |

Acento e caixa são tolerados (`medico` vira `Médico`).

## O que acontece com o arquivo
1. **Recebimento:** o arquivo é registrado com seu SHA-256. O mesmo arquivo nunca entra duas vezes.
2. **Validação:** cada problema aponta linha e coluna (cabeçalho = linha 1). **Erros bloqueiam**; avisos não.
3. **Publicação** (decisão do administrador): numa única transação, com trava no banco — duas importações não rodam ao mesmo tempo. Ou tudo entra, ou nada muda.
4. **Leitura:** o sistema só enxerga lotes **ativos**.
5. **Reversão:** desativa o lote (nada é apagado; fica auditável) e libera as chaves, para reenviar o arquivo corrigido.

## Erros que bloqueiam (exemplos)
`coluna_identificavel`, `coluna_desconhecida`, `coluna_obrigatoria_ausente`, `identificador_pessoal_suspeito`, `duplicado_no_arquivo`, `ja_publicado`, `equipe_desconhecida`, `data_invalida`, `data_futura`, `idade_impossivel`, `nascimento_conflitante`, `categoria_invalida`, `categoria_sem_consentimento`, `sim_sem_categoria`, `nome_social_invalido`, `nenhuma_combinada`.

## Avisos
- `menor_de_10_sera_limpo`: pessoa com menos de 10 anos que veio com orientação, gênero ou nome social. Os campos são descartados pelo banco (regra da análise LGBTQIAPN+).

## Pendente de confirmação com a Secretaria
Vocabulário de `turno_atendimento`; se o PEC fornece identificador pseudonimizado de pessoa; base legal e acordo de tratamento antes de qualquer dado real.
