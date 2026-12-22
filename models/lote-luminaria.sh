#!/usr/bin/env bash
# Espera o lote final acabar e refaz o giro da luminária (falhou por um bug já corrigido em girar.py).
cd "$(dirname "$0")"
while kill -0 285528 2>/dev/null; do sleep 60; done
./lote.sh giro luminaria-litofania
echo FIM
