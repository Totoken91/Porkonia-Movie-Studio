# Porkraft

Première version jouable du jeu décrit dans le GDD de Kenny : creuser, poser les raccords, faire couler la bière, bâtir et agrandir le bourg. Tourne dans un navigateur, sur ordinateur et sur téléphone.

## Lancer et tester

    cd page && python3 -m http.server 8123      # puis http://localhost:8123
    npm test                                    # règles : réseau, pose, maisons, sauvegarde, Sprint
    SORTIE=/tmp node tests/bot.cjs bourg        # joue pour de vrai dans Chromium, aussi : sprint, tel

`bot.cjs` a besoin de Playwright et du serveur ci-dessus. `?tact` dans l'adresse force les commandes tactiles.

## Les fichiers

- `page/js/donnees.js` : tous les réglages (prix, débits, vitesses, objectifs de médailles).
- `page/js/monde.js`, `reseau.js`, `pose.js`, `partie.js` : les règles, sans affichage.
- `page/js/modeles.js`, `rendu.js`, `textures.js` : les pièces et l'image (640 par 480, sans lissage).
- `page/js/vie.js`, `son.js`, `jeu.js` : habitants et cochons, sons, commandes et menus.
- `outils/textures.py` : refait les textures de `page/img/` et `textures.js`, d'après la capture officielle de Porkopédia rangée dans `outils/reference/`.

## Ce qui change par rapport au GDD

- La première tranchée est déjà commencée, comme sur la capture officielle.
- Les pièces s'orientent seules vers le tuyau voisin (R pour tourner). Garder le clic creuse puis pose.
- Le bourg rapporte des groins, et quatre minutes sans fuite doublent les recettes.
- Ramasser se fait en passant devant les caisses ou dans le blé.
- Le Sprint de la Brasserie a un parcours du jour, douze parcours fixes et le fantôme de Chad.
- Quatorze objectifs débloquent les pièces une à une. Le mode libre ouvre tout.

Pas fait : jeu à plusieurs, réseau d'eau, cuve posable, brouette visible, touches modifiables, autres cartes.

Les nombres, les temps de Chad et les règles ajoutées ici sont des réglages de jeu, pas du canon. Rien n'a été ajouté à la Porkopédia.

## Pièges

- `node --test tests/` échoue : viser `tests/*.test.mjs`.
- Ne pas retoucher `textures.js` à la main, il est généré avec `textures.png`.
- La fluidité n'a pas été mesurée sur un vrai téléphone.
