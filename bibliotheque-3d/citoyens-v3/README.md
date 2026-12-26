# Nouveaux porko-citoyens

**Style validé par Kenny le 25 décembre 2026** (garde, serveur, chanteuse). Le look précédent (`citoyens-v2/`) est rejeté.

Le parti pris : un dessin de personnage avant tout. Une silhouette par cochon (le garde est un bloc, le serveur un trait, la chanteuse une boule), des yeux simples (bille blanche, pupille noire, paupière franche), des cheveux et des moustaches modelés dans la masse, et une façon de bouger bien à chacun.

| fichier | rôle |
|---|---|
| `pate.py` | les volumes communs, les poids et le squelette |
| `trois.py` | les trois personnages, sculptés au repos |
| `bouge.py` | donner une pose : on place les mains, les pieds et la tête, le reste suit ; oreilles, choucroute, jupe et tablier ballottent seuls |
| `joue.py` | le jeu de chacun, instant par instant |
| `film.py` | le petit film à la taverne, douze poses et demie par seconde |
| `montage.py` | le passage en VHS et le son |
| `vhs.py` | une image fixe en VHS |

    for n in garde serveur chanteuse; do FIN=.85 python trois.py $n /tmp/b/$n.blend; done
    SEULES=30,85,145 python film.py /tmp/b /tmp/essai 0 1 480 6      # quelques images pour juger
    python film.py /tmp/b /tmp/film                                  # 159 images, environ 45 minutes sans carte graphique
    python montage.py /tmp/film taverne-vhs.mp4 sortie.mp4

Les images fixes de `apercus/` viennent de la première version, sculptée directement dans la pose.

![Les trois](apercus/ensemble-vhs.jpg)

## Deuxième et troisième lots (images à valider par Kenny)

Deuxième lot : le cuisinier (un champignon), le pépé au béret (un point d'interrogation), le punk à crête (un V).
Troisième lot : l'enfant (une ampoule), la citoyenne aux longs cheveux (une vague : petite silhouette vive emportée par sa chevelure), le notable (une poire en redingote).

Yeux : garder une petite asymétrie entre les deux paupières, avec toujours un œil bien ouvert (`ouvre` autour de .7 et 1). En dessous de .6 des deux côtés, le personnage a l'air défoncé.
`lotN.py` les sculpte, `joueN.py` les fait jouer, `groupe.py` les photographie à la taverne, **sans filtre VHS** : Kenny juge les personnages sans filtre pendant la création.

    for n in enfant chevelue notable; do FIN=.85 python lot3.py $n /tmp/b/$n.blend; done
    python controle.py /tmp/b/enfant.blend enfant joue3 /tmp/enfant.jpg .5 lot3
    python groupe.py 3 /tmp/b /tmp/photos ensemble,enfant,chevelue,notable 1152 32

## Quatrième lot et citoyens neutres

Quatrième lot : le costaud en salopette (une armoire), le sportif au bandeau (une allumette), la chapka (une matriochka).
Neutres (`lot5.py`) : voisin, voisine, passant. Kenny ne veut pas que tout le monde ait l'air du personnage principal : silhouette ordinaire, couleurs éteintes, jeu calme. Un nouveau voisin est une ligne de plus dans `GENS`.

Quinze neutres : voisin, voisine, passant, retraite, mamie, employe, cliente, etudiante, lyceen, barbu, institutrice, papa, gardienne, ecoliere, ecolier. Tous validés par Kenny le 26 décembre 2026. Options d'une ligne de `GENS` : `coiffe` (raie, carre, casquette, couronne, chignon, queue, brosse, frange, boucles, bonnet, longs, arriere, foulard, couettes), `jupe` (True ou 'longue'), `gilet`, `veste`, `cravate`, `capuche`, `roule`, `basket`, `lunettes`, `moustache`, `barbe`, `court` (manches courtes), `ras`, `raies`, `cils`, `taille` (l'échelle du personnage). Le jeu est dans `joue5.py`. Les enfants ont une tête plus grosse grâce à `tete_k` dans leur pose. `groupe.py` 6 et 10 photographient les deux vagues de six, 9 et 15 tous les neutres.

## Mains libres ou objet

L'objet tenu ne fait pas partie du modèle de base. `cuisinier.blend` a les mains libres, `cuisinier_objets.blend` tient sa louche : c'est le nom du fichier de sortie, terminé par `_objets.blend`, qui choisit. Chaque version a sa pose (`cuisinier` et `cuisinier_objets` dans `joue2.py`). Concernés : garde, serveur, chanteuse, cuisinier, pepe, enfant. `film.py` et `groupe.py` 2 et 3 utilisent les versions avec objet.

    FIN=.85 python lot2.py cuisinier /tmp/b/cuisinier.blend
    FIN=.85 python lot2.py cuisinier /tmp/b/cuisinier_objets.blend

Une main qui tient quelque chose se referme autour (`poing=True` pour un manche fin, `main_poing` pour un objet épais). `mains.py` la photographie de près.

## Une scène avec les neutres en fond : « Le discours »

Le notable déclame, les neutres discutent, somnolent ou regardent ailleurs ; seul l'écolier écoute. Quand les bières passent, toutes les têtes les suivent, puis celle du notable aussi. 14 secondes, quatre plans, dans la nouvelle taverne (800 x 600, sans filtre).

`joue_soiree.py` contient le jeu et les caméras (`GENS` : place, direction et occupations de chaque neutre), `decor_soiree.py` monte la nouvelle taverne en 8 m sur 8, milieu dégagé, `soiree.py` filme, `montage_soiree.py` fait le son.

    python bib_taverne.py /mnt/project-files/taverne-v2/pieces /tmp/bib      # la bibliothèque, avec les 41 pièces de la nouvelle taverne
    CONTROLE=1 python soiree.py /tmp/b /tmp/x                # quels personnages se traversent, et quand
    CONTROLE=decor BIB=/tmp/bib python soiree.py /tmp/b /tmp/x     # lesquels traversent un mur ou un meuble (le serveur traverse les murs de côté, hors champ)
    BIB=/tmp/bib python soiree.py /tmp/b /tmp/film 0 1 800 10      # 178 images, environ 1 h 15 ; 10 Go de mémoire, un seul calcul à la fois
    COUPES=57,78,106 python stabilise.py /tmp/film /tmp/final      # enlève le grain flou qui clignote (moyenne avec les images voisines recalées)
    python montage_soiree.py /tmp/final taverne-vhs.mp4 sortie.mp4

Les neutres dont la `taille` n'est pas 1 ont un squelette mis à l'échelle : leur place `ou` doit être divisée par cette échelle (`place` dans `soiree.py`), sinon ils se rapprochent du centre.

![Le discours](apercus/le-discours.jpg)

## Vérifier un mouvement

`essai.py` filme un personnage sur fond neutre ; `cheveux.py` mesure si la chevelure traverse le corps pendant ce mouvement.

    python cheveux.py /tmp/b/chevelue.blend chevelue_essai 7 .1
    python essai.py /tmp/b/chevelue.blend joue3 chevelue_essai 7 /tmp/film 15

## Contrôle qualité, avant de montrer un personnage

`controle.py` signale les pièces qui ne touchent rien (`FLOTTE`) et les chapeaux mal assis (`ASSISES` dans chaque lot), puis fait une planche : le corps sous cinq angles, la tête sous cinq angles. La planche se regarde vraiment : les pièces qui se traversent, un objet dans le mauvais sens ou un sourcil décollé de profil ne se voient que là. À faire à l'instant exact de la photo, car une pose peut faire percer une main ou un menton.

![Le deuxième lot](apercus/lot2-ensemble.jpg)
![Le troisième lot](apercus/lot3-ensemble.jpg)

Le notable a une nouvelle tête depuis cette photo (26 décembre 2026, à valider par Kenny) : yeux plus grands, front dégagé, moustache à pointes relevées, favoris peignés. `meches` dans `lot3.py` creuse des sillons dans le sens du poil ; des sillons en travers font coquillage.

![Le notable](apercus/notable-v3.jpg)

![Le quatrième lot](apercus/lot4-ensemble.jpg)
![Les neutres](apercus/lot5-neutres.jpg)
![Les quinze neutres](apercus/neutres-les-quinze.jpg)
