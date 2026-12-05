# Les personnages 3D de Porkonia : qui ils sont, comment les faire danser

Tous ces personnages sont **calculés par le code de ce dossier** (lancer de rayons sur champs de distance, en C). Aucune image ni vidéo IA : une image générée d'un « cochon qui danse » n'est pas Martin Plaisir. Les références à respecter sont dans [personnages/](personnages/).

| Personnage | Où il est défini | À quoi il ressemble |
|---|---|---|
| **Martin Plaisir** | `danseur.h`, `danseur_mat.h` (`DN_MARTIN`) ; sa danse : `ml_dance` dans `clip_shade.c` (copie dans `p3d/ml_dance.h`), sa danse « archi sexy » : `p3d/ml_sexy.h` | Un porc humanoïde élancé à squelette : chemise bordeaux ouverte, pantalon pattes d'eph crème, sabots noirs, paupières mi-closes. **Ce corps sensuel est à lui seul** : ne jamais le donner à un autre personnage |
| **Les Ranga Boyz** (Kevin Ranga et ses six danseurs) | `clip_shade.c` : `RBZ[7]`, `rb_group`, `rb_dancer` (« LES RANGA BOYZ ») | Des **Porko citoyens** (`citizen.h`) en costumes de satin pailleté (`F_SEQUIN`), chacun sa couleur et sa coupe. Kevin, le chef, est marron un peu foncé, en jaune or, au centre. Leur chorégraphie de 32 temps : le rebond, la vague, le miroir, le Ranga Style (au galop, le lasso), la pose finale |
| **Les Porko citoyens** | `citizen.h` (`CZA[0..11]`, `CZC[24]` dans `clip_geo.c`) | Cochons debout d'environ 1,3 m, grosse tête, mains à deux doigts, sabots fendus ou baskets, coupes de cheveux variées |
| **John Pork** | `DNBODY` dans `clip_shade.c`, le corps « armoire » | Le squelette du Danseur en carrure d'armoire (allure à valider avec Kenny) |
| **Le porc de marche couronné** | `porc4.h` | Cochon rose à quatre pattes, couronne d'or à cinq pointes. **Figé : ne jamais changer sa forme ni ses couleurs** |
| **La chope de Douzi Ambrée** | `chope.h` | Toute bière à l'image est cette chope (voir README) |

## Faire danser Martin Plaisir ou les Ranga Boyz

Prérequis : Linux, `gcc` avec OpenMP, Python 3 avec numpy et Pillow, `ffmpeg`.

```sh
cd moteur-3d
./danse.sh martin 4      # essai rapide : 4 s de Martin Plaisir (compile le moteur la première fois, ~30 s)
./danse.sh martin        # la danse entière, 21 s : danse-martin.mp4
./danse.sh ranga         # la démo des Ranga Boyz, 21 s : danse-ranga.mp4
```

Compter 0,25 à 1 s de calcul par trame sur deux cœurs (50 trames par seconde de vidéo) : 4 à 15 min pour une danse entière. La sortie est un MP4 brut 768 x 576, sans son : pour une vidéo publiée, ajouter l'habillage de [../habillage-canal-pork/](../habillage-canal-pork/README.md) (intro, titrages, Porko Effect, NO SIGNAL) et la musique.

Le résultat doit ressembler à `personnages/danse-martin-plaisir.mp4` et `personnages/danse-ranga-boyz.mp4` (rendus le 5 décembre 2026 avec ce script).

## Aller plus loin

- **Autre caméra, autre décor** : les plans 44 (Martin au studio), 45 (Martin au Bal), 46 (Martin dans la rue), 47 (Ranga Boyz au studio), 42 et 29 (Ranga Boyz au Bal et dans la rue) sont dans `clip_setup` de `clip_shade.c`. Une variante de caméra se choisit avec le 6e nombre de `CLIP` (var ; 9 = caméra fixe de répétition). Voir `tclip.sh` et `thd.sh` pour regarder une trame avant de tout rendre.
- **Nouvelle danse** : écrire une fonction de pose par temps sur le modèle de `ml_dance` (Martin) ou `rb_dancer` (Ranga Boyz), en courbes continues, sans poses tenues puis sautées.
- **Clip court hors du film** : le moteur léger `p3d/` sait faire danser Martin Plaisir dans n'importe quelle scène (voir `p3d/README.md` et `p3d/tresor-national/`).
- **Image fixe HD ou affiche** : `HD=1 ./buildclip.sh`, `thd.sh`, `po.sh` (l'affiche des Ranga Boyz, plan 50).

## Règles de Kenny à garder

- Martin Plaisir est le seul à avoir ce corps sensuel ; sa danse est souple, façon zouk, menée par les hanches.
- Les Ranga Boyz définitifs sont les Porko citoyens en satin pailleté (validé le 17 nov. 2026), pas les corps élancés, trapus ou « idols » essayés avant.
- Pas de sourire large (il le trouve flippant), de vraies baskets, pas de « box + boule ».
- Ne pas toucher à l'effet VHS (Porko Effect) de l'habillage.
- Montrer à Kenny des images fixes ou un essai court avant un long rendu.
