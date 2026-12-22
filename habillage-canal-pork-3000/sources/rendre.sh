#!/bin/sh
# Recalcule toutes les images 3D (Blender Cycles en Python, processeur seul : 4 a 5 h sur 2 coeurs). Inutile pour habiller une video.
# pip install bpy OpenEXR pyoidn scikit-image shapely opencv-python-headless scipy ; polices : Montserrat, Poppins, DejaVu (chemins Google Fonts du systeme)
set -e; cd "$(dirname "$0")"; mkdir -p f t tour
gcc -O3 -march=native -ffast-math -fopenmp sdf.c -o sdf -lm; gcc -O3 -march=native -ffast-math -fopenmp planet.c -o planet -lm
python3 mesh.py; python3 greeble.py
[ "$1" = prepare ] && exit 0
python3 counter.py f/c_ 1152 864 18 0 48;  python3 tunnel.py f/t_ 960 720 12 47 114          # plan 1, plan 2
python3 ship.py f/s_ 1152 864 10 112 136;  python3 ship.py f/s_ 1152 864 14 136 171; python3 ship.py f/s_ 1152 864 16 171 311   # plan 3
python3 office.py f/o_ 1152 864 18 0 85;   python3 office.py f/z_ 1440 1080 80 85 86          # bureau
python3 logo3000.py logo t/logo.exr;       python3 logo3000.py tour tour 72                    # logo d'angle, cochon des titrages
python3 final.py intro 0 310 intro.mp4;    python3 compact.py                                   # montage de l'intro (sans le son), calques de la fin
