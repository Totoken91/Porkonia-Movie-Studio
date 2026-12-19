# Habillage Canal Pork — rendu DIGICAM (années 2000)

## Titre de Casa et fin commune validés le 19 décembre 2026

Kenny a validé le titre punk **Casa V2** et la fin **NO SIGNAL V2** commune aux vidéos Digicam. Le montage de Casa conserve ses 172 plans. Avec la V10, la dernière photo arrive à 222,10 s et la vidéo finit à 228,30 s.

- `style="casa"` active le lettrage rouge et ivoire, les éclairs et les textures d’encre de `casa_titre.py`. Un seul passage de 0,35 à 5,90 s de musique, avec les trois noms et une mention vide, sans ligne Suno. Les autres clips gardent leur style.
- Appeler `y2k_fin.fin_frames(last, W, H, fps)` avec la dernière image RGB, sans logo. La séquence indexable dure 6,20 s. Pendant `FIN.FREEZE` uniquement, ajouter le logo à une copie de l’image.
- Le son continue une seconde après le gel. Puis l’image se fragmente en blocs DV, le son bégaie, le LCD anthracite affiche NO SIGNAL avec une prise DV orange. Le recul de 2,44 s révèle le dos du PORKON. Après une pause, le LCD puis le voyant s’éteignent avant le noir. Utiliser `FIN.end_audio(mix, 48000, G)` pour le son. Aucun rush propre à Casa n’entre dans cette fin.


**Intro officielle de Porko Digicam** — Kenny a validé [Canal Pork 2004 V10 sans bulles](v10/) le 19 décembre 2026. Pour tout nouveau montage, utiliser le master ou `y2k_intro.build_intro`. Le son est déjà mixé. Le logo reste net jusqu’au flash, sans repères de mise au point ni rayons dessinés.

Le deuxième visage de la chaîne. **Canal Pork existe désormais en deux rendus parallèles** (décision de Kenny, 17 déc. 2026) :

| | Rendu VHS ([../habillage-canal-pork/](../habillage-canal-pork/README.md)) | Rendu DIGICAM (ce dossier) |
|---|---|---|
| L'idée | une émission de télé des années 80-90 enregistrée sur cassette | Canal Pork en 2004 : des images tournées au compact numérique, habillées par la télé « 100 % numérique » de l'époque |
| L'effet | Porko Effect v3 (`pork_vhs3.py`) | **Porko Digicam** (`porko_digicam.py`), ou le caméscope Mini-DV (`porko_dv.py`) |
| L'appareil à l'écran | PLAY / SP / compteur du magnétoscope | l'écran de l'appareil photo : ● REC, pile, autofocus, zoom, mode lecture, date orange (`digicam_ui.py`) |
| Les titrages | Canal+ années 80, cochon rose qui tourne (`pork_titles.py`) | **Frutiger Aero** : lettres qui gonflent une à une, rubans de lumière soyeux, typo humaniste fine, éclats ✦. Dans un clip, seulement le titre de la musique en grand au début, en trois styles : « pop » (gel bonbon cerclé de blanc, bulles), « rock » (chrome cerné de noir et de néon rose, impacts, trait et étoiles au marqueur) et « electro » (mur de LED qui s'allume comme un filtre qu'on ouvre) (`y2k_aero.py`) |
| Le logo | `logo_canal.png` en haut à droite | le même, version 2004 : reflet glossy, un reflet qui le traverse toutes les 14 s (`y2k_logo.py`) |
| L'intro | « banc-titre fanfare » (5,4 s) | [V10 canonique](v10/Canal-Pork-V10.mp4) · 9,60 s · PORKON, nuages, groin chromé dans le O de PORK, couronne, « 100 % NUMÉRIQUE » et flash. Mix stéréo avec *Le Matin* de Grieg. |
| Les transitions | effets de régie (page, volet, mosaïque...) | déclic photo, feuilletage, zoom numérique, swoosh, bulle, étoile (`y2k_transitions.py`) |
| La pause pub | interludes en papiers découpés | l'écran de veille : le logo rebondit et finit dans le coin (`y2k_interlude.py`) |
| La fin | NO SIGNAL, la musique ralentit comme un vinyle | NO SIGNAL sur le LCD du PORKON, la musique bégaie comme un CD qui saute (`y2k_fin.py`) |
| Le son | son cassette (`pork_tape_audio.py`) | micro d'appareil photo (`digicam_audio.py`, seulement pour ce qui est « enregistré par l'appareil ») |

On choisit l'un **ou** l'autre pour une vidéo, jamais un mélange. Le rendu digicam a été conçu pour les clips et les histoires
« années 2000 » (le clip « Casa déraille » en est le premier). Tout est dans ce dossier et cherche ses fichiers à côté de lui
(le logo est lu dans `../habillage-canal-pork/logo_canal.png`).

**Statut (18 déc. 2026)** : le caméscope Mini-DV (`porko_dv.py`) et la date orange sont validés par Kenny sur « Casa déraille »
(« C INSANE C TROP BIEN »). Le reste (Porko Digicam, écran de l'appareil, transitions, fin) a été créé le 17 déc. avec carte
blanche, puis le clip complet a été refait dans ce rendu : « C trop bien mais » les titrages revenaient trop souvent, l'intro
n'avait « zéro mood Y2K » une fois l'objectif passé, et les titrages n'étaient « pas assez différents de Porko VHS ». Kenny a
choisi la direction **Frutiger Aero** (« pas du Frutiger slop non plus ») et gardé l'objectif de l'appareil au début de l'intro :
intro et titrages refaits le 18 déc. (`y2k_aero.py`). Son retour le même jour : il aime **le voyage dans l'objectif et les
nuages** (validé, à garder), mais le logo « Canal Pork » en gel bordeaux était « dégueulasse » → retour au **cochon chrome**, avec
des lettres en chrome (ancienne V4). Le titre de la musique en gel bonbon lui plaît (« cool ») : **gardé comme style
« pop » pour d'autres musiques** ; mais il « ne fait pas du tout rock », d'où le style « rock » de la première version de Casa déraille.
La V10 remplace la V4.

Refusé, ne pas y revenir :
- la première intro, toute en 2D (écran de démarrage PORKON, bulle de verre qui tombe, ciel à rayons et bokeh, lettres chrome
  à plat) : « assez moche » ;
- la deuxième, en 3D (studio bleu nuit, sol miroir, cochon chrome sur un médaillon d'or, anneau néon, lettres laquées) :
  « zéro mood Y2K » (son code reste dans l'historique git, commit f0c968d) ;
- les titrages au cochon chrome qui tourne, texte chrome et swoosh bordeaux → or : trop proches du rendu VHS (le cochon
  chrome revient seulement dans l'intro, à la demande de Kenny) ;
- le logo de l'intro en gel bordeaux cerclé de blanc, avec une couronne en gel doré qui saute sur le P : « dégueulasse » ;
- une pastille ou une orbe de verre avec le logo dedans, dans l'intro comme dans les titrages : « pas fan de cet axe » ;
- des titrages de chapitre et des noms tout au long d'un clip : « le titrage revient trop souvent ».

## Mise en place

```sh
pip install numpy scipy opencv-python pillow --break-system-packages    # plus ffmpeg
```

Les polices sont dans `polices/` (licences libres : SIL OFL pour M PLUS Rounded 1c, Hind, Rubik, Russo One, Audiowide,
Michroma, Share Tech Mono, DSEG7 ; Apache 2.0 pour Permanent Marker). Le ciel de l'intro et des écrans titre est `ciel/ciel_2004.jpg`, déjà rendu ; `ciel/nuages.c` le refait si besoin
(`./nuages 1800 1350 > ciel.ppm`, puis enregistrer en JPEG qualité 94).
Le cochon chrome existe en deux tailles : `pig_chrome_hd.rgba.gz` (96 vues 512 x 512 RGBA d'un tour complet, focale 4.2 :
le grand cochon de l’ancienne V4 ; vue 48 = de face) et `pig_chrome.rgba.gz` (256 x 256, focale 2.3 : le logo de l'écran de veille).
Ils se refont avec le moteur du dépôt :

```sh
cd moteur-3d/p3d
python3 -c "s = open('p3d.h').read().replace('#define W 512', '#define W 256').replace('#define H 384', '#define H 256'); open('p3d_core.h', 'w').write(s[:s.index('int main(int argc')])"
gcc -O3 -ffast-math -march=native -fopenmp pigchrome.c -o pigchrome -lm && ./pigchrome 96 | gzip -9 > ../../habillage-canal-pork-digicam/pig_chrome.rgba.gz; rm p3d_core.h
# la version HD (≈ 1 min) : même chose avec W 512 et H 512 dans p3d_core.h, puis
./pigchrome 96 4.2 | gzip -6 > ../../habillage-canal-pork-digicam/pig_chrome_hd.rgba.gz
```

## Composer une image (l'ordre compte)

```python
import porko_digicam as PD, digicam_ui as UI, y2k_titles as T, y2k_aero as AE, y2k_logo as LG, y2k_transitions as TR

cam = PD.Digicam(PD.auto_preset(img))     # un appareil par plan ; préréglages : jour, soir, nuit, interieur, neon, flash
cam.cut()                                 # au début du plan : l'expo sur-réagit et l'autofocus pompe une fois
out = cam(img, t, date="'04 12 17")       # 1. l'image passe dans l'appareil (date orange gravée AVANT la compression)
lcd = UI.LCD(1440, 1080).begin(); lcd.rec(t - t_rec); lcd.af(t - t_rec)
out = lcd.compose(out)                    # 2. l'écran de l'appareil (seulement quand l'histoire en a besoin)
AE.titre_musique(out, t, a, b, [("Casa", "rouge"), ("déraille", "ivoire")], "Avril Lavigne · Sofiane Douzi · Freaky Kenny", "", style="casa")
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
| `y2k_aero.py` | Le vocabulaire de l'intro et des titrages : `ciel`, `gel` (lettres en gel brillant ; teintes bordeaux, glace, citron, nacre, rose, aqua, or ; `blanc=` pour le contour autocollant), `chrome` (lettres en chrome an 2000 ; teintes argent, rose, or, noir ; polices rubik, rond, russo, audiowide ; contour bleu ou rock), `marqueur` (écriture au marqueur), `couronne`, `humaniste` (Hind), `rubans` (rubans de lumière), `reflet`, `bulles`. Les titrages : `titre_musique(..., style="pop" ou "rock")` (le titre de la musique en grand, au début d'un clip : pop = gel bonbon, pour les musiques pop ; rock = chrome, impacts, marqueur, pour le rock), `titre` (chapitre ou lieu), `nom`, `carte` (écran titre plein cadre), `generique` |
| `clips/casa_deraille.py` | **Le modèle de clip musical** : « Casa déraille » complet (intro, 172 plans calés sur la musique, appareils, écran LCD, titre de la musique, transitions, logo, fin). Mode d'emploi en tête du fichier |
| `clips/minuit_filtre.py` | « Minuit filtré » (DJ Fat Bass), clip façon « Alive 2007 » : le même modèle, monté sur la grille du morceau (125 BPM), stroboscopes des montées, coupure de courant à minuit (la date passe au lendemain), photos feuilletées dans l'appareil, titre en LED |
| `rushes.py`, `clips/casa_kling_plans.json` | Des vidéos à la place des photos : si `<dossier>/Videos/<nom de l'image>.mp4` existe, les plans de cette image prennent la vidéo (même montage, même appareil). Les 56 consignes Kling de Casa déraille (durée et mouvement par image). Mode d'emploi : `docs/passation-kling-casa-deraille.md` |
| `clips/analyse_rythme.py` | Les coups de grosse caisse et les attaques d'une musique (`rythme.npz`), pour caler les coupes et faire cogner l'image |
| `y2k_titles.py` | Les noms d'avant, qui renvoient vers `y2k_aero.py` : `title`, `name_tag`, `card`, `credits`. Et les outils de calques : `Layer`, `put`, `text_layer`, `put_sparkle`, `put_pig` |
| `ciel/` | `ciel_2004.jpg` (le ciel au-dessus d'une mer de nuages en volume, 1800 x 1350) et `nuages.c`, qui l'a rendu |
| `y2k_logo.py` | `bug(frame, t, t_in)` : le logo de la chaîne, version 2004 |
| `y2k_intro.py`, `intro.py` | V10 · `build_intro(W, H, FPS)` renvoie 9,6 s, la fonction image RGB et le mix stéréo à 48 kHz. `python3 intro.py 1440 1080 50 intro.mp4` copie le master sans réencodage et fournit `intro_audio.wav`. [Sources et pistes](v10/) |
| `y2k_logo_plat.py` | Le logo 2004 à plat (bulle de verre + cochon chrome) de la première intro, encore utilisé par l'écran de veille. C'est une pastille avec le logo dedans, l'axe que Kenny n'aime pas : refaire l'écran de veille en Aero avant de s'en resservir |
| `y2k_transitions.py` | `declic`, `lecture`, `zoom_num`, `swoosh`, `bulle`, `etoile` (durées et bruitages conseillés en tête du fichier) |
| `y2k_interlude.py` | L'écran de veille : `build(W, H)` ou `python3 y2k_interlude.py pub.mp4` (6 s) |
| `y2k_fin.py` | La fin : `fin_frames(dernière_image, W, H, fps)` et `end_audio(son, sr, G)`, durées réglées en tête du fichier |
| `digicam_sfx.py` | Bruitages synthétisés : allumage, bip-bip de l'AF, bip REC, déclic, flash, moteur du zoom, bips de pile, extinction ; souffles, éclats, impact grave, bulle, « brillant » ; nappe années 2000 et notes FM du jingle ; `Mix` pour les placer |
| `vivant.py` | Fait vivre une image fixe de concert pour qu'on croie à une vraie vidéo : `Vivant(img, "large"|"proche"|"calme")(t, temps, kick, énergie)` : écrans de LED qui jouent des motifs changeant à chaque mesure, lumière de scène qui déborde, fumée qui dérive, faisceaux qui balaient (plans larges), public qui saute sur les temps, DJ qui hoche la tête (gros plans). Appliqué sur l'image propre, avant le cadrage et l'appareil (`clips/minuit_filtre.py`) |
| `concert_audio.py` | Le son « en live » d'un concert filmé par le public : `concert(musique, sr, énergie, drops, montees, coupures, tempo)` : la sono dans une grande salle (basses saturées, compression qui pompe, réverbération, écho du fond), la foule synthétisée (brouhaha, cris « wouuuh », sifflets, clameur aux drops, mains sur les temps pendant les montées, « ohhh » quand le son coupe), le gain automatique de l'appareil. Utilisé par `clips/minuit_filtre.py` (Kenny : « qu'on ait l'impression que c'est un concert live ») |
| `digicam_audio.py` | `micro(son, sr)` : le son du petit micro de l'appareil (mono, bande étroite, gain automatique qui pompe, souffle) |
| `exemple_demo.py` | La bande démo complète (≈ 55 s) : le modèle de montage |
| `pig_chrome_hd.rgba.gz`, `pig_chrome.rgba.gz`, `polices/` | Le cochon chrome (grand pour la V4 archivée, petit pour l'écran de veille), les polices |

## Faire un clip musical (méthode « Casa déraille »)

Pour qu'un autre agent (Claude, ChatGPT/Codex) fasse exactement la même chose :
1. Matière : les images 4:3 du clip (ou les plans), la musique en wav, le titre et les artistes (et la mention « voix
   générée par IA (Suno) » si une voix est générée : pour Casa, laisser la mention vide conformément à la validation du 19 décembre).
2. `python3 clips/analyse_rythme.py music.wav rythme.npz`.
3. Copier `clips/casa_deraille.py`, puis écrire le montage : la liste `E` (un `S(temps_musique, n°_image, c=centre, z=zoom
   de début, z2=zoom de fin, pan=, tilt=, snap=1, flash=1)` par plan), les parties `SECT` (temps, énergie), les moments de
   l'appareil (REC, autofocus, zoom, pile faible, photo au flash, mode lecture, MÉMOIRE PLEINE), les transitions aux
   changements de partie, `CRED` (le titre de la musique : temps musique début/fin, mots et teintes, artistes, mention) et
   `G_M`, le temps de la dernière photo, sur le dernier coup du morceau.
4. Garder `style="casa"` pour Casa déraille. Pour les autres clips, choisir `style="rock"` (chrome argent/rose, impacts) pour du rock ou du pop-punk,
   `style="pop"` (gel bonbon aqua/rose cerclé de blanc) pour de la pop, `style="electro"` (mur de LED) pour l'électro.
   Pour un morceau électronique, partir plutôt de `clips/minuit_filtre.py` (montage sur la grille des temps, coupes de 1, 2
   ou 4 temps selon l'énergie, stroboscopes sur les montées, flash sur chaque drop).
5. Contrôler des images avec `images` (secondes de musique) : chaque plan au début et à la fin (personne de coupé), le titre.
6. `son`, puis les deux moitiés en `rendu` en parallèle (une par cœur), assemblage sans réencodage (commandes en tête du
   script), puis `ffmpeg -v error -i clip.mp4 -f null -` et une planche contact sur toute la durée avant d'envoyer.

## Les règles du rendu digicam

Reprises du rendu VHS, là où Kenny les a déjà fixées :
- **4:3, 1440 x 1080, 50 i/s** (vertical 1080 x 1920 pour les Shorts ; les titrages suivent la taille de l'image).
- **L'intro devant chaque vidéo**, son réglé au niveau de la voix ou de la musique (son maximum ≈ médiane de la musique).
- **Les titrages avec parcimonie** : dans un clip musical, **un seul**, le titre de la musique en grand au début (titre et
  artistes ; Kenny, 18 déc. 2026). Ailleurs, une carte au début, puis une par chapitre ou par lieu, au moins 2 s, jamais deux en
  même temps. **Jamais de boîte ni de bandeau derrière le texte, ni de pastille ou d'orbe avec le logo dedans.**
- **L'écran de l'appareil (REC, AF, pile...) seulement au début d'un enregistrement et aux moments où l'histoire en a besoin**
  (le PLAY permanent du magnétoscope fatiguait Kenny). La date orange peut rester sur toute la vidéo.
- **La fin n'est jamais un simple fondu** : l'image se fige, la musique continue 1 s, puis le signal DV se coupe et la musique bégaie.
- **Les interludes sans texte.**
- **Vérifier chaque plan** (planche contact début/fin de chaque plan) : aucun personnage coupé n'importe comment par le cadre.

Propres au rendu digicam (choix du 17 déc. 2026, à confirmer par Kenny) :
- le coin haut droit est au logo de la chaîne : l'écran de l'appareil n'y met rien (pile, icônes et compteur sont à gauche) ;
- une coupe franche reste la règle ; les transitions marquent un changement de lieu, de moment ou de partie ;
- la musique d'un clip reste propre (pas de `micro()` dessus) ; le son de l'appareil sert aux voix et aux ambiances « sur le vif » ;
- le déclic photo est rond et discret (Kenny n'aime pas les petits bruits secs).
