"""L'Arrière-Service, les Quais superposés (Porkopédia) : dalles, façades de béton, portes de livraison, baies, garde-corps, butoirs, veilleuses orange, tuyaux de bière, casiers, chaîne, passerelle.
Repère d'une façade : le mur est à y = 0, face vers -y ; la dalle va jusqu'à y = -1,60 (le vide) ; le sol du quai est à z = 0. Étage de 4,50 m. Travée de 17,55 m = 2 × 4,3875 + 3 × 2,925 ; un pilier par travée."""
import math, os, numpy as np, bpy
import atelier as A, loupe as Q, blend as L, brasserie as C
from arpagnon import N, TAU, une
from brasserie import au, attr, semer, boulons, rond, reunir, base, boite, cintre, conduite, bague, acier, noir, piece, _a
from couennefort import mur
PI = math.pi; LISTE = {}; F_ = Q.famille; CAT = 'arriere-service'; HE, EP, PROF, TR = 4.50, .35, 1.60, 17.55; LG, PT, LT = TR / 4, TR / 6, 3.77; HM = HE - EP
from mathutils import Matrix
VERT = tuple(Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler())      # (haut, large, épais) -> z, x, y
def bloc(nom, dim, mat, pos=(0, 0, 0), rot=(0, 0, 0), **k):
    """Une pièce de béton : ses veines de coffrage suivent la façade, pas la pièce."""
    o = A.planche(nom, dim, mat, pos, rot, **k); M = np.array(o.matrix_basis); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; o.data.attributes['repere'].data.foreach_set('vector', (v + [pos[0] * .3, 0, 0]).astype(np.float32).ravel()); return o
def asset(nom, quoi):
    def d(f): LISTE[nom] = (f, CAT, quoi, None); return f
    return d

# ---------------------------------------------------------------- les matières
@une
def beton(nom='beton des quais', c=(.445, .405, .345), sale=.75, planche=.50):
    """Béton brut coffré à la planche, jamais peint : veines verticales, joints de banches, bullage, coulures noires puis vertes (« coule »), mousse (« mousse »), rouille des fers (« rouil »)."""
    m = N(nom); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs; z = m.bruit(p, .8, 7, .64); z2 = m.bruit(p, 5.5, 7, .68); f = m.bruit(p, 110, 6, .72); G = m.bruit(p, 26, 6, .7); co = _a(m, 'coule'); mo = _a(m, 'mousse'); q0 = _a(m, 'rouil')
    d1 = m.bruit(m.rep((6.5, 6.5, .30)), 1, 7, .7); d2 = m.bruit(m.rep((38, 38, .8)), 1, 4, .66); v = m.bruit(m.rep((24, 24, .55)), 1, 5, .7); cr = m.creux(.10); cr2 = m.creux(.02); ar = m.arete(.014)
    plat = m.seuil(m.math('ABSOLUTE', m.n('ShaderNodeSeparateXYZ', {0: m.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]), .45, .75); mur_ = m.math('SUBTRACT', 1.0, plat); gr = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 120.0}, feature='F1'); gv = m.n('ShaderNodeSeparateXYZ', {0: gr.outputs['Color']}).outputs[0]; ma = m.math('MULTIPLY', plat, m.seuil(m.math('ADD', m.math('MULTIPLY', G, .5), m.math('MULTIPLY', z2, .5)), .44, .58))      # dessus : granulat lavé par la pluie, lichen
    X = m.math('ADD', s[0], s[1]); ip = m.math('MULTIPLY', X, 1 / .145); pl = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', ip), .5)); jo = m.math('MULTIPLY', m.seuil(pl, .468, .494), mur_); t = m.n('ShaderNodeTexWhiteNoise', {'W': m.math('FLOOR', ip)}, noise_dimensions='1D').outputs[0]; t = m.math('MULTIPLY', t, mur_); v = m.math('MULTIPLY', v, mur_)
    col = m.mix(m.seuil(z, .33, .66), c, tuple(x * y for x, y in zip(c, (.82, .80, .76)))); col = m.mix(m.math('MULTIPLY', t, .34 * planche), col, tuple(x * .70 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(v, .44, .66), .42 * planche), col, tuple(x * .62 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(z2, .52, .70), .30), col, tuple(min(1, x * 1.28) for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .53, .70), .30), col, tuple(x * .42 for x in c)); col = m.mix(m.math('MULTIPLY', jo, .26 * planche), col, tuple(x * .36 for x in c))
    col = m.mix(m.math('MULTIPLY', ma, .62), col, m.mix(m.seuil(gv, .2, .9), (.155, .140, .115), (.60, .56, .49)))
    k = m.math('ADD', m.math('MULTIPLY', d1, .60), m.math('MULTIPLY', d2, .40)); d = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', co, .38, k), .54, .80), sale); col = m.mix(m.math('MULTIPLY', d, .82), col, m.mix(z2, (.050, .046, .036), (.115, .104, .080)))
    ve = m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', mo, .62), m.math('MULTIPLY', m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', G, .5), m.math('MULTIPLY', d2, .5)), .5), 1.5)), .28, .60), .86); col = m.mix(ve, col, m.mix(f, (.050, .056, .026), (.135, .140, .068)))
    r = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY', q0, m.seuil(k, .36, .62)), .10, .62), .85); col = m.mix(r, col, m.mix(f, (.165, .062, .022), (.290, .125, .046)))
    vo = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 42.0}, feature='F1'); bu = m.math('MULTIPLY', m.seuil(vo.outputs['Distance'], .17, .10), m.seuil(m.n('ShaderNodeSeparateXYZ', {0: vo.outputs['Color']}).outputs[0], .78, .80)); col = m.mix(m.math('MULTIPLY', bu, .78), col, (.055, .048, .038))
    te = m.n('ShaderNodeTexVoronoi', {'Vector': m.n('ShaderNodeVectorMath', {0: p, 1: m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 3.0, 'Detail': 6.0}).outputs[1], 'Scale': .30}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0], 'Scale': .62}, feature='DISTANCE_TO_EDGE').outputs['Distance']; fi = m.math('MULTIPLY', m.seuil(te, .0036, .0008), m.seuil(m.bruit(p, .8, 3, .5), .52, .60)); col = m.mix(m.math('MULTIPLY', fi, .75), col, (.045, .040, .033))
    ec = m.math('MULTIPLY', m.seuil(m.math('ADD', G, m.math('MULTIPLY', ar, .28)), .74, .78), m.seuil(ar, .15, .45)); col = m.mix(m.math('MULTIPLY', ec, .7), col, m.mix(f, (.24, .22, .185), (.46, .43, .38))); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .55), m.math('MULTIPLY', cr2, .4)), .80), col, (.045, .040, .032))
    h = m.math('SUBTRACT', m.math('ADD', m.math('ADD', m.math('MULTIPLY', f, .40), m.math('MULTIPLY', ma, m.math('MULTIPLY_ADD', gr.outputs['Distance'], -.9, .7))), m.math('ADD', m.math('MULTIPLY', z2, .6), m.math('ADD', m.math('MULTIPLY', v, .55 * planche), m.math('MULTIPLY', t, .35 * planche)))), m.math('ADD', m.math('MULTIPLY', bu, 1.2), m.math('ADD', m.math('MULTIPLY', fi, 1.4), m.math('ADD', m.math('MULTIPLY', jo, .45 * planche), m.math('MULTIPLY', ec, 1.1))))); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', d, -.16, .90), m.math('MULTIPLY', ve, .05)), 0, m.relief(h, .0048, .9)), 'pierre', 1.2)
@une
def sol():
    """Sol de quai : béton taloché, noir de pneus, huile, flaques sèches, arcs de ripage."""
    m = N('sol des quais'); p = m.rep(); z = m.bruit(p, 1.3, 7, .66); z2 = m.bruit(p, 7, 7, .7); f = m.bruit(p, 130, 6, .72); r1 = m.bruit(m.rep((.45, 9, 9)), 1, 6, .7); G = m.bruit(p, 30, 5, .7); c = (.190, .165, .132)
    col = m.mix(m.seuil(z, .30, .68), c, (.120, .103, .082)); col = m.mix(m.math('MULTIPLY', m.seuil(z2, .50, .70), .45), col, (.245, .215, .172)); col = m.mix(m.math('MULTIPLY', m.seuil(r1, .50, .70), .55), col, (.062, .054, .043)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .52, .70), .35), col, (.060, .052, .040)); mo = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', z, .7, m.math('MULTIPLY', z2, .3)), .54, .64), .75); col = m.mix(m.math('MULTIPLY', mo, .7), col, (.040, .034, .026)); col = m.mix(m.math('MULTIPLY', m.creux(.05), .6), col, (.036, .034, .020))
    return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', mo, -.46, .86), m.math('MULTIPLY', f, .10)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', z2, .5), m.math('MULTIPLY', m.math('MULTIPLY', f, m.math('SUBTRACT', 1.0, mo)), .6)), .0032, .8)), 'pierre', 1.0)
@une
def porte_():
    """Tôle laquée crème d'une porte de quai : salie en nuages, griffée en travers, coulures, rouille au pied et sur les plis."""
    m = N('tole de porte'); p = m.rep(); c = (.60, .565, .485); z = m.bruit(p, 1.6, 7, .64); z2 = m.bruit(p, 9, 7, .7); f = m.bruit(p, 240, 4, .64); d = m.bruit(m.rep((.5, 17, 17)), 1, 6, .68); g = m.bruit(p, 36, 8, .72); q0 = _a(m, 'rouil'); co = _a(m, 'coule'); ra = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((170, 3.5, 3.5)), 1, 3, .6), .66, .70), m.seuil(z2, .48, .62)); cr = m.creux(.04)
    col = m.mix(m.seuil(z, .32, .68), c, tuple(x * .84 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(z2, .50, .72), .30), col, (.40, .36, .28)); k = m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', d, .7), m.math('MULTIPLY_ADD', z2, .3, m.math('MULTIPLY', co, .26))), .54, .80), .6); col = m.mix(k, col, (.165, .135, .095)); col = m.mix(m.math('MULTIPLY', ra, .45), col, (.22, .19, .15)); col = m.mix(m.math('MULTIPLY', cr, .45), col, (.10, .08, .055))
    q = m.seuil(m.math('ADD', g, m.math('ADD', m.math('MULTIPLY', q0, .30), m.math('MULTIPLY', m.arete(.006), .10))), .735, .765); col = m.mix(m.math('MULTIPLY', m.seuil(m.math('ADD', g, m.math('MULTIPLY', q0, .30)), .68, .75), .4), col, (.26, .13, .055)); col = m.mix(q, col, m.mix(f, (.070, .026, .012), (.215, .088, .034)))
    return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .10, .36), m.math('ADD', m.math('MULTIPLY', k, .25), m.math('MULTIPLY', q, .4))), m.math('MULTIPLY', q, .1), m.relief(m.math('SUBTRACT', m.math('MULTIPLY', z2, .25), m.math('ADD', m.math('MULTIPLY', ra, .5), m.math('MULTIPLY', q, .8))), .0011, .8)), 'metal', .8)
def galva(s=.45): return C.galva(s)
def acier_gris(): return acier((.215, .210, .190), .55, 'acier des quais')
@une
def caoutchouc():
    """Caoutchouc de butoir : griffé, blanchi, farineux aux arêtes."""
    m = N('caoutchouc de butoir'); p = m.rep(); z = m.bruit(p, 6, 6, .66); f = m.bruit(p, 150, 5, .7); g1 = m.bruit(m.rep((3, 150, 90)), 1, 4, .7); g2 = m.bruit(m.rep((130, 90, 3)), 1, 4, .7); ar = m.arete(.008); G = m.math('MAXIMUM', m.seuil(g1, .60, .72), m.seuil(g2, .62, .74)); col = m.mix(z, (.014, .014, .015), (.034, .032, .030)); col = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', G, m.seuil(z, .36, .62)), .55), col, (.125, .118, .105)); col = m.mix(m.math('MULTIPLY', ar, .6), col, (.085, .080, .073)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .60, .74), .35), col, (.11, .10, .088))
    return F_(m.fin(col, m.math('MULTIPLY_ADD', f, .22, .58), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', f, .4), m.math('MULTIPLY', G, .8)), .0016, .9)), 'lisse', .8)
def jaune(): return acier((.46, .29, .045), .5, 'plaque jaune', .5)
def orange(): return A.lueur('neon orange', (1.0, .40, .045), 14.0)
@une
def gaine():
    """Tôle d'aluminium des tuyaux isolés : brillante, rayée en rond, grasse dessous."""
    m = N('gaine alu'); p = m.rep(); z = m.bruit(p, 2.4, 6, .64); z2 = m.bruit(p, 14, 7, .7); f = m.bruit(p, 260, 4, .62); br = m.bruit(m.rep((420, 5, 5)), 1, 3, .7); d = m.bruit(m.rep((18, 1.6, 1.6)), 1, 6, .68); al = m.alea(); cr = m.creux(.02); co = _a(m, 'coule'); k = m.math('ADD', m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', d, .5), m.math('MULTIPLY_ADD', z2, .5, m.math('MULTIPLY', co, .22))), .60, .84), .55), m.math('MULTIPLY', cr, .5), clamp=True)
    c = m.mix(al, (.66, .655, .635), (.76, .755, .735)); c = m.mix(m.math('MULTIPLY', m.seuil(z, .40, .66), .35), c, (.60, .59, .56)); c = m.mix(m.math('MULTIPLY', k, .36), c, (.34, .30, .24)); return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', br, .16, .25), m.math('MULTIPLY', k, .16)), m.math('SUBTRACT', 1.0, m.math('MULTIPLY', k, .45)), m.relief(m.math('ADD', m.math('MULTIPLY', br, .3), m.math('MULTIPLY', z2, .5)), .0011, .7)), 'metal', .8)
@une
def vert():
    c = (.021, .040, .033); return Q.matiere('casier vert', c, (.014, .028, .023), .46, 'lisse', 80, .0005, var=.2, extra=lambda m, col, r, h: (m.mix(m.math('MULTIPLY', m.seuil(m.bruit(m.rep((3, 22, 22)), 1, 5, .7), .50, .70), .4), m.mix(m.math('MULTIPLY', m.arete(.004), .55), col, (.075, .115, .095)), (.075, .070, .054)), r, h))

# ---------------------------------------------------------------- le béton
def pan(l, trous, g, fers_=(), pil=None, **k):
    """Un pan de façade : mur, soubassement mouillé, tirants de banches, joint horizontal, pilastre."""
    b = beton(); R = np.random.default_rng(g)
    def sale(p): return .30 * np.clip(1 - p[:, 2] / .7, 0, 1) * (A._bruit(p, 3, g) * .5 + .6)
    o = mur(l, HM, trous, .24, b, g, sale=None, rouil=(lambda p: sum(.9 * np.exp(-((p[:, 0] - a) / .05) ** 2) * (p[:, 2] < c) * np.exp(-(c - p[:, 2]) / .6) for a, c in fers_)) if fers_ else None, joints=False)
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    attr(o, 'mousse', lambda p: np.clip(1 - p[:, 2] / .42, 0, 1) * (.45 + .4 * A._bruit(p * [1, 0, .3], 2.2, g + 2)) + .25 * np.clip((p[:, 2] - HM + .5) / .5, 0, 1))
    av = np.array(o.data.attributes['coule'].data[:1] and [x.value for x in o.data.attributes['coule'].data]); av += sale(v.astype(float)); o.data.attributes['coule'].data.foreach_set('value', np.clip(av, 0, 1).astype(np.float32))
    T = [(x, z) for x in np.arange(-l / 2 + .55, l / 2 - .3, 1.10) for z in (.62, 1.72, 2.86, 3.80) if not any(a - .1 < x < b_ + .1 and c - .1 < z < d + .1 for a, b_, c, d in trous)]      # trous de tirants rebouchés
    for x, z in T: A.tour('tirant', [(0, .004), (.017, .003), (.021, -.001), (.0235, -.008, 'v'), (.0235, -.03, 'v'), (0, -.03, 'v')], b, (x + R.uniform(-.02, .02), .0, z), (PI / 2, 0, 0), 24, 2)
    if pil is not None: o = bloc('pilastre', (HM, .80, .30), b, (pil, -.02, HM / 2), VERT, ar=.016, jeu=.003, coupes=30); attr(o, 'coule', lambda p: .25 + .5 * np.clip((p[:, 2] - 2.4) / 1.7, 0, 1)); attr(o, 'mousse', lambda p: .8 * np.clip(1 - p[:, 2] / .5, 0, 1))
def niche(a, b, d, pf=2.6, g=3):
    """Ce qu'on voit dans une baie ouverte : une pièce vide en béton."""
    m = beton(); e = .10; x = (a + b) / 2; l = b - a
    for dim, pos, rot in (((l + .4, d + .3, e), (x, .20 + pf, d / 2), (PI / 2, 0, 0)), ((pf, d + .3, e), (a - e / 2 - .004, .20 + pf / 2, d / 2), (PI / 2, 0, PI / 2)), ((pf, d + .3, e), (b + e / 2 + .004, .20 + pf / 2, d / 2), (PI / 2, 0, PI / 2)), ((l + .2, pf, e), (x, .20 + pf / 2, d + e / 2 + .004), (0, 0, 0))): o = bloc('niche', dim, m, pos, rot, ar=.006, jeu=.003, coupes=24); attr(o, 'mousse', lambda p: .55 * np.clip(1 - p[:, 2] / .35, 0, 1)); attr(o, 'coule', lambda p: .35 + .2 * A._bruit(p, 2, 4))
    o = A.planche('sol-niche', (l + .1, pf + .26, .10), sol(), (x, .07 + pf / 2, -.0485), ar=.004, jeu=.001, coupes=20)
def huisserie(x, l, h, mat):      # cornière autour d'une porte
    for a in (-1, 1): A.planche('montant', (h, .055, .065), mat, (x + a * (l / 2 - .027), .012, h / 2), VERT, ar=.003, jeu=.0006)
    A.planche('linteau', (l, .055, .065), mat, (x, .012, h - .0325), ar=.003, jeu=.0006)
@asset('quai-mur-porte', 'façade des Quais superposés, travée de 4,39 m : béton coffré à la planche, percé pour une porte double (1,86 × 2,36 m)')
def _(): pan(LG, [(-.63, 1.23, 0, 2.36)], 3, ((1.75, 2.6),)); huisserie(.30, 1.86, 2.36, acier_gris()); A.planche('seuil', (1.86, .26, .03), acier_gris(), (.30, .11, .005), ar=.004)
@asset('quai-mur-baie', 'façade des Quais superposés, travée de 4,39 m : baie ouverte de 3 m sur une pièce vide, pilastre à droite')
def _():
    pan(LG, [(-1.85, 1.15, 0, 2.42)], 8, ((-2.02, 3.0),), pil=1.77); niche(-1.85, 1.15, 2.42)
    for x in (-1.85, 1.15): A.planche('corniere', (2.42, .05, .05), acier_gris(), (x + (.024 if x < 0 else -.024), .010, 1.21), VERT, ar=.003)
@asset('quai-mur-porte-etroit', 'façade des Quais superposés, travée de 2,925 m percée pour une porte simple (1,30 × 2,36 m)')
def _(): pan(PT, [(-.65, .65, 0, 2.36)], 14); huisserie(0, 1.30, 2.36, acier_gris()); A.planche('seuil', (1.30, .26, .03), acier_gris(), (0, .11, .005), ar=.004)
@asset('quai-mur-baie-etroit', 'façade des Quais superposés, travée de 2,925 m : baie ouverte de 2,30 m sur une pièce vide')
def _():
    pan(PT, [(-1.15, 1.15, 0, 2.42)], 21, ((-1.3, 2.5),)); niche(-1.15, 1.15, 2.42)
    for x in (-1.15, 1.15): A.planche('corniere', (2.42, .05, .05), acier_gris(), (x + (.024 if x < 0 else -.024), .010, 1.21), VERT, ar=.003)
def dalle(g):
    l = LG; b = beton('beton des rives', (.415, .385, .325), .95, .55); nx = 84; R = np.random.default_rng(g)      # la rive : relevé, larmier, arêtes épaufrées
    pr = [(-1.30, .0), (-1.302, .055), (-1.315, .068), (-1.45, .072), (-1.585, .070), (-1.600, .056)] + [(-1.600, z) for z in np.linspace(.02, -.60, 16)] + [(-1.590, -.617), (-1.55, -.62), (-1.52, -.615), (-1.50, -.595), (-1.48, -.615), (-1.44, -.62), (-1.34, -.62), (-1.322, -.605), (-1.32, -.50), (-1.32, -.34)]
    k = len(pr); u = np.linspace(-l / 2, l / 2, nx); v = np.array([(x, y, z) for x in u for y, z in pr]); bo = np.clip(np.minimum(np.abs(v[:, 0] + l / 2), np.abs(v[:, 0] - l / 2)) / .12, 0, 1); w = .004 * A._bruit(v, 3, g) + .0025 * A._bruit(v, 17, g + 1); ch = np.clip(A._bruit(v * [1, .3, .3], 6, g + 2) - 1.15, 0, 1) * .035 * ((v[:, 2] > .04) | (v[:, 2] < -.58)); v[:, 1] += (w + ch) * bo; v[:, 2] -= ch * bo * np.sign(v[:, 2])
    o = A.maille('rive', v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)[::-1] for i in range(nx - 1) for j in range(k - 1)] + [tuple(range(k))[::1], tuple((nx - 1) * k + j for j in range(k))[::-1]], b, repere=v + [g * 2.7, 0, 0], angle=40); attr(o, 'coule', lambda p: np.where(p[:, 1] < -1.5, .55 + .55 * np.clip((p[:, 2] + .55) / .62, 0, 1) * (.6 + .4 * A._bruit(p * [1, 0, 0], 5, g + 3)), .25)); attr(o, 'mousse', lambda p: np.where(p[:, 1] < -1.31, np.clip((p[:, 2] + .34) / .40, 0, 1) * (.52 + .46 * A._bruit(p * [1, .2, .1], 2.0, g + 4)), .2)); attr(o, 'rouil', lambda p: .42 * np.clip(A._bruit(p * [1, 0, 0], 3, g + 5) * 1.6 - 1.9, 0, 1) * (p[:, 1] < -1.58) * np.clip((p[:, 2] + .75) / .6, 0, 1))
    A.planche('dalle', (l, 1.60, .05), sol(), (0, -.53, -.025), ar=.001, jeu=.0015, coupes=30); o = bloc('sous-face', (l, 1.62, EP - .052), beton(), (0, -.52, -.05 - (EP - .05) / 2), ar=.004, jeu=.002, coupes=24); attr(o, 'coule', lambda p: .42 + .25 * A._bruit(p, 2.2, g)); attr(o, 'rouil', lambda p: .6 * (A._bruit(p, 1.8, g + 7) > 1.3))
    A.planche('caniveau', (l, .10, .012), acier_gris(), (0, -1.235, .001), ar=.001, jeu=.0004)
@asset('quai-dalle', 'dalle de quai de 4,39 m sur 1,60 m : sol usé, rive de béton à larmier couverte de coulures vertes')
def _(): dalle(5)
@asset('quai-dalle-2', 'la même dalle de quai, autres coulures et autres éclats')
def _(): dalle(31)
@asset('quai-console', 'pilier de béton au bord du vide et sa console évasée qui porte la dalle du dessus, 3,90 m')
def _():
    b = beton(); w, d = .50, .46; y = -1.13; h = HE - EP
    o = bloc('pilier', (h, d, w), b, (0, y, h / 2), (0, PI / 2, 0), ar=.018, jeu=.003, coupes=34); attr(o, 'coule', lambda p: .30 + .55 * np.clip((p[:, 2] - 2) / 2, 0, 1)); attr(o, 'mousse', lambda p: .8 * np.clip(1 - p[:, 2] / .5, 0, 1) + .2)
    # la console : un prisme évasé vers le vide et vers les côtés
    z0, z1, z2 = h - 1.17, h - .72, h - .268; V, F = [], []; S = [(z0, .252, .0), (z1, .70, .0), (z2, .70, .0)]
    for z, lx, _ in S: a, b_ = (y - d / 2 - .002, y + d / 2 + .002) if z == z0 else (-1.598, y + d / 2 + .002); V += [(-lx, a, z), (lx, a, z), (lx, b_, z), (-lx, b_, z)]
    import bmesh; bm = bmesh.new(); vs = [bm.verts.new(x) for x in V]; [bm.faces.new([vs[i * 4 + j], vs[i * 4 + (j + 1) % 4], vs[i * 4 + 4 + (j + 1) % 4], vs[i * 4 + 4 + j]]) for i in range(2) for j in range(4)]; bm.faces.new(vs[:4][::-1]); bm.faces.new(vs[8:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.014, segments=2, affect='EDGES'); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); bm.verts.index_update(); v = [x.co[:] for x in bm.verts]; f = [[x.index for x in q.verts] for q in bm.faces]; bm.free(); o = A.maille('console', v, f, b, angle=35); attr(o, 'coule', lambda p: .5 + .4 * np.clip((p[:, 2] - 3.0), 0, 1)); attr(o, 'mousse', lambda p: .30 + .25 * A._bruit(p, 4, 3))
    o = bloc('corbeau', (1.40, .44, .262), b, (0, -1.095, h - .135), ar=.008, jeu=.002, coupes=10); attr(o, 'coule', lambda p: .6 + 0 * p[:, 0])
    for s in (-1, 1): A.planche('platine', (.14, .010, .14), acier_gris(), (s * .33, -1.02, h - .009), (PI / 2, 0, 0), ar=.002) if False else None

# ---------------------------------------------------------------- portes, plaques, veilleuses
def vantail(l, h, sens, x, m, p, poignee=False):
    """Un battant de tôle pliée ; sens = -1 : gonds à gauche."""
    R = A.R; e = .045; o = A.planche('vantail', (h, l, e), m, (x, .050, h / 2 + .012), VERT, ar=.005, jeu=.0016, coupes=22); attr(o, 'rouil', lambda q: .85 * np.clip(1 - q[:, 2] / .30, 0, 1) * (.5 + .5 * A._bruit(q, 7, 3)) + .25 * (np.abs(q[:, 0] - x) > l / 2 - .03)); attr(o, 'coule', lambda q: .25 + .35 * np.clip(1 - q[:, 2] / .9, 0, 1)); g = x + sens * l / 2
    for z in (.26, 1.14, 2.02):      # pentures
        A.contour('penture', [(0, -.030), (.215, -.024), (.235, -.012), (.235, .012), (.215, .024), (0, .030)] if sens < 0 else [(0, .030), (-.215, .024), (-.235, .012), (-.235, -.012), (-.215, -.024), (0, -.030)], .007, p, (g + .004 * -sens, .0235, z), ar=.0015); A.tube('gond', [(g - sens * .002, .012, z - .052), (g - sens * .002, .012, z + .052)], .0125, p, 18); A.tour('tete', [(0, .010), (.008, .009), (.0135, .004), (.0135, 0, 'v'), (0, 0, 'v')], p, (g - sens * .002, .012, z + .052), n=18, lis=2); A.planche('platine', (.050, .078, .006), p, (g + sens * .024, -.006, z), (PI / 2, 0, 0), ar=.0015)
        boulons([(g - sens * a, .0195, z) for a in (.055, .125, .190)], [(0, -1, 0)] * 3, .0058, p); boulons([(g + sens * .024, -.0095, z + a) for a in (-.026, .026)], [(0, -1, 0)] * 2, .0050, p)
    A.planche('plinthe-tole', (l - .07, .20, .003), p, (x, .0255, .125), (PI / 2, 0, 0), ar=.0008); boulons([(x + a * (l / 2 - .06), .0235, b_) for a in (-1, 1) for b_ in (.045, .205)], [(0, -1, 0)] * 4, .0035, p)
def cremone(x, p, h):      # la barre de fermeture et son levier
    for z0, z1 in ((.10, h * .46), (h * .52, h - .04)): A.tube('tringle', [(x, .012, z0), (x, .012, z1)], .0085, p, 14)
    for z in (.16, .80, 1.55, h - .14): A.planche('guide', (.052, .030, .014), p, (x, .016, z), (PI / 2, 0, 0), ar=.002, jeu=0); boulons([(x + a * .019, .008, z) for a in (-1, 1)], [(0, -1, 0)] * 2, .0036, p)
    z = h * .49; A.planche('boitier', (.155, .078, .034), p, (x, .006, z), VERT, ar=.005, jeu=.0005); A.tour('axe', [(0, .034), (.016, .034), (.019, .028), (.019, 0, 'v'), (0, 0, 'v')], p, (x, -.011, z), (PI / 2, 0, 0), 28, 3); A.tube('levier', A.courbe([(x, -.036, z), (x + .045, -.044, z + .002), (x + .13, -.048, z + .004), (x + .195, -.044, z + .001)], 16), [.0105] * 10 + [.0118, .0130, .0136, .0136, .0125, .0085], p, 16)
    A.planche('moraillon', (.110, .030, .006), p, (x - .065, .0225, z + .19), (PI / 2, 0, 0), ar=.0015)
@asset('quai-porte', 'porte de livraison double des Quais superposés, 1,74 × 2,28 m : tôle crème, six pentures, crémone à levier, sans numéro')
def _():
    m, p = porte_(), acier_gris(); h = 2.27; vantail(.865, h, -1, -.4355, m, p); vantail(.865, h, 1, .4355, m, p); A.planche('battement', (h, .050, .006), p, (.006, .0235, h / 2 + .012), VERT, ar=.0015); A.PIECES[-1].rotation_euler if False else None; cremone(.075, p, h)
@asset('quai-porte-simple', 'porte de service simple des Quais superposés, 1,18 × 2,28 m : tôle crème, trois pentures, crémone à levier, sans numéro')
def _(): m, p = porte_(), acier_gris(); vantail(1.175, 2.27, -1, 0, m, p); cremone(.50, p, 2.27)
@asset('quai-plaque-blanche', 'plaque émaillée blanche, sans rien d’écrit, avec sa rayure sur le bord : la même à tous les niveaux')
def _():
    def raye(m, col, r, h):
        s = m.n('ShaderNodeSeparateXYZ', {0: m.rep()}).outputs; d = m.math('ADD', m.math('SUBTRACT', s[0], .088), m.math('MULTIPLY_ADD', s[1], -.62, m.math('MULTIPLY', m.math('SUBTRACT', m.bruit(m.rep(), 30, 3, .6), .5), .012))); t = m.math('MULTIPLY', m.seuil(m.math('ABSOLUTE', d), .0042, .0016), m.seuil(s[1], .002, .012)); u = m.math('MULTIPLY', m.seuil(m.math('ABSOLUTE', m.math('ADD', d, .011)), .0016, .0005), m.seuil(s[1], .018, .030)); t = m.math('MAXIMUM', t, u); return m.mix(t, col, (.070, .030, .016)), m.math('MULTIPLY_ADD', t, .5, r), m.math('SUBTRACT', h, m.math('MULTIPLY', t, 2.0))
    e = Q.matiere('email blanc nu', (.80, .795, .76), (.70, .69, .64), .16, 'lisse', 22, .00025, var=.10, extra=raye); o = A.planche('plaque', (.36, .15, .010), e, (0, -.008, .075), (PI / 2, 0, 0), ar=.0042, jeu=.0006, seg=4); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); o.data.attributes['repere'].data.foreach_set('vector', np.stack([v[:, 0], v[:, 2] - .075, v[:, 1]], 1).ravel())
    for x in (-.155, .155):
        for z in (.022, .128): A.tour('vis', [(0, .0035), (.004, .0032), (.0062, .0012), (.0066, 0, 'v'), (0, 0, 'v')], piece(), (x, -.0130, z), (PI / 2, 0, 0), 20, 2)
def veilleuse(on=True):
    g = acier_gris(); L_ = 1.16; t = orange() if on else Q.matiere('tube orange eteint', (.48, .30, .14), (.36, .22, .10), .16, 'lisse', 20, .0001)
    A.contour('reglette', [(-.052, 0), (.052, 0), (.052, -.022), (.036, -.040), (-.036, -.040), (-.052, -.022)][::-1], L_ + .10, g, (0, -.0, 0), (0, PI, PI / 2), .0015) if False else A.planche('reglette', (L_ + .10, .085, .046), g, (0, -.024, 0), (PI / 2, 0, 0), ar=.008, jeu=.0006, seg=3)
    A.tour('tube', [(0, -L_ / 2 + .045), (.0265, -L_ / 2 + .045), (.0265, -.3), (.0265, .3), (.0265, L_ / 2 - .045), (0, L_ / 2 - .045)], t, (0, -.082, 0), (0, PI / 2, 0), 28, 1)
    A.tour('manchon', [(.0330, -L_ / 2 + .05), (.0345, -L_ / 2 + .052), (.0345, -.2), (.0345, .2), (.0345, L_ / 2 - .052), (.0330, L_ / 2 - .05)], A.verre('vitre ambre', (1, .86, .62), .06, 1.15), (0, -.082, 0), (0, PI / 2, 0), 32, 1)
    for s in (-1, 1): A.tour('embout', [(0, 0), (.030, 0), (.0385, .006), (.0385, .058), (.034, .066), (0, .066)], g, (s * (L_ / 2 - .055), -.082, 0), (0, s * PI / 2, 0), 32, 2); A.planche('pied', (.06, .05, .05), g, (s * (L_ / 2 - .026), -.052, 0), ar=.006)
    for x in (-.30, 0, .30): A.tube('arceau', [(x, -.082 + .041 * math.cos(a), .041 * math.sin(a)) for a in np.linspace(.35, TAU - .35, 30)], .0032, g, 8)
    for x in (-.40, .40): A.tour('presse-etoupe', [(0, 0), (.0135, 0), (.0135, .018), (.0105, .022), (.0105, .040), (0, .040)], g, (x, -.024, .042), n=6, lis=1); A.tube('descente', [(x, -.024, .07), (x, -.024, .66)], .0095, galva(), 16)
@asset('quai-veilleuse', 'veilleuse orange des Quais superposés, allumée : tube sous manchon ambré, 1,26 m, le dos à y = 0')
def _(): veilleuse()
@asset('quai-veilleuse-eteinte', 'la même veilleuse, éteinte : celle qui attend qu’un casier passe une porte')
def _(): veilleuse(False)

# ---------------------------------------------------------------- garde-corps et butoirs
def main_(a, b, r, g, **k): return A.tube('lisse', [np.array(a) + (np.array(b) - a) * t for t in np.linspace(0, 1, 9)], r, g, 24, **k)
@asset('quai-garde-corps', 'garde-corps galvanisé des quais, 4,39 m : main courante, deux lisses, trois poteaux boulonnés sur la rive')
def _(): gc(LG)
@asset('quai-garde-corps-court', 'le même garde-corps, tronçon de 2,61 m à deux poteaux')
def _(): gc(2.605)
def gc(l):
    g = galva(); y = -1.50; z0 = .072
    for z, r in ((1.10, .0265), (.74, .0165), (.38, .0165)): main_((-l / 2, y, z0 + z - .07), (l / 2, y, z0 + z - .07), r, g)
    for i, x in enumerate((-l / 3, 0, l / 3) if l > 3 else (-l / 4, l / 4)):
        if i == 1: A.planche('poteau-plat', (1.045, .070, .016), g, (x, y, z0 + .52), (0, PI / 2, 0), ar=.002, jeu=.0006) ; A.planche('ame', (1.02, .050, .010), g, (x + .004, y, z0 + .51), (PI / 2, PI / 2, 0), ar=.002, jeu=.0006) if False else None
        else: A.tube('poteau', [(x, y, z0), (x, y, z0 + 1.02)], .0200, g, 24)
        A.planche('platine', (.165, .125, .012), g, (x, y, z0 + .005), ar=.003); boulons([(x + a * .060, y + b_ * .040, z0 + .011) for a in (-1, 1) for b_ in (-1, 1)], [(0, 0, 1)] * 4, .0068, g)
        for z in (.31, .67): bague((x + .030, y, z0 + z), (1, 0, 0), .0165, .0030, g); bague((x - .030, y, z0 + z), (1, 0, 0), .0165, .0030, g)
@asset('quai-garde-corps-retour', 'bout de garde-corps galvanisé : la main courante se retourne et rejoint la passerelle, 0,60 m')
def _():
    g = galva(); y = -1.50; z0 = .072
    for z, r in ((1.03, .0265), (.67, .0165), (.31, .0165)): A.tube('lisse', cintre([(.60, y, z0 + z), (0, y, z0 + z), (0, y - .62, z0 + z)], .14, 12)[0], r, g, 24)
    for x, yy in ((.30, y), (0, y - .40)):
        A.tube('poteau', [(x, yy, z0 if yy == y else .95), (x, yy, z0 + 1.02)], .0200, g, 24)
        if yy == y: A.planche('platine', (.165, .125, .012), g, (x, yy, z0 + .005), ar=.003); boulons([(x + a * .060, yy + b_ * .040, z0 + .011) for a in (-1, 1) for b_ in (-1, 1)], [(0, 0, 1)] * 4, .0068, g)
@asset('quai-butoir', 'butoir de quai en caoutchouc noir, 90 × 52 cm, usé à la hauteur des camions de la surface ; plaque jaune effacée')
def _():
    c, p = caoutchouc(), acier_gris(); R = A.R
    def bosse(o, g): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); w = np.clip((-.03 - v[:, 1]) / .05, 0, 1); v[:, 1] += w * (.010 + .007 * A._bruit(v * [1, 0, 1], 7, g) + .016 * np.exp(-((v[:, 2] + .02) / .075) ** 2)); o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update()
    import bmesh; o = A.planche('bloc', (.90, .52, .150), c, (0, -.085, 0), (PI / 2, 0, 0), ar=.018, jeu=.002, coupes=40, seg=4); bm = bmesh.new(); bm.from_mesh(o.data); [bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, z, 0), plane_no=(0, 1, 0)) for z in np.linspace(-.24, .24, 25)]; bm.to_mesh(o.data); bm.free(); o.data.update()
    n = len(o.data.vertices); v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a = o.data.attributes.get('repere'); a and a.data.foreach_set('vector', v.ravel()); M = o.matrix_basis.copy(); ax = np.argmin(np.ptp(v, 0)); s = -1 if (M.to_3x3() @ __import__('mathutils').Vector([1.0 * (i == ax) for i in range(3)]))[1] > 0 else 1; oth = [i for i in range(3) if i != ax]; w = np.clip((s * v[:, ax]) / .06, 0, 1); v[:, ax] -= s * w * (.006 + .006 * A._bruit(v[:, [oth[0], oth[1], oth[1]]].astype(float), 9, 3) + .014 * np.exp(-((v[:, oth[1]] + .02) / .07) ** 2)); o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    for s in (-1, 1): A.planche('corniere', (.54, .060, .012), p, (s * .466, -.045, 0), (PI / 2, PI / 2, 0) if False else (0, PI / 2, 0), ar=.002); boulons([(s * .466 + s * .006, -.045, z) for z in (-.19, .0, .19)], [(s, 0, 0)] * 3, .0085, p)
    A.planche('dos', (.95, .54, .010), p, (0, -.005, 0), (PI / 2, 0, 0), ar=.002); o = A.planche('plaque', (.36, .125, .004), jaune(), (.13, -.1605, .165), (PI / 2, 0, 0), ar=.0012, jeu=.0012, coupes=14); boulons([(.13 + a * .160, -.1625, .165 + b_ * .046) for a in (-1, 1) for b_ in (-1, 1)], [(0, -1, 0)] * 4, .0042, p)

# ---------------------------------------------------------------- sous les dalles : la bière
RT = .225
def manchettes(l, g, pas=.515):      # la gaine en viroles agrafées, l'axe est x
    n = max(1, round(l / pas)); m = gaine()
    for i in range(n): a, b = -l / 2 + i * l / n, -l / 2 + (i + 1) * l / n; o = A.tour('virole', [(RT - .002, a), (RT + .0045, a + .003), (RT + .0055, a + .012), (RT + .0035, a + .021), (RT, a + .026), (RT + .0006, (a + b) / 2), (RT, b - .003), (RT - .004, b + .002)], m, (0, 0, 0), (0, PI / 2, 0), 96, 4, lambda v, i=i: v * (1 + .0045 * A._bruit(v, 6, g + i))[:, None] * [1, 1, 0] + v * [0, 0, 1]); attr(o, 'coule', lambda p: np.clip(-p[:, 2] / RT, 0, 1))
    for i in range(n): a = -l / 2 + (i + .5) * l / n; boulons([(a + t * l / n * .36, math.sin(2.4) * (RT + .001), math.cos(2.4) * (RT + .001)) for t in (-1, -.33, .33, 1)], [(0, math.sin(2.4), math.cos(2.4))] * 4, .0030, piece())
@asset('quai-tuyau-biere', 'tuyau de bière isolé sous gaine d’alu, ø 45 cm, 3,77 m, viroles agrafées ; l’axe est à z = 0')
def _(): manchettes(LT, 3)
@asset('quai-tuyau-coude', 'lyre du tuyau de bière : il descend, repart et remonte en coudes segmentés, ø 45 cm')
def _(): lyre([(.95, 0, 0), (0, 0, 0), (0, 0, -1.00), (-.78, 0, -1.00), (-.78, 0, .55)])
@asset('quai-tuyau-montant', 'bout du tuyau de bière : un coude segmenté qui remonte dans la dalle, ø 45 cm')
def _(): lyre([(-.55, 0, 0), (0, 0, 0), (0, 0, .55)])
def lyre(chemin):
    m = gaine(); rc = .38; Q_, _b = cintre(chemin, rc, 5)      # coudes à pans : peu de points, tranches vives
    P = [Q_[0]];
    for q in Q_[1:]:
        if np.linalg.norm(q - P[-1]) > .02: P.append(q)
    P = np.array(P); 
    for i in range(len(P) - 1):      # une virole par segment, plans de coupe en onglet
        a, b = P[i], P[i + 1]; t = (b - a) / np.linalg.norm(b - a); na = t if i == 0 else t + (P[i] - P[i - 1]) / np.linalg.norm(P[i] - P[i - 1]); nb = t if i == len(P) - 2 else t + (P[i + 2] - b) / np.linalg.norm(P[i + 2] - b); B = base(t, [0, 1.0, 0]); n = 96; an = np.arange(n) * TAU / n; lo = np.linalg.norm(b - a); k = max(1, round(lo / .5)); O = np.cos(an)[:, None] * B[:, 0] + np.sin(an)[:, None] * B[:, 1]; V = []
        prof_ = [(0, -.002), (.02, .0045), (.07, .0055), (.13, .0032), (.17, 0), (.55, .0005), (1, -.001)] if lo < .4 else [(x + y / k, r) for y in range(k) for x, r in ((.0, -.002), (.006 / lo, .0045), (.014 / lo, .0055), (.024 / lo, .003), (.030 / lo, 0), (.5 / k, .0005), (1 / k - .002, 0))]
        for s, dr in prof_: c = O * (RT + dr); da = -(c @ na) / (t @ na); db = ((b - a) - c) @ nb / (t @ nb); V.append(a + c + np.outer(da + (db - da) * s, t))
        v = np.concatenate(V); kk = len(prof_); o = A.maille('virole', v, [(r * n + j, r * n + (j + 1) % n, (r + 1) * n + (j + 1) % n, (r + 1) * n + j) for r in range(kk - 1) for j in range(n)], m, repere=np.stack([np.tile(0 * an, kk) + np.repeat([s * lo for s, _ in prof_], n) + i * .71, np.tile(np.cos(an) * RT, kk), np.tile(np.sin(an) * RT, kk)], 1), angle=40); attr(o, 'coule', lambda p: .3 + 0 * p[:, 0])
@asset('quai-suspente', 'suspente du tuyau de bière : deux tiges, un profil en U et son étrier ; le haut est à z = 0, le tuyau à z = -0,55')
def _():
    g = acier_gris(); z = -.55
    for s in (-1, 1): A.tube('tige', [(0, s * .30, 0), (0, s * .30, z - .30)], .0105, g, 14); boulons([(0, s * .30, z - .275)], [(0, 0, -1)], .012, g); A.planche('platine', (.12, .10, .010), g, (0, s * .30, -.005), ar=.002)
    boulons([(a * .042, s * .30, -.010) for s in (-1, 1) for a in (-1, 1)], [(0, 0, -1)] * 4, .0075, g); A.planche('berceau', (.72, .060, .006), g, (0, 0, z - .237), (0, 0, PI / 2), ar=.0015)
    for s in (-1, 1): A.planche('aile', (.72, .034, .006), g, (s * .0285, 0, z - .254), (PI / 2, 0, PI / 2), ar=.0015)
    A.tube('sangle', [(0, (RT + .010) * math.sin(a), z + (RT + .010) * math.cos(a)) for a in np.linspace(-PI, PI, 64, endpoint=False)], 1, g, 12, True, section=[(-.0025, -.02), (.0025, -.02), (.0025, .02), (-.0025, .02)], angle=40)
@asset('quai-conduits', 'conduits électriques galvanisés posés sur le mur au-dessus des portes, 4,39 m, boîte et étriers ; l’axe est à z = 0')
def _():
    g, q = galva(.6), acier_gris(); l = LG
    for j, (z, r) in enumerate(((0, .0155), (.065, .0125), (.118, .0125))):
        main_((-l / 2, -.045, z), (l / 2, -.045, z), r, g); [A.tour('manchon', [(r, -.030), (r + .004, -.029), (r + .004, .029), (r, .030)], g, (x, -.045, z), (0, PI / 2, 0), 20, 1) for x in ((-1.1 + j * .5),)]
    for x in np.linspace(-1.75, 1.75, 4): A.planche('rail', (.20, .038, .020), q, (x, -.012, .052), VERT, ar=.002); [A.tube('etrier', [(x + .0, -.020 - .0, z - r - .003)] + [(x, -.045 - (r + .002) * math.sin(a), z - (r + .002) * math.cos(a)) for a in np.linspace(0, PI, 14)] + [(x, -.020, z + r + .003)], .0030, g, 8) for z, r in ((0, .0155), (.065, .0125), (.118, .0125))]
    A.planche('boite', (.15, .15, .075), q, (.55, -.050, -.085), (PI / 2, 0, 0), ar=.008, seg=3); A.planche('couvercle', (.138, .138, .008), q, (.55, -.089, -.085), (PI / 2, 0, 0), ar=.003); boulons([(.55 + a * .055, -.093, -.085 + b_ * .055) for a in (-1, 1) for b_ in (-1, 1)], [(0, -1, 0)] * 4, .0038, piece())
@asset('quai-descente', 'descente de conduit le long du mur, 3 m, collier tous les mètres, arrêt d’urgence jaune jamais relié')
def _():
    g, q = galva(.6), acier_gris(); A.tube('conduit', [(0, -.055, z) for z in np.linspace(1.15, 4.15, 12)], .0300, g, 24)
    for z in (1.45, 2.45, 3.45): bague((0, -.055, z), (0, 0, 1), .0325, .0055, q, .5); A.planche('patte', (.11, .030, .006), q, (0, -.018, z), (PI / 2, 0, 0), ar=.0015); boulons([(s * .044, -.021, z) for s in (-1, 1)], [(0, -1, 0)] * 2, .0050, q)
    A.planche('coffret', (.24, .17, .11), q, (0, -.058, 1.03), VERT, ar=.010, seg=3); A.planche('face', (.215, .145, .006), jaune(), (0, -.115, 1.03), VERT, ar=.003); ro = Q.matiere('coup de poing', (.36, .020, .014), (.27, .015, .011), .32, 'lisse', 60, .0003); A.tour('bouton', [(0, .040), (.018, .039), (.027, .034), (.030, .026), (.028, .020, 'v'), (.014, .018, 'v'), (.014, 0, 'v'), (0, 0, 'v')], ro, (0, -.118, 1.03), (PI / 2, 0, 0), 40, 4)

# ---------------------------------------------------------------- casiers et chaîne
def _casier(z=0):
    """Casier de plastique vert ajouré, vide : 40 × 30 × 29 cm."""
    m = vert(); l, p, h, e = .40, .30, .285, .009; k = len(A.PIECES)
    for x in (-1, 1):
        for y in (-1, 1): A.planche('angle', (h, .030, e), m, (x * (l / 2 - .015), y * (p / 2 - e / 2), h / 2 + z), VERT, ar=.0015, jeu=0, coupes=1, seg=1); A.planche('angle', (h, .022, e), m, (x * (l / 2 - e / 2), y * (p / 2 - e - .0112), h / 2 + z), (0, PI / 2, 0), ar=.0015, jeu=0, coupes=1, seg=1)
    for zz, w in ((.014, .028), (.100, .016), (.180, .016), (.270, .030)):
        for y in (-1, 1): A.planche('bande', (l, w, e * .9), m, (0, y * (p / 2 - e / 2), zz + z), (PI / 2, 0, 0), ar=.0014, jeu=0, coupes=1, seg=1)
        for x in (-1, 1): A.planche('bande', (p - 2 * e, w, e * .9), m, (x * (l / 2 - e / 2), 0, zz + z), (PI / 2, 0, PI / 2), ar=.0014, jeu=0, coupes=1, seg=1)
    for y in (-1, 1): [A.planche('barreau', (h - .02, .012, e * .7), m, (x, y * (p / 2 - e / 2), h / 2 + z), VERT, ar=.001, jeu=0, coupes=1, seg=1) for x in (-.11, -.055, 0, .055, .11)]
    for x in (-1, 1): [A.planche('barreau', (h - .02, .012, e * .7), m, (x * (l / 2 - e / 2), y, h / 2 + z), (0, PI / 2, 0), ar=.001, jeu=0, coupes=1, seg=1) for y in (-.07, 0, .07)]
    for x in np.linspace(-.15, .15, 7): A.planche('fond', (p - .01, .014, .006), m, (x, 0, .008 + z), (0, 0, PI / 2), ar=.001, jeu=0, coupes=1, seg=1)
    for y in np.linspace(-.10, .10, 5): A.planche('fond', (l - .01, .014, .006), m, (0, y, .0125 + z), ar=.001, jeu=0, coupes=1, seg=1)
    return A.PIECES[k:]
def _barre(a, b, c, ch=.0016):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', (v.co.x * a, v.co.y * b, v.co.z * c)) for v in bm.verts]; bmesh.ops.bevel(bm, geom=bm.edges[:], offset=ch, segments=1, affect='EDGES'); bm.verts.index_update(); v = np.array([x.co[:] for x in bm.verts]); f = [tuple(x.index for x in q.verts) for q in bm.faces]; bm.free(); return v, f
def _maille_casier():      # le même casier, en barres à simple chanfrein : une pile entière reste légère
    P = []; vrai = A.planche
    def simple(nom, dim, mat, pos=(0, 0, 0), rot=(0, 0, 0), **k): from mathutils import Euler; v, f = _barre(*dim); P.append((v @ np.array(Euler(rot).to_matrix()).T + np.array(pos), f))
    A.planche = simple
    try: _casier()
    finally: A.planche = vrai
    return reunir(*P)
def pile(hauts, g, l=.415, p=.315, h=.283):
    R = np.random.default_rng(g); VF = _maille_casier(); M = []
    for (i, j), k in hauts.items():
        for n in range(k): a = R.uniform(-.030, .030); c, s = math.cos(a), math.sin(a); M.append(((i * l + R.uniform(-.006, .006), j * p + R.uniform(-.006, .006), n * h), np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])))
    semer('casiers', VF, M, vert(), 30)
@asset('quai-casier', 'casier de bouteilles vert, vide : celui qu’on pose dans l’encadrement d’une porte')
def _(): _casier()
@asset('quai-casiers', 'pile de casiers verts vides, six de front, comme ils restent dans les baies des quais')
def _(): pile({**{(i - 2.5, 0): k for i, k in enumerate((6, 4, 4, 5, 5, 4))}, **{(i - 2.5, 1): k for i, k in enumerate((6, 6, 5, 5, 4, 4))}}, 4)
@asset('quai-casiers-hauts', 'pile de casiers verts vides, trois de front, sept de haut')
def _(): pile({(-1, 0): 7, (0, 0): 7, (1, 0): 6, (-1, 1): 7, (0, 1): 6, (1, 1): 7}, 9)
@asset('quai-chaine', 'chaîne de manœuvre et son treuil, à côté d’une baie : la boucle pend jusqu’à 70 cm du sol')
def _():
    g, p = galva(.55), acier_gris(); zt, zb, r = 2.95, .70, .075; A.planche('platine', (.30, .20, .012), p, (0, -.007, zt), VERT, ar=.003); boulons([(a * .075, -.014, zt + b_ * .12) for a in (-1, 1) for b_ in (-1, 1)], [(0, -1, 0)] * 4, .0085, p); A.tour('carter', [(0, .105), (.070, .104), (.088, .096), (.092, .080), (.092, .012, 'v'), (0, .012, 'v')], p, (0, -.0, zt), (PI / 2, 0, 0), 56, 4); A.tour('poulie', [(0, 0, 'v'), (r + .022, 0, 'v'), (r + .022, .006, 'v'), (r - .006, .016), (r + .022, .028, 'v'), (r + .022, .034, 'v'), (0, .034, 'v')], g, (0, -.108, zt), (PI / 2, 0, 0), 56, 2); boulons([(0, -.142, zt)], [(0, -1, 0)], .013, p)
    y = -.124; lk = .030; rf = .0038; a = np.arange(16) * TAU / 16; sec = np.arange(8) * TAU / 8; ce = np.array([(.0085 * math.cos(t), 0, (.0075 if math.sin(t) >= 0 else -.0075) + .0085 * math.sin(t)) for t in a]); T = np.roll(ce, -1, 0) - np.roll(ce, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.array([0, 1.0, 0]); Nn = np.cross(B, T); v = np.concatenate([ce[i] + rf * (np.cos(sec)[:, None] * Nn[i] + np.sin(sec)[:, None] * B) for i in range(16)]); f = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) % 16 * 8 + (j + 1) % 8, (i + 1) % 16 * 8 + j) for i in range(16) for j in range(8)]
    ch = [(-r, y, zt - z) for z in np.linspace(zt - zb, 0, 200)] + [(r * math.cos(t), y, zt + r * math.sin(t)) for t in np.linspace(PI, 0, 40)] + [(r, y, z) for z in np.linspace(zt, zb, 200)] + [(r * math.cos(t), y, zb + r * .9 * math.sin(t)) for t in np.linspace(0, -PI, 40)]; ch = np.array([(-r, y, z) for z in np.linspace(zb, zt, 200)] + ch[200:]); ch[:, 1] += .004 * np.sin(ch[:, 2] * 5); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ch, axis=0), axis=1))]; pas = .0238; n = int(s[-1] / pas) // 2 * 2; pas = s[-1] / n; M = []
    for i in range(n): q = np.array([np.interp((i + .5) * pas, s, ch[:, c]) for c in range(3)]); d = np.array([np.interp((i + .9) * pas, s, ch[:, c]) - np.interp((i + .1) * pas, s, ch[:, c]) for c in range(3)]); b_ = base(d, [0, 1.0, 0]); t = PI / 4 + i % 2 * PI / 2 + .10 * math.sin(i * .7); M.append((q, b_ @ np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])))
    semer('maillons', (v, f), M, g, 60)

# ---------------------------------------------------------------- la passerelle qui n'arrive nulle part
@asset('quai-passerelle', 'passerelle de béton entre deux façades, tronçon de 3 m : tablier de 1,60 m, parapets pleins de 98 cm')
def _():
    b = beton('beton des rives', (.415, .385, .325), .95, .55); l = 3.0
    for s in (-1, 1):
        o = bloc('parapet', (l, 1.60, .36), b, (0, s * 1.0, .18), (PI / 2, 0, 0), ar=.016, jeu=.003, coupes=46); attr(o, 'coule', lambda p: .45 + .6 * np.clip(p[:, 2], 0, 1)); attr(o, 'mousse', lambda p: np.clip((p[:, 2] - .55) / .43, 0, 1) * (.42 + .42 * A._bruit(p, 3, 5)) + .5 * (np.abs(p[:, 1]) < .84) * np.clip(1 - p[:, 2] / .25, 0, 1))
    o = A.planche('tablier', (l, 1.66, .30), sol(), (0, 0, -.15), ar=.004, jeu=.002, coupes=30)
@asset('quai-rampe', 'grosse rampe galvanisée de la passerelle, ø 9 cm, tronçon de 3 m sur deux pieds plats boulonnés ; le bas est à z = 0')
def _():
    g = galva(); l = 3.0; z = .30; A.tube('rampe', [(x, .0012 * math.sin(x * 9), z) for x in np.linspace(-l / 2, l / 2, 40)], .0455, g, 48); [bague((x, 0, z), (1, 0, 0), .0455, .0022, g) for x in (-.62, .78)]
    for x in (-.95, .95): A.planche('pied', (.285, .135, .030), g, (x, 0, .135), VERT, ar=.008, jeu=.0012, seg=3); A.planche('platine', (.205, .165, .014), g, (x, 0, .007), ar=.003); P = [(x + a * .080, b_ * .060, .014) for a in (-1, 1) for b_ in (-1, 1)]; ro = C.rouille_(); [A.tour('tete', [(0, .0135), (.008, .0130), (.0135, .0085), (.0150, .002), (.0150, 0, 'v'), (0, 0, 'v')], ro, q, n=28, lis=4) for q in P]; [A.tour('rondelle', [(.0, .0016), (.0195, .0016, 'v'), (.0195, 0, 'v'), (0, 0, 'v')], g, q, n=28, lis=1) for q in P]; A.tube('cordon', [(x + .0165 * sx, sy * .069, .016) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0045, g, 8, True)
