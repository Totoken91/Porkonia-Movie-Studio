# Remise de médaille : Maman Boule (habillage 3000)

Film de 38 s (56 s avec l'intro et la fin 3000), 23 décembre 2026. Médaille en or, émail et rubis, niveau 12 sur 12 ; au verso : « MOTIF : AUCUN ». Travail terminé selon Kenny (25 décembre 2026). Vidéo légère dans ce dossier ; la pleine qualité (95 Mo) est dans les fichiers du projet Porkonia.

- `medaille.py` : la médaille (les noms gravés sont dans `build()`), avec le cochon 3000 de `habillage-canal-pork-3000/sources/ship.py`.
- `salle.py` : la salle à colonnes. `film.py` : les 7 plans, calés sur la voix. `image.py` : finition. `son_film.py` : mixage.
- `titres.json`, `obs.json` : titrages et vision d'observation pour `monter.py`.
- `voix.mp3` (ElevenLabs v4, « Justin Doré », 3BZLNrQEzQVYs6kPOW4S), `musique.mp3` (ElevenLabs Music v2.5).

## Refaire

Copier dans un même dossier ces fichiers, `habillage-canal-pork-3000/sources/{lib,comp,letters,mesh,ship,greeble}.py`, `sdf.c`, `planet.c` et `alphabet_3000.py`. Le chemin de `son_3000` en tête de `son_film.py` est à adapter.

```sh
pip install bpy OpenEXR opencv-python-headless scipy shapely scikit-image pillow cairocffi
gcc -O3 -march=native -ffast-math -fopenmp sdf.c -o sdf -lm; gcc -O3 -march=native -ffast-math -fopenmp planet.c -o planet -lm
python mesh.py; python greeble.py
python film.py 480 360 8 img 340 575 700        # essais, dans img/
python film.py 864 648 7 0 950 1 f              # tout le film, à lancer deux fois en parallèle : environ 3 h sur 4 cœurs
python son_film.py; python image.py film film.mov
python monter.py film.mov final.mp4 --titres titres.json --observation obs.json   # depuis habillage-canal-pork-3000
```

Piège : l'intensité d'un matériau ou d'une lampe modifiée dans un handler Blender n'est pas toujours relue par Cycles quand les données persistent. Les néons et les lampes sont donc en clés d'animation (`cles`).
