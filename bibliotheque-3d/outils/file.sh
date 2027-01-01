# file.sh P dossier liste.txt : P objets à la fois, lus un à un dans la liste (qu'on peut allonger pendant que ça tourne)
P=$1; D=$2; L=$3; cd "$(dirname "$0")"; export PONT=${PONT:-/tmp/m}; mkdir -p /tmp/lots; touch $L.pris
ouvrier() { while true; do n=$(flock $L.verrou sh -c "grep -vxFf $L.pris $L | head -1 | tee -a $L.pris"); [ -z "$n" ] && { sleep 5; continue; }; [ "$n" = FIN ] && { sed -i '/^FIN$/d' $L.pris; break; }; t=$(date +%s); python serie.py $D $n > /tmp/lots/$n.log 2>&1; echo "$(date +%H:%M) $(($(date +%s)-t))s $(grep -h 'FAIT\|RAT' /tmp/lots/$n.log | cut -c1-150)" >> /tmp/lots/_suite.txt; done; }
i=0; while [ $i -lt $P ]; do ouvrier & i=$((i+1)); done; wait
