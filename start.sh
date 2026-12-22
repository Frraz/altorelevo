#!/usr/bin/env bash
# Sobe o site da Alto Relevo localmente e abre no navegador.
#
#   ./start.sh          gera o site final (pasta web/out) e serve como em produção (rápido)
#   ./start.sh --dev    modo de edição: recarrega sozinho ao salvar (mais lento)
#
# Para parar: Ctrl+C neste terminal.

set -euo pipefail

RAIZ="$(cd "$(dirname "$0")" && pwd)"
WEB="$RAIZ/web"
MODO="final"
[[ "${1:-}" == "--dev" ]] && MODO="dev"

export PATH="$HOME/.local/bin:$PATH"

falha() { echo "✗ $*" >&2; exit 1; }

command -v node >/dev/null || falha "Node.js não encontrado. Instale o Node 20 ou mais novo."
command -v pnpm >/dev/null || falha "pnpm não encontrado. Instale com: npm install -g pnpm"

cd "$WEB"

# dependências: instala na primeira vez ou quando o package.json mudar
if [[ ! -d node_modules || package.json -nt node_modules ]]; then
  echo "→ Instalando dependências…"
  pnpm install
  touch node_modules
fi

# primeira porta livre a partir de 3000
porta_livre() {
  local p=$1
  while (exec 3<>"/dev/tcp/127.0.0.1/$p") 2>/dev/null; do p=$((p + 1)); done
  echo "$p"
}
PORTA="$(porta_livre 3000)"
URL="http://localhost:$PORTA"

# abre o navegador assim que o servidor responder
abrir_quando_pronto() {
  for _ in $(seq 1 120); do
    if curl -s -o /dev/null "$URL"; then
      xdg-open "$URL" >/dev/null 2>&1 || echo "→ Abra no navegador: $URL"
      return
    fi
    sleep 0.5
  done
  echo "→ O servidor demorou a responder. Tente abrir: $URL"
}

if [[ "$MODO" == "final" ]]; then
  echo "→ Gerando o site final…"
  pnpm build
  command -v python3 >/dev/null || falha "python3 não encontrado (usado para servir a pasta web/out)."
  echo "→ Site final em $URL"
  abrir_quando_pronto &
  exec python3 -m http.server "$PORTA" --bind 127.0.0.1 --directory "$WEB/out"
else
  echo "→ Modo de edição em $URL (para ver a velocidade real, use ./start.sh sem --dev)"
  abrir_quando_pronto &
  exec pnpm dev --port "$PORTA"
fi
