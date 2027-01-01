# suivi.sh : revoit chaque pièce finie et prépare sa copie pour la page, tant que la file tourne
cd "$(dirname "$0")"; export PONT=${PONT:-/tmp/m} LARG=560 SPP=8
while true; do for f in ../final/*/*.glb; do n=$(basename $f .glb); [ $n = citoyen-court ] && continue; [ $f -nt ../final/fiches/$n.json ] && [ $(($(date +%s)-$(stat -c %Y $f))) -lt 20 ] && continue; [ ../r/b_$n.jpg -nt $f ] || { python revue.py ../r/b $f >/dev/null 2>&1; mv ../r/b/$n.jpg ../r/b_$n.jpg; }; done; sleep 20; done
