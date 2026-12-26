# Trailer du Pombardeur Turbo Ambré 3000

État : vidéo terminée le 26 décembre 2026 (1 min 26, 1440 x 1080, 25 images par seconde, son à -14 LUFS environ), en attente du retour de Kenny. Les chiffres et le charabia technique des fiches sont des propositions, pas du canon.

- La vidéo : `trailer-pombardeur-3000.mp4` (pleine qualité, dans les fichiers du projet) et `trailer-pombardeur-3000-720p.mp4` (version légère, aussi sur GitHub).
- `planche-18-plans.jpg` : les 18 plans. `plans/` : un par un, avec minutage, voix et mouvements dans `index.html`.
- `code/decors.py` : un décor par plan autour des modèles .blend du Pombardeur. `film.py` : les mouvements et le rendu (`python3 film.py plan largeur hauteur passes dossier [debut fin pas]`, reprend là où il s'est arrêté).
- `code/image.py` : finition de chaque plan, avec `temps.py` qui supprime le grain clignotant en moyennant chaque image avec ses voisines ; `scint.py` mesure le clignotement.
- `code/bande.py` : voix, musique et bruitages calés sur les coupes. `obs.py` : titres et fiches du Ministère.
- Montage : les 18 plans et `bande.wav` assemblés, puis `habillage-canal-pork-3000/monter.py` avec `--titres titres.json --observation observation.json`.
- `planet.c` se compile en `planet` (gcc -O3 -fopenmp). La salle à manger charge quatre porko-citoyens en .blend.
- Dans le film, le meuble a gagné des phares, un pare-chocs et une plaque PK 3000 sur ses petits côtés (`bouts()` dans `decors.py`) ; les modèles .blend ne les ont pas encore.
