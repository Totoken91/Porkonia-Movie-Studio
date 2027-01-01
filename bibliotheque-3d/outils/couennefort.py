"""Couennefort, l'usine : fûts et caisses, passerelles, monte-charge, cheminée, façades de béton en modules, d'après la vue depuis un toit voisin (Porkopédia).
Façades : modules de 4 m sur 3,5 m, face vers -y, le bas à z = 0, de x = -2 à x = 2. Passerelles : modules de 2 m, le plancher à z = 0."""
import math, os, numpy as np, bpy
from PIL import Image, ImageDraw, ImageFont
import atelier as A, loupe as Q, blend as L, bourg as B, arpagnon2 as Y, brasserie as C
from arpagnon import N, TAU, une
from brasserie import au, attr, semer, boulons, rond, reunir, base, boite, anneau, cercle, bague, conduite, cintre, bride, collier, volant, plaque, profile, caillebotis, garde, echelle, crinoline, ondulee, fond, corps, bosses, coulures, inox, acier, galva, piece, noir, laiton_, rouille_, noirci, gris, rouge, _a, _rouille, _ouvrir, NOIRF, GRIS, ROUGE
PI = math.pi; LISTE = {}; F_ = Q.famille; POL = C.POL
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d

# ---------------------------------------------------------------- les matières
@une
def beton(c=(.40, .375, .315), sale=.8, nom='beton_banche'):
    """Béton banché peint une fois il y a longtemps : traces de planches, bullage, coulures noires (« coule »), rouille des fers (« rouil »), mousse au pied."""
    m = N(nom); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs; z = m.bruit(p, .75, 7, .64); z2 = m.bruit(p, 5, 7, .68); f = m.bruit(p, 95, 6, .7); co = _a(m, 'coule'); q0 = _a(m, 'rouil'); d1 = m.bruit(m.rep((5.5, 5.5, .34)), 1, 7, .7); d2 = m.bruit(m.rep((34, 34, .9)), 1, 4, .66); cr = m.creux(.10); cr2 = m.creux(.02); ar = m.arete(.02)
    col = m.mix(m.seuil(z, .33, .66), c, tuple(x * y for x, y in zip(c, (.80, .77, .72)))); col = m.mix(m.math('MULTIPLY', m.seuil(z2, .50, .70), .35), col, tuple(x * .66 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .54, .70), .28), col, tuple(x * .45 for x in c)); nu = m.seuil(m.math('ADD', m.bruit(p, 1.9, 9, .7), m.math('MULTIPLY', ar, .12)), .585, .60); col = m.mix(m.math('MULTIPLY', nu, .75), col, m.mix(f, (.21, .20, .175), (.33, .315, .28)))
    k = m.math('ADD', m.math('MULTIPLY', d1, .62), m.math('MULTIPLY', d2, .38)); d = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', co, .36, k), .52, .78), sale); col = m.mix(m.math('MULTIPLY', d, .80), col, m.mix(z2, (.060, .056, .046), (.13, .12, .098))); r = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY', q0, m.seuil(k, .36, .62)), .10, .62), .85); col = m.mix(r, col, m.mix(f, (.15, .060, .024), (.26, .120, .050))); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .55), m.math('MULTIPLY', cr2, .4)), .85), col, (.050, .045, .037))
    pied = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z2, .5, m.n('ShaderNodeSeparateXYZ', {0: m.n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]), .10, .85)); 
    v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 38.0}, feature='F1'); bu = m.math('MULTIPLY', m.seuil(v.outputs['Distance'], .16, .10), m.seuil(m.n('ShaderNodeSeparateXYZ', {0: v.outputs['Color']}).outputs[0], .80, .82)); col = m.mix(m.math('MULTIPLY', bu, .7), col, (.06, .055, .045))
    t = m.n('ShaderNodeTexVoronoi', {'Vector': m.n('ShaderNodeVectorMath', {0: p, 1: m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 3.0, 'Detail': 6.0}).outputs[1], 'Scale': .30}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0], 'Scale': .62}, feature='DISTANCE_TO_EDGE').outputs['Distance']; fi = m.math('MULTIPLY', m.seuil(t, .0042, .0008), m.seuil(m.bruit(p, .8, 3, .5), .50, .58)); col = m.mix(m.math('MULTIPLY', fi, .75), col, (.045, .040, .033))
    pl = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('MULTIPLY', s[2], 1 / .18)), .5)); jo = m.seuil(pl, .470, .492); col = m.mix(m.math('MULTIPLY', jo, .16), col, (.10, .09, .075))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', f, .45), m.math('ADD', m.math('MULTIPLY', z2, .7), m.math('MULTIPLY', jo, .35))), m.math('ADD', m.math('MULTIPLY', bu, 1.2), m.math('ADD', m.math('MULTIPLY', fi, 1.4), m.math('MULTIPLY', nu, .55)))); return F_(m.fin(col, m.math('MULTIPLY_ADD', d, -.12, .90), 0, m.relief(h, .0045, .85)), 'pierre', 1.2)
def betonb(): return beton((.445, .425, .375), .55, 'beton_clair')
def vitre_noire(): return Q.matiere('vitre_noire', (.012, .015, .017), (.035, .037, .034), .10, 'lisse', 14, .0001, var=.16)
def lueur(nom='lumiere_usine', c=(1, .56, .17), f=5.0): return A.lueur(nom, c, f)

def mur(l, h, trous=(), ep=.30, mat=None, g=1, pas=.07, sale=None, rouil=None, joints=True, retour=.24, dy=0.0):
    """Un pan de béton, face vers -y au plan y = 0, percé de baies (x0, x1, z0, z1). Grille fine : la face ondule un peu, les coulures partent des appuis."""
    mat = mat or beton(); X = sorted({-l / 2, l / 2, *[t for q in trous for t in q[:2]]}); Z_ = sorted({0.0, h, *[t for q in trous for t in q[2:4]]})
    def fin(S): o = [S[0]]; [o.extend(np.linspace(a, b, max(1, round((b - a) / pas)) + 1)[1:]) for a, b in zip(S[:-1], S[1:])]; return np.array(o)
    xs, zs = fin(X), fin(Z_); nx, nz = len(xs), len(zs); XX, ZZ = np.meshgrid(xs, zs); P = np.stack([XX.ravel(), 0 * XX.ravel(), ZZ.ravel()], 1); bd = np.minimum.reduce([l / 2 - np.abs(P[:, 0]), P[:, 2], h - P[:, 2]]); w = np.clip(bd / .15, 0, 1); P[:, 1] = -(.006 * A._bruit(P + g * 7.1, 2.6, g) + .003 * A._bruit(P, 9, g + 1)) * w + np.clip(.012 - bd, 0, .012) * (1 if joints else 0)
    cx, cz = (xs[:-1] + xs[1:]) / 2, (zs[:-1] + zs[1:]) / 2; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if not any(a < cx[i] < b and c < cz[j] < d for a, b, c, d in [q[:4] for q in trous])]
    n = len(P); B_ = P.copy(); B_[:, 1] = ep; f2 = [tuple(k + n for k in q[::-1]) for q in F]; E = {}
    for q in F:
        for a, b in zip(q, q[1:] + q[:1]): E[(a, b)] = 1
    f3 = [(b, a, a + n, b + n) for a, b in E if (b, a) not in E]; v = np.concatenate([P, B_]); v[:, 1] += dy; o = A.maille('mur', v, F + f2 + f3, mat, repere=v + [g * 3.7, 0, g * 5.3], angle=40); o['trous'] = 1
    def co(p):
        s = .10 + .55 * np.clip(1 - (h - p[:, 2]) / 1.1, 0, 1) * (A._bruit(p * [1, 0, .1], 4, g + 5) * .5 + .5)
        for a, b, c, d in [q[:4] for q in trous]: u = np.clip(np.minimum(p[:, 0] - a + .10, b + .10 - p[:, 0]) / .12, 0, 1); bo = 1 + .8 * np.exp(-np.minimum(np.abs(p[:, 0] - a), np.abs(p[:, 0] - b)) / .10); s = s + .55 * u * bo * np.clip(1 - (c - p[:, 2]) / 1.5, 0, 1) * (p[:, 2] <= c + .01)
        return s if sale is None else s + sale(p)
    attr(o, 'coule', co); rouil and attr(o, 'rouil', rouil); return o
def appui(a, b, z, mat=None, d=.09): o = A.planche('appui', (b - a + .16, d + .16, .07), mat or beton(), ((a + b) / 2, .08 - d / 2, z - .035), ar=.008, jeu=.002); attr(o, 'coule', lambda p: .6 + 0 * p[:, 0]); return o
def fenetre(a, b, c, d, nx, nz, mat=None, y=.17, vitre=None, lum=None, casse=(), basc=None):
    """Une fenêtre d'atelier : dormant et petits fers, un carreau par case ; quelques carreaux bougés, un ouvrant au milieu. lum : la pièce est éclairée derrière."""
    f = mat or noirci(); R = A.R; v = vitre or vitre_noire(); e = .045
    for p, q in (((a, y, c), (a, y, d)), ((b, y, c), (b, y, d))): profile('dormant', p, q, f, .05, .05, .006, up=(0, 1, 0), type_='I')
    for z in (c, d): profile('dormant', (a, y, z), (b, y, z), f, .05, .05, .006, up=(0, 1, 0))
    U, W = np.linspace(a, b, nx + 1), np.linspace(c, d, nz + 1); semer('petits-fers', reunir(boite(.026, .008, 1), boite(.007, .034, 1)), [((u, y, (c + d) / 2), np.diag([1, 1, d - c])) for u in U[1:-1]], f); semer('petits-fers', reunir(boite(1, .008, .026), boite(1, .034, .007)), [(((a + b) / 2, y - .001, w), np.diag([b - a, 1, 1])) for w in W[1:-1]], f)
    V, F = [], []
    for i in range(nx):
        for j in range(nz):
            if (i, j) in casse: continue
            t = R.normal(0, .010, 2); x0, x1, z0, z1 = U[i] + .004, U[i + 1] - .004, W[j] + .004, W[j + 1] - .004; k = len(V); V += [(x, y + .010 + t[0] * (x - (x0 + x1) / 2) + t[1] * (z - (z0 + z1) / 2), z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; F.append((k, k + 1, k + 2, k + 3))
    A.maille('carreaux', V, F, v, angle=1)
    if lum:      # derrière les vitres : un fond clair et l'ombre des choses
        o = A.maille('fond-clair', [(a - .06, y + .12, c - .06), (b + .06, y + .12, c - .06), (b + .06, y + .12, d + .06), (a - .06, y + .12, d + .06)], [(0, 1, 2, 3)], lum); u = o.data.uv_layers.new(name='image'); u.data.foreach_set('uv', np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]).ravel())
def interieur(g=0, f=2.6, tons=((255, 206, 128), (222, 150, 74))):
    """Ce qu'on devine derrière une vitre d'atelier allumée : néons, poutres, cuves, tuyaux, le tout flou et chaud."""
    nom = f'interieur_{g}'
    if nom in A._M: return A._M[nom]
    from PIL import ImageFilter; r = np.random.default_rng(g + 40); W, H = 1024, 640; y = np.linspace(0, 1, H)[:, None, None]; a = np.array(tons[0]) * (1 - y) + np.array(tons[1]) * y; im = Image.fromarray(np.broadcast_to(a, (H, W, 3)).astype(np.uint8).copy()); d = ImageDraw.Draw(im); q = lambda t, k: tuple(int(v * k) for v in t)
    for _ in range(7): x = r.integers(0, W); w = r.integers(8, 34); d.rectangle((x, 0, x + w, H), fill=q(tons[1], r.uniform(.25, .7)))
    for _ in range(3): x = r.integers(0, W); w = r.integers(90, 190); h = r.integers(200, 420); d.rounded_rectangle((x, H - h, x + w, H + 60), 60, fill=q(tons[1], r.uniform(.30, .6))); d.rectangle((x + w * .2, H - h + 40, x + w * .3, H), fill=q(tons[0], .8))
    for _ in range(4): z = r.integers(90, 420); d.rectangle((0, z, W, z + r.integers(6, 18)), fill=q(tons[1], r.uniform(.2, .55)))
    im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im)
    for _ in range(4): x = r.integers(0, W - 200); z = r.integers(20, 110); d.rounded_rectangle((x, z, x + r.integers(140, 260), z + 16), 8, fill=(255, 246, 214))
    im = im.filter(ImageFilter.GaussianBlur(3)); p = os.path.join(L.TMP, nom + '.png'); im.save(p); m = L.matiere(nom, (0, 0, 0), .6, emi=(1, 1, 1), force=f); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'; m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); m['vif'] = 1; A._M[nom] = m; return m
def carreau_jauni(): return A.verre('verre_depoli', (1.0, .93, .74), .10)

# ---------------------------------------------------------------- fûts, caisses, palettes
def _fut(r=.198, h=.53, mat=None, col=None, g=0):
    I = mat or inox(sale=.45, rug=.23); w = .013; P = [(r - .055, .012, 'v'), (r - .012, 0, 'v'), (r - .002, .006), (r - .002, .050), (r - .020, .066), (r - .010, .085), (r - .002, .10), (r - .002, h * .30), (r + w, h * .335), (r - .002, h * .37), (r - .002, h * .63), (r + w, h * .665), (r - .002, h * .70), (r - .002, h - .10), (r - .010, h - .085), (r - .020, h - .066), (r - .002, h - .050), (r - .002, h - .008), (r - .010, h, 'v'), (r - .018, h - .006, 'v'), (r - .018, h - .055), (r - .060, h - .050), (.05, h - .030), (0, h - .030)]
    o = A.tour('fut', P, I, n=60, lis=3, deforme=bosses(.0022, 9, 11 + g)); attr(o, 'coule', lambda p: .2 + .3 * (p[:, 2] < .1)); a = r - .010
    for k in (0, PI):      # poignées découpées : on pose une lèvre sombre et son ourlet
        t = np.linspace(-.30, .30, 14); q = lambda z, rr: np.stack([rr * np.cos(t + k), rr * np.sin(t + k), 0 * t + z], 1); Pn = np.r_[q(h - .040, r - .0005), q(h - .016, r - .0005)[::-1]]; A.tube('ourlet', Pn, .0036, I, 8, True); m = len(t); v = np.r_[q(h - .040, r + .0006), q(h - .016, r + .0006)]; A.maille('jour', v, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], noir())
    A.tour('tete', [(0, h - .034, 'v'), (.034, h - .034, 'v'), (.034, h - .020, 'v'), (.030, h - .016), (.022, h - .014, 'v'), (.020, h - .022, 'v'), (0, h - .020, 'v')], piece(), n=32, lis=2); A.tour('capuchon', [(.029, h - .015, 'v'), (.029, h - .006), (.024, h - .003), (0, h - .002)], Q.matiere(f'capuchon{0 if col is None else 1}', col or (.42, .024, .018), tuple(x * .7 for x in (col or (.42, .024, .018))), .35, 'lisse', 60, .0002), n=28, lis=2)
    if col is not False:
        p = os.path.join(L.TMP, 'bandeau_fut.png'); im = Image.new('RGB', (2048, 400), (96, 14, 24)); d = ImageDraw.Draw(im); f = ImageFont.truetype(POL, 118); d.rectangle((0, 22, 2048, 36), (226, 184, 92)); d.rectangle((0, 364, 2048, 378), (226, 184, 92)); [d.text((1024 * i, 200), 'DOUZI AMBRÉE', (240, 226, 196), f, 'mm') for i in range(3)]; im.save(p); n = 96; a = np.linspace(-PI, PI, n + 1); rr = r - .002 + .0032; z0, z1 = h * .415, h * .585; v = np.concatenate([np.stack([rr * np.cos(a - PI / 2), rr * np.sin(a - PI / 2), 0 * a + z], 1) for z in (z0, z1)]); o = A.maille('bandeau', v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], A.peinte('bandeau_fut', p, .34, .0, .3, vieux=.6)); u = o.data.uv_layers.new(name='image'); q = np.empty(n * 4, np.int32); o.data.loops.foreach_get('vertex_index', q); u.data.foreach_set('uv', np.stack([(q % (n + 1)) / n, (q > n) * 1.0], 1).astype(np.float32).ravel())
@asset('fut-inox', 'futs', 'fût de bière en inox de 50 litres, bandeau Douzi Ambrée')
def _(): _fut()
@asset('fut-inox-petit', 'futs', 'petit fût de bière en inox de 20 litres')
def _(): _fut(.142, .46, col=(.45, .30, .04))
@asset('fut-perce', 'futs', 'fût en perce : tête de tirage, manomètre, tuyau de bière')
def _():
    _fut(); q = piece(); A.tour('tete-tirage', [(.032, .515, 'v'), (.036, .52), (.036, .56), (.026, .58), (.022, .66), (.012, .68), (0, .682)], q, n=34, lis=4); A.tube('levier', [(0, -.02, .60), (0, -.06, .605), (0, -.17, .63)], [.009, .008, .011], noir(), 14); P = A.courbe([(.02, 0, .67), (.05, .02, .76), (.17, .06, .80), (.26, .02, .62), (.25, -.06, .30), (.30, -.10, .06), (.36, -.22, .018), (.30, -.42, .012), (.10, -.46, .012)], 160); A.tube('biere', P, .0065, Q.matiere('tuyau_biere', (.50, .20, .03), (.36, .12, .012), .14, 'lisse', 40, .0001), 14); A.tube('gaz', A.courbe([(-.03, .0, .57), (-.12, .04, .60), (-.24, .10, .50), (-.25, .12, .10), (-.30, .22, .015), (-.18, .40, .012)], 120), .0055, noir(), 12); C.cadran(.026, (-.030, -.02, .575), nom='pression')
def _caisse(c, l=.40, p=.30, h=.29, nom='caisse', plein=True):
    """Casier de plastique : parois ajourées, poignées, cloisons, vingt bouteilles capsulées."""
    m = Q.matiere(f'casier_{nom}', c, tuple(x * .84 for x in c), .42, 'lisse', 70, .0004, var=.14, extra=lambda m, col, r, h_: (m.mix(m.math('MULTIPLY', m.arete(.004), .5), col, tuple(min(1, x * 1.5 + .08) for x in c)), r, h_)); e = .007; bay = lambda w, k: [[(x0, z0), (x1, z0), (x1, z1), (x0, z1)] for x0, x1, z0, z1 in k]
    lon = [(-.075, .075, .215, .250)] + [(x - .028, x + .028, .050, .165) for x in (-.155, -.078, 0, .078, .155)]; cot = [(-.055, .055, .210, .248)] + [(x - .026, x + .026, .050, .165) for x in (-.095, -.03, .03, .095)]
    pan = lambda w: [(-w / 2, .012), (w / 2, .012), (w / 2, h - .006), (-w / 2, h - .006)]
    for y, k in ((-p / 2 + e / 2, 0), (p / 2 - e / 2, 0)): A.contour('flanc', pan(l), e, m, (0, y, 0), ar=.0012, trous=[B.arrondi(np.array(q), .006, 3) if False else q[::-1] for q in bay(l, lon)])
    for x in (-l / 2 + e / 2, l / 2 - e / 2): A.contour('bout', pan(p - 2 * e), e, m, (x, 0, 0), (0, 0, PI / 2), ar=.0012, trous=[q[::-1] for q in bay(p, cot)])
    for z, d in ((h - .004, .010), (.182, .006), (.020, .009)): A.tube('jonc', cintre([(0, -p / 2, z), (l / 2, -p / 2, z), (l / 2, p / 2, z), (-l / 2, p / 2, z), (-l / 2, -p / 2, z), (0, -p / 2, z)], .012)[0][:-1], d * .62, m, 8, True)
    A.planche('fond', (l - .004, p - .004, .006), m, (0, 0, .012), ar=.001); ux, uy = l / 5, p / 4
    for i in range(1, 5): A.planche('cloison', (p - .016, .110, .003), m, (-l / 2 + i * ux, 0, .072), (PI / 2, 0, PI / 2), ar=.0005, jeu=0)
    for j in range(1, 4): A.planche('cloison', (l - .016, .110, .003), m, (0, -p / 2 + j * uy, .0715), (PI / 2, 0, 0), ar=.0005, jeu=0)
    if plein:
        b = [(.0001, 0), (.026, 0), (.0305, .004), (.0305, .140), (.028, .162), (.016, .192), (.0135, .205), (.0132, .243), (.0148, .245), (.0148, .252), (.012, .254)]; ve = Q.matiere('verre_brun', (.062, .021, .006), (.030, .010, .003), .07, 'lisse', 30, .0001, var=.04); O = [((-l / 2 + (i + .5) * ux, -p / 2 + (j + .5) * uy, .016), np.eye(3)) for i in range(5) for j in range(4)]; semer('bouteilles', rond(b, 20), O, ve, 40); a = np.arange(42) * TAU / 42; r = .0165 + .0012 * np.where(np.arange(42) % 2, 1, 0); v = np.r_[np.stack([r * np.cos(a), r * np.sin(a), 0 * a + .247], 1), np.stack([.0155 * np.cos(a), .0155 * np.sin(a), 0 * a + .254], 1), np.stack([.012 * np.cos(a), .012 * np.sin(a), 0 * a + .2565], 1)]; f = [(k * 42 + i, k * 42 + (i + 1) % 42, (k + 1) * 42 + (i + 1) % 42, (k + 1) * 42 + i) for k in range(2) for i in range(42)] + [tuple(range(84, 126))]; semer('capsules', (v, f), O, Q.matiere('capsule', (.52, .34, .07), (.40, .24, .04), .28, 'metal', 60, .0002, met=.9), 30)
    f = [(x, y) for x in (0,) for y in (0,)]; A.texte('douzi', 'DOUZI', .034, .0016, Q.matiere('encre_casier', (.80, .74, .60), (.70, .62, .46), .5, 'lisse'), (0, -p / 2 - .0006, .188), police=POL)
@asset('caisse-rouge', 'futs', 'casier rouge de vingt bouteilles')
def _(): _caisse((.44, .026, .020), nom='rouge')
@asset('caisse-bleue', 'futs', 'casier bleu de vingt bouteilles')
def _(): _caisse((.018, .085, .33), nom='bleu')
@asset('caisse-jaune-vide', 'futs', 'casier jaune, vide')
def _(): _caisse((.60, .32, .035), nom='jaune', plein=False)
def _palette(z=0):
    b = Q.bois('cageot', cire=.02, usure=1.0); R = A.R
    for y in np.linspace(-.35, .35, 5): A.planche('latte', (1.2, .098 + R.uniform(-.004, .004), .020), b, (R.uniform(-.004, .004), y, z + .132), ar=.003, jeu=.0016)
    for x in (-.53, 0, .53):
        A.planche('traverse', (.80, .095, .020), b, (x, 0, z + .111), (0, 0, PI / 2), ar=.003, jeu=.0014); A.planche('semelle', (.80, .095, .020), b, (x, 0, z + .011), (0, 0, PI / 2), ar=.003, jeu=.0014)
        for y in (-.35, 0, .35): A.planche('de', (.12, .095, .078), b, (x, y, z + .061), ar=.004, jeu=.001)
        boulons([(x + d, y + e, z + .1425) for y in np.linspace(-.35, .35, 5) for d, e in ((-.02, .015), (.02, -.015))], [(0, 0, 1)] * 10, .0034, rouille_()) if False else semer('clous', rond([(1, 0), (.9, .3), (.0001, .4)], 8), [((x + d, y + e, z + .1421), np.eye(3) * .0042) for y in np.linspace(-.35, .35, 5) for d, e in ((-.02, .015), (.02, -.015))], rouille_())
@asset('palette', 'futs', 'palette de bois fatiguée')
def _(): _palette()
@asset('palette-de-futs', 'futs', 'palette de dix fûts sur deux rangs, sangle bleue')
def _():
    _palette(); k = 0
    for j in range(2):
        for x, y in ((-.40, -.205), (0, -.205), (.40, -.205), (-.40, .205), (.40, .205)) if j == 0 else ((-.40, -.205), (0, -.205), (.40, -.205), (-.40, .205), (.40, .205)): 
            with au((x, y, .143 + j * .532), (0, 0, A.R.uniform(-.8, .8))): _fut(g=k); k += 1
    s = Q.matiere('sangle_bleue', (.020, .080, .26), (.012, .050, .17), .7, 'tissu', 200, .0008); z = .143 + .80; P = cintre([(0, -.411, z), (.605, -.411, z), (.605, .411, z), (-.605, .411, z), (-.605, -.411, z), (0, -.411, z)], .20)[0][:-1]; A.tube('sangle', P, 1, s, ferme=True, section=[(-.0016, -.022), (.0016, -.022), (.0016, .022), (-.0016, .022)]); A.planche('boucle', (.09, .055, .018), piece(), (.10, -.420, z), (PI / 2, 0, 0), ar=.004)
@asset('pile-de-caisses', 'futs', 'palette de casiers mélangés, rouge, bleu et jaune, un peu de travers')
def _():
    _palette(); R = A.R; T = [((.44, .026, .020), 'rouge'), ((.44, .026, .020), 'rouge'), ((.018, .085, .33), 'bleu'), ((.60, .32, .035), 'jaune')]; Hs = [4, 5, 5, 3, 5, 4]
    for i, (x, y) in enumerate([(x, y) for x in (-.405, 0, .405) for y in (-.205, .205)]):
        for j in range(Hs[i]):
            c, n = T[int(R.integers(4))]
            with au((x + R.uniform(-.006, .006), y * .78 + R.uniform(-.006, .006), .143 + j * .288), (0, 0, R.uniform(-.03, .03) + (PI if R.random() < .5 and y > 0 else 0))): _caisse(c, nom=n, plein=j == Hs[i] - 1 and i != 3)
@asset('diable-a-futs', 'futs', 'diable de brasseur chargé de deux fûts')
def _():
    b = acier((.020, .075, .20), .6, 'peinture_bleue'); I = piece(); al = -.42
    with au((0, .02, .13), (al, 0, 0)):
        for x in (-.17, .17): A.tube('montant', cintre([(x, .0, -.06), (x, .0, 1.16), (x, .20, 1.30)], .10)[0], .0165, b, 16); A.tube('grip', [(x, .12, 1.244), (x, .20, 1.30)], .021, noir(), 16)
        for z in (.10, .42, .74, 1.05): A.tube('traverse', cintre([(-.17, 0, z), (-.08, .035, z), (.08, .035, z), (.17, 0, z)], .06)[0], .012, b, 14)
        A.planche('bavette', (.40, .24, .007), b, (0, -.13, -.062), ar=.003)
        for j in range(2):
            with au((0, -.215, -.055 + j * .533), (0, 0, .3 + j)): _fut(g=j)
        A.tube('chaine', [(-.17, 0, .86), (-.23, -.20, .85), (0, -.43, .84), (.23, -.20, .85), (.17, 0, .86)], .006, I, 8) if False else A.tube('arceau', A.courbe([(-.17, 0, .80), (-.235, -.20, .80), (-.12, -.40, .80), (.12, -.40, .80), (.235, -.20, .80), (.17, 0, .80)], 50), .007, b, 10)
    A.tube('axe', [(-.26, .02, .13), (.26, .02, .13)], .012, I, 12)
    for x in (-.24, .24):
        A.tour('pneu', [(.075, -.035, 'v'), (.095, -.040), (.122, -.034), (.130, -.018), (.130, .018), (.122, .034), (.095, .040), (.075, .035, 'v')], noir(), (x, .02, .13), (0, PI / 2, 0), 60, 3); A.tour('jante', [(0, -.034), (.02, -.034, 'v'), (.025, -.012), (.060, -.012), (.077, -.030, 'v'), (.077, .030, 'v'), (.060, .012), (.025, .012), (.02, .034, 'v'), (0, .034)], b, (x, .02, .13), (0, PI / 2, 0), 44, 2)
    for x in (-.14, .14): A.planche('hauban', (.20, .035, .006), b, (x, .02, .20), (0, PI / 2 + .0, 0), ar=.002)
@asset('bac-de-ramassage', 'futs', 'grand bac rouge ajouré plein de morceaux de porc')
def _():
    m = Q.matiere('bac_rouge_us', (.34, .030, .022), (.29, .026, .019), .5, 'lisse', 60, .0006, var=.2); l, p, h = 1.2, 1.0, .72
    for y in (-p / 2, p / 2): A.contour('flanc', [(-l / 2, .12), (l / 2, .12), (l / 2, h), (-l / 2, h)], .022, m, (0, y, 0), ar=.004, trous=[[(x - .035, z), (x - .035, z + .15), (x + .035, z + .15), (x + .035, z)] for x in np.linspace(-.48, .48, 9) for z in (.18, .38)])
    for x in (-l / 2 + .011, l / 2 - .011): A.contour('bout', [(-p / 2 + .012, .12), (p / 2 - .012, .12), (p / 2 - .012, h), (-p / 2 + .012, h)], .022, m, (x, 0, 0), (0, 0, PI / 2), .004, [[(u - .035, z), (u - .035, z + .15), (u + .035, z + .15), (u + .035, z)] for u in np.linspace(-.36, .36, 7) for z in (.18, .38)])
    A.tube('jonc', cintre([(0, -p / 2, h), (l / 2, -p / 2, h), (l / 2, p / 2, h), (-l / 2, p / 2, h), (-l / 2, -p / 2, h), (0, -p / 2, h)], .04)[0][:-1], .024, m, 14, True); A.planche('fond', (l - .02, p - .02, .02), m, (0, 0, .13), ar=.003)
    for x in (-.45, 0, .45):
        for y in (-.36, 0, .36): A.planche('plot', (.16, .14, .12), m, (x, y, .06), ar=.012)
    v = Y._viande() if False else Q.matiere('porc_cru', (.60, .235, .185), (.74, .56, .46), .34, 'peau', 22, .0010, .5); R = A.R
    for i in range(26):
        x, y = R.uniform(-.44, .44), R.uniform(-.34, .34); s = R.uniform(.10, .17, 3) * [1.25, 1, .62]; g = 200 + i; A.sphere('piece-de-porc', tuple(s), v, (x, y, .56 + R.uniform(-.06, .08)), tuple(R.uniform(-.5, .5, 3) * [1, 1, 6]), 22, lambda q, g=g: q * (1 + .16 * A._bruit(q, 14, g) + .07 * A._bruit(q, 38, g + 1))[:, None])
    A.maille('dessous', [(-.58, -.48, .50), (.58, -.48, .50), (.58, .48, .50), (-.58, .48, .50)], [(0, 1, 2, 3)], v)

# ---------------------------------------------------------------- passerelles, échelles, charpente
def lisse_plinthe(a, b, m): a, b = np.asarray(a, float), np.asarray(b, float); profile('plinthe', a + [0, 0, .06], b + [0, 0, .06], m, .11, .006, .006) if False else A.planche('plinthe', (np.linalg.norm(b - a), .006, .11), m, tuple((a + b) / 2 + [0, 0, .06]), (0, 0, math.atan2(b[1] - a[1], b[0] - a[0])), ar=.001, jeu=.0015)
@asset('passerelle', 'acier', 'passerelle de caillebotis à deux garde-corps, module de 2 m')
def _():
    s, g = noirci(), gris(); w = .5
    for y in (-w, w): profile('longeron', (-1, y, -.09), (1, y, -.09), s, .16, .08, .008)
    for x in (-.96, 0, .96): profile('entretoise', (x, -w + .01, -.10), (x, w - .01, -.10), s, .10, .06, .007)
    caillebotis(-.998, .998, -w - .02, w + .02, 0.0, galva(.8))
    for y in (-w, w): garde([(-1, y, 0), (1, y, 0)], g, 1.05, 1.0, plinthe=False); lisse_plinthe((-1, y * 1.03, 0), (1, y * 1.03, 0), g)
@asset('passerelle-angle', 'acier', 'passerelle de caillebotis, angle droit')
def _():
    s, g = noirci(), gris(); w = .5
    for a, b in (((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))): profile('longeron', (*a, -.09), (*b, -.09), s, .16, .08, .008)
    caillebotis(-w - .02, w + .02, -w - .02, w + .02, 0.0, galva(.8)); garde([(-w, w, 0), (w, w, 0), (w, -w, 0)], g, 1.05, 1.0, plinthe=False); lisse_plinthe((-w, w * 1.03, 0), (w, w * 1.03, 0), g); lisse_plinthe((w * 1.03, -w, 0), (w * 1.03, w, 0), g)
@asset('passerelle-ronde', 'acier', 'passerelle circulaire qui ceinture une cuve de 2,3 m, plancher de caillebotis')
def _():
    s, g = noirci(), gris(); r0, r1, n = 1.20, 2.0, 24; a = np.arange(n) * TAU / n; k = lambda x, y: r0 < math.hypot(x, y) < r1; caillebotis(-r1, r1, -r1, r1, 0.0, galva(.8), .036, garde_=k)
    for r in (r0, r1): cercle('couronne', [(r - .005, -.13, 'v'), (r + .005, -.13, 'v'), (r + .005, .004, 'v'), (r - .005, .004, 'v')], s, n=60, lis=1)
    for t in a[::3]: c, d = math.cos(t), math.sin(t); profile('rayon', (r0 * c, r0 * d, -.09), (r1 * c, r1 * d, -.09), s, .10, .06, .007); A.contour('console', [(0, 0), (.78, 0), (.78, -.05), (.04, -.62), (0, -.62)], .010, s, (r0 * c, r0 * d, -.135), (0, 0, t), .002)
    b = np.arange(36) * TAU / 36; garde([(1.97 * math.cos(t), 1.97 * math.sin(t), 0) for t in b], g, 1.05, 1.0, True, plinthe=False); cercle('plinthe', [(r1 + .006, .006, 'v'), (r1 + .010, .006, 'v'), (r1 + .010, .115, 'v'), (r1 + .006, .115, 'v')], g, n=60, lis=1)
@asset('escalier-metal', 'acier', 'escalier d\'usine à marches de caillebotis : 3,5 m de haut')
def _():
    s, g = noirci(), gris(); h, n = 3.5, 18; l = n * .235; an = math.atan2(h, l)
    for y in (-.44, .44): profile('limon', (0, y, -.02), (l, y, h - .02), s, .22, .07, .008, type_='U')
    X = np.arange(-.10, .125, .034)
    for i in range(1, n + 1):
        x, z = i * l / n - .02, i * h / n - .0; semer('marche', boite(.0045, .85, .030), [((x + u, 0, z - .015), np.eye(3)) for u in X], galva(.8)); semer('marche', boite(.24, .006, .006), [((x, y, z - .004), np.eye(3)) for y in np.arange(-.40, .41, .10)], galva(.8)); A.planche('nez', (.85, .030, .034), g, (x - .115, 0, z - .017), (0, 0, PI / 2), ar=.003); [A.planche('joue', (.25, .055, .005), s, (x, y, z - .028), (PI / 2, 0, 0), ar=.001) for y in (-.428, .428)]
    for y in (-.47, .47):
        for i in range(5): u = (i + .15) / 4.3; A.tube('potelet', [(l * u, y, h * u - .05), (l * u, y, h * u + 1.0)], .020, g, 12)
        for d, r in ((1.0, .0212), (.52, .017)): A.tube('lisse', cintre([(-.10 if d == 1 else l * .035, y, h * (.0 if d == 1 else .035) + d - .06 + .0), (l * 1.0, y, h + d), (l + .30, y, h + d)], .15)[0], r, g, 14)
    A.planche('palier', (.94, .34, .012), s, (l + .15, 0, h - .006), (0, 0, PI / 2), ar=.002); [A.planche('platine', (.26, .16, .014), s, (0.02, y, -.007 + .014), ar=.002) for y in (-.44, .44)]
@asset('echelle-crinoline', 'acier', 'échelle murale à crinoline, module de 4 m')
def _(): g = gris(); echelle(4.0, g); C.pattes(3.9, g, d=.22); crinoline(3.95, g, .55)
@asset('charpente', 'acier', 'travée de charpente d\'acier contreventée : 4 m sur 3,5 m')
def _():
    s = noirci(); l, h = 4.0, 3.5
    for x in (-l / 2, l / 2): profile('poteau', (x, 0, .02), (x, 0, h), s, .22, .20, .011, up=(1, 0, 0)); A.planche('platine', (.40, .36, .022), s, (x, 0, .011), ar=.003); boulons([(x + a, b, .022) for a in (-.15, .15) for b in (-.13, .13)], [(0, 0, 1)] * 4, .014, rouille_())
    for z in (h - .12,): profile('poutre', (-l / 2 + .10, 0, z), (l / 2 - .10, 0, z), s, .24, .14, .010)
    for x, k in ((-l / 2 + .11, 1), (l / 2 - .11, -1)): A.planche('eclisse', (.22, .012, .14), s, (x + k * .06, -.02, h - .12), ar=.002); boulons([(x + k * a, -.027, h - .12 + b) for a in (.02, .09) for b in (-.045, .045)], [(0, -1, 0)] * 4, .010)
    c = (0, 0, h * .47)
    for x in (-1, 1):
        for z0 in (.25, h - .32): profile('croix', (x * (l / 2 - .14), x * z0 * 0 + (.012 if x > 0 else -.012), z0), (0, .012 if x > 0 else -.012, h * .47), s, .07, .07, .008, type_='L', up=(0, 1, 0))
    A.contour('gousset', [(.17 * math.cos(t), .17 * math.sin(t)) for t in np.arange(8) * TAU / 8 + PI / 8], .012, s, c, ar=.002); boulons([(a, -.007, h * .47 + b) for a in (-.09, .09) for b in (-.07, .07)], [(0, -1, 0)] * 4, .010)
    for x in (-1, 1):
        for z, k in ((.22, 1), (h - .30, -1)): A.contour('gousset', [(0, 0), (.30, 0), (0, .28 * k)][::k], .012, s, (x * (l / 2 - .115), 0, z - .06 * k), (0, 0, 0 if x < 0 else PI), .002)

# ---------------------------------------------------------------- le monte-charge
@asset('monte-charge-rails', 'acier', 'rails de monte-charge contre un mur, module de 3,5 m')
def _():
    s = noirci(); h = 3.5; gr = Q.matiere('acier_graisse', (.16, .155, .15), (.040, .036, .030), .26, 'metal', 90, .0004, met=.9)
    for x in (-.62, .62):
        k = np.sign(x); profile('guide', (x, -.30, 0), (x, -.30, h), s, .14, .08, .008, up=(0, 1, 0), type_='U') if k < 0 else profile('guide', (x, -.30, h), (x, -.30, 0), s, .14, .08, .008, up=(0, 1, 0), type_='U'); A.planche('chemin', (h, .05, .010), gr, (x - k * .012, -.30, h / 2), (PI / 2, -PI / 2, 0), ar=.001)
        profile('montant', (x, -.06, 0), (x, -.06, h), s, .07, .07, .007, up=(0, 1, 0), type_='L')
        for i in range(5): z = i * .7; A.tube('treillis', [(x, -.235, z + .04), (x, -.055, z + .35), (x, -.235, z + .66)], .010, s, 8, angle=60)
        for z in (.5, 1.9, 3.2): A.planche('console', (.30, .06, .010), s, (x, -.15, z), (0, 0, PI / 2), ar=.001); A.planche('platine', (.16, .16, .012), s, (x, -.006, z), (PI / 2, 0, 0), ar=.002); boulons([(x + a, -.012, z + b) for a in (-.055, .055) for b in (-.055, .055)], [(0, -1, 0)] * 4, .009, rouille_())
    for z in (.18, 1.35, 2.52): profile('traverse', (-.62, -.06, z), (.62, -.06, z), s, .07, .06, .007, type_='L')
    A.tube('cremaillere', [(0, -.075, 0), (0, -.075, h)], .02, gr, 12) if False else [A.tube('cable', [(x, -.28, 0), (x, -.28, h)], .0075, gr, 8) for x in (-.06, .06)]
@asset('monte-charge-cabine', 'acier', 'cabine de monte-charge grillagée, avec ses galets et sa barrière')
def _():
    s = noirci(); r = acier((.32, .16, .018), .8, 'jaune_usine', .45); w, d, h = .56, 1.05, 2.05; y0 = -.36
    for x in (-w, w):
        for y in (y0, y0 - d): profile('angle', (x, y, 0), (x, y, h), s, .05, .05, .006, up=(-np.sign(x), 0, 0) if (x < 0) == (y == y0) else (0, 1 if y != y0 else -1, 0), type_='L')
        for z in (.025, h * .5, h): profile('ceinture', (x, y0, z), (x, y0 - d, z), s, .05, .05, .006, type_='L')
    for y in (y0, y0 - d):
        for z in (.025, h): profile('ceinture', (-w, y, z), (w, y, z), s, .05, .05, .006, type_='L')
    A.planche('plancher', (2 * w, d, .012), galva(.9), (0, y0 - d / 2, .055), ar=.002); g = galva(.6); P = .06
    for x in (-w, w):      # grillage ondulé des côtés
        for i in range(int(d / P) + 1): A.tube('fil', [(x, y0 - i * P, .06), (x, y0 - i * P, h - .02)], .0022, g, 5) if False else None
        semer('fils', boite(.004, .004, h - .07), [((x, y0 - .02 - i * P, h / 2 + .02), np.eye(3)) for i in range(int(d / P))], g); semer('fils', boite(.004, d - .02, .004), [((x + .004, y0 - d / 2, .09 + i * P), np.eye(3)) for i in range(int((h - .12) / P))], g)
    semer('fils', boite(.004, .004, h - .07), [((-w + .03 + i * P, y0, h / 2 + .02), np.eye(3)) for i in range(int(2 * w / P))], g); semer('fils', boite(2 * w - .02, .004, .004), [((0, y0 + .004, .09 + i * P), np.eye(3)) for i in range(int((h - .12) / P))], g)
    for z in (.55, 1.05): A.tube('barriere', [(-w + .02, y0 - d - .03, z), (w - .02, y0 - d - .03, z)], .022, r, 14)
    A.tube('barriere', [(-w + .06, y0 - d - .03, .55), (w - .06, y0 - d - .03, 1.05)], .016, r, 12)
    for x in (-w, w):
        for z in (.30, 1.80): A.planche('porte-galet', (.14, .09, .012), s, (x * 1.0, y0 + .035, z), (0, 0, 0), ar=.002) ; A.tour('galet', [(0, -.018), (.045, -.018), (.050, -.010), (.050, .010), (.045, .018), (0, .018)], Q.matiere('acier_graisse', (.16, .155, .15), (.040, .036, .030), .26, 'metal', 90, .0004, met=.9), (x * 1.08, y0 + .062, z), (0, PI / 2, 0), 30, 2); A.tube('axe', [(x * .94, y0 + .062, z), (x * 1.08 + math.copysign(.026, x), y0 + .062, z)], .011, piece(), 14); A.planche('chape', (.10, .012, .11), s, (x * 1.0 + math.copysign(.012, x), y0 + .062, z), ar=.002)
    for y in (y0 - .10, y0 - d + .10): profile('chapeau', (-w, y, h + .05), (w, y, h + .05), s, .08, .05, .006)
    profile('chapeau', (0, y0, h + .12), (0, y0 - d, h + .12), s, .10, .07, .008); A.tour('attache', [(.035, 0, 'v'), (.04, .02), (.028, .06), (.020, .13), (.012, .15, 'v')], piece(), (0, y0 - d / 2 + .1, h + .16), n=26, lis=3); A.planche('toit', (2 * w, d, .003), g, (0, y0 - d / 2, h + .008), ar=.001)
    plaque(.42, .18, [('PORC MONTE', .36, .32), ('BIÈRE DESCEND', .30, .70)], (0, y0 - d - .058, .80), nom='plaque_monte', fond=(196, 152, 30), encre=(20, 18, 16))
@asset('monte-charge-treuil', 'acier', 'treuil de monte-charge : poulie, réducteur, moteur, sur sa poutre')
def _():
    s = noirci(); v = acier(C.VERTF, .5, 'peinture_verte', .38); gr = Q.matiere('acier_graisse', (.16, .155, .15), (.040, .036, .030), .26, 'metal', 90, .0004, met=.9)
    for y in (-.62, -.02): profile('poutre', (-1.0, y, .10), (1.0, y, .10), s, .20, .12, .010)
    for x in (-.96, .96): profile('traverse', (x, -.66, .10), (x, .02, .10), s, .16, .10, .009)
    A.planche('socle', (1.1, .74, .016), s, (.30, -.32, .208), ar=.003); zc = .56; R_ = .30
    with au((-.42, -.28, zc), (PI / 2, 0, 0)):
        cercle('jante', [(R_ - .05, -.05, 'v'), (R_, -.05, 'v'), (R_, -.036), (R_ - .020, -.026), (R_ - .020, -.012), (R_, 0), (R_ - .020, .012), (R_ - .020, .026), (R_, .036), (R_, .05, 'v'), (R_ - .05, .05, 'v')], gr, n=60, lis=2)
        for i in range(6): t = i * TAU / 6; e = np.array([math.cos(t), math.sin(t), 0]); A.tube('rayon', [e * .05, e * .15, e * (R_ - .04)], [.030, .022, .024], v, 12)
        A.tour('moyeu', [(0, -.09, 'v'), (.06, -.09), (.07, -.05), (.07, .05), (.06, .09), (0, .09, 'v')], v, n=32, lis=3)
    A.tube('arbre', [(-.42, -.62, zc), (-.42, .05, zc)], .030, gr, 20)
    for y in (-.56, -.0): A.contour('palier', [(-.13, 0), (.13, 0), (.08, .14), (.075, .38), (-.075, .38), (-.08, .14)], .09, v, (-.42, y, .20), ar=.010); A.tour('chapeau', [(0, .05), (.05, .05), (.062, .04), (.062, -.05, 'v'), (0, -.05, 'v')], v, (-.42, y, zc), (PI / 2, 0, 0), 30, 2)
    A.forme('reducteur', lambda p: np.maximum(_boite(p - [0, 0, 0], [.17, .14, .20], .05), -1e9), (-.24, -.21, -.27), (.24, .21, .27), .016, v, 5000); A.place(A.PIECES[-1], (.06, -.28, .42)); boulons([(.06 + a, -.425, .42 + b) for a in (-.11, 0, .11) for b in (-.14, .14)], [(0, -1, 0)] * 6, .010); 
    with au((.55, -.28, .46), (0, PI / 2, 0)):
        A.tour('moteur', [(0, -.33, 'v'), (.06, -.33), (.07, -.24), (.13, -.22, 'v'), (.13, .20, 'v'), (.115, .24), (0, .245)], v, n=44, lis=3); a = np.arange(32) * TAU / 32; semer('ailettes', boite(.022, .004, .36), [((.140 * math.cos(t), .140 * math.sin(t), -.01), np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])) for t in a], v)
    A.planche('patte', (.34, .30, .10), v, (.55, -.28, .27), ar=.008); A.planche('boite', (.14, .12, .07), v, (.55, -.28, .635), ar=.008)
    for y, k in ((-.30, -1), (-.26, 1)): A.tube('cable', [(-.42 + R_ - .012, y - .0, zc), (-.42 + R_ - .012, y, -.25)], .0075, gr, 8)
    A.tube('cable', np.stack([-.42 + (R_ - .012) * np.cos(np.linspace(0, PI, 40)), 0 * np.linspace(0, 1, 40) - .30, zc + (R_ - .012) * np.sin(np.linspace(0, PI, 40))], 1), .0075, gr, 8)
def _boite(p, d, r): q = np.abs(p) - (np.array(d) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r

# ---------------------------------------------------------------- cheminée, lampes, ventilation
@asset('cheminee-usine', 'usine', 'cheminée de tôle rivetée, encrassée, plate-forme et haubans : 14 m')
def _():
    r, h = .46, 14.0; m = acier((.085, .078, .070), .75, 'tole_cheminee', .62); s = noirci(); nv = 9
    for i in range(nv):
        a, b = h * i / nv, h * (i + 1) / nv; f = bosses(.005, 3.5, 80 + i); o = _ouvrir(A.tour('virole', [(r + .004 * (i % 2), z) for z in np.linspace(a, b, 5)], m, n=48, lis=4, deforme=f, alea=float(A.R.random()))); attr(o, 'rouil', lambda q: .35 * np.exp(-np.abs(q[:, 2] - b) / .2) + .45 * np.exp(-np.abs(q[:, 2] - a) / .15) + .2); attr(o, 'coule', lambda q: np.clip((q[:, 2] - h + 4) / 4, 0, 1) * .9 + .2); n = 26; t = np.arange(n) * TAU / n
        if i: o = cercle('bandeau', [(r + .003, a - .05, 'v'), (r + .012, a - .05, 'v'), (r + .012, a + .05, 'v'), (r + .003, a + .05, 'v')], m, n=48, lis=1); attr(o, 'rouil', lambda q: .6 + 0 * q[:, 0]); semer('rivets', rond([(1.2, -.1), (1.15, .2), (.8, .62), (.0001, .82)], 10), [((((r + .012) * math.cos(x), (r + .012) * math.sin(x), a + y)), base((math.cos(x), math.sin(x), 0)) * .011) for x in t for y in (-.027, .027)], m, 60)
    cercle('levre', [(r - .02, h - .10, 'v'), (r + .05, h - .10, 'v'), (r + .05, h - .06), (r + .03, h, 'v'), (r - .02, h, 'v')], m, n=48, lis=2); cercle('dedans', [(r - .02, h - .02, 'v'), (r - .012, h - 1.2, 'v'), (r - .02, h - 1.2, 'v')], Q.matiere('suie', (.012, .011, .010), (.020, .018, .016), .95, 'pierre', 120, .001), n=40, lis=1); cercle('assise', [(r - .02, 0, 'v'), (r + .22, 0, 'v'), (r + .22, .03, 'v'), (r + .02, .035, 'v')], s, n=48, lis=1); boulons(C.rang(12, r + .15, .031), [(0, 0, 1)] * 12, .016, rouille_())
    for i in range(12): t = i * TAU / 12 + PI / 12; A.contour('gousset', [(0, 0), (.17, 0), (.03, .34), (0, .34)], .012, s, ((r + .003) * math.cos(t), (r + .003) * math.sin(t), .030), (0, 0, t), .002)
    z = 9.4; g = gris(); k = lambda x, y: r + .03 < math.hypot(x, y) < 1.12; caillebotis(-1.12, 1.12, -1.12, 1.12, z, galva(.9), .05, garde_=k); cercle('rive', [(1.115, z - .10, 'v'), (1.125, z - .10, 'v'), (1.125, z + .10, 'v'), (1.115, z + .10, 'v')], s, n=48, lis=1); garde([(1.09 * math.cos(t), 1.09 * math.sin(t), z) for t in np.arange(22) * TAU / 22], g, 1.05, 1.0, True, plinthe=False)
    for i in range(6): t = i * TAU / 6; A.contour('console', [(0, 0), (.66, 0), (.66, -.06), (.03, -.62), (0, -.62)], .012, s, (r * math.cos(t), r * math.sin(t), z - .035), (0, 0, t), .002)
    with au((0, -r - .22, 0)): echelle(z + 1.0, g, .38); [A.planche('patte', (.24, .04, .008), g, (x, .12, q), (0, 0, PI / 2), ar=.002) for q in np.arange(.8, z, 1.7) for x in (-.18, .18)]; crinoline(z - .2, g, 2.4, .38, .34, .9)
    for i in range(3): t = i * TAU / 3 + .5; c, d = math.cos(t), math.sin(t); A.contour('oreille', [(0, -.06), (.12, -.03), (.12, .03), (0, .06)], .014, s, ((r + .01) * c, (r + .01) * d, 12.3), (0, 0, t), .002)
    cercle('collier', [(r + .003, 12.2, 'v'), (r + .016, 12.2, 'v'), (r + .016, 12.4, 'v'), (r + .003, 12.4, 'v')], s, n=48, lis=1)
@asset('lampe-sodium', 'usine', 'lampe d\'usine au sodium sur bras, lumière orange')
def _():
    g = gris(); A.planche('platine', (.16, .11, .010), g, (0, -.005, .0), (PI / 2, 0, PI / 2) if False else (0, PI / 2, PI / 2), ar=.002); boulons([(x, -.010, z) for x in (-.035, .035) for z in (-.055, .055)], [(0, -1, 0)] * 4, .008); A.tube('bras', cintre([(0, -.01, 0), (0, -.22, .10), (0, -.62, .22), (0, -.80, .22)], .16)[0], .019, g, 14); A.tour('abat-jour', [(.030, .13, 'v'), (.055, .12), (.070, .04), (.16, -.03), (.235, -.065, 'v'), (.242, -.075, 'v'), (.232, -.072, 'v'), (.155, -.040), (.062, .028), (.02, .03, 'v')], acier((.045, .115, .085), .6, 'email_vert', .26), (0, -.80, .12), n=48, lis=4); o = A.sphere('ampoule', (.062, .062, .085), lueur('sodium', (1, .43, .075), 26), (0, -.80, .075), n=24); n = 10
    for i in range(n): t = i * TAU / n; A.tube('panier', [(.205 * math.cos(t), -.80 + .205 * math.sin(t), .055), (.17 * math.cos(t), -.80 + .17 * math.sin(t), -.03), (.05 * math.cos(t), -.80 + .05 * math.sin(t), -.075)], .0026, piece(), 6)
    with au((0, -.80, -.075)): anneau('panier', .05, .003, piece(), 0, 30, 6)
    with au((0, -.80, -.028)): anneau('panier', .17, .003, piece(), 0, 48, 6)
@asset('hublot-etanche', 'usine', 'hublot étanche grillagé, allumé')
def _():
    g = gris(); el = lambda a, b, n=40: [(a * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .75, math.sin(t))) for t in np.arange(n) * TAU / n]; A.contour('socle', el(.125, .082), .045, g, (0, -.0225, 0), ar=.006); A.contour('cadre', el(.122, .079), .022, g, (0, -.060, 0), ar=.006, trous=[el(.098, .057)[::-1]]); A.sphere('verre', (.100, .050, .058), lueur('hublot', (1, .60, .22), 7), (0, -.050, 0), n=30)
    for x in (-.05, 0, .05): A.tube('grille', A.courbe([(x, -.070, -.066), (x, -.108, -.040), (x, -.118, 0), (x, -.108, .040), (x, -.070, .066)], 26), .0036, g, 8)
    A.tube('grille', A.courbe([(-.108, -.070, 0), (-.075, -.104, 0), (0, -.121, 0), (.075, -.104, 0), (.108, -.070, 0)], 30), .0036, g, 8); boulons([(x * .098, -.071, z * .060) for x in (-1, 1) for z in (-1, 1)], [(0, -1, 0)] * 4, .005); A.tube('cable', A.courbe([(0, -.02, .075), (0, -.02, .16), (.02, -.014, .30), (.02, -.010, .50)], 40), .007, noir(), 10); A.tour('presse', [(.013, .07, 'v'), (.014, .09), (.009, .11, 'v')], noir(), (0, -.02, 0), n=20, lis=2)
@asset('tube-fluorescent', 'usine', 'réglette fluorescente jaunie de 1,3 m, à deux tubes')
def _():
    w = acier((.52, .50, .42), .5, 'tole_creme', .4); A.contour('reglette', [(-.05, 0), (.05, 0), (.085, -.035), (.085, -.042), (.045, -.040), (.03, -.060), (-.03, -.060), (-.045, -.040), (-.085, -.042), (-.085, -.035)][::-1], 1.28, w, (0, 0, 0), (0, 0, PI / 2), .0015)
    for y in (-.055, .055):
        A.tube('tube', [(-.585, y, -.075), (.585, y, -.075)], .0165, lueur('neon', (1, .74, .34), 9), 18)
        for x in (-.60, .60): A.tube('culot', [(x - .018, y, -.075), (x + .018, y, -.075)], .017, piece(), 18); A.planche('douille', (.05, .035, .012), w, (x + math.copysign(.024, x), y, -.060), (0, PI / 2, 0), ar=.003)
    for x in (-.4, .4): A.tube('suspente', [(x, 0, 0), (x, 0, .35)], .003, piece(), 8)
@asset('extracteur-toit', 'usine', 'extracteur de toiture à chapeau, sur costière')
def _():
    g = galva(.9); s = .42; b = beton(); o = mur(2 * s, .32, ep=2 * s, joints=False, mat=b); A.place(o, (0, -s, 0)); A.planche('solin', (2 * s + .06, 2 * s + .06, .012), g, (0, 0, .33), ar=.002); cercle('fut', [(.30, .33, 'v'), (.30, .70, 'v'), (.33, .72), (.33, .74, 'v'), (.29, .74, 'v'), (.29, .33, 'v')], g, n=48, lis=1); o = A.tour('chapeau', [(.56, .82, 'v'), (.57, .83), (.55, .87), (.36, 1.02), (.12, 1.08), (0, 1.085)], g, n=56, lis=4, deforme=bosses(.004, 5, 3)); attr(o, 'rouil', lambda p: .25 + .3 * A._bruit(p, 5, 4)); anneau('jonc', .56, .010, g, .825, 96)
    for i in range(4): t = i * TAU / 4 + .4; A.planche('patte', (.24, .035, .005), g, (.335 * math.cos(t), .335 * math.sin(t), .80), (0, PI / 2, t), ar=.001); boulons([(.34 * math.cos(t), .34 * math.sin(t), .71)], [(math.cos(t), math.sin(t), 0)], .006)
    A.tour('noir', [(0, .72, 'v'), (.285, .72, 'v'), (.285, .725, 'v'), (0, .725, 'v')], Q.matiere('suie', (.012, .011, .010), (.020, .018, .016), .95, 'pierre', 120, .001), n=30, lis=1)
@asset('armoire-electrique', 'usine', 'armoire électrique de commande des pompes, boutons et voyants')
def _():
    c = acier((.255, .27, .26), .45, 'tole_grise', .42); w, d, h = .80, .32, 1.75; A.planche('caisse', (h, w, d), c, (0, -d / 2 - .01, h / 2 + .10), (PI / 2, -PI / 2, 0), ar=.008); A.planche('socle', (w - .04, d - .04, .10), noirci(), (0, -d / 2 - .01, .05), ar=.003); y = -d - .012
    for x in (-w / 4, w / 4): A.planche('porte', (h - .06, w / 2 - .022, .018), c, (x, y - .006, h / 2 + .10), (PI / 2, -PI / 2, 0), ar=.005); [A.tube('gond', [(math.copysign(w / 2 - .014, x), y - .014, z - .04), (math.copysign(w / 2 - .014, x), y - .014, z + .04)], .008, piece(), 12) for z in (.35, 1.0, 1.65)]
    A.tour('poignee', [(0, 0, 'v'), (.026, 0), (.026, .012), (.016, .018), (.014, .034), (0, .036)], piece(), (.035, y - .015, 1.0), (PI / 2, 0, 0), 26, 2); A.planche('levier', (.13, .020, .012), piece(), (.035, y - .045, .955), (0, PI / 2, 0), ar=.004); co = {'r': (.46, .02, .015), 'v': (.02, .26, .06), 'j': (.62, .36, .02), 'n': (.02, .02, .022)}
    for i, k in enumerate('rvjrvv'):
        x, z = -.29 + (i % 3) * .10, 1.55 - (i // 3) * .12; cercle('bague', [(.022, 0, 'v'), (.029, 0), (.028, .010), (.021, .012, 'v')], piece(), (x, y - .015, z), (PI / 2, 0, 0), 28, 2); A.sphere('voyant', (.021, .021, .016), lueur('voyant_' + k, co[k], 3.0) if i in (1, 3, 4) else Q.matiere('bouton_' + k, co[k], tuple(t * .7 for t in co[k]), .25, 'lisse'), (x, y - .024, z), (PI / 2, 0, 0), 20)
    A.tour('arret', [(.0, .035), (.030, .032), (.036, .020), (.030, .010), (.016, .008), (.016, 0, 'v')][::-1], Q.matiere('bouton_r', co['r'], tuple(t * .7 for t in co['r']), .25, 'lisse'), (-.20, y - .016, 1.24), (PI / 2, 0, 0), 30, 3); A.tour('fond-arret', [(0, .001, 'v'), (.052, .001, 'v'), (.052, .004, 'v'), (0, .004, 'v')], Q.matiere('bouton_j', co['j'], tuple(t * .7 for t in co['j']), .3, 'lisse'), (-.20, y - .013, 1.24), (PI / 2, 0, 0), 36, 1)
    C.cadran(.055, (.20, y - .012, 1.42), nom='ampere', titre='POMPES', unite='A', val=42, mx=100, rouge=80); plaque(.26, .075, [('POMPES · NIVEAU −1', .46, .52)], (-.20, y - .022, 1.70), nom='plaque_armoire'); plaque(.15, .13, [('DANGER', .26, .30), ('NE PAS LÉCHER', .15, .66)], (.20, y - .022, 1.15), nom='plaque_danger', fond=(222, 172, 24), encre=(18, 16, 14))
    semer('ouies', boite(.22, .012, .010), [((x, y - .016, .28 + j * .032), np.array([[1, 0, 0], [0, .8, -.6], [0, .6, .8]])) for x in (-.2, .2) for j in range(8)], c)
    for x in (-.25, -.12, .05, .22): A.tube('gaine', A.courbe([(x, -d / 2, h + .09), (x, -d / 2, h + .35), (x + .02, -.06, h + .55), (x + .02, -.03, h + .95)], 40), .020 + .0016 * np.sin(np.arange(40) * 2.3), noir(), 14)

# ---------------------------------------------------------------- le porc suspendu
def _porc(g=0, teinte=0):
    """Un porc entier échaudé, pendu par les pattes arrière, tête en bas. Crochet à z = 0, 1,75 m de haut."""
    v = Q.matiere(f'couenne_rose{teinte}', ((.74, .400, .315), (.78, .49, .40), (.70, .34, .255))[teinte], ((.80, .54, .43), (.70, .37, .29), (.78, .47, .37))[teinte], .40, 'peau', 9, .0012, .6); k = A.smin; sc = 1.0
    def f(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); e = A.ellipse; c = A.capsule; t = e(p, (0, .02, -.72), (.205, .175, .40)); t = k(t, e(p, (0, .0, -.98), (.175, .165, .22)), .10); t = k(t, e(q, (.095, .02, -.42), (.115, .140, .22)), .08); t = k(t, c(q, (.10, .01, -.36), (.125, .0, -.14), .072, .038), .07); t = k(t, c(q, (.125, 0, -.14), (.13, -.01, -.02), .034, .030), .03)
        t = k(t, c(q, (.135, -.06, -1.00), (.185, -.13, -1.22), .056, .032), .05); t = k(t, c(q, (.185, -.13, -1.22), (.180, -.10, -1.36), .029, .030), .02); t = k(t, c(p, (0, .02, -1.12), (0, .0, -1.28), .115, .100), .08); h = e(p, (0, -.01, -1.36), (.118, .122, .135)); h = k(h, c(p, (0, -.035, -1.44), (0, -.065, -1.60), .070, .050), .05); h = np.minimum(h, np.maximum(c(p, (0, -.066, -1.60), (0, -.072, -1.632), .058, .060), np.abs(p[:, 2] + 1.62) - .022)); t = k(t, h, .05)
        t = k(t, e(q, (.128, .03, -1.44), (.022, .060, .125)), .02); t = np.maximum(t, -e(p, (0, -.185, -.70), (.014, .05, .30)) * .8); t = np.maximum(t, -e(q, (.020, -.07, -1.648), (.011, .015, .016))); t = np.maximum(t, -e(q, (.066, -.128, -1.42), (.016, .012, .006)))
        return t + .0016 * A._bruit(p, 22, 9 + g) + .0010 * A._bruit(p, 60, 19 + g)
    o = A.forme('porc', f, (-.27, -.24, -1.68), (.27, .26, .06), .012, v, 7000, 80); I = piece()
    for x in (-.13, .13): A.tube('crochet', A.courbe([(x * .5, -.0, .16), (x * .8, 0, .10), (x, -.0, .04), (x, -.03, -.02), (x, .0, -.06), (x, .035, -.03)], 40), .0062, I, 10)
    A.tube('palonnier', [(-.17, 0, .15), (.17, 0, .15)], .010, I, 12); A.tube('esse', A.courbe([(0, 0, .15), (.022, 0, .19), (0, 0, .23), (-.02, 0, .26), (0, 0, .29)], 26), .007, I, 10)
    for x in (-.13, .13): [A.sphere('onglon', (.013, .018, .028), Q.matiere('corne', (.20, .15, .105), (.10, .072, .050), .4, 'lisse', 80, .0004), (x + d, -.01, -.0), n=14) for d in (-.015, .015)]
    for x in (-.135, .135): [A.sphere('onglon', (.013, .018, .026), Q.matiere('corne', (.20, .15, .105), (.10, .072, .050), .4, 'lisse', 80, .0004), (x * 1.33 + d, -.100, -1.385), n=14) for d in (-.014, .014)]
@asset('porc-suspendu', 'usine', 'porc entier suspendu par les pattes arrière, prêt à sécher')
def _(): _porc()
@asset('rail-de-porcs', 'usine', 'rail de séchoir avec cinq porcs suspendus, module de 2,6 m')
def _():
    s = noirci(); profile('rail', (-1.3, 0, .38), (1.3, 0, .38), s, .10, .06, .007); R = A.R
    for x in (-1.15, 1.15): A.tube('suspente', [(x, 0, .42), (x, 0, .80)], .011, s, 10); A.planche('platine', (.14, .14, .010), s, (x, 0, .80), ar=.002)
    for i in range(5):
        x = -1.04 + i * .52 + R.uniform(-.02, .02)
        with au((x, 0, .02 + R.uniform(-.01, .01)), (R.uniform(-.04, .04), R.uniform(-.03, .03), R.uniform(-.5, .5))): _porc(i, i % 3)
        A.planche('chariot', (.10, .09, .05), piece(), (x, 0, .325), ar=.006); [A.tour('galet', [(0, -.010), (.026, -.010), (.026, .010), (0, .010)], piece(), (x, y, .352), (PI / 2, 0, 0), 24, 1) for y in (-.042, .042)]

# ---------------------------------------------------------------- les façades de béton, en modules de 4 m sur 3,5 m
LM, HM = 4.0, 3.5
def rives(m=None):      # le joint sombre entre deux panneaux
    pass
def fers(g, n=3):      # des fers qui affleurent et rouillent : quelques taches
    r = np.random.default_rng(g); K = [(r.uniform(-1.8, 1.8), r.uniform(.8, 3.3), r.uniform(.03, .10)) for _ in range(n)]
    return lambda p: sum(np.exp(-((p[:, 0] - x) / w) ** 2) * np.where(p[:, 2] <= z, np.exp(-(z - p[:, 2]) / .55), np.exp(-((p[:, 2] - z) / .06) ** 2)) for x, z, w in K)
@asset('facade-pleine', 'facades', 'façade de béton banché, module plein de 4 m sur 3,5 m')
def _(): mur(LM, HM, g=1, rouil=fers(3, 4))
@asset('facade-pleine-2', 'facades', 'façade de béton banché, module plein aux ancrages rouillés et à la descente d\'eau')
def _():
    mur(LM, HM, g=8, rouil=lambda p: fers(5, 5)(p) + .8 * np.exp(-((p[:, 0] - 1.35) / .07) ** 2) * (p[:, 2] < 2.6)); g = galva(1.0); A.tube('descente', [(1.45, -.085, 0), (1.45, -.085, HM)], .052, g, 26, bouts=False)
    for z in (.02, 1.75, HM - .10): cercle('manchon', [(.052, z, 'v'), (.060, z, 'v'), (.060, z + .08, 'v'), (.052, z + .08, 'v')], g, (1.45, -.085, 0), n=30, lis=1)
    for z in (.7, 2.6): bague((1.45, -.085, z), (0, 0, 1), .056, .006, noirci()); A.planche('patte', (.09, .03, .006), noirci(), (1.45, -.03, z), (0, 0, PI / 2), ar=.001)
    for x, z in ((-1.2, 2.5), (-1.2, .9), (-.3, 2.5), (-.3, .9)): A.tour('ancrage', [(0, 0, 'v'), (.055, 0, 'v'), (.055, .010, 'v'), (0, .012, 'v')], rouille_(), (x, .002, z), (PI / 2, 0, 0), 26, 1); A.tube('tige', [(x, 0, z), (x, -.07, z)], .010, rouille_(), 10)
def _petite(lum, g, casse=(), x=0.0, l=1.25, z=1.10, h=1.35, nx=4, nz=4, **k):
    a, b = x - l / 2, x + l / 2; mur(LM, HM, [(a, b, z, z + h)], g=g, rouil=lambda p: .55 * np.exp(-((p[:, 0] - a) / .05) ** 2) * (p[:, 2] < z) * np.exp(-(z - p[:, 2]) / .5) + .5 * np.exp(-((p[:, 0] - b) / .05) ** 2) * (p[:, 2] < z) * np.exp(-(z - p[:, 2]) / .7)); appui(a, b, z)
    fenetre(a, b, z, z + h, nx, nz, vitre=carreau_jauni() if lum else None, lum=interieur(g) if lum else None, casse=casse)
@asset('facade-fenetre', 'facades', 'façade de béton, fenêtre d\'atelier à petits carreaux, éteinte')
def _(): _petite(False, 2, ((2, 3),))
@asset('facade-fenetre-allumee', 'facades', 'façade de béton, fenêtre d\'atelier allumée')
def _(): _petite(True, 4)
@asset('facade-deux-fenetres', 'facades', 'façade de béton, deux petites fenêtres dont une allumée')
def _():
    mur(LM, HM, [(-1.45, -.55, 1.2, 2.3), (.55, 1.45, 1.2, 2.3)], g=6, rouil=fers(8, 2))
    for a, b, l in ((-1.45, -.55, 0), (.55, 1.45, 1)): appui(a, b, 1.2); fenetre(a, b, 1.2, 2.3, 3, 3, vitre=carreau_jauni() if l else None, lum=interieur(6) if l else None)
@asset('facade-verriere', 'facades', 'façade de béton, longue verrière d\'atelier allumée')
def _():
    a, b, z, h = -1.75, 1.75, 1.0, 1.9; mur(LM, HM, [(a, b, z, z + h)], g=9, rouil=fers(9, 2)); appui(a, b, z); fenetre(a, b, z, z + h, 10, 5, vitre=carreau_jauni(), lum=interieur(9), casse=((3, 4), (7, 1)))
    for i in (4, 5):      # deux ouvrants basculés
        pass
@asset('facade-loggia', 'facades', 'façade de béton ouverte sur un séchoir, garde-corps et dalle')
def _():
    a, b, z, h = -1.7, 1.7, .55, 2.45; mur(LM, HM, [(a, b, z, z + h)], g=12, rouil=lambda p: .7 * np.exp(-np.abs(p[:, 2] - z) / .35) * (p[:, 2] < z) * (A._bruit(p, 6, 3) > .2)); bt = betonb(); d = 2.0
    for q, t in ((((-.02 + a, .28, z), (b + .02, .28, z), (b + .02, d, z), (a - .02, d, z)), 0), (((a - .02, .28, z + h), (a - .02, d, z + h), (b + .02, d, z + h), (b + .02, .28, z + h)), 0), (((a - .001, .28, z), (a - .001, d, z), (a - .001, d, z + h), (a - .001, .28, z + h)), 0), (((b + .001, .28, z), (b + .001, .28, z + h), (b + .001, d, z + h), (b + .001, d, z)), 0), (((a, d, z), (b, d, z), (b, d, z + h), (a, d, z + h)), 0)):
        P = np.array(q, float); u = np.linspace(0, 1, 15)[None, :, None]; w = np.linspace(0, 1, 15)[:, None, None]; v = ((P[0] * (1 - u) + P[1] * u) * (1 - w) + (P[3] * (1 - u) + P[2] * u) * w).reshape(-1, 3); A.maille('dedans', v, [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(14) for j in range(14)], bt, repere=v)
    g = gris(); garde([(a + .04, .10, z), (b - .04, .10, z)], g, 1.0, 1.1, plinthe=False); s = noirci(); profile('rail', (a, .55, z + h - .10), (b, .55, z + h - .10), s, .10, .06, .007); profile('rail', (a, 1.25, z + h - .10), (b, 1.25, z + h - .10), s, .10, .06, .007)
    for x in (-.9, .9): A.tube('lampe', [(x - .35, .9, z + h - .06), (x + .35, .9, z + h - .06)], .020, lueur('neon_orange', (1, .52, .16), 14), 14)
@asset('facade-porte', 'facades', 'façade de béton, porte coulissante d\'usine sur son rail, éclairage étanche')
def _():
    a, b, h = -1.2, 1.0, 2.55; mur(LM, HM, [(a, b, 0, h)], g=15, rouil=fers(11, 3)); c = acier((.055, .105, .085), .8, 'porte_verte', .46); s = noirci(); y = -.075; x0 = .28
    ondulee('porte', b - a + .16, h - .02, c, .10, .012, courbe=lambda v: v + [x0 - .1 + .5 * 0, y, .02], g=2)
    for z in (.08, 1.30, h - .06): A.planche('traverse', (b - a + .18, .10, .012), c, (x0 - .1, y - .020, z), (PI / 2, 0, 0), ar=.002)
    for x in (x0 - .1 - (b - a) / 2 - .06, x0 - .1 + (b - a) / 2 + .06): A.planche('montant', (h - .02, .10, .012), c, (x, y - .022, h / 2 + .01), (PI / 2, -PI / 2, 0), ar=.002)
    profile('rail', (-1.75, -.06, h + .14), (1.95, -.06, h + .14), s, .10, .05, .007, type_='U'); [A.planche('chape', (.24, .06, .010), s, (x, y - .03, h + .06), (0, PI / 2, PI / 2), ar=.002) for x in (-.55, .90)]; [A.tour('galet', [(0, -.012), (.05, -.012), (.05, .012), (0, .012)], piece(), (x, y + .0, h + .15), (PI / 2, 0, 0), 28, 1) for x in (-.55, .90)]
    A.tube('poignee', cintre([(-.82, y - .03, 1.0), (-.82, y - .10, 1.0), (-.82, y - .10, 1.4), (-.82, y - .03, 1.4)], .04)[0], .012, piece(), 12); A.maille('noir', [(a, .25, 0), (b, .25, 0), (b, .25, h), (a, .25, h)], [(0, 1, 2, 3)], Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001))
    plaque(.46, .24, [('QUAI 3', .46, .36), ('FÛTS VIDES', .22, .76)], (1.67, -.02, 1.75), nom='plaque_quai', fond=(28, 58, 96), encre=(232, 228, 214))
@asset('corniche-beton', 'facades', 'couronnement de façade : acrotère de béton et couvertine de zinc, 4 m')
def _():
    mur(LM, .62, g=21, ep=.30, joints=True, pas=.05, sale=lambda p: .5 + 0 * p[:, 0]); o = A.planche('couvertine', (LM, .40, .004), galva(1.0), (0, .15, .628), ar=.001); 
    for y in (-.050, .350): A.planche('retombee', (LM, .06, .003), galva(1.0), (0, y, .600), (PI / 2, 0, 0), ar=.0005)
    for x in (-1.0, 1.0): A.tube('joint', [(x, -.052, .632), (x, .352, .632)], .006, galva(1.0), 8)
@asset('bandeau-beton', 'facades', 'bandeau de plancher en saillie, coulures et lichens, 4 m')
def _(): o = A.planche('bandeau', (LM, .52, .22), beton(), (0, .10, .11), ar=.015, jeu=.003, coupes=40); attr(o, 'coule', lambda p: .55 + .3 * A._bruit(p, 3, 1)); attr(o, 'rouil', lambda p: .5 * (A._bruit(p, 2, 7) > .9))
@asset('toit-plat', 'facades', 'terrasse d\'usine : étanchéité rapiécée, relevés, flaque, 4 m sur 4 m')
def _():
    n = 90; x = np.linspace(-2, 2, n); X, Yy = np.meshgrid(x, x); P = np.stack([X.ravel(), Yy.ravel(), 0 * X.ravel()], 1); P[:, 2] = .012 * A._bruit(P, 1.4, 3) + .004 * A._bruit(P, 6, 4); m = Q.matiere('bitume_toit', (.088, .084, .078), (.052, .050, .047), .82, 'pierre', 60, .0014, extra=lambda m, c, r, h: (m.mix(m.math('MULTIPLY', m.seuil(m.bruit(m.rep(), 1.3, 7, .66), .52, .64), .7), c, (.17, .165, .125)), m.math('SUBTRACT', r, m.math('MULTIPLY', m.seuil(m.bruit(m.rep(), .8, 5, .5), .56, .60), .55)), h)); A.maille('etancheite', P, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], m, repere=P, angle=60)
    for i in range(1, 4): y = -2 + i; A.planche('lé', (4.0, .11, .005), m, (0, y, .012 * 0 + .010), ar=.002, jeu=.004, coupes=60)
    for a, b, l, w, t in ((-.9, .5, .8, .55, .2), (1.1, -1.2, .6, .7, -.3), (.4, 1.3, .9, .4, .05)): A.planche('rustine', (l, w, .010), Q.matiere('rustine', (.045, .044, .044), (.030, .030, .030), .55, 'pierre', 90, .001), (a, b, .018), (0, 0, t), ar=.004, jeu=.004)
    cercle('evacuation', [(.11, .0, 'v'), (.15, .0, 'v'), (.15, .02), (.11, .025, 'v')], galva(1.0), (-1.3, -1.2, .012), n=40, lis=2); A.tour('crapaudine', [(.10, .02), (.10, .09), (.06, .14), (0, .15)], galva(1.0), (-1.3, -1.2, 0), n=16, lis=2)
    R = A.R; semer('gravillons', reunir(rond([(.0001, 0), (.9, .3), (.7, .9), (.0001, 1.1)], 6)), [((*(q_ := R.normal(-1.0, .8, 2).clip(-1.95, 1.95)), P[np.argmin((P[:, 0] - q_[0]) ** 2 + (P[:, 1] - q_[1]) ** 2), 2] + .001), base(R.normal(0, 1, 3) + [0, 0, 1.5]) * R.uniform(.004, .010)) for _ in range(500)], Q.matiere('gravier', (.30, .28, .24), (.17, .16, .14), .85, 'pierre', 200, .001), 80)

# ---------------------------------------------------------------- galeries, auvents, tôles
@asset('galerie-vitree', 'facades', 'galerie vitrée d\'usine, allumée, allège de tôle ondulée : 4 m')
def _():
    s = noirci(); g = galva(1.0); l, p = 4.0, 1.9; h0, h1 = .95, 2.35
    for y in (0, p):
        for x in np.linspace(-l / 2, l / 2, 5): profile('montant', (x, y, 0), (x, y, h1 + .05), s, .08, .06, .007, up=(1, 0, 0))
        for z in (.02, h0, h1): profile('lisse', (-l / 2, y, z), (l / 2, y, z), s, .09, .06, .007)
        o = ondulee('allege', l, h0 - .02, g, .076, .009, courbe=lambda v, y=y: v + [0, y - .055 if y == 0 else y + .055, .0], g=int(y)); attr(o, 'rouil', lambda q: .75 * np.exp(-q[:, 2] / .18) + .55 * (A._bruit(q, 2.2, 4) > .6)); attr(o, 'coule', lambda q: .5 + 0 * q[:, 0]); n = 16
        X = np.linspace(-l / 2, l / 2, n + 1); semer('petits-fers', reunir(boite(.022, .008, 1), boite(.006, .030, 1)), [((x, y, (h0 + h1) / 2), np.diag([1, 1, h1 - h0])) for x in X[1:-1]], s); semer('petits-fers', boite(l, .010, .020), [((0, y, h0 + (h1 - h0) * .5), np.eye(3))], s); V, F = [], []; R = A.R
        for i in range(n):
            for z0, z1 in ((h0 + .05, (h0 + h1) / 2 - .012), ((h0 + h1) / 2 + .012, h1 - .05)):
                if y == 0 and (i, z0 > h0 + .1) in ((5, True), (11, False)): continue
                t = R.normal(0, .006, 2); k = len(V); V += [(x, y + .012 + t[0] * (x - X[i]) + t[1] * (z - z0), z) for x, z in ((X[i] + .004, z0), (X[i + 1] - .004, z0), (X[i + 1] - .004, z1), (X[i] + .004, z1))]; F.append((k, k + 1, k + 2, k + 3))
        A.maille('carreaux', V, F, carreau_jauni(), angle=1)
    A.planche('plancher', (l, p + .1, .06), noirci(), (0, p / 2, -.005), ar=.003, jeu=0); 
    with au((0, p + .22, h1 + .10), (PI / 2 + .10, 0, 0)): pass
    o = ondulee('toit', l + .02, p + .50, g, .076, .009, courbe=lambda v: np.stack([v[:, 0], v[:, 2] - .27, h1 + .13 + (v[:, 2]) * .10 - v[:, 1]], 1), g=5); attr(o, 'rouil', lambda q: .35 + .4 * A._bruit(q, 1.6, 6)); attr(o, 'coule', lambda q: .4 + 0 * q[:, 0])
    for y in (.0, p): A.planche('fronton', (l, .14 + .10 * y, .05), s, (0, y, h1 + .10 + .045 * y), (PI / 2, 0, 0), ar=.003)
    for x in (-1.0, 1.0): A.tube('neon', [(x - .55, p / 2, h1 - .03), (x + .55, p / 2, h1 - .03)], .019, lueur('neon', (1, .74, .34), 9), 16); A.planche('reglette', (1.2, .09, .04), acier((.52, .50, .42), .5, 'tole_creme', .4), (x, p / 2, h1 + .01), ar=.003)
@asset('auvent-tole', 'facades', 'auvent de tôle ondulée sur consoles, 3 m')
def _():
    s = noirci(); g = galva(1.0); l, p = 3.0, 1.4; o = ondulee('auvent', l, p, g, .076, .009, courbe=lambda v: np.stack([v[:, 0], -v[:, 2], .12 - v[:, 2] * .20 + v[:, 1]], 1), g=3); attr(o, 'rouil', lambda q: .30 + .5 * np.exp((q[:, 1] + p) / -.15) + .35 * A._bruit(q, 2, 5)); attr(o, 'coule', lambda q: .4 + 0 * q[:, 0])
    for x in (-1.3, 0, 1.3): profile('arbaletrier', (x, 0, .07), (x, -p + .06, .07 - .20 * (p - .06)), s, .06, .05, .006); profile('jambe', (x, -.005, -.55), (x, -p * .72, .04 - .20 * p * .72), s, .05, .05, .006, type_='L', up=(1, 0, 0)); A.planche('platine', (.74, .10, .010), s, (x, -.005, -.26), (0, PI / 2, PI / 2), ar=.002); boulons([(x, -.010, z) for z in (-.58, -.10, .06)], [(0, -1, 0)] * 3, .009, rouille_())
    for y in (-.12, -.75, -1.28): profile('panne', (-l / 2, y,   .080 + y * .20), (l / 2, y,   .080 + y * .20), s, .025, .04, .005, type_='L')
    X = np.arange(-l / 2 + .10, l / 2, .304); boulons([(x - .024 * 0, y, .135 + y * .20) for x in X for y in (-.12, -.75, -1.28)], [(0, .2, 1)] * (len(X) * 3), .006, piece())
    a = np.linspace(PI, TAU, 14); A.tube('gouttiere', [(-l / 2 - .03, -p - .03, .12 - p * .2 - .02), (l / 2 + .03, -p - .03, .12 - p * .2 - .02)], .06, g, section=[(math.cos(t), math.sin(t)) for t in a] + [(.96 * math.cos(t), .96 * math.sin(t)) for t in a[::-1]])
@asset('galerie-inclinee', 'facades', 'convoyeur couvert en tôle ondulée, travée inclinée de 6 m')
def _():
    s = noirci(); g = galva(1.1); l, w, h, an = 6.0, 1.5, 1.6, math.radians(24)
    with au((0, 0, 0), (0, -an, 0)):
        for y, k in ((-w / 2, 1), (w / 2, -1)): o = ondulee('flanc', l, h, g, .10, .012, courbe=lambda v, y=y: v + [l / 2, y, .0], g=int(k + 3)); attr(o, 'rouil', lambda q: .10 + .4 * A._bruit(q, 1.5, 7) + .45 * np.exp(-q[:, 2] / .12)); attr(o, 'coule', lambda q: .4 + 0 * q[:, 0])
        t = np.linspace(0, PI, 30); arc = lambda v: np.stack([v[:, 0] + l / 2, np.cos(v[:, 2] / HT * PI) * (w / 2 + .05 + v[:, 1]), h - .04 + np.sin(v[:, 2] / HT * PI) * (.42 + v[:, 1])], 1); HT = 1.9; o = ondulee('voute', l + .04, HT, g, .10, .012, courbe=arc, g=9, nz=40); attr(o, 'rouil', lambda q: .08 + .4 * A._bruit(q, 1.2, 8)); attr(o, 'coule', lambda q: .4 + 0 * q[:, 0])
        for y in (-w / 2 - .02, w / 2 + .02): profile('longeron', (0, y, -.06), (l, y, -.06), s, .20, .10, .009)
        for x in np.arange(0.05, l + .01, 1.18): profile('traverse', (x, -w / 2, -.08), (x, w / 2, -.08), s, .12, .06, .007); [profile('raidisseur', (x, y * (w / 2 + .035), -.02), (x, y * (w / 2 + .035), h), s, .06, .03, .006, up=(1, 0, 0), type_='U') for y in (-1, 1)]
        A.planche('tapis', (l, w - .1, .05), noirci(), (l / 2, 0, .02), ar=.003, jeu=0)
        for x in (1.8, 4.2): A.contour('hublot', [(-.22, -.16), (.22, -.16), (.22, .16), (-.22, .16)], .05, noirci(), (x, -w / 2 - .035, 1.0), ar=.003, trous=[[(-.18, -.12), (-.18, .12), (.18, .12), (.18, -.12)]]); A.planche('vitre', (.38, .26, .006), lueur(f=4), (x, -w / 2 - .035, 1.0), (PI / 2, 0, 0), ar=.0005, jeu=0)
@asset('toit-de-tole', 'facades', 'pan de toit en tôle ondulée rouillée, 4 m sur 3 m')
def _():
    g = galva(1.1); s = noirci(); a = .28
    for i, (z0, z1) in enumerate(((0, 1.62), (1.50, 3.06))): o = ondulee('tole', 4.0, z1 - z0, g, .076, .009, courbe=lambda v, z0=z0, i=i: np.stack([v[:, 0], (v[:, 2] + z0) * math.cos(a), (v[:, 2] + z0) * math.sin(a) - v[:, 1] + (.004 - .004 * i) + .05], 1), g=i); attr(o, 'rouil', lambda q: .42 + .45 * A._bruit(q, 1.5, 3 + i)); attr(o, 'coule', lambda q: .4 + 0 * q[:, 0])
    for q in (.15, 1.05, 1.95, 2.90): profile('panne', (-2, q * math.cos(a), q * math.sin(a) + .005), (2, q * math.cos(a), q * math.sin(a) + .005), s, .06, .05, .006, type_='U')
    X = np.arange(-1.9, 2, .304); boulons([(x, q * math.cos(a), q * math.sin(a) + .066) for x in X for q in (.15, 1.05, 1.95, 2.90)], [(0, -math.sin(a), math.cos(a))] * (len(X) * 4), .006, piece())

# ---------------------------------------------------------------- le parapet aux lichens
@asset('parapet-lichens', 'facades', 'couronnement de parapet en vieux béton couvert de lichens blancs, gris et orangés : 4 m')
def _():
    l, w, e = 4.0, .62, .26; R = A.R; nx, ny = 330, 52; m = beton((.34, .325, .27), .9, 'beton_vieux'); u = np.linspace(-l / 2, l / 2, nx); t = np.linspace(0, 1, ny); P = []
    # section : face avant, dessus bombé, face arrière
    sec = np.concatenate([np.stack([0 * t + -w / 2, -e + (e - .03) * t], 1), np.stack([-w / 2 + w * t, .018 * np.sin(PI * t) - .03 * np.maximum(0, 1 - np.minimum(t, 1 - t) / .06) ** 2], 1)[1:-1], np.stack([0 * t + w / 2, -.03 - (e - .03) * t], 1)]); k = len(sec); v = np.stack([np.repeat(u, k), np.tile(sec[:, 0], nx), np.tile(sec[:, 1], nx)], 1); no = np.tile(np.r_[np.tile([[-1., 0]], (ny, 1)), np.tile([[0., 1]], (ny - 2, 1)), np.tile([[1., 0]], (ny, 1))], (nx, 1)); d = .0050 * A._bruit(v, 5, 1) + .0032 * A._bruit(v, 24, 2) + .0022 * A._bruit(v, 70, 3) - .012 * np.clip(A._bruit(v, 15, 4) - 1.5, 0, 1); v[:, 1:] += no * d[:, None]; o = A.maille('couronnement', v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)[::-1] for i in range(nx - 1) for j in range(k - 1)], m, repere=v, angle=70); attr(o, 'coule', lambda p: .5 + .2 * A._bruit(p, 3, 8))
    from scipy.spatial import cKDTree; T = cKDTree(v[:, :2] if False else v); top = v[(no[:, 1] > .5)]
    # chaque lichen est une rosette aux lobes relevés, plaquée sur la pierre
    def rosette(c, r, h, g):
        n, q = 28, 7; a = np.arange(n) * TAU / n; rr = np.random.default_rng(g); f = 1 + .16 * np.sin(a * 2 + rr.uniform(0, 6)) + .10 * np.sin(a * 3 + rr.uniform(0, 6)) + .07 * np.sin(a * rr.integers(5, 8) + rr.uniform(0, 6)) + rr.uniform(-.07, .07, n); s = np.array([.0, .28, .52, .72, .88, .97, 1.0]); z = np.array([.30, .42, .55, .85, 1.0, .65, -.35]) * h; X = c[0] + np.outer(s, f * np.cos(a)) * r; Y_ = c[1] + np.outer(s, f * np.sin(a)) * r; Z_ = z[:, None] + h * .16 * np.sin(np.outer(s * 9, 1 + 0 * a) + a * 7 + g) * (s[:, None] > .2); return np.stack([X, Y_, Z_], -1).reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)[::-1] for i in range(q - 1) for j in range(n)]
    S_ = {'blanc': ((.50, .50, .44), (.35, .355, .30)), 'gris': ((.42, .435, .39), (.27, .285, .245)), 'orange': ((.50, .27, .055), (.34, .165, .03)), 'vert': ((.33, .35, .17), (.20, .22, .095))}; Tt = cKDTree(top[:, :2]); L_ = {q: ([], [], [0]) for q in S_}
    for i in range(900):
        q = R.choice(['blanc', 'blanc', 'blanc', 'blanc', 'gris', 'gris', 'gris', 'gris', 'orange', 'vert']); r = float(np.clip(R.lognormal(-3.75, .50), .009, .085)) * (.72 if q == 'orange' else 1); c = (R.uniform(-l / 2 + r, l / 2 - r), R.uniform(-w / 2 + r, w / 2 - r)); V, F = rosette(c, r, .0012 + r * .014, i); dd, ii = Tt.query(V[:, :2]); V[:, 2] += top[ii, 2] + .0005 * (i % 7); a, b, n0 = L_[q]; a.append(V); b += [tuple(x + n0[0] for x in y) for y in F]; n0[0] += len(V)
    for q, (V, F, n) in L_.items():
        if V: A.maille('lichen_' + q, np.concatenate(V), F, Q.matiere('lichen_' + q, *S_[q], .92, 'croute', 130, .0011, creux=1.0), angle=75)
    # quelques touffes de mousse
    C_ = rond([(1, -.1), (.92, .35), (.62, .75), (.0001, .95)], 12); semer('mousse', C_, [((x, y, top[Tt.query((x, y))[1], 2] - .003), np.diag([1, 1, .55]) * R.uniform(.008, .026)) for x, y in zip(R.normal(.3, .9, 260).clip(-1.95, 1.95), R.normal(.12, .11, 260).clip(-.27, .27))], Q.matiere('mousse_verte', (.115, .150, .035), (.060, .085, .018), .95, 'plante', 90, .0022), 80)

# ---------------------------------------------------------------- l'église du village
@asset('eglise-village', 'maisons', 'petite église de village, clocher à flèche d\'ardoise : 21 m')
def _(): _eglise()
def _eglise(W=3.6, H=10.0, z1=20.2, ar=None, tu=None, cr=(.52, .455, .345), ln=13.0, hn=5.2, f=3.9):
    m = B.crepi(cr, .8); p = B.granit() if hasattr(B, 'granit') else beton(); ar = ar or Q.matiere('ardoise', (.062, .070, .082), (.040, .045, .053), .52, 'pierre', 90, .0010); tu = tu or ar; no = vitre_noire()
    def pan(l, h, tr, pos, lac): o = mur(l, h, tr, .5, m, int(A.R.integers(99)), .22, joints=False); A.place(o, pos, (0, 0, lac)); [A.place(A.maille('vitrail', [(a, .22, c), (b, .22, c), (b, .22, d), (a, .22, d)], [(0, 1, 2, 3)], no), pos, (0, 0, lac)) for a, b, c, d in tr]
    c = W / 2; ouie = [(-.95, -.25, H - 2.8, H - .8), (.25, .95, H - 2.8, H - .8)]
    pan(W, H, ouie + [(-.35, .35, H - 5.8, H - 4.4)], (0, -c, 0), 0); pan(W, H, ouie, (c, 0, 0), PI / 2); pan(W, H, ouie, (0, c, 0), PI); pan(W, H, ouie, (-c, 0, 0), -PI / 2)
    for z in (H - 3.4, H - .05): A.planche('bandeau', (W + .36, W + .36, .22), p, (0, 0, z), ar=.03, jeu=.004) if z > H - 1 else [A.planche('bandeau', (W + .24, .16, .18), p, q, (0, 0, a), ar=.03, jeu=.004) for q, a in (((0, -c - .04, z), 0), ((0, c + .04, z), 0), ((c + .04, 0, z), PI / 2), ((-c - .04, 0, z), PI / 2))]
    for s0 in range(4):
        with au((0, 0, 0), (0, 0, s0 * PI / 2)):
            for x in (-.60, .60):
                for i in range(9): A.planche('abat-son', (.70, .24, .02), Q.bois('fonce', cire=.05), (x, -c + .16, H - 2.68 + i * .215), (.6, 0, 0), ar=.003)
    # flèche octogonale, ardoises en rangs
    z0, r0 = H + .06, W * .66; N_ = int((z1 - H) * 4.5); C_, D_, M_ = [], [], []
    for i in range(N_):
        u = i / N_; r = r0 * (1 - u) * (1 + .20 * (1 - u) ** 8); z = z0 + (z1 - z0) * u; la = 2 * r * math.tan(PI / 8); n = max(1, round(la / .24)); pen = math.atan2(r0, z1 - z0)
        for f in range(8):
            t = f * PI / 4; ex = np.array([-math.sin(t), math.cos(t), 0]); er = np.array([math.cos(t), math.sin(t), 0]); up = np.array([-er[0] * math.sin(pen), -er[1] * math.sin(pen), math.cos(pen)]); nn = np.cross(ex, up); w = la / n
            for j in range(n): C_.append(er * (r + .012) + ex * (-la / 2 + (j + .5 + (.0)) * w) + [0, 0, z + .10]); D_.append((w - .008, .30, .010)); M_.append(np.stack([ex, up, nn], 1) @ np.array([[1, 0, 0], [0, 1, -.05], [0, .05, 1]]))
    B.LOIN[0] = True; B.doux('ardoises', np.array(C_), np.array(D_), ar, np.array(M_), .004, .0010, 1, 1, True); a = np.arange(8) * TAU / 8 + PI / 8; A.maille('noyau', [(r0 * 1.06 * math.cos(t) * .98, r0 * 1.06 * math.sin(t) * .98, z0) for t in a] + [(0, 0, z1)], [(i, (i + 1) % 8, 8) for i in range(8)], ar, angle=10)
    A.tube('croix', [(0, 0, z1 - .2), (0, 0, z1 + 1.1)], .035, noirci(), 12); A.tube('croix', [(-.32, 0, z1 + .72), (.32, 0, z1 + .72)], .028, noirci(), 12); A.sphere('boule', (.12, .12, .12), laiton_(), (0, 0, z1 + .02), n=24)
    # la nef
    L_, l, h = ln, 7.4, hn; tr = [(x - .45, x + .45, h - 3.4, h - 1.0) for x in np.linspace(-L_ / 2 + 2.1, L_ / 2 - 2.2, max(4, int(L_ / 3.2)))]; y0 = c - .2
    pan(L_, h, tr, (l / 2, y0 + L_ / 2, 0), PI / 2); pan(L_, h, tr, (-l / 2, y0 + L_ / 2, 0), -PI / 2)
    for y, k in ((y0, 1), (y0 + L_, -1)): v = np.array([(-l / 2, y, 0), (l / 2, y, 0), (l / 2, y, h), (0, y, h + f), (-l / 2, y, h)]); A.maille('pignon', v, [(0, 1, 2, 3, 4)[::k]], m, repere=v)
    pen = math.atan2(f, l / 2); lo = math.hypot(f, l / 2) + .4; C_, M_, D_ = [], [], []; nr = int(lo / .20)
    for s_ in (-1, 1):
        ex = np.array([0, s_ * 1.0, 0]); up = np.array([-s_ * math.cos(pen), 0, math.sin(pen)]); nn = np.cross(ex, up)
        for i in range(nr):
            for j in range(int(L_ / .27)): q = np.array([s_ * l / 2, y0 + (j + .5 + .5 * (i % 2)) * .27, h]) + up * (-.35 + i * .20) + nn * .03; C_.append(q); D_.append((.262, .30, .011)); M_.append(np.stack([ex, up, nn], 1) @ np.array([[1, 0, 0], [0, 1, -.05], [0, .05, 1]]))
        a_, b_ = np.array([s_ * l / 2, y0 - .05, h]) - up * .38, np.array([0, y0 - .05, h + f]); A.maille('voliges', [a_, a_ + [0, L_ + .15, 0], b_ + [0, L_ + .15, 0], b_][::s_], [(0, 1, 2, 3)], tu, angle=5)
    B.doux('ardoises', np.array(C_), np.array(D_), tu, np.array(M_), .004, .0010, 1, 1, True); B.LOIN[0] = False; A.tube('faitage', [(0, y0, h + f + .06), (0, y0 + L_, h + f + .06)], .10, tu, 14)
    A.planche('porte', (2.4, 1.4, .08), Q.bois('fonce', cire=.1), (0, -c - .03, 1.2), (PI / 2, -PI / 2, 0), ar=.01); [A.planche('jambage', (2.7, .28, .20), p, (x, -c - .06, 1.35), (PI / 2, -PI / 2, 0), ar=.03, jeu=.004) for x in (-.86, .86)]; A.planche('linteau', (2.1, .30, .22), p, (0, -c - .06, 2.82), (PI / 2, 0, 0), ar=.03, jeu=.004)
