# Steaky (« Steak Freaky »)

Le steak vivant de la Porkopédia, repris tel qu'il est sur ses portraits : tranche de porc bordée de gras, yeux bleus écarquillés, langue géante, assiette émaillée ébréchée. Ce n'est pas un cochon : il a son propre modèle et son propre squelette.

![Steaky au comptoir](apercus/portrait.jpg)

Tout est fabriqué par le code, sans image extérieure. Seul le contour de la pièce a été mesuré sur son portrait.

| Fichier | Rôle |
| --- | --- |
| `forme.py` | les mesures : contour, yeux, bouche, épaisseur |
| `peindre.py` | les peintures 4096 : chair, dos, gras, langue, iris, émail, bois ; et deux petits motifs répétés (papilles, fibres) pour la vue de très près |
| `steaky.py` | la sculpture, les matières et le squelette ; `regard()` règle les yeux |
| `scene.py` | son décor (comptoir, balance, chope, cuisine) ou un studio gris |
| `images.py` | les photos |
| `lisser.py` | enlève le grain flou qui clignote dans une suite d'images |
| `film.py` | la séquence animée : `pose(r, t)` donne la pose à l'instant t |

```
python3 peindre.py peintures 4096
python3 steaky.py peintures steaky.blend
python3 images.py steaky.blend peintures images 1600 96 portrait yeux viande langue
python3 film.py steaky.blend peintures film 800 16 0 190
python3 lisser.py film film-lisse
bash montage.sh film-lisse steaky.mp4
```

## L'animer

Os : `racine`, `corps`, `tete` (la moitié haute), `oeil_g/d`, `paup_haut_g/d`, `paup_bas_g/d`, `langue_0` à `langue_9`.
Pour la langue, une rotation x positive la soulève, une rotation z la tourne. Une rotation x négative la fait passer à travers l'assiette.
Le film ne recalcule que la zone autour de Steaky (`ZONE` dans `film.py`) ; le reste vient de `fond.png`.

## En 3D dans le navigateur

Le dossier `web/` fabrique une page où Steaky vit tout seul : il respire, cligne, regarde celui qui le regarde, remue la langue et se lèche de temps en temps. On le fait tourner et on le touche pour le faire réagir.

```
python3 web/leger.py steaky.blend peintures leger        # steaky.glb : 246 000 triangles affichés, textures et squelette compris
python3 web/panorama.py steaky.blend peintures cuisine.jpg
npm pack three@0.180.0 && tar xzf three-0.180.0.tgz
bash web/page.sh leger/steaky.glb cuisine.jpg package page peintures
```

La chair de la page a son propre éclairage (fonction `chair` de `web/steaky.js`) : le rouge s'étale plus loin que le vert et le bleu, comme dans de la vraie viande, et la salive brille par plaques. Une petite lumière suit la caméra, comme le flash de ses photos.

`steaky.glb` s'ouvre aussi dans un autre moteur 3D (Unity, Godot, Unreal) ; l'animation d'attente, elle, est calculée par `web/steaky.js` (fonction `vivre`).
