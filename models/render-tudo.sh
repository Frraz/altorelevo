#!/usr/bin/env bash
# Renderiza as fotos finais do catálogo e exporta os modelos 3D do site.
#   bash models/render-tudo.sh            todas as peças
#   bash models/render-tudo.sh vaso-parametrico mapa-topografico   só estas
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
WEB_3D_DESATIVADO="dragao-articulado luminaria-litofania chaveiro-nome letreiro-3d suporte-celular mapa-topografico logo-placa"
if [[ $# -gt 0 ]]; then PECAS="$*"; else PECAS=$(ls src/pecas/*.py | xargs -n1 basename | sed 's/\.py$//; s/_/-/g'); fi
for p in $PECAS; do
  extra=""
  : # GLB do site: blender -b -P src/run.py -- <peça> --glb e depois ./otimizar-glb.sh
  inicio=$(date +%s)
  blender -b -P src/run.py -- "$p" --foto $extra >"/tmp/render-$p.log" 2>&1 || { echo "ERRO $p (veja /tmp/render-$p.log)"; continue; }
  echo "ok  $p  $(( $(date +%s) - inicio ))s"
done
