# Trailer du Pombardeur Turbo Ambré 3000

État : plans fixes montrés à Kenny le 26 décembre 2026, en attente de son accord. Le rendu vidéo n'est pas lancé.

- `planche-18-plans.jpg` : les 18 plans. `plans/` : un par un, avec minutage, voix et mouvements dans `index.html`.
- `code/decors.py` : un décor par plan autour des modèles .blend du Pombardeur (`python3 decors.py plan largeur hauteur passes sortie.exr`), `fini.py` la finition 3000, `habille.py` logo, titres et vision d'observation (utilise le dossier `habillage-canal-pork-3000/`).
- `planet.c` se compile en `planet` (gcc -O3 -fopenmp). La salle à manger charge quatre porko-citoyens en .blend.
- Dans le film, le meuble a gagné des phares, un pare-chocs et une plaque PK 3000 sur ses petits côtés (`bouts()` dans `decors.py`) ; les modèles .blend ne les ont pas encore.
