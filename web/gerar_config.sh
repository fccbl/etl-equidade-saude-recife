#!/bin/sh
# Gera web/config.js no build (Render) a partir de variaveis de ambiente. A chave NUNCA e commitada.
#   EQUIDADOS_WEB_API_URL   ex.: https://equidados-api.onrender.com
#   EQUIDADOS_WEB_API_KEY   chave de leitura criada so para esta tela
set -eu
: "${EQUIDADOS_WEB_API_URL:?defina EQUIDADOS_WEB_API_URL}"
: "${EQUIDADOS_WEB_API_KEY:?defina EQUIDADOS_WEB_API_KEY}"
cat > web/config.js <<EOF
window.EQUIDADOS_CONFIG = { apiUrl: "${EQUIDADOS_WEB_API_URL}", apiKey: "${EQUIDADOS_WEB_API_KEY}" };
EOF
echo "web/config.js gerado"
