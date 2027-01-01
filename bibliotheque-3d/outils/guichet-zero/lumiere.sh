cd .; for g in $@; do NU=1 GROUPE=$g PC=25 ECH=32 SORTIE=./rendus/g_$g.exr python scene.py > /tmp/g_$g.log 2>&1 & done; wait
