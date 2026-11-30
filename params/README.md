# params/

Módulo **único** de parâmetros estatísticos do dado sintético (mock). Implementado em `modelo_aula09.py` (versão `aula09-2026.2`), a partir do código da aula 9.

Contém `probs_genero`, `probs_orient`, `perfil_de`, `gerar_base` e as hipóteses **H1 a H9** nomeadas, cada uma com fonte e valor. O serviço de mock (`src/mock_service/`), a validação e os testes importam daqui; **nenhuma probabilidade deve ser repetida em outro lugar**.

Se alterar um parâmetro, regere o mock, rode a validação e atualize os números citados nos documentos. Contexto completo: [docs/inferencia/README.md](../docs/inferencia/README.md).
