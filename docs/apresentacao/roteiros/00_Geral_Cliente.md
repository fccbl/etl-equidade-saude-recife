# Roteiro 00: Apresentação geral ao cliente (≈ 10 min, 11 slides)

Público: Secretaria de Saúde do Recife. Linguagem simples, sem sigla técnica. Foco: **velocidade** e **segurança**.
Fala corrida abaixo; o tempo entre parênteses é o acumulado.

## Slide 1: Capa (0:30)
"Bom dia. Somos o grupo da CESAR School e viemos mostrar o EquiDados, uma ferramenta que ajuda a Secretaria a enxergar quem está ficando de fora do cadastro de saúde e a apoiar as equipes antes que o problema aconteça."

## Slide 2: O desafio (1:30)
"A política de saúde da população negra, das pessoas com deficiência e da população LGBTQIAPN+ depende de uma coisa simples: o profissional perguntar e registrar. Raça/cor, deficiência, orientação sexual e identidade de gênero. Quando esse campo fica em branco, a Secretaria não enxerga quem é atendido e não consegue planejar.
Então a nossa pergunta é: onde o cadastro está falhando e quais equipes precisam de apoio antes que a falha aconteça? Uma ressalva importante: é para apoiar equipes, nunca para avaliar pessoas."

## Slide 3: O que entrega (2:15)
"A ferramenta faz três coisas. **Enxergar**: quanto do cadastro está preenchido, por distrito, unidade e equipe, com mapas. **Priorizar**: quais equipes têm maior chance de preencher pouco no mês seguinte. **Acompanhar**: a evolução mês a mês, para saber se o apoio funcionou. Tudo no navegador, sem instalar nada."

## Slide 4: As 5 telas (3:15)
"São cinco telas: visão geral, equidade e qualidade, mapas, equipes e risco. Deixamos o menu enxuto de propósito. Cada tela explica o que mostra e como ler, e avisa quando um número é pouco confiável. Quem quiser ir mais fundo tem um Modo técnico, mas ele fica escondido e não muda nada para o gestor."
*(Se der, abrir o app ao vivo por 30 s.)*

## Slide 5: Velocidade, do arquivo ao painel (4:15)
"Hoje o consolidado sai de planilhas montadas à mão. Aqui o administrador envia o arquivo exportado do PEC, o sistema confere sozinho formato, campos e regras, e mostra exatamente qual linha e qual campo está errado. Estando tudo certo, ele publica e o painel já reflete. Menos retrabalho, e quem importa não precisa saber nada de banco de dados."

## Slide 6: Velocidade, agir antes (5:15)
"A tela de Risco usa o histórico de cada equipe para indicar quais têm mais chance de preencher pouco no mês seguinte. É a diferença entre descobrir depois e saber antes. Sendo honestos: hoje usamos dados estatísticos e o modelo praticamente empata com a média histórica da própria equipe. Dizemos isso na própria tela. É uma demonstração do caminho, que fica de verdade quando entrar o dado real."

## Slide 7: Velocidade, sempre atualizado (6:00)
"Cada alteração no sistema passa por mais de 390 testes automáticos antes de ir ao ar. Aprovada, ele se atualiza sozinho em poucos minutos. E o acesso é por link e login institucional. Resultado: correções e melhorias chegam rápido e com menos risco de uma coisa quebrar outra."

## Slide 8: Segurança, cada um vê o que precisa (7:00)
"Três perfis. O **analista** consulta as cinco telas. O **administrador** faz isso e também importa dados. O **super administrador**, da equipe responsável, gerencia usuários e a área técnica. O login é pela conta Google institucional, então não há senha própria para guardar, e toda mudança de acesso fica registrada: quem mudou, de quê para quê, quando."

## Slide 9: Segurança, dados protegidos (8:15)
"Quatro cuidados. Um: as regras de proteção ficam no próprio banco, então valem mesmo se alguém tentar contornar a tela. Por exemplo, o sistema não guarda orientação sexual nem identidade de gênero de menores de 10 anos. Dois: alterações de dados e de acesso ficam registradas, com autor e horário. Três: os testes rodam numa cópia, nunca nos dados reais. Quatro: senhas e chaves ficam em cofres do serviço, nunca no código. E hoje, reforçando: só há dados estatísticos, nenhuma pessoa real e nenhum identificador."

## Slide 10: Por trás, em uma figura (9:00)
"Sem entrar em ferramentas: os dados entram e são conferidos, ficam guardados com proteção, viram o painel e a previsão, e no fim apoiam uma decisão: qual equipe capacitar. Cada parte tem uma apresentação própria para quem quiser aprofundar."

## Slide 11: Próximos passos (10:00)
"Para sair da demonstração precisamos de quatro coisas: receber o primeiro lote do PEC, refazer a previsão com dado real, definir quem usa e com que rotina, e ajustar telas e faixas de alerta com vocês em rodadas curtas. O pedido de hoje é esse primeiro lote de dados. Obrigado, ficamos à disposição para perguntas."

## Perguntas prováveis
- **Os dados são reais?** Não. São públicos (CNES, Censo) e estatísticos (sintéticos), calibrados com eles. O dado real do PEC é o próximo passo.
- **Isso avalia profissionais?** Não. Prioriza apoio a equipes.
- **Quanto custa para rodar?** Hoje roda em planos gratuitos; por isso o sistema pode levar cerca de 1 minuto para acordar no primeiro acesso.
- **Quem acessa o quê?** Slide 8. Só entra quem a equipe responsável cadastrou.
