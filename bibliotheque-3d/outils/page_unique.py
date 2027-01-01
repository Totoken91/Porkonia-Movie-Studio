"""La page unique « La loupe Porkonia » : tous les objets de la bibliothèque, sauf les personnages.   python page_unique.py [ids.json]
Les modèles ne tiennent pas dans les 256 Mo d'une version : ils sont déposés comme ressources de la page (1 Go), une adresse par modèle.
ids.json : {"nom": "/_blob/…"}, tiré du résultat des dépôts. Prépare page-unique/ (index.html, liste.json, vues.json) et serre/ (WebP + Draco)."""
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
P = '/tmp/loupe/page/'; Q = P + '../page-unique/'; B = '/tmp/bibliotheque-3d/'; R = B + '../'; ICI = os.path.dirname(os.path.abspath(__file__))
AUTRES = {  # les objets sans finition « loupe », absents des anciennes pages : groupe, titre, nom court
    'chope-douzi-pleine': ('Taverne', 'Chope de Douzi Ambrée, pleine', 'Chope pleine'), 'chope-douzi-entamee': ('Taverne', 'Chope de Douzi Ambrée, entamée', 'Chope entamée'), 'chope-douzi-vide': ('Taverne', 'Chope vide', 'Chope vide'),
    'vaisseau-cochon-3000': ('Véhicules', 'Vaisseau-cochon 3000', 'Vaisseau 3000'),
    'ampli': ('Musique', 'Ampli', 'Ampli'), 'baguettes': ('Musique', 'Baguettes', 'Baguettes'), 'basse': ('Musique', 'Basse', 'Basse'), 'batterie': ('Musique', 'Batterie', 'Batterie'), 'clavier': ('Musique', 'Clavier', 'Clavier'),
    'guitare-electrique': ('Musique', 'Guitare électrique', 'Guitare élec.'), 'guitare-folk': ('Musique', 'Guitare folk', 'Guitare folk'), 'mediator': ('Musique', 'Médiator', 'Médiator'), 'micro': ('Musique', 'Micro', 'Micro'),
    'pedale-orange': ('Musique', 'Pédale orange', 'Pédale orange'), 'pedale-verte': ('Musique', 'Pédale verte', 'Pédale verte'), 'pedale-violette': ('Musique', 'Pédale violette', 'Pédale violette'), 'garage': ('Musique', 'Garage de La Répèt’', 'Garage'),
    'cassette-bleu': ('Objets', 'Cassette bleue', 'Cassette bleue'), 'cassette-noir': ('Objets', 'Cassette noire', 'Cassette noire'), 'cassette-orange': ('Objets', 'Cassette orange', 'Cassette orange'), 'cassette-vert': ('Objets', 'Cassette verte', 'Cassette verte'), 'cassette-violet': ('Objets', 'Cassette violette', 'Cassette violette'),
    'compteur-des-annees': ('Objets', 'Compteur des années', 'Compteur'), 'digicam': ('Objets', 'Appareil photo compact', 'Digicam'), 'medaille-rien-du-tout': ('Objets', 'Médaille « Rien du tout »', 'Médaille'),
    'porc-de-marche': ('Animaux', 'Porc de marche', 'Porc de marche'), 'porc-de-marche-chrome': ('Animaux', 'Porc de marche chromé', 'Porc chromé'), 'porc-de-marche-or': ('Animaux', 'Porc de marche en or', 'Porc en or')}
ORDRE = ['Arrière-Service', 'Taverne', 'Charcuterie', 'Marché', 'Place', 'Village', 'Campagne', 'Rue', 'Murs et sols', 'Cuves', 'Tuyaux', 'Fûts et casiers', 'Façades', 'Acier', 'Usine', 'Monuments', 'Véhicules', 'Musique', 'Objets', 'Animaux']
os.makedirs(P + 'serre', exist_ok=True); C = {e['nom']: e for e in json.load(open(B + 'catalogue.json'))}; L = json.load(open(P + 'liste.json'))
def serrer(a, n, *o):
    b = P + f'serre/{n}.glb'
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a): subprocess.run(['node', *o, a, b + '.tmp.glb', *(['15', '10', '14', '12'] if 'serrer' in o[0] else ['4096', '2048'])], check=True, stdout=subprocess.DEVNULL); os.replace(b + '.tmp.glb', b)
    return n
T = ThreadPoolExecutor(4); F = [T.submit(serrer, P + f'modeles/{e["nom"]}.glb', e['nom'], ICI + '/serrer.mjs') for e in L]
for n, (g, t, c) in AUTRES.items():
    e = C[n]; a = next(x for x in (B + e['fichier'], R + e['fichier']) if os.path.exists(x)); F.append(T.submit(serrer, a, n, ICI + '/draco.mjs'))
    L.append(dict(nom=n, titre=t, court=c, groupe=g, quoi=e['quoi'], tri=e.get('triangles'), taille=e.get('dimensions') or [], points=[]))
for f in F: f.result()
ids = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
for e in L:
    e['poids'] = os.path.getsize(P + f'serre/{e["nom"]}.glb'); e.pop('poidsAvant', 0)
    if e['nom'] in ids: e['u'] = ids[e['nom']]
L.sort(key=lambda e: ORDRE.index(e['groupe'])); L = (json.load(open(Q + 'scenes-liste.json')) if os.path.exists(Q + 'scenes-liste.json') else []) + L; os.makedirs(Q, exist_ok=True)
open(Q + 'liste.json', 'w').write('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False) for e in L) + '\n]'); print(len(L), 'objets', sum(e['poids'] for e in L) // 10 ** 6, 'Mo ; sans adresse :', sum('u' not in e for e in L))


json.dump({e['nom']: 'data:image/jpeg;base64,' + base64.b64encode(open(f"{P}vues/{e['nom']}.jpg", 'rb').read()).decode() for e in L if os.path.exists(f"{P}vues/{e['nom']}.jpg")}, open(Q + 'vues.json', 'w'))
