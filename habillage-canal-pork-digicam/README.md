# Habillage Canal Pork — rendu DIGICAM (années 2000)

Le deuxième visage de la chaîne. **Canal Pork existe désormais en deux rendus parallèles** (décision de Kenny, 17 déc. 2026) :

| | Rendu VHS ([../habillage-canal-pork/](../habillage-canal-pork/README.md)) | Rendu DIGICAM (ce dossier) |
|---|---|---|
| L'idée | une émission de télé des années 80-90 enregistrée sur cassette | Canal Pork en 2004 : des images tournées au compact numérique, habillées par la télé « 100 % numérique » de l'époque |
| L'effet | Porko Effect v3 (`pork_vhs3.py`) | **Porko Digicam** (`porko_digicam.py`), ou le caméscope Mini-DV (`porko_dv.py`) |
| L'appareil à l'écran | PLAY / SP / compteur du magnétoscope | l'écran de l'appareil photo : ● REC, pile, autofocus, zoom, mode lecture, date orange (`digicam_ui.py`) |
| Les titrages | Canal+ années 80, cochon rose qui tourne (`pork_titles.py`) | **Y2K** : cochon CHROME qui tourne, texte chrome, swoosh bordeaux → or, éclats ✦ (`y2k_titles.py`) |
| Le logo | `logo_canal.png` en haut à droite | le même, version 2004 : reflet glossy, un reflet qui le traverse toutes les 14 s (`y2k_logo.py`) |
| L'intro | « banc-titre fanfare » (5,4 s) | « Canal Pork 2004 » (5,6 s), en 3D : un compact PORKON s'allume, son diaphragme s'ouvre, on plonge dans l'objectif ; cochon chrome sur un médaillon d'or, anneau néon, lettres laquées bordeaux et or qui sortent d'un sol miroir ; flash final (`y2k_intro.py`) |
| Les transitions | effets de régie (page, volet, mosaïque...) | déclic photo, feuilletage, zoom numérique, swoosh, bulle, étoile (`y2k_transitions.py`) |
| La pause pub | interludes en papiers découpés | l'écran de veille : le logo rebondit et finit dans le coin (`y2k_interlude.py`) |
| La fin | NO SIGNAL, la musique ralentit comme un vinyle | BATTERIE ÉPUISÉE, la musique bégaie comme un CD qui saute (`y2k_fin.py`) |
| Le son | son cassette (`pork_tape_audio.py`) | micro d'appareil photo (`digicam_audio.py`, seulement pour ce qui est « enregistré par l'appareil ») |

On choisit l'un **ou** l'autre pour une vidéo, jamais un mélange. Le rendu digicam a été conçu pour les clips et les histoires
« années 2000 » (le clip « Casa déraille » en est le premier). Tout est dans ce dossier et cherche ses fichiers à côté de lui
(le logo est lu dans `../habillage-canal-pork/logo_canal.png`).

**Statut (17 déc. 2026)** : le caméscope Mini-DV (`porko_dv.py`) et la date orange sont validés par Kenny sur « Casa déraille »
(« C INSANE C TROP BIEN »). Tout le reste (Porko Digicam, titrages Y2K, intro, transitions, interlude, fin) a été créé le même jour
avec carte blanche, montré dans la bande démo, **en attente de son retour** : noter ici ce qu'il valide ou refuse.
Retour du 18 déc. 2026 sur la bande démo : « pas mal », mais l'intro était « assez moche » → **refaite en images de synthèse**
le jour même (la plaque 3D `intro3d/plaque_2004.mp4` + l'habillage de `y2k_intro.py`), en attente de son avis.
Refusé, ne pas y revenir : la première intro, toute en 2D (écran de démarrage PORKON, bulle de verre qui tombe, ciel à rayons et
bokeh, lettres chrome à plat).

## Mise en place

```sh
pip install numpy scipy opencv-python pillow --break-system-packages    # plus ffmpeg
```

Les polices sont dans `polices/` (toutes sous licence libre SIL OFL : M PLUS Rounded 1c, Michroma, Share Tech Mono, DSEG7).
Le cochon chrome est dans `pig_chrome.rgba.gz` (96 vues 256 x 256 RGBA d'un tour complet). Il se refait avec le moteur du dépôt :

```sh
cd moteur-3d/p3d
python3 -c "s = open('p3d.h').read().replace('#define W 512', '#define W 256').replace('#define H 384', '#define H 256'); open('p3d_core.h', 'w').write(s[:s.index('int main(int argc')])"
gcc -O3 -ffast-math -march=native -fopenmp pigchrome.c -o pigchrome -lm && ./pigchrome 96 | gzip -9 > ../../habillage-canal-pork-digicam/pig_chrome.rgba.gz; rm p3d_core.h
```

## Composer une image (l'ordre compte)

```python
import porko_digicam as PD, digicam_ui as UI, y2k_titles as T, y2k_logo as LG, y2k_transitions as TR

cam = PD.Digicam(PD.auto_preset(img))     # un appareil par plan ; préréglages : jour, soir, nuit, interieur, neon, flash
cam.cut()                                 # au début du plan : l'expo sur-réagit et l'autofocus pompe une fois
out = cam(img, t, date="'04 12 17")       # 1. l'image passe dans l'appareil (date orange gravée AVANT la compression)
lcd = UI.LCD(1440, 1080).begin(); lcd.rec(t - t_rec); lcd.af(t - t_rec)
out = lcd.compose(out)                    # 2. l'écran de l'appareil (seulement quand l'histoire en a besoin)
T.title(out, t, a, b, "Intitulé", "TITRE")  # 3. l'habillage de la chaîne, net, par-dessus (titrages, noms, écrans titre)
LG.bug(out, t, t_in=debut)                #    et le logo
```

Pour une transition, on fait passer les deux plans dans leur appareil, puis `TR.declic(A, B, u)` (u de 0 à 1), avant l'écran LCD
et les titrages. La bande démo `exemple_demo.py` fait tout ça dans l'ordre, sur « Casa déraille » : **s'en servir comme modèle**.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `porko_digicam.py` | **Porko Digicam** : `Digicam(preset)(img, t, dz=1, date=None)` → image 1440 x 1080. Objectif (barillet, vignetage, aberration), capteur CCD (smear magenta des lampes, liseré violet, ciel qui crame en cyan, bruit et taches de couleur la nuit), traitement de l'époque (couleurs vives, netteté poussée, lissage « aquarelle » la nuit, balance des blancs ratée), zoom numérique qui pave, Motion-JPEG, cadence 30 i/s le jour et 15 i/s la nuit (l'image saccade). `flash_photo(img)` : la photo au flash de soirée. `auto_preset(img)` |
| `porko_dv.py` | Le caméscope Mini-DV de « Casa déraille » (validé) : `dv(img768, i, gain, ae, wb, ghost)`, en 768 x 576. Variante « caméscope » du rendu |
| `digicam_ui.py` | `date_stamp(img, "'04 12 17")` : la date orange 7 segments. `LCD(W, H)` : l'écran de l'appareil en vrais pixels (480 x 360 agrandis sans lissage) : `rec`, `battery`, `icons`, `af`, `zoom`, `playback`, `message`, puis `compose(frame)` |
| `y2k_titles.py` | `title(frame, t, a, b, intitulé, titre)` : le titrage au cochon chrome. `name_tag(...)` : un nom incrusté. `card(frame, t, a, b, titre, sous-titre, bg)` : l'écran titre plein cadre (titre en chrome avec son reflet au sol, rayons, éclats). `text_layer`, `put`, `put_sparkle`, `put_pig` pour composer ses propres écrans |
| `y2k_logo.py` | `bug(frame, t, t_in)` : le logo de la chaîne, version 2004 |
| `y2k_intro.py`, `intro.py` | L'intro « Canal Pork 2004 » : `build_intro(W, H, FPS)` → (durée, frame(t), son) ; `python3 intro.py 1440 1080 50 intro.mp4` (≈ 30 s). Son brut dans `intro_audio.wav`. Elle habille la plaque 3D : l'appareil et son diaphragme, halos, traînées, éclats, reflet d'objectif, slogan, flash |
| `intro3d/plaque_2004.mp4` | La plaque 3D de l'intro (1440 x 1080, 50 i/s, de 0,40 s à 5,60 s). Pas dans le dépôt (les .mp4 y sont ignorés) : le premier `build_intro` la fabrique tout seul (≈ 20 min), ensuite elle resservira |
| `intro3d_rendu.py` | Refait la plaque (≈ 20 min sur 2 cœurs) si la scène change ; `--apercu` : 480 x 360 en 1 min. La scène est `../moteur-3d/p3d/intro2004.c` |
| `intro3d_anim.py`, `intro3d_lettres.py` | Les mouvements de l'intro 3D (caméra, plateau, lettres, lumières, néon : une ligne par image) et les lettres en volume |
| `y2k_logo_plat.py` | Le logo 2004 à plat (bulle de verre + chrome) de la première intro, encore utilisé par l'écran de veille |
| `y2k_transitions.py` | `declic`, `lecture`, `zoom_num`, `swoosh`, `bulle`, `etoile` (durées et bruitages conseillés en tête du fichier) |
| `y2k_interlude.py` | L'écran de veille : `build(W, H)` ou `python3 y2k_interlude.py pub.mp4` (6 s) |
| `y2k_fin.py` | La fin : `fin_frames(dernière_image, W, H, fps)` et `end_audio(son, sr, G)`, durées réglées en tête du fichier |
| `digicam_sfx.py` | Bruitages synthétisés : allumage, bip-bip de l'AF, bip REC, déclic, flash, moteur du zoom, bips de pile, extinction ; souffles, éclats, impact grave, bulle, « brillant » ; nappe années 2000 et notes FM du jingle ; `Mix` pour les placer |
| `digicam_audio.py` | `micro(son, sr)` : le son du petit micro de l'appareil (mono, bande étroite, gain automatique qui pompe, souffle) |
| `exemple_demo.py` | La bande démo complète (≈ 55 s) : le modèle de montage |
| `pig_chrome.rgba.gz`, `polices/` | Le cochon chrome des titrages, les polices |

## Les règles du rendu digicam

Reprises du rendu VHS, là où Kenny les a déjà fixées :
- **4:3, 1440 x 1080, 50 i/s** (vertical 1080 x 1920 pour les Shorts ; les titrages suivent la taille de l'image).
- **L'intro devant chaque vidéo**, son réglé au niveau de la voix ou de la musique (son maximum ≈ médiane de la musique).
- **Les titrages avec parcimonie** : une carte au début, puis une par chapitre ou par lieu, au moins 2 s, jamais deux en même
  temps ; **jamais de boîte ni de bandeau derrière le texte**.
- **L'écran de l'appareil (REC, AF, pile...) seulement au début d'un enregistrement et aux moments où l'histoire en a besoin**
  (le PLAY permanent du magnétoscope fatiguait Kenny). La date orange peut rester sur toute la vidéo.
- **La fin n'est jamais un simple fondu** : l'image se fige, la musique continue 1 s, puis la batterie lâche et la musique bégaie.
- **Les interludes sans texte.**
- **Vérifier chaque plan** (planche contact début/fin de chaque plan) : aucun personnage coupé n'importe comment par le cadre.

Propres au rendu digicam (choix du 17 déc. 2026, à confirmer par Kenny) :
- le coin haut droit est au logo de la chaîne : l'écran de l'appareil n'y met rien (pile, icônes et compteur sont à gauche) ;
- une coupe franche reste la règle ; les transitions marquent un changement de lieu, de moment ou de partie ;
- la musique d'un clip reste propre (pas de `micro()` dessus) ; le son de l'appareil sert aux voix et aux ambiances « sur le vif » ;
- le déclic photo est rond et discret (Kenny n'aime pas les petits bruits secs).
