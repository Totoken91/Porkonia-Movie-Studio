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

## Contrôle qualité, avant de montrer un personnage

`controle.py` signale les pièces qui ne touchent rien (`FLOTTE`) et les chapeaux mal assis (`ASSISES` dans chaque lot), puis fait une planche : le corps sous cinq angles, la tête sous cinq angles. La planche se regarde vraiment : les pièces qui se traversent, un objet dans le mauvais sens ou un sourcil décollé de profil ne se voient que là. À faire à l'instant exact de la photo, car une pose peut faire percer une main ou un menton.

![Le deuxième lot](apercus/lot2-ensemble.jpg)
![Le troisième lot](apercus/lot3-ensemble.jpg)
