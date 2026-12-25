# Canal Pork 2004 · V10

**Intro canonique de l’effet Porko Digicam**, validée par Kenny le 18 décembre 2026. Le VHS garde son propre générique.

[Master MP4](Canal-Pork-V10.mp4) · [Mix stéréo](Canal-Pork-V10-Mix.wav) · [Musique](Canal-Pork-V10-Grieg.wav) · [Bruitages](Canal-Pork-V10-FX.wav) · [Logo transparent](Canal-Pork-V10-Logo.png)

![Canal Pork](Canal-Pork-V10-Logo.png)

## Montage

Utiliser le master 1440 × 1080, 4:3, 50 i/s, 480 images. Le mix 48 kHz est inclus. Pour ajuster la balance, couper la piste du MP4 et aligner Grieg et FX sur la première image à gain unitaire. Les montages Python lisent la V10 via `y2k_intro` dans le dossier parent. Utiliser `YI.DUR` pour décaler le contenu de 9,60 s.

Le compact PORKON s’ouvre sur les nuages. Le groin chromé forme le O de PORK. Garder la couronne, le halo diffus et le slogan « 100 % NUMÉRIQUE ». Aucune bulle dans l’intro. Aucun faisceau solaire dessiné, flou final, repère ou son d’autofocus. Le flash conclut le plan. Le blanc permet un raccord dès 9,42 s.

## Musique

Adaptation instrumentale du début du *Matin* de Grieg, *Peer Gynt*, première suite op. 46, I, Peters, Leipzig, 1888, planche 7188. [Partition du domaine public](https://imslp.org/wiki/Peer_Gynt_Suite_No.1,_Op.46_(Grieg,_Edvard)). Le rendu synthétise les instruments et les bruitages localement.

## Recalcul facultatif

Le montage courant n’exige aucun recalcul. Pour régénérer les sources sous Linux avec EGL, g++, OpenMP et FFmpeg incluant libx264, prévoir environ 4 Go libres. Depuis ce dossier avec un environnement Python 3.12 dédié, lancer

```bash
python -m pip install numpy scipy Pillow opencv-python-headless moderngl
bash rendu10.sh
```

Le script écrit dans un nouveau dossier `rendu-XXXXXXXX` en préservant les masters validés. Il utilise le ciel et les polices du dossier parent.
