# La vieille taverne (essai : le coin cheminée)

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

Les matières sont calculées par Blender : la scène se filme dans Blender, elle n'existe pas en `.glb`.
