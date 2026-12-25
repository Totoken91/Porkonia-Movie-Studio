# Figures historiques en porko-citoyens

Premier lot, à valider par Kenny : Kenny Desaintfuscien, Fatbass (Edwin Valentin) et Martin Plaisir, dans le style validé des nouveaux citoyens (voir README.md).

| personnage | silhouette | références suivies |
|---|---|---|
| `kenny` | un coton-tige bouclé | planche en pied et portrait de la Porkopédia : boucles noires, lunettes à monture haute, pull noir roulé aux coudes, chope, listing perforé |
| `fatbass` | un caisson de basses | portraits d'Edwin Valentin : locks attachées, bouc, vareuse de lieutenant sur sweat rouge, casque, casquette à la main |
| `martin` | un S mené par les hanches | `moteur-3d/personnages/martin-plaisir.jpg` : oreilles dressées, chemise bordeaux ouverte, chaîne, pattes d'eph' crème, sabots noirs. Ce corps reste à lui seul |

- `historiques.py` les sculpte, `joue_historiques.py` les fait jouer, `photos_historiques.py` les photographie à la taverne sans filtre.
- Os souples ajoutés : `afro`, `papier`, `papier2`, `locks1`, `locks2` ; `vinyle` peut tourner sur son axe.
- Prises : `main_poing` referme les deux doigts autour d'une barre (l'anse de la chope), `main_pince` serre un objet plat dans la fente du sabot, un doigt de chaque côté (le vinyle, la visière de la casquette). `gros_plan.py` photographie une main sous six angles pour les contrôler.

      for n in kenny fatbass martin; do FIN=.85 python historiques.py $n /tmp/b/$n.blend; done
      python controle.py /tmp/b/kenny.blend kenny joue_historiques /tmp/kenny.jpg .5 historiques
      python photos_historiques.py /tmp/b /tmp/photos ensemble,kenny,fatbass,martin 1152 32
      python gros_plan.py /tmp/b/kenny.blend kenny joue_historiques R /tmp/main.jpg .5 .6

![Les trois](apercus/historiques-ensemble.jpg)
![Tour complet](apercus/historiques-tour.jpg)
![Les prises](apercus/historiques-prises.jpg)
