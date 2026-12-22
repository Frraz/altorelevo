#!/usr/bin/env bash
# Converte os quadros do giro (models/giro-src/<slug>/{i,g}-NN.png, de models/src/girar.py)
# para WebP em public/giro/<slug>/<largura>/ e reescreve src/content/giro.json.
#   bash scripts/giro.sh            -> todas as peças com quadros
#   bash scripts/giro.sh slug ...   -> só essas (o manifest continua com todas)
set -euo pipefail
cd "$(dirname "$0")/.."
ORIG=../models/giro-src
LARGURAS=(800 520)
shopt -s nullglob
if [ $# -gt 0 ]; then slugs=("$@"); else slugs=(); for d in "$ORIG"/*/; do slugs+=("$(basename "$d")"); done; fi
for slug in "${slugs[@]}"; do
  for w in "${LARGURAS[@]}"; do
    mkdir -p "public/giro/$slug/$w"
    rm -f "public/giro/$slug/$w"/*.webp
    for f in "$ORIG/$slug"/[ig]-*.png; do
      q=$([ "$w" = 520 ] && echo 74 || echo 80)
      magick "$f" -resize "${w}x" -strip -define webp:alpha-quality=90 -quality "$q" "public/giro/$slug/$w/$(basename "${f%.png}").webp"
    done
  done
  echo "ok  $slug ($(ls "$ORIG/$slug"/i-*.png 2>/dev/null | wc -l) impressão, $(ls "$ORIG/$slug"/g-*.png | wc -l) giro)"
done
# manifest: o que existe em public/giro
node -e '
const fs = require("fs"), path = require("path");
const raiz = "public/giro", out = {};
for (const slug of fs.existsSync(raiz) ? fs.readdirSync(raiz).sort() : []) {
  const larguras = fs.readdirSync(path.join(raiz, slug)).map(Number).filter(Boolean).sort((a, b) => b - a);
  if (!larguras.length) continue;
  const arqs = fs.readdirSync(path.join(raiz, slug, String(larguras[0])));
  const impressao = arqs.filter((a) => a.startsWith("i-")).length;
  const giro = arqs.filter((a) => a.startsWith("g-")).length;
  if (!giro) continue;
  out[slug] = { larguras, impressao, giro, proporcao: 1.25 };
}
fs.writeFileSync("src/content/giro.json", JSON.stringify(out, null, 2) + "\n");
console.log("giro.json:", Object.keys(out).join(", ") || "(vazio)");
'
