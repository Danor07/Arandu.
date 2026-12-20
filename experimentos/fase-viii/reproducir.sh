#!/bin/bash
set -eu
if [ "$#" != 3 ]; then
  echo "Uso: bash reproducir.sh checkout-10.5 checkout-10.8 salida-nueva" >&2
  exit 1
fi
old=$(realpath "$1")
new=$(realpath "$2")
mkdir "$3"
out=$(realpath "$3")
cd "$(dirname "$0")"
python3 -B pruebas.py
python3 -B evaluar.py "$old" "$new" propuestas.json "$out/piloto"
python3 -B resumen.py "$out/piloto"
python3 -B historico.py "$old" "$new" "$out/historia"
python3 -B reparar.py "$old" "$new" "$out/historia" "$out/reparado"
python3 -B comprobar.py "$out/piloto" "$out/historia" "$out/reparado"
