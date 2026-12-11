# Documentação no Google Drive (10/12/2026)

O Drive do projeto passa a guardar a documentação. **Tudo fica privado**, menos **um arquivo**: o PDF do quadro do Monday, que fica **público** (qualquer pessoa com o link, só leitura), porque o Monday foi encerrado e o site do projeto precisa de um link que abra sem login.

Este arquivo diz o que enviar, onde colocar e como compartilhar. Ele complementa o [ENTREGA_GOOGLE_SITE.md](ENTREGA_GOOGLE_SITE.md): o link público do Monday gerado aqui é o que entra na página Links do site (tarefa E2, passo 3).

## Regras

1. **Só o PDF do Monday é público.** Nenhuma outra pasta ou arquivo recebe "Qualquer pessoa com o link".
2. **Não usar uma pasta que já seja pública** (por exemplo, a pasta "Documentação" ligada hoje na página Links do site, se ela estiver aberta). Os documentos vão para a pasta nova descrita abaixo.
3. **Nenhum segredo vai para o Drive:** `.env`, `secrets.toml`, chaves da API, senhas (inclusive a da conta de demonstração), strings de conexão do banco.
4. **Nenhuma planilha exportada do Monday** (as `.xlsx` em Downloads): elas têm e-mail, telefone e data de nascimento da equipe. Sobe só o PDF, que não tem.
5. **Não escrever e-mails** neste arquivo, no site ou em descrição de pasta. Para compartilhar com a equipe, digitar os e-mails direto na janela de compartilhamento do Drive.
6. Enviar os arquivos **sem converter** para Documentos, Planilhas ou Apresentações do Google (os `.pptx` e o `.docx` ficam como estão).

## Antes de começar

1. Abrir https://drive.google.com/drive/my-drive com a conta que vai ser dona da documentação.
2. Em **Configurações** (engrenagem) > **Geral** > **Converter uploads**: deixar **desmarcado**.
3. Ter a pasta do repositório atualizada (`git pull` no `main`). Os arquivos estão em `C:\Users\Rodrigo Aguiar\Desktop\faculdade\Equidados\equidade-saude-recife-v2`.

## 1. Estrutura de pastas no Drive

Em **Meu Drive**, criar a pasta `EquiDados - Documentação` e, dentro dela, as subpastas abaixo, com os arquivos do repositório:

| Subpasta | Arquivos (caminho no repositório) | Acesso |
|---|---|---|
| `01 Projeto` | `docs/projeto/Monday_EquiDados_quadro.pdf` | **Público** (só este arquivo) |
| `02 Manual do usuário` | `docs/manual/MANUAL_DO_USUARIO.pdf` | Privado |
| `03 Relatório SBC` | `docs/relatorio/EquiDados_Relatorio_SBC.pdf`, `docs/relatorio/EquiDados_Relatorio_SBC.docx` | Privado |
| `04 Apresentações/Slides` | os 6 arquivos de `docs/apresentacao/slides/*.pptx` (00 a 05) | Privado |
| `04 Apresentações/Roteiros` | os 6 arquivos de `docs/apresentacao/roteiros/*.pdf` (00 a 05) | Privado |
| `05 Inferência e ML` | `inferencia/parte1/Validacao_dados_sinteticos_Equidade_Saude_Recife (7).pdf`, `ml/docs/GUIA_MODELOS_ML.pdf` | Privado |
| `06 Código e licença` | `LICENSE` e um atalho (arquivo de texto ou link) para https://github.com/fccbl/etl-equidade-saude-recife | Privado |

São 19 arquivos (cerca de 7,5 MB). Os `.md` de trabalho (planos, roteiros do site, guias técnicos) **não** sobem: continuam só no GitHub, que é onde são mantidos.

**Atalho para montar a pasta de uma vez:** no PowerShell, na pasta do repositório, o comando abaixo copia os 19 arquivos para `Desktop\EquiDados_Drive`, já na estrutura acima. Depois é só arrastar a pasta `EquiDados - Documentação` para o Meu Drive.

```powershell
$destino = "$env:USERPROFILE\Desktop\EquiDados_Drive\EquiDados - Documentação"
$mapa = @{
  "01 Projeto"                 = @("docs\projeto\Monday_EquiDados_quadro.pdf")
  "02 Manual do usuário"       = @("docs\manual\MANUAL_DO_USUARIO.pdf")
  "03 Relatório SBC"           = @("docs\relatorio\EquiDados_Relatorio_SBC.pdf", "docs\relatorio\EquiDados_Relatorio_SBC.docx")
  "04 Apresentações\Slides"    = @(Get-ChildItem "docs\apresentacao\slides\*.pptx" | ForEach-Object { $_.FullName })
  "04 Apresentações\Roteiros"  = @(Get-ChildItem "docs\apresentacao\roteiros\*.pdf" | ForEach-Object { $_.FullName })
  "05 Inferência e ML"         = @("inferencia\parte1\Validacao_dados_sinteticos_Equidade_Saude_Recife (7).pdf", "ml\docs\GUIA_MODELOS_ML.pdf")
  "06 Código e licença"        = @("LICENSE")
}
foreach ($pasta in $mapa.Keys) {
  New-Item -ItemType Directory -Force "$destino\$pasta" | Out-Null
  foreach ($arq in $mapa[$pasta]) { Copy-Item -LiteralPath $arq -Destination "$destino\$pasta" }
}
Set-Content -Encoding utf8 "$destino\06 Código e licença\Repositorio_GitHub.txt" "https://github.com/fccbl/etl-equidade-saude-recife"
(Get-ChildItem -Recurse -File $destino).Count   # deve mostrar 20 (19 arquivos + o atalho do GitHub)
```

## 2. Compartilhamento

**Pasta `EquiDados - Documentação` (privada):**
1. Botão direito > **Compartilhar** > **Acesso geral: Restrito**.
2. Em "Adicionar pessoas", digitar os e-mails de quem do grupo precisa editar (**Editor**) ou só ler (**Leitor**). Professor e cliente, se forem receber, como **Leitor**.
3. As subpastas e os arquivos herdam esse acesso.

**PDF do Monday (público):**
1. Abrir `01 Projeto`, botão direito em `Monday_EquiDados_quadro.pdf` > **Compartilhar**.
2. **Acesso geral: Qualquer pessoa com o link**, papel **Leitor**.
3. **Copiar link** e guardar: é o link que vai para a página Links do site (ENTREGA_GOOGLE_SITE.md, E2 passo 3).
4. Não mudar o acesso da pasta `01 Projeto` nem da pasta principal: só o arquivo fica aberto.

## 3. Conferir (numa janela anônima, sem login Google)

- O link do PDF do Monday **abre** e mostra as 2 páginas do quadro.
- O link da pasta `EquiDados - Documentação` **pede login** ("Você precisa de acesso").
- O link de qualquer outro arquivo (por exemplo, o manual) **pede login**.
- No Drive logado: a pasta tem as 7 subpastas e os 20 itens; os `.pptx` e o `.docx` aparecem com o ícone do Office (não foram convertidos).
- Nenhum arquivo `.xlsx` do Monday, `.env` ou arquivo de senha foi enviado.

## 4. Depois

- Usar o link copiado no passo 2 em **E2, passo 3** do [ENTREGA_GOOGLE_SITE.md](ENTREGA_GOOGLE_SITE.md) (o link do Drive tem preferência sobre o do GitHub).
- Quando um documento for regerado no repositório (manual, relatório, decks), enviar a versão nova pelo Drive com **Gerenciar versões** > **Enviar nova versão**, para o link continuar o mesmo. Isso vale sobretudo para o PDF do Monday, cujo link está no site.

## Quadro de controle

| Tarefa | Responsável | Data e hora | Situação |
|---|---|---|---|
| Pasta `EquiDados - Documentação` criada, acesso Restrito | | | |
| 19 arquivos + atalho enviados, sem conversão | | | |
| Equipe adicionada na pasta | | | |
| PDF do Monday público (Leitor) e link copiado | | | |
| Conferência na janela anônima | | | |
| Link do Monday aplicado no site (E2 passo 3) | | | |
