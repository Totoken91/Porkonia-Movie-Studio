# scq.sh [spp] : tout refaire ; RAPIDE=1 : seulement vue et rangement
. /home/user/venv/bin/activate; export PONT=/home/user/w/m; cd /home/user/w/bib; N=quais-superposes; D=/home/user/w/scn/$N
python scene_tirer.py $N salle_quais.py x /tmp/x.png scene 2>&1 | tail -1 && python /tmp/sq.py
if [ -z "$RAPIDE" ]; then
[ -f $D/quais-loin.glb ] && [ -z "$LOIN" ] || python quais_loin.py ${F:-/home/user/w/page/modeles} 2>&1 | grep "fer\|quais-loin\|Error\|line"
python - <<'P'
# la liste du paquet : chaque pièce avec ses réglages, la façade lointaine telle quelle
import json,os
D='/home/user/w/scn/quais-superposes/'; S=json.load(open(D+'scene.json')); R=json.load(open(D+'reglages.json')); L=[]
for p in S['pieces']: L.append(dict(nom=p,fichier=D+'quais-loin.glb',tri=9999,px=2048) if p=='quais-loin' else dict(nom=p,fichier=f'/home/user/w/page/modeles/{p}.glb',**R[p]))
json.dump(L,open(D+'paquet.json','w'),indent=0)
P
(cd /tmp/t3; node scene_paquet.mjs $D/paquet.json $D/paquet.glb | tail -32)
python scene_sondes.py $N ${1:-48} 2>&1 | grep "moyenne\|Error\|Trace\|matière\|fini"; fi
python scene_ranger.py $N
