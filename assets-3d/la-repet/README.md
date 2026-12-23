# Biscuit et le garage de La Répèt'

Biscuit, son groupe, leurs instruments et le garage, prêts pour la vidéo : modèles détaillés, visage réglable, musiciens déjà animés et la musique qui va avec. Les `.glb` s'ouvrent dans Blender (Fichier > Importer > glTF) et dans la plupart des logiciels 3D.

![Tous les modèles](apercus/planche-modeles.jpg)

## Contenu

| Dossier | Quoi |
|---|---|
| `animations/` | les musiciens qui jouent et Biscuit qui parle, salue, danse, se filme ou attend |
| `modeles/` | les mêmes personnages immobiles, et chaque objet seul : guitares, basse, clavier, batterie, micro, baguettes, médiator, ampli, 3 pédales, 5 cassettes, appareil photo compact, garage |
| `boucle-audio/` | la boucle jouée dans les animations : un WAV par musicien, plus `groupe.wav` |
| `textures/` | croûte de Biscuit (2048 px), atlas du garage, affiches, tapis, setlist |
| `sources/` | `monter-scene.py` (la scène complète) et `garage.blend` (le décor modifiable) |
| `sons/` | notes de piano, guitares et basse, coups de batterie ; licences dans `CREDITS.txt` |
| `apercus/` | images de référence et film d'essai |

## Filmer le groupe

```bash
blender -b -P sources/monter-scene.py -- film.mp4 --plan large
blender -b -P sources/monter-scene.py -- image.png scene.blend --plan batteur
```

Plans : `large`, `biscuit`, `chanteur`, `batteur`, `bassiste`. Biscuit joue de l'`electrique`, de la `folk` ou du `clavier` (`--instrument`). `--qualite`, `--largeur`, `--debut` et `--fin` règlent le rendu. Le second fichier, facultatif, garde la scène pour la modifier. Exemple de résultat : `apercus/groupe-qui-joue.mp4`.

## Animations

| Fichier | Durée |
|---|---|
| `biscuit-guitare-electrique`, `biscuit-guitare-folk`, `biscuit-clavier`, `bassiste-basse`, `batteur-batterie`, `chanteur-micro` | 9,6 s, 100 à la noire, 4 mesures |
| `biscuit-repos`, `biscuit-filme` | 6 s |
| `biscuit-danse` | 4,8 s, sur le même tempo |
| `biscuit-parle` | 4 s, texte imaginaire |
| `biscuit-salue` | 3,2 s |

Toutes tournent en boucle sans raccord visible. **Mettre la scène à 25 images/s avant d'importer** : les temps tombent alors pile sur des images. Les musiciens partent tous ensemble à l'image 0, avec le début de `groupe.wav`.

La boucle est une composition écrite pour ce dépôt, pas une reprise. Le chanteur ouvre la bouche sur `guide-chant.wav`, une mélodie au piano : il n'y a pas de voix enregistrée.

## Le visage

Cinq objets (`visage_chocolat`, `visage_yeux`, `visage_eclat`, `visage_bouche`, `visage_langue`) partagent les mêmes formes clés. Donner la même valeur aux cinq :

| Forme | Effet |
|---|---|
| `cligne` | ferme les yeux |
| `sourire`, `triste` | coins de la bouche |
| `sourcils`, `colere` | lève ou fronce les sourcils |
| `chant`, `bouche_o` | ouvre la bouche, en large ou en rond |
| `regard` | déplace l'éclat des yeux |

Dans Blender, en Python :

```python
def visage(forme, valeur, image):
    for o in bpy.data.objects:
        if o.name.startswith('visage_'):
            k = o.data.shape_keys.key_blocks[forme]; k.value = valeur; k.keyframe_insert('value', frame=image)
```

S'il y a plusieurs biscuits dans la scène, limiter la boucle à ceux qu'on veut. Les animations fournies pilotent déjà ces formes : pour les reprendre à la main, partir de `modeles/`.

## À savoir

- **Mains** : 15 os par gant (`paume_G`, `index1_G`… `pouce2_D`).
- **Visage** : la croûte vient de la photo de référence de Biscuit. Ne pas la remplacer par un dessin.
- **Garage** : son éclairage est dans ses textures. Les lampes ajoutées éclairent les personnages, pas les murs, et n'y projettent pas d'ombre ; `monter-scene.py` pose donc des ombres douces au sol. Pour changer la lumière du décor, partir de `garage.blend`. Vue « Standard » obligatoire, sinon les couleurs changent.
- **Cassettes** : le plastique est transparent (transmission). Un logiciel qui ne gère pas cette option les montrera opaques.
- **Clavier** : une touche = un objet (`touche_36` à `touche_84`). Biscuit est derrière, le grave est donc à droite de l'image.
- **Sons** : piano, guitares et basse sont en CC BY 3.0, y compris dans `boucle-audio/`. Citer les auteurs de `CREDITS.txt` dans la description d'une vidéo qui les utilise.
- Biscuit est distinct des personnages Porkonia de `moteur-3d/`, qui ont leur propre moteur.

Fabriqué par `tools/studio/` dans `Totoken91/la-repet`.
