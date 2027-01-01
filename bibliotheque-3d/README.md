# La bibliothèque 3D de Porkonia

Des modèles prêts à poser dans une scène Blender : personnages animés, taverne, rue, bâtiments, la ville d'Arpagnon, la brasserie de Couennefort et son bourg, des arbres et des maisons de campagne, monuments, véhicules, scène de bal. La liste complète est dans [catalogue.md](catalogue.md), les photos dans `apercus/`.

![Le coin cheminée de la vieille taverne, monté avec la bibliothèque](apercus/coin-taverne.jpg)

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

`outils/coin_taverne.py` est une scène complète à prendre pour modèle : `python outils/coin_taverne.py image.png 960 40`. `outils/taverne.py` monte la salle avec les citoyens (`python outils/taverne.py image.png large 960 24`). `outils/place_arpagnon.py` monte la place d'Arpagnon de la même façon (plans `place`, `halle`, `fond`, ou une caméra libre), `outils/lavoir_arpagnon.py` le passage du lavoir. Il faut Python 3.11 ou plus récent et `pip install bpy`.

## Monter une place

`monter.py` assemble les modules : une halle de la longueur voulue, un sol pavé, un rang de maisons collées.

```python
import monter as M
M.halle((12, 16), lacet=90, travees=3)                 # travées de 3,63 m, deux croupes, tous les poteaux, faîte qui s'affaisse
M.sol(0, 32, -24, 56, caniveau=True)                   # dalles de 4 m, la première colonne porte le caniveau
M.bordure(-24, 48)                                     # bordure de grès et trottoir
M.rang(['maison-cafe', 'maison-mercerie', 'maison-tabac'], 0, 30)
M.alleger([camera.location])                           # avant un grand rendu : moins de triangles au loin
```

La place entière fait 16 millions de triangles (22 avec les originaux) et peut dépasser 14 Go de mémoire en 1600 × 1200 ; `alleger` en retire plus de la moitié sans différence visible.

![Sous la halle](apercus/arpagnon-sous-la-halle.jpg)

## Monter une usine

Couennefort (`outils/couennefort_vue.py`, plan dans `outils/couennefort_plan.py`) reproduit la première image de sa fiche Porkopédia : `python outils/couennefort_vue.py image.png 1448 48`. `CAM=x,y,z,tx,ty,tz,focale` change de point de vue, `BOITES=1` montre les volumes seuls pour placer vite, `BORD=x0,y0,x1,y1` (de 0 à 1) ne calcule qu'un morceau de l'image, `GARDE=scene.blend` enregistre la scène montée. Elle demande environ 12 Go de mémoire : rien d'autre de lourd en même temps.

![Couennefort](apercus/couennefort.jpg)

La ville entière (`outils/ville.py`, visite « Couennefort entière » dans La loupe) :

![Couennefort entière](apercus/couennefort-entiere-ciel.jpg)

Autres vues dans `apercus/` : `couennefort-entiere-ficelles.jpg` (la cour aux cordes à linge), `-toits`, `-quais`, `-valide` (la vue de l'usine, dans la ville), `-traversee`, `-cuisine`, `-bar`.

- **Tuyaux** : quatre familles (`calorifuge`, `inox`, `laiton`, `rouille`), chacune en `court` (1 m), `long` (3 m), `coude` et `te`. Un tuyau part de l'origine vers +x ; le coude entre par +x et sort vers le haut. La fonction `tuyau(famille, point, point, …)` de la scène pose droits et coudes toute seule.
- **Façades** : modules de 4 m sur 3,5 m, face vers -y, le bas à z = 0. `bloc(x, y, z, 'pf Fp pp')` monte un bâtiment, une lettre par module, du haut vers le bas.
- **Passerelles** : modules de 2 m, plancher à z = 0. Charpente de 4 m sur 3,5 m. Rails de monte-charge de 3,5 m.
- **Bourg et campagne** (`outils/couennefort_campagne.py`) : les maisons, les champs, les bois et les haies sont placés d'après leurs repères dans la photo. Ce qui est loin est allégé tout seul, et la brume est ajoutée à la fin selon la distance.
- Les façades allumées et les galeries portent leur propre lumière ; il faut ajouter des lampes pour éclairer autour.

## Monter le Guichet Zéro

Le secteur d'entrée de l'Arrière-Service, 25 pièces (`arriere-service/`, fabriquées par `outils/arriere.py`). Tout se pose sur une trame de 20 cm, celle des groins du papier peint : le motif se raccorde d'un module à l'autre. Cloisons : 20 cm d'épaisseur, 2,50 m de haut, face vers -y. Faux plafonds et néons : le dessous est à z = 0, à poser à 2,50 m. Moquettes : le dessus est à z = 0. `faux-plafond-vide-neon` laisse une case de 1,33 m sur 0,67 m, centrée en (0, -0,33), pour un néon. `outils/salle_zero.py <dossier des .glb> image.jpg large|pres` monte une salle entière avec ces pièces.

La photo de la Porkopédia a aussi sa reconstitution exacte, à part : `outils/guichet-zero/` (voir son README).

## Visiter une scène en temps réel

La page « La loupe Porkonia » ouvre aussi des scènes entières (catégorie « Scènes ») : le Guichet Zéro, la Halle repliée, la vieille taverne, la place d'Arpagnon et Couennefort. Une scène, c'est un paquet `.glb` où chaque pièce ne figure qu'une fois, allégée, avec une version lointaine, plus un fichier `.json` qui dit où la poser. La lumière est calculée d'avance par Cycles dans une grille de sondes : elle ne bouge pas quand on déplace un objet. Les réglages sont dans `scenes/<nom>/`.

Dans l'ordre, depuis `outils/` (les chemins de travail sont écrits en tête de chaque script) :

1. `scene_tirer.py <nom> <script de la scène>` relève les pièces posées et les lampes.
2. `scene_reste.py <nom>` range ce qui n'est pas une pièce ; pour Couennefort il ajoute la campagne tout autour (`scene_plaine.py`).
3. `scene_liste.py <nom> <triangles visés>` puis `node scene_paquet.mjs` : le paquet, 32 Mo au plus par fichier (Arpagnon en a deux).
4. `scene_sondes.py <nom> [échantillons]` : la lumière, les reflets, les murs qui arrêtent.
5. `scene_ranger.py <nom>` : le fichier que lit `outils/page/scenes.js`.

Couennefort entière (25 000 pièces posées, 190 modèles) passe par quatre scripts de plus, parce qu'aucune machine n'affiche autant de murs en détail :

1. `ville.py scn/couennefort/scene.json scn/ville/scene.json` écrit le plan ; `scene_reste.py ville` refait la campagne autour.
2. `imposteur.py .. /tmp/loin $(python ville_liste.py noms)` photographie de face chaque mur et chaque sol : au loin, un mur est une photo sur une boîte de dix triangles.
3. `ville_liste.py 400` puis `scene_paquet.mjs` sur `paquet-1.json` et `paquet-2.json`.
4. `scene_sondes.py ville 48`, `scene_ranger.py ville`. Dans `vue.json`, `"grand": 1` demande à `scenes.js` de choisir la version de chaque pièce une par une, selon sa distance.

Une image fixe de la ville : `ville_vue.py plan.json paquet-1-brut.glb,paquet-2-brut.glb image.jpg x,y,z,tx,ty,tz,focale` (3 à 4 Go, quelques minutes).

Pièges : simplifier les matières d'une pièce une à une la déchire ; supprimer les petits morceaux troue les toits et les pavés (`tout` dans `reglages.json`) ; une pièce posée en miroir a ses faces à l'envers.

**Une scène sans fin.** La Halle repliée est une maille de 24 m sur 24 (66 tables). `"boucle": [x, y, largeur, profondeur, portée]` dans `vue.json` la répète tout autour du visiteur, qui repasse de l'autre côté sans le voir ; `scene_sondes.py` éclaire alors la maille avec ses voisines. Le décor doit se raccorder d'un bord à l'autre et la brume doit cacher la limite de portée.

`"souple": true` dans `reglages.json` laisse meshoptimizer souder à travers les coutures de texture : c'est ce qui permet une version lointaine vraiment légère d'une pièce faite de nombreux morceaux. À garder pour le lointain, l'image de surface bave un peu.

Pour ajouter un niveau de l'Arrière-Service : ses formes dans un script comme `repliee.py`, sa salle dans un script comme `salle_repliee.py` (image au cadrage de la photo avec `ref`), puis `ajout_niveau.py` pour la page.

## La finition « loupe »

Trois cent quatre-vingt-seize pièces (l'Arrière-Service, taverne, table, décor, rue, scène, monuments, bâtiments, véhicules, Arpagnon, Couennefort) sont faites pour être filmées de tout près : formes sculptées, texture de couleur de 4096 points, relief de 2048, et par-dessus une texture de matière qui se répète (grain du bois, fibres, porosité de la pierre). `charger.poser` branche cette dernière tout seul, depuis `details/`. Un simple import du `.glb` marche aussi, sans ce dernier niveau de détail.

- Dans `catalogue.json`, ces pièces portent `"finition": "loupe"`.
- Les textures sont en WebP pour que le dépôt reste raisonnable. Les originaux en 4096 PNG (trois fois plus lourds) sont dans les fichiers du projet, `bibliotheque-3d/originaux/` ; ceux de la vieille taverne sont dans `taverne-v2/pieces/`.
- Elles pèsent 200 000 à 600 000 triangles. Pour une foule d'objets au loin, préférer des copies (`poser` partage la géométrie) à des modèles différents.
- Pour les regarder de près sans Blender : [La loupe Porkonia](https://claude.ai/artifact/W8d4FSHeAWgK2zm6CNNG4z), une seule page privée avec tous les objets de la bibliothèque (ces pièces, les chopes, les instruments, les cassettes, le porc de marche), une recherche et des catégories. Chaque modèle se charge quand on l'ouvre. Les personnages n'y sont pas. Elle remplace les neuf anciennes pages.
- La vieille taverne (46 pièces) se monte par modules de 2 m : murs `mur-colombage`, `mur-moellons` et `mur-alcove`, sol `dalles-taverne`, plafond `plafond-solives` posé à 2,62 m. La cheminée monte maintenant à 2,60 m au lieu de 2,10 m.
- Les porko-citoyens, les chopes de verre et le porc de marche n'ont pas été touchés.

![Les premières pièces](apercus/planche-loupe.jpg)

## Conventions

- Fichiers `.glb`, en mètres, façade vers -y dans Blender, posés au sol. Ce qui s'accroche au mur a son dos à y = 0 ; ce qui pend a son point d'accroche en haut.
- **Le moteur maison (`moteur-3d/`) ne lit pas ces fichiers** : une scène faite avec la bibliothèque se filme dans Blender. Le moteur maison continue de marcher de son côté.
- Citoyens : 1,30 m environ, 25 images/s. Actions : `attente`, `marche`, `salut`, `garde_a_vous`, `trinque`, `danse` ; les Ranga Boyz ont aussi `ranga_style`.
- **Deux échelles.** La taverne est à la taille des citoyens (1,30 m). Arpagnon est à la taille réelle des humains (portes de 2 m), pour les accueillir plus tard ; les cochons s'y posent à `ech=1.3`.
- La halle se monte par morceaux : une `halle-croupe` à chaque bout, des `halle-travee` tous les 4,60 m entre les deux, autant qu'on veut. Les pavés, le canal et les garde-corps se répètent aussi.
- Visage : `regard_gauche/droite/haut/bas`, `mi_clos`, `fermes`, `contents`, `parle`, `ouverte`, `rond`.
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
| `page_faire.py`, `lots_page.py`, `alleger.mjs`, `simplifier.mjs`, `ranger.mjs`, `meshopt.mjs` | copies légères du dépôt et préparation des objets pour la page « La loupe Porkonia » (`meshopt.mjs` : copies deux fois et demie plus légères, pour le navigateur seulement, Blender ne les lit pas) |
| `page_unique.py`, `serrer.mjs`, `draco.mjs`, `page/index.html` | la page unique : copies Draco (un tiers plus légères que meshopt, sans différence visible), liste et vignettes. Les modèles sont déposés comme ressources de la page (1 Go au plus, 864 Mo pris) parce qu'une version est limitée à 256 Mo ; le décodeur `draco/` vient du paquet `three` |
| `ruche.py`, `ruche_toits.py` | Couennefort entière : façades, coursives, toits, quais, terminal, intérieurs (88 pièces, modules de 4 m × 3,50 m) |
| `ville_masse.py`, `ville.py`, `terrain.py` | le plan de Couennefort entière : blocs, puis façades, escaliers, tuyaux, quais, faubourgs et cinq intérieurs |
| `recolter.py`, `ajout_couennefort.py` | des pièces cuites vers la bibliothèque, puis vers la page |
| `pilote.py`, `refaits.py` | le lot taverne ; les objets du moteur remodelés (`serie.py` les reprend à la loupe) |
| `arpagnon.py`, `arpagnon2.py` | les pièces d'Arpagnon : halle, sol, étals, légumes ; grec, maisons, canal, rue, fourgonnettes |
| `arpagnon4.py` | la place validée par Kenny le 26 décembre 2026 : halle, sol et neuf maisons en modules |
| `place_arpagnon.py`, `lavoir_arpagnon.py` | la place montée avec la bibliothèque ; le passage du lavoir |
| `arpagnon3.py`, `vue_arpagnon.py`, `apercu4.py` | le dessin d'origine de cette place et ses aperçus rapides, en matières calculées |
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
