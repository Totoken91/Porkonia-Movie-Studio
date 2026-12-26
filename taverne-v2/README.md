# La vieille taverne

La taverne de la bibliothèque 3D, refaite pour ne plus être « plate et smooth » : le relief est dans la géométrie
(fentes, coups d'herminette, moellons, éclats, fissures) et la lumière vient du feu, des bougies et des lanternes.

Références prises sur Porkopédia : La Taverne du Cochon Pensif (la petite table près de la fenêtre), Le Tonneau
Présidentiel (le fût dans son alcôve), Le Fût Perpétuel (marque au fer, carton noué), La Nuit des Mille Chopes
(les services comptés à la craie), La Chope Civique (chopes de grès), Les Genoux de comptoir (dalles usées).

| Fichier | Rôle |
| --- | --- |
| `kit.py` | bruits, maillages denses, bois, pierre, enduit, métaux |
| `images.py` | affiche, carte jaunie, dentelle, toile d'araignée, craie, étiquette (dossier `img/`) |
| `coin.py` | construit la scène et l'enregistre en `.blend` |
| `rendre.py` | rend un plan : coin, feu, table, fut, fenetre, poutre, sol |
| `avant.py` | l'ancienne taverne, vue de la même caméra (plan `coin`) |

Il faut `bpy` 5.3, `numpy`, `scipy`, `pillow`, et la bibliothèque 3D (branche `claude/project-thread-s3z7ej`,
dossier `bibliotheque-3d/`), qui fournit jambons, saucisses, pain, lanternes, tonneau debout.

    BIB=<dossier bibliotheque-3d> python coin.py coin.blend 1      # 40 s, 6,7 millions de faces ; 2.5 pour un essai rapide
    EXPO=.75 python rendre.py coin.blend image.png coin 1440 110   # 8 min sur 4 cœurs

Les matières de `coin.py` sont calculées par Blender : cette scène-là se filme dans Blender.

## Les pièces, une par une (`.glb`)

`pieces.py` refait le décor en 46 pièces pour la bibliothèque, à la finition « loupe » : 9 remplacent les anciennes
(table, banc, cheminée, mur à colombage, poutre, poteau, aisselier, plancher, fenêtre), les autres sont nouvelles.
Les murs, les dalles, le plafond et l'estrade sont des modules qui se raccordent à eux-mêmes.

| Fichier | Rôle |
| --- | --- |
| `pieces.py` | sculpte une pièce, cuit ses textures (4096) et l'exporte avec sa fiche |
| `cuire.sh` | en cuit plusieurs à la fois |
| `voir.py`, `planche.py` | gros plans d'un `.glb` ou d'un `.blend`, planche d'images |
| `salle.py` | remonte le coin cheminée avec les seules pièces de la bibliothèque |
| `taverne_entiere.py` | la salle entière, 8 m sur 10 |

    export OUTILS=<bibliotheque-3d/outils> PONT=<dossier de pont.so>
    APERCU=1 python pieces.py dossier chope-gres     # un .blend sans cuisson
    ./cuire.sh 3 dossier chope-gres banc             # 1 à 13 min par pièce

Les `.glb` finis sont rangés avec la bibliothèque, branche `claude/project-thread-s3z7ej`.


## La salle entière

`taverne_entiere.py` monte toute la taverne : comptoir et vaisselier, cheminée, alcôve du Fût Perpétuel, estrade près
de la fenêtre, tables, porte, lustre. Comptoir, cheminée et poteau sont aux mêmes places que dans l'ancienne
`outils/taverne.py`. Avec `DISCOURS=1`, le milieu de la salle reste libre pour les citoyens.

    export BIB=<bibliotheque-3d, avec les 46 pièces>
    python taverne_entiere.py salle.blend                                          # la scène, caméras comprises
    EXPO=1.0 python rendre.py taverne_entiere.py img.png entree,comptoir 1440 56 4  # donne img-entree.png, img-comptoir.png

Plans : entree, comptoir, feu, alcove, estrade, porte, discours. Garder `texture_limit_render` à 2048 et ne rien
lancer d'autre de lourd pendant un rendu : sur 15 Go de mémoire, un rendu et une cuisson ensemble sont tués.

## La taverne moderne (version en cours)

Kenny garde la vieille taverne et veut y voir des éléments modernes, surtout la tuyauterie à bière. `taverne_moderne.py` monte
`taverne_entiere.py` sans la changer, puis ajoute : cuve inox et conduite jusqu'à la tireuse, chaudière de cuivre et sa pompe,
réseau de laiton avec un robinet par table, conduite rouillée à vanne bleue, libre-service de six robinets, armoire électrique,
fûts, casiers, néons. Ces pièces viennent de la bibliothèque (`cuves/`, `tuyaux/`, `usine/`, `futs/`, branche
`claude/project-thread-s3z7ej`). `appareils.py` modèle la télé, l'afficheur et l'écran, encore sans finition loupe ; leurs
motifs sortent de `bistrot/dessins.py`.

    (cd bistrot && python dessins.py)
    EXPO=.7 python rendre.py taverne_moderne.py salle.png salle 1200 28 4

Plans : salle, zinc, chaudiere, cuve, service, fond. Un seul plan par lancement en 2048 (`TEX=1024` pour les essais) : la mémoire
n'est pas rendue entre deux plans et le rendu est tué au troisième. Aperçus : `apercus/moderne-*.jpg`.

## Le bistrot (essai de style, écarté)

Kenny a trouvé la vieille taverne trop médiévale. `bistrot/bistrot.py` monte une autre salle : bistrot de campagne français des années 2000 et machines absurdes. `bistrot/dessins.py` fabrique d'abord les motifs (papier peint, vichy, écrans) dans `bistrot/img/`. Aperçus : `bistrot/apercus/`.

    cd taverne-v2/bistrot && python dessins.py
    BIB=<bibliotheque-3d> EXPO=0 python ../rendre.py bistrot.py sortie.png salle,robot,cuve,comptoir,babyfoot 1200 32 4

Matières et formes rapides, sans cuisson.
