#!/usr/bin/env bash
# Giro v2: 144 quadros por volta, catcher liso, celular novo (e a foto do suporte).
cd "$(dirname "$0")"
./lote.sh foto suporte-celular
./lote.sh giro suporte-celular dragao-articulado luminaria-litofania chaveiro-nome letreiro-3d
echo FIM
