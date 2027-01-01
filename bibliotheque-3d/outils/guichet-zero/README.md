# Le Guichet Zéro, reconstitution exacte de la photo

Scène Blender qui refait la première photo de la fiche « Le Guichet Zéro » au même cadrage. La scène prête à ouvrir (textures incluses) est dans les fichiers du projet : `bibliotheque-3d/guichet-zero/guichet-zero.blend`.

Comment c'est fait :

1. `calib.py` retrouve la caméra d'après les lignes de fuite ; `cam.py` la donne (focale 1522 px, œil à 1,46 m, plafond à 2,50 m).
2. `decor.py` et `surfaces.py` replacent murs, pavés lumineux, faux plafond et guichet à partir des pixels mesurés ; `relief.py` et `hauteurs.py` relèvent les groins un par un et en font du relief ; `objets.py` modèle la machine et les jetons.
3. `scene.py` monte et rend (`ECH` échantillons, `SORTIE`, `BLEND` pour enregistrer). `regle.py` règle les lampes.
4. `teinte.py` compare le rendu à la photo et corrige la couleur de chaque surface, dans son propre repère redressé ; `tour.sh` enchaîne un rendu et une correction. `post.py` ajoute le halo des lampes et mesure l'écart.

Les formes, les reliefs et la lumière sont calculés. Les couleurs, les taches et l'usure viennent de la photo elle-même, redressée et posée sur les surfaces. Ce que la photo ne montre pas (derrière les cloisons, le fond du local) est inventé, et seul le cadrage d'origine est garanti.

Il faut la photo dans `ref/ref.png` (1448 x 1086) et des dossiers `tex/` et `rendus/` ; les scripts se lancent depuis ce dossier.
