#!/bin/bash
set -eu
if [ "$#" != 2 ]; then
  echo 'Uso: bash reproducir.sh fuentes salida-nueva' >&2
  exit 1
fi
src=$(realpath "$1")
mkdir "$2"
out=$(realpath "$2")
cd "$(dirname "$0")"
python3 -B pruebas.py
python3 -B fases.py "$src" "$out" respuestas.json
python3 -B enlaces.py "$src" "$out" plan
python3 -B calificar.py "$src" "$out"
python3 -B enlaces.py "$src" "$out" grade
python3 -B informe.py "$out"
python3 -B verificar.py "$out"
