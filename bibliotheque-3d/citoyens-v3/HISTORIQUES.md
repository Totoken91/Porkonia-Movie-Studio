# Figures historiques en porko-citoyens

Kenny Desaintfuscien, Fatbass (Edwin Valentin), Martin Plaisir et Kevin Ranga (à valider par Kenny), dans le style validé des nouveaux citoyens (voir README.md).

| personnage | silhouette | références suivies |
|---|---|---|
| `kenny` | un coton-tige bouclé | planche en pied et portrait de la Porkopédia : boucles noires, lunettes à monture haute, pull noir roulé aux coudes, chope, listing perforé |
| `fatbass` | un caisson de basses | portraits d'Edwin Valentin : locks attachées, bouc, vareuse de lieutenant sur sweat rouge, casque, casquette à la main |
| `martin` | un S mené par les hanches | `moteur-3d/personnages/martin-plaisir.jpg` : oreilles dressées, chemise bordeaux ouverte, chaîne, pattes d'eph' crème, sabots noirs. Ce corps reste à lui seul |
| `kevin` | un blazer resté sur son cintre | portraits de la Porkopédia : cheveux courts noirs, gros sourcils, blazer gris, chemise noire ; la spatule de sa marmite de curry, son téléphone sur un porkanimé, son mouchoir qui sort de la poche, la bouche qui hésite |

**Le modèle de base a les mains libres.** Les objets tenus sont une version à part : `kenny_objets` (chope), `fatbass_objets` (vinyle, casquette), `kevin_objets` (spatule à curry, téléphone). Même nom pour la fabrication, le jeu et la photo.

- `historiques.py` les sculpte, `joue_historiques.py` les fait jouer, `photos_historiques.py` les photographie à la taverne sans filtre.
- Os souples ajoutés : `afro`, `papier`, `papier2`, `locks1`, `locks2` ; `mouchoir` ; `vinyle` peut tourner sur son axe.
- Prises : `main_poing` referme les deux doigts autour d'une barre (l'anse de la chope), `main_pince` serre un objet plat dans la fente du sabot, un doigt de chaque côté (le vinyle, la visière de la casquette). `gros_plan.py` photographie une main sous six angles pour les contrôler.

      for n in kenny fatbass martin kevin kenny_objets fatbass_objets kevin_objets; do FIN=.85 python historiques.py $n /tmp/b/$n.blend; done
      python controle.py /tmp/b/kenny.blend kenny joue_historiques /tmp/kenny.jpg .5 historiques
      python photos_historiques.py /tmp/b /tmp/photos ensemble,kevin,kevin_objets 1152 32
      python gros_plan.py /tmp/b/kenny_objets.blend kenny_objets joue_historiques R /tmp/main.jpg .5 .6

![Les quatre](apercus/historiques-ensemble.jpg)
![Avec leurs objets](apercus/historiques-ensemble-objets.jpg)
![Tour complet](apercus/historiques-tour.jpg)
![Les prises](apercus/historiques-prises.jpg)

## Les Ranga Boyz

Kevin en costume de scène doré et ses six danseurs (à valider par Kenny). **Un seul moule pour les sept**, comme dans l'original (`moteur-3d/personnages/ranga-boyz.jpg`, `ranga-boyz-affiche.jpg`) : même corps, même visage, même costume croisé. C'est ce qui fait le groupe ; une première version avec une silhouette par danseur a été refusée. Et ils sont beaux, façon K-pop : lentilles de couleur, eye-liner, créoles, vraies coupes.

| personnage | costume | coupe |
|---|---|---|
| `kevin_scene` | doré | rideau noir, gros sourcils |
| `ranga_rose` | magenta | banane platine vers l'arrière |
| `ranga_bleu` | bleu ciel | boucles orange, frange |
| `ranga_canard` | émeraude | crête souple turquoise, nuque longue |
| `ranga_violet` | violet | frange légère, lunettes rondes dorées |
| `ranga_rouge` | rouge | mèches effilées bleues |
| `ranga_nacre` | nacré | chignon bordeaux, deux mèches |

- `ranga_mesures.py` tient le moule commun (`MOULE`) puis, pour chacun, ses couleurs et sa coupe, `ranga_boyz.py` sculpte, `joue_ranga.py` joue : `<nom>` au repos, `<nom>_danse` pour la pose finale.
- La vue `boyz` les réunit à sept ; la place de chacun est dans `FORMATION` (photos_historiques.py).

      for n in ranga_rose ranga_bleu ranga_canard ranga_violet ranga_rouge ranga_nacre kevin_scene; do FIN=.85 python ranga_boyz.py $n /tmp/b/$n.blend; done
      python controle.py /tmp/b/ranga_rose.blend ranga_rose joue_ranga /tmp/rose.jpg .5 ranga_boyz
      python photos_historiques.py /tmp/b /tmp/photos boyz,ranga_rose 1152 32

![Les Ranga Boyz](apercus/ranga-boyz.jpg)
![Un par un](apercus/ranga-boyz-solos.jpg)
