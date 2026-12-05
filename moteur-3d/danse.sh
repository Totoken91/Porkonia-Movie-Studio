#!/bin/sh
# Une danse 3D Porko en une commande, avec le moteur du clip « Sous la neige de Douzi City ».
#   ./danse.sh martin [secondes] [sortie.mp4]   Martin Plaisir (le Danseur), sa danse souple de 32 temps, au studio
#   ./danse.sh ranga  [secondes] [sortie.mp4]   les Ranga Boyz (Kevin Ranga et ses six danseurs, Porko citoyens en satin pailleté), la chorégraphie entière
# Par défaut : la danse entière (21 s) ; « 4 » pour un essai rapide de 4 s.
# Sortie : un MP4 brut 768 x 576 à 50 i/s, sans son ni habillage. Pour une vidéo Canal Pork, passer ensuite par habillage-canal-pork/.
# Compte 0,25 à 1 s de calcul par trame sur deux cœurs : 4 à 15 min pour la danse entière.
set -e
cd "$(dirname "$0")"
who=${1:-martin}; secs=${2:-21}; out=${3:-danse-$who.mp4}
case "$who" in
  martin) K=44; B0=320 ;;   # plan 44 : Martin Plaisir au studio, temps 320 à 352 du morceau
  ranga)  K=47; B0=96  ;;   # plan 47 : la démo des Ranga Boyz au studio, temps 96 à 128
  *) echo "usage : ./danse.sh martin|ranga [secondes] [sortie.mp4]"; exit 1 ;;
esac
[ -x ./filmclip ] || { python3 tex.py && ./buildclip.sh; }
[ -x ./filmclip ] || { echo "la compilation a échoué (gcc avec OpenMP requis)"; exit 1; }
ts=$(python3 -c "print(f'{0.191 + $B0 * 0.6602:.4f}')")
n=$(python3 -c "print(int(round(min($secs, 21.12) * 50)))")
raw=$(mktemp /tmp/danse_XXXX.rgb)
echo "rendu de $n trames (plan $K)..."
# une trame = 576 x 288 ; la trame f est à l'instant f / 50 - 1 s dans le plan
CLIP="$ts 21.1264 0.8 0 0 0 1 0" ./filmclip 50 $((50 + n)) $((900 + 100 * K)) noaa > "$raw"
python3 - "$raw" "$out" <<'Q'
import sys, subprocess, numpy as np
raw, out = sys.argv[1], sys.argv[2]
W, H = 576, 288
f = np.fromfile(raw, np.uint8).reshape(-1, H, W, 3)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "576x576", "-r", "50", "-i", "-",
                      "-vf", "scale=768:576:flags=lanczos", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i, fl in enumerate(f):                      # chaque trame tient une ligne sur deux : la trame paire les lignes paires, l'impaire les impaires
    par = i & 1; fr = np.empty((2 * H, W, 3), np.float32); fl = fl.astype(np.float32)
    fr[par::2] = fl
    nb = np.vstack([fl[:1], fl]) if par else np.vstack([fl, fl[-1:]])
    fr[1 - par::2] = 0.5 * (nb[:-1] + nb[1:])   # les lignes manquantes : la moyenne de leurs voisines
    p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print("fini :", out, f"({len(f) / 50:.1f} s)")
Q
rm -f "$raw"
