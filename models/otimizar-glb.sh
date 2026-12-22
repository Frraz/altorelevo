#!/usr/bin/env bash
# Comprime os modelos exportados (models/glb-bruto) para o site (web/public/modelos), com meshopt.
# Peças com detalhe fino na malha (litofania, relevo do mapa) não passam por simplificação.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../web/public/modelos
for f in glb-bruto/*.glb; do
  nome=$(basename "$f")
  simplificar=true
  [[ "$nome" == luminaria-litofania.glb || "$nome" == mapa-topografico.glb ]] && simplificar=false
  npx -y @gltf-transform/cli optimize "$f" "../web/public/modelos/$nome" --compress meshopt --palette false \
    --instance false --simplify $simplificar --simplify-error 0.0004 --texture-compress false >/dev/null
  echo "ok  $nome  $(du -h "../web/public/modelos/$nome" | cut -f1)"
done
