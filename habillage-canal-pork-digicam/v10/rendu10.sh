#!/bin/bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "$src"/rendu-XXXXXXXX)
echo "Sorties dans $work"
export PYTHONPATH="$src:$src/..:${PYTHONPATH:-}"
cd "$work"
ln -s "$src/../polices" polices
mkdir -p raw10 v10
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=8 LP_NUM_THREADS=1
bash "$src/bake.sh"
export OMP_NUM_THREADS=2
for mod in optic10 chrome10; do
 jobs10=()
 for i in 0 1 2 3; do
   python "$src/$mod.py" "$i" &
   jobs10+=("$!")
 done
 for id in "${jobs10[@]}"; do wait "$id"; done
done
bash "$src/process10.sh"
python "$src/logo10.py"
python "$src/foley10.py"
python "$src/mix10.py"
bash "$src/export10.sh"
