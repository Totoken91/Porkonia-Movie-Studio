# Passation : le titre et l'outro de « Casa déraille » (de Claude à ChatGPT, 18 déc. 2026, 20 h 30)

Kenny te confie trois choses sur le clip « Casa déraille » : **l'intro de la chaîne** (déjà en cours de ton côté), **le titre
de la musique qui apparaît juste après l'intro**, et **l'outro**. Ce document dit où chaque chose se trouve dans le code, ce
que Kenny a déjà validé ou refusé, et comment tester puis rendre. Lis aussi `docs/passation-kling-casa-deraille.md` (les
rushes Kling, le montage hybride photo + vidéo) et `habillage-canal-pork-digicam/README.md` (statut et liste des refus).

## L'état actuel (dernière version livrée à Kenny : « Casa deraille - Canal Pork photo et video v2.mp4 »)

- Branche de travail : **`habillage-digicam`** (PR #1). Tout le code est là. Tes rushes sont sur `ccr-a302a1c9-t76q39`
  (`Casa-deraille/Videos/`) : 35 images animées, 129 plans en vidéo sur 172.
- Déroulé : intro de la chaîne (5,6 s) → le clip (172 plans calés sur la musique) → l'outro « BATTERIE ÉPUISÉE » (3,8 s).
  Durée totale 221,9 s. Le temps « musique » = temps vidéo − 5,6 s (`INTRO`), `m2v()` convertit.
- Le script du clip : `habillage-canal-pork-digicam/clips/casa_deraille.py`.

## 1. L'intro de la chaîne

`habillage-canal-pork-digicam/y2k_intro.py` (le déroulé image par image est en tête du fichier) et `intro.py` pour la
rendre seule (`python3 intro.py 1440 1080 50 intro.mp4`). Contrat à respecter pour que le clip la reprenne sans rien
changer d'autre : `build_intro(W, H, FPS)` renvoie `(durée, frame(t) -> image RGB uint8 H x W, son)` ; `DUR` est la
durée (le clip s'en sert comme `INTRO`) ; le son brut est dans `build_audio()`. Si la durée change, tout le clip se
décale tout seul (le titre, le logo et la fin sont exprimés en temps musique).
Validé par Kenny : le voyage dans l'objectif de l'appareil et la traversée des nuages. Refusés : la 2D à bulle de verre
(« assez moche »), le studio 3D bleu nuit (« zéro mood Y2K »), le logo en gel bordeaux avec couronne en gel
(« dégueulasse »), toute pastille ou orbe avec le logo dedans. Le cochon chrome entre « Canal » et « Pork » en chrome est
la version actuelle, sans retour de Kenny.

## 2. Le titre de la musique, après l'intro

- Réglages dans `casa_deraille.py`, ligne `CRED = (0.35, 5.90, [("Casa", "argent"), ("déraille", "rose")],
  "Avril Lavigne · Sofiane Douzi · Freaky Kenny", "voix générée par IA (Suno)")` : début et fin en temps musique,
  les mots du titre avec leur teinte, les artistes, la mention.
- Il est posé par `channel()` dans `casa_deraille.py` : `AE.titre_musique(out, v, m2v(a), m2v(b), tit, art, men,
  style="rock")`. Ses bruitages (whoosh, deux impacts, éclat) sont dans `soundtrack()`, juste après le commentaire
  « le générique » (`fx = [...]`).
- Le dessin est dans `habillage-canal-pork-digicam/y2k_aero.py` : `titre_musique()` aiguille vers un style ;
  `_titre_rock()` est celui de Casa déraille (lettres en `chrome()` cernées de noir et de néon rose, qui s'écrasent l'une
  après l'autre et font trembler l'image ; trait de marqueur rose et deux étoiles griffonnées ; artistes écrits au
  marqueur avec `marqueur()` ; mention en petit en `humaniste()`). Les autres styles : `"pop"` (gel bonbon cerclé de
  blanc, que Kenny trouve « cool » et veut garder pour d'autres musiques) et `"electro"` (mur de LED, pour l'électro).
- **Pour changer le titre de Casa déraille sans casser les autres styles** : modifier `_titre_rock()` si c'est un
  réglage du style rock, ou ajouter un nouveau style (une fonction `_titre_xxx` et une ligne dans `titre_musique()`)
  et le choisir dans `channel()`.
- À garder quoi qu'il arrive : **un seul titrage dans tout le clip**, au début de la musique ; les trois artistes
  « Avril Lavigne · Sofiane Douzi · Freaky Kenny » (Avril Lavigne a accepté d'être créditée) ; **la mention en petit
  « voix générée par IA (Suno) »** ; jamais de boîte ni de bandeau derrière le texte, ni de pastille avec le logo.
- Le logo de la chaîne arrive en haut à droite à `LOGO_IN = 3.50` (temps musique), pendant le titre : `LG.bug(...)`.

## 3. L'outro

- `habillage-canal-pork-digicam/y2k_fin.py` : la fin « BATTERIE ÉPUISÉE », chronologie complète en tête du fichier
  (constantes `FREEZE, MSG, OFF, BLACK, END = 1.0, 1.30, 0.30, 1.20, 3.80`, `STUTTER = 1.35`).
  `fin_frames(derniere_image, W, H, fps)` fabrique les images ; `end_audio(son, sr, G)` fait bégayer la musique comme un
  CD qui saute puis la coupe.
- Dans `casa_deraille.py` : `G_M = 212.50` est le temps musique de la dernière photo (sur le dernier coup du morceau),
  `G = INTRO + G_M`, `TOTAL = G + FIN.END`. La dernière image avant la fin est le plan 052 (la main qui couvre
  l'objectif, en vidéo). La fin est branchée dans `frame_at()` (`state["fins"] = FIN.fin_frames(...)`) et dans
  `soundtrack()` (`FIN.end_audio(mix, SR, G)`).
- Règle de la chaîne à garder : la musique continue normalement au moment du gel ; pas de simple fondu au noir.

## Tester et rendre

Il faut le dossier `Casa-deraille` de Kenny (images, musique, VISION.md : pas dans le dépôt, qui est public) plus tes
`Videos/`. Préparer une fois :

```sh
DOSSIER=/chemin/vers/Casa-deraille        # Images/001.jpg..056.jpg, Videos/NNN.mp4
ffmpeg -i "$DOSSIER/Musique/Casa-deraille-prise-1.m4a" -ar 48000 -ac 2 "$DOSSIER/music.wav"
python3 habillage-canal-pork-digicam/clips/analyse_rythme.py "$DOSSIER/music.wav" "$DOSSIER/rythme.npz"
export CASA="$DOSSIER"; S=habillage-canal-pork-digicam/clips/casa_deraille.py
```

- **Contrôler le titre sur des images fixes avant tout rendu** : `python3 $S images qc 0.4 0.6 1.0 2.0 4.0 5.8`
  (secondes de musique ; des JPEG dans `qc_...`). L'intro seule : `python3 habillage-canal-pork-digicam/intro.py 1440 1080 50 intro.mp4`.
- **L'outro** : `python3 $S rendu fin.mp4 210 230` rend les dernières secondes (secondes de vidéo), sans le son ;
  pour l'entendre, `python3 $S son son.wav` puis
  `ffmpeg -i fin.mp4 -ss 210 -i son.wav -map 0:v -map 1:a -shortest fin_son.mp4`.
- **Le clip entier** (≈ 12 min sur 2 cœurs) :

```sh
python3 $S son son.wav
python3 $S rendu a.mp4 0 110 &  python3 $S rendu b.mp4 110 230 &  wait
printf "file 'a.mp4'\nfile 'b.mp4'\n" > liste.txt
ffmpeg -f concat -safe 0 -i liste.txt -i son.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart clip.mp4
ffmpeg -v error -i clip.mp4 -f null -
```

Si tu ne peux pas exécuter ce code, pousse tes modifications sur `habillage-digicam` (ou envoie les fichiers à Kenny) et
Claude fera le rendu. Dans tous les cas : montrer à Kenny des images fixes ou un extrait court avant un rendu long,
répondre en français, envoyer les fichiers directement (pas de zip), et noter dans le README digicam ce qu'il valide
ou refuse.
