#!/bin/bash
# generate_all.sh OUTDIR [COUNT] [SEED]: COUNT bare urchins of each species into OUTDIR/<species>/
set -euo pipefail
out=${1:?usage: generate_all.sh OUTDIR [COUNT] [SEED]}; n=${2:-30}; seed=${3:-1}
here=$(cd "$(dirname "$0")" && pwd)
for g in "$here"/generators/*.py; do
  s=$(basename "$g" .py)
  mkdir -p "$out/$s"
  blender -b --python "$g" -- "$out/$s" --count "$n" --seed "$seed" > "$out/$s.log" 2>&1
  echo "$s: $(ls "$out/$s"/*.glb | wc -l) glbs"
done
