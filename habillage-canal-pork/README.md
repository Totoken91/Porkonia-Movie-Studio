# Habillage Canal Pork

Tout ce qui donne aux vidéos de la chaîne leur allure : l'intro avec son jingle, le logo, les titrages avec le cochon qui tourne, le Porko Effect v3 (l'effet magnétoscope), le son cassette, le filtre étoile, et la fin NO SIGNAL. **Toute vidéo Canal Pork passe par ici**, qu'elle soit faite en 3D par le moteur du dépôt, montée à partir d'images, ou de clips générés ailleurs.

Jusqu'au 4 décembre 2026, ces outils n'existaient que dans l'espace de travail de Claude (`/home/claude/channelpork/`). Un agent qui ne les avait pas refaisait une intro, un jingle et un effet VHS à sa façon : c'est ce que Kenny a remarqué. Ils sont maintenant ici, et cherchent leurs fichiers dans ce dossier (ou dans `$CANAL_PORK_DIR`).

`scripts/render-vhs.cjs`, à la racine du dépôt, est une autre finition : le VHS PorkOS (384 x 288) des courts Seedance, décidé pour cette filière. Il n'a ni l'intro, ni le jingle, ni les titrages, ni le Porko Effect v3 : il ne remplace pas cet habillage pour une vidéo Canal Pork.

## Mise en place

```sh
pip install numpy scipy opencv-python pillow --break-system-packages    # plus ffmpeg
```

Rien d'autre : les calques du logo (`calques/`) se fabriquent tout seuls à la première intro, et le sprite du cochon des titrages est lu dans `pig.rgba.gz` (il se refait avec `moteur-3d/p3d/pigspin.c`).

## Les fichiers

| Fichier | Rôle |
|---|---|
| `intro.py`, `pork_intro.py` | L'intro de la chaîne, « banc-titre fanfare » (5,4 s) : neige, le logo se monte en papiers découpés, le jingle d'origine puis la fanfare. `python3 intro.py 1440 1080 50 intro.mp4` (4:3) ou `1080 1920 30` (Short vertical). Le son sort brut (`intro_audio.wav`) |
| `pork_vhs3.py` | Le Porko Effect v3 : `vhs3(img, t, numéro_image, osd=True, out_wh=(1440, 1080))`, appliqué à chaque image en 768 x 576 |
| `pork_titles.py` | Les titrages : `canal_title(t, a, b, intitulé, titre, W, H)` renvoie un calque à poser avant le Porko Effect ; `name_tag()` pour un nom sous une incrustation |
| `pork_look.py` | Le logo Canal Pork en haut à droite (`LOGO_PATH = logo_canal.png`) et l'ancien look (Porko Effect v2) |
| `pork_tape_audio.py` | Le son cassette : `tape_track(son, sr, ...)`, appliqué **une seule fois** à toute la bande-son finale, jingle compris |
| `pork_fin.py` | La fin : `end_audio(son, sr, G)` (le ralentissement vinyle et le souffle de la neige) et `fin_frames(...)` (gel, neige, NO SIGNAL), avec les durées validées |
| `star_filter.py` | Le filtre étoile des vieux clips : `star(img)`, sur l'image propre, avant les titrages et le Porko Effect |
| `make_video.py`, `decode_tts.py` | Les Shorts Porkopédia (voix découpée, plans, sous-titres) |
| `split_logo.py`, `make_canal_logo.py` | Fabrication des calques de l'intro et du logo « Canal Pork » à partir de `logo.png` |
| `logo.png`, `logo_canal.png`, `embleme.png`, `vt323.woff`, `pig.rgba.gz` | Le logo d'origine, le logo Canal Pork, la pastille, la police du compteur de magnétoscope, le cochon des titrages |

Le montage complet le plus récent, avec tout l'habillage dans l'ordre, est `moteur-3d/clip/clip_post.py` (le clip « Sous la neige de Douzi City ») : s'en servir comme modèle.

## Les règles validées par Kenny

- **La chaîne s'appelle Canal Pork** (plus « Channel Pork »), logo `logo_canal.png` en haut à droite sur toute la vidéo.
- **L'intro devant chaque vidéo**, avec son jingle. Le jingle se règle au niveau de la voix. Ne pas en inventer une autre.
- **Format 4:3, 1440 x 1080** pour tout ce qui passe par le Porko Effect (jamais de 16:9). Vertical 1080 x 1920 pour les Shorts.
- **Titrages** : le cochon standard en 3D qui arrive en vrille puis tourne en trottinant, un filet d'or, l'intitulé en or et le titre en crème, cernés de noir, qui montent derrière une fente. **Jamais de boîte ni de bandeau derrière le texte.** Au moins 2 s à l'écran. Une carte au début, puis une par chapitre ou par lieu ; deux cartes ne se chevauchent jamais.
- **Le Porko Effect v3** sur toute l'image, intro comprise. Ne pas le retoucher sans que Kenny le demande.
- **La fin** : l'image se fige, la neige, puis l'écran **NO SIGNAL** pendant que la musique ralentit comme un vinyle qu'on arrête. Jamais un simple fondu. Le réglage exact est dans `pork_fin.py` (à utiliser tel quel) et `reference-fin.mp4` (les 9 dernières secondes de la v5 du clip) :
  - gel de l'image à G : **la musique continue normalement pendant 1 s** ;
  - G + 1 s : la neige (0,45 s), et la bande s'arrête au même instant : ralentissement sur 3 s (vitesse (1 - u)^1,5, léger pleurage, passe-bas à 5 kHz, -3 dB, fondu sur les 0,25 dernières secondes) ;
  - G + 1,45 s : l'écran bleu NO SIGNAL (3,55 s). **Le son ralentit encore 2,55 s sous le bleu** et ne s'éteint qu'à G + 4 s ;
  - erreur à éviter : ralentir ou baisser la musique dès le gel, ou couper le son avant le bleu.
- **Le filtre étoile** sur les petits points brillants (paillettes, ampoules, reflets), jamais sur les reflets des yeux.
- **Le son cassette** une seule fois, sur la bande-son entière.
- Toujours dire à Kenny ce qui n'a pas été écouté ou regardé en mouvement.
