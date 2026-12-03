# EquiDados: equidade em saúde no Recife

| | |
|---|---|
| **Instituição** | CESAR School (Projeto 3, com Machine Learning, Banco de Dados e Inferência Estatística) |
| **Cliente** | Secretaria de Saúde do Recife |
| **Equipe** | Rodrigo Aguiar ([@Rodrigo300511](https://github.com/Rodrigo300511)) · Anna Clara F. · Fabiana Lima · José Bruno · Felipe Saraiva · Lucas Barreto Rodrigues de Barros · Pedro Soares Pereira |
| **Site do projeto** | https://sites.google.com/cesar.school/equidados/sobre-o-projeto |

## A ideia

Para cuidar bem de todas as pessoas, a saúde pública precisa saber quem ela atende. Isso inclui a raça ou cor, se a pessoa tem alguma deficiência, a orientação sexual e a identidade de gênero. Quando esses dados não são perguntados nem registrados no atendimento, grupos inteiros ficam invisíveis, e fica impossível medir se existe desigualdade e combatê-la.

O EquiDados mostra, com clareza, **onde esse registro está acontecendo e onde está faltando**. Ele olha para as 415 equipes de Saúde da Família do Recife, as equipes que atendem nos postos de bairro, e mostra o quanto cada uma está preenchendo essas informações. Com isso, a Secretaria sabe por onde começar a capacitar e não precisa treinar todo mundo ao mesmo tempo.

Um cuidado que vale para tudo: **o foco é sempre a equipe**. O sistema nunca avalia uma pessoa, nunca faz ranking de profissionais e nunca mostra dados que identifiquem alguém.

## O que o projeto entrega

- **Um painel de acompanhamento.** Mostra o preenchimento por distrito, por unidade de saúde e por equipe, com mapas, gráficos e um filtro de datas. Quem acompanha vê rapidamente onde a situação é boa e onde é preocupante.
- **Um aviso antecipado de risco.** Um modelo de aprendizado de máquina aponta quais equipes têm mais chance de preencher pouco no mês seguinte. Assim a capacitação pode chegar antes do problema.
- **Uma conferência dos números.** Testes estatísticos mostram se os dados do sistema se parecem com o Recife de verdade e quanto cada número pode ser levado a sério.
- **Um lugar seguro para os dados reais.** Quando a Secretaria liberar os dados do prontuário, o administrador os importa por um caminho com validações, e qualquer importação pode ser desfeita.
- **Um site e uma API para o cliente.** O site mostra um resumo para quem não usa o painel completo, e a API entrega os mesmos números para outros sistemas, sempre agregados, sem informação pessoal.

## Como chegamos lá

O ponto de partida são os dados públicos do Recife e do Brasil: o cadastro das unidades e equipes (CNES), o Censo e o portal Dados Recife. Eles são atualizados todo mês e só entram no sistema depois de conferidos.

Os atendimentos em si vêm do prontuário eletrônico (PEC), que é sigiloso e ainda não chegou até nós. Por isso, hoje o painel funciona com **dados estatísticos**: atendimentos criados por computador, que seguem as proporções do Censo 2022 e da [Pesquisa Nacional de Saúde (PNS 2019)](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) sobre as equipes reais. Eles servem para provar que a solução funciona, **mas não dizem nada sobre o Recife de verdade**. O painel avisa isso em todas as telas, e quando o dado real chegar, o mesmo sistema passa a funcionar com ele.

Tudo fica guardado em um banco de dados em nuvem, e o painel, a API, o site e o modelo conversam com ele de forma controlada. Só pessoas autorizadas entram no painel, e cada pessoa vê apenas o que o seu perfil permite.

## Cada área tem a sua história

A solução tem quatro áreas, e cada uma tem um texto próprio explicando o que é, por que está assim e como funciona:

| Área | A pergunta que responde | Leia |
|---|---|---|
| **Machine Learning** | Quais equipes vão precisar de ajuda no mês que vem? | [ml/](ml/README.md) |
| **Inferência estatística** | Podemos confiar nos números que o painel mostra? | [inferencia/](inferencia/README.md) |
| **Banco de dados** | Como os dados são organizados, protegidos e atualizados? | [banco_de_dados/](banco_de_dados/README.md) |
| **Cloud** | Onde cada peça roda e como o código chega ao ar? | [cloud/](cloud/README.md) |

## Para quem quer ir além

| Quero... | Abra |
|---|---|
| Aprender a usar o painel | [Manual do usuário](docs/manual/MANUAL_DO_USUARIO.pdf) |
| Ver todas as áreas e os documentos | [docs/README.md](docs/README.md) |
| Rodar o projeto no meu computador, ver a API e a publicação | [Referência técnica](docs/REFERENCIA_TECNICA.md) |
| Contribuir com o código | [Guia de contribuição](docs/CONTRIBUINDO.md) |
| Entender o plano original e as decisões | [docs/projeto/PLANO_V2.md](docs/projeto/PLANO_V2.md) |

## Em que ponto estamos

O painel, a API, o site e o modelo já estão no ar, e o sistema passa por testes automáticos a cada alteração. O que falta é só o dado real do PEC: assim que a Secretaria o liberar, ele entra pela importação e o painel passa a mostrar a realidade do Recife.
