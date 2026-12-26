#!/bin/bash
# lot.sh finesse nom...  : fabrique chacun, quatre à la fois (un fil par processus)
f=$1; shift; mkdir -p /tmp/v; cd "$(dirname "$0")"
printf '%s\n' "$@" | OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 xargs -P4 -I{} sh -c "python fabriquer.py {} $f >/tmp/v/f_{} 2>&1; tail -n1 /tmp/v/f_{} | cut -c1-200"
