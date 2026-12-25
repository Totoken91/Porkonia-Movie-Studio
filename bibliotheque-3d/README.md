# La bibliothèque 3D de Porkonia

Des modèles prêts à poser dans une scène Blender : personnages animés, taverne, rue, bâtiments, monuments, véhicules, scène de bal. La liste complète est dans [catalogue.md](catalogue.md), les photos dans `apercus/`.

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

`outils/taverne.py` est une scène complète à prendre pour modèle : `python outils/taverne.py image.png large 960 24`. Il faut Python 3.11 ou plus récent et `pip install bpy`.

## Conventions

- Fichiers `.glb` (`.blend` pour les citoyens, dont les poils ne passent pas en `.glb`), en mètres, façade vers -y dans Blender, posés au sol. Ce qui s'accroche au mur a son dos à y = 0 ; ce qui pend a son point d'accroche en haut.
- **Le moteur maison (`moteur-3d/`) ne lit pas ces fichiers** : une scène faite avec la bibliothèque se filme dans Blender. Le moteur maison continue de marcher de son côté.
- Citoyens : 1,30 m environ, 25 images/s. Actions : `attente`, `marche`, `salut`, `garde_a_vous`, `trinque`, `danse` ; les Ranga Boyz ont aussi `ranga_style`.
- Visage : `regard_gauche/droite/haut/bas`, `mi_clos`, `fermes`, `contents`, `parle`, `ouverte`, `rond`.
- Les 47 citoyens refaits (look Cinéma, et Vrai cochon pour cinq moches) sont faits par `citoyens-v2/`. `charger.py` fait pousser leurs cheveux et leur duvet au chargement ; pour une foule vue de loin, mettre `B.POILS = .3` avant de les poser. Les anciens `.glb` restent dans le dossier : `citoyens-v2/fabriquer.py` y prend le squelette et les mouvements.
- La chope est le modèle standard, sans changement. Près d'un citoyen, l'agrandir de 1,5 à 2,4.
- Le porc de marche est celui de la Grande Parade, figé : ne pas toucher à sa forme ni à ses couleurs. Le corps élancé de Martin Plaisir est à lui seul.
- La Répèt' reste dans `assets-3d/la-repet/` ; le catalogue y renvoie et `charger.py` la trouve. Ses sons ont leurs crédits dans `assets-3d/la-repet/sons/CREDITS.txt`.

## Fabriquer un nouvel objet

`outils/pilote.py` et `outils/refaits.py` montrent la méthode : on assemble des pièces (`planche`, `tour`, `tube`, `forme`, `contour`, `texte`), on leur donne une matière calculée (`bois`, `metal`, `pierre`…), et `ranger` cuit le tout en textures.

```sh
pip install bpy numpy scipy scikit-image xatlas fast-simplification pillow
cd outils && cp -r ../../moteur-3d /tmp/m && ./compiler.sh /tmp/m && export PONT=/tmp/m
BROUILLON=1 python pilote.py /tmp/essai 0/1 tabouret     # rapide, textures de 1024
python pilote.py .. 0/1 tabouret && python catalogue.py ..
python vignettes.py .. /tmp/vignettes 400 12 tabouret
```

| Outil | Rôle |
|---|---|
| `atelier.py` | formes, matières, cuisson |
| `pilote.py`, `refaits.py` | le lot taverne ; les objets du moteur remodelés |
| `pont.c`, `maille.py`, `blend.py` | sortent un modèle du moteur maison : maillage, textures, squelette |
| `personnages.py`, `objets.py` | tout ce qui vient du moteur maison |
| `pieces3000.py` | vaisseau-cochon, compteur, médaille (sources dans `habillage-3000` et `medaille-maman-boule`) |
| `redresser.py` | corrige le miroir du moteur maison |
| `catalogue.py`, `vignettes.py`, `planche.py` | catalogue et photos |

## Pièges

- L'axe x du moteur maison est à l'envers de Blender. Sans `redresser.py`, les textes sortent à l'envers et on salue de la main gauche.
- Poppins doit être dans `/usr/share/fonts/truetype/google-fonts/`, sinon les textes échouent.
- Une image posée sur l'UV « image » doit nommer cet UV : après le dépliage, l'UV par défaut n'est plus le même.
- Cuisson : une à trois minutes par objet en 2048 sur 4 cœurs sans carte graphique.
