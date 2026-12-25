# Consignes de production Porkonia

Lire avant toute production :

0. **Vidéo publiée sous Canal Pork** (intro de la chaîne, jingle, logo, titrages, Porko Effect, NO SIGNAL) : utiliser [habillage-canal-pork/](habillage-canal-pork/README.md), ses scripts et ses règles. Ne jamais refaire une intro, un jingle, des titrages ou un effet magnétoscope à sa façon : ils existent déjà et sont validés par Kenny. Les films et clips en images de synthèse se font avec [moteur-3d/](moteur-3d/README.md) ; le montage le plus complet est `moteur-3d/clip/clip_post.py`.

0 ter. **Rendu digicam de Canal Pork** (années 2000, en parallèle du VHS, 17 déc. 2026) : [habillage-canal-pork-digicam/](habillage-canal-pork-digicam/README.md). Même principe que l'habillage VHS : ne pas refaire à sa façon un effet d'appareil photo, des titrages, une intro (V10 canonique, 9,60 s, groin chromé dans le O, musique de Grieg, voir `habillage-canal-pork-digicam/v10/`) ou une fin (NO SIGNAL numérique commun dans `y2k_fin.py`). Tout existe là, avec ses règles et la liste de ce que Kenny a refusé. Un clip musical part du modèle `habillage-canal-pork-digicam/clips/casa_deraille.py` (section « Faire un clip musical » du README digicam ; résumé dans `skills/porkonia-video-direction/references/habillage-canal-pork.md`). Une vidéo est en VHS ou en digicam, jamais un mélange.

0 quater. **Rendu 3000 de Canal Pork** (le futur officiel de Porkonia, 22 déc. 2026) : [habillage-canal-pork-3000/](habillage-canal-pork-3000/README.md). Troisième habillage, à côté du VHS et du digicam, jamais mélangé avec eux. `monter.py` pose tout d'un coup (intro au vaisseau-cochon, logo d'angle, titrages, fin dans le bureau de démonstration, son, et avec `--observation` la vision du Ministère : cases bleues, traits, fiches, hologrammes) : ne pas les refaire à sa façon.

0 bis. **Animations 3D Porko** (Martin Plaisir, les Ranga Boyz, Kevin Ranga, John Pork, les Porko citoyens, le porc de marche couronné, la chope de Douzi Ambrée) : ce sont des **modèles 3D calculés par le code de [moteur-3d/](moteur-3d/PERSONNAGES.md)**, pas des personnages à dessiner ni à générer en image ou en vidéo IA. Quand Kenny demande « Martin Plaisir qui danse » ou « les Ranga Boyz », lire `moteur-3d/PERSONNAGES.md`, compiler et lancer le moteur (`moteur-3d/danse.sh martin` ou `ranga`), et comparer le résultat aux références de `moteur-3d/personnages/`. Ne jamais livrer à la place une image ou une vidéo générée d'un humain ou d'un cochon quelconque.

1. README.md et docs/workflow-production.md : méthode retenue et statut réel.
2. skills/porkonia-video-direction/SKILL.md puis ses références : direction, voix, tarifs datés et erreurs à éviter.
3. docs/guide-realisation.md et la fiche de préparation : causalité, storyboard, animatique, timing et contrôle du film assemblé.
4. docs/tests-qualite-prix.md : prompts exacts et résultats des essais.
5. La bible visuelle Porkonia actuelle et les articles Porkopédia du personnage. Les récupérer depuis les sources accessibles ; ce dépôt ne contient pas la bible complète.

Créer les images avec les assets canoniques, en digicam 2000s 4:3. Kenny doit valider chaque nouvelle référence AVANT son envoi à Higgsfield, sauf délégation explicite de leur contrôle. Conserver les prises vocales approuvées. Vérifier schéma, accès et devis avant génération ; aucun tarif ou média ID n'est garanti sur un autre compte.

Base actuelle : Seedance 2.0 Fast avec voix natives → mix ambiance/bruitages → VHS PorkOS. Kenny a choisi le natif par défaut le 7 octobre 2026, y compris Kevin. ElevenLabs est un secours ciblé, pas une étape obligatoire. Ne pas substituer Veo Lite ou Mini : écartés par Kenny. Ne pas relancer les requêtes Sync connues comme bloquées.

Décrire de vraies actions corporelles et un changement d'état. Préserver l'identité et la géographie, pas une posture figée. Contrôler la vidéo entière, la voix, les lèvres et l'ambiance ; faire valider par Kenny. Distinguer préférence pour un plan et workflow complet validé.

Documenter chaque essai : prompt exact, paramètres, inputs, devis/coût, job, résultat, retour de Kenny. Garder les bruts et prises originales. Ne jamais prétendre avoir écouté un fichier si l'environnement ne permet pas de le faire.

Pour modifier la compétence portable, éditer skills/porkonia-video-direction/ ; garder ses références et les docs cohérentes. Ne pas y enregistrer de secrets, tokens ou URLs de téléchargement temporaires.

Faire valider le storyboard et tester une animatique avec son provisoire avant les vidéos payantes, sauf délégation. Choisir les coupes selon les événements réels ; contrôler causalité, géographie et conclusion sur le film assemblé. Ne pas confondre recherche, préférence pour une route de voix et validation de chaque prise.

**Passation en cours (18 déc. 2026)** : animer les 56 images de « Casa déraille » avec Kling (connecteur Kling de ChatGPT) puis remonter le clip avec le même montage et le même filtre : tout est dans `docs/passation-kling-casa-deraille.md`.

**Passation (18 déc. 2026, 20 h 30)** : l'intro, le titre de la musique et l'outro de « Casa déraille » passent à ChatGPT : `docs/passation-titre-outro-casa-deraille.md`.
