#!/usr/bin/env bash
# Renderiza várias peças em sequência.
#   ./lote.sh previa slug1 slug2 ...   -> models/previas/lote/<slug>.png (800x1000, 128 amostras)
#   ./lote.sh foto   slug1 slug2 ...   -> web/catalogo-originais/<slug>.png (1280x1600)
#   ./lote.sh foto todas               -> todas as peças de src/pecas
#   ./lote.sh giro   slug1 slug2 ...   -> models/giro-src/<slug>/ (logo-placa: 31 quadros de inclinação)
set -u
cd "$(dirname "$0")"
modo=$1; shift
if [ "${1:-}" = "todas" ]; then
  set -- $(ls src/pecas/*.py | xargs -n1 basename | sed 's/\.py$//; s/_/-/g')
fi
mkdir -p logs previas/lote
total=$#; feitas=0; soma=0
progresso=logs/lote.txt
echo "=== lote $modo: $total peças, início $(date "+%d/%m %H:%M")" >> "$progresso"
for s in "$@"; do
  t0=$(date +%s)
  echo "$(date '+%H:%M') renderizando $s ($((feitas + 1))/$total)" >> "$progresso"
  if [ "$modo" = foto ]; then
    cmd=(blender -b --python-exit-code 1 -P src/run.py -- "$s" --foto)
  elif [ "$modo" = giro ]; then
    rm -rf "giro-src/$s"
    extra=(); [ "$s" = logo-placa ] && extra=(--inclinar=31)
    cmd=(blender -b --python-exit-code 1 -P src/girar.py -- "$s" "${extra[@]}")
  else
    cmd=(blender -b --python-exit-code 1 -P src/run.py -- "$s" --previa --amostras=128 --tam=800x1000 "--saida=models/previas/lote/$s.png")
  fi
  if nice "${cmd[@]}" > "logs/$s.log" 2>&1; then
    dt=$(( $(date +%s) - t0 )); feitas=$((feitas + 1)); soma=$((soma + dt))
    resta=$(( (total - feitas) * soma / feitas ))
    echo "ok $s ${dt}s"
    echo "$(date '+%H:%M') ok $s em $((dt / 60)) min · faltam $((total - feitas)) · término previsto $(date -d "+${resta} sec" '+%d/%m %H:%M')" >> "$progresso"
    # já publica no site (public/), sem esperar o lote inteiro
    if [ "$modo" = foto ]; then bash ../web/scripts/imagens-catalogo.sh "$s" > /dev/null; fi
    if [ "$modo" = giro ]; then bash ../web/scripts/giro.sh "$s" > /dev/null; fi
  else
    echo "ERRO $s (logs/$s.log)"
    feitas=$((feitas + 1)); echo "$(date '+%H:%M') ERRO $s (logs/$s.log)" >> "$progresso"
  fi
done
echo "$(date '+%d/%m %H:%M') lote terminado" >> "$progresso"
