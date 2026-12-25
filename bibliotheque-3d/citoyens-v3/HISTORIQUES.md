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

Les six danseurs de Kevin Ranga et Kevin en costume de scène doré (à valider par Kenny). Couleurs et coupes reprises de `moteur-3d/personnages/ranga-boyz.jpg` et `ranga-boyz-affiche.jpg` ; les silhouettes sont nouvelles.

| personnage | silhouette | coupe et costume |
|---|---|---|
| `ranga_rose` | une banane | banane platine, costume magenta |
| `ranga_bleu` | une boule disco | afro orange, costume bleu ciel |
| `ranga_canard` | une sauterelle | crête verte, anneau à l'oreille, costume émeraude |
| `ranga_violet` | un champignon | coupe au bol violette, lunettes rondes dorées |
| `ranga_rouge` | un frigo | piques bleues, costume rouge |
| `ranga_nacre` | une goutte d'eau | chignon bordeaux, costume nacré |
| `kevin_scene` | le blazer de Kevin | costume doré à paillettes, chemise blanche, cravate noire |

- `ranga_mesures.py` tient les mesures et les couleurs, `ranga_boyz.py` sculpte, `joue_ranga.py` joue : `<nom>` au repos, `<nom>_danse` pour la pose finale.
- La vue `boyz` les réunit à sept ; la place de chacun est dans `FORMATION` (photos_historiques.py).

      for n in ranga_rose ranga_bleu ranga_canard ranga_violet ranga_rouge ranga_nacre kevin_scene; do FIN=.85 python ranga_boyz.py $n /tmp/b/$n.blend; done
      python controle.py /tmp/b/ranga_rose.blend ranga_rose joue_ranga /tmp/rose.jpg .5 ranga_boyz
      python photos_historiques.py /tmp/b /tmp/photos boyz,ranga_rose 1152 32

![Les Ranga Boyz](apercus/ranga-boyz.jpg)
![Un par un](apercus/ranga-boyz-solos.jpg)
