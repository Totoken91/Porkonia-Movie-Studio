# Biscuit et le garage de La Répèt'

Modèles, décor, textures et sons de La Répèt', prêts pour la vidéo. Les `.glb` s'ouvrent dans Blender (Fichier > Importer > glTF) et dans la plupart des logiciels 3D.

![Tous les modèles](apercus/planche-modeles.jpg)

## Contenu

| Dossier | Quoi |
|---|---|
| `modeles/` | Biscuit, son bassiste (lunettes), son batteur (bandeau), son chanteur (bonnet), un second guitariste ; guitares électrique et folk, basse, clavier, batterie sur estrade, médiator, 5 cassettes à étiquette vierge, garage complet |
| `textures/` | croûte de Biscuit (couleur et relief), atlas du garage, affiches, tapis, setlist, façade d'ampli |
| `sources/garage.blend` | le garage modifiable, relié à `textures/affiches/` |
| `sources/monter-scene.py` | place le groupe dans le garage et rend une image 4:3 |
| `sons/` | notes de piano, guitares et basse, coups de batterie ; licences dans `CREDITS.txt` |
| `apercus/` | images de référence, dont le mode concert du site |

## Rendre une image

```bash
blender -b -P sources/monter-scene.py -- image.png scene.blend
```

Le second fichier, facultatif, garde la scène pour la modifier ou l'animer. Résultat attendu : `apercus/scene-blender-4x3.jpg`.

## À savoir

- **Mains** : chaque gant a 15 os (`paume_G`, `index1_G`… `pouce2_D`). Elles sont livrées ouvertes, sans animation. Le jeu sur les instruments et la batterie animée sont calculés par le site, ils ne sont pas dans les `.glb`.
- **Visage** : la texture vient de la photo de référence de Biscuit. Ne pas la remplacer par un dessin. Les traits (yeux, sourcils, bouche) sont des objets séparés, sans os ni formes clés.
- **Garage** : l'éclairage est déjà dans les textures. Les lampes ajoutées éclairent les personnages, pas les murs, et ils n'y projettent pas d'ombre. Pour changer la lumière du décor, partir de `garage.blend`. Vue « Standard » obligatoire, sinon les couleurs changent.
- **Sons** : piano, guitares et basse sont en CC BY 3.0. Citer les auteurs de `CREDITS.txt` dans la description d'une vidéo qui les utilise.
- Aucun morceau n'est inclus.
- Biscuit est distinct des personnages Porkonia de `moteur-3d/`, qui ont leur propre moteur.

Export du 23 décembre 2026, depuis `Totoken91/la-repet`, version `852ec56`.
