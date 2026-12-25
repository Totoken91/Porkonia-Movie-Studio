# Habillage Canal Pork et clips musicaux (pour tout agent : Claude, ChatGPT/Codex)

Ce que Claude fait pour habiller une vidéo Canal Pork, à refaire à l'identique avec les scripts du dépôt, jamais « à sa
façon ». Trois rendus, jamais mélangés dans une vidéo :

- **VHS** (années 80-90) : [habillage-canal-pork/](../../../habillage-canal-pork/README.md) — intro « banc-titre fanfare »,
  titrages au cochon rose, Porko Effect v3, interludes en papiers découpés, NO SIGNAL.
- **3000** (le futur officiel de Porkonia) : [habillage-canal-pork-3000/](../../../habillage-canal-pork-3000/README.md) — `python3 monter.py video.mp4 sortie.mp4 --titres titres.json --observation observation.json` (la vision d'observation est le filtre du 3000 : voir le README)
- **DIGICAM** (2004) : [habillage-canal-pork-digicam/](../../../habillage-canal-pork-digicam/README.md) — compact numérique
  Porko Digicam ou caméscope Mini-DV, écran de l'appareil, date orange, intro « Canal Pork 2004 », titre de la musique,
  fin « NO SIGNAL sur le LCD du PORKON ». Le README contient le statut de chaque élément (validé, en attente, refusé) : le lire en entier.

## Faire un clip musical digicam

Partir du modèle complet `habillage-canal-pork-digicam/clips/casa_deraille.py` (mode d'emploi en tête du fichier) et suivre
la section « Faire un clip musical » du README digicam : analyse du rythme (`clips/analyse_rythme.py`), montage plan par plan
calé sur la musique, un appareil par plan, écran de l'appareil seulement aux moments utiles, transitions aux changements de
partie, UN SEUL titrage (le titre de la musique au début), logo en haut à droite, fin NO SIGNAL du PORKON. Rendu en deux moitiés
parallèles, assemblage sans réencodage, contrôle par planche contact et décodage complet avant envoi.

## Décisions de Kenny à respecter (18 déc. 2026)

- **Intro Porko Digicam canonique** validée par Kenny le 18 décembre 2026. Utiliser [la V10 sans bulles](../../../habillage-canal-pork-digicam/v10/) via `y2k_intro.build_intro` (9,60 s, mix stéréo). Garder le PORKON, la traversée des nuages, le halo diffus, le groin chromé dans le O, la couronne et *Le Matin* de Grieg. Pas de rayons dessinés ni de mise au point finale. Le VHS conserve son habillage.
- Pour *Casa déraille*, employer `style="casa"` V2, lettrage punk rouge et ivoire, trois noms sans mention Suno. Pour chaque vidéo Digicam, terminer par `y2k_fin` V2 (6,20 s, NO SIGNAL sur LCD anthracite, recul de 2,44 s vers le dos du PORKON) et couper le logo dès `G + FIN.FREEZE` pour laisser le LCD du PORKON seul à l’écran.
- Titre de la musique : `y2k_aero.titre_musique(..., style=...)`. « pop » (gel bonbon cerclé de blanc) plaît à Kenny et sert
  pour les musiques pop ; « rock » (chrome, impacts, marqueur) pour le rock et le pop-punk ; « electro » (mur de LED) pour
  l'électro. Une seule fois, au début.
- Morceau électronique : partir de `clips/minuit_filtre.py` (« Minuit filtré » de DJ Fat Bass, façon « Alive 2007 » :
  DJ Fat Bass dans la pyramide de LED entouré des deux robots casqués, filmé par le public).
- Pour les autres clips, si une voix est générée par IA, écrire en petit « voix générée par IA (Suno) » (ou l'outil utilisé) sous les artistes.
  Avril Lavigne a accepté que son nom soit crédité sur Casa déraille.
- Jamais de pastille ni d'orbe avec le logo dedans ; jamais de boîte ou de bandeau derrière un texte ; pas de titrages de
  chapitre ou de noms tout au long d'un clip.
- Montrer à Kenny des images de contrôle avant un long rendu quand un choix créatif change ; lui proposer 2 ou 3 pistes
  courtes plutôt que de décrire.
