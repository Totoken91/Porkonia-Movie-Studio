# Porkonia Movie Studio

Contexte partagé et outils pour produire les courts métrages Porkonia / PorkOS avec Claude ou Codex.

**Base retenue : scénario causal → storyboard et animatique → références digicam 4:3 validées → Seedance 2.0 Fast avec voix natives → mix sonore → VHS PorkOS.**

Décision de Kenny, 7 octobre 2026 : voix natives par défaut, Kevin inclus. ElevenLabs est conservé comme secours ciblé.

## Commencer ici

- [Guide de réalisation, storyboard, animatique et timing](docs/guide-realisation.md)
- [Workflow actuel et reprise dans une nouvelle conversation](docs/workflow-production.md)
- [Consignes communes aux agents](AGENTS.md) et [entrée Claude](CLAUDE.md)
- [Compétence portable de réalisation](skills/porkonia-video-direction/SKILL.md)
- [Tests, prompts exacts et avis de Kenny](docs/tests-qualite-prix.md)
- [Conseils de voix françaises et devis datés](skills/porkonia-video-direction/references/voix-francaises.md)
- [Recette VHS historique](docs/workflow-courts-porkos.md)
- [PorkOS et assets canoniques](https://github.com/Totoken91/porkonia-os/tree/porkos)

Le test précédent préférait Fast + ElevenLabs ; la décision actuelle privilégie le natif pour son naturel. Veo Lite et Mini sont écartés. Vérifier prix, accès et schémas avant chaque dépense. La version native de La Cible a été livrée ; ses prises restent à juger à l’écoute.

## Traitement VHS

Installer FFmpeg, Node.js et les dépendances avec `npm install`. Utiliser des dossiers frames/vhs vides par plan et attendre que le script finisse avant l'encodage.

```bash
mkdir -p frames vhs
ffmpeg -i plan-brut.mp4 -vf fps=25 frames/%04d.png
node scripts/render-vhs.cjs frames
ffmpeg -framerate 25 -i vhs/%04d.png -i plan-brut.mp4 -map 0:v:0 -map '1:a:0?' -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart plan-vhs.mp4
```

Cette commande conserve la piste audio du brut ; pour un mix final séparé, employer ce fichier audio comme seconde entrée. Le script traite en 384×288 et exporte en 768×576 à 25 fps, sans bombé CRT. Conserver l'export approuvé : le bruit VHS est aléatoire.

Le script historique à la racine reste disponible ; scripts/render-vhs.cjs est la copie organisée identique. La bible et les médias originaux ne sont pas inclus dans ce dépôt.

## Habillage Canal Pork

Le dossier [habillage-canal-pork/](habillage-canal-pork/README.md) contient tout ce qui donne aux vidéos de la chaîne leur allure : l'intro « banc-titre fanfare » et son jingle, le logo Canal Pork, les titrages avec le cochon qui tourne, le Porko Effect v3, le son cassette, le filtre étoile et la fin NO SIGNAL au ralenti vinyle, avec les règles validées par Kenny. Toute vidéo publiée sous Canal Pork passe par là. Le VHS PorkOS ci-dessus reste la finition des courts Seedance.

## Habillage Canal Pork, rendu digicam (années 2000)

Depuis le 17 décembre 2026, Canal Pork a un **deuxième rendu, parallèle au VHS** : [habillage-canal-pork-digicam/](habillage-canal-pork-digicam/README.md). Images tournées au compact numérique de 2004 (effet Porko Digicam ou caméscope Mini-DV), écran de l'appareil (REC, pile, autofocus, date orange), titrages Frutiger Aero (dans un clip, seulement le titre de la musique au début, style pop ou rock), logo 2004, [intro canonique V10](habillage-canal-pork-digicam/v10/) (9,60 s, groin chromé dans le O, *Le Matin* de Grieg), transitions, interlude écran de veille et fin commune « NO SIGNAL » sur le LCD du PORKON. Une vidéo est en VHS **ou** en digicam, jamais un mélange ; le modèle de clip musical est `clips/casa_deraille.py`, la bande démo `exemple_demo.py` montre tout l'habillage.

Depuis le 22 décembre 2026, il y a un **troisième rendu, « 3000 »** : [habillage-canal-pork-3000/](habillage-canal-pork-3000/README.md). Le futur décrété par le gouvernement de Porkonia, en images de synthèse hyperréalistes : intro au vaisseau-cochon dont les narines font les « 00 » de 3000, titrages au néon, et une fin où tout se révèle projeté par un vieux rétroprojecteur qui surchauffe. `monter.py` habille une vidéo en une commande.

## Moteur 3D (images de synthèse)

Le dossier [moteur-3d/](moteur-3d/README.md) contient le moteur de rendu écrit en C : le film « 24 heures à Porkonia », le clip « Sous la neige de Douzi City » (Bal des Neiges, Douzi City sous la neige, les Ranga Boyz, la foule), le Danseur (Martin Plaisir et la bibliothèque de corps), les Porko citoyens, et `moteur-3d/p3d/` pour les clips courts. Il sert aux films et clips en images de synthèse, sans rapport avec la filière Seedance décrite plus haut.

## Biscuit et le garage (assets 3D)

Le dossier [assets-3d/la-repet/](assets-3d/la-repet/README.md) contient Biscuit et son groupe, leurs instruments, le garage et les sons de La Répèt', en `.glb` importables dans Blender : musiciens déjà animés, visage réglable, boucle audio et script qui filme la scène en 4:3.

## Intro tapisserie brodée (film de Sofiane Douzi)

Le dossier [intro-tapisserie/](intro-tapisserie/README.md) contient l'intro de 2 min 23 façon tapisserie de Bayeux, entièrement calculée en code : moteur de broderie, tribunal en 3D, version cinéma 60 i/s, voix, musiques, bruitages et mixage. `bash intro-tapisserie/reprise.sh` remonte l'atelier. Les vidéos finales ne sont pas dans le dépôt.

## Remise de médaille de Maman Boule

Le dossier [medaille-maman-boule/](medaille-maman-boule/README.md) contient les sources 3D, le son et le montage 3000 de la remise de médaille. C'est le modèle à reprendre pour une autre médaille réaliste.

## Pombardeur Turbo Ambré 3000 (asset 3D)

Le dossier [pombardeur-3000/](pombardeur-3000/README.md) contient le modèle Blender fermé et en coupe, sa page 3D interactive et le code qui le fabrique.
