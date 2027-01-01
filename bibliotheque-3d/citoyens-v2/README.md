# Les porko-citoyens refaits

> Look rejeté par Kenny le 25 décembre 2026. La suite se passe dans `../citoyens-v3/`.

![Les 47](apercus/planche-citoyens.jpg)

Look choisi par Kenny le 25 décembre 2026 : **Cinéma** pour tout le monde, **Vrai cochon** pour quelques rares moches.
Même squelette, mêmes mouvements et mêmes expressions que les anciens : les scènes déjà écrites avec `charger.py` marchent sans changement.

| Fichier | Rôle |
|---|---|
| `casting.py` | une ligne par citoyen : peau, tête, coupe, chapeau, habits. `look='vrai'` dans `tete` en fait un moche |
| `fabriquer.py` | sculpte, habille, attache au squelette et enregistre `../personnages/<nom>.blend` |
| `lot.sh` | plusieurs à la fois : `./lot.sh .42 kevin-ranga ranga-rose` (.42 est la finesse finale, .3 un essai) |
| `fiches.py` | met le catalogue à jour après une fabrication (puis `python ../outils/catalogue.py ..`) |
| `voir.py`, `foule.py` | photo d'un citoyen en action, ou rangée de plusieurs |
| `formes.py`, `matieres.py`, `corps.py`, `garde_robe.py`, `coiffes.py` | les outils de sculpture, les matières, le corps, les habits, les cheveux et chapeaux |
| `../poils.py` | fait pousser cheveux, duvet et fourrure au chargement |
| `portraits.py`, `planche.py` | les portraits, puis la planche et le passage en VHS |
| `looks/` | les trois looks proposés avant le choix |

Il faut `pip install bpy numpy scipy scikit-image fast-simplification`. Compter environ une minute et demie par citoyen sur un cœur.
