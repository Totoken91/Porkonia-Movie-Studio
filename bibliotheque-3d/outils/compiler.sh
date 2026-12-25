#!/bin/sh
# Prépare le moteur maison et compile le pont. Usage : ./compiler.sh dossier-de-travail   (copie de moteur-3d, construite par buildclip.sh)
set -e; ici=$(cd "$(dirname "$0")" && pwd); W=${1:?dossier de travail}
[ -f "$W/filmclip.c" ] && [ -f "$W/txt.bin" ] || { (cd "$W" && python3 tex.py && ./buildclip.sh); }
# deux retouches à la copie seulement : pas de neige posée sur les objets, et les yeux ôtés de la tête (ils sont refaits à part, pour bouger)
sed -e 's/if (snow > 0) {/if (0 \&\& snow > 0) {/' -e 's/^\( *\)UN(sdEll(sub(a, V(0.160f, 0.318f, 0.250f)), V(0.078f \* es, 0.092f \* es, 0.062f \* es)), C_EYE)/\1(void)es;/' -e 's/#include "danseur.h"/#include "danseur_pont.h"/' "$W/filmclip.c" > "$W/moteur.c"
sed -e 's/^\( *\)UN((len(sub(ah, V(0.088f, 0.060f, 0.158f))) - 0.056f) \* hk, D_EYE)/\1;/' -e 's/^\( *\)for (int s = 0; s < 2; s++) { v3 f = sub(p, R->ft\[s\]);/\1if (PBOT == 1) d = 1e9f; if (PBOT != 2) for (int s = 0; s < 2; s++) { v3 f = sub(p, R->ft[s]);/' -e 's/^\( *\/\/ la chemise : la taille\)/    if (PBOT == 1) return d;\n\1/' -e 's/^static __thread int DN_SIDE;/&/' -e '1i static int PBOT;      // 0 : tout ; 1 : les bottines seules ; 2 : tout sauf elles (elles bougent à part)' "$W/danseur.h" > "$W/danseur_pont.h"; [ "$(grep -c PBOT "$W/danseur_pont.h")" = 3 ] || { echo "bottines"; exit 1; }
[ "$(grep -c '(void)es;' "$W/moteur.c")" = 1 ] && ! cmp -s "$W/danseur.h" "$W/danseur_pont.h" || { echo "les yeux n'ont pas été ôtés"; exit 1; }
cp "$ici/pont.c" "$W/pont.c"; cd "$W" && gcc -O3 -ffast-math -march=native -fopenmp -shared -fPIC -w -Dmain=film_main pont.c -o pont.so.neuf -lm && mv pont.so.neuf pont.so && echo "pont.so prêt"
