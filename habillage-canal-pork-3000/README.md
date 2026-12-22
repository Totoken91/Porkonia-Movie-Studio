# Habillage Canal Pork 3000

Troisième habillage de la chaîne, à côté du [VHS](../habillage-canal-pork/README.md) et du [digicam](../habillage-canal-pork-digicam/README.md). **Une vidéo est en VHS, en digicam ou en 3000, jamais un mélange.** Validé par Kenny le 22 décembre 2026 (« c insane ») pour l’intro et l’outro, puis le même jour pour les titrages et le logo d’angle (« je valide ») et la vision d’observation (« j’accepte »).

![Intro](exemple-intro.jpg) ![Titrage](exemple-titrage.jpg) ![Fin](exemple-fin.jpg)

## L'idée

Dans Porkonia, « 3000 » est un programme du gouvernement : « c'est bon les gars, on est dans le futur, allez hop ». L'image est sublime, hyperréaliste et très sérieuse. La fin dit la vérité : tout était projeté par un vieux rétroprojecteur dans un bureau municipal vide. C'est canon : le bureau de démonstration de Porkonia 3000 ferme quand le ventilateur du rétroprojecteur chauffe (fiche « Douzi City » de porkonia-ultime).

## Habiller une vidéo

```sh
pip install opencv-python-headless pillow scipy shapely      # et ffmpeg
python3 monter.py video.mp4 sortie.mp4 --titres titres.json
```

`titres.json` : `[[0.6, 5.2, "Ministère du Porc", "Le cochon amiral"], ...]`, début et fin en secondes de la vidéo d'origine, 3 s au moins par titre.

Le script pose tout : intro, logo d'angle, titrages, fin, son. Il ramène la vidéo à -14 LUFS. Sortie 4:3, 1440x1080, 25 i/s (une vidéo 16:9 est recadrée au centre). Compter environ une demi-seconde de calcul par image.

- **Par défaut, les 6,2 dernières secondes de la vidéo continuent de jouer sur l'écran du bureau** pendant que la caméra recule, et sa musique passe dans un petit haut-parleur. Prévoir donc une fin de vidéo sans information importante : on la voit de loin.
- `--fige` : la dernière image reste figée et la musique 3000 l'accompagne. À prendre quand la vidéo compte jusqu'à la dernière seconde.
- `--sans-intro` : pour un extrait.

## La vision d'observation, le filtre du 3000

Le VHS passe par une bande, le digicam par un petit capteur ; **le 3000 passe par la machine du Ministère, qui analyse tout ce qu'elle voit**. Demande de Kenny du 22 décembre 2026 : hologrammes, schémas, cases bleues fines reliées à des traits droits, « en mode observation ».

![Vision](exemple-observation.jpg)

```sh
python3 monter.py video.mp4 sortie.mp4 --titres titres.json --observation observation.json   # montage complet
python3 observation_3000.py video.mp4 sortie.mp4 observation.json                            # la vision seule, sans son ajouté
```

- **Naissance du plan** : fil de fer bleu, puis un balayage de 0,85 s le rend réel.
- **Cases** verrouillées sur les sujets et suivies toutes seules ; un trait droit mène à la fiche (nom dans l'alphabet au groin, données, schéma ou hologramme).
- **Hologramme en relief** calculé d'après l'image (`relief`), ou cochon 3000 (`cochon`). Schémas : `anneau`, `courbe`, `barres`, et `mesures` entre deux cibles.
- Le format complet du fichier est en tête de `observation_3000.py` ; `observation-exemple.json` est celui de la démonstration `Canal Pork 3000 - vision observation.mp4`.

Méthode : poser une grille sur quelques images de chaque plan, relever les cases, puis contrôler sur images fixes avant le rendu. Un sujet qui grossit vite ou passe derrière un poteau demande plusieurs `reperes` (le suivi seul décroche). Pour un beau relief de visage, donner les `formes` (ellipses : tête, groin, oreilles, chapeau).

Dosage (proposé à Kenny, sans objection) : le fil de fer à chaque changement de lieu, pas à chaque coupe (dans le JSON, un `plan` ouvre toujours sur le fil de fer) ; une ou deux fiches par plan, sur ce qui compte. Ne pas poser une fiche sous le logo (en haut à droite, au-dessus de y = 170) ni sur un titrage (en bas à gauche).

Ton des fiches : la machine est très sérieuse et n'apprend rien d'utile (« année de construction 1911, année officielle 3000 » ; « destination : tout droit »). Jamais de blague signalée.

## Les morceaux

| Fichier | Rôle |
|---|---|
| `Canal Pork 3000 - intro.mp4` | L'intro, 12,4 s, avec son |
| `Canal Pork 3000 - outro.mp4` | La fin de démonstration, 11,8 s (l'image projetée est celle de l'intro) |
| `monter.py` | Le montage complet d'une vidéo |
| `fin_3000.py` | La fin avec n'importe quelle image projetée : `fin(images)` |
| `titres_3000.py` | `titre_3000(t, a, b, intitulé, titre)`, `logo_3000()`, `poser(image, calque)` |
| `observation_3000.py` | La vision d'observation : `Observation(images, spec).image(i, img)`, `bruitages(spec, durée)` |
| `alphabet_3000.py` | L'alphabet dessiné sur mesure (capitales, chiffres, accents) ; le O est un groin |
| `son_3000.py` | Bande-son de l'intro et de la fin |
| `calques/` | Les images du bureau déjà calculées, lumière de l'écran, du projecteur et de la pièce séparées |
| `sources/` | Les scènes 3D et la finition. `sources/rendre.sh` recalcule tout (4 à 5 h) |

## Chronologies

**Intro** (100 à la noire, décalage de 5,1 s dans `sons/music.mp3`) : 0 s compteur sur 1999 ; 1,36 s il se verrouille sur 3000 ; 1,9 s traversée de la machine (panneau « FUTUR, toutes directions (sauf passé) ») ; 4,5 s sortie par la narine, accord ; 7,5 s le 3 se verrouille ; 8,1 s le dernier 0 ; 8,4 à 9,3 s CANAL PORK, lettre par lettre ; 9,3 s les yeux s'allument ; 9,75 s « C'est bon, on est dans le futur. » ; 10,7 s clin d'œil ; 11,8 s coupure de courant.

**Fin** : 0 à 1 s plein cadre ; 1 à 4,4 s la caméra recule ; 5 s l'image se décroche ; 6,2 s NO SIGNAL, la musique ralentit comme un disque qui s'arrête (jamais de fondu simple) ; 9 s l'ampoule grille ; 9,8 s la cafetière démarre ; 11,8 s fin.

## Règles

- **Les deux narines sont les deux « 00 » du milieu de 3000.** C'est l'idée du logo : ne pas écrire 3000 à côté du cochon à la place.
- Jamais de boîte ni de bandeau derrière un texte. Les titres se comptent : quelques-uns par vidéo, pas en continu.
- Matières : émail ivoire à plaques, or, verre bordeaux, néon corail. Pas de violet et bleu fluo de science-fiction générique ; le bleu glacé est réservé aux lignes de la vision d'observation, le corail aux néons.
- Tout s'allume au néon et tout s'éteint comme une coupure de courant, le néon en dernier.
- L'humour reste dans le décor (panneau, affichette, cafetière), jamais expliqué ni souligné.
- Aucune image générée par IA. Musique et une partie des bruitages : ElevenLabs (`sons/`), le reste est synthétisé dans `son_3000.py`.

## Pièges

- Blender en Python peut rendre une image isolée avec un objet mal éclairé (vu sur le compteur) : regarder les images à la suite avant de monter, et refaire l'image seule.
- `sources/` cherche Montserrat, Poppins et DejaVu dans les dossiers de polices du système.
