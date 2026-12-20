#!/bin/bash
set -eu
if [ "$#" != 2 ]; then
  echo 'Uso: bash reproducir.sh directorio-fuentes salida-nueva' >&2
  exit 1
fi
src=$(realpath "$1")
mkdir "$2"
out=$(realpath "$2")
cd "$(dirname "$0")"
python3 -B pruebas.py
python3 -B piloto.py "$src" "$out/plan"
python3 -B evaluar.py "$src" "$out/plan" respuestas.json "$out/final"
python3 -B preservar.py "$src" "$out/plan" "$out/final"
python3 -B informe.py "$out/final" "$out/plan"
