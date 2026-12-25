# Nouveaux porko-citoyens, trois essais

**En attente de l'avis de Kenny. Rien n'est étendu aux 47 avant son accord.** Le look précédent (`citoyens-v2/`) a été rejeté.

Le parti pris : un dessin de personnage avant tout. Une silhouette par cochon (le garde est un bloc, le serveur un trait, la chanteuse une boule), des yeux simples (bille blanche, pupille noire, paupière franche), des cheveux et des moustaches modelés dans la masse, une pose qui raconte quelque chose.

| fichier | rôle |
|---|---|
| `pate.py` | les volumes communs : tubes, plis, mains à deux doigts, sabots, yeux, oreilles |
| `trois.py` | les trois personnages |
| `scene.py` | la mise en scène à la taverne, vue d'ensemble et gros plans |
| `vhs.py` | le passage en VHS Canal Pork |

    SAUVE=/tmp/b/garde.blend FIN=.8 python trois.py garde essai.png pied,visage     # de même pour serveur et chanteuse
    python scene.py /tmp/b image.png 1200 24
    python vhs.py image_large.png vhs.jpg

Ces trois-là sont sculptés dans leur pose : ils n'ont pas encore de squelette, donc pas d'animation.

![Les trois](apercus/ensemble-vhs.jpg)
