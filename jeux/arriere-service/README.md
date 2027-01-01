# L'Arrière-Service, niveau zéro

Jeu d'exploration à la première personne dans le Guichet Zéro, généré sans fin, dans le navigateur (ordinateur ou téléphone).
En ligne : https://claude.ai/artifact/3nbRJtDevCUvSFN9pGufAN

On ramasse des bouteilles vides, on les pose aux guichets, la machine rend un jeton de consigne. Avec trois jetons, une porte crème ramène dehors, jamais au bon quai. Sans les trois jetons, elle ressort ailleurs dans le même jaune. Pas de monstre et pas de banquette : la Porkopédia n'en met pas dans ce secteur. Les papiers, le téléphone et les phrases viennent de ses dossiers.

## Lien avec la bibliothèque

Tout ce qu'on voit sort de `bibliotheque-3d/`. Le jeu n'a pas de modèle à lui.

1. Une pièce manque ou doit être refaite : on la fabrique dans `bibliotheque-3d/outils/` et on l'ajoute au catalogue.
2. On l'inscrit dans la liste de `outils/kit.mjs` (triangles visés, tailles de textures).
3. `MODULES=<dossier avec node_modules> node outils/kit.mjs ../../bibliotheque-3d - page` refait `page/murs.glb` et `page/objets.glb`.

Dépendances de l'outil : `@gltf-transform/core`, `extensions`, `functions`, `meshoptimizer`, `sharp`.

## Fichiers de `page/`

- `monde.js` : génération par morceaux de 8 m à partir d'un numéro de relevé, et calcul de la lumière des néons (direct et un rebond). `ouvrier.js` le fait tourner à part.
- `rendu.js` : affichage (three.js 0.170).
- `jeu.js` : déplacements, objets, rencontres, carnet, sauvegarde sur l'appareil.
- `son.js` : tous les sons, fabriqués à la volée.

Pour l'essayer : `python3 -m http.server` dans `page/`, puis ouvrir l'adresse donnée.

## Moquette et plafond

`page/moquette-usure.webp`, `moquette-fibre.webp` et `aureoles.webp` sont les copies de `bibliotheque-3d/matieres-photo/`, tirées de la photo du Guichet Zéro. `rendu.js` les pose en continu sur tout le niveau (pas de carreau de 2 m), et sème les auréoles dans les coins humides.

## Pièges

- `copyTextureToTexture` de three 0.170 peut écrire dans la mauvaise texture si l'unité 0 n'est pas réactivée avant ; `rendu.js` le fait.
- Les dalles de plafond ont un dos à 2 mm du dessous : `kit.mjs` l'enlève avant de simplifier, sinon il passe à travers.
