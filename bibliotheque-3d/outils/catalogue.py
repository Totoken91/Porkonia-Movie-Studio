"""Rassemble les fiches et La Répèt' dans catalogue.json et catalogue.md : python catalogue.py dossier_bibliotheque"""
import json, glob, os, sys, struct
bib = sys.argv[1]; F = [json.load(open(p, encoding='utf-8')) for p in glob.glob(bib + '/fiches/*.json')]
REPET = {'biscuit': ('personnages', 'Biscuit, le guitariste de La Répèt\''), 'biscuit-bassiste': ('personnages', 'le bassiste de La Répèt\''), 'biscuit-batteur': ('personnages', 'le batteur de La Répèt\''), 'biscuit-chanteur': ('personnages', 'le chanteur de La Répèt\''), 'biscuit-guitariste-2': ('personnages', 'Biscuit, seconde tenue'), 'ampli': ('musique', "l'ampli du garage"), 'baguettes': ('musique', 'les baguettes'), 'basse': ('musique', 'la basse'), 'batterie': ('musique', 'la batterie'),
         'clavier': ('musique', 'le clavier'), 'digicam': ('objets', "l'appareil photo compact"), 'garage': ('batiments', 'le garage de La Répèt\', décor complet'), 'guitare-electrique': ('musique', 'la guitare électrique'), 'guitare-folk': ('musique', 'la guitare folk'), 'mediator': ('musique', 'le médiator'), 'micro': ('musique', 'le micro')}
ANIM = {'bassiste-basse': 'le bassiste qui joue', 'batteur-batterie': 'le batteur qui joue', 'biscuit-clavier': 'Biscuit au clavier', 'biscuit-danse': 'Biscuit danse', 'biscuit-filme': 'Biscuit se filme', 'biscuit-guitare-electrique': 'Biscuit à la guitare électrique', 'biscuit-guitare-folk': 'Biscuit à la guitare folk', 'biscuit-parle': 'Biscuit parle', 'biscuit-repos': 'Biscuit au repos', 'biscuit-salue': 'Biscuit salue', 'chanteur-micro': 'le chanteur au micro'}
def tri(p):
    b = open(p, 'rb').read(); g = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); A = g['accessors']; return sum(A[q['indices']]['count'] // 3 for m in g['meshes'] for q in m['primitives']), [a.get('name', '') for a in g.get('animations', [])]
rep = os.path.join(bib, '..', 'assets-3d', 'la-repet')
for d in ('modeles', 'animations'):
    for p in sorted(glob.glob(f'{rep}/{d}/*.glb')):
        n = os.path.basename(p)[:-4]; t, a = tri(p); cat, quoi = REPET.get(n) or (('personnages', ANIM[n]) if n in ANIM else ('musique', n.replace('-', ' ').replace('pedale', 'pédale')) if 'pedale' in n else ('objets', n.replace('-', ' ')))
        F.append(dict(nom=n if d == 'modeles' else n + '-anime', categorie=cat, fichier=f'../assets-3d/la-repet/{d}/{n}.glb', quoi=quoi, triangles=t, octets=os.path.getsize(p), actions=a if d == 'animations' else [], source='la-repet'))
P = {'kevin-ranga': 'Kevin Ranga, le chef des Ranga Boyz, en or', 'martin-plaisir': 'Martin Plaisir, le danseur légendaire, 1,90 m', 'dj-viteau': 'le DJ Viteau', 'chanteuse': 'la chanteuse du Bal', 'danseur-canotier': 'un danseur en canotier', 'corps-armoire': 'le corps « armoire », celui de John Pork (tenue à choisir)'}
D = (('ranga-', 'Ranga Boyz, costume '), ('corps-', 'corps du Danseur : '), ('fetard-', 'jeune fêtard : '), ('hiver-', "en tenue d'hiver : "), ('gobelin-', 'gobelin '), ('citoyenne-', 'citoyenne : '), ('citoyen-', 'citoyen : '), ('enfant-', 'enfant '))
for f in F:
    if 'quoi' not in f: n = f['nom']; f['quoi'] = P.get(n) or next((t + n[len(d):].replace('-', ' ') for d, t in D if n.startswith(d)), n.replace('-', ' ').replace('crete', 'crête').replace('rayee', 'rayée'))
F.sort(key=lambda f: (f['categorie'], f['nom']))
json.dump(F, open(bib + '/catalogue.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
T = {'personnages': 'Personnages', 'arriere-service': 'L\'Arrière-Service', 'cuves': 'Cuves de brasserie', 'tuyaux': 'Tuyaux et robinetterie', 'futs': 'Fûts, casiers et manutention', 'facades': 'Façades et toits d\'usine', 'toits': 'Toits et houblonnières', 'quais': 'Quais, cours et terminal', 'interieurs': 'Dedans : caves, ateliers, cuisines', 'mobilier': 'Mobilier', 'eclairage': 'Éclairage', 'acier': 'Passerelles et monte-charge', 'usine': 'Équipement d\'usine', 'animaux': 'Animaux', 'taverne': 'Taverne', 'charcuterie': 'Charcuterie et table', 'decor': 'Éléments de décor', 'batiments': 'Bâtiments', 'monuments': 'Monuments et lettres', 'halle': 'La halle d\'Arpagnon', 'marche': 'Marché', 'grec': 'Le grec au porc', 'maisons': 'Maisons', 'sol': 'Sols', 'eau': 'Canal et lavoir', 'vegetation': 'Végétation', 'rue': 'Rue', 'vehicules': 'Véhicules', 'scene': 'Scène et sono', 'musique': 'Musique', 'objets': 'Objets'}
nb = lambda x: f'{x:,}'.replace(',', ' ').replace('.', ',')
with open(bib + '/catalogue.md', 'w', encoding='utf-8') as o:
    o.write(f'# Catalogue : {len(F)} modèles\n\nFait par `outils/catalogue.py`. Le nom est celui à donner à `charger.poser`.\n')
    for c, t in T.items():
        L = [f for f in F if f['categorie'] == c]
        if L:
            o.write(f'\n## {t} ({len(L)})\n\n| Nom | Quoi | Taille (m) | Triangles | Actions |\n|---|---|---|---|---|\n')
            for f in L: d = f.get('dimensions'); o.write(f"| `{f['nom']}` | {f['quoi']} | {' × '.join(f'{x:.2f}'.replace('.', ',') for x in d) if d else (str(f['hauteur']).replace('.', ',') + ' de haut' if f.get('hauteur') else '')} | {nb(f['triangles'])} | {', '.join(a['nom'] if isinstance(a, dict) else a for a in f['actions'])} |\n")
print(len(F), {c: sum(f['categorie'] == c for f in F) for c in T}, {f['categorie'] for f in F} - set(T), round(sum(f['octets'] for f in F if f.get('source') != 'la-repet') / 1e6), 'Mo')
