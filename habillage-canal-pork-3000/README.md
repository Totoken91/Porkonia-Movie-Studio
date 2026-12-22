# Habillage Canal Pork 3000

Troisième habillage de la chaîne, à côté du [VHS](../habillage-canal-pork/README.md) et du [digicam](../habillage-canal-pork-digicam/README.md). **Une vidéo est en VHS, en digicam ou en 3000, jamais un mélange.** Validé par Kenny le 22 décembre 2026 (« c insane ») pour l'intro et l'outro ; les titrages et le logo d'angle sont venus juste après et attendent encore son avis.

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

## Les morceaux

| Fichier | Rôle |
|---|---|
| `Canal Pork 3000 - intro.mp4` | L'intro, 12,4 s, avec son |
| `Canal Pork 3000 - outro.mp4` | La fin de démonstration, 11,8 s (l'image projetée est celle de l'intro) |
| `monter.py` | Le montage complet d'une vidéo |
| `fin_3000.py` | La fin avec n'importe quelle image projetée : `fin(images)` |
| `titres_3000.py` | `titre_3000(t, a, b, intitulé, titre)`, `logo_3000()`, `poser(image, calque)` |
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
- Matières : émail ivoire à plaques, or, verre bordeaux, néon corail. Pas de violet et bleu fluo de science-fiction générique.
- Tout s'allume au néon et tout s'éteint comme une coupure de courant, le néon en dernier.
- L'humour reste dans le décor (panneau, affichette, cafetière), jamais expliqué ni souligné.
- Aucune image générée par IA. Musique et une partie des bruitages : ElevenLabs (`sons/`), le reste est synthétisé dans `son_3000.py`.

## Pièges

- Blender en Python peut rendre une image isolée avec un objet mal éclairé (vu sur le compteur) : regarder les images à la suite avant de monter, et refaire l'image seule.
- `sources/` cherche Montserrat, Poppins et DejaVu dans les dossiers de polices du système.
