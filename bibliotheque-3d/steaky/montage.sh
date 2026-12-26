#!/bin/bash
# usage : montage.sh <dossier d'images> <sortie.mp4> ; pose la zone recalculée sur le plan entier, bords fondus
set -e
read -r X Y L H <<< "$(python3 - "$(dirname "$0")" "$1/fond.png" <<'P'
import re, sys, struct
z = eval(re.search(r'^ZONE = (.*)$', open(sys.argv[1] + '/film.py').read(), re.M)[1]); w, h = struct.unpack('>II', open(sys.argv[2], 'rb').read(24)[16:])
print(int(z[0] * w) + 2, int((1 - z[3]) * h) + 2, int((z[1] - z[0]) * w) - 4, int((z[3] - z[2]) * h) - 4)
P
)"
B=14
ffmpeg -y -v error -loop 1 -framerate 25 -i "$1/fond.png" -framerate 25 -i "$1/%04d.jpg" -filter_complex "[1]crop=$L:$H:$X:$Y,format=gbrap,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(min(min(X,W-1-X),min(Y,H-1-Y))/$B,0,1)'[z];[0]format=gbrp[f];[f][z]overlay=$X:$Y:shortest=1:format=gbrp,format=yuv420p" -c:v libx264 -crf 16 -preset slow -movflags +faststart "$2"
