"""La ville-ruche, suite : toits habités (houblon, serres, cabanons), quais, terminal de la Douzi Ambrée, et les intérieurs (fonds de cave, couloir tiède, cuisine commune, atelier).
Toits : modules de 4 m centrés, posés à z = 0. Quais : dessus à 1,1 m, face vers -y. Intérieurs : dos au mur à y = 0, sauf les sols et les voûtes, centrés."""
from ruche import *
from ruche import _a, _briques, _coule, _ouvrir
import arpagnon as Z
LISTE = {}
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d
def zinc(): return acier((.20, .212, .220), .7, 'zinc_toit', .50)
def jaune(): return acier((.62, .36, .025), .55, 'jaune_quai')
def tole(c, n): return acier(c, .8, 'tole_' + n, .5)
def bleu(): return acier((.055, .115, .18), .7, 'bleu_rampe')
def plastique(c, n): return Q.matiere('plast_' + n, c, tuple(v * .6 for v in c), .42, 'lisse', 60, .0006)
def carreau(c, c2, nom, t=.15, sale=.6, jo=(.13, .12, .09)):
    """Un carrelage dans la position vraie : il file d'un module à l'autre."""
    if nom in A._M: return A._M[nom]
    m = N(nom); p = m.n('ShaderNodeNewGeometry').outputs['Position']; s = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs; no = m.n('ShaderNodeSeparateXYZ', {0: m.n('ShaderNodeNewGeometry').outputs['True Normal']}).outputs[2]; plat = m.math('GREATER_THAN', m.math('ABSOLUTE', no), .6); uv = lambda a, b: m.n('ShaderNodeCombineXYZ', {0: a, 1: b}).outputs[0]; u = m.mix(plat, uv(m.math('ADD', s[0], s[1]), s[2]), uv(s[0], s[1])); b = m.n('ShaderNodeTexBrick', {'Vector': u, 'Color1': c, 'Color2': c2, 'Mortar': jo, 'Scale': 1.0, 'Mortar Size': .0035, 'Mortar Smooth': .2, 'Brick Width': t, 'Row Height': t}, offset=0.0); z = m.bruit(p, 2.2, 7, .68); d = m.math('MULTIPLY', m.seuil(z, .48, .72), sale); col = m.mix(d, b.outputs[0], (.075, .062, .042)); q = m.seuil(m.bruit(p, 5.3, 3, .5), .71, .715); col = m.mix(q, col, (.22, .20, .165)); r = m.math('ADD', m.math('MULTIPLY_ADD', d, .45, .22), m.math('MULTIPLY', q, .4)); A._M[nom] = F_(m.fin(col, r, 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', m.math('SUBTRACT', 1.0, b.outputs[1]), 1.0), q), .003, .8)), 'lisse', .6); return A._M[nom]
def dalle_(x0, x1, y0, y1, z, mat, n=24, amp=.006, e=.0):
    X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); P = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel() + z], 1); b = np.minimum.reduce([P[:, 0] - x0, x1 - P[:, 0], P[:, 1] - y0, y1 - P[:, 1]]); P[:, 2] += amp * A._bruit(P, 1.3, 5) * np.clip(b * 3, 0, 1); return A.maille('sol', P, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], mat, angle=60)

# ---------------------------------------------------------------- les toits
def _pignon(h, d, mat, e=.24):
    for x in (-2 + e / 2, 2 - e / 2): A.contour('pignon', [(-d, 0), (d, 0), (d, h)], e, mat, (x, 0, 0), (0, 0, PI / 2), ar=.004)
@asset('toit-tuiles-pan', 'toits', 'un pan de toit de vieilles tuiles, à adosser à un autre ou à un mur : 4 m sur 4 m')
def _():
    te = Z.terre('rouge'); an = math.atan2(1.9, 4.0); l = 4.16 / math.cos(an); v = np.array([0, math.cos(an), math.sin(an)]); Z.tuiles(np.array([-2, -2.12, .02]), (1.0, 0, 0), v, 4.0, l, te, raccord=True); b = Q.bois('brut'); [A.planche('chevron', (l - .1, .07, .09), b, (x, -.04, .93), (0, 0, 0), ar=.004).data.transform(__import__('mathutils').Matrix.Identity(4)) for x in ()]
    A.maille('voligeage', [(-2, -2.1, -.03), (2, -2.1, -.03), (2, 2, 1.9), (-2, 2, 1.9)], [(0, 3, 2, 1)], b); A.tube('gouttiere', [(-2, -2.17, -.02), (2, -2.17, -.02)], 1, galva(1.0), section=[(.065 * math.cos(t), .065 * math.sin(t)) for t in np.linspace(0, PI, 12)] + [(.060 * math.cos(t), .060 * math.sin(t)) for t in np.linspace(PI, 0, 12)]); A.planche('bandeau', (4, .03, .16), b, (0, -2.06, -.07), ar=.003)
@asset('toit-zinc-pan', 'toits', 'un pan de toit en zinc à joints debout : 4 m sur 4 m')
def _():
    z = zinc(); h = 1.0; l = math.hypot(4.14, h); a = math.atan2(h, 4.14); n = 24; o = A.planche('zinc', (4.0, l, .012), z, (0, -.07, h / 2), (a, 0, 0), ar=.001, coupes=n, jeu=.003)
    attr(o, 'coule', lambda p: .6 * A._bruit(p * [3, .5, 1], 2, 3)); [A.planche('joint', (.014, l, .038), z, (x, -.07 - .018 * math.sin(a), h / 2 + .022), (a, 0, 0), ar=.004, coupes=12) for x in np.arange(-1.995, 2, .57)]; A.tube('gouttiere', [(-2, -2.19, -.02), (2, -2.19, -.02)], .05, z, 14); A.planche('faitage', (4, .20, .03), z, (0, 1.95, h + .03), ar=.01)
@asset('souche-de-cheminees', 'toits', 'souche de brique à cinq conduits, poteries et chapeaux de zinc : 2,6 m')
def _():
    b = brique(); A.planche('souche', (2.2, .70, 1.5), b, (0, 0, .75), ar=.01, jeu=.004); [A.planche('couronne', (2.2 + d, .70 + d, h), betonb(), (0, 0, z), ar=.012) for d, h, z in ((.10, .07, 1.53), (.18, .08, 1.60))]; t = Q.matiere('terre_cuite', (.40, .155, .075), (.27, .105, .055), .85, 'pierre', 50, .0012)
    for i, x in enumerate((-.84, -.42, 0, .42, .84)):
        h = (.5, .72, .45, .60, .52)[i]; A.tour('poterie', [(.14, 0, 'v'), (.125, h - .06), (.145, h - .05, 'v'), (.145, h, 'v'), (.110, h, 'v'), (.100, .05, 'v'), (0, .05)], t, (x, 0, 1.64), n=30, lis=2)
        if i % 2: [A.tube('patte', [(x + .125 * math.cos(q), .125 * math.sin(q), 1.64 + h - .05), (x + .125 * math.cos(q), .125 * math.sin(q), 1.64 + h + .12)], .005, galva(1.0), 6) for q in np.arange(4) * TAU / 4]; A.tour('chapeau', [(.19, 0, 'v'), (.02, .12), (0, .12)], galva(1.0), (x, 0, 1.64 + h + .11), n=30, lis=2)
    A.planche('solin', (2.26, .76, .10), galva(1.0), (0, 0, .05), ar=.01)
@asset('cabanon-de-toit', 'toits', 'cabanon de tôle rouillée monté sur un toit, porte, lucarne allumée et cheminée : 3,2 m')
def _():
    w, d, h = 3.2, 2.2, 2.1; t = tole((.20, .195, .175), 'cabane'); r = tole((.20, .105, .065), 'cabane_r'); b = Q.bois('brut'); R = A.R
    for i, x in enumerate(np.arange(-w / 2 + .4, w / 2, .8)):
        if i != 1: ondulee('tole', .84, h + .25, (t, r)[i % 3 == 2], .076, .009, courbe=lambda v, x=x: v + [x, -d / 2, .03], g=i)
        ondulee('tole', .84, h - .02, (t, r)[i % 2], .076, .009, courbe=lambda v, x=x: v * [1, -1, 1] + [x, d / 2, .03], g=i + 9)
    for s in (-1, 1):
        for i, y in enumerate((-.72, 0, .72)): ondulee('tole', .78, h + .10 - .1 * i, (r, t)[(i + (s > 0)) % 2], .076, .009, courbe=lambda v, y=y, s=s: np.c_[s * w / 2 - v[:, 1] * s, y + v[:, 0], v[:, 2] + .03], g=i + 20)
    porte(-.40, .78, 1.98, -d / 2 + .0, mat=B.peint((.06, .12, .13), 1.1)); A.planche('dessus', (.84, .03, .26), b, (-.40, -d / 2, 2.20), ar=.003)
    croisee(.55, 1.15, 1.05, 1.65, 11, y=-d / 2 - .03, pans=2, rid=False); a = math.atan2(.28, d); l = d + .5; o = []
    for i, x in enumerate(np.arange(-w / 2 + .3, w / 2 + .3, .82)): ondulee('toit', .88, l, (t, r, t, r, r)[i], .076, .010, courbe=lambda v, x=x: np.c_[x + v[:, 0], -l / 2 + v[:, 2], h + .22 - (v[:, 2] / l) * .32 + v[:, 1]], g=i + 40)
    [A.planche('pierre', (.24, .16, .10), Q.matiere('parpaing', (.33, .32, .29), (.22, .21, .19), .9, 'pierre', 60, .002), (x, y, h + .17 - .145 * y), (0, 0, g), ar=.008) for x, y, g in ((-1.2, .6, .2), (.3, .8, 1.1), (1.3, .5, -.3))]; A.tube('poele', [(1.2, .3, h), (1.2, .3, h + 1.1)], .06, galva(1.0), 20); A.tour('mitre', [(.12, 0, 'v'), (.01, .09), (0, .09)], galva(1.0), (1.2, .3, h + 1.16), n=24, lis=2); [A.planche('traverse', (.08, d, .10), b, (x, 0, .05), ar=.005) for x in (-1.5, 1.5)]; lampe_mur(.28, 2.15, -d / 2 - .02)
@asset('edicule-escalier', 'toits', 'sortie d\'escalier sur le toit : édicule de crépi, porte brune, applique : 2,9 m')
def _():
    w, d, h = 2.4, 2.8, 2.5; c = crepi(.30)
    for p, q in (((w, .24, h), (0, d / 2 - .12, h / 2)), ((.24, d - .49, h), (-w / 2 + .121, 0, h / 2)), ((.24, d - .49, h), (w / 2 - .121, 0, h / 2)), ((w, .24, h - 2.12), (0, -d / 2 + .12, 2.12 + (h - 2.12) / 2)), ((.75, .24, 2.12), (-.825, -d / 2 + .12, 1.06)), ((.75, .24, 2.12), (.825, -d / 2 + .12, 1.06))): A.planche('mur', p, c, q, ar=.004)
    porte(0, .90, 2.12, -d / 2 + .10); A.planche('dalle', (w + .3, d + .3, .14), betonb(), (0, 0, h + .07), ar=.012); A.planche('zinc', (w + .36, d + .36, .02), zinc(), (0, 0, h + .155), ar=.003); lampe_mur(.68, 2.25, -d / 2); A.tube('descente', [(w / 2 + .06, -d / 2 + .2, 0), (w / 2 + .06, -d / 2 + .2, h)], .035, galva(1.0), 14)
def lianes(x0, x1, y, z0, h, g, n=420, ep=.16):
    """Du houblon qui grimpe : feuilles, tiges et cônes."""
    R = np.random.default_rng(g); k = max(3, int((x1 - x0) / .33))
    for i in range(k): x = x0 + (i + .5) * (x1 - x0) / k; t = np.linspace(0, 1, 26); A.tube('liane', np.stack([x + .035 * np.sin(t * 24 + i), y + .035 * np.cos(t * 24 + i), z0 + h * t * R.uniform(.85, 1)], 1), .006, B.feuille((.10, .14, .05), (.06, .08, .03)), 5)
    P = np.c_[x0 + (x1 - x0) * (np.floor(R.random(n) * k) + .5 + R.normal(0, .26, n)) / k, y + R.normal(0, ep * .7, n), z0 + h * R.random(n) ** .8]; V.feuilles(P, np.c_[R.normal(0, .6, n), np.sign(P[:, 1] - y) * R.uniform(.2, 1, n), R.uniform(-.5, .5, n)], .12, .85, feuilles_houblon()); VF = C.cone_houblon() if False else rond([(.0001, 0), (.009, .006), (.0145, .016), (.013, .028), (.006, .040), (.0001, .044)], 8); m = n // 3; Pc = P[:m] + R.normal(0, .05, (m, 3)); semer('cones', VF, [((*p[:2], p[2] - .05), C.base(R.normal(0, .25, 3) + [0, 0, 1]) * R.uniform(.9, 1.5)) for p in Pc], cones_houblon(), 60)
@asset('bac-houblon', 'toits', 'bac de béton planté de houblon sur ses tuteurs, pour les toits : 3,6 m')
def _():
    b = beton(); L_, W = 3.6, .9
    for p, q in (((L_, .10, .55), (0, -W / 2 + .05, .275)), ((L_, .10, .55), (0, W / 2 - .05, .275)), ((.10, W - .2, .55), (-L_ / 2 + .05, 0, .275)), ((.10, W - .2, .55), (L_ / 2 - .05, 0, .275))): attr(A.planche('bac', p, b, q, ar=.012, jeu=.003, coupes=20), 'coule', lambda p_: .5 + .4 * A._bruit(p_, 3, 2))
    dalle_(-L_ / 2 + .08, L_ / 2 - .08, -W / 2 + .08, W / 2 - .08, .47, Q.matiere('terreau', (.045, .030, .018), (.025, .017, .010), .95, 'pierre', 50, .006), 40, .03); bo = Q.bois('brut'); [A.planche('tuteur', (2.6, .05, .05), bo, (x, 0, 1.55), (0, PI / 2, 0), ar=.004) for x in (-1.7, -.57, .57, 1.7)]; [A.tube('fil', [(-1.72, 0, z), (1.72, 0, z)], .003, galva(1.0), 6) for z in (1.1, 1.7, 2.3, 2.8)]; lianes(-1.65, 1.65, 0, .45, 2.3, 71, 1400); herbes((0, 0, .46), (1.6, .3), 260, .25, 9)
@asset('houblonniere-rang', 'toits', 'rang de houblon sur poteaux hauts et câbles : 4 m de long, 4 m de haut')
def _():
    bo = Q.bois('brut'); [A.tube('poteau', [(x, 0, 0), (x, 0, 4.1)], .055, bo, 14) for x in (-1.95, 1.95)]; A.planche('traverse', (4.0, .07, .07), bo, (0, 0, 4.0), ar=.005); [A.tube('ficelle', [(x, .25 * s, .1), (x, .04 * s, 3.98)], .003, Q.matiere('corde_linge', (.55, .53, .47), (.35, .33, .29), .9, 'tissu'), 5) for x in np.arange(-1.6, 1.7, .4) for s in (-1, 1)]; lianes(-1.8, 1.8, 0, .1, 3.8, 72, 3000, .30); dalle_(-2, 2, -.45, .45, .03, Q.matiere('terreau', (.045, .030, .018), (.025, .017, .010), .95, 'pierre', 50, .006), 40, .04)
@asset('serre-de-toit', 'toits', 'serre de fer et de verre à deux pans, houblon et salades dedans : 4 m sur 3 m')
def _():
    f = acier((.20, .235, .215), .9, 'fer_serre'); v = A.verre('verre_serre', (.88, .97, .92), .10); w, d, h, H = 2.0, 1.5, 1.75, 2.65; XS = np.linspace(-w, w, 7); YS = np.linspace(-d, d, 5); pi_ = lambda y: H - (H - h) * abs(y) / d
    A.planche('soubassement', (2 * w + .1, .14, .45), brique(), (0, -d, .225), ar=.004); A.planche('soubassement', (2 * w + .1, .14, .45), brique(), (0, d, .225), ar=.004); [A.planche('soubassement', (.14, 2 * d - .14, .45), brique(), (x, 0, .225), ar=.004) for x in (-w, w)]
    for x in XS: A.tube('ferme', [(x, -d, .45), (x, -d, h), (x, 0, H), (x, d, h), (x, d, .45)], .018, f, 8)
    for x in (-w, w): [A.tube('montant', [(x, y, .45), (x, y, pi_(y))], .014, f, 8) for y in YS]
    for y, z in ((-d, .46), (d, .46), (-d, 1.1), (d, 1.1), (-d, h), (d, h), (0, H), (-d / 2, pi_(d / 2)), (d / 2, pi_(d / 2))): A.tube('panne', [(-w, y, z), (w, y, z)], .016, f, 8)
    for s in (-1, 1):
        A.maille('vitre', [(-w, s * d, .45), (w, s * d, .45), (w, s * d, h), (-w, s * d, h)], [(0, 1, 2, 3)], v, angle=1); A.maille('vitre', [(-w, s * d, h), (w, s * d, h), (w, 0, H), (-w, 0, H)], [(0, 1, 2, 3)], v, angle=1); A.maille('vitre', [(s * w, -d, .45), (s * w, d, .45), (s * w, d, h), (s * w, 0, H), (s * w, -d, h)], [(0, 1, 2, 3, 4)], v, angle=1)
    for y in (-.95, .95): A.planche('tablette', (3.7, .7, .04), Q.bois('brut'), (0, y, .80), ar=.004); [A.planche('pied', (.78, .05, .05), Q.bois('brut'), (x, y, .40), (0, PI / 2, 0), ar=.003) for x in (-1.7, 0, 1.7)]; [pot((x, y, .82), .11, .17, 60, .30, int(50 + 9 * x + y * 3)) for x in np.arange(-1.6, 1.7, .4)]
    lianes(-1.7, 1.7, 0, .05, 2.2, 73, 500, .12)
@asset('extracteur-turbine', 'toits', 'tourelle d\'extraction tournante en inox, sur son embase de zinc : 1,1 m')
def _():
    i = inox(sale=.7); g = galva(1.0); A.planche('embase', (.62, .62, .18), g, (0, 0, .09), ar=.01); A.tour('col', [(.22, .18, 'v'), (.22, .48, 'v'), (.25, .49, 'v'), (.25, .53, 'v'), (0, .53)], g, n=48, lis=2); n = 26; prof = [(.20, 0), (.29, .12), (.325, .26), (.29, .40), (.18, .49)]; M = []
    for k in range(n): a = k * TAU / n; P = [(r * math.cos(a + .55 * z), r * math.sin(a + .55 * z), .55 + z) for r, z in prof]; Q_ = [(r * .93 * math.cos(a + .55 * z + .19), r * .93 * math.sin(a + .55 * z + .19), .55 + z) for r, z in prof]; s = 9; t = np.linspace(0, 4, s); I = lambda L_: np.stack([np.interp(t, range(5), np.array(L_)[:, j]) for j in range(3)], 1); V_ = np.concatenate([I(P), I(Q_)]); V2 = V_ * [.985, .985, 1]; A.maille('pale', np.concatenate([V_, V2]), [(q, q + s, q + s + 1, q + 1) for q in range(s - 1)] + [(q + 2 * s, q + 2 * s + 1, q + 3 * s + 1, q + 3 * s) for q in range(s - 1)], i, angle=60)
    A.tour('calotte', [(.20, 0, 'v'), (.20, .02, 'v'), (.12, .06), (.03, .075), (0, .075)], i, (0, 0, 1.03), n=40, lis=3); A.tour('moyeu', [(.10, 0, 'v'), (.10, .50, 'v'), (0, .50)], Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001), (0, 0, .54), n=20)
@asset('table-de-toit', 'toits', 'table pliante, deux chaises de plastique, canettes et jeu de cartes, pour les toits')
def _():
    b = plastique((.60, .59, .55), 'blanc'); A.planche('plateau', (1.25, .70, .035), b, (0, 0, .73), ar=.014); [A.tube('pied', [(s * .52, -.30, 0), (s * .44, .0, .36), (s * .52, .30, .71)], .013, galva(.9), 10) for s in (-1, 1)]; [A.tube('pied', [(s * .50, .30, 0), (s * .42, .0, .36), (s * .50, -.30, .71)], .013, galva(.9), 10) for s in (-1, 1)]
    for x, t, c, n in ((-.25, .25, (.42, .035, .035), 'rouge'), (.40, PI + .5, (.60, .59, .55), 'blanc')): y = -.75 if t < 1 else .78; chaise((x, y, 0), t, plastique(c, n))
    for i, (x, y) in enumerate(((-.35, .1), (-.22, -.12), (.30, .05), (.42, -.18), (.1, .22))): A.tour('canette', [(.026, 0, 'v'), (.032, .008), (.032, .108), (.027, .116, 'v'), (.024, .112, 'v'), (0, .112)], acier((.58, .30, .03), .3, 'canette', .3) if i % 2 else acier((.07, .15, .10), .3, 'canette_v', .3), (x, y, .748), n=24, lis=3)
    r = np.random.default_rng(4); [A.planche('carte', (.058, .088, .0006), Q.matiere('carte_jeu', (.66, .64, .58), (.55, .52, .46), .5, 'papier'), (r.uniform(-.1, .2), r.uniform(-.12, .12), .7485 + i * .0008), (0, 0, r.uniform(0, 3)), ar=.0002) for i in range(9)]
def chaise(c, t, m):
    """Chaise de jardin en plastique monobloc."""
    with au(c, (0, 0, t)):
        A.planche('assise', (.46, .44, .022), m, (0, 0, .43), ar=.010, courbe=.0); [A.tube('pied', [(x * .20, y * .18, .43), (x * .25, y * .23, 0)], .017, m, 10) for x in (-1, 1) for y in (-1, 1)]; [A.tube('montant', [(s * .22, -.19, .42), (s * .225, -.24, .68), (s * .18, -.27, .86)], .018, m, 10) for s in (-1, 1)]; A.tube('haut', [(-.18, -.27, .86), (0, -.285, .90), (.18, -.27, .86)], .018, m, 10); [A.planche('latte', (.44, .012, .040), m, (x, -.245, .645), (.10 + PI / 2 * 0, PI / 2, 0), ar=.005) for x in np.arange(-.14, .15, .07)]; [A.tube('accoudoir', [(s * .225, -.24, .66), (s * .26, 0, .66), (s * .25, .20, .63), (s * .24, .21, .43)], .017, m, 10) for s in (-1, 1)]
@asset('barbecue-fut', 'toits', 'demi-fût ouvert en barbecue, grille, braises et saucisses : 1 m')
def _():
    n = noirci(); r, l = .30, .88; t = np.linspace(PI, TAU, 22); S = [(r * math.cos(a), -r * math.sin(a)) for a in t] + [((r - .006) * math.cos(a), -(r - .006) * math.sin(a)) for a in t[::-1]]; A.tube('cuve', [(-l / 2, 0, .85), (l / 2, 0, .85)], 1, acier((.13, .065, .040), 1.0, 'fut_brule', .7), section=S, angle=40); [A.contour('joue', [(r * math.cos(a), r * math.sin(a)) for a in t], .006, acier((.13, .065, .040), 1.0, 'fut_brule', .7), (s * l / 2, 0, .85), (0, 0, PI / 2), ar=.001) for s in (-1, 1)]
    for x in (-.34, .34): [A.tube('pied', [(x, s * .22, .68), (x * 1.1, s * .32, 0)], .014, n, 8) for s in (-1, 1)]; A.tube('entretoise', [(x * 1.06, -.28, .25), (x * 1.06, .28, .25)], .009, n, 8)
    R = A.R; semer('braise', boite(.05, .04, .035), [((R.uniform(-.38, .38), R.uniform(-.17, .17), .66 + R.uniform(0, .05)), C.base(R.normal(0, 1, 3))) for _ in range(170)], lueur('braise', (1, .16, .02), 3.0)); semer('charbon', boite(.05, .045, .035), [((R.uniform(-.39, .39), R.uniform(-.19, .19), .68 + R.uniform(0, .05)), C.base(R.normal(0, 1, 3))) for _ in range(170)], Q.matiere('charbon', (.018, .017, .016), (.08, .075, .07), .95, 'pierre', 60, .003)); [A.tube('grille', [(-.44, y, .865), (.44, y, .865)], .0032, n, 6) for y in np.arange(-.28, .29, .028)]; [A.tube('grille', [(x, -.29, .862), (x, .29, .862)], .005, n, 6) for x in (-.4, 0, .4)]; s = Q.matiere('saucisse_grillee', (.30, .085, .035), (.10, .030, .014), .32, 'peau', 30, .001, .3)
    for i in range(14): x = -.34 + .11 * (i % 7); y = -.13 + .26 * (i // 7); u = np.linspace(-1, 1, 15); A.tube('saucisse', np.stack([x + .012 * u ** 2, y + .075 * u, .884 + 0 * u], 1), .016 * np.sqrt(np.clip(1.04 - u ** 8, .05, 1)), s, 14)
@asset('antenne-rateau', 'toits', 'antennes râteau et parabole rouillée sur un mât de toit : 3 m')
def _():
    g = galva(1.0); A.tube('mat', [(0, 0, 0), (0, 0, 3.0)], .022, g, 12); A.tube('bras', [(-.75, 0, 2.85), (.75, 0, 2.85)], .010, g, 8); [A.tube('brin', [(x, -l, 2.865), (x, l, 2.865)], .0045, g, 6) for x, l in zip(np.linspace(-.7, .7, 13), np.linspace(.42, .20, 13))]; A.tube('bras', [(0, -.45, 2.45), (0, .45, 2.45)], .009, g, 8); [A.tube('brin', [(-.3, y, 2.46), (.3, y, 2.46)], .004, g, 6) for y in np.linspace(-.42, .42, 7)]
    with au((.0, -.10, 1.75), (math.radians(68), 0, .4)): s = acier((.50, .49, .45), .8, 'parabole', .5); cercle('parabole', [(.0001, -.09), (.15, -.075), (.28, -.035), (.36, 0, 'v'), (.37, .004, 'v'), (.37, -.004, 'v'), (.28, -.043), (.15, -.083), (.0001, -.098)], s, n=56, lis=3); A.tube('bras', [(0, -.33, -.01), (0, -.22, .30), (0, -.04, .34)], .010, g, 8); A.tour('tete', [(.03, 0, 'v'), (.035, .07, 'v'), (0, .075)], noir(), (0, 0, .30), n=18)
    A.planche('pied', (.35, .35, .02), g, (0, 0, .01), ar=.002); [A.tube('hauban', [(0, 0, 2.3), (1.1 * math.cos(a), 1.1 * math.sin(a), .0)], .0025, g, 5) for a in (.4, 2.5, 4.6)]; A.tube('coax', [(.02, 0, 2.4), (.035, .01, 1.2), (.03, 0, .05), (.4, .2, .01)], .005, noir(), 6)
@asset('verriere-de-toit', 'toits', 'lanterneau d\'usine à deux pans, lumière d\'atelier dessous : 4 m')
def _():
    f = noirci(); w, d, h = 1.9, .95, .35; H = .95; A.planche('costiere', (2 * w + .1, .12, h), betonb(), (0, -d, h / 2), ar=.008); A.planche('costiere', (2 * w + .1, .12, h), betonb(), (0, d, h / 2), ar=.008); lu = interieur(36)
    for x in (-w, w): A.planche('costiere', (.12, 2 * d, h), betonb(), (x, 0, h / 2), ar=.008); A.contour('pignon', [(-d, h), (d, h), (0, H)], .03, f, (x, 0, 0), (0, 0, PI / 2), ar=.002)
    for s in (-1, 1): A.maille('vitre', [(-w, s * d, h + .01), (w, s * d, h + .01), (w, 0, H), (-w, 0, H)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], carreau_jauni(), angle=1); [A.tube('petit-fer', [(x, s * d, h + .02), (x, 0, H + .01)], .013, f, 6) for x in np.linspace(-w, w, 9)]; A.tube('traverse', [(-w, s * d / 2, (h + H) / 2 + .01), (w, s * d / 2, (h + H) / 2 + .01)], .010, f, 6); o = A.maille('dessous', [(-w, s * (d - .05), h - .06), (w, s * (d - .05), h - .06), (w, 0, H - .08), (-w, 0, H - .08)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], lu); o.data.uv_layers.new(name='image').data.foreach_set('uv', np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]).ravel())
    A.planche('faitage', (2 * w, .14, .03), zinc(), (0, 0, H + .02), ar=.008)

# ---------------------------------------------------------------- les quais et le terminal
def humide(): return sol_mouille()
@asset('quai-beton', 'quais', 'quai de chargement en béton, butoirs de caoutchouc et nez d\'acier jaune : 4 m sur 4 m, 1,1 m')
def _():
    o = A.planche('quai', (4, 4, 1.1), beton(), (0, 0, .55), ar=.003, coupes=30); attr(o, 'coule', lambda p: .5 + .4 * A._bruit(p, 2, 2)); profile('nez', (-2, -2.0, 1.06), (2, -2.0, 1.06), jaune(), .10, .10, .008, type_='L', up=(0, 0, 1)); [(A.planche('butoir', (.16, .12, .42), noir(), (x, -2.06, .72), ar=.02), boulons([(x, -2.125, .6), (x, -2.125, .84)], [(0, -1, 0)] * 2, .012)) for x in (-1.3, 1.3)]; dalle_(-2, 2, -1.94, 2, 1.103, humide(), 40, .004)
@asset('quai-escalier', 'quais', 'escalier de béton de quai et sa rampe jaune : 1,1 m de haut')
def _():
    n = 6; r = 1.1 / n; g = .30; A.contour('marches', [(0, 0), *[p for i in range(n) for p in ((i * g, (i + 1) * r), ((i + 1) * g, (i + 1) * r))], (n * g, 0)], 1.3, beton(), (0, 0, 0), (0, 0, PI / 2), ar=.006); [A.planche('nez', (1.3, .04, .012), jaune(), (0, i * g + .02, (i + 1) * r + .004), ar=.002) for i in range(n)]
    for s in (-1, 1): A.tube('rampe', cintre([(s * .60, .05, .18), (s * .60, .05, 1.12), (s * .60, n * g - .1, 2.05), (s * .60, n * g - .1, 1.1)], .08)[0], .022, jaune(), 12); A.tube('lisse', [(s * .60, .05, .65), (s * .60, n * g - .1, 1.58)], .015, jaune(), 10)
@asset('garde-corps-jaune', 'quais', 'barrière de quai en tube jaune écaillé : 4 m')
def _():
    j = jaune(); [A.tube('lisse', [(-1.98, 0, z), (1.98, 0, z)], r, j, 14) for z, r in ((1.05, .026), (.55, .020))]; [(A.tube('poteau', [(x, 0, 0), (x, 0, 1.05)], .026, j, 14), A.planche('platine', (.16, .16, .012), j, (x, 0, .006), ar=.002), boulons([(x + a, b, .012) for a in (-.055, .055) for b in (-.055, .055)], [(0, 0, 1)] * 4, .008)) for x in (-1.95, -.65, .65, 1.95)]
@asset('bollard-jaune', 'quais', 'potelet de protection jaune cabossé : 1 m')
def _(): A.tour('bollard', [(.085, 0, 'v'), (.085, .93), (.075, .98), (.045, 1.01), (0, 1.02)], jaune(), n=36, lis=4); [cercle('bande', [(.0862, z, 'v'), (.0862, z + .09, 'v')], noir(), n=36) for z in (.45, .70)]; A.planche('platine', (.26, .26, .014), jaune(), (0, 0, .007), ar=.003); boulons([(a, b, .014) for a in (-.1, .1) for b in (-.1, .1)], [(0, 0, 1)] * 4, .012)
@asset('auvent-de-quai', 'quais', 'grand auvent de quai en tôle sur poteaux d\'acier, néons dessous : 4 m sur 5 m')
def _():
    s = acier((.10, .125, .12), .9, 'acier_auvent'); h, d = 4.6, 5.0
    for x in (-1.9,): profile('poteau', (x, -d + .5, 0), (x, -d + .5, h - .2), s, .20, .18, .010, up=(0, 1, 0)); profile('ferme', (x, 0, h + .05), (x, -d, h - .30), s, .24, .12, .009); profile('bracon', (x, -d + .5, h - 1.3), (x, -d + 1.6, h - .25), s, .10, .08, .007); A.planche('platine', (.34, .34, .02), s, (x, -d + .5, .01), ar=.002)
    for k in range(5): y = -.3 - k * 1.08; profile('panne', (-2, y, h + .10 + y * .07), (2, y, h + .10 + y * .07), s, .12, .06, .006)
    for i, x in enumerate((-1.5, -.5, .5, 1.5)): ondulee('tole', 1.06, d + .1, (tole((.20, .195, .175), 'cabane'), tole((.20, .105, .065), 'cabane_r'))[i == 2], .076, .012, courbe=lambda v, x=x: np.c_[x + v[:, 0], -v[:, 2], h + .19 - .07 * v[:, 2] + v[:, 1]], g=i)
    A.tube('gouttiere', [(-2, -d - .08, h - .20), (2, -d - .08, h - .20)], .06, galva(1.0), 14)
    for y in (-1.6, -3.6): A.tube('neon', [(-.65, y, h - .16 + y * .07), (.65, y, h - .16 + y * .07)], .019, lueur('neon_chaud', (1, .80, .46), 14), 12); A.planche('reglette', (1.4, .14, .06), galva(.8), (0, y, h - .11 + y * .07), ar=.005)
def roue(x, y, r=.48, l=.28):
    p = Q.matiere('pneu', (.018, .018, .019), (.035, .034, .032), .8, 'lisse', 80, .002); s = np.sign(y)
    with au((x, y, r), (-s * PI / 2, 0, 0)): A.tour('pneu', [(r * .58, -l / 2), (r * .66, -l / 2 - .01, 'v'), (r * .88, -l / 2 - .01), (r * .985, -l * .36), (r, -l * .2), (r, l * .2), (r * .985, l * .36), (r * .88, l / 2 + .01), (r * .66, l / 2 + .01, 'v'), (r * .58, l / 2)], p, n=56, lis=3, fil=False); semer('sculpture', boite(.05, l * .9, .016), [((r * math.cos(a), r * math.sin(a), 0), np.array([[-math.sin(a), 0, math.cos(a)], [math.cos(a), 0, math.sin(a)], [0, 1, 0]])) for a in np.arange(44) * TAU / 44], p); A.tour('jante', [(0, l * .30), (.09, l * .30), (.10, l * .20), (r * .40, l * .12), (r * .52, l * .40), (r * .60, l / 2, 'v'), (r * .60, -l / 2), (0, -l / 2)], acier((.40, .40, .38), .8, 'jante'), n=48, lis=3); boulons([(.15 * math.cos(a), .15 * math.sin(a), l * .17) for a in np.arange(8) * TAU / 8], [(0, 0, 1)] * 8, .016)
def cabine(c, nom, x0=0):
    """Une cabine avancée de camion des années 90 : avant à x0, large de 2,3 m."""
    m = acier(c, .45, 'cab_' + nom, .36); g = noir(); v = Q.matiere('vitre_cabine', (.022, .028, .032), (.014, .018, .020), .06, 'lisse'); prof = [(0, .55), (-.03, 1.25), (.05, 1.45), (.30, 2.40), (.42, 2.52), (1.75, 2.55), (1.80, 2.50), (1.80, .55)]; A.contour('cabine', [(x0 + a, b) for a, b in prof], 2.28, m, (0, 0, 0), ar=.05)
    q = math.atan2(.25, .95); A.planche('pare-brise', (.90, 2.02, .012), v, (x0 + .162, 0, 1.94), (0, PI / 2 + PI - (PI / 2 - q) + PI / 2 - PI / 2, 0) if False else (0, -(PI / 2 - q), 0), ar=.004)
    for s in (-1, 1): A.contour('vitre', [(x0 + .36, 1.48), (x0 + 1.32, 1.48), (x0 + 1.32, 2.30), (x0 + .58, 2.30)], .012, v, (0, s * 1.143, 0), ar=.004); A.tube('joint', [(x0 + .28, s * 1.145, .75), (x0 + .28, s * 1.145, 1.45), (x0 + .54, s * 1.145, 2.36), (x0 + 1.38, s * 1.145, 2.36), (x0 + 1.38, s * 1.145, .75), (x0 + .28, s * 1.145, .75)], .007, g, 6); A.planche('poignee', (.17, .03, .03), g, (x0 + 1.24, s * 1.155, 1.30), ar=.008); A.tube('bras', [(x0 + .30, s * 1.13, 2.15), (x0 + .18, s * 1.36, 2.10), (x0 + .18, s * 1.36, 1.55)], .014, g, 8); A.planche('retro', (.05, .20, .42), g, (x0 + .18, s * 1.36, 1.82), ar=.015); A.planche('phare', (.03, .34, .18), Q.matiere('phare', (.62, .66, .68), (.5, .52, .54), .08, 'lisse'), (x0 - .035, s * .82, .86), ar=.012); A.planche('cligno', (.03, .10, .16), Q.matiere('cligno', (.75, .26, .02), (.6, .2, .02), .15, 'lisse'), (x0 - .03, s * 1.05, .86), ar=.01); A.planche('marchepied', (.42, .20, .05), g, (x0 + .70, s * 1.06, .46), ar=.01)
    [A.planche('calandre', (.02, 1.20, .028), g, (x0 - .032, 0, z), ar=.004) for z in np.arange(.78, 1.22, .062)]; A.planche('parechoc', (.16, 2.26, .26), g, (x0 - .02, 0, .52), ar=.03); [A.tube('essuie-glace', [(x0 + .04, y, 1.47), (x0 + .15, y + .5, 1.80)], .008, g, 6) for y in (-.75, .15)]
def chassis(x0, x1, roues):
    n = noirci(); [profile('longeron', (x0, y, .72), (x1, y, .72), n, .20, .08, .008, type_='U') for y in (-.42, .42)]; [(roue(x, s * 1.0), A.tube('garde-boue', [(x + .58 * math.cos(a), s * .98, .48 + .58 * math.sin(a)) for a in np.linspace(.25, PI - .25, 14)], 1, noir(), section=[(.012, .17), (-.012, .17), (-.012, -.17), (.012, -.17)], angle=40)) for x in roues for s in (-1, 1)]; [A.tube('essieu', [(x, -.95, .48), (x, .95, .48)], .06, n, 12) for x in roues]; A.planche('reservoir', (.9, .45, .45), inox(sale=.9), ((x0 + x1) / 2, -.86, .62), ar=.05); [A.planche('feu', (.03, .30, .12), Q.matiere('feu', (.42, .010, .012), (.3, .01, .01), .12, 'lisse'), (x1 + .015, s * .92, .66), ar=.01) for s in (-1, 1)]; A.planche('barre', (.10, 2.2, .12), n, (x1 - .02, 0, .50), ar=.01)
@asset('camion-brasseur', 'vehicules', 'camion de livraison à caisse de tôle, hayon ouvert sur des fûts : 7,5 m')
def _():
    cabine((.42, .40, .33), 'creme'); chassis(1.4, 7.4, (.95, 5.7)); t = tole((.46, .44, .37), 'caisse'); x0, x1, w, z0, z1 = 2.0, 7.4, 1.15, .88, 3.15; A.planche('plancher', (x1 - x0, 2 * w, .10), Q.bois('brut'), ((x0 + x1) / 2, 0, z0), ar=.005)
    for s in (-1, 1): A.planche('flanc', (x1 - x0, .04, z1 - z0), t, ((x0 + x1) / 2, s * w, (z0 + z1) / 2), ar=.004); [A.planche('nervure', (.05, .03, z1 - z0 - .1), t, (x, s * (w + .03), (z0 + z1) / 2), ar=.006) for x in np.arange(x0 + .2, x1, .6)]; [profile('cornière', (x0, s * w, z), (x1, s * w, z), galva(.9), .07, .07, .006, type_='L') for z in (z0, z1)]
    A.planche('avant', (.04, 2 * w, z1 - z0), t, (x0, 0, (z0 + z1) / 2), ar=.004); A.planche('toit', (x1 - x0 + .04, 2 * w + .04, .05), t, ((x0 + x1) / 2, 0, z1), ar=.01); A.planche('hayon', (.05, 2 * w, 1.1), galva(1.0), (x1 + .62, 0, z0 - .02), (0, PI / 2, 0), ar=.005); R = A.R
    for i in range(3):
        for j in range(3):
            with au((x1 - .5 - i * .62, -.72 + j * .72, z0 + .05), (0, 0, R.uniform(0, 6))): K._fut(col=False)
    for s in (-1, 1): plaque(1.7, .50, [('DOUZI AMBRÉE', .42, .34), ('COUENNEFORT', .24, .76)], (4.7, s * (w + .050), 2.25), (0, 0, 0 if s < 0 else PI), nom='camion_douzi', fond=(168, 120, 38), encre=(92, 26, 18))
@asset('camion-citerne', 'vehicules', 'camion-citerne à bière, cuve inox cerclée et passerelle : 9 m')
def _():
    cabine((.14, .19, .20), 'petrole'); chassis(1.4, 9.0, (.95, 6.3, 7.5)); i = inox(sale=.7); r = 1.08; x0, x1 = 2.15, 8.95; zc = 2.05
    with au((x0, 0, zc), (0, PI / 2, 0)):
        L_ = x1 - x0; A.tour('citerne', [(0, 0), (r * .5, .03), (r * .9, .12), (r, .24), (r, L_ - .24), (r * .9, L_ - .12), (r * .5, L_ - .03), (0, L_)], i, n=96, lis=6); [cercle('cercle', [(r, z, 'v'), (r + .02, z, 'v'), (r + .02, z + .08, 'v'), (r, z + .08, 'v')], i, n=96, lis=1) for z in np.linspace(.4, L_ - .48, 6)]
    [A.planche('berceau', (.16, 1.5, .50), noirci(), (x, 0, 1.03), ar=.01) for x in (2.9, 5.0, 7.0, 8.2)]; caillebotis(x0 + .5, x1 - .5, -.28, .28, zc + r + .05, galva(.9), pas=.05); [(A.tour('trou', [(.24, 0, 'v'), (.24, .13, 'v'), (.28, .14, 'v'), (.28, .18, 'v'), (.1, .23), (0, .23)], i, (x, .0, zc + r), n=40, lis=2), volant(.11, rouge())) if False else A.tour('trou', [(.24, 0, 'v'), (.24, .13, 'v'), (.28, .14, 'v'), (.28, .18, 'v'), (.1, .23), (0, .23)], i, (x, .42, zc + r - .09), n=40, lis=2) for x in (3.6, 5.6, 7.6)]
    with au((x1 + .10, -.5, .75), (0, 0, PI / 2)): C.echelle(2.5, galva(.9), .38)
    garde([(x0 + .5, -.34, zc + r + .05), (x1 - .5, -.34, zc + r + .05)], galva(.9), .75, 1.2, plinthe=False); A.tube('flexible', [(x0 + .4, -1.14, 1.25), (x0 + 2.5, -1.18, 1.18), (x0 + 5.6, -1.14, 1.25)], .055, noir(), 16)
    for s in (-1, 1): plaque(1.9, .55, [('DOUZI AMBRÉE', .40, .34), ('BIÈRE EN VRAC', .24, .76)], (5.5, s * (r + .035), zc), (0, 0, 0 if s < 0 else PI), nom='citerne_douzi', fond=(168, 120, 38), encre=(92, 26, 18))
@asset('cuve-terminal', 'cuves', 'cuve géante du terminal de la Douzi Ambrée, sur douze pieds, couronne et passerelle : 14 m')
def _():
    i = inox(sale=.7); g = galva(.9); r = 3.2; z0, z1 = 3.4, 12.4; o = C.corps(r, z0, z1, 6, i, 5, .008); C.fond(r, z1, .9, i); C.fond(r, z0, 1.1, i, -1); n = 12; s = acier((.30, .31, .30), .8, 'gris_terminal')
    for a in np.arange(n) * TAU / n: x, y = (r - .12) * math.cos(a), (r - .12) * math.sin(a); A.tube('pied', [(x, y, 0), (x, y, z0 + .5)], .14, s, 20); A.planche('platine', (.5, .5, .03), s, (x, y, .015), ar=.003); b = a + TAU / n; x2, y2 = (r - .12) * math.cos(b), (r - .12) * math.sin(b); A.tube('croix', [(x, y, .5), (x2, y2, z0 - .5)], .035, s, 8)
    [cercle('ceinture', [(r, z, 'v'), (r + .10, z, 'v'), (r + .10, z + .16, 'v'), (r, z + .16, 'v')], i, n=128, lis=1) for z in (z0 + .2, 7.6, z1 - .3)]; t = np.arange(33) * TAU / 32; garde([((r + .02) * math.cos(a), (r + .02) * math.sin(a), z1 - .05) for a in t[:-1]], s, 1.05, 1.2, ferme=True); A.tour('tete', [(.7, 0, 'v'), (.7, .5), (.5, .7), (0, .75)], i, (0, 0, z1 + .72), n=48, lis=3); A.tube('col', cintre([(.0, 0, z1 + 1.3), (0, 0, z1 + 2.0), (0, r + .5, z1 + 2.0), (0, r + .5, 0)], .5)[0], .16, i, 24)
    with au((0, -r - .18, 0)): C.echelle(z1 + .9, s, .45); C.crinoline(z1 + .9, s)
    A.tube('vidange', cintre([(0, 0, z0 - .9), (0, 0, 1.2), (r + 1.0, 0, 1.2)], .4)[0], .20, i, 28); plaque(3.4, 1.5, [('DOUZI', .48, .34), ('AMBRÉE', .30, .76)], (-1.55, -r - .05, 9.9) if False else (0, -r - .48, 10.0), nom='cuve_terminal', fond=(168, 120, 38), encre=(92, 26, 18)); [A.tube('patte', [(x, -r + .2, z), (x, -r - .47, z)], .03, s, 8) for x in (-1.3, 1.3) for z in (9.5, 10.5)]
@asset('grande-conduite', 'tuyaux', 'pipeline géant de la Douzi Ambrée, calorifugé, cerclé et rouillé aux joints : 4 m, 1,7 m de large')
def _(): _grande([(x, 0, 0) for x in np.linspace(0, 4, 121)], 4)
def _grande(P, l):
    i = inox(c=(.52, .52, .50), rug=.36, sale=.95); o = A.tube('coquille', P, .85, i, 72, bouts=False); attr(o, 'rouil', lambda p: np.exp(-(((p[:, 0] + .03) % 1.0 - .03) / .05) ** 2)); [A.tube('cerclage', [(x - .03, 0, 0), (x + .03, 0, 0)], .862, acier((.17, .095, .055), 1.0, 'cerclage', .6), 72) for x in np.arange(.04, l, 1.0)]; boulons([(x, .87 * math.cos(a), .87 * math.sin(a)) for x in np.arange(.04, l, 1.0) for a in np.arange(12) * TAU / 12], [(0, math.cos(a), math.sin(a)) for _ in np.arange(.04, l, 1.0) for a in np.arange(12) * TAU / 12], .013)
@asset('grande-conduite-coude', 'tuyaux', 'coude du pipeline géant, à segments : part vers +x, sort vers +z')
def _():
    i = inox(c=(.52, .52, .50), rug=.36, sale=.95); R_ = 1.7; n = 6; P = [(R_ * math.sin(a), 0, R_ - R_ * math.cos(a)) for a in np.linspace(0, PI / 2, n + 1)]
    A.tube('segments', P, .85, i, 64, bouts=False)
    for k in range(n): a, b = np.array(P[k]), np.array(P[k + 1]); d = (b - a) / np.linalg.norm(b - a); A.tube('cerclage', [b - d * .035, b + d * .035], .866, acier((.17, .095, .055), 1.0, 'cerclage', .6), 64)
@asset('portique-conduite', 'acier', 'portique d\'acier croisillonné qui porte le pipeline géant à 7 m de haut')
def _():
    s = acier((.13, .155, .15), .9, 'acier_portique'); h = 6.05
    for y in (-1.5, 1.5): [profile('poteau', (x, y, 0), (x, y, h), s, .22, .22, .012, up=(0, 1, 0)) for x in (-.6, .6)]; [A.planche('massif', (.6, .6, .45), betonb(), (x, y, .18), ar=.01) for x in (-.6, .6)]; [profile('lisse', (-.6, y, z), (.6, y, z), s, .10, .08, .007) for z in (1.5, 3.0, 4.5)]; [profile('croix', (-.6, y, z), (.6, y, z + 1.5), s, .06, .06, .006, type_='L', up=(0, 1, 0)) for z in (0, 1.5, 3.0, 4.5)]
    for x in (-.6, .6): profile('traverse', (x, -1.75, h), (x, 1.75, h), s, .28, .18, .012); [profile('croix', (x, -1.5 * k, z), (x, 1.5 * k, z + 2.6), s, .06, .06, .006, type_='L', up=(1, 0, 0)) for z, k in ((.3, 1), (3.2, -1))]
    for y in (-.55, .55): A.planche('sabot', (1.5, .30, .34), s, (0, y * 1.1, h + .28), (.55 * np.sign(y), 0, 0), ar=.01)
@asset('hangar-terminal', 'facades', 'bardage de tôle du terminal, soubassement de brique et bandeau vitré : 4 m sur 7 m')
def _():
    t = tole((.30, .31, .27), 'bardage'); mur(LM, 1.4, mat=brique(), g=61, joints=False); s = acier((.10, .125, .12), .9, 'acier_auvent')
    for i, x in enumerate((-1.5, -.5, .5, 1.5)): ondulee('bardage', 1.03, 3.1, t, .125, .018, courbe=lambda v, x=x: v + [x, .05, 1.4], g=i); ondulee('bardage', 1.03, 1.2, t, .125, .018, courbe=lambda v, x=x: v + [x, .05, 5.8], g=i + 4)
    fenetre(-2, 2, 4.5, 5.8, 8, 2, y=.06, vitre=carreau_jauni(), lum=interieur(37)); [profile('lisse', (-2, .02, z), (2, .02, z), s, .12, .06, .007) for z in (1.42, 4.48, 5.82)]; A.planche('rive', (4, .16, .22), zinc(), (0, .02, 7.02), ar=.01); A.planche('fond', (4, .03, 5.6), noirci(), (0, .30, 4.2), ar=0)
@asset('hangar-porte', 'facades', 'porte de hangar du terminal, rideau de tôle à demi levé, lampe au-dessus : 4 m sur 7 m')
def _():
    t = tole((.30, .31, .27), 'bardage'); s = acier((.10, .125, .12), .9, 'acier_auvent'); [A.planche('pile', (.36, .30, 4.4), brique(), (x, .15, 2.2), ar=.004) for x in (-1.82, 1.82)]; [ondulee('bardage', 1.03, 2.6, t, .125, .018, courbe=lambda v, x=x: v + [x, .05, 4.4], g=i) for i, x in enumerate((-1.5, -.5, .5, 1.5))]; profile('linteau', (-2, .10, 4.35), (2, .10, 4.35), s, .30, .16, .010); r = tole((.17, .22, .21), 'rideau'); semer('lame', boite(3.24, .022, .088), [((0, .14 + .010 * (i % 2), 2.45 + i * .09), np.eye(3)) for i in range(20)], r); A.planche('barre', (3.24, .06, .10), jaune(), (0, .14, 2.38), ar=.01); [profile('glissiere', (x, .14, 0), (x, .14, 4.3), s, .09, .06, .006, type_='U', up=(0, 1, 0)) for x in (-1.63, 1.63)]; sombre(-1.66, 1.66, 0, 4.4, 1.2); A.maille('sol', [(-1.66, 0, .01), (1.66, 0, .01), (1.66, 1.2, .01), (-1.66, 1.2, .01)], [(0, 1, 2, 3)], humide()); A.planche('rive', (4, .16, .22), zinc(), (0, .02, 7.02), ar=.01); lampe_mur(0, 5.0, .03); plaque(1.5, .42, [('QUAI 7', .72, .5)], (0, -.0, 5.6), nom='quai7', fond=(30, 52, 92), encre=(236, 232, 218))
@asset('transpalette', 'quais', 'transpalette à main, orange écaillé')
def _():
    c = acier((.50, .17, .02), .7, 'orange_tp'); [A.planche('fourche', (.16, 1.15, .05), c, (x, -.25, .10), ar=.012) for x in (-.19, .19)]; A.planche('bloc', (.50, .22, .28), c, (0, .42, .22), ar=.02); A.tour('verin', [(.05, 0, 'v'), (.05, .35, 'v'), (.03, .36), (.03, .44), (0, .44)], piece(), (0, .45, .30), n=24, lis=2); A.tube('timon', [(0, .52, .34), (0, .80, 1.10)], .022, c, 12); A.tube('poignee', [(-.0, .80, 1.10), (-.14, .83, 1.17), (-.12, .87, 1.29), (.12, .87, 1.29), (.14, .83, 1.17), (0, .80, 1.10)], .015, noir(), 10); n = noir()
    for x in (-.10, .10):
        with au((x, .50, .09), (0, PI / 2, 0)): A.tour('roue', [(0, -.03), (.09, -.03, 'v'), (.09, .03, 'v'), (0, .03)], n, n=30, lis=2)
    for x in (-.19, .19):
        with au((x, -.70, .045), (0, PI / 2, 0)): A.tour('galet', [(0, -.04), (.042, -.04, 'v'), (.042, .04, 'v'), (0, .04)], n, n=24, lis=2)
@asset('cuve-ibc', 'quais', 'cubitainer d\'un mètre cube dans sa cage, bière au fond, sur palette')
def _():
    with au((0, 0, 0)): K._palette()
    p = Q.matiere('bidon_blanc', (.60, .60, .54), (.48, .46, .38), .38, 'lisse', 30, .0008); A.planche('bidon', (1.10, .92, .92), p, (0, 0, .64), ar=.07); A.tour('bouchon', [(.12, 0, 'v'), (.12, .05, 'v'), (0, .05)], rouge(), (0, 0, 1.10), n=30, lis=2); g = galva(.8); w, d = .58, .49
    for z in np.linspace(.20, 1.12, 7): A.tube('cage', [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)], .009, g, 8, ferme=True)
    for x in np.linspace(-w, w, 7): [A.tube('cage', [(x, s * (d + .008), .17), (x, s * (d + .008), 1.13)], .009, g, 8) for s in (-1, 1)]
    for y in np.linspace(-d, d, 6)[1:-1]: [A.tube('cage', [(s * (w + .008), y, .17), (s * (w + .008), y, 1.13)], .009, g, 8) for s in (-1, 1)]
    A.planche('etiquette', (.34, .004, .26), Q.matiere('papier_sale', (.55, .50, .38), (.42, .37, .26), .8, 'papier'), (0, -d - .020, .74), ar=.0005); A.tube('vanne', [(0, -.44, .24), (0, -.60, .24)], .03, noir(), 16); A.planche('manette', (.13, .02, .02), rouge(), (0, -.58, .285), ar=.004)
@asset('sol-de-quai', 'sol', 'chaussée de béton mouillée du terminal, ornières et flaques : 4 m sur 4 m')
def _(): dalle_(-2, 2, -2, 2, 0, humide(), 60, .012)
@asset('mur-de-soutenement', 'quais', 'mur de soutènement de gros blocs au pied de la ville, barbacanes qui suintent : 4 m sur 3,5 m')
def _():
    p = Q.matiere('bloc_soutenement', (.235, .215, .175), (.12, .11, .09), .9, 'pierre', 24, .006); R = A.R; M = []
    for j in range(7):
        x = -2 - (j % 2) * .35
        while x < 2: w = R.uniform(.55, .95); a, b = max(-2, x), min(2, x + w); x += w; b - a > .05 and A.planche('bloc', (b - a - .012, .5, .488), p, ((a + b) / 2, .25 + R.uniform(-.02, .015), .25 + j * .5), ar=.022, jeu=.008, coupes=6)
    A.planche('fond', (4, .35, 3.5), Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001), (0, .28, 1.75), ar=0); [(A.tube('barbacane', [(x, .1, z), (x, -.10, z - .01)], .045, galva(1.0), 18, bouts=False), A.maille('suint', [(x - .05, -.022, z - .04), (x + .05, -.022, z - .04), (x + .10, -.024, 0), (x - .09, -.024, 0)], [(0, 1, 2, 3)], Q.matiere('mousse', (.060, .075, .020), (.030, .040, .012), .6, 'plante', 60, .003))) for x, z in ((-1.1, 1.1), (.9, 1.7))]

# ---------------------------------------------------------------- les fonds de cave
@asset('voute-brique', 'interieurs', 'travée de cave voûtée en brique, deux piliers : 4 m sur 4 m, 3,4 m sous clé')
def _():
    b = brique(); n = 40; a = np.linspace(PI, 0, n); R_ = 1.72; f = 1.25; z0 = 2.0; A.contour('voute', [(-2, z0), (-R_, z0), *[(R_ * math.cos(t), z0 + f * math.sin(t)) for t in a], (R_, z0), (2, z0), (2, 3.5), (-2, 3.5)], 4.0, b, (0, 0, 0), ar=.0, trous=())
    for s in (-1, 1):
        for y in (-1.72, 1.72): A.planche('pilier', (.56 if abs(y) else .56, .56, z0), b, (s * 1.72, y, z0 / 2), ar=.006); A.planche('dé', (.66, .62, .22), pierre_ap(), (s * 1.70, y, .11), ar=.02); A.planche('imposte', (.64, .62, .10), pierre_ap(), (s * 1.71, y, z0 - .05), ar=.015)
    for s in (-1, 1): A.contour('arc', [(-1.44, z0 - .7), *[(1.44 * math.cos(t), z0 - .7 + .62 * math.sin(t)) for t in a], (1.44, z0 - .7), (1.44, z0 + .02), (-1.44, z0 + .02)][1:], .50, b, (s * 1.74, 0, 0), (0, 0, PI / 2), ar=.0)
@asset('sol-de-cave', 'sol', 'sol de cave trempé, caniveau central et grilles : 4 m sur 4 m')
def _(): dalle_(-2, -.16, -2, 2, 0, humide(), 40, .010); dalle_(.16, 2, -2, 2, 0, humide(), 40, .010); A.planche('fond', (.32, 4, .02), humide(), (0, 0, -.10), ar=0); [A.planche('rive', (.02, 4, .12), noirci(), (s * .16, 0, -.055), ar=.002) for s in (-1, 1)]; semer('barreau', boite(.30, .012, .03), [((0, y, -.014), np.eye(3)) for y in np.arange(-1.98, 2, .035)], rouille_())
@asset('porte-frigo', 'interieurs', 'porte de chambre froide en inox, gros levier et charnières : 2,3 m')
def _():
    i = inox(sale=.7); A.planche('cadre', (1.5, .10, 2.35), galva(.8), (0, -.05, 1.175), ar=.01); A.planche('joint', (1.28, .03, 2.14), noir(), (0, -.11, 1.10), ar=.01); A.planche('porte', (1.22, .12, 2.08), i, (0, -.18, 1.09), ar=.025); [A.planche('penture', (.50, .03, .09), piece(), (-.44, -.255, z), ar=.006) for z in (.45, 1.75)]; [A.tour('charniere', [(.03, -.08, 'v'), (.03, .08, 'v'), (0, .09)], piece(), (-.69, -.22, z), n=20) for z in (.45, 1.75)]; A.tube('levier', cintre([(.48, -.24, 1.10), (.48, -.33, 1.10), (.48, -.33, .78)], .03)[0], .018, piece(), 12); A.sphere('boule', .032, noir(), (.48, -.33, .76), n=18); A.planche('gache', (.16, .05, .12), piece(), (.60, -.26, 1.10), ar=.01); C.cadran(.07, (.15, -.245, 1.62), 0, nom='froid', titre='FROID', unite='°C', val=2, mx=20); plaque(.42, .16, [('FROID 3', .7, .5)], (-.1, -.246, 1.85), nom='froid3', fond=(30, 52, 92), encre=(236, 232, 218))
@asset('evaporateur', 'interieurs', 'évaporateur de chambre froide au plafond, deux hélices, givre : 1,6 m')
def _():
    c = acier((.44, .45, .43), .6, 'caisse_froid'); A.planche('caisse', (1.6, .55, .50), c, (0, -.30, -.30), ar=.02); [A.tube('suspente', [(x, y, -.06), (x, y, 0)], .008, galva(1.0), 8) for x in (-.7, .7) for y in (-.1, -.5)]
    for x in (-.40, .40):
        with au((x, -.59, -.30), (PI / 2, 0, 0)): [cercle('grille', [(r, 0), (r + .004, .004), (r, .008)], noirci(), n=40, lis=1) for r in np.arange(.03, .21, .028)]; A.tour('ombre', [(.20, -.015, 'v'), (0, -.015)], Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001), n=40); [A.planche('pale', (.17, .07, .004), galva(.8), (.10 * math.cos(a), .10 * math.sin(a), -.006), (.35, 0, a), ar=.001) for a in np.arange(5) * TAU / 5]
    A.planche('bac', (1.66, .60, .05), galva(1.0), (0, -.30, -.58), ar=.008); A.tube('ecoulement', cintre([(.6, -.3, -.60), (.6, -.3, -.75), (.6, -.02, -.75), (.6, -.02, -2.2)], .05)[0], .02, cuivre(), 12); semer('ailette', boite(.0015, .48, .40), [((x, -.30, -.30), np.eye(3)) for x in np.arange(-.79, -.72, .008)], galva(.5))
def viande(): return Q.matiere('viande', (.34, .060, .040), (.60, .42, .32), .36, 'peau', 12, .002, .4)
def morceau(p, r, g): A.sphere('viande', r, viande(), p, (0, 0, g * 1.7), 18, lambda q, g=g: q * (1 + .20 * A._bruit(q, 9, g) + .06 * A._bruit(q, 30, g))[:, None])
@asset('rayonnage-viande', 'interieurs', 'rayonnage d\'inox chargé de pièces de porc et de bacs gris : 2 m')
def _():
    i = inox(sale=.6); [A.tube('montant', [(x, y, 0), (x, y, 2.0)], .016, i, 12) for x in (-.98, .98) for y in (-.05, -.55)]; g = 0
    for z in (.25, .80, 1.35, 1.90):
        [A.tube('cadre', [(-.98, y, z), (.98, y, z)], .012, i, 8) for y in (-.05, -.55)]; [A.tube('barreau', [(x, -.05, z), (x, -.55, z)], .004, i, 6) for x in np.arange(-.95, .96, .05)]
        if z > 1.8: break
        for x in np.linspace(-.72, .72, 4):
            g += 1
            if g % 3 == 0: bac((x, -.30, z + .012), .36, .46, .16); [morceau((x + dx, -.30 + dy, z + .17), (.09, .07, .05), g * 7 + int(dx * 90)) for dx in (-.08, .08) for dy in (-.12, .05)]
            else: morceau((x, -.26, z + .09), (.15, .17, .085), g); morceau((x + .07, -.42, z + .06), (.09, .08, .055), g + 40)
def bac(c, l, p, h, m=None):
    m = m or plastique((.20, .22, .23), 'gris'); x, y, z = c; e = .008; A.planche('fond', (l - .03, p - .03, e), m, (x, y, z + e / 2), ar=.002); [A.planche('paroi', d, m, q, ar=.003) for d, q in (((l, e, h), (x, y - p / 2, z + h / 2)), ((l, e, h), (x, y + p / 2, z + h / 2)), ((e, p, h), (x - l / 2, y, z + h / 2)), ((e, p, h), (x + l / 2, y, z + h / 2)))]; A.tube('bord', [(x - l / 2, y - p / 2, z + h), (x + l / 2, y - p / 2, z + h), (x + l / 2, y + p / 2, z + h), (x - l / 2, y + p / 2, z + h)], .010, m, 8, ferme=True)
@asset('pile-de-bacs', 'interieurs', 'pile de bacs gris de boucherie, celui du haut plein')
def _(): [bac((.01 * (i % 2), .012 * (i % 3), .02 + i * .20), .60, .40, .20) for i in range(4)]; [morceau((x, y, .80), (.13, .10, .06), i + 60) for i, (x, y) in enumerate(((-.14, -.06), (.14, .05), (0, .08)))]
@asset('chariot-plateaux', 'interieurs', 'chariot à plateaux d\'inox, saucisses en attente : 1,7 m')
def _():
    i = inox(sale=.6); [A.tube('montant', [(x, y, .12), (x, y, 1.70)], .014, i, 10) for x in (-.28, .28) for y in (-.24, .24)]; [A.tube('cadre', [(-.28, -.24, z), (.28, -.24, z), (.28, .24, z), (-.28, .24, z)], .012, i, 8, ferme=True) for z in (.14, 1.69)]; s = Q.matiere('saucisse_crue', (.52, .20, .15), (.42, .13, .09), .34, 'peau', 30, .001, .4)
    for k, z in enumerate(np.arange(.30, 1.6, .19)): A.planche('plateau', (.53, .46, .006), i, (0, 0, z), ar=.002); A.tube('rebord', [(-.265, -.23, z + .012), (.265, -.23, z + .012), (.265, .23, z + .012), (-.265, .23, z + .012)], .005, i, 6, ferme=True); k % 3 != 1 and [A.tube('saucisse', np.stack([x + .004 * np.sin(u_ * 2), .195 * u_, 0 * u_ + z + .023], 1), .0175 * np.sqrt(np.clip(1.02 - np.abs(u_) ** 14, .04, 1)), s, 14) for x in np.arange(-.22, .23, .044) for u_ in (np.linspace(-1, 1, 23),)]
    for x in (-.28, .28):
        for y in (-.24, .24):
            with au((x, y, .05), (0, PI / 2, 0)): A.tour('roulette', [(0, -.014), (.05, -.014, 'v'), (.05, .014, 'v'), (0, .014)], noir(), n=22, lis=2)
            A.planche('chape', (.04, .05, .06), galva(.8), (x, y, .10), ar=.004)
@asset('rail-de-jambons', 'interieurs', 'jambons qui sèchent sous un rail de plafond : 2 m')
def _():
    profile('rail', (-1, 0, -.05), (1, 0, -.05), noirci(), .08, .05, .006); [A.tube('suspente', [(x, 0, -.02), (x, 0, 0)], .01, noirci(), 8) for x in (-.9, .9)]; ch = Q.matiere('jambon_cru', (.42, .130, .085), (.56, .32, .20), .42, 'peau', 24, .0012, .4); R = A.R
    for i, x in enumerate(np.linspace(-.85, .85, 8)): l = R.uniform(.62, .78); A.tube('corde', [(x, 0, -.09), (x, 0, -.28)], .004, Q.matiere('corde_linge', (.55, .53, .47), (.35, .33, .29), .9, 'tissu'), 6); t = R.uniform(.11, .135); A.sphere('jambon', (t, t * .78, l / 2), ch, (x, 0, -.26 - l / 2), (0, 0, R.uniform(0, 6)), 26, lambda q, g=i: q * np.c_[(k := .62 - .42 * np.tanh(q[:, 2] / .2) + .05 * A._bruit(q, 9, g)), k, 1 + 0 * k])

# ---------------------------------------------------------------- la Traversée tiède, les Paliers
def carreaux_tiedes(): return carreau((.46, .40, .25), (.36, .30, .17), 'carreaux_tiedes', .15, .75)
@asset('couloir-tiede', 'interieurs', 'travée de la Traversée tiède : couloir carrelé, conduites de bière chaudes au plafond, lumière dorée : 4 m')
def _():
    c = carreaux_tiedes(); b = crepi(.25, (.44, .36, .22), 'crepi_tiede'); w, h = 1.15, 2.7
    for s in (-1, 1): A.planche('carreaux', (4, .12, 1.65), c, (0, s * (w + .06), .825), ar=0); A.planche('haut', (4, .12, h - 1.65), b, (0, s * (w + .06), 1.65 + (h - 1.65) / 2), ar=0); A.planche('lisse', (4, .03, .07), Q.matiere('frise', (.11, .045, .025), (.07, .03, .02), .3, 'lisse'), (0, s * (w - .012), 1.66), ar=.006)
    A.planche('plafond', (4, 2 * w + .24, .12), b, (0, 0, h + .06), ar=0); dalle_(-2, 2, -w, w, .001, carreau((.20, .16, .11), (.145, .11, .075), 'sol_tiede', .20, .7), 30, .004)
    for y, z, r, m in ((-.85, 2.42, .11, cuivre()), (-.58, 2.50, .06, cuivre()), (.85, 2.40, .13, galva(1.0)), (.55, 2.52, .05, inox(sale=.8)), (.95, 2.10, .045, cuivre())): A.tube('conduite', [(-2, y, z), (2, y, z)], r, m, 26, bouts=False); [cercle_x(x, y, z, r, m) for x in (-1.2, .8)]; [A.tube('etrier', [(x, y - r - .01, h), (x, y - r - .01, z), *[(x, y + (r + .01) * math.cos(t), z + (r + .01) * math.sin(t)) for t in np.linspace(PI, TAU, 9)], (x, y + r + .01, h)], .006, noirci(), 6) for x in (-.3, 1.6)]
    A.tube('neon', [(-.55, 0, 2.60), (.55, 0, 2.60)], .022, lueur('neon_dore', (1, .58, .16), 16), 14); A.planche('reglette', (1.25, .12, .05), galva(.8), (0, 0, 2.65), ar=.005); A.tube('plinthe', [(-2, -w + .03, .09), (2, -w + .03, .09)], .035, cuivre(), 16, bouts=False)
def cercle_x(x, y, z, r, m):
    with au((x, y, z), (0, PI / 2, 0)): cercle('bride', [(r, -.03, 'v'), (r + .035, -.03, 'v'), (r + .035, .03, 'v'), (r, .03, 'v')], m, n=32, lis=1); boulons([((r + .02) * math.cos(a), (r + .02) * math.sin(a), .03) for a in np.arange(8) * TAU / 8], [(0, 0, 1)] * 8, .007)
@asset('passe-plat-mure', 'interieurs', 'le passe-plat muré de la Traversée tiède : tablette d\'inox, briques mal posées, coulures de rouille')
def _():
    R = A.R; i = inox(sale=1.0); A.planche('cadre', (1.5, .04, .08), i, (0, -.02, 1.86), ar=.004); [A.planche('cadre', (.08, .04, .92), i, (x, -.02, 1.40), ar=.004) for x in (-.71, .71)]; A.planche('tablette', (1.6, .34, .035), i, (0, -.15, .93), ar=.008); A.planche('mortier', (1.36, .03, .88), Q.matiere('mortier', (.36, .33, .27), (.22, .20, .16), .95, 'pierre', 40, .006), (0, .0, 1.39), ar=0); b = Q.matiere('brique_mur', (.34, .105, .060), (.20, .062, .040), .88, 'pierre', 50, .003)
    for j in range(11): [A.planche('brique', (.20, .07, .062), b, (np.clip(-.62 + k * .222 + (j % 2) * .10 + R.normal(0, .006), -.58, .58), -.022 + R.normal(0, .007), .995 + j * .078 + R.normal(0, .003)), (0, 0, R.normal(0, .02)), ar=.005) for k in range(6 if j % 2 == 0 else 5)]
    for k in range(16):      # la rouille a coulé de la tablette
        x = R.uniform(-.72, .72); l = R.uniform(.15, .85); w = R.uniform(.008, .030); z = np.linspace(.915, .915 - l, 9); d = w * np.linspace(1, .12, 9) * R.uniform(.7, 1.3, 9); c_ = x + .006 * np.sin(z * 14 + k); A.contour('coulure', [*zip(c_ - d, z), *zip((c_ + d)[::-1], z[::-1])], .0025, Q.matiere('rouille_mur', (.17, .065, .024), (.27, .16, .07), .9, 'pierre', 14, .001), (0, -.0015 - .0002 * k, 0), ar=0)
    plaque(.46, .17, [('PASSE-PLAT 0', .62, .52)], (0, -.045, 2.04), nom='passeplat0', fond=(196, 190, 172), encre=(92, 26, 18))
@asset('rack-a-futs', 'interieurs', 'râtelier d\'acier à fûts couchés, deux étages : 2,2 m')
def _():
    s = acier((.10, .125, .12), .9, 'acier_auvent'); [A.planche('montant', (.06, .06, 1.75), s, (x, y, .875), ar=.004) for x in (-1.1, 0, 1.1) for y in (-.06, -.60)]; R = A.R
    for z in (.18, .98):
        [A.planche('lisse', (2.26, .05, .07), s, (0, y, z), ar=.004) for y in (-.06, -.60)]
        for x in (-.82, -.28, .28, .82):
            if (x, z) == (.28, .98): continue
            with au((x, -.02, z + .25), (PI / 2, 0, R.uniform(-.02, .02))): K._fut(col=False)
@asset('rampe-bleue', 'interieurs', 'escalier de palier en béton, rampe de fer peinte en bleu : une volée de 1,75 m')
def _():
    n = 10; r = HM / 2 / n; g = .28; A.contour('volee', [(0, 0), *[p for i in range(n) for p in ((i * g, (i + 1) * r), ((i + 1) * g, (i + 1) * r))], (n * g, HM / 2 - .16), (.25, 0)], 1.1, betonb(), (0, 0, 0), ar=.006); b = bleu(); [A.tube('barreau', [(i * g + .14, -.50, (i + 1) * r), (i * g + .14, -.50, (i + 1) * r + .92)], .009, b, 8) for i in range(n)]; A.tube('main-courante', cintre([(-.05, -.50, 1.0), (.10, -.50, 1.06), (n * g - .05, -.50, HM / 2 + .95), (n * g + .10, -.50, HM / 2 + .98)], .1)[0], .024, b, 14); A.tube('lisse', [(.10, -.50, .26), (n * g - .1, -.50, HM / 2 + .10)], .012, b, 8); [A.planche('nez', (.03, 1.08, .008), noirci(), (i * g + .015, 0, (i + 1) * r + .002), ar=.001) for i in range(n)]
@asset('grille-monte-charge', 'acier', 'grille extensible de monte-charge, repliée à demi : 1,8 m sur 2,2 m')
def _():
    s = acier((.13, .135, .13), .8, 'grille_mc'); [profile('glissiere', (-.9, 0, z), (.9, 0, z), noirci(), .06, .05, .006, type_='U') for z in (.03, 2.22)]; X = np.linspace(-.88, .50, 12); [A.planche('lame', (2.14, .014, .030), s, (x, 0, 1.125), (0, PI / 2, 0), ar=.002) for x in X]; d = X[1] - X[0]; l = .34
    for k, z in enumerate((.35, .85, 1.35, 1.85)):
        for i in range(len(X) - 2): [A.tube('ciseau', [(X[i], -.014 * q, z - q * .17), (X[i + 2], -.014 * q, z + q * .17)], .006, s, 6) for q in (-1, 1)]
        semer('rivet', rond([(.0001, -.022), (.010, -.020), (.010, .020), (.0001, .022)], 8), [((x, 0, z), np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]])) for x in X[1:-1]], piece())
    A.tube('poignee', [(.53, -.05, .95), (.56, -.09, 1.0), (.56, -.09, 1.25), (.53, -.05, 1.3)], .012, piece(), 10)
@asset('boitier-appel', 'interieurs', 'boîtier jaune d\'appel du monte-charge, trois boutons : monter, descendre, arrêt')
def _():
    A.planche('boitier', (.13, .09, .30), jaune(), (0, -.05, 0), ar=.014)
    for z, c, n in ((.085, (.045, .16, .06), 'b_vert'), (0, (.03, .03, .03), 'b_noir'), (-.085, (.42, .02, .02), 'b_rouge')):
        with au((0, -.095, z), (PI / 2, 0, 0)): cercle('bague', [(.023, 0), (.031, .0, 'v'), (.031, .012), (.023, .012)], piece(), n=28, lis=2); A.tour('bouton', [(.023, 0, 'v'), (.023, .020), (.016, .026), (0, .027)], plastique(c, n), n=28, lis=3)
    A.tube('cable', [(0, -.05, .15), (0, -.05, .30), (.02, -.02, .5)], .009, noir(), 8)

# ---------------------------------------------------------------- la cuisine commune
def email(c=(.62, .60, .53), n='blanc'): return Q.matiere('email_' + n, c, tuple(v * .82 for v in c), .16, 'lisse', 14, .0006, extra=lambda m, col, r, h: (lambda q: (m.mix(q, col, (.06, .032, .022)), m.math('ADD', r, m.math('MULTIPLY', q, .5)), h))(m.seuil(m.bruit(m.rep(), 7, 4, .6), .72, .735)))
@asset('evier-cuisine', 'mobilier', 'évier de grès à deux bacs sur meuble, égouttoir et vaisselle : 1,4 m')
def _():
    e = email(); b = B.peint((.20, .25, .20), 1.0); A.planche('meuble', (1.36, .52, .80), b, (0, -.28, .42), ar=.006); [A.planche('porte', (.42, .02, .62), b, (x, -.55, .42), ar=.008) for x in (-.45, 0, .45)]; [A.sphere('bouton', .014, piece(), (x + .16, -.575, .55), n=12) for x in (-.45, 0, .45)]; A.planche('dessus', (1.42, .60, .05), e, (0, -.30, .845), ar=.016)
    for x in (-.45, .02): o = A.planche('bac', (.40, .42, .16), e, (x, -.31, .93), ar=.03); A.planche('creux', (.34, .36, .01), Q.matiere('eau_sale', (.20, .185, .13), (.14, .13, .09), .05, 'lisse'), (x, -.31, 1.008), ar=.004)
    A.planche('credence', (1.42, .02, .55), carreau((.56, .53, .44), (.48, .45, .36), 'credence', .10, .5), (0, -.012, 1.15), ar=0); A.tube('robinet', cintre([(-.22, -.03, 1.22), (-.22, -.10, 1.22), (-.22, -.10, 1.38), (-.22, -.30, 1.38), (-.22, -.30, 1.28)], .06)[0], .011, piece(), 12)
    for i in range(6): 
        with au((.38 + i * .04, -.30, .965), (0, 1.35, 0)): A.tour('assiette', [(0, 0), (.07, .0), (.115, .018), (.117, .022), (.07, .006), (0, .006)], e, n=36, lis=2)
    [A.tour('verre', [(.028, 0, 'v'), (.034, .11, 'v'), (.031, .11, 'v'), (.026, .008), (0, .008)], A.verre('verre_eau', (.95, 1, .97), .02), (.60, -.15 - .09 * k, .872), n=22, lis=2) for k in range(3)]
@asset('gaziniere', 'mobilier', 'vieille gazinière émaillée, marmite qui mijote et poêle : 60 cm')
def _():
    e = email((.60, .56, .45), 'creme'); n = noirci(); A.planche('corps', (.60, .58, .82), e, (0, -.30, .43), ar=.018); A.planche('dosseret', (.60, .03, .26), e, (0, -.02, .97), ar=.01); A.planche('four', (.50, .025, .44), e, (0, -.60, .40), ar=.014); A.planche('hublot', (.34, .012, .22), Q.matiere('vitre_cabine', (.022, .028, .032), (.014, .018, .020), .06, 'lisse'), (0, -.616, .42), ar=.02); A.tube('poignee', [(-.21, -.60, .66), (-.21, -.65, .66), (.21, -.65, .66), (.21, -.60, .66)], .010, piece(), 10)
    for x in np.linspace(-.22, .22, 5):
        with au((x, -.595, .76), (PI / 2, 0, 0)): A.tour('bouton', [(.022, 0, 'v'), (.019, .025), (0, .028)], noir(), n=22, lis=2)
    for x in (-.15, .15):
        for y in (-.17, -.43): A.tour('bruleur', [(.05, 0, 'v'), (.045, .014), (0, .016)], n, (x, y, .842), n=26, lis=2); [A.planche('grille', (.24, .010, .012), n, (x, y, .874), (0, 0, a), ar=.002) for a in (0, PI / 2)]
    m = email((.065, .10, .17), 'bleu'); cercle('marmite', [(.115, 0), (.125, .01), (.125, .19), (.130, .195, 'v'), (.122, .195, 'v'), (.118, .02), (0, .015)], m, (-.15, -.17, .88), n=48, lis=3); A.tour('bouillon', [(.118, 0, 'v'), (0, .004)], Q.matiere('bouillon', (.34, .17, .05), (.24, .10, .03), .08, 'peau', 20, .002), (-.15, -.17, 1.045), n=40); cercle('poele', [(.09, 0), (.125, .035), (.128, .036), (.092, .004), (0, .004)], n, (.15, -.43, .88), n=44, lis=2); A.tube('queue', [(.24, -.50, .91), (.40, -.62, .94)], .010, n, 10)
@asset('radiateur-fonte', 'mobilier', 'radiateur de fonte à colonnes, peinture écaillée : 1,1 m')
def _():
    f = acier((.44, .41, .33), .8, 'fonte_creme', .5)
    for x in np.arange(-.50, .51, .065):
        for y in (-.07, -.13, -.19): A.tube('colonne', [(x, y, .14), (x, y, .72)], .021, f, 12)
        A.tube('tete', [(x, -.05, .74), (x, -.13, .775), (x, -.21, .74)], .027, f, 12); A.tube('pied', [(x, -.05, .13), (x, -.13, .11), (x, -.21, .13)], .027, f, 12)
    [A.tube('pied', [(x, y, .12), (x, y * 1.08, 0)], .018, f, 10) for x in (-.50, .475) for y in (-.06, -.20)]; A.tube('alim', cintre([(.53, -.13, .70), (.66, -.13, .70), (.66, -.13, 0)], .04)[0], .012, cuivre(), 12); A.tour('robinet', [(.022, 0, 'v'), (.028, .05), (0, .055)], noir(), (.66, -.13, .71), n=20, lis=2)
@asset('table-formica', 'mobilier', 'table de cuisine en formica, toile cirée, pieds tubulaires : 1,4 m')
def _():
    t = carreau((.50, .10, .07), (.58, .54, .44), 'toile_ciree', .08, .25, (.50, .40, .32)); A.planche('plateau', (1.40, .80, .03), Q.matiere('formica', (.55, .42, .18), (.45, .33, .12), .22, 'lisse', 30), (0, 0, .735), ar=.006); A.planche('toile', (1.30, .84, .004), t, (0, 0, .753), ar=.001); [A.planche('retombee', (1.30, .003, .13), t, (0, s * .42, .69), (s * .06, 0, 0), ar=.001) for s in (-1, 1)]; [A.tube('pied', [(x * .60, y * .33, .72), (x * .66, y * .37, 0)], .018, piece(), 12) for x in (-1, 1) for y in (-1, 1)]; A.planche('chant', (1.41, .81, .020), piece(), (0, 0, .735), ar=.002)
@asset('chaise-formica', 'mobilier', 'chaise de cuisine tubulaire à dossier de formica')
def _():
    c = piece(); f = Q.matiere('formica', (.55, .42, .18), (.45, .33, .12), .22, 'lisse', 30); A.planche('assise', (.38, .38, .022), f, (0, 0, .45), ar=.008); [A.tube('cadre', cintre([(s * .17, -.19, 0), (s * .16, -.16, .44), (s * .16, .17, .44), (s * .17, .22, .86)], .05)[0], .011, c, 10) for s in (-1, 1)]; [A.tube('pied', [(s * .16, .15, .44), (s * .18, .21, 0)], .011, c, 10) for s in (-1, 1)]; A.planche('dossier', (.37, .016, .18), f, (0, .205, .77), (-.12, 0, 0), ar=.006)
@asset('suspension-emaillee', 'eclairage', 'suspension d\'atelier en tôle émaillée verte, allumée')
def _():
    v = Q.matiere('email_vert', (.035, .085, .055), (.020, .050, .032), .2, 'lisse'); cercle('abat-jour', [(.03, 0), (.05, -.02), (.09, -.07), (.20, -.14), (.205, -.145, 'v'), (.200, -.147, 'v'), (.088, -.078), (.045, -.03), (.03, -.01)], v, (0, 0, -.60), n=56, lis=3); A.sphere('ampoule', (.032, .032, .042), lueur('ampoule_palier', (1, .62, .24), 22), (0, 0, -.69), n=18); A.tour('douille', [(.022, -.06, 'v'), (.022, .03, 'v'), (.008, .05), (0, .05)], noir(), (0, 0, -.60), n=20); A.tube('fil', [(0, 0, -.55), (0, 0, 0)], .004, noir(), 8); A.tour('pavillon', [(.05, -.03), (.055, 0, 'v'), (0, 0)], v, n=28, lis=3)
@asset('etagere-vaisselle', 'mobilier', 'étagère de cuisine commune : casseroles, chopes dépareillées, bocaux : 1,2 m')
def _():
    b = Q.bois('chene'); [A.planche('tablette', (1.2, .24, .028), b, (0, -.13, z), ar=.004) for z in (.0, .36, .72)]; [A.planche('joue', (.80, .24, .024), b, (x, -.13, .36), (0, PI / 2, 0), ar=.004) for x in (-.60, .60)]; R = A.R; Cs = [((.40, .155, .075), 'terre'), ((.60, .56, .45), 'creme'), ((.065, .10, .17), 'bleu'), ((.62, .60, .53), 'blanc')]
    for z in (.014, .374):
        x = -.50
        while x < .5: r = R.uniform(.035, .075); h = r * R.uniform(1.4, 2.6); c, n = Cs[int(R.integers(4))]; cercle('pot', [(r * .85, 0), (r, .01), (r, h), (r * .92, h, 'v'), (r * .9, .01), (0, .008)], email(c, n), (x + r, -.13 + R.uniform(-.03, .03), z), n=32, lis=2); r < .05 and A.tube('anse', [(x + r, -.13 - r, z + h * .8), (x + r, -.13 - r - .035, z + h * .7), (x + r, -.13 - r - .035, z + h * .35), (x + r, -.13 - r, z + h * .25)], .006, email(c, n), 8); x += 2 * r + R.uniform(.01, .05)
    for i, x in enumerate(np.linspace(-.48, .48, 6)): A.tube('crochet', [(x, -.24, -.014), (x, -.24, -.06)], .003, piece(), 6); q = R.uniform(.05, .085); cercle('casserole', [(q * .9, 0), (q, .01), (q, .07), (q * .95, .07, 'v'), (q * .9, .01), (0, .008)], cuivre() if i % 2 else piece(), (x, -.24, -.22 - q), (PI / 2, 0, 0), n=36, lis=2); A.tube('queue', [(x, -.24, -.22), (x, -.24, -.06)], .006, noirci(), 8)

@asset('sol-carrele', 'sol', 'sol de cuisine en carreaux de ciment usés, rouge et crème : 4 m sur 4 m')
def _(): dalle_(-2, 2, -2, 2, 0, carreau((.235, .075, .045), (.40, .34, .23), 'ciment', .20, .7), 30, .004)
@asset('plafond-de-logement', 'interieurs', 'plafond de plâtre taché par les fuites, solives apparentes par endroits : 4 m sur 4 m')
def _():
    A.planche('plafond', (4, 4, .10), crepi(.20, (.50, .45, .35), 'platre'), (0, 0, .05), ar=0); [A.planche('solive', (.14, 4, .16), Q.bois('brut'), (x, 0, -.07), ar=.01) for x in (-1.5, -.5, .5, 1.5)]; A.tube('tuyau', [(-2, 1.2, -.22), (2, 1.2, -.22)], .035, cuivre(), 14, bouts=False); A.tube('tuyau', [(-2, 1.34, -.21), (2, 1.34, -.21)], .022, galva(1.0), 12, bouts=False)
@asset('pignon-de-toit', 'toits', 'pignon de crépi sous un toit à deux pans, lucarne ronde : 8 m de large')
def _():
    t = np.arange(24) * TAU / 24; A.contour('pignon', [(-4, 0), (4, 0), (0, 1.88)], .26, crepi(.34), (0, .13, 0), ar=.004, trous=[[(.24 * math.cos(a), .78 + .24 * math.sin(a)) for a in t]]); bague((0, .0, .78), (0, 1, 0), .26, .035, pierre_ap()); A.tube('croisillon', [(-.24, .06, .78), (.24, .06, .78)], .012, menuiserie(), 6); A.tube('croisillon', [(0, .06, .54), (0, .06, 1.02)], .012, menuiserie(), 6); A.maille('vitre', [(.25 * math.cos(a), .09, .78 + .25 * math.sin(a)) for a in t], [tuple(range(24))], vitre_noire(), angle=1)
@asset('faitage-de-tuiles', 'toits', 'faîtière de tuiles rondes scellées au mortier : 4 m')
def _():
    te = Z.terre('rouge'); S = [(.115 * math.cos(a), -.085 * math.sin(a)) for a in np.linspace(0, PI, 10)] + [(.095 * math.cos(a), -.068 * math.sin(a)) for a in np.linspace(PI, 0, 10)]; [A.tube('faitiere', [(x, 0, .01 + .006 * (i % 2)), (x + .44, 0, .0)], [1.0, .90], te, section=S, angle=40) for i, x in enumerate(np.arange(-2, 1.9, .40))]; A.planche('mortier', (4, .20, .05), Q.matiere('mortier', (.36, .33, .27), (.22, .20, .16), .95, 'pierre', 40, .006), (0, 0, -.005), ar=.01, jeu=.004, coupes=30)

# ---------------------------------------------------------------- l'atelier du monte-charge
@asset('etabli-etau', 'mobilier', 'établi de mécanicien, étau de fonte, pignons et chiffons : 2 m')
def _():
    b = Q.bois('brut'); s = gris(); [A.planche('plateau', (2.0, .22, .06), b, (0, -.12 - k * .225, .86), ar=.008, jeu=.004) for k in range(3)]; [A.planche('pied', (.83, .08, .08), b, (x, y, .415), (0, PI / 2, 0), ar=.006) for x in (-.92, .92) for y in (-.08, -.62)]; A.planche('tablette', (1.9, .58, .03), b, (0, -.35, .22), ar=.004); e = acier((.055, .09, .13), .8, 'etau')
    with au((.62, -.50, .89)): A.tour('socle', [(.10, 0, 'v'), (.10, .025), (.06, .05), (.06, .09, 'v'), (0, .09)], e, n=32, lis=2); A.planche('corps', (.11, .26, .09), e, (0, .02, .13), ar=.015); A.planche('mors', (.15, .05, .10), e, (0, .04, .20), ar=.01); A.planche('mors', (.15, .05, .10), e, (0, -.05, .20), ar=.01); A.tube('vis', [(0, -.07, .13), (0, -.27, .13)], .016, piece(), 14); A.tube('barre', [(-.13, -.25, .13), (.13, -.25, .13)], .008, piece(), 10); [A.sphere('boule', .014, piece(), (x, -.25, .13), n=12) for x in (-.13, .13)]
    for x, y, r, n in ((-.60, -.35, .16, 24), (-.28, -.50, .09, 16), (-.05, -.28, .12, 20)): a = np.arange(n * 4) * TAU / n / 4; q = r * (1 + .07 * np.array([1, 1, -.3, -.3])[np.arange(n * 4) % 4]); A.contour('pignon', list(zip(q * np.cos(a), q * np.sin(a))), .04, acier((.12, .11, .10), .8, 'fonte_grasse', .4), (x, y, .91), (PI / 2, 0, 0), ar=.002, trous=[[(r * .2 * math.cos(t), r * .2 * math.sin(t)) for t in np.arange(16) * TAU / 16]])
    for i in range(5): A.tube('cle', [(.05 + i * .07, -.15, .90), (.08 + i * .07, -.33, .90)], .007, piece(), 8)
    for x in (-.5, .1, .6): bac((x, -.33, .236), .42, .38, .22, tole((.17, .22, .21), 'rideau'))
@asset('moteur-electrique', 'usine', 'gros moteur électrique à ailettes et son réducteur, sur châssis : 1 m')
def _():
    v = acier((.065, .15, .115), .7, 'vert_moteur'); r = .22
    with au((-.45, 0, .38), (0, PI / 2, 0)): A.tour('stator', [(0, 0), (r * .8, .0), (r * .92, .04, 'v'), (r * .92, .52, 'v'), (r * .8, .57), (0, .58)], v, n=64, lis=3); semer('ailette', boite(.035, .006, .44), [(((r + .005) * math.cos(a), (r + .005) * math.sin(a), .28), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])) for a in np.arange(40) * TAU / 40], v); A.tube('arbre', [(0, 0, .55), (0, 0, 1.0)], .03, piece(), 18)
    A.planche('boite-bornes', (.18, .16, .12), v, (-.18, 0, .66), ar=.012); A.planche('reducteur', (.30, .36, .46), v, (.32, 0, .36), ar=.03); boulons([(.32 + a, -.185, .36 + b) for a in (-.11, .11) for b in (-.18, 0, .18)], [(0, -1, 0)] * 6, .012); A.tube('sortie', [(.32, -.18, .30), (.32, -.42, .30)], .035, piece(), 18); [profile('chassis', (-.55, y, .06), (.55, y, .06), noirci(), .12, .08, .008, type_='U') for y in (-.18, .18)]; A.tube('cable', [(-.18, .08, .66), (-.18, .25, .60), (-.3, .32, .1), (-.6, .36, .01)], .012, noir(), 10); plaque(.16, .09, [('7,5 kW', .5, .6)], (.32, -.184, .52), nom='moteur75')
@asset('etagere-pieces', 'mobilier', 'rayonnage de pièces détachées : boîtes, poulies, bobines de câble : 1,8 m')
def _():
    s = acier((.13, .16, .155), .9, 'rayonnage'); R = A.R; [profile('montant', (x, y, 0), (x, y, 2.1), s, .045, .045, .003, type_='L', up=(0, 1, 0)) for x in (-.9, .9) for y in (-.04, -.48)]
    for z in (.12, .60, 1.08, 1.56, 2.04):
        A.planche('tablette', (1.8, .46, .03), s, (0, -.26, z), ar=.004)
        if z > 2: break
        x = -.84
        while x < .62:
            k = int(R.integers(4)); w = R.uniform(.18, .32)
            if k == 0: bac((x + w / 2, -.26, z + .016), w, .36, .16, plastique(((.42, .035, .035), (.06, .13, .28), (.55, .34, .03))[int(R.integers(3))], f'bac{int(w * 100) % 3}')); semer('boulon', rond([(.0001, 0), (.013, 0), (.013, .010), (.0065, .0105), (.0065, .042), (.0001, .042)], 6), [((x + w / 2 + R.uniform(-.4, .4) * w, -.26 + R.uniform(-.15, .15), z + .12 + R.uniform(0, .04)), C.base(R.normal(0, 1, 3))) for _ in range(70)], piece())
            elif k == 1: A.planche('carton', (w, .34, R.uniform(.18, .32)), Q.matiere('carton', (.34, .22, .11), (.25, .15, .07), .85, 'papier', 30, .0008), (x + w / 2, -.26, z + .17), ar=.004)
            elif k == 2: cercle('bobine', [(.05, 0, 'v'), (.13, 0, 'v'), (.13, .015, 'v'), (.06, .016, 'v'), (.06, .17, 'v'), (.13, .171, 'v'), (.13, .186, 'v'), (.05, .186, 'v')], Q.bois('brut'), (x + .14, -.26, z + .016), n=36, lis=1); [bague((x + .14, -.26, z + .04 + .022 * q), (0, 0, 1), .085, .011, noir()) for q in range(6)]; w = .28
            else: [A.tour('poulie', [(0, 0), (.02, 0), (.11, .0, 'v'), (.09, .02), (.11, .04, 'v'), (0, .04)], acier((.12, .11, .10), .8, 'fonte_grasse', .4), (x + .12, -.26, z + .016 + q * .042), n=36, lis=2) for q in range(4)]; w = .24
            x += w + R.uniform(.02, .06)
@asset('panneau-outils', 'mobilier', 'panneau d\'outils d\'atelier, chaque outil dans sa silhouette peinte : 1,6 m')
def _():
    A.planche('panneau', (1.6, .02, 1.0), B.peint((.24, .29, .25), 1.2), (0, -.012, .5), ar=.003); p = piece(); b = Q.bois('clair'); R = A.R
    for i in range(7): x = -.70 + i * .085; l = .36 - i * .03; A.tube('cle', [(x, -.035, .88), (x, -.035, .88 - l)], .008, p, 8); [A.sphere('tete', (.020, .008, .024), p, (x, -.035, z), n=14) for z in (.88, .88 - l)]
    for x in (.02, .18): A.tube('manche', [(x, -.04, .84), (x, -.04, .48)], .014, b, 10); A.planche('marteau', (.13, .035, .035), noirci(), (x, -.04, .85), ar=.006)
    A.contour('scie', [(.34, .42), (.48, .44), (.72, .86), (.69, .88)], .003, p, (0, -.03, 0), ar=.0005); A.planche('poignee', (.14, .025, .11), b, (.40, -.03, .41), ar=.02)
    for i in range(6): x = -.68 + i * .11; A.tube('tournevis', [(x, -.035, .30), (x, -.035, .12)], .004, p, 8); A.tube('manche', [(x, -.035, .40), (x, -.035, .30)], .013, plastique(((.42, .035, .035), (.55, .34, .03))[i % 2], ('rouge', 'jaune')[i % 2]), 10)
    for x in (.12, .36, .60): bague((x, -.035, .22), (0, 1, 0), .085, .014, noir()); bague((x + .006, -.05, .21), (0, 1, 0), .075, .012, noir())
@asset('noeud-de-conduites', 'tuyaux', 'nœud d\'entretien : trois conduites qui se croisent, vannes rouges et manomètres : 2 m')
def _():
    c, i, g = cuivre(), inox(sale=.8), galva(1.0); conduite([(-1, -.20, .6), (-.3, -.20, .6), (-.3, -.20, 1.7), (1, -.20, 1.7)], .09, g); conduite([(-1, -.42, 1.4), (.35, -.42, 1.4), (.35, -.42, .35), (1, -.42, .35)], .06, c); conduite([(-.65, -.30, 0), (-.65, -.30, 2.2)], .05, i); conduite([(.70, -.24, 0), (.70, -.24, 2.2)], .07, c)
    for p, q in (((-.3, -.31, 1.15), (PI / 2, 0, 0)), ((.0, -.50, 1.4), (PI / 2, 0, 0)), ((.70, -.33, 1.05), (PI / 2, 0, 0))):
        with au(p, q): A.tour('tige', [(.022, -.05, 'v'), (.022, .06, 'v'), (0, .06)], piece(), n=18); 
        with au((p[0], p[1] - .07, p[2]), q): volant(.12, rouge())
    C.cadran(.06, (-.75, -.44, 1.52), 0); C.cadran(.06, (.45, -.50, .62), 0); profile('support', (-.95, -.03, .95), (.95, -.03, .95), noirci(), .08, .05, .006, type_='U'); profile('support', (-.95, -.03, 1.95), (.95, -.03, 1.95), noirci(), .08, .05, .006, type_='U')
@asset('zinc-de-comptoir', 'mobilier', 'comptoir de zinc de bar de palier, tireuse à trois becs, chopes : 2,4 m')
def _():
    b = B.peint((.105, .050, .030), .8); A.planche('caisse', (2.4, .50, 1.02), b, (0, 0, .51), ar=.006); [A.planche('panneau', (.50, .02, .66), b, (x, -.26, .52), ar=.014) for x in (-.9, -.3, .3, .9)]; A.planche('zinc', (2.5, .64, .045), zinc(), (0, 0, 1.045), ar=.02); A.tube('repose-pieds', [(-1.15, -.42, .18), (1.15, -.42, .18)], .022, laiton_(), 14); [A.tube('patte', [(x, -.25, .18), (x, -.42, .18)], .012, laiton_(), 8) for x in (-1, 0, 1)]
    A.tube('colonne', cintre([(-.25, .05, 1.06), (-.25, .05, 1.42), (.35, .05, 1.42), (.35, .05, 1.06)], .06)[0], .035, laiton_(), 20)
    for i, x in enumerate((-.14, .05, .24)): A.tube('bec', cintre([(x, .05, 1.42), (x, -.09, 1.42), (x, -.09, 1.34)], .03)[0], .012, piece(), 12); A.tube('manette', [(x, .02, 1.45), (x, -.02, 1.60)], .014, plastique(((.42, .035, .035), (.03, .03, .03), (.55, .34, .03))[i], ('rouge', 'noir', 'jaune')[i]), 12)
    am = Q.matiere('biere_verre', (.52, .22, .02), (.40, .15, .01), .06, 'lisse')
    for i, x in enumerate((-.95, -.80, .62, .85, 1.02)): h = .13; A.tour('biere', [(.036, 0, 'v'), (.040, .01), (.041, h, 'v'), (0, h)], am, (x, -.12 + .1 * (i % 2), 1.07), n=26, lis=2); A.tour('mousse', [(.0415, 0, 'v'), (.042, .016), (.03, .028), (0, .03)], Q.matiere('mousse_biere', (.70, .64, .50), (.60, .53, .38), .8, 'croute', 40, .001), (x, -.12 + .1 * (i % 2), 1.07 + h), n=26, lis=3)
