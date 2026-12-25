#!/bin/bash
# reprise.sh : remonte l'atelier a partir des fichiers recus. A lancer dans le dossier ou ils sont poses.
# DOIT finir dans /home/claude/tap (chemin ecrit en dur dans fig.py, salle.py, cine.py, pops.py). Autre dossier : DEST=/chemin bash reprise.sh
set -e
SRC=$(cd "$(dirname "$0")" && pwd); DEST=${DEST:-/home/claude/tap}
pip install --break-system-packages -q numpy scipy opencv-python-headless shapely pillow
mkdir -p "$DEST/son" "$DEST/seg" "$DEST/seg60" /home/claude/envoi
[ "$SRC" = "$DEST" ] || cp "$SRC"/*.py "$SRC"/*.c "$SRC"/*.sh "$SRC"/*.mp3 "$DEST"/
cd "$DEST"; [ "$DEST" = /home/claude/tap ] || sed -i "s#/home/claude/tap#$DEST#g" *.py
ffmpeg -v error -y -i voix_brut.mp3 -ar 48000 -ac 1 voix.wav
ffmpeg -v error -y -i mus_principale.mp3 -ar 48000 -ac 2 mus.wav
for n in banquet bataille chute clac corbeaux dragon fil macon marteau mus_kenny mus_salle panier projo reacteurs sousmarin toc wc; do ffmpeg -v error -y -i $n.mp3 -ar 48000 -ac 2 son/$n.wav; done
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC brod.c -o libbrod.so -lm
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC salle.c -o libsalle.so -lm
gcc -O3 -march=native -ffast-math -shared -fPIC post.c -o libpost.so -lm
for i in $(seq -f %03g 0 71); do echo "file 'seg/$i.mkv'"; done > liste.txt
for i in $(seq -f %03g 0 143); do echo "file 'seg60/$i.mkv'"; done > l60.txt
python3 mix.py > mix.log
echo "atelier pret dans $DEST"
