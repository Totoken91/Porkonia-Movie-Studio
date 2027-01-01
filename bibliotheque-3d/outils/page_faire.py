"""La page « La loupe Porkonia » : copies légères, points à voir de près et liste.json.   python page_faire.py <dossier des modèles> [noms…]
Ne refait que ce qui a changé. Les copies légères sont aussi celles du dépôt : Blender les lit."""
import json, os, subprocess, sys, glob, math
ICI = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1].rstrip('/'); P = '/tmp/loupe/page/'; B = '/tmp/bibliotheque-3d/'
T = {}      # nom : titre, étiquette courte
for l in '''table-taverne|Table de taverne|Table
tabouret|Tabouret à trois pieds|Tabouret
banc|Banc de taverne|Banc
comptoir|Comptoir de taverne|Comptoir
tireuse|Tireuse à bière|Tireuse
tonneau|Tonneau debout|Tonneau debout
tonneau-en-perce|Tonneau en perce|Tonneau percé
lanterne|Lanterne de fer forgé|Lanterne
bouteille-eau-de-vie|Eau-de-vie|Eau-de-vie
bouteille-ambree|Bouteille de Douzi Ambrée|Ambrée
etagere|Étagère garnie|Étagère
ardoise|Ardoise du jour|Ardoise
horloge-coucou|Horloge à coucou|Coucou
enseigne-taverne|Enseigne du Porc couronné|Enseigne
bougeoir|Bougeoir d'étain|Bougeoir
grill-a-saucisses|Gril à saucisses|Gril
capsule-de-biere|Capsule géante|Capsule
fut-perpetuel|Fût Perpétuel|Fût Perpétuel
petite-table|Petite table pour un|Petite table
comptoir-de-douves|Comptoir de douves|Comptoir de douves
vaisselier|Vaisselier de guingois|Vaisselier
tabouret-rondin|Tabouret en rondin|Rondin
lustre-roue|Lustre en roue de charrette|Lustre
chaise-paillee|Chaise paillée|Chaise
chope-gres|Chope de grès|Chope de grès
chope-gres-pleine|Chope de grès pleine|Pleine
chope-gres-brune|Chope de grès brune|Brune
bougie|Bougie|Bougie
bougies-fondues|Bougies fondues|Bougies
assiette-etain|Assiette d'étain|Assiette
bol-de-soupe|Bol de soupe|Soupe
chaudron-cremaillere|Chaudron à crémaillère|Chaudron
poele-cuivre|Poêle de cuivre|Poêle
tresse-ail|Tresse d'ail|Ail
tresse-oignons|Tresse d'oignons|Oignons
guirlande-houblon|Guirlande de houblon|Houblon
tas-de-bois|Tas de bois|Bois
balai-de-brindilles|Balai de brindilles|Balai
seau-de-zinc|Seau de zinc|Seau
tisonnier-et-pelle|Tisonnier et pelle|Tisonnier
affiche-mille-chopes|Affiche des Mille Chopes|Affiche
cadre-carte|Carte encadrée|Carte
cadre-brassefort|Brassefort encadrée|Brassefort
rideau-dentelle|Rideau de dentelle|Dentelle
toile-araignee|Toile d'araignée|Toile
cartes-et-mise|Partie de cartes|Cartes
jambon|Jambon|Jambon
chapelet-saucisses|Chapelet de saucisses|Saucisses
saucisson|Saucisson|Saucisson
planche-charcuterie|Planche de charcuterie|Planche
choucroute-royale|Choucroute royale|Choucroute
miche|Miche de pain|Miche
fromage|Fromage|Fromage
fenetre|Fenêtre à petits carreaux|Fenêtre
mur-colombage|Mur à colombage|Mur
plancher|Plancher clouté|Plancher
poutre|Poutre|Poutre
aisselier|Aisselier|Aisselier
poteau|Poteau|Poteau
cheminee|Cheminée|Cheminée
mur-moellons|Mur de moellons|Moellons
mur-alcove|Mur à alcôve|Alcôve
dalles-taverne|Dalles usées|Dalles
dalles-biere|Dalles et bière renversée|Bière au sol
plafond-solives|Plafond à solives|Plafond
estrade|Estrade|Estrade
poteau-mille-chopes|Poteau des Mille Chopes|Poteau à chopes
porte-taverne|Porte de taverne|Porte
reverbere-neige|Réverbère sous la neige|Réverbère
lampadaire-douzi|Lampadaire de Douzi City|Lampadaire
candelabre|Candélabre|Candélabre
guerite|Guérite|Guérite
banc-public|Banc public|Banc public
panneau-arpagnon|Panneau d'Arpagnon|Panneau
applique-lanterne|Lanterne murale|Applique
caddie-ecossais|Caddie écossais|Caddie
panier-osier|Panier d'osier|Panier
bonhomme-de-neige|Bonhomme de neige|Bonhomme
mat-drapeau|Mât et drapeau|Drapeau
tribune-officielle|Tribune officielle|Tribune
enseigne-geante|Enseigne géante|Enseigne
enceinte-bal|Enceintes du bal|Enceintes
platines-dj|Platines du DJ|Platines
boule-a-facettes|Boule à facettes|Boule
paves|Pavés|Pavés
trottoir|Trottoir|Trottoir
grille-egout|Grille d'égout|Grille
plaque-egout|Plaque d'égout|Plaque
halle-poteau|Poteau du milieu|Poteau
halle-poteau-rive|Poteau de rive|Rive
halle-poteau-angle|Poteau d'angle|Angle
halle-ferme|Ferme de la halle|Ferme
halle-travee|Travée de la halle|Travée
halle-croupe|Croupe de la halle|Croupe
paves-uses|Vieux pavés|Pavés usés
paves-uses-2|Vieux pavés, autre dalle|Pavés usés 2
paves-caniveau|Vieux pavés, caniveau|Caniveau
bordure-usee|Bordure de trottoir|Bordure
maison-des-commerces|Boulangerie et charcuterie|Commerces
maison-cremerie|Crèmerie|Crèmerie
maison-cafe|Café de la Halle|Café
maison-mercerie|Mercerie|Mercerie
maison-tabac|Tabac|Tabac
maison-volets-bruns|Maison aux volets bruns|Volets bruns
maison-volets-sauge|Maison aux volets sauge|Volets sauge
maison-volets-bleus|Maison aux volets bleus|Volets bleus
maison-longue|Maison longue|Longue
guirlande-ampoules|Guirlande d'ampoules|Guirlande
table-marche|Table du marché|Table
etal-rouge|Étal rouge|Étal rouge
etal-vert|Étal vert|Étal vert
cagette|Cagette vide|Cagette
cagette-tomates|Cagette de tomates|Tomates
cagette-pommes|Cagette de pommes|Pommes
cagette-pommes-de-terre|Cagette de pommes de terre|Patates
cagette-oignons|Cagette d'oignons|Oignons
cagette-carottes|Cagette de carottes|Carottes
cagette-poireaux|Cagette de poireaux|Poireaux
cagette-choux|Cagette de choux|Choux
chariot-boucher|Diable du boucher|Diable
broche-grec|Broche à grec|Broche
grec-au-porc|Grec au porc|Grec
comptoir-grec|Baraque à grec|Baraque
bac-porc-tranche|Bac de porc tranché|Bac
caisse-enregistreuse|Caisse enregistreuse|Caisse
maison-boucherie|La boucherie|Boucherie
maison-boulangerie|La boulangerie|Boulangerie
maison-geraniums|Maison aux géraniums|Géraniums
maison-colombage|Maison à colombage|Colombage
maison-rose|Maison rose|Rose
maison-grise|Maison grise|Grise
depot-douzibuild|Dépôt DouziBuild|Dépôt
canal|Canal|Canal
pont-pierre|Pont de pierre|Pont
garde-corps|Garde-corps du quai|Garde-corps
garde-corps-pont|Garde-corps du pont|Rambarde
borne-boule|Borne à boule|Borne
lavoir|Lavoir|Lavoir
arbre|Arbre|Arbre
lierre|Lierre|Lierre
fourgonnette|Fourgonnette|Fourgonnette
fourgonnette-boucherie|Fourgonnette de la boucherie|Boucherie
tram|Tram de Douzi City|Tram
gras-fond-2|Le Gras-Fond II|Gras-Fond II
porc-couronne|Porc couronné|Porc couronné
statue-du-porc|Statue du Porc|Statue
cube-de-porc|Cube de Porc|Cube
porte-des-pelerins|Porte des pèlerins|Porte
lettres-porkonia|Lettres PORKONIA|PORKONIA
lettres-douzi-city|Lettres DOUZI CITY|DOUZI CITY
arc-toujours-plus|Arc Toujours Plus|Arc
bal-des-neiges|Bal des Neiges|Bal
ministere-du-porc|Ministère du Porc|Ministère
senat-des-taverniers|Sénat des Taverniers|Sénat
halles|Les Halles|Halles
cuve-garde-geante|Cuve de garde géante|Cuve géante
cuve-moyenne|Cuve inox à dôme|Cuve à dôme
cuve-trapue|Énorme cuve rouillée|Cuve trapue
cuve-fermentation|Cuve de fermentation|Fermentation
cuve-a-chapeau|Cuve à chapeau|Cuve à chapeau
chaudiere-cuivre|Chaudière de brassage en cuivre|Chaudière
cuve-couchee|Cuve de garde couchée|Cuve couchée
foudre-debout|Cuve de bois en fermentation|Cuve de bois
citerne-sur-pieds|Citerne rouillée sur pylône|Citerne
tremie-houblon|Trémie à houblon|Trémie
tuyau-calorifuge-court|Tuyau calorifugé, 1 m|Calorifugé 1 m
tuyau-calorifuge-long|Tuyau calorifugé, 3 m|Calorifugé 3 m
tuyau-calorifuge-coude|Tuyau calorifugé, coude|Calorifugé coude
tuyau-calorifuge-te|Tuyau calorifugé, té|Calorifugé té
tuyau-inox-court|Tuyau inox, 1 m|Inox 1 m
tuyau-inox-long|Tuyau inox, 3 m|Inox 3 m
tuyau-inox-coude|Tuyau inox, coude|Inox coude
tuyau-inox-te|Tuyau inox, té|Inox té
tuyau-laiton-court|Tuyau de laiton, 1 m|Laiton 1 m
tuyau-laiton-long|Tuyau de laiton, 3 m|Laiton 3 m
tuyau-laiton-coude|Tuyau de laiton, coude|Laiton coude
tuyau-laiton-te|Tuyau de laiton, té|Laiton té
tuyau-rouille-court|Conduite rouillée, 1 m|Rouillée 1 m
tuyau-rouille-long|Conduite rouillée, 3 m|Rouillée 3 m
tuyau-rouille-coude|Conduite rouillée, coude|Rouillée coude
tuyau-rouille-te|Conduite rouillée, té|Rouillée té
vanne-a-volant|Grosse vanne à volant|Vanne à volant
vanne-papillon|Vanne papillon|Papillon
robinet-laiton|Robinet de brassin|Robinet
manometre|Manomètre de brasserie|Manomètre
tuyau-souple|Tuyau de caoutchouc enroulé|Tuyau souple
support-tuyaux|Console à tuyaux|Console
nappe-de-tuyaux|Pont de tuyaux|Pont de tuyaux
pompe-a-biere|Pompe à bière|Pompe
collecteur-robinets|Rampe de six robinets|Rampe
fut-inox|Fût Douzi Ambrée, 50 litres|Fût 50 l
fut-inox-petit|Petit fût, 20 litres|Fût 20 l
fut-perce|Fût en perce|Fût en perce
caisse-rouge|Casier rouge|Casier rouge
caisse-bleue|Casier bleu|Casier bleu
caisse-jaune-vide|Casier jaune, vide|Casier jaune
palette|Palette fatiguée|Palette
palette-de-futs|Palette de dix fûts|Palette de fûts
pile-de-caisses|Pile de casiers|Pile de casiers
diable-a-futs|Diable de brasseur|Diable
bac-de-ramassage|Grand bac de porc|Grand bac
passerelle|Passerelle, 2 m|Passerelle
passerelle-angle|Passerelle, angle|Angle
passerelle-ronde|Passerelle circulaire|Passerelle ronde
escalier-metal|Escalier d'usine|Escalier
echelle-crinoline|Échelle à crinoline|Échelle
charpente|Travée de charpente d'acier|Charpente
monte-charge-rails|Monte-charge, rails|Rails
monte-charge-cabine|Monte-charge, cabine|Cabine
monte-charge-treuil|Monte-charge, treuil|Treuil
cheminee-usine|Cheminée d'usine, 14 m|Cheminée
lampe-sodium|Lampe au sodium|Lampe
hublot-etanche|Hublot étanche|Hublot
tube-fluorescent|Réglette fluorescente|Néon
extracteur-toit|Extracteur de toiture|Extracteur
armoire-electrique|Armoire électrique|Armoire
porc-suspendu|Porc suspendu|Porc
rail-de-porcs|Rail de cinq porcs|Rail de porcs
facade-pleine|Façade de béton, pleine|Pleine
facade-pleine-2|Façade de béton, descente d'eau|Descente d'eau
facade-fenetre|Façade, fenêtre éteinte|Fenêtre
facade-fenetre-allumee|Façade, fenêtre allumée|Fenêtre allumée
facade-deux-fenetres|Façade, deux fenêtres|Deux fenêtres
facade-verriere|Façade, longue verrière|Verrière
facade-loggia|Façade ouverte sur un séchoir|Séchoir
facade-porte|Façade, porte du quai|Porte du quai
corniche-beton|Couronnement de façade|Couronnement
bandeau-beton|Bandeau de plancher|Bandeau
toit-plat|Terrasse d'usine|Terrasse
galerie-vitree|Galerie vitrée allumée|Galerie vitrée
auvent-tole|Auvent de tôle|Auvent
galerie-inclinee|Convoyeur couvert|Convoyeur
toit-de-tole|Pan de toit en tôle|Toit de tôle
parapet-lichens|Parapet couvert de lichens|Parapet
eglise-village|Église de village|Église
enduit-plein|Mur crème, plein|Mur crème
enduit-descente|Mur crème, descente de zinc|Descente
enduit-fenetre-bleue|Mur crème, fenêtre bleue|Fenêtre bleue
enduit-fenetre|Mur crème, fenêtre d'atelier|Fenêtre cassée
enduit-baie|Mur crème, baie noire|Baie noire
toit-croupe-tole|Toit à quatre pans|Quatre pans
chene|Chêne|Chêne
tilleul-rond|Tilleul|Tilleul
arbre-roux|Arbre d'octobre|Octobre
peuplier|Peuplier|Peuplier
sapin|Sapin|Sapin
haie|Haie champêtre|Haie
buisson|Buisson|Buisson
maison-tuiles-blanche|Maison de bourg blanche|Bourg blanche
maison-tuiles-bleue|Maison de bourg aux volets bleus|Bourg bleue
fermette|Fermette|Fermette
maison-basse|Petite maison basse|Maison basse
grange|Grange|Grange
eglise-bourg|Église de bourg|Église de bourg
muret-moellons|Muret de moellons|Muret
cloture-pre|Clôture de pré|Clôture
poteau-electrique|Poteau électrique|Poteau
balle-de-foin|Balle de foin|Foin'''.split('\n'): a, b, c = l.split('|'); T[a] = (b, c)
PLACE = {n for n in T if n.startswith(('halle-', 'paves-', 'bordure'))} | {'maison-des-commerces', 'maison-cremerie', 'maison-cafe', 'maison-mercerie', 'maison-tabac', 'maison-volets-bruns', 'maison-volets-sauge', 'maison-volets-bleus', 'maison-longue'}      # la place, deuxième dessin
CAMPAGNE = {'chene', 'tilleul-rond', 'arbre-roux', 'peuplier', 'sapin', 'haie', 'buisson', 'maison-tuiles-blanche', 'maison-tuiles-bleue', 'fermette', 'maison-basse', 'grange', 'eglise-bourg', 'muret-moellons', 'cloture-pre', 'poteau-electrique', 'balle-de-foin'}      # le bourg et les champs autour de Couennefort
GROUPES = (('Taverne', ('taverne',)), ('Murs et sols', ('decor',)), ('Charcuterie', ('charcuterie',)), ('Marché', ('marche', 'grec', 'halle')), ('Village', ('maisons', 'eau', 'sol', 'vegetation')), ('Rue', ('rue', 'scene')), ('Véhicules', ('vehicules',)), ('Monuments', ('monuments', 'batiments')), ('Cuves', ('cuves',)), ('Tuyaux', ('tuyaux',)), ('Fûts et casiers', ('futs',)), ('Façades', ('facades',)), ('Acier', ('acier',)), ('Usine', ('usine',)))
NOMMES = {'tonneau-en-perce': [('Marque au pochoir', 0, -.42, .42, .42, 0, 4), ('Robinet', 0, -.47, .17, .26, 30, 12), ('Cercle rouillé', -.02, -.26, .64, .26, 15, 42)], 'lanterne': [('Bougie', 0, 0, .15, .17, 0, 12), ('Fer martelé', .03, -.05, .25, .11, 25, 28)],
    'grec-au-porc': [('Garniture', .01, .005, .155, .24, 14, 46), ('Pain grillé', 0, -.035, .115, .15, 6, 16), ('Papier', .03, -.05, .04, .13, -25, 14)], 'cagette-tomates': [('Une tomate', .05, -.03, .19, .17, 20, 34), ('Agrafes', .21, -.17, .07, .15, 20, 8)], 'tabouret': [('Assise', .03, -.04, .345, .17, 20, 38), ('Pied tourné', -.025, -.10, .14, .24, 15, 6)]}
def points(glb):
    """Quatre endroits où il y a le plus à voir : le relief et la profondeur y changent le plus, et ils sont loin les uns des autres."""
    import bpy, numpy as np, studio as S; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); o, _ = S.charger(glb); S.nettoyer(o); a, b = S.boite(o); c = (a + b) / 2; t = (b - a).length; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); g = np.random.default_rng(5); pres = max(.09, min(.20 * t, 1.6), .055 * t); C = []
    for _ in range(260):
        la, el = g.uniform(-.75, .75), g.uniform(.03, .7); d = Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el))); r = c + Vector([g.uniform(-.48, .48) * (b - a)[j] for j in range(3)]); ok, p, n, *_ = sc.ray_cast(dg, r + d * t * 2, -d)
        if not ok or n.dot(d) < .3: continue
        x = Vector((d.y, -d.x, 0)).normalized(); y = d.cross(x); N, Z, vide = [], [], 0
        for i in range(-3, 4):
            for j in range(-2, 3):
                ok, q, m, *_ = sc.ray_cast(dg, p + d * pres, (x * i * .09 + y * j * .09 - d).normalized())
                if ok: N.append(m[:]); Z.append(max(-1, min(1, (q - p).dot(d) / pres)))
                else: vide += 1
        if vide > 14 or max(Z) > .55: continue
        C.append((float(np.std(N, 0).sum() + 1.2 * np.std(Z)) - vide * .02, p.copy(), la, el))
    C.sort(key=lambda v: -v[0]); R = []
    for s, p, la, el in C:
        if all((p - q[0]).length > t * .16 for q in R): R.append((p, la, el))
        if len(R) == 4: break
    return [dict(p=[round(v, 4) for v in p], d=round(pres * 1.25, 4), l=round(math.degrees(la)), h=round(math.degrees(el))) for p, la, el in R]
def leger(a, b, tc, tr):
    if os.path.exists(b) and os.path.getmtime(b) >= os.path.getmtime(a): return
    if os.path.getsize(a) > 45e6: q = '/tmp/' + os.path.basename(a); subprocess.run(['node', ICI + '/simplifier.mjs', a, q, '.5', '.0002'], check=True, stdout=subprocess.DEVNULL); a = q      # les bâtiments
    subprocess.run(['node', ICI + '/alleger.mjs', a, b, tc, tr], check=True, stdout=subprocess.DEVNULL)
def compact(o, n):
    """La page n'accepte pas plus de 256 Mo en tout ni 32 Mo par fichier : ses copies sont serrées (meshopt, que Blender ne lit pas), sans rien perdre à l'image."""
    c = P + f'compact/{n}.glb'
    if not os.path.exists(c) or os.path.getmtime(c) < os.path.getmtime(o): subprocess.run(['node', ICI + '/meshopt.mjs', o, c, '15', '10'], check=True, stdout=subprocess.DEVNULL)
    return os.path.getsize(c)
os.makedirs(P + 'compact', exist_ok=True); os.makedirs(P + 'points', exist_ok=True); L = []; seuls = sys.argv[2:]; GR = {c: g for g, k in GROUPES for c in k}; ordre = list(T)
for j in glob.glob(D + '/fiches/*.json'):
    f = json.load(open(j)); n = f['nom']; s = f'{D}/{f["fichier"]}'
    if n not in T or not os.path.exists(s) or (seuls and n not in seuls and not os.path.exists(P + f'modeles/{n}.glb')): continue
    o = P + f'modeles/{n}.glb'; leger(s, o, '4096', '2048'); e = dict(nom=n, titre=T[n][0], court=T[n][1], groupe='Place' if n in PLACE else 'Campagne' if n in CAMPAGNE else GR[f['categorie']], quoi=f['quoi'], tri=f['triangles'], taille=f['dimensions'], poids=compact(o, n))
    if n in NOMMES: e['points'] = [dict(t=t, p=[x, y, z], d=d, l=l, h=h) for t, x, y, z, d, l, h in NOMMES[n]]
    else:
        q = P + f'points/{n}.json'
        if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(s): json.dump(points(s), open(q, 'w'))
        e['points'] = json.load(open(q))
    if os.path.exists(P + f'avant/{n}.glb'): e['poidsAvant'] = os.path.getsize(P + f'avant/{n}.glb')
    L.append(e)
L.sort(key=lambda e: ordre.index(e['nom']))
# neuf pages, qui se renvoient l'une à l'autre
PAGES = {'objets': ('Murs et sols', 'Charcuterie', 'Rue'), 'taverne': ('Taverne',), 'place': ('Place',), 'arpagnon': ('Marché',), 'village': ('Village',), 'brasserie': ('Cuves', 'Tuyaux', 'Fûts et casiers'), 'usine': ('Façades', 'Acier', 'Usine'), 'monuments': ('Véhicules', 'Monuments'), 'campagne': ('Campagne',)}; adr = json.load(open(P + 'adresses.json')) if os.path.exists(P + 'adresses.json') else {}
for k, G in PAGES.items():
    l = [e for e in L if e['groupe'] in G]; q = f'{P}../page-{k}/'; os.makedirs(q, exist_ok=True); json.dump(l, open(q + 'liste.json', 'w'), ensure_ascii=False)
    json.dump([dict(groupe=g, url=adr.get(x, '')) for x in PAGES if x != k for g in PAGES[x]], open(q + 'ailleurs.json', 'w'), ensure_ascii=False)
    h = open(P + 'index.html').read(); open(q + 'index.html', 'w').write(h if k == 'objets' else h.replace('<title>La loupe Porkonia</title>', '<title>La loupe Porkonia, ' + {'place': 'place d’Arpagnon', 'arpagnon': 'marché d’Arpagnon', 'village': 'village d’Arpagnon', 'usine': 'Couennefort', 'campagne': 'bourg et campagne', 'brasserie': 'brasserie'}.get(k, k) + '</title>'))
    for d, c in (('modeles', 'compact'), ('vues', 'vues'), ('details', 'details'), ('avant', 'avant')):
        if not os.path.lexists(q + d): os.symlink(P + c, q + d)
    print(k, len(l), 'pièces', sum(e['poids'] for e in l) // 10 ** 6, 'Mo')
json.dump(L, open(P + 'liste.json', 'w'), ensure_ascii=False); print(len(L), 'pièces ; manquent', len(T) - len(L))
