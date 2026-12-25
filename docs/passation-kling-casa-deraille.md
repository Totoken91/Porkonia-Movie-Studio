# Passation : « Casa déraille » animé avec Kling (de Claude à ChatGPT, 18 déc. 2026)

## L'idée de Kenny

Le clip « Casa déraille » existe déjà en entier dans le rendu Canal Pork DIGICAM : 172 plans tirés de 56 images fixes,
montés sur la musique. Même avec les zooms, les secousses et l'effet appareil, on voit que ce sont des photos. Kenny veut
**générer une vraie séquence vidéo pour chaque image avec Kling** (4.5 si disponible, sinon la meilleure version de Kling
image-to-video), puis **remettre exactement le même montage et le même filtre par-dessus**. Higgsfield (qui propose
aussi Kling) est trop cher pour lui : la génération passe par **ton connecteur Kling**. Claude n'a pas ce connecteur.

Tout le reste est prêt : il suffit de déposer les vidéos dans un dossier et de relancer le rendu.

## Où est tout

- Dépôt `Totoken91/Porkonia-Movie-Studio`, branche `habillage-digicam` (PR #1). Lire d'abord
  `habillage-canal-pork-digicam/README.md` (statut, règles, liste des refus de Kenny) et
  `skills/porkonia-video-direction/references/habillage-canal-pork.md`.
- Le clip : `habillage-canal-pork-digicam/clips/casa_deraille.py` (mode d'emploi en tête du fichier).
- **Les 56 consignes Kling, une par image, avec la durée à générer** :
  `habillage-canal-pork-digicam/clips/casa_kling_plans.json` (champs `image`, `video`, `duree_s`, `prompt`).
- Le passage photo → vidéo : `habillage-canal-pork-digicam/rushes.py`. Si `Videos/017.mp4` existe, tous les plans tirés
  de `Images/017.jpg` prennent la vidéo à la place de la photo (mêmes cadrages, même appareil, même montage ; chaque
  reprise de la même image repart 1,7 s plus loin dans la vidéo, en aller-retour si la vidéo est trop courte). Une image
  sans vidéo reste une photo : on peut donc avancer par morceaux.
- **La matière n'est pas dans le dépôt** (le dépôt est public) : c'est le dossier `Casa-deraille` de Kenny, avec
  `Images/001.jpg` à `056.jpg` (640 x 480, 4:3), `Musique/Casa-deraille-prise-1.m4a` et `VISION.md` (l'histoire et la
  direction visuelle du clip, à lire). Le demander à Kenny s'il ne te l'a pas donné.

## Étape 1 : générer les vidéos avec Kling

Pour chaque ligne de `casa_kling_plans.json` :
- **image-to-video**, l'image comme **première image** (start frame), sans image de fin ;
- **format 4:3** (si Kling ne le propose pas, générer en 16:9 en gardant le sujet au centre : le cadrage du clip recadre
  en 4:3, mais il vaut mieux du 4:3 natif) ;
- **durée** : `duree_s` (de 5 à 10 s : assez pour toutes les reprises de l'image dans le montage) ;
- **son coupé** (la bande-son est celle de la musique) ;
- **consigne** : `prompt` telle quelle (en anglais, elle décrit le mouvement voulu et interdit coupes, zooms, nouveaux
  personnages et texte) ;
- enregistrer le résultat sous le nom `video` (ex. `017.mp4`) dans `Casa-deraille/Videos/`.

**Commencer par un test de 3 images et le montrer à Kenny avant le reste** (il veut toujours voir un essai court avant
un long travail) : `017.jpg` (elle chante au micro), `043.jpg` (le concert sur le toit, plan large) et `047.jpg` (les
deux qui crient dans le même micro). Rendre le clip avec ces 3 vidéos (étape 2) et envoyer un extrait autour de leurs
plans, ou le clip entier.

Rejeter et régénérer une vidéo quand : le visage change ou se déforme, un personnage apparaît ou disparaît, il y a une
coupe, un zoom fort, du texte, des mains ou des instruments qui fondent. Les personnages et leurs costumes doivent rester
ceux de l'image (VISION.md : continuité des visages et des silhouettes). Si une image est refusée par la modération,
la laisser en photo et le dire à Kenny. Les mouvements de lèvres ne suivront pas la vraie chanson : ça passe avec des
plans d'une seconde, mais éviter de garder un plan où la bouche est clairement à contretemps sur un mot fort.

## Étape 2 : remonter le clip

Prérequis : Python 3 avec numpy, opencv-python, pillow, scipy, librosa ; ffmpeg ; 2 cœurs suffisent (≈ 10 min de rendu).

```sh
DOSSIER=/chemin/vers/Casa-deraille
ffmpeg -i "$DOSSIER/Musique/Casa-deraille-prise-1.m4a" -ar 48000 -ac 2 "$DOSSIER/music.wav"
python3 habillage-canal-pork-digicam/clips/analyse_rythme.py "$DOSSIER/music.wav" "$DOSSIER/rythme.npz"
export CASA="$DOSSIER"
S=habillage-canal-pork-digicam/clips/casa_deraille.py
python3 $S images qc 10 40 120            # quelques images de contrôle (secondes de MUSIQUE)
python3 $S son son.wav
python3 $S rendu a.mp4 0 117.66 &         # les deux moitiés en parallèle
python3 $S rendu b.mp4 117.66 230 & wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > liste.txt
ffmpeg -f concat -safe 0 -i liste.txt -i son.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "Casa deraille - Canal Pork Kling.mp4"
ffmpeg -v error -i "Casa deraille - Canal Pork Kling.mp4" -f null -   # le fichier doit se lire sans erreur
```

Avant d'envoyer : une planche d'images sur toute la durée (intro, titre, quelques plans animés, la fin « BATTERIE
ÉPUISÉE »). Envoyer le MP4 directement à Kenny (pas de zip), avec une réponse courte en français.

## Ce qui ne change pas

Le montage (la liste `E` de `casa_deraille.py`), les appareils (Porko Digicam et Mini-DV), l'écran de l'appareil, les
transitions, la fin batterie, l'intro « Canal Pork 2004 » (objectif, nuages, cochon chrome), le titre de la musique
**style « rock »** avec « Avril Lavigne · Sofiane Douzi · Freaky Kenny » et la mention en petit « voix générée par IA
(Suno) », le logo en haut à droite. Ne rien refaire « à sa façon » : si Kenny demande un changement, le faire dans les
scripts du dépôt et le noter dans le README (statut et refus).

Si une vidéo bouge déjà beaucoup, on peut réduire les zooms et secousses ajoutés par le montage pour ce plan, dans le
dictionnaire `OV` de `casa_deraille.py` (ex. `OV[12] = dict(z=1.05, z2=1.08)`), après avoir regardé le résultat.

## En attente de l'avis de Kenny (à la date de la passation)

Le logo au cochon chrome de l'intro et le titre « rock » de Casa déraille ; le clip « Minuit filtré » de DJ Fat Bass
(`clips/minuit_filtre.py`, son de concert `concert_audio.py`, images animées `vivant.py`). La même méthode Kling marche
pour « Minuit filtré » : vidéos dans `<dossier>/Videos/NN-Alive-2007-Fat-Bass.mp4`.

## Suite (18 déc. 2026, soir) : le montage hybride photo + vidéo

Kenny a choisi de **ne pas tout animer** : un montage qui mélange photos et vidéos, comme un pote qui alterne entre
filmer et prendre des photos. ChatGPT a livré 17 rushes Kling (640 x 480, 5 s, muets) sur la branche
`ccr-a302a1c9-t76q39`, dossier `Casa-deraille/Videos/` : 001, 004, 005, 010, 016, 017, 018, 020, 021, 022, 024, 037,
042, 043, 046, 047, 052. Les autres images restent des photos, volontairement (le décompte 006, les tapis 011, le bus…) :
**ne pas animer ce qui doit rester fixe**. Résultat : 63 plans en vidéo sur 172.

Réglages de lecture dans `casa_deraille.py` : jamais d'aller-retour dans une vidéo (une vidéo qui recule se voit) ; chaque
reprise d'une même image prend une autre fenêtre du rush ; `RUSH_WIN` limite certains rushes à leur partie utile (021 :
le passage sur le rail, au début ; 046 : les 3 premières secondes, Freaky Kenny sort du cadre ensuite).

Deuxième lot (18 déc., 20 h) : 18 rushes de plus (003, 007, 008, 009, 012, 013, 014, 015, 019, 023, 025, 035, 038, 044,
045, 048, 049, 050), soit 35 images animées et 129 plans en vidéo sur 172. Retour de Kenny sur la première version :
**« fais gaffe aux plans trop zoomés »**. Les rushes Kling sont en 640 x 480 : sur un plan en vidéo, `casa_deraille.py`
réduit maintenant le recadrage du montage (zoom ramené à 35 % de celui prévu pour la photo, plafonné à 1,30, centre et
panoramique rapprochés du milieu) et le zoom numérique du refrain (x1,35 au lieu de x2,6). Fenêtres utiles ajoutées :
025 (2 premières secondes), 050 (2,5 premières secondes). L'intro de la chaîne va être refaite par ChatGPT : la
remplacer dans `y2k_intro.py` quand Kenny la donnera.
