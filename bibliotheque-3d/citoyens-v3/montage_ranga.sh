#!/bin/bash
# Assemble les images de film_ranga.py avec le morceau.   montage_ranga.sh dossier_images morceau.mp3 sortie.mp4
# DEPART doit être la valeur affichée par film_ranga.py ; -shortest n'est pas utilisé, la durée vient du nombre d'images.
set -e
DEPART=${DEPART:-62.91}; N=$(ls "$1"/*.png | wc -l); D=$(python3 -c "print($N/25)"); F=$(python3 -c "print($N/25-1.1)")
ffmpeg -v error -y -framerate 25 -i "$1/%04d.png" -ss "$DEPART" -t "$D" -i "$2" -map 0:v -map 1:a -map_metadata -1 \
  -vf "scale=960:720:flags=lanczos,fade=t=in:d=0.25,fade=t=out:st=$(python3 -c "print($N/25-.45)"):d=0.45" -af "afade=t=in:d=0.3,afade=t=out:st=$F:d=1.1" \
  -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$3"
