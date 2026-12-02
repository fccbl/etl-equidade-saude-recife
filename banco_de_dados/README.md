# Banco de dados no EquiDados

Este texto explica a parte de banco de dados do projeto em sete perguntas: o quê, por quê, quem, onde, quando, como e quanto.

## O quê

É onde todas as informações do projeto ficam guardadas, organizadas e protegidas: as unidades de saúde, as equipes, os atendimentos, os usuários do painel e os resultados do modelo. Também faz parte desta área o caminho por onde os dados entram: a atualização mensal dos dados públicos e a importação dos dados reais do prontuário.

## Por quê

O painel precisa de uma base confiável e segura. Os dados são sensíveis, porque falam de raça, orientação sexual e deficiência, então as regras de proteção ficam **dentro do próprio banco**. Assim elas valem para qualquer sistema que se conecte, e não dependem de cada tela lembrar de cumpri-las. Além disso, hoje usamos dados criados por computador e amanhã usaremos os reais, e a troca não pode quebrar nada.

## Quem

- **Quem usa:** o painel, a API e o modelo de ML, cada um com o seu próprio acesso. O administrador importa os dados reais, e o super administrador cuida dos usuários.
- **Quem construiu:** o grupo do projeto, na disciplina de Banco de Dados.

## Onde

O banco fica na nuvem, no serviço Neon (Postgres). O código que o cria e mantém está em `src/db` (as migrações, que são os passos numerados que montam o banco), `src/importer` (importação), `src/etl` e `src/extract` (dados públicos). Esta pasta reúne a explicação, o formato do arquivo de importação e um arquivo de exemplo.

## Quando

- **Dados públicos:** atualizados todo dia 5 do mês, e conferidos toda segunda-feira para avisar se algum ficou desatualizado.
- **Mudanças no banco:** cada alteração vira um novo passo numerado. Os passos já aplicados nunca são editados.
- **Dados reais do PEC:** entram quando a Secretaria os liberar, pela importação do administrador.

## Como

1. **Três fontes de dados com o mesmo formato.** A pública (cadastro de unidades e equipes), a estatística (atendimentos sintéticos) e a do PEC (dado real). Como as três têm o mesmo formato, o painel não precisa saber de qual está lendo, e trocar a fonte é só escolher no menu.
2. **Uma área separada para a aplicação**, com usuários, perfis, registros de importação, resultados do modelo e chaves da API.
3. **O painel só lê "vitrines".** Ele não mexe nas tabelas diretamente, e sim em visões prontas, que garantem um contrato estável com o resto do sistema.
4. **Proteção dentro do banco.** Orientação sexual e identidade de gênero de menores de 10 anos são apagadas automaticamente. Mudanças importantes ficam registradas para auditoria. O último super administrador não pode ser removido.
5. **Acessos separados.** Quem só lê não escreve. Quem importa escreve só o que a importação precisa. Quem mantém o banco é a conta dona, que nunca fica no sistema publicado.
6. **Importação segura do PEC.** O arquivo é validado primeiro, com erro apontado por linha e coluna. Só depois o administrador publica. Tudo entra ou nada muda, o mesmo arquivo nunca entra duas vezes e um lote publicado pode ser revertido, sem apagar nada.
7. **Dados públicos conferidos antes de entrar.** Se um arquivo vier vazio, quebrado ou com queda de mais de 10% de registros, é rejeitado e o anterior continua valendo.

## Quanto

- **Estrutura:** 4 áreas (fonte pública, estatística, PEC e aplicação) e 18 migrações até hoje.
- **Dados:** 415 equipes reais do CNES e cerca de 54 mil atendimentos sintéticos. A atualização cobre 8 conjuntos de dados públicos.
- **Limites de defasagem:** cadastro de unidades (CNES) em até 45 dias; Censo e Dados Recife em até 365 dias.
- **Custo:** zero. O plano gratuito do Neon dá 1 GB e até 10 cópias de teste, e apagar uma cópia não afeta a produção.
- **Limite importante:** os atendimentos de hoje são sintéticos. O dado real só entra pela importação.

## Para quem quer ver o código

O [GUIA_TECNICO.md](GUIA_TECNICO.md) lista tabelas, visões, regras, papéis e comandos. O formato do arquivo de importação está em [FORMATO_IMPORTACAO_PEC.md](FORMATO_IMPORTACAO_PEC.md), com um [exemplo](modelo_importacao_pec.csv).
