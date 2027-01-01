"""Ajoute les pièces de Couennefort entière à la page : copies serrées, vignettes, points à voir, entrées de liste.json.   python ajout_couennefort.py serrer|points|liste [k/n]
Les modèles vont dans page-unique/modeles/ : ils voyagent avec la version de la page (256 Mo), la réserve d'1 Go étant presque pleine."""
import json, os, sys, glob, subprocess
B = '/tmp/bibliotheque-3d/'; Q = '/tmp/loupe/page-unique/'; X = '/tmp/loupe/ajout/'; NM = os.environ.get('NM', '/tmp/n/')
T = '''Toits
toit-tuiles-pan|Pan de toit en tuiles|Pan de tuiles
faitage-de-tuiles|Faîtage de tuiles|Faîtage
pignon-de-toit|Pignon de toit|Pignon
toit-zinc-pan|Pan de toit en zinc|Pan de zinc
cabanon-de-toit|Cabanon de toit|Cabanon
edicule-escalier|Sortie d’escalier sur le toit|Sortie de toit
verriere-de-toit|Verrière de toit|Verrière
serre-de-toit|Serre de toit|Serre
bac-houblon|Bac à houblon|Bac houblon
houblonniere-rang|Rang de houblon|Houblonnière
souche-de-cheminees|Souche de cheminées|Cheminées
extracteur-turbine|Extracteur à turbine|Extracteur
antenne-rateau|Antenne râteau|Antenne
table-de-toit|Table de toit|Table de toit
barbecue-fut|Barbecue dans un fût|Barbecue
Façades
crepi-plein|Mur de crépi|Crépi
crepi-brique|Crépi tombé sur la brique|Crépi, brique
crepi-descente|Crépi et sa descente d’eau|Crépi, descente
crepi-fenetre|Crépi, une fenêtre|Crépi, fenêtre
crepi-fenetre-allumee|Crépi, fenêtre allumée|Fenêtre allumée
crepi-fenetre-habitee|Crépi, fenêtre habitée|Fenêtre habitée
crepi-deux-fenetres|Crépi, deux fenêtres|Deux fenêtres
crepi-petite-fenetre|Crépi, petite fenêtre|Petite fenêtre
crepi-porte-palier|Crépi, porte de palier|Porte de palier
crepi-deux-portes|Crépi, deux portes|Deux portes
crepi-boucherie|Boucherie en rez-de-chaussée|Boucherie
brique-pleine|Mur de brique|Brique
brique-fenetre|Brique, une fenêtre|Brique, fenêtre
brique-arche-vitree|Brique, arche vitrée|Arche vitrée
brique-porche|Porche de brique|Porche
brique-quai-ouvert|Brique, quai ouvert|Quai ouvert
hangar-terminal|Bardage du terminal|Bardage
hangar-porte|Porte du terminal|Porte terminal
Acier
coursive|Coursive|Coursive
coursive-habitee|Coursive habitée|Coursive habitée
coursive-bout|Bout de coursive|Bout de coursive
balcon|Balcon|Balcon
escalier-facade|Escalier de façade|Escalier
passerelle-grillagee|Passerelle grillagée|Passerelle
gaine-monte-charge|Gaine de monte-charge|Gaine
grille-monte-charge|Grille de monte-charge|Grille
boitier-appel|Boîtier d’appel|Boîtier
Rue
corde-a-linge|Corde à linge|Linge
corde-a-linge-2|Corde à linge, la grande lessive|Lessive
cables-tendus|Câbles tendus|Câbles
Tuyaux
faisceau-de-tuyaux|Faisceau de tuyaux|Faisceau
noeud-de-conduites|Nœud de conduites|Nœud
grande-conduite|Grande conduite à bière|Conduite
grande-conduite-coude|Coude de grande conduite|Coude
portique-conduite|Portique de conduite|Portique
Cuves
cuve-terminal|Cuve du terminal|Cuve terminal
cuve-ibc|Cuve en cage|Cuve en cage
Quais
quai-beton|Quai de béton|Quai
quai-escalier|Escalier de quai|Escalier
garde-corps-jaune|Garde-corps jaune|Garde-corps
bollard-jaune|Borne jaune|Borne
auvent-de-quai|Auvent de quai|Auvent
transpalette|Transpalette|Transpalette
mur-de-soutenement|Mur de soutènement|Soutènement
sol-de-quai|Sol de cour|Sol de cour
Véhicules
camion-brasseur|Camion de brasseur|Camion
camion-citerne|Camion-citerne à bière|Citerne
Usine
voute-brique|Voûte de brique|Voûte
sol-de-cave|Sol de cave|Sol de cave
porte-frigo|Porte de chambre froide|Porte frigo
evaporateur|Évaporateur de chambre froide|Évaporateur
couloir-tiede|La Traversée tiède|Couloir
passe-plat-mure|Passe-plat muré|Passe-plat
etabli-etau|Établi et son étau|Établi
moteur-electrique|Moteur électrique|Moteur
etagere-pieces|Étagère de pièces détachées|Pièces
panneau-outils|Panneau à outils|Outils
Charcuterie
rayonnage-viande|Rayonnage de viande|Rayonnage
pile-de-bacs|Pile de bacs de viande|Bacs
chariot-plateaux|Chariot à plateaux|Chariot
rail-de-jambons|Rail de jambons|Jambons
Fûts et casiers
rack-a-futs|Râtelier à fûts|Râtelier
Logement
rampe-bleue|Volée d’escalier à rampe bleue|Rampe bleue
evier-cuisine|Évier de cuisine|Évier
gaziniere|Gazinière|Gazinière
radiateur-fonte|Radiateur en fonte|Radiateur
table-formica|Table en formica|Table
chaise-formica|Chaise en formica|Chaise
suspension-emaillee|Suspension émaillée|Suspension
etagere-vaisselle|Étagère à vaisselle|Vaisselle
sol-carrele|Sol carrelé|Carrelage
plafond-de-logement|Plafond de logement|Plafond
Taverne
zinc-de-comptoir|Comptoir de zinc|Comptoir'''
L, g = [], ''
for l in T.split('\n'):
    if '|' in l: n, t, c = l.split('|'); L.append(dict(nom=n, titre=t, court=c, groupe=g))
    else: g = l
ORDRE = ['Scènes', 'Arrière-Service', 'Taverne', 'Charcuterie', 'Marché', 'Place', 'Village', 'Campagne', 'Rue', 'Façades', 'Toits', 'Acier', 'Quais', 'Logement', 'Murs et sols', 'Cuves', 'Tuyaux', 'Fûts et casiers', 'Usine', 'Monuments', 'Véhicules', 'Musique', 'Objets', 'Animaux']
DESSOUS = {'plafond-de-logement', 'evaporateur', 'suspension-emaillee', 'voute-brique'}; DEDANS = {'voute-brique', 'couloir-tiede'}
if __name__ == '__main__':
    k, n_ = map(int, (sys.argv[2:] or ['0/1'])[0].split('/')); os.makedirs(X, exist_ok=True); os.makedirs(Q + 'modeles', exist_ok=True); F = {f['nom']: f for f in (json.load(open(p)) for p in glob.glob(B + 'fiches/*.json'))}; M = [e for e in L if e['nom'] in F and (sys.argv[1] != 'liste' or os.path.exists(f"{Q}modeles/{e['nom']}.glb") and os.path.exists(f"{X}{e['nom']}.json"))]
    for e in M[k::n_]:
        n = e['nom']; a, b = B + F[n]['fichier'], f'{Q}modeles/{n}.glb'
        if sys.argv[1] == 'serrer' and (not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(a)): subprocess.run(['node', NM + 'serrer.mjs', a, b + '.tmp.glb', '15', '10', '14', '12'], check=True, stdout=subprocess.DEVNULL); os.replace(b + '.tmp.glb', b)
        if sys.argv[1] == 'points' and (not os.path.exists(f'{X}{n}.json') or os.path.getmtime(f'{X}{n}.json') < os.path.getmtime(a)): from ajout_arriere import points; json.dump(points(a, n in DESSOUS), open(f'{X}{n}.json', 'w'))
    if sys.argv[1] == 'liste':
        V = json.load(open(Q + 'vues.json')); R = [e for e in json.load(open(Q + 'liste.json')) if e['nom'] not in {x['nom'] for x in L}]; import base64
        for e in M:
            n, f = e['nom'], F[e['nom']]; e.update(quoi=f['quoi'], tri=f['triangles'], taille=f['dimensions'], points=json.load(open(f'{X}{n}.json')), poids=os.path.getsize(f'{Q}modeles/{n}.glb'), u=f'modeles/{n}.glb'); R.append(e)
            if n in DESSOUS - DEDANS: e['vue'] = [28, -38]
            if n == 'couloir-tiede': e['vue'] = [72, 4]
            if os.path.exists(f'{X}{n}.jpg'): V[n] = 'data:image/jpeg;base64,' + base64.b64encode(open(f'{X}{n}.jpg', 'rb').read()).decode()
        R.sort(key=lambda e: ORDRE.index(e['groupe'])); open(Q + 'liste.json', 'w').write('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False) for e in R) + '\n]'); json.dump(V, open(Q + 'vues.json', 'w')); print(len(M), 'pièces sur', len(L), ';', len(R), 'entrées', round(sum(e['poids'] for e in M) / 1e6), 'Mo')
