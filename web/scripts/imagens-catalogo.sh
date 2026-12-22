#!/usr/bin/env bash
# Converte as fotos originais do catálogo (renders do Blender) para WebP no tamanho do site.
# Originais em web/catalogo-originais/<slug>.(png|jpg|webp), com o slug de src/content/catalog.ts.
#   bash scripts/imagens-catalogo.sh            -> todas
#   bash scripts/imagens-catalogo.sh slug ...   -> só essas
# Gera public/catalogo/<slug>.webp (1280 px), <slug>-800.webp e <slug>-400.webp, em 4:5.
set -euo pipefail
cd "$(dirname "$0")/.."
shopt -s nullglob
if [ $# -gt 0 ]; then
  arquivos=(); for s in "$@"; do arquivos+=(catalogo-originais/"$s".*); done
else
  arquivos=(catalogo-originais/*.{jpg,jpeg,png,webp})
fi
rm -f public/catalogo/*-640.webp
for f in "${arquivos[@]}"; do
  slug=$(basename "${f%.*}")
  for w in 1280 800 400; do
    h=$(( w * 5 / 4 ))
    sufixo=$([ $w = 1280 ] && echo "" || echo "-$w")
    q=$([ $w = 400 ] && echo 76 || echo 82)
    magick "$f" -auto-orient -gravity center -resize ${w}x${h}^ -extent ${w}x${h} -strip -quality $q "public/catalogo/$slug$sufixo.webp"
  done
  echo "ok  $slug"
done
