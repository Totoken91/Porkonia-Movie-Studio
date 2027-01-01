export PONT=/tmp/loupe/m; cd /tmp/loupe/bib
while pgrep -f "fin.sh" >/dev/null; do sleep 2; done
N=$(python -c "import arriere as a;print(*a.LISTE)" 2>/dev/null | tail -1); set -- $N; A=(); B=(); i=0; for n in $N; do [ $((i%2)) = 0 ] && A+=($n) || B+=($n); i=$((i+1)); done
python serie.py /tmp/loupe/arriere "${A[@]}" > /tmp/ca.log 2>&1 & python serie.py /tmp/loupe/arriere "${B[@]}" > /tmp/cb.log 2>&1; wait; echo CUIT >> /tmp/cb.log
