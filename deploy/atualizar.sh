#!/usr/bin/env bash
# Atualiza o site no VPS: baixa o código novo, reconstrói e reinicia o container.
#   ./deploy/atualizar.sh
set -euo pipefail
cd "$(dirname "$0")/.."
git pull --ff-only
docker compose up -d --build
docker image prune -f
echo "✓ Site atualizado."
