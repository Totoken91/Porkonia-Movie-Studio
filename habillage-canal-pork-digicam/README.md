# Habillage Canal Pork — rendu DIGICAM (années 2000)

Le deuxième visage de la chaîne. **Canal Pork existe désormais en deux rendus parallèles** (décision de Kenny, 17 déc. 2026) :

| | Rendu VHS ([../habillage-canal-pork/](../habillage-canal-pork/README.md)) | Rendu DIGICAM (ce dossier) |
|---|---|---|
| L'idée | une émission de télé des années 80-90 enregistrée sur cassette | Canal Pork en 2004 : des images tournées au compact numérique, habillées par la télé « 100 % numérique » de l'époque |
| L'effet | Porko Effect v3 (`pork_vhs3.py`) | **Porko Digicam** (`porko_digicam.py`), ou le caméscope Mini-DV (`porko_dv.py`) |
| L'appareil à l'écran | PLAY / SP / compteur du magnétoscope | l'écran de l'appareil photo : ● REC, pile, autofocus, zoom, mode lecture, date orange (`digicam_ui.py`) |
| Les titrages | Canal+ années 80, cochon rose qui tourne (`pork_titles.py`) | **Frutiger Aero** : lettres en gel brillant qui gonflent une à une, rubans de lumière soyeux, typo humaniste fine, éclats ✦ ; dans un clip, seulement le titre de la musique en grand au début (`y2k_aero.py`) |
| Le logo | `logo_canal.png` en haut à droite | le même, version 2004 : reflet glossy, un reflet qui le traverse toutes les 14 s (`y2k_logo.py`) |
| L'intro | « banc-titre fanfare » (5,4 s) | « Canal Pork 2004 » (5,6 s), Frutiger Aero : un compact PORKON s'allume, son diaphragme s'ouvre, on plonge dans l'objectif et on traverse un nuage ; au-dessus d'une mer de nuages, la couronne en gel doré, « Canal Pork » en gel bordeaux cerclé de blanc, rubans de lumière, bulles, « 100 % NUMÉRIQUE » ; flash final (`y2k_intro.py`) |
| Les transitions | effets de régie (page, volet, mosaïque...) | déclic photo, feuilletage, zoom numérique, swoosh, bulle, étoile (`y2k_transitions.py`) |
| La pause pub | interludes en papiers découpés | l'écran de veille : le logo rebondit et finit dans le coin (`y2k_interlude.py`) |
| La fin | NO SIGNAL, la musique ralentit comme un vinyle | BATTERIE ÉPUISÉE, la musique bégaie comme un CD qui saute (`y2k_fin.py`) |
| Le son | son cassette (`pork_tape_audio.py`) | micro d'appareil photo (`digicam_audio.py`, seulement pour ce qui est « enregistré par l'appareil ») |

On choisit l'un **ou** l'autre pour une vidéo, jamais un mélange. Le rendu digicam a été conçu pour les clips et les histoires
« années 2000 » (le clip « Casa déraille » en est le premier). Tout est dans ce dossier et cherche ses fichiers à côté de lui
(le logo est lu dans `../habillage-canal-pork/logo_canal.png`).

**Statut (18 déc. 2026)** : le caméscope Mini-DV (`porko_dv.py`) et la date orange sont validés par Kenny sur « Casa déraille »
(« C INSANE C TROP BIEN »). Le reste (Porko Digicam, écran de l'appareil, transitions, fin) a été créé le 17 déc. avec carte
blanche, puis le clip complet a été refait dans ce rendu : « C trop bien mais » les titrages revenaient trop souvent, l'intro
n'avait « zéro mood Y2K » une fois l'objectif passé, et les titrages n'étaient « pas assez différents de Porko VHS ». Kenny a
choisi la direction **Frutiger Aero** (« pas du Frutiger slop non plus ») et gardé l'objectif de l'appareil au début de l'intro :
intro et titrages refaits le 18 déc. (`y2k_aero.py`), **en attente de son avis** : noter ici ce qu'il valide ou refuse.

Refusé, ne pas y revenir :
- la première intro, toute en 2D (écran de démarrage PORKON, bulle de verre qui tombe, ciel à rayons et bokeh, lettres chrome
  à plat) : « assez moche » ;
- la deuxième, en 3D (studio bleu nuit, sol miroir, cochon chrome sur un médaillon d'or, anneau néon, lettres laquées) :
  « zéro mood Y2K » (son code reste dans l'historique git, commit f0c968d) ;
- les titrages au cochon chrome qui tourne, texte chrome et swoosh bordeaux → or : trop proches du rendu VHS ;
- une pastille ou une orbe de verre avec le logo dedans, dans l'intro comme dans les titrages : « pas fan de cet axe » ;
- des titrages de chapitre et des noms tout au long d'un clip : « le titrage revient trop souvent ».

## Mise en place

```sh
pip install numpy scipy opencv-python pillow --break-system-packages    # plus ffmpeg
```

Les polices sont dans `polices/` (toutes sous licence libre SIL OFL : M PLUS Rounded 1c, Hind, Michroma, Share Tech Mono,
DSEG7). Le ciel de l'intro et des écrans titre est `ciel/ciel_2004.jpg`, déjà rendu ; `ciel/nuages.c` le refait si besoin
(`./nuages 1800 1350 > ciel.ppm`, puis enregistrer en JPEG qualité 94).
Le cochon chrome (`pig_chrome.rgba.gz`, 96 vues 256 x 256 RGBA d'un tour complet) ne sert plus qu'au logo de l'écran de veille.
Il se refait avec le moteur du dépôt :

```sh
cd moteur-3d/p3d
python3 -c "s = open('p3d.h').read().replace('#define W 512', '#define W 256').replace('#define H 384', '#define H 256'); open('p3d_core.h', 'w').write(s[:s.index('int main(int argc')])"
gcc -O3 -ffast-math -march=native -fopenmp pigchrome.c -o pigchrome -lm && ./pigchrome 96 | gzip -9 > ../../habillage-canal-pork-digicam/pig_chrome.rgba.gz; rm p3d_core.h
```

## Composer une image (l'ordre compte)

```python
import porko_digicam as PD, digicam_ui as UI, y2k_titles as T, y2k_aero as AE, y2k_logo as LG, y2k_transitions as TR

cam = PD.Digicam(PD.auto_preset(img))     # un appareil par plan ; préréglages : jour, soir, nuit, interieur, neon, flash
cam.cut()                                 # au début du plan : l'expo sur-réagit et l'autofocus pompe une fois
out = cam(img, t, date="'04 12 17")       # 1. l'image passe dans l'appareil (date orange gravée AVANT la compression)
lcd = UI.LCD(1440, 1080).begin(); lcd.rec(t - t_rec); lcd.af(t - t_rec)
out = lcd.compose(out)                    # 2. l'écran de l'appareil (seulement quand l'histoire en a besoin)
AE.titre_musique(out, t, a, b, [("Casa", "aqua"), ("déraille", "rose")], "Artistes", "mention")
                                          # 3. l'habillage de la chaîne, net, par-dessus : dans un clip, le titre de la
                                          #    musique une seule fois au début ; ailleurs T.title (chapitre ou lieu), T.card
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
| `y2k_aero.py` | Le vocabulaire Frutiger Aero de l'intro et des titrages : `ciel`, `gel` (lettres en gel brillant ; teintes bordeaux, glace, citron, nacre, rose, aqua, or ; `blanc=` pour le contour autocollant), `couronne`, `humaniste` (Hind), `rubans` (rubans de lumière), `reflet`, `bulles`. Les titrages : `titre_musique` (le titre de la musique en grand, au début d'un clip), `titre` (chapitre ou lieu), `nom`, `carte` (écran titre plein cadre), `generique` |
| `y2k_titles.py` | Les noms d'avant, qui renvoient vers `y2k_aero.py` : `title`, `name_tag`, `card`, `credits`. Et les outils de calques : `Layer`, `put`, `text_layer`, `put_sparkle`, `put_pig` |
| `ciel/` | `ciel_2004.jpg` (le ciel au-dessus d'une mer de nuages en volume, 1800 x 1350) et `nuages.c`, qui l'a rendu |
| `y2k_logo.py` | `bug(frame, t, t_in)` : le logo de la chaîne, version 2004 |
| `y2k_intro.py`, `intro.py` | L'intro « Canal Pork 2004 » : `build_intro(W, H, FPS)` → (durée, frame(t), son) ; `python3 intro.py 1440 1080 50 intro.mp4` (quelques minutes). Son brut dans `intro_audio.wav`. Le déroulé image par image est en tête de `y2k_intro.py` |
| `y2k_logo_plat.py` | Le logo 2004 à plat (bulle de verre + cochon chrome) de la première intro, encore utilisé par l'écran de veille. C'est une pastille avec le logo dedans, l'axe que Kenny n'aime pas : refaire l'écran de veille en Aero avant de s'en resservir |
| `y2k_transitions.py` | `declic`, `lecture`, `zoom_num`, `swoosh`, `bulle`, `etoile` (durées et bruitages conseillés en tête du fichier) |
| `y2k_interlude.py` | L'écran de veille : `build(W, H)` ou `python3 y2k_interlude.py pub.mp4` (6 s) |
| `y2k_fin.py` | La fin : `fin_frames(dernière_image, W, H, fps)` et `end_audio(son, sr, G)`, durées réglées en tête du fichier |
| `digicam_sfx.py` | Bruitages synthétisés : allumage, bip-bip de l'AF, bip REC, déclic, flash, moteur du zoom, bips de pile, extinction ; souffles, éclats, impact grave, bulle, « brillant » ; nappe années 2000 et notes FM du jingle ; `Mix` pour les placer |
| `digicam_audio.py` | `micro(son, sr)` : le son du petit micro de l'appareil (mono, bande étroite, gain automatique qui pompe, souffle) |
| `exemple_demo.py` | La bande démo complète (≈ 55 s) : le modèle de montage |
| `pig_chrome.rgba.gz`, `polices/` | Le cochon chrome (logo de l'écran de veille), les polices |

## Les règles du rendu digicam

Reprises du rendu VHS, là où Kenny les a déjà fixées :
- **4:3, 1440 x 1080, 50 i/s** (vertical 1080 x 1920 pour les Shorts ; les titrages suivent la taille de l'image).
- **L'intro devant chaque vidéo**, son réglé au niveau de la voix ou de la musique (son maximum ≈ médiane de la musique).
- **Les titrages avec parcimonie** : dans un clip musical, **un seul**, le titre de la musique en grand au début (titre et
  artistes ; Kenny, 18 déc. 2026). Ailleurs, une carte au début, puis une par chapitre ou par lieu, au moins 2 s, jamais deux en
  même temps. **Jamais de boîte ni de bandeau derrière le texte, ni de pastille ou d'orbe avec le logo dedans.**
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
