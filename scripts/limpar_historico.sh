#!/usr/bin/env bash
# Reescreve o historico do git ANTES do primeiro push: remove do historico inteiro os arquivos de detalhe do CNES
# (que, nos commits antigos, traziam CPF de diretores, e-mails e telefones) e uniformiza o e-mail dos autores.
# Os arquivos atuais ja estao limpos (sem dado pessoal): sao recolocados num commit novo.
#
# Uso (na raiz do repositorio, com o Git Bash):
#     bash scripts/limpar_historico.sh SEU_EMAIL_PUBLICO [--sim]
#   SEU_EMAIL_PUBLICO: o e-mail que ficara visivel nos commits no GitHub (use o noreply do GitHub se preferir:
#                      github.com > Settings > Emails > "Keep my email addresses private").
#   --sim: nao pede confirmacao.
#
# Seguranca: so roda se NAO houver remote (nada foi enviado). Antes de reescrever, guarda uma copia completa em
# ../<pasta>-backup-antes-da-limpeza (ela ainda tem o dado pessoal: apague depois de conferir).
set -euo pipefail

EMAIL="${1:-}"; CONFIRMA="${2:-}"
[ -n "$EMAIL" ] || { echo "Informe o e-mail publico: bash scripts/limpar_historico.sh SEU_EMAIL"; exit 2; }
git rev-parse --git-dir >/dev/null 2>&1 || { echo "Rode na raiz do repositorio."; exit 2; }
[ -z "$(git remote)" ] || { echo "Ha remote configurado: o historico pode ja ter sido enviado. Reescrever exigiria force push; pare e avalie."; exit 3; }
[ -z "$(git status --porcelain)" ] || { echo "Ha alteracoes nao commitadas. Commite ou descarte antes."; exit 3; }

ARQUIVOS=(data/bronze/cnes/estabelecimentos_detalhe_recife_*.json)
PASTA="$(basename "$PWD")"; BACKUP="../${PASTA}-backup-antes-da-limpeza"
TMP="$(mktemp -d)"

echo "Repositorio: $PWD ($(git rev-list --count HEAD) commits)"
echo "Arquivos que serao removidos do historico e recolocados limpos: ${ARQUIVOS[*]}"
echo "E-mail de todos os commits passara a ser: $EMAIL"
echo "Backup completo em: $BACKUP"
if [ "$CONFIRMA" != "--sim" ]; then read -r -p "Continuar? (digite sim) " r; [ "$r" = "sim" ] || { echo "Cancelado."; exit 1; }; fi

[ ! -e "$BACKUP" ] || { echo "Ja existe $BACKUP; remova ou renomeie."; exit 3; }
git clone --quiet . "$BACKUP"
for f in "${ARQUIVOS[@]}"; do git show "HEAD:$f" > "$TMP/$(basename "$f")"; done        # versoes atuais (sem dado pessoal)

LISTA="${ARQUIVOS[*]}"
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --prune-empty \
  --index-filter "git rm -q --cached --ignore-unmatch $LISTA" \
  --env-filter "export GIT_AUTHOR_EMAIL='$EMAIL' GIT_COMMITTER_EMAIL='$EMAIL'" -- --all >/dev/null 2>&1

for f in "${ARQUIVOS[@]}"; do cp "$TMP/$(basename "$f")" "$f"; done
git add -- "${ARQUIVOS[@]}"
git -c user.email="$EMAIL" commit -q -m "Bronze do CNES (detalhe) sem dados pessoais (LGPD)"

# apaga a copia que o filter-branch guarda do historico antigo e os objetos soltos
rm -rf .git/refs/original
git reflog expire --expire=now --all
git gc -q --prune=now --aggressive
rm -rf "$TMP"

echo; echo "Pronto: $(git rev-list --count HEAD) commits. Conferindo:"
python scripts/checar_antes_do_push.py || true
echo; echo "Se estiver tudo certo, apague o backup (ele tem o dado pessoal): rm -rf \"$BACKUP\""
