"""La ville-ruche de Couennefort : hangars de brique, logements de crépi écaillé, coursives, escaliers, toits habités, quais et terminal de la Douzi Ambrée.
Façades : mêmes modules que couennefort.py (4 m sur 3,5 m, face vers -y, bas à z = 0). Coursives et escaliers : le dos au mur, à y = 0 ; le plancher à z = 0. Toits : 4 m sur 4 m, centrés, posés à z = 0.
La brique et le crépi se raccordent d'un module à l'autre : le dessin suit la position vraie, pas la pièce."""
import math, os, numpy as np, bpy
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import atelier as A, loupe as Q, blend as L, bourg as B, brasserie as C, couennefort as K, campagne as V
from arpagnon import N, TAU, une
from brasserie import volant, laiton_, au, attr, semer, boulons, rond, reunir, boite, cercle, bague, conduite, cintre, plaque, profile, caillebotis, garde, ondulee, inox, acier, galva, piece, noir, rouille_, noirci, gris, rouge, cuivre, _a, _ouvrir
from couennefort import mur, appui, fenetre, interieur, carreau_jauni, vitre_noire, lueur, beton, betonb
PI = math.pi; LISTE = {}; F_ = Q.famille; LM, HM = 4.0, 3.5
Q.BOIS2.setdefault('brut', ((.060, .046, .034), (.165, .130, .095), (.270, .225, .170)))      # planches grisées par la pluie
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d

# ---------------------------------------------------------------- les matières
def _briques(m, c=(.265, .098, .060), c2=(.135, .050, .036), jo=(.235, .205, .160)):
    """Le dessin des briques, dans la position vraie : couleur, hauteur, et 1 dans les joints."""
    p = m.n('ShaderNodeNewGeometry').outputs['Position']; s = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs; u = m.n('ShaderNodeCombineXYZ', {0: m.math('ADD', s[0], s[1]), 1: s[2], 2: 0.0}).outputs[0]; dv = m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 9.0, 'Detail': 3.0}).outputs[1]; u = m.n('ShaderNodeVectorMath', {0: u, 1: m.n('ShaderNodeVectorMath', {0: dv, 'Scale': .010}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
    t = m.n('ShaderNodeTexBrick', {'Vector': u, 'Color1': c, 'Color2': c2, 'Mortar': jo, 'Scale': 1.0, 'Mortar Size': .0065, 'Mortar Smooth': .35, 'Bias': -.1, 'Brick Width': 4 / 18, 'Row Height': 3.5 / 50}); f = m.bruit(p, 70, 5, .7); z = m.bruit(p, 3.2, 6, .66); col = m.mix(m.math('MULTIPLY', m.seuil(z, .44, .70), .72), t.outputs[0], (.085, .050, .038)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .54, .70), .42), col, (.36, .25, .175)); return col, m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', 1.0, t.outputs[1]), 1.0), m.math('MULTIPLY', f, .35)), t.outputs[1]
def _coule(m, col, sale, pied=True):
    """Ce que la pluie et les voisins laissent sur un mur : coulures sous les appuis, suie, pied mouillé."""
    p = m.n('ShaderNodeNewGeometry').outputs['Position']; mp = lambda e: m.n('ShaderNodeVectorMath', {0: p, 1: e}, operation='MULTIPLY').outputs[0]; k = m.math('ADD', m.math('MULTIPLY', m.bruit(mp((5, 5, .30)), 1, 7, .7), .62), m.math('MULTIPLY', m.bruit(mp((30, 30, .8)), 1, 4, .66), .38)); d = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', _a(m, 'coule'), .34, k), .54, .80), sale); col = m.mix(m.math('MULTIPLY', d, .72), col, (.075, .066, .052)); col = m.mix(m.math('MULTIPLY', m.seuil(m.math('MULTIPLY', _a(m, 'rouil'), m.seuil(k, .36, .62)), .10, .62), .85), col, (.20, .085, .034)); return m.mix(m.math('MULTIPLY', m.creux(.05), .6), col, (.045, .038, .030)), d
@une
def brique(sale=.8):
    m = N('brique_ruche'); col, h, jo = _briques(m); col, d = _coule(m, col, sale); return F_(m.fin(col, .88, 0, m.relief(h, .007, .9)), 'pierre', 1.1)
@une
def crepi(nu=.30, c=(.56, .485, .365), nom='crepi_ruche'):
    """Crépi de logement, tombé par plaques : dessous, la brique. nu : la part de mur à nu (attribut « nu » en plus, par endroits)."""
    m = N(nom); p0 = m.n('ShaderNodeNewGeometry').outputs['Position']; p = m.n('ShaderNodeVectorMath', {0: p0, 1: tuple(DECALE)}, operation='ADD').outputs[0]; b, hb, _ = _briques(m, (.30, .112, .070), (.175, .064, .044)); z = m.bruit(p, .9, 9, .68); z2 = m.bruit(p, 4.5, 7, .68); f = m.bruit(p, 90, 6, .7); s = m.math('ADD', z, m.math('MULTIPLY', _a(m, 'nu'), .24)); t = .74 - .34 * nu; s = m.math('SUBTRACT', s, m.math('MULTIPLY', _a(m, 'bord'), .30)); q = m.seuil(s, t, t + .008); gris_ = m.math('MULTIPLY', m.seuil(s, t - .030, t - .012), m.math('SUBTRACT', 1.0, q))
    col = m.mix(m.seuil(z2, .30, .70), c, tuple(x * y for x, y in zip(c, (.78, .75, .70)))); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(p, 1.7, 6, .6), .50, .64), .5), col, tuple(x * .62 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .55, .72), .25), col, tuple(x * .5 for x in c)); col = m.mix(gris_, col, (.33, .305, .26)); col = m.mix(q, col, b); col, d = _coule(m, col, .85)
    pv = m.n('ShaderNodeVectorMath', {0: p, 1: m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 2.4, 'Detail': 8.0, 'Roughness': .66}).outputs[1], 'Scale': .95}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]; v = m.n('ShaderNodeTexVoronoi', {'Vector': pv, 'Scale': .55}, feature='DISTANCE_TO_EDGE').outputs['Distance']; fi = m.math('MULTIPLY', m.seuil(v, .0035, .0006), m.seuil(z, .47, .55)); col = m.mix(m.math('MULTIPLY', fi, .7), col, (.05, .042, .034)); h = m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', 1.0, q), m.math('MULTIPLY_ADD', f, .30, 2.1)), m.math('MULTIPLY', q, hb)); return F_(m.fin(col, .90, 0, m.relief(m.math('SUBTRACT', h, fi), .0075, .9)), 'pierre', 1.1)
def pierre_ap(): return Q.matiere('pierre_appui', (.42, .385, .31), (.25, .225, .18), .86, 'pierre', 40, .0016)
def menuiserie(c=(.34, .30, .235)): return B.peint(c, 1.0)
def brun(): return B.peint((.135, .045, .026), .9)
def rideau(): return Q.matiere('rideau', (.72, .66, .54), (.55, .48, .37), .9, 'tissu', 60, .0006)
def logis(g=0, f=2.3, nuit=False):
    """Une pièce habitée vue du dehors, floue et chaude : mur, lampe, étagère, casseroles, rideaux."""
    nom = f'logis_{g}'
    if nom in A._M: return A._M[nom]
    r = np.random.default_rng(g + 90); W, H = 640, 896; a, b = np.array((250, 190, 104)), np.array((176, 104, 44)); y = np.linspace(0, 1, H)[:, None, None]; im = Image.fromarray(np.broadcast_to(a * (1 - y) + b * y, (H, W, 3)).astype(np.uint8).copy()); d = ImageDraw.Draw(im); n = lambda q, t=b: tuple(int(v * q) for v in t); z = int(r.integers(330, 470))
    d.rectangle((0, H * .62, W, H), fill=n(.62)); d.rectangle((40, z, W - 40, z + 14), fill=n(.35)); x = 60
    while x < W - 110: w = int(r.integers(26, 74)); h = int(r.integers(30, 96)); d.rounded_rectangle((x, z - h, x + w, z), 8, fill=n(r.uniform(.3, 1.2), (190, 120, 70))); x += w + int(r.integers(6, 36))
    for _ in range(3): x = int(r.integers(80, W - 80)); q = int(r.integers(22, 40)); d.line((x, z + 14, x, z + 60), fill=n(.3), width=5); d.ellipse((x - q, z + 56, x + q, z + 56 + 2 * q), fill=n(r.uniform(.25, .5)))
    if g % 2: d.ellipse((180, 560, 290, 690), fill=n(.28)); d.rounded_rectangle((130, 665, 345, H), 60, fill=n(.24))      # quelqu'un
    d.rectangle((0, H * .78, W, H * .80), fill=n(.3)); im = im.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(im); x = int(r.integers(240, 420)); d.line((x, 0, x, 120), fill=(90, 50, 24), width=4); d.polygon([(x - 62, 178), (x + 62, 178), (x + 22, 120), (x - 22, 120)], fill=(236, 196, 120)); d.ellipse((x - 30, 160, x + 30, 206), fill=(255, 250, 224)); im = im.filter(ImageFilter.GaussianBlur(3)); p = os.path.join(L.TMP, nom + '.png'); im.save(p)
    m = L.matiere(nom, (0, 0, 0), .6, emi=(1, 1, 1), force=f); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'; m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); m['vif'] = 1; A._M[nom] = m; return m
def feuilles_houblon(): return B.feuille((.135, .215, .040), (.050, .105, .018))
def cones_houblon(): return Q.matiere('houblon', (.215, .275, .062), (.105, .145, .026), .75, 'plante', 200, .0007)

# ---------------------------------------------------------------- croisées, portes, percements
def croisee(a, b, c, d, lum=None, mat=None, y=.13, pans=3, rid=True, ouvert=0.0):
    """Une fenêtre de logement à deux vantaux ; lum : numéro de la pièce éclairée derrière."""
    f = mat or menuiserie(); w, h = b - a, d - c; e = .055
    for x in (a + e / 2, b - e / 2): A.planche('dormant', (h, .07, e), f, (x, y, (c + d) / 2), (0, PI / 2, 0), ar=.004)
    for z in (c + e / 2, d - e / 2): A.planche('dormant', (w, .07, e), f, ((a + b) / 2, y, z), ar=.004)
    m = (a + b) / 2; lo = (w - 2 * e) / 2
    for s in (-1, 1):
        with au((m + s * lo, y - .012, 0), (0, 0, s * ouvert)):
            X0, X1 = sorted((0, -s * lo))
            for x in (X0 + .022, X1 - .022): A.planche('vantail', (h - 2 * e, .045, .044), f, (x, 0, (c + d) / 2), (0, PI / 2, 0), ar=.003)
            for i in range(pans + 1): z = c + e + .022 + (h - 2 * e - .044) * i / pans; A.planche('petit-bois', (lo, .040, .044 if i in (0, pans) else .024), f, ((X0 + X1) / 2, 0, z), ar=.003)
            A.maille('carreaux', [(X0 + .02, .004, c + e), (X1 - .02, .004, c + e), (X1 - .02, .004, d - e), (X0 + .02, .004, d - e)], [(0, 1, 2, 3)], carreau_jauni() if lum is not None else vitre_noire(), angle=1)
    A.planche('battement', (h - 2 * e, .03, .035), f, (m, y - .040, (c + d) / 2), (0, PI / 2, 0), ar=.004); A.tube('cremone', [(m, y - .060, c + .16), (m, y - .060, d - .16)], .006, piece(), 8)
    if lum is not None: o = A.maille('logis', [(a - .05, y + .14, c - .05), (b + .05, y + .14, c - .05), (b + .05, y + .14, d + .05), (a - .05, y + .14, d + .05)], [(0, 1, 2, 3)], logis(lum)); o.data.uv_layers.new(name='image').data.foreach_set('uv', np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]).ravel())
    if rid:
        for s in (-1, 1):
            x0, x1 = (a + .05, a + .05 + w * .24) if s < 0 else (b - .05 - w * .24, b - .05); u = np.linspace(0, 1, 30); z = np.linspace(c + .06, d - .05, 12); U, Z = np.meshgrid(u, z); t = (Z - c) / h; X = (x0 if s < 0 else x1) - s * (x1 - x0) * U * (1 - .35 * np.exp(-((t - .35) / .2) ** 2)); A.maille('voilage', np.stack([X.ravel(), (y + .065 + .018 * np.sin(U * 26)).ravel(), Z.ravel()], 1), [(j * 30 + i, j * 30 + i + 1, (j + 1) * 30 + i + 1, (j + 1) * 30 + i) for j in range(11) for i in range(29)], rideau(), angle=80)
def porte(x, w=.90, h=2.12, y=.10, mat=None, n=None):
    """Une porte de palier à panneaux, avec son cadre, sa poignée et son seuil."""
    f = mat or brun(); b = menuiserie((.235, .15, .09))
    for s in (-1, 1): A.planche('montant', (h + .06, .11, .07), b, (x + s * (w / 2 + .035), y - .02, h / 2 + .03), (0, PI / 2, 0), ar=.004)
    A.planche('linteau', (w + .14, .11, .07), b, (x, y - .02, h + .035), ar=.004); A.planche('porte', (h, .045, w), f, (x, y, h / 2), (0, PI / 2, 0), ar=.003); [(A.planche('panneau', (q, .016, w - .26), f, (x, y - .026, z), (0, PI / 2, 0), ar=.007), A.planche('plat', (q - .12, .012, w - .38), f, (x, y - .036, z), (0, PI / 2, 0), ar=.005)) for z, q in ((.52, .66), (1.48, 1.02))]
    A.tube('poignee', cintre([(x + w / 2 - .08, y - .02, 1.02), (x + w / 2 - .08, y - .075, 1.02), (x + w / 2 - .20, y - .075, 1.02)], .02)[0], .009, piece(), 10); A.planche('entree', (.19, .006, .042), piece(), (x + w / 2 - .08, y - .026, .98), (0, PI / 2, 0), ar=.003); A.planche('seuil', (w + .12, .26, .04), pierre_ap(), (x, y - .04, .02), ar=.006)
    if n: plaque(.15, .10, [(str(n), .78, .52)], (x, y - .034, 1.78), nom=f'numero{n}', fond=(30, 52, 92), encre=(236, 232, 218))
def lampe_mur(x, z, y=0, g=0):
    """Applique étanche grillagée, allumée."""
    s = noirci(); A.tube('bras', cintre([(x, y, z), (x, y - .16, z), (x, y - .16, z - .06)], .05)[0], .012, s, 10); A.tour('culot', [(0, 0, 'v'), (.045, 0, 'v'), (.055, -.05, 'v'), (0, -.05, 'v')], s, (x, y - .16, z - .05), n=20, lis=1); A.sphere('globe', (.046, .046, .066), lueur('ampoule_palier', (1, .62, .24), 22), (x, y - .16, z - .135), n=16); [A.tube('cage', [(x + .060 * math.cos(t) * math.sin(u), y - .16 + .060 * math.sin(t) * math.sin(u), z - .125 - .088 * math.cos(u)) for u in np.linspace(.0, PI * .72, 9)], .003, s, 5) for t in np.arange(6) * TAU / 6]
def cables(z, n=3, g=3, mat=None, l=LM, y=-.02):
    """Des fils qui courent sur le mur, tenus par des colliers."""
    r = np.random.default_rng(g)
    for i in range(n): x = np.linspace(-l / 2, l / 2, 41); A.tube('fil', np.stack([x, 0 * x + y - .012 * (i % 2), z + i * .030 - .030 * np.sin(np.pi * (x % .8) / .8) * r.uniform(.3, 1.3) * (np.abs(x) < l / 2 - .01)], 1), r.uniform(.006, .011), mat or noir(), 7)
    semer('collier', boite(.018, .035, .03 * n + .03), [((x, y + .006, z + .015 * (n - 1)), np.eye(3)) for x in np.arange(-l / 2 + .4, l / 2, .8)], galva(1.0))
def arc_(x, w, z, n=18, f=.30):      # un cintre surbaissé : points de gauche à droite, naissance à z
    t = np.linspace(-1, 1, n); return [(x + w / 2 * u, z + f * (1 - u * u)) for u in t]
def baie_cintree(x, w, z0, z1, f=.30, mat=None):
    """Referme le haut d'une baie rectangulaire (jusqu'à z1 + f) par un arc de briques posées de chant."""
    A.contour('tympan', [(x - w / 2 - .01, z1 + f + .01), *[(p, q) for p, q in arc_(x, w + .02, z1, f=f)], (x + w / 2 + .01, z1 + f + .01)][::-1], .28, mat or brique(), (0, .145, 0), ar=.001)
    P = np.array(arc_(x, w + .04, z1, 60, f)); d = np.gradient(P, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(s[-1] / .078); br = Q.matiere('brique_arc', (.265, .095, .058), (.130, .048, .034), .85, 'pierre', 60, .0016); R = A.R; A.contour('mortier', [*[(p[0], p[1]) for p in P], *[(x + (p[0] - x) * (1 + .44 / w), p[1] + .21) for p in P[::-1]]], .05, Q.matiere('mortier_arc', (.26, .23, .18), (.16, .14, .11), .95, 'pierre', 60, .002), (0, .022, 0), ar=0); M = []
    for i in range(n):
        u = (i + .5) * s[-1] / n; q = [np.interp(u, s, P[:, j]) for j in (0, 1)]; t = [np.interp(u, s, d[:, j]) for j in (0, 1)]; t = np.array(t) / np.hypot(*t); no = np.array([-t[1], t[0]]); M.append(((q[0] + no[0] * .11, .06 + R.uniform(-.006, .004), q[1] + no[1] * .11), np.array([[t[0], 0, no[0]], [0, 1, 0], [t[1], 0, no[1]]])))
    semer('claveaux', boite(.064, .17, .22), M, br, 20)
def sombre(a, b, c, d, y=.27): A.maille('noir', [(a, y, c), (b, y, c), (b, y, d), (a, y, d)], [(0, 1, 2, 3)], Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001))

# ---------------------------------------------------------------- façades de brique : les vieux hangars du bas
@asset('brique-pleine', 'facades', 'mur de hangar en vieille brique, module plein')
def _(): mur(LM, HM, g=31, mat=brique(), joints=False, rouil=K.fers(5, 2))
@asset('brique-fenetre', 'facades', 'mur de brique, deux petites fenêtres d\'atelier, dont une allumée')
def _():
    mur(LM, HM, [(-1.40, -.60, 1.15, 2.35), (.60, 1.40, 1.15, 2.35)], g=32, mat=brique(), joints=False)
    for a, b, l in ((-1.40, -.60, 1), (.60, 1.40, 0)): appui(a, b, 1.15, pierre_ap()); A.planche('linteau', (b - a + .30, .30, .16), betonb(), ((a + b) / 2, .14, 2.43), ar=.008); fenetre(a, b, 1.15, 2.35, 3, 4, vitre=carreau_jauni() if l else None, lum=interieur(32) if l else None, casse=((1, 2),) if not l else ())
@asset('brique-arche-vitree', 'facades', 'mur de brique, grande baie cintrée à petits carreaux, atelier allumé derrière')
def _():
    w, z0, z1, f = 2.5, .75, 2.55, .42; mur(LM, HM, [(-w / 2, w / 2, z0, z1 + f)], g=33, mat=brique(), joints=False); appui(-w / 2, w / 2, z0, pierre_ap()); fenetre(-w / 2, w / 2, z0, z1 + f, 8, 6, vitre=carreau_jauni(), lum=interieur(33), casse=((2, 3),)); baie_cintree(0, w, z0, z1, f)
@asset('brique-porche', 'facades', 'mur de brique, porche cintré à grande porte de tôle, lampe allumée')
def _():
    w, z1, f = 2.7, 2.45, .45; mur(LM, HM, [(-w / 2, w / 2, 0, z1 + f)], g=34, mat=brique(), joints=False); baie_cintree(0, w, 0, z1, f); t = acier((.135, .145, .135), .8, 'tole_porche', .5)
    for s in (-1, 1):
        ondulee('vantail', w / 2 - .02, z1 + f - .02, t, .15, .014, courbe=lambda v, s=s: v + [s * w / 4, .17, .02], g=3 + s)
        for z in (.12, 1.25, 2.35): A.planche('traverse', (w / 2 - .06, .05, .09), t, (s * w / 4, .135, z), ar=.003)
        for z in (.30, 2.15): A.planche('penture', (.55, .012, .07), noirci(), (s * (w / 2 - .30), .105, z), ar=.002)
    A.tube('poignee', [(.06, .09, 1.0), (.06, .05, 1.03), (.06, .05, 1.27), (.06, .09, 1.3)], .012, piece(), 10); [A.tour('chasse-roue', [(.17, 0), (.15, .30), (.09, .52), (0, .58)], pierre_ap(), (s * (w / 2 + .10), -.07, 0), n=22, lis=5) for s in (-1, 1)]; lampe_mur(0, 3.34)
@asset('brique-quai-ouvert', 'facades', 'mur de brique ouvert sur une salle de découpe éclairée au néon, porcs suspendus')
def _():
    w, z1, f = 3.0, 2.55, .40; mur(LM, HM, [(-w / 2, w / 2, 0, z1 + f)], g=35, mat=brique(), joints=False); baie_cintree(0, w, 0, z1, f); d = 2.6; c = Q.matiere('carrelage_vert', (.50, .52, .36), (.34, .36, .22), .32, 'lisse', 40, .0006, extra=lambda m, col, r, h: (lambda t: (m.mix(t, col, (.20, .19, .14)), r, m.math('SUBTRACT', h, t)))(m.n('ShaderNodeTexBrick', {'Vector': m.n('ShaderNodeCombineXYZ', {0: m.math('ADD', *m.n('ShaderNodeSeparateXYZ', {0: m.rep()}).outputs[:2]), 1: m.n('ShaderNodeSeparateXYZ', {0: m.rep()}).outputs[2]}).outputs[0], 'Scale': 1.0, 'Mortar Size': .003, 'Brick Width': .15, 'Row Height': .15}, offset=0.0).outputs[1]))
    a, b, h = -w / 2 - .1, w / 2 + .1, z1 + f + .1
    for P in (((a, d, 0), (b, d, 0), (b, d, h), (a, d, h)), ((a, .29, 0), (a, d, 0), (a, d, h), (a, .29, h)), ((b, d, 0), (b, .29, 0), (b, .29, h), (b, d, h))): A.maille('carreaux', P, [(0, 1, 2, 3)], c, repere=np.array(P))
    A.maille('plafond', [(a, .29, h), (a, d, h), (b, d, h), (b, .29, h)], [(0, 1, 2, 3)], betonb()); A.maille('sol', [(a, 0, .02), (b, 0, .02), (b, d, .02), (a, d, .02)], [(0, 1, 2, 3)], sol_mouille()); s = noirci(); profile('rail', (a, 1.3, 2.75), (b, 1.3, 2.75), s, .10, .06, .007)
    for i, x in enumerate((-1.0, -.45, .15)):
        with au((x, 1.3, 2.62), (0, 0, A.R.uniform(-.5, .5))): K._porc(i)
    for x in (-.8, .8): A.tube('neon', [(x - .6, .75, h - .06), (x + .6, .75, h - .06)], .019, lueur('neon_vert', (.86, 1, .62), 12), 12); A.planche('reglette', (1.3, .10, .05), galva(.8), (x, .75, h - .025), ar=.004)
    semer('lanieres', boite(.19, .003, 2.4), [((x, .42 + .01 * (i % 2), 1.42), np.eye(3)) for i, x in enumerate(np.arange(.85, 1.5, .16))], Q.matiere('laniere', (.52, .50, .36), (.40, .38, .26), .18, 'lisse', 30, .0003))
@une
def sol_mouille():
    m = N('sol_mouille'); p = m.n('ShaderNodeNewGeometry').outputs['Position']; z = m.bruit(p, .8, 8, .62); f = m.bruit(p, 60, 6, .7); e = m.seuil(z, .46, .56); col = m.mix(m.seuil(m.bruit(p, 3, 7, .66), .3, .7), (.165, .150, .118), (.085, .078, .062)); col = m.mix(m.math('MULTIPLY', e, .55), col, (.030, .028, .022)); return F_(m.fin(col, m.math('MULTIPLY_ADD', e, -.66, .78), 0, m.relief(m.math('MULTIPLY', f, m.math('SUBTRACT', 1.0, e)), .003, .8)), 'pierre', .6)

# ---------------------------------------------------------------- façades de crépi : les logements
def _taches(*T): return lambda p: sum(np.exp(-((p[:, 0] - x) ** 2 + ((p[:, 2] - z) * .8) ** 2) / r ** 2) for x, z, r in T)
DECALE = [0.0, 0.0, 0.0]
def _bord(p): d = np.minimum(np.minimum(2 - np.abs(p[:, 0]), p[:, 2]), 3.5 - p[:, 2]); return np.clip(1 - d / .38, 0, 1)      # l'enduit tient au bord du module : d'un mur au suivant, pas de plaque coupée net
def mur_c(trous=(), g=40, nu=.3, T=()):
    DECALE[:] = [g * 3.7, g * 1.9, g * 2.3]; o = mur(LM, HM, trous, g=g, mat=crepi(nu), joints=False, rouil=K.fers(g, 1)); attr(o, 'nu', _taches(*T)); attr(o, 'bord', _bord); return o
@asset('crepi-plein', 'facades', 'mur de logement, crépi crème taché, module plein')
def _(): mur_c(g=41, nu=.18, T=((1.2, .3, .5),)); cables(3.05, 2, 1)
@asset('crepi-brique', 'facades', 'mur de logement, le crépi est tombé, la brique se voit')
def _(): mur_c(g=42, nu=.42, T=((-.6, 1.9, 1.3), (1.1, .8, .9)))
@asset('crepi-descente', 'facades', 'mur de logement, descentes de fonte, tuyau de bière en cuivre et câbles')
def _():
    mur_c(g=43, nu=.24, T=((.9, 2.6, .6),)); A.tube('chute', [(1.15, -.10, 0), (1.15, -.10, HM)], .060, acier((.10, .098, .092), .9, 'fonte_chute'), 22, bouts=False); [cercle('manchon', [(.060, z, 'v'), (.078, z, 'v'), (.078, z + .10, 'v'), (.060, z + .10, 'v')], acier((.10, .098, .092), .9, 'fonte_chute'), (1.15, -.10, 0), n=26, lis=1) for z in (.05, 1.8)]; A.tube('cuivre', [(.84, -.05, 0), (.84, -.05, HM)], .019, cuivre(), 14, bouts=False); A.tube('zinc', [(.70, -.05, 0), (.70, -.05, HM)], .025, galva(1.0), 14, bouts=False)
    for z in (.5, 1.5, 2.5, 3.3): A.planche('collier', (.64, .012, .035), galva(1.0), (.93, -.075, z), ar=.002); [A.tube('patte', [(x, -.07, z), (x, .01, z)], .006, galva(1.0), 7) for x in (.66, 1.02)]
    cables(2.2, 4, 7); A.planche('boite', (.24, .11, .32), galva(1.0), (-.9, -.055, 2.0), ar=.008)
def _log(trous, lums, g, nu, T, bac=None, pans=3, c=None):
    mur_c(trous, g, nu, T)
    for (a, b, z, h), l in zip(trous, lums): appui(a, b, z, pierre_ap()); croisee(a, b, z, h, l, pans=pans, mat=c)
@asset('crepi-fenetre', 'facades', 'mur de logement, fenêtre à deux vantaux, éteinte')
def _(): _log([(-.52, .52, .95, 2.55)], [None], 44, .20, ((.9, 2.9, .5),))
@asset('crepi-fenetre-allumee', 'facades', 'mur de logement, fenêtre allumée sur une cuisine')
def _(): _log([(-.52, .52, .95, 2.55)], [2], 45, .26, ((-1.2, .7, .7),))
@asset('crepi-fenetre-habitee', 'facades', 'mur de logement, fenêtre allumée, quelqu\'un derrière, bac de persil sur l\'appui')
def _():
    _log([(-.58, .58, .95, 2.50)], [3], 46, .30, ((1.3, 2.2, .8),)); jardiniere(0, .95, .95); cables(3.1, 3, 5)
@asset('crepi-deux-fenetres', 'facades', 'mur de logement, deux fenêtres étroites, l\'une éteinte')
def _(): _log([(-1.35, -.55, 1.0, 2.45), (.55, 1.35, 1.0, 2.45)], [4, None], 47, .22, ((0, 2.9, .5),))
@asset('crepi-petite-fenetre', 'facades', 'mur de logement, une lucarne de cabinet et une bouche de ventilation')
def _():
    _log([(.50, 1.0, 1.55, 2.25)], [6], 48, .34, ((-1.0, 1.4, .9),), pans=2); A.planche('grille', (.34, .03, .34), galva(1.0), (-.75, -.012, 2.55), ar=.003); semer('lame', boite(.30, .03, .008), [((-.75, -.035, 2.42 + i * .04), np.eye(3)) for i in range(7)], galva(1.0))
@asset('crepi-porte-palier', 'facades', 'mur de logement, porte brune de palier, petite fenêtre et applique allumée')
def _():
    mur_c([(-1.15, -.25, 0, 2.12), (.50, 1.30, 1.05, 2.15)], 49, .26, ((1.6, .4, .6),)); porte(-.70, n=63); appui(.50, 1.30, 1.05, pierre_ap()); croisee(.50, 1.30, 1.05, 2.15, 8, pans=2); lampe_mur(.12, 2.55); A.planche('sonnette', (.07, .03, .12), piece(), (-.10, -.015, 1.35), ar=.004); cables(2.95, 3, 9)
@asset('crepi-deux-portes', 'facades', 'mur de logement, deux portes de palier voisines et leurs compteurs')
def _():
    mur_c([(-1.45, -.55, 0, 2.12), (.55, 1.45, 0, 2.12)], 50, .30, ((0, .5, .7),)); porte(-1.0, n=18); porte(1.0, n=19, mat=B.peint((.045, .085, .075), .9)); lampe_mur(0, 2.62)
    for i, z in enumerate((1.1, 1.5, 1.9)): A.planche('compteur', (.24, .13, .30), galva(.9), (0, -.065, z), ar=.006); A.tube('gaine', [(.06, -.05, z + .15), (.06, -.05, z + .25)], .012, noir(), 8)
@asset('crepi-boucherie', 'facades', 'mur de logement percé d\'une vitrine de charcutier, jambons pendus et bocaux')
def _():
    mur_c([(-1.05, 1.05, .85, 2.45)], 51, .36, ((1.6, 1.2, .7),)); appui(-1.05, 1.05, .85, pierre_ap()); fenetre(-1.05, 1.05, .85, 2.45, 3, 2, y=.10, vitre=A.verre('vitrine_charcut', (1, .97, .88), .03)); a, b, d = -1.1, 1.1, .95; w = Q.matiere('fond_boutique', (.52, .36, .19), (.36, .22, .10), .8, 'pierre', 20, .001)
    for P in (((a, d, .8), (b, d, .8), (b, d, 2.5), (a, d, 2.5)), ((a, .29, .8), (a, d, .8), (a, d, 2.5), (a, .29, 2.5)), ((b, d, .8), (b, .29, .8), (b, .29, 2.5), (b, d, 2.5)), ((a, .2, .84), (b, .2, .84), (b, d, .84), (a, d, .84)), ((a, .29, 2.5), (a, d, 2.5), (b, d, 2.5), (b, .29, 2.5))): A.maille('fond', P, [(0, 1, 2, 3)], w, repere=np.array(P))
    A.planche('tablette', (2.1, .18, .025), Q.bois('chene'), (0, .84, 1.55), ar=.003); R = A.R; ch = Q.matiere('jambon_cru', (.42, .130, .085), (.56, .32, .20), .42, 'peau', 24, .0012, .4)
    for i in range(7): semer('bocal', rond([(.0001, 0), (.045, 0), (.048, .01), (.048, .12), (.036, .14), (.036, .165), (.0001, .165)], 18), [((-.85 + i * .28, .84, 1.563), np.eye(3))], Q.matiere(f'bocal{i % 3}', ((.34, .16, .03), (.14, .16, .03), (.30, .05, .02))[i % 3], (.2, .1, .02), .10, 'lisse'))
    for i, x in enumerate(np.linspace(-.8, .8, 6)): l = R.uniform(.30, .52); A.tube('crochet', [(x, .5, 2.48), (x, .5, 2.34)], .004, piece(), 6); A.sphere('jambon', (.075, .065, l / 2), ch, (x, .5, 2.34 - l / 2), n=18, deforme=lambda q, g=i: q * (1 + .22 * np.clip(-q[:, 2] / .2, -.6, 1) + .08 * A._bruit(q, 16, g))[:, None])
    for i in range(9): A.sphere('piece', (.13, .10, .055), ch, (-.84 + i * .21, .42 + .12 * (i % 2), .895), (0, 0, R.uniform(0, 3)), 16, lambda q, g=i: q * (1 + .14 * A._bruit(q, 18, g))[:, None])
    A.sphere('ampoule', .05, lueur('ampoule_palier', (1, .62, .24), 22), (0, .6, 2.36), n=14)
def jardiniere(x, z, w=.95, y=-.10, g=3):
    """Un bac de terre cuite et ses herbes."""
    t = Q.matiere('terre_cuite', (.40, .155, .075), (.27, .105, .055), .85, 'pierre', 50, .0012); A.contour('bac', [(-w / 2 + .03, 0), (w / 2 - .03, 0), (w / 2, .17), (-w / 2, .17)], .19, t, (x, y, z + .01), ar=.008); A.planche('terre', (w - .05, .15, .02), Q.matiere('terreau', (.045, .030, .018), (.025, .017, .010), .95, 'pierre', 50, .004), (x, y, z + .175), ar=.002); herbes((x, y, z + .18), (w * .45, .06), 260, .30, g)
def herbes(c, r, n, h, g=3, t=.055, fe=None):
    R = np.random.default_rng(g); P = np.array(c) + np.c_[R.uniform(-1, 1, (n, 2)) * r, R.random(n) ** 1.3 * h]; P[:, :2] += (P[:, 2:] - c[2]) * R.normal(0, .35, (n, 2)); V.feuilles(P, np.c_[R.normal(0, .8, (n, 2)), R.uniform(-.2, .8, n)], t, .55, fe or B.feuille()); k = max(8, n // 14); q = P[:k]; V.brindilles(np.c_[q[:, :2] * .4 + np.array(c)[:2] * .6, np.full(k, c[2] - .01)], q, .003, .0015, B.feuille((.10, .16, .05), (.05, .09, .02)))

# ---------------------------------------------------------------- coursives, balcons, escaliers, passerelles
def ferraille(a, b, mat, h=1.02, pas=.115, sous=.08):
    """Garde-corps de logement : barreaux verticaux entre deux lisses."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; l = np.linalg.norm(d); n = max(1, round(l / pas)); A.tube('main-courante', [a + [0, 0, h], b + [0, 0, h]], .019, mat, 12); A.tube('lisse', [a + [0, 0, sous], b + [0, 0, sous]], .012, mat, 8); R = A.R; semer('barreau', rond([(.0065, 0), (.0065, h - sous)], 7), [(a + d * i / n + [0, 0, sous], np.eye(3)) for i in range(1, n)], mat); [A.tube('poteau', [p, p + [0, 0, h]], .016, mat, 10) for p in (a, (a + b) / 2, b)]
def _coursive(l=LM, p=1.15, bouts=()):
    """Plancher de béton et de fer sur consoles ; le dos au mur à y = 0."""
    s = noirci(); d = A.planche('dalle', (l, p, .09), betonb(), (0, -p / 2, -.045), ar=.008, jeu=.002, coupes=24); attr(d, 'coule', lambda q: .5 + .4 * A._bruit(q, 3, 2)); profile('rive', (-l / 2, -p + .02, -.13), (l / 2, -p + .02, -.13), s, .14, .07, .007)
    for x in np.arange(-l / 2 + .5, l / 2, 1.0 if l < 3 else 1.5): profile('console', (x, 0, -.15), (x, -p + .05, -.15), s, .12, .06, .007); profile('jambe', (x, -.03, -.80), (x, -p + .18, -.20), s, .06, .06, .007, type_='L', up=(1, 0, 0)); boulons([(x - .02, -.004, -.2), (x + .02, -.004, -.75)], [(0, -1, 0)] * 2, .010)
@asset('coursive', 'acier', 'coursive de logement : dalle sur consoles de fer, garde-corps à barreaux, module de 4 m')
def _(): _coursive(); ferraille((-2, -1.10, 0), (2, -1.10, 0), K.gris() if False else acier((.085, .095, .095), .8, 'fer_coursive')); cables(-.28, 2, 4, y=-.03)
@asset('coursive-habitee', 'acier', 'coursive de logement encombrée : linge, pots de houblon, fût vide, bassine et chaise')
def _():
    _coursive(); f = acier((.085, .095, .095), .8, 'fer_coursive'); ferraille((-2, -1.10, 0), (2, -1.10, 0), f); linge((-1.9, -1.24, 1.06), (.1, -1.24, 1.04), 5, 3); jardiniere(1.1, .62, 1.1, -1.22, 6); pot((1.72, -.90, 0), .17, .32, 120, .75, 5); pot((-1.7, -.30, 0), .14, .26, 80, .5, 8)
    with au((.75, -.32, 0)): K._fut(col=False)
    A.tour('bassine', [(.17, 0, 'v'), (.25, .16), (.262, .165, 'v'), (.25, .17, 'v'), (.165, .012, 'v'), (0, .012)], galva(.9), (.30, -.75, .002), n=34, lis=3)
@asset('coursive-bout', 'acier', 'retour de garde-corps pour fermer une coursive')
def _(): ferraille((0, 0, 0), (0, -1.10, 0), acier((.085, .095, .095), .8, 'fer_coursive'))
@asset('balcon', 'acier', 'petit balcon de fer devant une fenêtre, caillebotis et houblon grimpant : 1,8 m')
def _():
    s = noirci(); f = acier((.085, .095, .095), .8, 'fer_coursive'); caillebotis(-.9, .9, -.85, 0, 0, galva(.9)); [profile('cadre', a, b, s, .09, .05, .006) for a, b in (((-.9, -.86, -.04), (.9, -.86, -.04)), ((-.9, 0, -.04), (-.9, -.86, -.04)), ((.9, 0, -.04), (.9, -.86, -.04)))]; [profile('jambe', (x, -.02, -.75), (x, -.75, -.09), s, .05, .05, .006, type_='L', up=(1, 0, 0)) for x in (-.8, .8)]
    ferraille((-.88, -.84, 0), (.88, -.84, 0), f); ferraille((-.88, 0, 0), (-.88, -.84, 0), f); ferraille((.88, 0, 0), (.88, -.84, 0), f); pot((-.62, -.58, 0), .16, .3, 150, 1.0, 11); pot((.60, -.60, 0), .13, .25, 90, .5, 12)
@asset('escalier-facade', 'acier', 'escalier de fer en zigzag contre une façade, un étage (3,5 m), deux volées et palier')
def _():
    s = noirci(); f = acier((.085, .095, .095), .8, 'fer_coursive'); W, P_ = 3.9, .82; n = 9; r = HM / 2 / n
    def volee(x0, x1, y, z0):
        l = x1 - x0; t = l / n
        for d in (-P_ / 2, P_ / 2): profile('limon', (x0, y + d, z0 - .03), (x1, y + d, z0 + HM / 2 - .03), s, .19, .06, .007, type_='U'); ferraille_pente((x0, y + d, z0), (x1, y + d, z0 + HM / 2), f)
        semer('marche', reunir(boite(abs(t) + .02, P_ - .02, .005), (boite(.006, P_ - .02, .035)[0] + [np.sign(-t) * abs(t) / 2, 0, -.018], boite(1, 1, 1)[1])), [((x0 + t * (i + .5), y, z0 + r * (i + 1)), np.eye(3)) for i in range(n)], acier((.15, .155, .15), 1.0, 'marche_acier'))
    volee(-1.15, 1.15, -P_ / 2 - .05, 0); volee(1.15, -1.15, -P_ * 1.5 - .15, HM / 2)
    for x0, x1, z in ((1.15, 1.95, HM / 2), (-1.95, -1.15, HM)): caillebotis(min(x0, x1), max(x0, x1), -2 * P_ - .2, 0, z, galva(.9)); [profile('rive', (x, 0, z - .07), (x, -2 * P_ - .2, z - .07), s, .12, .06, .007) for x in (x0, x1)]; e = max(x0, x1) if x1 > 0 else min(x0, x1); ferraille((e, 0, z), (e, -2 * P_ - .18, z), f); ferraille((x0, -2 * P_ - .18, z), (x1, -2 * P_ - .18, z), f)
    for x in (-1.95, 1.95): profile('poteau', (x, -2 * P_ - .20, 0), (x, -2 * P_ - .20, HM), s, .12, .12, .008, up=(0, 1, 0)); profile('poutre', (x, 0, .02), (x, -2 * P_ - .2, .02), s, .12, .06, .007)
    profile('croix', (-1.9, -2 * P_ - .22, .1), (1.9, -2 * P_ - .22, HM / 2), s, .05, .05, .006, type_='L', up=(0, 1, 0)); lampe_mur(-1.5, 2.6)
def ferraille_pente(a, b, mat, h=.98, pas=.13):
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(1, round(abs(b[0] - a[0]) / pas)); A.tube('main-courante', [a + [0, 0, h], b + [0, 0, h]], .018, mat, 12); A.tube('lisse', [a + [0, 0, .12], b + [0, 0, .12]], .011, mat, 8); semer('barreau', rond([(.0062, 0), (.0062, h - .12)], 6), [(a + (b - a) * i / n + [0, 0, .12], np.eye(3)) for i in range(n + 1)], mat)
@asset('passerelle-grillagee', 'acier', 'passerelle de fer entre deux immeubles, garde-corps grillagés : 4 m')
def _():
    s = acier((.16, .085, .050), 1.0, 'fer_rouille_peint'); w = .65
    for y in (-w, w):
        profile('longeron', (-2, y, -.13), (2, y, -.13), s, .24, .10, .010); A.tube('lisse', [(-2, y, 1.06), (2, y, 1.06)], .024, s, 12); A.tube('lisse', [(-2, y, .06), (2, y, .06)], .014, s, 8); [A.tube('potelet', [(x, y, -.02), (x, y, 1.06)], .018, s, 10) for x in (-1.98, -1, 0, 1, 1.98)]; g = galva(1.0); M = []
        for i in range(-10, 40): M.append(((-2 + i * .10 + .5, y, .56), base_y(.785))) ; M.append(((-2 + i * .10 + .5, y + .004, .56), base_y(-.785)))
        semer('grillage', boite(1.40, .0028, .0028), [(p, r) for p, r in M if -1.52 < p[0] < 1.52], g); semer('grillage', boite(.9, .0028, .0028), [((x, y, z), base_y(t)) for x, t in ((-1.66, .785), (1.66, -.785), (-1.66, -.785), (1.66, .785)) for z in np.arange(.38, .76, .07)], g)
    for x in (-1.9, -.95, 0, .95, 1.9): profile('entretoise', (x, -w, -.12), (x, w, -.12), s, .12, .06, .007)
    A.planche('tole', (4.0, 2 * w + .02, .008), acier((.14, .125, .11), 1.0, 'tole_larmee'), (0, 0, .004), ar=.001); semer('larme', boite(.032, .008, .0024), [((x + .03 * (j % 2), y, .0092), base_z(.785 if (i + j) % 2 else -.785)) for i, x in enumerate(np.arange(-1.96, 1.96, .07)) for j, y in enumerate(np.arange(-w + .03, w, .07))], acier((.14, .125, .11), 1.0, 'tole_larmee'))
def base_y(t): c, s = math.cos(t), math.sin(t); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
def base_z(t): c, s = math.cos(t), math.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
@asset('gaine-monte-charge', 'acier', 'gaine grillagée de monte-charge en façade, cornières et croisillons : un étage')
def _():
    s = acier((.075, .080, .082), .9, 'fer_gaine'); w, d = .95, 1.7; C_ = [(-w, 0), (w, 0), (w, -d), (-w, -d)]
    for x, y in C_: profile('montant', (x, y - .02, 0), (x, y - .02, HM), s, .11, .11, .010, type_='L', up=(0, 1, 0))
    for z in (.06, HM / 2): [profile('ceinture', (*a, z), (*b, z), s, .09, .06, .007, type_='L') for a, b in ((C_[1], C_[2]), (C_[2], C_[3]), (C_[3], C_[0]))]
    for z in (0, HM / 2): profile('croix', (-w, -d - .01, z + .1), (w, -d - .01, z + HM / 2), s, .05, .05, .006, type_='L', up=(0, 1, 0)); [profile('croix', (x, 0, z + .1), (x, -d, z + HM / 2), s, .05, .05, .006, type_='L', up=(1, 0, 0)) for x in (-w, w)]
    g = galva(1.0); semer('fil', boite(.0026, .0026, HM), [((x, -d + .02, HM / 2), np.eye(3)) for x in np.arange(-w + .05, w, .055)] + [((sx, y, HM / 2), np.eye(3)) for sx in (-w + .02, w - .02) for y in np.arange(-d + .05, 0, .055)], g); Zs = np.arange(.04, HM, .055); semer('fil', boite(2 * w, .0026, .0026), [((0, -d + .02, z), np.eye(3)) for z in Zs], g); semer('fil', boite(.0026, d, .0026), [((x, -d / 2, z), np.eye(3)) for x in (-w + .02, w - .02) for z in Zs], g)
    for x in (-.25, .0, .25): A.tube('cable', [(x, -d / 2, 0), (x, -d / 2, HM)], .009, Q.matiere('cable_graisse', (.10, .095, .09), (.035, .032, .03), .35, 'metal', 90, .0004, met=.8), 8, bouts=False)
    for x in (-w + .12, w - .12): profile('guide', (x, -d / 2, 0), (x, -d / 2, HM), s, .10, .07, .008, up=(1, 0, 0))
@asset('faisceau-de-tuyaux', 'tuyaux', 'colonne montante : cuivre, zinc et fonte côte à côte contre un mur, un étage')
def _():
    T = ((-.42, .055, cuivre()), (-.25, .038, cuivre()), (-.05, .085, galva(1.0)), (.17, .050, inox(sale=.8)), (.33, .030, cuivre()), (.48, .065, acier((.15, .145, .13), .9, 'fonte_grise')))
    for i, (x, r, m) in enumerate(T):
        A.tube('colonne', [(x, -.16, 0), (x, -.16, HM)], r, m, 26, bouts=False)
        for z in ((.15 + .31 * i) % 3.2, (1.9 + .23 * i) % 3.3): cercle('bride', [(r, z, 'v'), (r + .028, z, 'v'), (r + .028, z + .045, 'v'), (r, z + .045, 'v')], m, (x, -.16, 0), n=26, lis=1); boulons([(x + (r + .016) * math.cos(t), -.16 + (r + .016) * math.sin(t), z + .045) for t in np.arange(6) * TAU / 6], [(0, 0, 1)] * 6, .006)
    for z in (.75, 2.45): profile('support', (-.58, -.045, z), (.62, -.045, z), noirci(), .07, .05, .006, type_='U'); [A.tube('etrier', [(x - r - .01, -.05, z), (x - r - .01, -.17, z), *[(x - (r + .01) * math.cos(t), -.17 - (r + .01) * math.sin(t), z) for t in np.linspace(.2, PI - .2, 9)], (x + r + .01, -.17, z), (x + r + .01, -.05, z)], .006, galva(1.0), 7) for x, r, _ in T]
def linge(a, b, n, g=1, mats=None):
    """Une corde et son linge, pincé, qui bouge un peu."""
    a, b = np.asarray(a, float), np.asarray(b, float); r = np.random.default_rng(g); l = np.linalg.norm(b - a); u = (b - a) / l; cr = lambda t: a + (b - a) * t + np.array([0, 0, -1.0]) * .035 * l * 4 * t * (1 - t) * .5; A.tube('corde', [cr(t) for t in np.linspace(0, 1, 30)], .0032, Q.matiere('corde_linge', (.55, .53, .47), (.35, .33, .29), .9, 'tissu'), 6); no = np.cross(u, [0, 0, 1.0])
    T = [(.72, .71, .68), (.62, .60, .55), (.30, .035, .040), (.055, .085, .20), (.50, .30, .30), (.17, .19, .21), (.38, .42, .47)]; x = .06
    for i in range(n):
        w = r.uniform(.28, .58) * min(1.0, l / n / .62); h = r.uniform(.45, 1.0); k = int(r.integers(len(T))); m = Q.matiere(f'drap{k}', T[k], tuple(v * .78 for v in T[k]), .92, 'tissu', 30, .0006, extra=(lambda m_, col, ru, hh: (m_.mix(m_.math('MULTIPLY', m_.seuil(m_.math('ABSOLUTE', m_.math('SINE', m_.math('MULTIPLY', m_.n('ShaderNodeSeparateXYZ', {0: m_.rep()}).outputs[0], 60.0))), .7, .75), .5), col, (.20, .05, .05)), ru, hh)) if k == 4 else None)
        if x + w > l - .05: break
        nu, nz = 16, 14; U, W_ = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nz)); ph = r.uniform(0, 6); P = np.array([cr((x + w * p) / l) for p in U.ravel()]); dz = W_.ravel() * h; ond = .030 * np.sin(U.ravel() * 9 + ph) * (.25 + W_.ravel()) + .05 * W_.ravel() ** 2 * math.sin(ph); forme = np.where((k % 3 == 1) & (np.abs(U.ravel() - .5) < .10) & (W_.ravel() > .45), 1, 0)
        P = P + no * ond[:, None]; P[:, 2] -= dz; F = [(j * nu + i_, j * nu + i_ + 1, (j + 1) * nu + i_ + 1, (j + 1) * nu + i_) for j in range(nz - 1) for i_ in range(nu - 1) if not (k % 3 == 1 and j > 6 and i_ in (7,))]; o = A.maille('linge', np.concatenate([P, P + no * .0035]), F + [tuple(q + nu * nz for q in f[::-1]) for f in F], m, repere=np.tile(np.c_[U.ravel() * w, W_.ravel() * h, 0 * dz], (2, 1)), angle=80); [A.planche('pince', (.055, .012, .012), Q.bois('clair'), tuple(cr((x + d) / l) + [0, 0, -.012]), (0, PI / 2, 0), ar=.002) for d in (.03, w - .03)]; x += w + r.uniform(.03, .12)
@asset('corde-a-linge', 'rue', 'corde à linge chargée, tendue entre deux murs : 4 m')
def _(): linge((-2, 0, 0), (2, 0, 0), 9, 21)
@asset('corde-a-linge-2', 'rue', 'corde à linge, draps et bleus de travail : 4 m')
def _(): linge((-2, 0, 0), (2, 0, 0), 7, 34)
@asset('cables-tendus', 'rue', 'paquet de câbles et de tuyaux souples tendus entre deux murs : 4 m')
def _():
    r = np.random.default_rng(5)
    for i in range(9): t = np.linspace(0, 1, 40); f = r.uniform(.10, .55); y0, y1, z0, z1 = r.uniform(-.25, .25, 4); A.tube('cable', np.stack([-2 + 4 * t, y0 + (y1 - y0) * t, z0 * .6 + (z1 - z0) * .6 * t - f * 4 * t * (1 - t)], 1), r.choice([.007, .010, .014]), noir() if i % 3 else Q.matiere('cable_ocre', (.30, .17, .04), (.20, .10, .02), .5, 'lisse'), 8)
def pot(c, r, h, n, haut, g, houblon=False):
    t = Q.matiere('terre_cuite', (.40, .155, .075), (.27, .105, .055), .85, 'pierre', 50, .0012); A.tour('pot', [(r * .68, 0, 'v'), (r * .92, h * .80), (r * .94, h * .80, 'v'), (r * 1.04, h * .82, 'v'), (r * 1.04, h, 'v'), (r * .92, h, 'v'), (r * .90, h * .90, 'v'), (0, h * .90)], t, c, n=36, lis=2); herbes((c[0], c[1], c[2] + h * .9), (r * .6, r * .6), n, haut, g, .075)
