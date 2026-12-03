# Cloud no EquiDados

Este texto explica como a solução vai ao ar, em sete perguntas: o quê, por quê, quem, onde, quando, como e quanto.

## O quê

É tudo o que faz o projeto sair do computador de quem o criou e ficar acessível na internet, de forma segura: o painel, a API, o site do cliente, o servidor que guarda os experimentos de Machine Learning (MLflow) e o banco de dados. Também faz parte desta área o caminho que leva uma alteração do código até o ar, com testes automáticos no meio.

## Por quê

Um painel que só roda no computador de uma pessoa não serve à Secretaria. Ao mesmo tempo, os dados são sensíveis, e a publicação precisa garantir que só pessoas autorizadas entrem e que ninguém publique uma alteração quebrada. Por isso o caminho até o ar é automatizado e passa por testes antes de qualquer mudança valer.

## Quem

- **Quem usa:** quem acessa o painel, a API e o site, sempre pessoas autorizadas. O acesso ao painel é por login Google, e cada pessoa vê só o que o seu perfil permite.
- **Quem constrói e mantém:** o grupo do projeto, com Lucas Barreto Rodrigues de Barros e Pedro Soares Pereira como responsáveis por Cloud e Infraestrutura. O dono do banco é quem aplica as mudanças que tocam a produção, e cada uma fica registrada.

## Onde

- **Render:** hospeda o painel, a API, o site do cliente e o MLflow. Cada um é um serviço separado, descrito num único arquivo de configuração (`render.yaml`).
- **Neon:** hospeda o banco de dados (veja [banco_de_dados/](../banco_de_dados/README.md)).
- **GitHub:** guarda o código e roda os testes automáticos e as rotinas agendadas (GitHub Actions).
- **Docker:** cada serviço é empacotado numa "caixa" (imagem Docker), que se comporta igual no computador de quem desenvolve e na nuvem.

## Quando

- **A cada alteração:** os testes automáticos rodam. Só com todos os testes verdes a alteração pode entrar na versão principal.
- **Depois do merge:** o Render reconstrói os serviços sozinho, em 3 a 5 minutos.
- **Todo dia 5 do mês:** os dados públicos são atualizados.
- **Toda segunda-feira:** uma rotina confere se algum dado público ficou desatualizado.

## Como

1. Alguém altera o código numa cópia (branch) e abre um pedido de revisão (pull request).
2. Os testes automáticos rodam, inclusive os de banco de dados, num banco de teste separado da produção.
3. Com tudo verde e a autorização de quem coordena, a alteração entra na versão principal.
4. O Render detecta a mudança e publica de novo os serviços.

Algumas decisões de segurança merecem destaque. O painel publicado **nunca recebe a senha de dono do banco**: ele usa contas só de leitura e de importação, e o sistema se recusa a subir se encontrar a senha de dono. As senhas e chaves nunca ficam no código: são digitadas direto no painel do Render. O site do cliente conversa apenas com a API, e nunca com o banco. E o MLflow é só uma ferramenta de consulta: se ele estiver dormindo, o painel continua funcionando.

## Quanto

- **Serviços:** 4 no Render (painel, API, site e MLflow), mais o banco no Neon.
- **Tempo:** de 3 a 5 minutos entre aprovar uma alteração e vê-la no ar.
- **Custo:** zero, porque tudo usa planos gratuitos.
- **Limite do plano gratuito:** os serviços "dormem" quando ninguém os usa. A primeira visita depois disso leva cerca de 1 minuto para acordar, e isso não é erro.

## Para quem quer ver o código

O [GUIA_TECNICO.md](GUIA_TECNICO.md) lista cada serviço, endereço, rotina e variável. O [PUBLICACAO.md](PUBLICACAO.md) é o passo a passo completo para publicar do zero (contas, login Google, o que foi e o que não foi testado).
