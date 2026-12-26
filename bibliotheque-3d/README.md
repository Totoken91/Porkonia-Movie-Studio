# La bibliothèque 3D de Porkonia

Des modèles prêts à poser dans une scène Blender : personnages animés, taverne, rue, bâtiments, la ville d'Arpagnon, monuments, véhicules, scène de bal. La liste complète est dans [catalogue.md](catalogue.md), les photos dans `apercus/`.

![La taverne de Brassefort, montée avec la bibliothèque](apercus/taverne.jpg)

## S'en servir

```python
import sys; sys.path.append('bibliotheque-3d'); import charger as B
B.poser('table-taverne', (0, 2))
k = B.poser('kevin-ranga', (1, 1), lacet=20, action='danse', depart=7)
B.cligner(k); B.expression(k, contents=.5)
B.tenir(k, 'chope-douzi-pleine', ech=2)
B.chercher('lampadaire')            # les noms qui correspondent
```

![La place d'Arpagnon](apercus/arpagnon-place.jpg)

`outils/taverne.py` est une scène complète à prendre pour modèle : `python outils/taverne.py image.png large 960 24`. `outils/place_arpagnon.py` monte la place d'Arpagnon de la même façon (plans `place`, `grec`, `marche`, `halle`, `lavoir`, `douzibuild`). Il faut Python 3.11 ou plus récent et `pip install bpy`.

## La finition « loupe »

Cent deux pièces (taverne, table, décor, rue, scène, monuments, bâtiments, véhicules, Arpagnon) sont faites pour être filmées de tout près : formes sculptées, texture de couleur de 4096 points, relief de 2048, et par-dessus une texture de matière qui se répète (grain du bois, fibres, porosité de la pierre). `charger.poser` branche cette dernière tout seul, depuis `details/`. Un simple import du `.glb` marche aussi, sans ce dernier niveau de détail.

- Dans `catalogue.json`, ces pièces portent `"finition": "loupe"`.
- Les textures sont en WebP pour que le dépôt reste raisonnable. Les originaux en 4096 PNG (trois fois plus lourds) sont dans les fichiers du projet, `bibliotheque-3d/originaux/`.
- Elles pèsent 200 000 à 600 000 triangles. Pour une foule d'objets au loin, préférer des copies (`poser` partage la géométrie) à des modèles différents.
- Pour les regarder de près sans Blender, quatre pages privées reliées entre elles : [taverne et rue](https://claude.ai/artifact/W8d4FSHeAWgK2zm6CNNG4z), [marché](https://claude.ai/artifact/YC2ruDYVjLee1zLNk9YPFk), [village](https://claude.ai/artifact/CKjTW3YK969nxCJ3R1yH3y), [véhicules et monuments](https://claude.ai/artifact/22dWsq4yQuQXYX5C3cyCTA).
- Les porko-citoyens, les chopes et le porc de marche n'ont pas été touchés.

![Les cent deux pièces](apercus/planche-loupe.jpg)

## Conventions

- Fichiers `.glb` (`.blend` pour les citoyens, dont les poils ne passent pas en `.glb`), en mètres, façade vers -y dans Blender, posés au sol. Ce qui s'accroche au mur a son dos à y = 0 ; ce qui pend a son point d'accroche en haut.
- **Le moteur maison (`moteur-3d/`) ne lit pas ces fichiers** : une scène faite avec la bibliothèque se filme dans Blender. Le moteur maison continue de marcher de son côté.
- Citoyens : 1,30 m environ, 25 images/s. Actions : `attente`, `marche`, `salut`, `garde_a_vous`, `trinque`, `danse` ; les Ranga Boyz ont aussi `ranga_style`.
- **Deux échelles.** La taverne est à la taille des citoyens (1,30 m). Arpagnon est à la taille réelle des humains (portes de 2 m), pour les accueillir plus tard ; les cochons s'y posent à `ech=1.3`.
- La halle se monte par morceaux : une `halle-croupe` à chaque bout, des `halle-travee` tous les 4,60 m entre les deux, autant qu'on veut. Les pavés, le canal et les garde-corps se répètent aussi.
- Visage : `regard_gauche/droite/haut/bas`, `mi_clos`, `fermes`, `contents`, `parle`, `ouverte`, `rond`.
- Les 47 citoyens refaits (look Cinéma, et Vrai cochon pour cinq moches) sont faits par `citoyens-v2/`. `charger.py` fait pousser leurs cheveux et leur duvet au chargement ; pour une foule vue de loin, mettre `B.POILS = .3` avant de les poser. Les anciens `.glb` restent dans le dossier : `citoyens-v2/fabriquer.py` y prend le squelette et les mouvements.
- La chope est le modèle standard, sans changement. Près d'un citoyen, l'agrandir de 1,5 à 2,4.
- Le porc de marche est celui de la Grande Parade, figé : ne pas toucher à sa forme ni à ses couleurs. Le corps élancé de Martin Plaisir est à lui seul.
- La Répèt' reste dans `assets-3d/la-repet/` ; le catalogue y renvoie et `charger.py` la trouve. Ses sons ont leurs crédits dans `assets-3d/la-repet/sons/CREDITS.txt`.

## Fabriquer un nouvel objet

On assemble des pièces (`planche`, `tour`, `tube`, `nappe`, `contour`, `texte`), on leur donne une matière calculée (`bois`, `metal`, `pierre_t`, `drap`…), puis `serie.py` sculpte, déplie et cuit le tout. `outils/bourg.py` et `outils/neufs.py` sont les exemples à suivre.

```sh
pip install bpy numpy scipy scikit-image xatlas fast-simplification pillow
cd outils && cp -r ../../moteur-3d /tmp/m && ./compiler.sh /tmp/m && export PONT=/tmp/m
python vite.py /tmp/vues tabouret              # aperçu rapide, sans cuisson : une vue et trois gros plans
python serie.py /tmp/final tabouret            # la pièce finie, en 4096
python revue.py /tmp/vues /tmp/final/taverne/tabouret.glb
bash file.sh 3 /tmp/final liste.txt            # une série, trois à la fois
```

| Outil | Rôle |
|---|---|
| `atelier.py`, `loupe.py` | formes et matières ; sculpture, usure, dépliage et cuisson de la finition « loupe » |
| `serie.py`, `file.sh`, `vite.py`, `gp.py`, `gpc.py`, `revue.py`, `envers.py` | fabriquer, enchaîner, prévisualiser, contrôler de près |
| `neufs.py`, `bourg.py`, `temoins.py`, `temoins2.py` | les pièces redessinées à la loupe : objets et monuments ; Arpagnon ; les pièces témoins |
| `page_faire.py`, `lots_page.py`, `alleger.mjs`, `simplifier.mjs`, `ranger.mjs`, `meshopt.mjs` | copies légères du dépôt et les quatre pages « La loupe Porkonia » (`meshopt.mjs` : copies deux fois et demie plus légères, pour le navigateur seulement, Blender ne les lit pas) |
| `pilote.py`, `refaits.py` | le lot taverne ; les objets du moteur remodelés (`serie.py` les reprend à la loupe) |
| `arpagnon.py`, `arpagnon2.py` | les pièces d'Arpagnon : halle, sol, étals, légumes ; grec, maisons, canal, rue, fourgonnettes |
| `place_arpagnon.py` | la place d'Arpagnon montée, six plans |
| `arpagnon3.py`, `vue_arpagnon.py` | second dessin de la place, calé sur une photo de halle ; matières calculées, pas encore des `.glb`, à valider |
| `decoller.py`, `superposees.py` | écarter et mesurer les faces dans le même plan |
| `voir.py` | photo rapide de quelques modèles posés où l'on veut |
| `pont.c`, `maille.py`, `blend.py` | sortent un modèle du moteur maison : maillage, textures, squelette |
| `personnages.py`, `objets.py` | tout ce qui vient du moteur maison |
| `pieces3000.py` | vaisseau-cochon, compteur, médaille (sources dans `habillage-3000` et `medaille-maman-boule`) |
| `redresser.py` | corrige le miroir du moteur maison |
| `catalogue.py`, `vignettes.py`, `planche.py` | catalogue et photos |

## Pièges

- L'axe x du moteur maison est à l'envers de Blender. Sans `redresser.py`, les textes sortent à l'envers et on salue de la main gauche.
- Poppins doit être dans `/usr/share/fonts/truetype/google-fonts/`, sinon les textes échouent.
- Une image posée sur l'UV « image » doit nommer cet UV : après le dépliage, l'UV par défaut n'est plus le même.
- `tour` ferme ses deux bouts : pour un anneau ou un cadran visible, prendre `bague`, sinon un disque cache l'intérieur.
- Les faces cachées sont retirées avant la cuisson. Une longue face visible seulement en son milieu peut disparaître avec elles : `loupe.longues` la garde.
- Une surface ouverte (un toit d'une seule feuille) tournée vers l'intérieur passait pour cachée et sortait trouée. Même chose pour un volume fermé cousu à l'envers. `envers.py` les retourne avant la cuisson ; lancé seul, il liste les pièces concernées.
- Deux faces dans le même plan scintillent dès que la caméra bouge, dans une page web comme dans tout moteur temps réel, alors que les images de Blender paraissent propres. `superposees.py` les mesure, `decoller.py` les écarte avant la cuisson (`serie.py` l'appelle). Écarter après la cuisson laisse des bandes noires : la zone commune a déjà été cuite dans l'ombre.
- Un grand objet a de gros points de texture (8 mm sur un sous-marin de 37 m) : un rivet doit y faire au moins 4 cm.
- Une scène entière en textures 4096 demande 14 Go de mémoire. `scene.render.use_simplify = True` et `scene.cycles.texture_limit_render = '2048'` la ramènent à 3 Go, sans différence visible en plan large.
- Cuisson : trois à dix minutes par pièce en 4096 sur 4 cœurs sans carte graphique, trois à la fois.
