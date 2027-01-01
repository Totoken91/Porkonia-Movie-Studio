"""La brasserie : cuves, tuyaux à emboîter, vannes, pompes, fûts et caisses, d'après la vue de Couennefort (Porkopédia).
Tuyaux : l'axe est x, l'entrée à l'origine ; un coude entre selon +x et sort vers le haut, au point (R, 0, R). FAMILLES donne le rayon et le rayon de courbure de chaque famille.
Les coulures et la rouille sont portées par deux attributs de points, « coule » et « rouil », calculés avec la forme."""
import math, os, numpy as np, bpy
from PIL import Image, ImageDraw, ImageFont
import atelier as A, loupe as Q, blend as L, bourg as B, arpagnon2 as Y
from arpagnon import N, TAU, une
PI = math.pi; LISTE = {}; F_ = Q.famille; POL = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d
class au:
    """Tout ce qui est fabriqué dans ce bloc est tourné puis posé là."""
    def __init__(s, pos=(0, 0, 0), rot=(0, 0, 0)): s.p, s.r = pos, rot
    def __enter__(s): s.d = len(A.PIECES)
    def __exit__(s, *a): Y.bouge(s.d, s.p, s.r)

# ---------------------------------------------------------------- les matières
def _a(m, n): return m.n('ShaderNodeAttribute', attribute_name=n).outputs['Fac']
def _rouille(m, f): return m.rampe(f, [(.30, (.030, .010, .006)), (.44, (.080, .026, .011)), (.57, (.165, .055, .019)), (.74, (.245, .098, .036))])
@une
def inox(c=(.60, .605, .60), rug=.27, sale=.55, tache=.0):
    """Tôle inox de cuve : brossée en rond, ternie par nuages, coulures verticales fines, un peu de calcaire, rouille là où « rouil » le dit."""
    m = N('inox'); p = m.rep(); z = m.bruit(p, 1.1, 6, .62); z2 = m.bruit(p, 7, 6, .66); f = m.bruit(p, 230, 4, .62); br = m.bruit(m.rep((380, 6, 6)), 1, 3, .7); al = m.alea()
    d1 = m.bruit(m.rep((.42, 13, 13)), 1, 6, .68); d2 = m.bruit(m.rep((1.6, 75, 75)), 1, 4, .66); co = _a(m, 'coule'); q0 = _a(m, 'rouil'); cr = m.creux(.05); cr2 = m.creux(.012)
    k = m.math('ADD', m.math('MULTIPLY', d1, .68), m.math('MULTIPLY', d2, .32)); d = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', co, .30, k), .50, .70), sale); d = m.math('ADD', d, m.math('ADD', m.math('MULTIPLY', cr, .40), m.math('MULTIPLY', cr2, .45)), clamp=True)
    col = m.mix(m.seuil(z, .32, .68), tuple(x * .86 for x in c), tuple(min(1, x * 1.07) for x in c)); col = m.mix(m.math('MULTIPLY', al, .30), col, tuple(x * y for x, y in zip(c, (.80, .79, .74)))); col = m.mix(m.math('MULTIPLY', m.seuil(z2, .52, .74), .30), col, tuple(x * .62 for x in c)); col = m.mix(m.math('MULTIPLY', d, .74), col, (.125, .105, .080)); ca = m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', d2, .5), m.math('MULTIPLY', z2, .5)), .565, .64), .26); col = m.mix(ca, col, (.70, .69, .65))
    if tache: col = m.mix(m.math('MULTIPLY', m.seuil(z, .46, .62), tache), col, (.30, .20, .115))
    q = m.seuil(m.math('ADD', q0, m.math('MULTIPLY', m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', d2, .6), m.math('MULTIPLY', z2, .4)), .5), 1.5)), .40, .72); col = m.mix(q, col, _rouille(m, m.math('ADD', m.math('MULTIPLY', f, .45), m.math('MULTIPLY', z2, .55))))
    r = m.math('ADD', m.math('MULTIPLY_ADD', br, .16, rug - .08), m.math('ADD', m.math('MULTIPLY', d, .30), m.math('ADD', m.math('MULTIPLY', q, .45), m.math('MULTIPLY', m.math('MULTIPLY_ADD', z2, 1, -.35), .22)))); me = m.math('SUBTRACT', 1.0, m.math('ADD', m.math('MULTIPLY', d, .42), m.math('ADD', m.math('MULTIPLY', q, .9), m.math('MULTIPLY', ca, .5))), clamp=True)
    return F_(m.fin(col, r, me, m.relief(m.math('ADD', m.math('MULTIPLY', br, .35), m.math('ADD', m.math('MULTIPLY', m.math('MULTIPLY', q, f), 2.2), m.math('MULTIPLY', d, .25))), .0009, .7)), 'metal', .8)
@une
def acier(c=(.105, .110, .115), us=.55, nom='acier_peint', rug=.44, fam='metal'):
    """Acier peint au minium puis repeint, laissé dehors : écailles aux arêtes, rouille qui perce et qui coule, crasse au creux."""
    m = N(nom); p = m.rep(); z = m.bruit(p, 5, 7, .66); g = m.bruit(p, 34, 8, .72); f = m.bruit(p, 240, 4, .64); br = m.bruit(m.rep((6, 130, 130)), 1, 4, .65); ar = m.arete(.005); cr = m.creux(.03); cr2 = m.creux(.008); q0 = _a(m, 'rouil'); co = _a(m, 'coule')
    col = m.mix(m.seuil(z, .32, .70), tuple(x * .78 for x in c), tuple(min(1, x * 1.12) for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(br, .50, .72), .25), col, tuple(min(1, x * 1.3 + .015) for x in c)); s = m.math('ADD', m.math('ADD', g, m.math('MULTIPLY_ADD', ar, .16, m.math('MULTIPLY', z, .30))), m.math('MULTIPLY_ADD', m.math('MULTIPLY', q0, m.seuil(m.math('ADD', m.math('MULTIPLY', m.bruit(m.rep((.55, 30, 30)), 1, 5, .68), .7), m.math('MULTIPLY', g, .3)), .36, .62)), .40, m.math('MULTIPLY', cr2, .06)))
    t = .855 - .10 * us; hal = m.math('MULTIPLY', m.seuil(s, t - .060, t), .55); q = m.seuil(s, t, t + .025); la = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY', q0, m.seuil(m.math('ADD', m.math('MULTIPLY', m.bruit(m.rep((.35, 16, 16)), 1, 6, .7), .8), m.math('MULTIPLY', g, .2)), .34, .66)), .05, .55), .72); col = m.mix(la, col, m.mix(f, (.150, .062, .026), (.235, .110, .048))); col = m.mix(hal, col, (.17, .070, .028)); col = m.mix(q, col, _rouille(m, m.math('ADD', m.math('MULTIPLY', f, .55), m.math('MULTIPLY', g, .45)))); d = m.math('MULTIPLY', m.seuil(m.math('ADD', m.bruit(m.rep((.8, 26, 26)), 1, 5, .66), m.math('MULTIPLY', co, .28)), .52, .74), .55); col = m.mix(m.math('ADD', d, m.math('MULTIPLY', cr, .5), clamp=True), col, tuple(x * .30 + .012 for x in c))
    r = m.math('ADD', m.math('MULTIPLY_ADD', br, .14, rug - .07), m.math('ADD', m.math('MULTIPLY', q, .42), m.math('MULTIPLY', d, .25))); return F_(m.fin(col, r, m.math('MULTIPLY', q, .12), m.relief(m.math('ADD', m.math('MULTIPLY', br, .30), m.math('SUBTRACT', m.math('MULTIPLY', m.math('MULTIPLY', q, f), 1.5), m.math('MULTIPLY', q, .75))), .0014, .85)), fam, .8)
@une
def galva(sale=.6, c=(.46, .475, .48)):      # zinc : fleurs de galvanisation, ternies, avec des coulures
    m = N('galva'); p = m.rep(); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 70.0}, feature='F1'); s = m.n('ShaderNodeSeparateXYZ', {0: v.outputs['Color']}).outputs[0]; z = m.bruit(p, 3.2, 7, .66); f = m.bruit(p, 260, 4, .6); co = _a(m, 'coule'); q0 = _a(m, 'rouil'); cr = m.creux(.03); d = m.math('ADD', m.math('MULTIPLY', m.seuil(m.math('ADD', m.bruit(m.rep((.7, 24, 24)), 1, 6, .68), m.math('MULTIPLY', co, .3)), .47, .72), sale), m.math('MULTIPLY', cr, .5), clamp=True)
    col = m.mix(s, tuple(x * .88 for x in c), tuple(x * 1.07 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(z, .42, .66), .55), col, (.55, .55, .53)); col = m.mix(m.math('MULTIPLY', d, .72), col, (.105, .092, .072)); g = m.bruit(p, 22, 9, .74); q = m.seuil(m.math('ADD', g, m.math('MULTIPLY', q0, .32)), .655, .70); col = m.mix(q, col, _rouille(m, f)); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', s, .16, .36), m.math('MULTIPLY', m.math('ADD', d, q, clamp=True), .34)), m.math('SUBTRACT', .85, m.math('ADD', m.math('MULTIPLY', d, .5), m.math('MULTIPLY', q, .8)), clamp=True), m.relief(m.math('MULTIPLY_ADD', f, .6, m.math('MULTIPLY', q, .8)), .0007, .7)), 'metal', .8)
@une
def cuivre(c=(.90, .46, .27), patine=.62):
    m = N('cuivre_cuve'); p = m.rep(); z = m.bruit(p, 2.2, 7, .64); z2 = m.bruit(p, 13, 7, .68); f = m.bruit(p, 210, 4, .6); ma = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 26.0}, feature='SMOOTH_F1').outputs['Distance']; d = m.bruit(m.rep((.6, 17, 17)), 1, 6, .67); cr = m.creux(.04); cr2 = m.creux(.010); br = m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', z, .55), m.math('MULTIPLY', d, .45)), .46, .66), patine); br = m.math('ADD', br, m.math('MULTIPLY', cr, .55), clamp=True)
    col = m.mix(m.seuil(z2, .32, .70), c, tuple(x * y for x, y in zip(c, (.86, .74, .62)))); col = m.mix(m.math('MULTIPLY', br, .80), col, (.165, .062, .030)); v = m.math('MULTIPLY', m.math('MULTIPLY', m.math('ADD', cr2, m.math('MULTIPLY', _a(m, 'coule'), .9), clamp=True), m.seuil(z2, .44, .60)), .85); col = m.mix(v, col, m.mix(f, (.075, .24, .185), (.20, .42, .33)))
    return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .10, .13), m.math('ADD', m.math('MULTIPLY', br, .26), m.math('MULTIPLY', v, .45))), m.math('SUBTRACT', 1.0, m.math('MULTIPLY', v, .9)), m.relief(m.math('ADD', m.math('MULTIPLY', ma, 1.3), m.math('MULTIPLY', f, .12)), .0035, .55)), 'metal', .7)
def tresse(): return Q.matiere('inox_petit', (.60, .60, .59), (.40, .39, .37), .30, 'metal', 160, .0003, met=1.0)
def piece(): return inox(sale=.35, rug=.24)      # la petite robinetterie
def noir(): return Q.matiere('caoutchouc_noir', (.022, .022, .023), (.040, .038, .036), .70, 'lisse', 140, .0006)
def laiton_(): return Q.metal('laiton', vert=.35)
def rouille_(): return Q.metal('fer', rouille=1.0)

# ---------------------------------------------------------------- les outils
def attr(o, nom, f):
    """Une valeur par point, calculée d'après sa place dans le repère de fabrication."""
    n = len(o.data.vertices); p = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', p); v = np.clip(f(p.reshape(-1, 3).astype(float)), 0, 1).astype(np.float32); a = o.data.attributes.get(nom) or o.data.attributes.new(nom, 'FLOAT', 'POINT'); a.data.foreach_set('value', v); return o
def semer(nom, VF, M, mat, angle=35, alea=None):
    """Le même petit maillage posé en n endroits. M : liste de (position, matrice 3x3)."""
    v0, f0 = np.asarray(VF[0], float), VF[1]; n = len(v0); P = np.concatenate([v0 @ np.asarray(r, float).T + np.asarray(p, float) for p, r in M]); return A.maille(nom, P, [tuple(i + k * n for i in q) for k in range(len(M)) for q in f0], mat, repere=np.concatenate([v0 + [k * .37, k * .11 % 3, 0] for k in range(len(M))]), angle=angle, alea=alea)
def rond(prof, n, bas=True, haut=True):      # un petit tour en nombres purs
    prof = np.asarray(prof, float); a = np.arange(n) * TAU / n; v = np.stack([np.outer(prof[:, 0], np.cos(a)), np.outer(prof[:, 0], np.sin(a)), np.repeat(prof[:, 1:2], n, 1)], -1).reshape(-1, 3); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    if bas: f.append(tuple(range(n))[::-1])
    if haut: f.append(tuple((len(prof) - 1) * n + j for j in range(n)))
    return v, f
def reunir(*VF):
    v, f, k = [], [], 0
    for a, b in VF: v.append(a); f += [tuple(i + k for i in q) for q in b]; k += len(a)
    return np.concatenate(v), f
_BOULON = reunir(rond([(1.62, 0), (1.62, .20), (1.52, .28)], 14), rond([(.94, .285), (1.0, .34), (1.0, .95), (.86, 1.05)], 6), rond([(.52, 1.055), (.52, 1.42), (.44, 1.5)], 10))      # rondelle, écrou, bout fileté ; r = 1
def base(n, h=None):      # une rotation qui envoie z sur n
    n = np.asarray(n, float); n = n / np.linalg.norm(n); a = np.asarray(h if h is not None else ([0, 0, 1.0] if abs(n[2]) < .9 else [1.0, 0, 0]), float); x = np.cross(a, n); x /= np.linalg.norm(x); return np.stack([x, np.cross(n, x), n], 1)
def boulons(P, Nn, r, mat=None, nom='boulons'):
    R = A.R; M = []
    for p, n in zip(P, Nn): c, s = math.cos(t := R.uniform(0, TAU)), math.sin(t); M.append((p, base(n) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) * r))
    return semer(nom, _BOULON, M, mat or piece(), 30)
def rang(n, r, z, ph=0): a = np.arange(n) * TAU / n + ph; return np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], 1)
def anneau(nom, R_, r, mat, z=0, n=96, k=8, axe=None, plat=1.0): a = np.arange(n) * TAU / n; return A.tube(nom, np.stack([R_ * np.cos(a), R_ * np.sin(a), np.full(n, z)], 1), r, mat, k, True, section=[(math.cos(t) * plat, math.sin(t)) for t in np.arange(k) * TAU / k] if plat != 1 else None)
def disque(nom, r, mat, n=64):      # face vers -y, avec l'UV « image »
    a = np.arange(n) * TAU / n; v = np.stack([r * np.cos(a), 0 * a, r * np.sin(a)], 1); o = A.maille(nom, v, [tuple(range(n))], mat); u = o.data.uv_layers.new(name='image'); q = np.empty(n, np.int32); o.data.loops.foreach_get('vertex_index', q); u.data.foreach_set('uv', (np.stack([v[q, 0], v[q, 2]], 1) / (2 * r) + .5).astype(np.float32).ravel()); return o
def cintre(pts, rc, n=9):
    """Une ligne brisée dont chaque angle devient un arc de rayon rc. Rend les points et les deux bouts de chaque arc."""
    P = [np.asarray(p, float) for p in pts]; o = [P[0]]; b = []
    for i in range(1, len(P) - 1):
        u, v = P[i - 1] - P[i], P[i + 1] - P[i]; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; an = math.acos(np.clip(u @ v, -1, 1))
        if an > PI - .02: o.append(P[i]); continue
        d = min(rc / math.tan(an / 2), lu * .49, lv * .49); r = d * math.tan(an / 2); c = P[i] + (u + v) / np.linalg.norm(u + v) * r / math.sin(an / 2); a0, a1 = P[i] + u * d - c, P[i] + v * d - c; w = math.acos(np.clip(a0 @ a1 / r / r, -1, 1))
        for t in np.linspace(0, 1, n): o.append(c + (math.sin((1 - t) * w) * a0 + math.sin(t * w) * a1) / math.sin(w))
        b += [(P[i] + u * d, -u), (P[i] + v * d, v)]
    return np.array(o + [P[-1]]), b
def bague(p, d, R_, r, mat, plat=1.0): s = len(A.PIECES); o = anneau('bague', R_, r, mat, 0, 48, 8, plat=plat); from mathutils import Matrix; o.data.transform(Matrix.Translation(p) @ Matrix(base(d).tolist()).to_4x4()); return o
def conduite(pts, r, mat, rc=None, n=20, soud=True, nom='conduite'):
    """Un tuyau cintré, cordon de soudure aux deux bouts de chaque coude."""
    Q_, b = cintre(pts, rc or r * 3); o = A.tube(nom, Q_, r, mat, n)
    if soud:
        for p, d in b: bague(p, d, r, r * .055 + .0008, mat)
    return o
def bride(r, mat, z=0, re=None, e=None, nb=8, simple=False):      # deux brides boulonnées et leur joint, l'axe est z
    re = re or r * 1.75; e = e or max(.012, r * .20); c = e * .15
    for s in ((-1,) if simple else (-1, 1)):
        a, b = (z + .0015, z + e) if s > 0 else (z - e, z - .0015); cercle('bride', [(r * .98, a, 'v'), (re - c, a, 'v'), (re, a + c, 'v'), (re, b - c, 'v'), (re - c, b, 'v'), (r * 1.22, b, 'v'), (r * 1.03, b + (r * .35 if s > 0 else 0), 'v'), (r * .98, b, 'v')] if s > 0 else [(r * .98, a, 'v'), (r * 1.03, a - r * .35, 'v'), (r * 1.22, a, 'v'), (re - c, a, 'v'), (re, a + c, 'v'), (re, b - c, 'v'), (re - c, b, 'v'), (r * .98, b, 'v')], mat, n=40, lis=1)
    if not simple: cercle('joint', [(r, z - .0015, 'v'), (re * .985, z - .0015, 'v'), (re * .985, z + .0015, 'v'), (r, z + .0015, 'v')], noir(), n=32, lis=1)
    k = rang(nb, (r * 1.18 + re) / 2, 0, PI / nb); rb = min((re - r * 1.18) * .24, .016); P, D = [], []
    for s in (1,) if simple else (1, -1): P += [(x, y, z + (s * e if not simple else -.0015)) for x, y, _ in k]; D += [(0, 0, s)] * nb
    boulons(P, D, rb)
def collier(r, mat, z=0):      # raccord clamp de laiterie : deux coquilles et l'écrou à oreilles
    cercle('clamp', [(r * 1.02, z - .014), (r * 1.36, z - .012), (r * 1.42, z), (r * 1.36, z + .012), (r * 1.02, z + .014)], mat, n=36, lis=4)
    for x in (-1, 1): A.planche('patte', (r * .42, .012, .020), mat, (x * r * 1.52, 0, z), ar=.004)
    A.tube('tirant', [(r * 1.60, -.018, z), (r * 1.60, .046, z)], .0045, mat, 8); A.sphere('ecrou-papillon', (.010, .014, .010), mat, (r * 1.60, .034, z), n=12)
    for s in (-1, 1): A.planche('oreille', (.020, .010, .005), mat, (r * 1.60, .041, z + s * .011), (0, s * -.9, 0), ar=.002)
def volant(R_, mat, nb=5, moyeu=None):      # axe z, au repos à z = 0
    n = 160; a = np.arange(n) * TAU / n; A.tube('volant', np.stack([R_ * np.cos(a), R_ * np.sin(a), 0 * a], 1), R_ * .095 * (1 + .05 * np.cos(a * 16)), mat, 12, True)
    for i in range(nb): t = i * TAU / nb; e = np.array([math.cos(t), math.sin(t), 0]); A.tube('rayon', [e * R_ * .12 + [0, 0, -R_ * .16], e * R_ * .5 + [0, 0, -R_ * .13], e * R_ * .97], [R_ * .085, R_ * .06, R_ * .055], mat, 8)
    A.tour('moyeu', [(0, -R_ * .30, 'v'), (R_ * .16, -R_ * .30), (R_ * .20, -R_ * .16), (R_ * .16, -R_ * .02, 'v'), (0, -R_ * .02, 'v')], mat, n=20, lis=3); boulons([(0, 0, -R_ * .02)], [(0, 0, 1)], R_ * .085, moyeu or piece())
def _cadran(nom, titre, unite, val, mx, rouge=None):
    p = os.path.join(L.TMP, f'cadran_{nom}.png'); n = 768; im = Image.new('RGB', (n, n), (236, 233, 222)); d = ImageDraw.Draw(im); c = n / 2; f = ImageFont.truetype(POL, 58); f2 = ImageFont.truetype(POL, 38); an = lambda v: math.radians(135 + 270 * v / mx)
    if rouge: d.arc((62, 62, n - 62, n - 62), math.degrees(an(rouge)), math.degrees(an(mx)), (190, 30, 22), 26)
    for i in range(51): a = an(mx * i / 50); l = 62 if i % 5 == 0 else 32; q = 330; d.line([(c + q * math.cos(a), c + q * math.sin(a)), (c + (q - l) * math.cos(a), c + (q - l) * math.sin(a))], (22, 22, 22), 9 if i % 5 == 0 else 5)
    for i in range(0, 11, 2): a = an(mx * i / 10); d.text((c + 215 * math.cos(a), c + 215 * math.sin(a)), f'{mx * i / 10:g}', (20, 20, 20), f, 'mm')
    d.text((c, c - 112), unite, (20, 20, 20), f2, 'mm'); d.text((c, c + 236), titre, (130, 20, 26), f2, 'mm'); a = an(val); s = (math.cos(a + PI / 2), math.sin(a + PI / 2)); d.polygon([(c + 285 * math.cos(a), c + 285 * math.sin(a)), (c + 13 * s[0], c + 13 * s[1]), (c - 80 * math.cos(a), c - 80 * math.sin(a)), (c - 13 * s[0], c - 13 * s[1])], (24, 22, 22)); d.ellipse((c - 26, c - 26, c + 26, c + 26), (60, 60, 60)); im.save(p); return p
def manometre(r=.055, nom='pression', titre='PRESSION', unite='bar', val=2.4, mx=6, rouge=4.5):      # cadran vers -y, sa tige descend de r * 2
    q = piece(); A.tour('boitier', [(0, r * .62, 'v'), (r * .90, r * .62), (r * 1.0, r * .50), (r * 1.0, 0, 'v'), (r * 1.12, 0), (r * 1.14, -r * .10), (r * 1.10, -r * .20), (r * .97, -r * .20, 'v'), (r * .95, -r * .02, 'v'), (0, -r * .02, 'v')], q, rot=(PI / 2, 0, 0), n=48, lis=3)
    # le tour regarde vers -y : z local devient -y
    o = disque('cadran', r * .945, A.peinte(f'cadran_{nom}', _cadran(nom, titre, unite, val, mx, rouge), .45)); A.place(o, (0, -r * .66 + r * .02, 0)); return q
def cadran(r=.055, pos=(0, 0, 0), lacet=0, **k):
    with au(pos, (0, 0, lacet)):
        q = piece(); A.tour('boitier', [(0, 0, 'v'), (r * .90, 0), (r, r * .10), (r, r * .55, 'v'), (r * 1.11, r * .57), (r * 1.14, r * .66), (r * 1.08, r * .76), (r * .97, r * .76, 'v'), (r * .95, r * .60, 'v'), (0, r * .60, 'v')], q, (0, 0, r * 2), (PI / 2, 0, 0), 44, 3); nom = k.get('nom', 'pression'); a = dict(titre='PRESSION', unite='bar', val=2.4, mx=6, rouge=4.5); a.update({x: y for x, y in k.items() if x != 'nom'}); A.place(disque('cadran', r * .95, A.peinte(f'cadran_{nom}', _cadran(nom, a['titre'], a['unite'], a['val'], a['mx'], a['rouge']), .42)), (0, -r * .62, r * 2)); A.tour('vitre', [(0, r * .70), (r * .5, r * .695), (r * .955, r * .66, 'v')], A.verre(), (0, 0, r * 2), (PI / 2, 0, 0), 32, 2); A.tube('tige', [(0, -r * .3, 0), (0, -r * .3, r * 1.1)], r * .16, q, 12); A.tour('six-pans', [(r * .28, r * .15, 'v'), (r * .30, r * .2, 'v'), (r * .30, r * .55, 'v'), (r * .28, r * .6, 'v')], q, (0, -r * .3, 0), n=6, lis=1)
def plaque(l, h, lignes, pos, rot=(0, 0, 0), nom='plaque', fond=(196, 190, 172), encre=(26, 24, 24), rug=.38):
    """Une plaque rivetée : lignes = (texte, taille, y) en fractions de la hauteur."""
    p = os.path.join(L.TMP, f'{nom}.png'); W = 1536; H = int(W * h / l); im = Image.new('RGB', (W, H), fond); d = ImageDraw.Draw(im); b = int(H * .045); d.rectangle((b, b, W - b, H - b), outline=encre, width=max(4, b // 3))
    for t, s, y in lignes:
        f = ImageFont.truetype(POL, int(s * H))
        while f.getlength(t) > W * .86: f = ImageFont.truetype(POL, f.size - 3)
        d.text((W / 2, y * H), t, encre, f, 'mm')
    im.save(p)
    with au(pos, rot): A.planche('plaque', (l + .012, h + .012, .004), piece(), (0, .003, 0), (PI / 2, 0, 0), ar=.0012, jeu=0); A.image_plane('gravure', l, h, A.peinte(nom, p, rug, .0, .3, vieux=.45), (0, -.0008, 0)); boulons([(x * (l / 2 - .0), -.0005, z * (h / 2 - .0)) for x in (-.93, .93) for z in (-.86, .86)], [(0, -1, 0)] * 4, .0045)
def bosses(amp, k=2.2, g=5):
    """La tôle roulée n'est jamais ronde : creux et ventres de quelques millimètres."""
    def f(v):
        q = np.hypot(v[:, 0], v[:, 1]); d = amp * (A._bruit(v * [1, 1, .8], k, g) * .7 + A._bruit(v, k * 2.7, g + 1) * .3) * np.clip(q / (q.max() * .5) - .4, 0, 1); w = v.copy(); w[:, :2] *= (1 + d / np.maximum(q, 1e-6))[:, None]; return w
    return f
def coulures(g, k=6.0, bas=-9, haut=9, l=1.5, seuil=.2):      # des coulures qui partent du haut et s'éteignent
    def f(p): th = np.arctan2(p[:, 1], p[:, 0]); s = sum(np.sin(j * th + (g * 1.7 + j * j) % 6.28) * w for j, w in ((3, .5), (7, .6), (13, .6), (29, .5), (53, .4))); return np.clip(s * .5 + .25 - seuil, 0, 1) * np.clip(1 - (haut - p[:, 2]) / l, 0, 1) * (p[:, 2] <= haut + .02)
    return f
def corps(r, z0, z1, nv, mat, g=3, amp=.005, bas='', lon=3, col=None):
    """Le corps d'une cuve : viroles soudées, chacune un peu cabossée, joints verticaux décalés."""
    zs = np.linspace(z0, z1, nv + 1); se = col or mat
    for i in range(nv):
        a, b = zs[i], zs[i + 1]; h = b - a; w = bosses(amp, 1.9 / max(r, .5) ** .5, g + i * 3); f = lambda v, a=a, h=h, w=w: v + (w(v) - v) * np.sin(PI * np.clip((v[:, 2] - a) / h, 0, 1))[:, None] ** .6; o = A.tour(f'virole{i}', [(r, z) for z in np.linspace(a, b, 5)], mat, n=60, lis=4, deforme=f, alea=float(A.R.random() * .9), fil=True); _ouvrir(o); attr(o, 'coule', coulures(g + i, haut=b, l=h * 1.2))
        if i: anneau('soudure', r + .001, .0055, se, a, 144, 6)
        for j in range(lon): t = (j + (i % 2) * .5 + .13) * TAU / lon; e = np.array([math.cos(t), math.sin(t), 0]); A.tube('soudure', [e * (r + .001) + [0, 0, z] for z in np.linspace(a + .01, b - .01, 24)], .0045, se, 6)
    return zs
def _ouvrir(o):      # ôte les deux fonds : ils seraient cachés, et se verraient à la cuisson
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 6], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free(); return o
def fond(r, z, h, mat, sens=1, g=9, amp=.003, trou=0.0, nom='dome'):
    t = np.linspace(0, PI / 2, 14); P = [(r * math.cos(a) ** .82 if a < PI / 2 - 1e-6 else 0, z + sens * h * math.sin(a)) for a in t]; P = [p for p in P if p[0] >= trou]; o = A.tour(nom, P if sens > 0 else P[::-1], mat, n=60, lis=3, deforme=bosses(amp, 2.0, g), alea=float(A.R.random() * .9)); _ouvrir(o); attr(o, 'coule', lambda p: .35 + .3 * np.sin(p[:, 0] * 2.1 + g) * np.sin(p[:, 1] * 1.7)); anneau('soudure', r + .001, .006, mat, z, 144, 6); return o
def surdome(r, z, h, d): return z + h * math.sin(math.acos(min(1, (d / r) ** (1 / .82))))      # la hauteur du dôme à la distance d de l'axe
def trappe(r, mat, z=0, nb=0, col=None):      # trou d'homme rond, axe z, posé à z
    cercle('col', [(r, z - .10, 'v'), (r, z + .07, 'v'), (r + .035, z + .072), (r + .035, z + .092, 'v'), (r - .01, z + .092, 'v')], mat, n=48, lis=2); A.tour('couvercle', [(0, z + .175), (r * .5, z + .160), (r * .92, z + .115), (r + .02, z + .112, 'v'), (r + .028, z + .108), (r + .028, z + .096, 'v'), (0, z + .096, 'v')][::-1], mat, n=48, lis=4); cercle('joint', [(r - .005, z + .092, 'v'), (r + .03, z + .092, 'v'), (r + .03, z + .096, 'v'), (r - .005, z + .096, 'v')], noir(), n=48, lis=1)
    A.planche('traverse', (r * 2.35, .05, .018), mat, (0, 0, z + .205), ar=.005)
    for s in (-1, 1): A.tube('charniere', [(s * (r + .07), -.035, z + .085), (s * (r + .07), .035, z + .085)], .014, mat, 12); A.planche('bielle', (.13, .03, .012), mat, (s * (r + .07), 0, z + .145), (0, PI / 2, 0), ar=.004)
    A.tube('vis', [(0, 0, z + .165), (0, 0, z + .29)], .014, mat, 14)
    with au((0, 0, z + .30)): volant(r * .52, col or acier((.30, .022, .018), .5, 'peinture_rouge'))
def echelle(h, mat, l=.42, pas=.28, dep=0.0):      # montants selon z, barreaux selon x, face vers -y
    for x in (-l / 2, l / 2): A.planche('montant', (h, .050, .010), mat, (x, 0, h / 2), (0, -PI / 2, 0), ar=.002, jeu=.0006)
    for i in range(int((h - .12) / pas) + 1): A.tube('barreau', [(-l / 2 - .006, 0, .14 + i * pas), (l / 2 + .006, 0, .14 + i * pas)], .011, mat, 10)
def pattes(h, mat, l=.42, d=.20, pas=1.6):
    for z in np.arange(.35, h - .1, pas):
        for x in (-l / 2, l / 2): A.planche('patte', (d, .040, .008), mat, (x, d / 2, z), (0, 0, PI / 2), ar=.002); 
        boulons([(x, -.006, z) for x in (-l / 2, l / 2)], [(0, -1, 0)] * 2, .007)
def crinoline(h, mat, z0=2.2, l=.42, r=.36, pas=.75):
    a = np.linspace(-.62, PI + .62, 26); arc = lambda z: np.stack([r * np.cos(a), -.32 - r * np.sin(a) * 1.0, np.full(26, z)], 1)
    zs = np.arange(z0, h + .01, pas)
    for z in zs: A.tube('arceau', np.r_[[(l / 2, -.01, z)], arc(z), [(-l / 2, -.01, z)]], 1, mat, section=[(-.004, -.022), (.004, -.022), (.004, .022), (-.004, .022)])
    for t in np.linspace(.0, PI, 5): x, y = (r - .005) * math.cos(t), -.32 - (r - .005) * math.sin(t); A.tube('filante', [(x, y, zs[0] - .03), (x, y, zs[-1] + .03)], 1, mat, section=[(-.004, -.020), (.004, -.020), (.004, .020), (-.004, .020)] if False else [(.020 * math.sin(t) * u - .004 * math.cos(t) * w, .020 * math.cos(t) * u + .004 * math.sin(t) * w) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def garde(pts, mat, h=1.05, pas=1.1, ferme=False, r=.0212, plinthe=True):
    """Garde-corps d'usine : potelets, lisse, sous-lisse, plinthe, platines boulonnées."""
    P = [np.asarray(p, float) for p in pts]; P_ = P + ([P[0]] if ferme else []); po = []
    for a, b in zip(P_[:-1], P_[1:]):
        d = np.linalg.norm(b - a); k = max(1, round(d / pas)); po += [a + (b - a) * i / k for i in range(k)]
    if not ferme: po.append(P[-1])
    for p in po: A.tube('potelet', [p, p + [0, 0, h - .01]], r * .95, mat, 12); A.tour('platine', [(0, 0, 'v'), (r * 2.4, 0, 'v'), (r * 2.4, .008, 'v'), (r * 1.1, .008, 'v'), (r * 1.0, .016)], mat, tuple(p), n=20, lis=1); boulons([p + [x, y, .008] for x, y in ((r * 1.7, 0), (-r * 1.7, 0))], [(0, 0, 1)] * 2, .006)
    for z, q in ((h, r), (h * .55, r * .82)):
        if ferme and len(P) > 12: A.tube('lisse', [p + [0, 0, z] for p in P], q, mat, 14, True)
        elif ferme: A.tube('lisse', cintre([(P[0] + P[1]) / 2, *P[1:], P[0], (P[0] + P[1]) / 2], .12)[0] + [0, 0, z], q, mat, 14)
        else: A.tube('lisse', cintre(P, .12)[0] + [0, 0, z], q, mat, 14)
    if plinthe: A.tube('plinthe', (np.array(P_) if not ferme or len(P) <= 12 else np.array(P)) + [0, 0, .09], 1, mat, ferme=ferme and len(P) > 12, section=[(-.003, -.055), (.003, -.055), (.003, .055), (-.003, .055)] if abs(np.cross((P_[1] - P_[0]) / np.linalg.norm(P_[1] - P_[0]), [0, 0, 1])[2]) < 1e-6 else None)
def boite(dx, dy, dz): v = np.array([(x, y, z) for x in (-dx / 2, dx / 2) for y in (-dy / 2, dy / 2) for z in (-dz / 2, dz / 2)]); return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def caillebotis(x0, x1, y0, y1, z, mat, pas=.034, h=.030, garde_=None):
    """Plancher en caillebotis : barres porteuses selon y, entretoises torsadées selon x, cadre."""
    I = np.eye(3); X = np.arange(x0 + pas / 2, x1, pas); k = lambda x, y: garde_ is None or garde_(x, y); M = []; S_ = .10
    if garde_ is None: semer('barres', boite(.0045, y1 - y0, h), [((x, (y0 + y1) / 2, z - h / 2), I) for x in X], mat); Yy = np.arange(y0 + .05, y1, S_); semer('entretoises', boite(x1 - x0, .006, .006), [(((x0 + x1) / 2, y, z - .004), I) for y in Yy], mat)
    else:
        for x in X:
            ys = np.arange(y0, y1 + .01, .02); g = np.array([k(x, y) for y in ys]); i = np.flatnonzero(np.diff(np.r_[0, g.astype(int), 0]))
            for a, b in zip(i[::2], i[1::2]):
                if b - a > 1: M.append(((x, (ys[a] + ys[b - 1]) / 2, z - h / 2), np.diag([1, ys[b - 1] - ys[a], 1])))
        semer('barres', boite(.0045, 1, h), M, mat); M = []
        for y in np.arange(y0 + .05, y1, S_):
            xs = np.arange(x0, x1 + .01, .02); g = np.array([k(x, y) for x in xs]); i = np.flatnonzero(np.diff(np.r_[0, g.astype(int), 0]))
            for a, b in zip(i[::2], i[1::2]):
                if b - a > 1: M.append((((xs[a] + xs[b - 1]) / 2, y, z - .004), np.diag([xs[b - 1] - xs[a], 1, 1])))
        semer('entretoises', boite(1, .006, .006), M, mat)
def profile(nom, a, b, mat, h=.16, l=.08, e=.008, up=(0, 0, 1), type_='I'):
    """Une poutrelle laminée de a vers b : 'I', 'U' ou 'L'."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; n = np.linalg.norm(d); d /= n; u = np.asarray(up, float); u = u - d * (u @ d); u /= np.linalg.norm(u); s = np.cross(u, d); w = e * 1.35
    S = {'I': [(-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, -h / 2 + w), (e, -h / 2 + w * 1.25), (e / 2, -h / 2 + w * 1.9), (e / 2, h / 2 - w * 1.9), (e, h / 2 - w * 1.25), (l / 2, h / 2 - w), (l / 2, h / 2), (-l / 2, h / 2), (-l / 2, h / 2 - w), (-e, h / 2 - w * 1.25), (-e / 2, h / 2 - w * 1.9), (-e / 2, -h / 2 + w * 1.9), (-e, -h / 2 + w * 1.25), (-l / 2, -h / 2 + w)], 'U': [(0, -h / 2), (l, -h / 2), (l, -h / 2 + w * .8), (e, -h / 2 + w * 1.5), (e, h / 2 - w * 1.5), (l, h / 2 - w * .8), (l, h / 2), (0, h / 2)], 'L': [(0, 0), (l, 0), (l, e), (e, e), (e, h), (0, h)]}[type_]
    k = max(2, int(n / .25)); m = len(S); v = np.concatenate([a + d * n * i / k + np.outer([p[0] for p in S], s) + np.outer([p[1] for p in S], u) for i in range(k + 1)]); f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k) for j in range(m)] + [tuple(range(m))[::-1], tuple(k * m + j for j in range(m))]; rep = np.concatenate([np.stack([np.full(m, n * i / k), [p[0] for p in S], [p[1] for p in S]], 1) for i in range(k + 1)]); al = float(A.R.random())
    return A.maille(nom, v, f, mat, repere=rep + [al * 37, al * 3, al * 5], angle=30, alea=al)
def ondulee(nom, l, h, mat, pas=.076, am=.009, e=.0009, courbe=None, g=0, nz=None):      # tôle ondulée : ondes selon x, longue selon z, face vers -y
    nx = int(round(l / pas * 10)); nz = nz or max(6, int(h / .12)); x = np.linspace(-l / 2, l / 2, nx + 1); z = np.linspace(0, h, nz + 1); X, Z_ = np.meshgrid(x, z); y = am * np.cos(X / pas * TAU); y = y + .006 * A._bruit(np.stack([X, 0 * X, Z_], -1).reshape(-1, 3), 2.2, 77 + g).reshape(X.shape); f = []; n = nx + 1; v = np.concatenate([np.stack([X, y - e, Z_], -1).reshape(-1, 3), np.stack([X, y + e, Z_], -1).reshape(-1, 3)]); m = n * (nz + 1); rep = v[:, [2, 0, 1]].copy()
    if courbe: v = courbe(v)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(nz) for j in range(nx)]; f = f + [tuple(k + m for k in q[::-1]) for q in f]; bo = list(range(n)) + [i * n + nx for i in range(1, nz + 1)] + [nz * n + j for j in range(nx - 1, -1, -1)] + [i * n for i in range(nz - 1, 0, -1)]; f += [(bo[i], bo[i - 1], bo[i - 1] + m, bo[i] + m) for i in range(len(bo))]
    return A.maille(nom, v, f, mat, repere=rep + [g * 3.1, g * 1.7, 0], angle=60)
def niveau(h, r=.018, plein=.62):      # tube de niveau : la bière s'y voit, face vers -y, z de 0 à h
    q = piece()
    for z in (0, h): A.tour('robinet-niveau', [(0, -.05, 'v'), (.030, -.045), (.030, .045), (0, .05, 'v')], q, (0, 0, z), n=24, lis=3); A.tube('raccord', [(0, 0, z), (0, .12, z)], .017, q, 14); 
    A.tube('verre-niveau', [(0, 0, .04), (0, 0, h - .04)], r, A.verre(), 18, bouts=False); A.tube('biere', [(0, 0, .04), (0, 0, h * plein)], r * .78, Q.matiere('biere_ambre', (.50, .155, .014), (.34, .085, .008), .12, 'lisse', 40, .0001), 14); cercle('collerette', [(0, 0), (r * .75, .002), (r * .78, .035), (0, .038)], Q.matiere('mousse_niveau', (.80, .72, .55), (.66, .55, .37), .7, 'croute', 200, .0006), (0, 0, h * plein), n=16, lis=2)
    for s in (-1, 1): A.tube('barrette', [(s * .036, .004, .03), (s * .036, .004, h - .03)], .0055, q, 8)
    g = Q.matiere('email_blanc', (.74, .73, .69), (.55, .53, .47), .30, 'lisse', 60, .0002); A.planche('regle', (h - .12, .045, .004), g, (.075, .015, h / 2), (PI / 2, -PI / 2, 0), ar=.001, jeu=0); semer('graduations', boite(1, .0012, .003), [((.075 - (.022 - w) / 1 * .5 + .0, .0118, z), np.diag([w, 1, 1])) for z, w in ((.12 + i * .05, .036 if i % 5 == 0 else .020) for i in range(int((h - .26) / .05)))], Q.matiere('encre_noire', (.02, .02, .02), (.03, .03, .03), .5, 'lisse'))
def purge(r=.03):      # robinet d'échantillon, sort vers -y
    q = piece(); A.tube('nez', cintre([(0, .02, 0), (0, -.12, 0), (0, -.12, -.09)], .035)[0], r * .55, q, 14); A.tour('corps', [(r * .6, -.035, 'v'), (r * 1.05, -.03), (r * 1.05, .03), (r * .6, .035, 'v')], q, (0, -.05, 0), (PI / 2, 0, 0), 24, 3); A.tube('axe', [(0, -.05, 0), (0, -.05, .055)], r * .3, q, 10); A.tube('manette', [(0, -.05, .055), (0, -.075, .066), (0, -.15, .072)], [r * .34, r * .26, r * .36], acier((.30, .022, .018), .4, 'peinture_rouge'), 12)
def vanne_papillon(r, mat=None, z=0, ouvert=False):      # axe z, manette vers -y
    q = piece(); A.tour('corps-vanne', [(r * 1.02, z - .024, 'v'), (r * 1.55, z - .022), (r * 1.60, z), (r * 1.55, z + .022), (r * 1.02, z + .024, 'v')], q, n=36, lis=3); A.tour('tourillon', [(0, 0, 'v'), (r * .42, 0), (r * .42, r * .9, 'v'), (r * .30, r * .9, 'v'), (r * .30, r * 1.3), (0, r * 1.32)], q, (0, -r * 1.45, z), (PI / 2, 0, 0), 24, 3); a = 0 if ouvert else 1.05
    with au((0, -r * 2.55, z), (0, a, 0)): A.planche('manette', (.17, .022, .009), mat or acier((.30, .022, .018), .4, 'peinture_rouge'), (.075, 0, 0), (PI / 2, 0, 0), ar=.004); A.tour('pastille', [(0, 0), (.018, 0), (.018, .014), (0, .015)], q, (0, .006, 0), (PI / 2, 0, 0), 18, 2)
    for x in np.linspace(-.5, .5, 5): boulons([(r * 1.9 * math.sin(x), -r * 1.75 , z + .0)], [(0, -1, 0)], .003) if False else None

def cercle(nom, pts, mat, *a, **k):
    """Un anneau tourné : le profil est refermé sur lui-même, sans les deux disques que le tour ajoute."""
    P = [tuple(p[:2]) + ('v',) for p in pts] if k.pop('vif', False) else list(pts); return _ouvrir(A.tour(nom, [(*P[0][:2], 'v'), *P[1:], (*P[0][:2], 'v')], mat, *a, **k))

# ---------------------------------------------------------------- les cuves
VERTF, ROUGE, GRIS, NOIRF = (.040, .080, .062), (.30, .022, .018), (.30, .31, .305), (.060, .064, .068)
def noirci(): return acier(NOIRF, .6, 'acier_noir')
def gris(): return acier(GRIS, .7, 'acier_gris')
def rouge(): return acier(ROUGE, .4, 'peinture_rouge')
def jupe(r, h, mat, n=8, trous=True):      # la cuve repose sur une couronne de poteaux
    anneau('couronne', r - .03, 1, mat, h - .06, 96, 4) if False else cercle('couronne', [(r - .09, h - .14, 'v'), (r + .02, h - .14, 'v'), (r + .02, h, 'v'), (r - .09, h, 'v')], mat, n=60, lis=1); P = []
    for i in range(n):
        t = (i + .5) * TAU / n; c, s = math.cos(t), math.sin(t); profile('poteau', (c * (r - .06), s * (r - .06), .02), (c * (r - .06), s * (r - .06), h - .13), mat, .18, .16, .010, up=(c, s, 0)); A.planche('semelle', (.34, .34, .02), mat, (c * (r - .06), s * (r - .06), .011), (0, 0, t), ar=.003); P += [(c * (r - .06) + u * c - w * s, s * (r - .06) + u * s + w * c, .021) for u in (-.13, .13) for w in (-.13, .13)]
    boulons(P, [(0, 0, 1)] * len(P), .013)
@asset('cuve-garde-geante', 'cuves', 'très haute cuve de garde en inox, dôme, trou d\'homme, crinoline, niveau : 10,6 m')
def _():
    r, zb, zh = 2.2, 1.35, 9.3; I = inox(); s = noirci(); jupe(r, zb, s, 10); fond(r, zb, .55, I, -1, 4); zs = corps(r, zb, zh, 5, I, 3, .006); H = .85; fond(r, zh, H, I, 1, 8, trou=.0)
    ztr = surdome(r, zh, H, 1.05)
    with au((1.05, 0, ztr - .06), (0, .16, 0)): trappe(.26, I)
    # la tuyauterie du sommet
    z0 = zh + H - .02; A.tour('piquage', [(.16, z0 - .05, 'v'), (.16, z0 + .02), (.10, z0 + .06, 'v'), (.10, z0 + .16, 'v')], I, n=36, lis=3)
    with au((0, 0, z0 + .18)): bride(.10, piece())
    conduite([(0, 0, z0 + .2), (0, 0, z0 + .75), (-1.2, .5, z0 + .75), (-r - .32, .5 + .42, z0 + .75), (-r - .32, .92, zb + .5), (-r + .1, .8, zb + .5)], .085, I, .28, 24)
    for z in (2.4, 4.6, 6.8, 8.9): A.planche('collier', (.40, .05, .008), s, (-r - .14, .90, z), (0, 0, .0), ar=.002); bague((-r - .32, .92, z), (0, 0, 1), .088, .008, s)
    for t in (.7, 2.4, 3.9, 5.5):      # oreilles de levage
        q = 1.62; A.contour('oreille', [(-.10, 0), (.10, 0), (.07, .16), (.03, .20), (-.03, .20), (-.07, .16)], .018, I, (q * math.cos(t), q * math.sin(t), surdome(r, zh, H, q) - .02), (0, 0, t + PI / 2), .003, [[(.032 * math.cos(a), .135 + .032 * math.sin(a)) for a in np.arange(16) * TAU / 16]])
    # garde-corps du sommet
    k = 28; a = np.arange(k) * TAU / k; g = gris(); R_ = r - .12; zg = zh + .30; anneau('assise', R_, 1, g, zh + .24, 96, 4) if False else cercle('assise', [(R_ - .06, zg - .012, 'v'), (R_ + .06, zg - .012, 'v'), (R_ + .06, zg, 'v'), (R_ - .06, zg, 'v')], g, n=60, lis=1); garde([(R_ * math.cos(x), R_ * math.sin(x), zg) for x in a], g, 1.0, 1.0, True, plinthe=False)
    for i in range(10): t = (i + .5) * TAU / 10; A.planche('gousset', (.30, .012, .05), g, (R_ * math.cos(t), R_ * math.sin(t), zg - .165), (0, PI / 2, t), ar=.002)
    # échelle à crinoline, à droite
    with au((r * math.sin(.95) + .20 * math.sin(.95), -r * math.cos(.95) - .20 * math.cos(.95), 0), (0, 0, .95)): echelle(zg + 1.05, g); pattes(zh, g, d=.26); crinoline(zg + .9, g, 2.5)
    # façade : portillon, instruments, plaque
    with au((0, -r + .03, 2.35), (PI / 2, 0, 0)): trappe(.30, I)
    with au((-.92, -math.sqrt(r * r - .92 ** 2) - .125, 1.75), (0, 0, -.43)): niveau(5.4, .016, .7)
    for x, k_, z in ((.62, dict(nom='pression'), 1.75), (.84, dict(nom='temperature', titre='GARDE', unite='°C', val=4, mx=20, rouge=12), 1.75)): y = -math.sqrt(r * r - x * x); cadran(.075, (x, y - .05, z), x / r)
    A.tube('sonde', [(.62, -r + .10, 1.77), (.62, -r - .0, 1.77)], .012, piece(), 12)
    for x in (.35, -.35):
        with au((x, -math.sqrt(r * r - x * x), 1.62)): purge()
    plaque(.52, .30, [('COUENNEFORT', .20, .24), ('CUVE DE GARDE N° 4', .17, .50), ('1 200 hl · DOUZI AMBRÉE', .14, .76)], (.0, -r - .02, 3.25), nom='plaque_cuve4')
    conduite([(0, 0, zb - .5), (0, 0, .55), (0, -r - .35, .55), (0, -r - .35, .28)], .075, I, .2)
    with au((0, -r - .05, .55), (PI / 2, 0, 0)): vanne_papillon(.075); collier(.075, piece(), .10); collier(.075, piece(), -.10)
@asset('cuve-moyenne', 'cuves', 'cuve inox moyenne à dôme et trappe, sur couronne basse : 6 m')
def _():
    r, zb, zh = 1.25, .45, 5.1; I = inox(rug=.24, sale=.65); s = noirci(); jupe(r, zb, s, 6); fond(r, zb, .28, I, -1, 5); corps(r, zb, zh, 3, I, 21, .005, lon=2); fond(r, zh, .42, I, 1, 6)
    with au((0, 0, zh + .36)): trappe(.24, I)
    for t in (.9, 2.6, 4.4): conduite([(.72 * math.cos(t), .72 * math.sin(t), zh + .2), (.72 * math.cos(t), .72 * math.sin(t), zh + .68)], .04, I, soud=False); bague((.72 * math.cos(t), .72 * math.sin(t), zh + .30), (0, 0, 1), .042, .006, I)
    with au((.72 * math.cos(4.4), .72 * math.sin(4.4), zh + .70)): bride(.04, piece(), nb=4)
    conduite([(.72 * math.cos(.9), .72 * math.sin(.9), zh + .6), (.72 * math.cos(.9), .72 * math.sin(.9), zh + .78), (r + .22, .55, zh + .78), (r + .22, .55, .9), (r - .1, .5, .9)], .04, I, .13)
    for z in (1.6, 3.2, 4.7): A.planche('collier', (.40, .04, .006), s, (r + .02, .55, z), ar=.002); bague((r + .22, .55, z), (0, 0, 1), .043, .006, s)
    with au((-.45, -math.sqrt(r * r - .45 ** 2) - .12, 1.0), (0, 0, -.36)): niveau(3.4, .014, .55)
    cadran(.065, (.35, -math.sqrt(r * r - .35 ** 2) - .05, 1.3), .28, nom='temperature', titre='GARDE', unite='°C', val=4, mx=20, rouge=12)
    with au((.0, -r, .95)): purge()
    for z in (zb + .10, zh - .12): cercle('cerclage', [(r, z - .05), (r + .018, z - .045), (r + .018, z + .045), (r, z + .05)], I, n=60, lis=2)
    plaque(.34, .20, [('CUVE N° 7', .30, .34), ('180 hl', .24, .70)], (0, -r - .012, 2.0), nom='plaque_cuve7')
@asset('cuve-trapue', 'cuves', 'énorme cuve basse en tôle peinte, coulures de rouille, garde-corps sur le toit : 7,4 m de large')
def _():
    r, h = 3.7, 4.7; p = acier((.29, .272, .225), .30, 'tole_beige', .55); g = gris(); w = coulures(5, haut=h, l=3.4, seuil=.12); nv, nl = 4, 14
    for i in range(nv):
        a, b = h * i / nv, h * (i + 1) / nv; f = bosses(.010, 1.6, 40 + i); fz = lambda v, a=a, b=b, f=f: v + (f(v) - v) * np.sin(PI * np.clip((v[:, 2] - a) / (b - a), 0, 1))[:, None] ** .5; o = _ouvrir(A.tour(f'virole{i}', [(r, z) for z in np.linspace(a, b, 5)], p, n=60, lis=4, deforme=fz, alea=float(A.R.random()))); attr(o, 'rouil', lambda q: w(q) * 1.05 + .55 * np.exp(-np.abs(q[:, 2] - b) / .05) + .6 * np.exp(-q[:, 2] / .12)); attr(o, 'coule', lambda q: w(q) + .25)
        if i: o = cercle('couvre-joint', [(r, a - .055), (r + .012, a - .05, 'v'), (r + .012, a + .05, 'v'), (r, a + .055)], p, n=60, lis=1, alea=.5); attr(o, 'rouil', lambda q: np.full(len(q), .45)); boulons(rang(84, r + .012, a), rang(84, 1, 0), .008, rouille_())
    for j in range(nl):      # raidisseurs verticaux
        t = j * TAU / nl; c, s = math.cos(t), math.sin(t); o = profile('raidisseur', (c * (r + .005), s * (r + .005), .0), (c * (r + .005), s * (r + .005), h), p, .045, .09, .008, up=(c, s, 0)); attr(o, 'rouil', lambda q: np.clip((q[:, 2] - h + 1.8) / 1.8, 0, 1) * .8 + .5 * np.exp(-q[:, 2] / .2))
    o = cercle('corniere', [(r - .02, h - .10, 'v'), (r + .012, h - .10, 'v'), (r + .012, h - .012, 'v'), (r + .11, h - .012, 'v'), (r + .11, h, 'v'), (r - .02, h, 'v')], p, n=60, lis=1); attr(o, 'rouil', lambda q: np.full(len(q), .75))
    o = A.tour('toit', [(r + .10, h + .002, 'v'), (r + .10, h + .012, 'v'), (2.2, h + .19), (.9, h + .33), (.30, h + .38, 'v')], p, n=60, lis=6, deforme=bosses(.012, 1.4, 51)); _ouvrir(o); attr(o, 'rouil', lambda q: .02 + .25 * A._bruit(q, 1.7, 3) + .6 * (np.hypot(q[:, 0], q[:, 1]) > r - .12)); attr(o, 'coule', lambda q: .45 + .3 * A._bruit(q, 1.1, 4))
    boulons(rang(72, r + .06, h + .010), [(0, 0, 1)] * 72, .010, rouille_())
    with au((0, 0, h + .30)): trappe(.34, p, col=noirci())
    k = 32; a = np.arange(k) * TAU / k; zg = h + .02; garde([((r - .06) * math.cos(x), (r - .06) * math.sin(x), zg + .012) for x in a], g, 1.05, 1.1, True, plinthe=False)
    for t, q in ((.6, .11), (2.2, .16), (3.6, .09), (5.0, .13)):
        x, y = 2.3 * math.cos(t), 2.3 * math.sin(t); A.tour('piquage', [(q, h + .1, 'v'), (q, h + .42, 'v')], p, (x, y, 0), n=30, lis=2)
        with au((x, y, h + .44)): bride(q, rouille_() if q > .12 else piece())
        A.tour('bouchon', [(0, h + .52), (q * .9, h + .50), (q * 1.1, h + .46, 'v')][::-1], p, (x, y, 0), n=30, lis=2)
    with au(((r + .25) * math.sin(.8), -(r + .25) * math.cos(.8), 0), (0, 0, .8)): echelle(zg + 1.1, g); pattes(h, g, d=.24); crinoline(zg + .95, g, 2.4)
    with au((-.9, -math.sqrt(r * r - .81) + .02, 1.0), (PI / 2, 0, 0)):
        with au((0, 0, 0)): trappe(.34, p, col=noirci())
    with au((.55, -r, .75), (PI / 2, 0, 0)): A.tour('sortie', [(.11, -.1, 'v'), (.11, .22, 'v')], p, n=32, lis=2); bride(.11, piece(), .24)
    conduite([(.55, -r - .26, .75), (.55, -r - .62, .75), (.55, -r - .62, .02)], .11, acier((.29, .272, .225), .30, 'tole_beige', .55), .24)
    with au((.55, -r - .40, .75), (PI / 2, 0, 0)): pass
    A.tour('socle', [(r + .28, 0, 'v'), (r + .28, .10, 'v'), (r + .24, .12, 'v'), (r - .1, .12, 'v')], beton_petit(), n=60, lis=2)
def beton_petit(): return Q.matiere('beton_petit', (.34, .325, .29), (.20, .19, .165), .88, 'pierre', 60, .0014)
@asset('cuve-fermentation', 'cuves', 'cuve de fermentation à fond conique sur quatre pieds, robinetterie de laiterie : 4,6 m')
def _():
    r, zc, zh = .95, 1.75, 3.75; I = inox(rug=.20, sale=.35, c=(.64, .64, .63)); o = A.tour('cone', [(.075, .62, 'v'), (.09, .66), (r - .10, zc - .16), (r, zc)], I, n=60, lis=8); _ouvrir(o); anneau('soudure', r + .001, .005, I, zc, 144, 6); corps(r, zc, zh, 2, I, 60, .003, lon=1); fond(r, zh, .30, I, 1, 61, .002)
    for t in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4):
        c, s = math.cos(t), math.sin(t); A.tube('pied', [(c * (r - .02), s * (r - .02), zc + .28), (c * (r + .01), s * (r + .01), zc - .2), (c * (r + .03), s * (r + .03), .09)], .048, I, 20); A.contour('gousset', [(0, 0), (.0, .42), (.10, .36), (.10, .06)], .012, I, (c * (r - .06), s * (r - .06), zc - .16), (0, 0, t), .002); A.tour('patin', [(0, 0, 'v'), (.075, 0), (.080, .02), (.030, .045), (.026, .10, 'v')], I, (c * (r + .03), s * (r + .03), 0), n=28, lis=3)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): t = [PI / 4 + i * PI / 2 for i in (a, b)]; A.tube('entretoise', [((r + .025) * math.cos(x), (r + .025) * math.sin(x), .55) for x in t], .022, I, 14)
    with au((0, 0, .58)): collier(.075, piece()); 
    with au((0, 0, .52)): vanne_papillon(.075)
    conduite([(0, 0, .46), (0, 0, .30), (0, -.75, .30)], .075, I, .14); 
    with au((0, -.76, .30), (PI / 2, 0, 0)): collier(.075, piece()); A.tour('bouchon', [(.08, .012, 'v'), (.08, .022), (0, .03)], I, n=28, lis=2)
    with au((0, -r + .02, 2.75), (PI / 2, 0, 0)): trappe(.20, I)
    with au((.40, -math.sqrt(r * r - .16) - .11, 1.95), (0, 0, .43)): niveau(1.65, .012, .7)
    cadran(.06, (-.36, -math.sqrt(r * r - .36 ** 2) - .03, 2.1), -.39, nom='temperature2', titre='LEVURE', unite='°C', val=19, mx=40, rouge=30)
    with au((-.36, -math.sqrt(r * r - .36 ** 2), 1.95), (0, 0, -.39)): purge(.026)
    conduite([(0, 0, zh + .28), (0, 0, zh + .55), (r + .16, .0, zh + .55), (r + .16, 0, .75)], .035, I, .12)
    with au((0, 0, zh + .34)): collier(.035, piece())
    for z in (1.9, 3.3): A.planche('collier', (.20, .03, .006), I, (r + .06, 0, z), ar=.002); bague((r + .16, 0, z), (0, 0, 1), .037, .005, I)
    with au((r + .16, 0, .75)): bride(.035, piece(), nb=4)
    A.tour('soupape', [(0, .16), (.05, .15), (.055, .06), (.03, .04), (.028, 0, 'v')][::-1], piece(), (.45, .2, surdome(r, zh, .3, .5) + .0), n=28, lis=4)
    plaque(.26, .15, [('FERMENTATION 2', .24, .34), ('45 hl', .22, .70)], (0, -r - .008, 3.32), nom='plaque_ferm')
@asset('cuve-a-chapeau', 'cuves', 'cuve inox à toit conique et chapeau de ventilation : 5,6 m')
def _():
    r, zb, zh = 1.08, .30, 4.55; I = inox(rug=.30, sale=.8, tache=.25); s = noirci(); A.tour('socle', [(r + .12, 0, 'v'), (r + .12, .12, 'v'), (r + .09, .15, 'v'), (r - .1, .15, 'v')], beton_petit(), n=60, lis=2); _ouvrir(A.tour('jupe', [(r, .13, 'v'), (r, zb)], I, n=60, lis=2)); corps(r, zb, zh, 3, I, 31, .006, lon=2); o = _ouvrir(A.tour('cone', [(r, zh), (r + .02, zh + .015), (r - .05, zh + .06), (.215, zh + .46, 'v')], I, n=60, lis=6, deforme=bosses(.004, 3, 4))); attr(o, 'rouil', lambda q: .30 + .3 * A._bruit(q, 3, 2)); attr(o, 'coule', lambda q: np.full(len(q), .5))
    A.tour('cheminee', [(.22, zh + .42, 'v'), (.22, zh + .72, 'v')], I, n=40, lis=2)
    for t in (.4, 2.5, 4.6): A.planche('tige', (.20, .03, .006), I, (.21 * math.cos(t), .21 * math.sin(t), zh + .78), (0, PI / 2, t), ar=.001)
    o = A.tour('chapeau', [(.36, zh + .82, 'v'), (.36, zh + .835, 'v'), (.02, zh + 1.0), (0, zh + 1.0)], I, n=48, lis=4); attr(o, 'rouil', lambda q: np.full(len(q), .35))
    anneau('jonc', .36, .008, I, zh + .826, 80)
    for i in range(3):      # nervures du cône
        t = i * TAU / 3 + .3; A.tube('nervure', [((r - .06) * math.cos(t), (r - .06) * math.sin(t), zh + .08), (.26 * math.cos(t), .26 * math.sin(t), zh + .47)], .014, I, 8)
    with au((-.55, -.35, surdome(r, zh, .3, .66) - .03), (.33, -.40, 0)): trappe(.18, I)
    for z in (1.6, 3.1, zh - .1): cercle('cerclage', [(r, z - .035), (r + .014, z - .03), (r + .014, z + .03), (r, z + .035)], I, n=60, lis=2)
    conduite([(.6, .62, zh + .15), (.6, .62, zh + .62), (.6, 1.30, zh + .62), (.6, 1.30, .5)], .055, I, .16)
    with au((.0, -r + .02, 1.05), (PI / 2, 0, 0)): trappe(.21, I)
    with au((.5, -math.sqrt(r * r - .25), .55), (0, 0, .48)): purge()
    cadran(.06, (-.5, -math.sqrt(r * r - .25) - .04, 1.35), -.48)
    A.tube('sonde', [(-.5, -.90, 1.36), (-.5, -1.02, 1.36)], .011, piece(), 12); plaque(.30, .17, [('CUVE N° 2', .30, .36), ('135 hl', .22, .72)], (0, -r - .010, 2.35), nom='plaque_cuve2')
@asset('chaudiere-cuivre', 'cuves', 'chaudière de brassage en cuivre à col de cygne, porte vitrée, socle de carreaux : 5,4 m')
def _():
    C = cuivre(); la = laiton_(); r = 1.45; pr = [(r, 1.0, 'v'), (r + .03, 1.12), (r + .05, 1.40), (r - .04, 1.80), (r - .36, 2.24), (.72, 2.62), (.42, 2.92), (.30, 3.25), (.265, 3.7), (.25, 4.3)]; f = bosses(.004, 4, 8); o = _ouvrir(A.tour('dome', pr, C, n=60, lis=8, deforme=f)); attr(o, 'coule', lambda p: np.clip(1 - (p[:, 2] - 1.0) / .25, 0, 1) * .8)
    conduite([(0, 0, 4.28), (0, 0, 4.95), (.95, .75, 4.95), (1.35, 1.08, 4.55), (1.35, 1.08, 3.9)], .25, C, .42, 32); [bague(p, d, .252, .016, la) for p, d in (((0, 0, 4.3), (0, 0, 1)), ((0, 0, 3.25), (0, 0, 1)))]
    cercle('cerclage', [(r + .035, 1.0, 'v'), (r + .10, 1.0, 'v'), (r + .10, 1.055), (r + .035, 1.06, 'v')], la, n=60, lis=2); boulons(rang(40, r + .075, 1.056), [(0, 0, 1)] * 40, .011, la); anneau('jonc', r - .02, .014, la, 1.845, 144)
    R2 = np.arange(56) * TAU / 56; prr = lambda z: np.interp(z, [p[1] for p in pr], [p[0] for p in pr]); semer('rivets', rond([(1.25, -.1), (1.2, .18), (.85, .62), (.0001, .85)], 12), [((prr(2.62) * 1.0 * math.cos(t), prr(2.62) * math.sin(t), 2.62), base((math.cos(t), math.sin(t), .75)) * .011) for t in R2[::2]], C, 60)
    # socle carrelé
    n, m = 44, 6; h = 1.0 / m; ca = Q.matiere('carreau_vert', (.030, .135, .080), (.018, .085, .052), .16, 'lisse', 30, .0002, var=.08); cr = Q.matiere('carreau_creme', (.62, .54, .38), (.50, .42, .28), .18, 'lisse', 30, .0002, var=.08); jo = Q.matiere('joint_ciment', (.26, .24, .21), (.14, .125, .105), .92, 'pierre', 120, .001); R0 = r + .06; A.tour('chape', [(R0 - .014, 0, 'v'), (R0 - .014, .99, 'v'), (r - .1, .99, 'v')], jo, n=60, lis=1); V, D, W = {}, {}, {}
    for i in range(m):
        for j in range(n): t = (j + (i % 2) * .0) * TAU / n; k = 'creme' if i in (0, m - 1) or (i + j) % 7 == 3 and i in (2, 3) else 'vert'; V.setdefault(k, []).append((R0 * math.cos(t), R0 * math.sin(t), (i + .5) * h)); D.setdefault(k, []).append((h - .008, TAU * R0 / n - .008, .012)); W.setdefault(k, []).append(np.stack([[0, 0, 1], np.cross([math.cos(t), math.sin(t), 0], [0, 0, 1]), [math.cos(t), math.sin(t), 0]], 1))
    for k in V: B.doux('carreaux', np.array(V[k]), np.array(D[k]), ca if k == 'vert' else cr, np.array(W[k]), .003, .0004, 3, 3, False)
    # porte de cuivre, ouverte sur le moût ? fermée, avec son hublot
    a = math.atan2(.86, 1); zc = 2.04; rc = prr(zc)
    with au((0, -rc - .005, zc), (PI / 2 - .78, 0, 0)):
        cercle('col', [(.33, -.16, 'v'), (.33, .05), (.36, .06, 'v'), (.36, .085, 'v'), (.30, .085, 'v')], la, n=48, lis=2); A.tour('porte', [(.355, .088, 'v'), (.35, .115), (.24, .150), (.18, .155, 'v')], C, n=48, lis=4); cercle('cadre', [(.185, .150, 'v'), (.19, .175), (.15, .178), (.145, .150, 'v')], la, n=48, lis=3); A.tour('hublot', [(.15, .158, 'v'), (.08, .170), (0, .173)], A.verre(), n=40, lis=3); A.tour('mout', [(.152, .10, 'v'), (.14, .112), (0, .118)], Q.matiere('mout', (.36, .14, .025), (.55, .36, .15), .25, 'croute', 90, .0009), n=40, lis=3)
        for s in (-1, 1): A.planche('penture', (.13, .05, .012), la, (s * .06, .36, .10), ar=.003)
        A.tube('gond', [(-.12, .385, .09), (.12, .385, .09)], .015, la, 14); A.tube('poignee', cintre([(-.075, -.27, .13), (-.075, -.27, .20), (.075, -.27, .20), (.075, -.27, .13)], .03)[0], .012, la, 12); boulons([(.168 * math.cos(t), .168 * math.sin(t), .176) for t in np.arange(10) * TAU / 10], [(0, 0, 1)] * 10, .006, la)
    with au((.80, -math.sqrt((r + .04) ** 2 - .64) - .05, 1.28), (0, 0, .57)): cadran(.075, nom='brassin', titre='BRASSIN', unite='°C', val=64, mx=100, rouge=78)
    A.tube('sonde', [(.80, -1.17, 1.30), (.80, -1.28, 1.30)], .013, la, 12)
    conduite([(-1.05, -.95, 1.45), (-1.32, -1.20, 1.45), (-1.32, -1.20, .62), (-1.32, -1.20, .02)], .045, la, .11)
    with au((-1.32, -1.20, .70)): bride(.045, la, nb=6); 
    with au((-1.32, -1.36, .95), (PI / 2, 0, 0)): volant(.10, rouge(), moyeu=la)
    A.sphere('corps-robinet', (.075, .075, .085), la, (-1.32, -1.20, .95), n=24); A.tube('tige', [(-1.32, -1.20, .95), (-1.32, -1.36, .95)], .014, la, 12)
    plaque(.40, .20, [('CHAUDIÈRE N° 1', .27, .33), ('COUENNEFORT', .24, .69)], (0, -R0 - .012, .60), nom='plaque_cuivre', fond=(176, 128, 58), encre=(36, 18, 8))
@asset('cuve-couchee', 'cuves', 'cuve de garde couchée sur ses berceaux, porte ronde : 4,8 m de long')
def _():
    r, l = .95, 3.9; I = inox(rug=.24, sale=.45); s = noirci()
    with au((-l / 2, 0, 1.45), (0, PI / 2, 0)): corps(r, 0, l, 3, I, 70, .004, lon=1); fond(r, l, .30, I, 1, 71); fond(r, 0, .30, I, -1, 72)
    with au((-l / 2 - .22, 0, 1.35), (0, -PI / 2, 0)): trappe(.28, I)
    for x in (-1.25, 1.25):
        t = np.linspace(-2.3, -PI + 2.3, 24); y, z = (r + .012) * np.cos(t), 1.45 + (r + .012) * np.sin(t); q = [(a, b) for a, b in zip(y, z)] + [(.80, .30), (-.80, .30)]; q = q if y[0] < y[-1] else q; A.contour('berceau', q, .05, s, (x, 0, 0), (0, 0, PI / 2), .004); A.planche('semelle', (1.9, .26, .03), s, (x, 0, .285), (0, 0, PI / 2), ar=.004)
        for y_ in (-.70, .70): profile('pied', (x, y_, .02), (x, y_, .27), s, .16, .14, .01, up=(1, 0, 0)); A.planche('platine', (.26, .26, .018), s, (x, y_, .010), ar=.003); boulons([(x + a, y_ + b, .02) for a in (-.1, .1) for b in (-.1, .1)], [(0, 0, 1)] * 4, .010)
        for z in (.75,): A.contour('raidisseur', [(-.06, 0), (.06, 0), (.06, .35), (-.06, .35)], .008, s, (x, -.45, .30), (0, 0, 0), .001); A.contour('raidisseur', [(-.06, 0), (.06, 0), (.06, .35), (-.06, .35)], .008, s, (x, .45, .30), (0, 0, 0), .001)
        bande = np.linspace(-.72, PI + .72, 60); A.tube('sangle', np.stack([np.full(60, x), (r + .006) * np.cos(bande), 1.45 + (r + .006) * np.sin(bande)], 1), 1, s, section=[(-.004, -.035), (.004, -.035), (.004, .035), (-.004, .035)])
    A.tour('piquage', [(.06, 0, 'v'), (.06, .16, 'v')], I, (.6, 0, 1.45 + r - .02), n=30, lis=2)
    with au((.6, 0, 1.45 + r + .16)): bride(.06, piece(), nb=6)
    with au((-.5, 0, 1.45 + r - .02)): A.tour('soupape', [(.04, 0, 'v'), (.04, .10), (.06, .12), (.06, .24), (.02, .28), (0, .28)], piece(), n=28, lis=3)
    conduite([(.6, 0, 1.45 + r + .18), (.6, 0, 1.45 + r + .42), (.6, r + .25, 1.45 + r + .42), (.6, r + .25, .4)], .06, I, .17)
    with au((-l / 2 - .24, .50, .92), (0, 0, -PI / 2)): cadran(.055, nom='pression')
    with au((-l / 2 - .19, 0, .72), (0, 0, -PI / 2)): purge(.032)
    with au((-l / 2 - .30, -.52, 1.0), (0, 0, -PI / 2)): niveau(1.0, .011, .6)
    plaque(.42, .20, [('GARDE N° 11', .30, .34), ('110 hl', .24, .70)], (0, -r - .008, 1.45), nom='plaque_garde11')
@asset('foudre-debout', 'cuves', 'grande cuve de bois cerclée, bière en pleine fermentation sous sa mousse : 2,6 m')
def _():
    r, h, n = 1.25, 2.1, 44; b = Q.bois('chene', cire=.12, usure=1.0); z = lambda u: .30 + u * h; ray = lambda u: r * (1.04 - .10 * u); k = TAU / n; f_ = Q.metal('fer', rouille=.55); esc = A.R
    for i in range(n):
        t = i * k; hh = h + esc.uniform(-.006, .012); L_ = 2 * r * 1.04 * math.sin(k / 2) - .0022
        def cb(p, t=t): u = np.clip(p[:, 0] / h + .5, -.01, 1.02); q = ray(u); w = -p[:, 1] * q / (r * 1.04); c, s = np.cos(t), np.sin(t); y = q - .022 + p[:, 2]; return np.stack([c * y - s * w, s * y + c * w, z(u)], 1)
        A.planche(f'douelle{i}', (hh, L_, .044), b, ar=.0035, jeu=.0008, courbe=cb, coupes=14)
    for u, e in ((.05, .06), (.20, .055), (.42, .05), (.66, .05), (.90, .055)):
        q = ray(u) + .003; dz = e / 2; m = .10 * r * e / h; cercle('cercle', [(q - .004 + m / 2, z(u) - dz, 'v'), (q + .005 + m / 2, z(u) - dz, 'v'), (q + .005 - m / 2, z(u) + dz, 'v'), (q - .004 - m / 2, z(u) + dz, 'v')], f_, n=60, lis=1); t = -PI / 2 + .5 + u; boulons([((q + .006) * math.cos(t + d), (q + .006) * math.sin(t + d), z(u) + w) for d in (-.02, .02) for w in (-dz / 2, dz / 2)], [(math.cos(t), math.sin(t), 0)] * 4, .009, f_)
    g = 110; a = np.arange(260) * TAU / 260; Rm = ray(.88) - .05; rr = np.linspace(0, 1, g); P = [(q * Rm * math.cos(t), q * Rm * math.sin(t)) for q in rr[1:] for t in a]; P = np.array([(0, 0)] + P); X = np.c_[P, 0 * P[:, 0]]; v = np.abs(A._bruit(X, 5, 1)) * .05 + np.abs(A._bruit(X, 13, 2)) * .028 + np.abs(A._bruit(X, 40, 3)) * .010; bo = np.clip((1 - np.hypot(*P.T) / Rm) * 9, 0, 1); v = v + np.abs(A._bruit(X, 110, 4)) * .0045; X[:, 2] = z(.885) + v * bo + .035 * bo; R = A.R; S_ = X[R.integers(400, len(X) - 1500, 900)]; semer('bulles', rond([(1, -.3), (.95, .32), (.6, .8), (.0001, 1)], 10), [(q - [0, 0, .001], np.diag([1, 1, .6]) * R.uniform(.004, .013) * R.uniform(.5, 1)) for q in S_], Q.matiere('bulle_mousse', (.86, .78, .60), (.80, .70, .50), .30, 'lisse', 40, .0001, creux=.2), 80); f = [(0, 1 + j, 1 + (j + 1) % 260) for j in range(260)] + [(1 + i * 260 + j, 1 + (i + 1) * 260 + j, 1 + (i + 1) * 260 + (j + 1) % 260, 1 + i * 260 + (j + 1) % 260) for i in range(g - 2) for j in range(260)]
    A.maille('mousse', X, f, Q.matiere('krausen', (.83, .74, .55), (.52, .34, .15), .62, 'croute', 34, .0016, creux=.9), angle=80); A.tour('fond', [(0, z(.05), 'v'), (ray(.05) - .04, z(.05), 'v'), (ray(.05) - .04, z(.05) + .04, 'v'), (0, z(.05) + .04, 'v')], b, n=40, lis=1)
    for x in (-.62, 0, .62): A.planche('chantier', (2.3, .20, .22), Q.bois('fonce', cire=.1), (x, 0, .20), (0, 0, PI / 2), ar=.012, jeu=.004)
    for y in (-.75, .75): A.planche('traverse', (2.2, .18, .09), Q.bois('fonce', cire=.1), (0, y, .045), ar=.010, jeu=.003)
    q = ray(.12); la = laiton_(); cercle('bague', [(.075, 0, 'v'), (.075, .02), (.045, .03), (.03, .03, 'v')], la, (0, -q, z(.12)), (PI / 2, 0, 0), 32, 3); A.tube('robinet', [(0, -q, z(.12)), (0, -q - .20, z(.12)), (0, -q - .245, z(.12) - .015), (0, -q - .26, z(.12) - .10)], [.028, .026, .025, .021], la, 18); A.tour('clef', [(.020, 0, 'v'), (.024, .05), (.014, .07), (.014, .10)], la, (0, -q - .14, z(.12) + .01), n=24, lis=3); A.planche('poignee', (.13, .022, .018), la, (0, -q - .14, z(.12) + .115), ar=.008)
    A.tube('sonde', [(.55, -.6, z(1) + .22), (.42, -.45, z(.7))], .009, piece(), 10); A.tour('bouton', [(0, .05), (.02, .04), (.02, 0), (.009, -.01, 'v')][::-1], la, (.555, -.606, z(1) + .23), n=18, lis=3)
@asset('citerne-sur-pieds', 'cuves', 'réservoir d\'eau rouillé sur pylône de cornières, pour les toits : 6,2 m')
def _():
    r, zb, zh = 1.15, 3.2, 5.3; p = acier((.115, .185, .195), .95, 'tole_bleue', .52); s = noirci(); w = coulures(9, haut=zh, l=2.4, seuil=.05)
    for i, (a, b) in enumerate(((zb, (zb + zh) / 2), ((zb + zh) / 2, zh))): o = _ouvrir(A.tour('virole', [(r, z) for z in np.linspace(a, b, 5)], p, n=60, lis=4, deforme=bosses(.008, 2.2, i), alea=float(A.R.random()))); attr(o, 'rouil', lambda q, b=b, a=a: w(q) * .95 + .5 * np.exp(-np.abs(q[:, 2] - b) / .05) + .45 * np.exp(-np.abs(q[:, 2] - a) / .07)); attr(o, 'coule', w)
    for z in (zb, (zb + zh) / 2, zh): o = cercle('bandeau', [(r, z - .045, 'v'), (r + .012, z - .045, 'v'), (r + .012, z + .045, 'v'), (r, z + .045, 'v')], p, n=60, lis=1); attr(o, 'rouil', lambda q: np.full(len(q), .6)); t = np.arange(48) * TAU / 48; semer('rivets', rond([(1.2, -.1), (1.15, .2), (.8, .62), (.0001, .82)], 10), [((((r + .012) * math.cos(x), (r + .012) * math.sin(x), z + y)), base((math.cos(x), math.sin(x), 0)) * .010) for x in t for y in (-.024, .024)], p, 60)
    fond(r, zb, .28, p, -1, 3); o = _ouvrir(A.tour('toit', [(r + .06, zh + .01, 'v'), (r + .06, zh + .022, 'v'), (.6, zh + .26), (.02, zh + .44)], p, n=60, lis=5, deforme=bosses(.006, 2.5, 6))); attr(o, 'rouil', lambda q: .45 + .35 * A._bruit(q, 2.5, 8)); A.tour('fleuron', [(.05, zh + .42, 'v'), (.05, zh + .50), (.02, zh + .54), (.045, zh + .60), (0, zh + .66)], p, n=24, lis=4)
    c = .80; C = [(-c, -c), (c, -c), (c, c), (-c, c)]; e = 1.12
    for x, y in C: profile('montant', (x * e, y * e, .02), (x, y, zb - .02), s, .09, .09, .009, up=(-np.sign(x), 0, 0) if x * y > 0 else (0, -np.sign(y), 0), type_='L'); A.planche('platine', (.30, .30, .018), s, (x * e, y * e, .010), ar=.003); boulons([(x * e + a, y * e + b, .02) for a in (-.11, .11) for b in (-.11, .11)], [(0, 0, 1)] * 4, .011, rouille_())
    for i in range(4):
        a, b = np.array(C[i]), np.array(C[(i + 1) % 4]); q = lambda P, z: (*(P * (e + (1 - e) * z / zb)), z); d = (b - a) / np.linalg.norm(b - a); n_ = np.array([d[1], -d[0], 0])
        for z in (1.1, 2.15, zb - .06): profile('entretoise', q(a, z), q(b, z), s, .07, .06, .007, type_='L', up=(0, 0, 1))
        for z0, z1 in ((.12, 1.08), (1.14, 2.12), (2.2, zb - .1)): A.tube('croix', [np.array(q(a, z0)) + n_ * .01, np.array(q(b, z1)) + n_ * .01], .011, s, 10); A.tube('croix', [np.array(q(b, z0)) + n_ * .034, np.array(q(a, z1)) + n_ * .034], .011, s, 10)
    profile('poutre', (-1.0, 0, zb - .20), (1.0, 0, zb - .20), s, .14, .08, .008) ; profile('poutre', (-1.0, -.7, zb - .05), (1.0, -.7, zb - .05), s, .10, .06, .007); profile('poutre', (-1.0, .7, zb - .05), (1.0, .7, zb - .05), s, .10, .06, .007)
    conduite([(0, 0, zb - .2), (0, 0, .35), (0, -1.15, .35)], .055, acier((.23, .10, .05), 1.0, 'conduite_rouillee'), .16)
    with au((0, 0, 1.6)): bride(.055, rouille_(), nb=6)
    with au((0, -.62, .35), (PI / 2, 0, 0)): bride(.055, rouille_(), nb=6)
    with au((r + .20, 0, 0), (0, 0, PI / 2)): echelle(zh + .25, s, .36); pattes(zh, s, .36, .22, 2.0) if False else [A.planche('patte', (.22, .04, .008), s, (x, .11, z), (0, 0, PI / 2), ar=.002) for z in (3.5, 4.9) for x in (-.18, .18)]
def cone_houblon():      # une pomme de houblon : cinq étages de bractées qui se recouvrent
    V, F = [], []
    for i, (z, r, h) in enumerate(((.02, .30, .52), (.24, .44, .52), (.48, .47, .50), (.72, .38, .46), (.94, .22, .40))):
        for j in range(5):
            t = (j + i * .5) * TAU / 5; c, s = math.cos(t), math.sin(t); k = len(V); q = lambda a, u, w: (c * a - s * u, s * a + c * u, w); l = r * .78; V += [q(r * .55, -l * .7, z), q(r * .55, l * .7, z), q(r * 1.12, -l * .85, z + h * .45), q(r * 1.28, 0, z + h * .40), q(r * 1.12, l * .85, z + h * .45), q(r * .80, 0, z + h)]; F += [(k, k + 3, k + 2), (k, k + 1, k + 3), (k + 1, k + 4, k + 3), (k + 2, k + 3, k + 5), (k + 3, k + 4, k + 5)]
    return np.array(V), F
@asset('tremie-houblon', 'cuves', 'trémie à houblon en tôle nervurée sur quatre pieds, trappe à glissière : 4,2 m')
def _():
    g = galva(.7); s = noirci(); a, zb, zh = .95, 1.75, 3.55; V = lambda e, z: [(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z)]
    def pan(e0, z0, e1, z1, nom, k=20):      # quatre pans de tôle, ondes horizontales légères
        for i in range(4):
            P0, P1 = np.array(V(e0, z0)), np.array(V(e1, z1)); A0, B0, A1, B1 = P0[i], P0[(i + 1) % 4], P1[i], P1[(i + 1) % 4]; u = np.linspace(0, 1, 25)[None, :, None]; w = np.linspace(0, 1, k + 1)[:, None, None]; P = (A0 * (1 - u) + B0 * u) * (1 - w) + (A1 * (1 - u) + B1 * u) * w; d = (B0 - A0) / np.linalg.norm(B0 - A0); n = np.array([d[1], -d[0], 0]); b = np.sin(PI * u[..., 0]) * np.sin(PI * w[..., 0]) * A._bruit(P.reshape(-1, 3), 3, i + 5).reshape(k + 1, 25) * .012; P = P + n * b[..., None]; m = 25; q = np.concatenate([P.reshape(-1, 3), (P - n * .003).reshape(-1, 3)]); f = [(j * m + l, j * m + l + 1, (j + 1) * m + l + 1, (j + 1) * m + l) for j in range(k) for l in range(24)]; N_ = m * (k + 1); f += [tuple(t + N_ for t in x[::-1]) for x in f]; bo = list(range(m)) + [j * m + 24 for j in range(1, k + 1)] + [k * m + j for j in range(23, -1, -1)] + [j * m for j in range(k - 1, 0, -1)]; f += [(bo[j], bo[j - 1], bo[j - 1] + N_, bo[j] + N_) for j in range(len(bo))]; o = A.maille(nom, q, f, g, repere=q[:, [2, 0, 1]] + [i * .7, 0, 0]); attr(o, 'coule', lambda p: .35 + .3 * (p[:, 2] - zb)); attr(o, 'rouil', lambda p: .7 * np.exp(-np.abs(p[:, 2] - z0) / .06) + .5 * np.exp(-np.abs(p[:, 2] - z1) / .05))
    pan(a, zb, a, zh, 'pan'); pan(.20, .98, a, zb, 'trémie')
    for z in (zb, zb + .6, zb + 1.2, zh):
        for i in range(4): P = np.array(V(a, z)); k = 1 + .020 / a * np.array([1, 1, 0]); profile('ceinture', P[i] * k, P[(i + 1) % 4] * k, s, .07, .008, .008)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): profile('pied', (x * (a + .005), y * (a + .005), .02), (x * (a + .005), y * (a + .005), zh + .02), s, .09, .09, .009, up=(-x, 0, 0) if x * y < 0 else (0, -y, 0), type_='L'); A.planche('platine', (.22, .22, .015), s, (x * a, y * a, .008), ar=.002); boulons([(x * a + u, y * a + v, .015) for u in (-.08, .08) for v in (-.08, .08)], [(0, 0, 1)] * 4, .009)
    A.planche('glissiere', (.62, .46, .008), piece(), (.08, 0, .972), ar=.002); A.tube('poignee', cintre([(.36, -.08, .975), (.47, -.08, .975), (.47, .08, .975), (.36, .08, .975)], .03)[0], .010, rouge(), 12); 
    for y in (-.235, .235): profile('rail', (-.30, y, .972), (.36, y, .972), s, .04, .025, .004, type_='U', up=(0, 0, 1))
    A.tour('goulotte', [(.20, .96, 'v'), (.20, .90), (.15, .74), (.15, .60, 'v')][::-1], g, n=40, lis=4); A.tour('sac-lien', [(.158, .66), (.165, .67), (.158, .68)], noir(), n=40, lis=3)
    # le houblon : un tas de cônes verts au-dessus du bord
    vh = Q.matiere('houblon', (.215, .275, .062), (.105, .145, .026), .75, 'plante', 200, .0007); R = A.R; C = cone_houblon(); M = []
    A.maille('tas', *(lambda q: (np.array([(x, y, zh - .10 + .30 * max(0, 1 - (x * x + y * y) / 1.0)) for x in q for y in q]), [(i * 15 + j, (i + 1) * 15 + j, (i + 1) * 15 + j + 1, i * 15 + j + 1) for i in range(14) for j in range(14)]))(np.linspace(-a + .01, a - .01, 15)), vh, angle=80)
    for x, y in R.uniform(-a + .04, a - .04, (1900, 2)): z = zh - .10 + .30 * max(0, 1 - (x * x + y * y)); M.append(((x, y, z + R.uniform(-.005, .02)), base(R.normal(0, 1, 3) + [0, 0, .4]) * R.uniform(.026, .040)))
    semer('cones', C, M, vh, 24); plaque(.52, .22, [('HOUBLON', .48, .52)], (0, -a - .020, 2.65), nom='plaque_houblon', fond=(38, 74, 48), encre=(226, 216, 186))

# ---------------------------------------------------------------- les tuyaux à emboîter
FAMILLES = {'calorifuge': (.25, .62), 'inox': (.085, .30), 'laiton': (.055, .20), 'rouille': (.13, .42)}      # rayon, rayon de courbure
def _alu(): return inox(c=(.58, .59, .59), rug=.34, sale=.75)
def _rou(): return acier((.165, .158, .138), .62, 'conduite_peinte', .5)
def _bagues_calo(p, d, r):      # le recouvrement de deux coquilles d'isolant, avec sa rangée de vis
    I = _alu(); bague(p, d, r + .002, .006, I, .7); n = 14; q = base(d); a = np.arange(n) * TAU / n; e = np.outer(np.cos(a), q[:, 0]) + np.outer(np.sin(a), q[:, 1]); boulons(np.asarray(p) + e * (r + .001) + np.asarray(d, float) * .028, e, .0042)
def _fuseau(P, r, mat, n=40, k=1): return A.tube('coquille', P, r, mat, n)
def droit(f, l):
    r, _ = FAMILLES[f]; x = np.linspace(0, l, max(3, int(l / .16) + 1)); g = int(A.R.integers(999)); w = lambda q: .0
    if f == 'calorifuge':
        k = max(1, round(l / 1.0)); I = _alu()
        for i in range(k):
            a, b = l * i / k, l * (i + 1) / k; q = np.linspace(a, b, 9); P = np.stack([q, 0 * q, 0 * q], 1); o = A.tube('coquille', P, r * (1 + .006 * A._bruit(P, 5, g + i) * np.sin(PI * (q - a) / (b - a))), I, 64, bouts=False); attr(o, 'coule', lambda p: .5 - p[:, 2] / r * .5); A.tube('agrafe', [(a + .03, .03, -r - .003), (b - .03, .03, -r - .003)], 1, I, section=[(-.004, -.016), (.004, -.016), (.004, .016), (-.004, .016)]); _bagues_calo((a, 0, 0), (1, 0, 0), r)
        for a in np.arange(.5, l, 1.0):
            with au((a, 0, 0), (0, PI / 2, 0)): cercle('feuillard', [(r + .002, -.011, 'v'), (r + .005, -.011, 'v'), (r + .005, .011, 'v'), (r + .002, .011, 'v')], piece(), n=60, lis=1)
            A.planche('boucle', (.04, .03, .008), piece(), (a, 0, r + .009), ar=.002)
        for s in (0, l): _lisiere(s, r, I)
    elif f == 'inox':
        I = inox(sale=.45); o = A.tube('tube', np.stack([x, 0 * x, 0 * x], 1), r, I, 48, bouts=False); attr(o, 'coule', lambda p: .4 - p[:, 2] / r * .4); _creux(l, r, I)
        for s in np.arange(2.0, l - .1, 2.0): bague((s, 0, 0), (1, 0, 0), r, .004, I)
        with au((0, 0, 0), (0, PI / 2, 0)): collier(r, piece())
    elif f == 'laiton':
        la = laiton_(); A.tube('tube', np.stack([x, .0015 * A._bruit(np.stack([x, 0 * x, 0 * x], 1), 4, g), 0 * x], 1), r, la, 40, bouts=False); _creux(l, r, la)
        with au((0, 0, 0), (0, PI / 2, 0)): cercle('raccord', RACC(r), la, n=8, lis=1)
        for s in np.arange(1.0, l - .3, 1.0):
            with au((s, 0, 0), (0, PI / 2, 0)): cercle('collier', [(r, -.014, 'v'), (r + .006, -.014, 'v'), (r + .006, .014, 'v'), (r, .014, 'v')], la, n=40, lis=1)
            for y in (-1, 1): A.planche('patte', (.034, .028, .006), la, (s, y * (r + .016), 0), (0, 0, PI / 2), ar=.002); boulons([(s, y * (r + .022), .003)], [(0, 0, 1)], .005, la)
    else:
        M = _rou(); o = A.tube('tube', np.stack([x, 0 * x, 0 * x], 1), r, M, 48, bouts=False); attr(o, 'rouil', lambda p: .55 - p[:, 2] / r * .35 + .5 * np.exp(-np.minimum(p[:, 0], l - p[:, 0]) / .12)); _creux(l, r, M); o = A.tube('soudure', [(q, .02 * math.sin(3 * q), r + .001) for q in x], .004, M, 6)
        for s, k in ((0, 1), (l, -1)):
            with au((s, 0, 0), (0, PI / 2 * k, 0)): _demi_bride(r, M)
def _lisiere(s, r, mat): pass
def _creux(l, r, mat):      # le dedans, vu par les deux bouts
    e = max(.003, r * .06)
    for a, k in ((0, 1), (l, -1)):
        with au((a, 0, 0), (0, PI / 2 * k, 0)): cercle('levre', [(r - e, 0, 'v'), (r, 0, 'v'), (r - e, min(.35, l * .4), 'v')], mat, n=48, lis=1)
def _demi_bride(r, mat, nb=8):      # la bride posée au bout d'un tuyau, face en z = 0, le tuyau part vers +z
    re, e = r * 1.62, .022; o = cercle('bride', [(r * .99, 0.0008, 'v'), (re - .003, .0008, 'v'), (re, .004, 'v'), (re, e - .003, 'v'), (re - .003, e, 'v'), (r * 1.20, e, 'v'), (r * 1.04, e + .035, 'v'), (r * .99, e + .035, 'v')], mat, n=44, lis=1); attr(o, 'rouil', lambda p: np.full(len(p), .7)); k = rang(nb, (r * 1.2 + re) / 2, e, PI / nb); boulons(k, [(0, 0, 1)] * nb, .0105, rouille_())
RACC = lambda r: [(r * .985, -.026, 'v'), (r * 1.10, -.026, 'v'), (r * 1.16, -.020, 'v'), (r * 1.36, -.018, 'v'), (r * 1.40, -.013, 'v'), (r * 1.40, .013, 'v'), (r * 1.36, .018, 'v'), (r * 1.16, .020, 'v'), (r * 1.10, .026, 'v'), (r * .985, .026, 'v')]
def coude(f, an=90, demi=False):
    r, R_ = FAMILLES[f]; an = math.radians(an); arc = lambda t: np.stack([R_ * np.sin(t), 0 * t, R_ * (1 - np.cos(t))], -1); dr = lambda t: np.array([math.cos(t), 0, math.sin(t)]); t = np.linspace(0, an, 25)
    if f == 'calorifuge':      # coude de chaudronnier, en quartiers
        k = max(3, round(math.degrees(an) / 15)); I = _alu(); K = np.linspace(0, an, k + 1); n = 64; a = np.arange(n) * TAU / n
        def coupe(u): c = arc(np.array(u)); d = dr(u); m = np.array([-math.sin(u), 0, math.cos(u)]); return c + np.outer(np.cos(a) * r, [0, 1, 0]) + np.outer(np.sin(a) * r, m)
        for i in range(k):
            P0, P1 = coupe(K[i]), coupe(K[i + 1]); w = np.linspace(0, 1, 5)[:, None, None]; v = (P0 * (1 - w) + P1 * w).reshape(-1, 3); o = A.maille('quartier', v, [(p * n + j, p * n + (j + 1) % n, (p + 1) * n + (j + 1) % n, (p + 1) * n + j) for p in range(4) for j in range(n)], I, repere=np.stack([np.repeat(np.linspace(0, .16, 5), n), np.tile(np.cos(a) * r, 5), np.tile(np.sin(a) * r, 5)], 1), alea=float(A.R.random())); attr(o, 'coule', lambda p: .4 - (p[:, 2] - p[:, 2].mean()) / r * .4)
            A.tube('nervure', coupe(K[i]) * 1.0, .0065, I, 8, True); 
        A.tube('nervure', coupe(an), .0065, I, 8, True); e = np.stack([np.cos(a), np.sin(a)], 1)[::5]; m0 = lambda u: np.array([-math.sin(u), 0, math.cos(u)])
        for u in K[1:-1]: E_ = np.outer(e[:, 0], [0, 1, 0]) + np.outer(e[:, 1], m0(u)); boulons(arc(np.array(u)) + E_ * (r + .001) + dr(u) * .024, E_, .0038)
        return
    M = {'inox': lambda: inox(sale=.45), 'laiton': laiton_, 'rouille': _rou}[f](); o = A.tube('tube', arc(t), r, M, 48, bouts=False); f == 'rouille' and attr(o, 'rouil', lambda p: .55 + 0 * p[:, 0])
    bout = [(arc(np.array(0.)), 0, 1), (arc(np.array(an)), an, -1)]
    for c, u, k in bout:
        with au(tuple(c), (0, PI / 2 - u + (PI if k < 0 else 0), 0)):
            e = max(.003, r * .06); cercle('levre', [(r - e, 0, 'v'), (r, 0, 'v'), (r - e, .03, 'v')], M, n=48, lis=1)
            if f == 'rouille': _demi_bride(r, M)
            elif f == 'laiton' and k > 0: cercle('raccord', RACC(r), M, n=8, lis=1)
            elif f == 'inox' and k > 0: collier(r, piece())
def te(f):      # l'axe selon x, de 0 à 2 R, le piquage monte au milieu jusqu'à R
    r, R_ = FAMILLES[f]; l = 2 * R_; M = {'calorifuge': _alu, 'inox': lambda: inox(sale=.45), 'laiton': laiton_, 'rouille': _rou}[f](); r2 = r * .999
    o = A.forme('te', lambda p: _smin(np.hypot(p[:, 1], p[:, 2]) - r, np.maximum(np.hypot(p[:, 0] - R_, p[:, 1]) - r2, -p[:, 2]), r * .22), (0 - .02, -r * 1.2, -r * 1.2), (l + .02, r * 1.2, R_ + .02), r / 13, M, 9000)
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data)
    for co, no in (((0, 0, 0), (-1, 0, 0)), ((l, 0, 0), (1, 0, 0)), ((0, 0, R_), (0, 0, 1))): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bm.to_mesh(o.data); bm.free()
    if f == 'rouille': attr(o, 'rouil', lambda p: .55 + 0 * p[:, 0])
    for c, ro, k in (((0, 0, 0), (0, PI / 2, 0), 1), ((l, 0, 0), (0, -PI / 2, 0), 0), ((R_, 0, R_), (PI, 0, 0), 1)):
        with au(c, ro):
            e = max(.003, r * .06)
            if f != 'calorifuge': cercle('levre', [(r - e, 0, 'v'), (r, 0, 'v'), (r - e, .03, 'v')], M, n=48, lis=1)
            if f == 'rouille': _demi_bride(r, M)
            elif f == 'inox' and k: collier(r, piece())
            elif f == 'laiton' and k: cercle('raccord', RACC(r), M, n=8, lis=1)
            elif f == 'calorifuge': _bagues_calo((0, 0, 0.0), (0, 0, 1), r)
def _smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
_D = {'calorifuge': 'gros tuyau calorifugé d\'aluminium', 'inox': 'tuyau à bière en inox', 'laiton': 'tuyau de laiton', 'rouille': 'conduite d\'acier rouillée à brides'}
for _f in FAMILLES:
    for _n, _l, _t in (('court', 1.0, '1 m'), ('long', 3.0, '3 m')): asset(f'tuyau-{_f}-{_n}', 'tuyaux', f'{_D[_f]}, droit, {_t}')(lambda f=_f, l=_l: droit(f, l))
    asset(f'tuyau-{_f}-coude', 'tuyaux', f'{_D[_f]}, coude à 90 degrés')(lambda f=_f: coude(f)); asset(f'tuyau-{_f}-te', 'tuyaux', f'{_D[_f]}, té')(lambda f=_f: te(f))
@asset('vanne-a-volant', 'tuyaux', 'grosse vanne à volant rouge, pour la conduite rouillée : 60 cm')
def _():
    r = FAMILLES['rouille'][0]; M = acier((.055, .16, .22), .8, 'fonte_bleue', .42); l = .56; A.forme('corps', lambda p: _smin(_smin(np.hypot(p[:, 1], p[:, 2]) - r * 1.10, np.linalg.norm((p - [l / 2, 0, 0]) / [1, .78, 1.12], axis=1) - .205, .06), np.maximum(np.hypot((p[:, 0] - l / 2) / 1.25, p[:, 1]) - .105, np.abs(p[:, 2] - .20) - .16), .05), (.005, -.24, -.27), (l - .005, .24, .37), .011, M, 9000)
    for s, k in ((0, 1), (l, -1)):
        with au((s, 0, 0), (0, PI / 2 * k, 0)): _demi_bride(r, M); cercle('levre', [(r - .008, 0, 'v'), (r, 0, 'v'), (r - .008, .2, 'v')], M, n=48, lis=1)
    with au((l / 2, 0, .36)):
        for z in (-.0165, .0015): A.contour('bride-ovale', [(.20 * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), .155 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t))) for t in np.arange(40) * TAU / 40], .015, M, (0, 0, z + .0075), (-PI / 2, 0, 0), .003)
        boulons([(.155 * math.cos(t), .118 * math.sin(t), .0165) for t in np.arange(8) * TAU / 8 + .39], [(0, 0, 1)] * 8, .010, rouille_()); A.tour('chapeau', [(.12, .014, 'v'), (.115, .03), (.062, .10), (.055, .20), (.07, .215, 'v'), (.07, .235, 'v'), (.03, .24, 'v')], M, n=36, lis=5)
        for x in (-1, 1): A.tube('arcade', [(x * .058, 0, .22), (x * .072, 0, .30), (x * .055, 0, .40), (x * .03, 0, .43)], .016, M, 14); boulons([(x * .042, 0, .237)], [(0, 0, 1)], .008)
        A.tour('douille', [(.034, .405, 'v'), (.038, .41), (.038, .45), (.030, .455, 'v')], laiton_(), n=30, lis=3); z = np.linspace(.20, .62, 220); A.tube('tige', np.stack([0 * z, 0 * z, z], 1), .0155 + .0016 * np.sin(z / .0055 * TAU / 1.0) * (z > .44), piece(), 14)
        with au((0, 0, .475)): volant(.21, rouge(), 6)
    A.texte('dn', 'DN 250', .036, .006, M, (l / 2, -.166, -.02), police=POL)
@asset('vanne-papillon', 'tuyaux', 'vanne papillon à manette rouge, pour le tuyau inox')
def _():
    r = FAMILLES['inox'][0]
    with au((0, 0, 0), (0, PI / 2, 0)): pass
    I = inox(sale=.3); l = .34; x = np.linspace(0, l, 9); A.tube('tube', np.stack([x, 0 * x, 0 * x], 1), r, I, 48, bouts=False); _creux(l, r, I)
    with au((l / 2, 0, 0), (0, PI / 2, 0)): vanne_papillon(r)
    with au((0, 0, 0), (0, PI / 2, 0)): collier(r, piece())
@asset('robinet-laiton', 'tuyaux', 'robinet de brassin en laiton à volant, bec vers le bas')
def _():
    r = FAMILLES['laiton'][0]; la = laiton_(); A.tour('raccord', [(0, -.03, 'v'), (r * 1.4, -.03, 'v'), (r * 1.4, .02, 'v'), (r * 1.1, .022, 'v'), (r, .05), (r, .10, 'v')], la, rot=(0, PI / 2, 0), n=8, lis=2) if False else None
    with au((0, 0, 0), (0, PI / 2, 0)): A.tour('ecrou', [(r, -.004, 'v'), (r * 1.36, -.002, 'v'), (r * 1.42, .004, 'v'), (r * 1.42, .040, 'v'), (r * 1.36, .046, 'v'), (r, .048, 'v')], la, n=8, lis=1); A.tour('col', [(r * .98, .03), (r * .92, .08), (r * .98, .13)], la, n=40, lis=4)
    A.sphere('corps', (.078, .070, .074), la, (.17, 0, 0), n=30); P, _ = cintre([(.17, 0, 0), (.36, 0, 0), (.36, 0, -.19)], .09, 14); A.tube('bec', P, np.interp(np.arange(len(P)), [0, len(P) - 1], [r * .95, r * .80]), la, 28); A.tour('levre', [(r * .80, -.012, 'v'), (r * .95, -.010), (r * .95, .006), (r * .80, .01, 'v')], la, (.36, 0, -.185), n=36, lis=3)
    A.tour('chapeau', [(.062, .05, 'v'), (.060, .075), (.040, .085, 'v'), (.040, .11, 'v')], la, (.17, 0, 0), n=30, lis=3); A.tour('presse', [(.046, .108, 'v'), (.050, .112, 'v'), (.050, .135, 'v'), (.044, .14, 'v')], la, (.17, 0, 0), n=6, lis=1); A.tube('tige', [(.17, 0, .13), (.17, 0, .215)], .013, la, 14)
    with au((.17, 0, .215)): volant(.075, rouge(), 4, la)
    A.sphere('goutte', (.007, .007, .010), Q.matiere('biere_ambre', (.50, .155, .014), (.34, .085, .008), .12, 'lisse', 40, .0001), (.36, 0, -.203), n=14)
@asset('manometre', 'tuyaux', 'manomètre de brasserie sur son siphon, cadran 0 à 6 bars')
def _():
    q = laiton_(); t = np.linspace(0, TAU, 30); P = [(0, 0, 0), (0, 0, .03), (0, 0, .055)] + [(-.036 + .036 * math.cos(a), .020 * a / TAU, .085 + .036 * math.sin(a)) for a in t] + [(0, .020, .11), (0, .020, .14), (0, .020, .17)]; A.tube('siphon', A.courbe(P, 90), .0085, q, 14); A.tour('embase', [(.012, 0, 'v'), (.018, .001, 'v'), (.018, .02, 'v'), (.012, .021, 'v')], q, n=6, lis=1)
    with au((0, .020 + .021, .16)): cadran(.07)
@asset('tuyau-souple', 'tuyaux', 'tuyau de caoutchouc armé enroulé au sol, raccords de laiton')
def _():
    ca = Q.matiere('caoutchouc_rouge', (.255, .040, .026), (.16, .026, .018), .62, 'lisse', 90, .0006); r = .024; n = 5; t = np.linspace(0, n * TAU, n * 48); w = A.R; R_ = .40 + .055 * np.sin(t * .37 + 1) + .03 * np.sin(t * 1.21); z = r + (t / TAU).astype(int) * 0 + r * 1.75 * (t / TAU) * .9; P = np.stack([R_ * np.cos(t) + .02 * np.sin(t * .5), R_ * .92 * np.sin(t), z], 1); d = np.array([[.62, -.52, r], [.55, -.28, r]]); e = np.array([[P[-1][0] * .96, .24, P[-1][2] * .93], [.52, .62, .06], [.78, .74, r]]); Q_ = A.courbe(np.r_[d, P[::6], [P[-1]], e], 520); Q_[:, 2] = np.maximum(Q_[:, 2], r); A.tube('tuyau', Q_, r * (1 + .012 * np.sin(np.arange(520) * 1.9)), ca, 20)
    la = laiton_()
    for p, v in ((Q_[0], Q_[0] - Q_[4]), (Q_[-1], Q_[-1] - Q_[-5])):
        v = v / np.linalg.norm(v); s = len(A.PIECES); A.tour('raccord', [(r * .7, -.05, 'v'), (r * 1.22, -.05), (r * 1.22, .0, 'v'), (r * 1.5, .002, 'v'), (r * 1.55, .008), (r * 1.55, .035), (r * 1.5, .042, 'v'), (r * .85, .044, 'v'), (r * .8, .01, 'v')], la, n=32, lis=2); [A.sphere('ergot', (.010, .010, .012), la, (r * 1.6 * k, 0, .022), n=12) for k in (-1, 1)]; from mathutils import Matrix; M = Matrix.Translation(p) @ Matrix(base(v).tolist()).to_4x4(); [o.data.transform(M) for o in A.PIECES[s:]]
    for i in (70, 210, 330): bague(Q_[i], Q_[i + 1] - Q_[i], r + .001, .002, noir())
@asset('support-tuyaux', 'tuyaux', 'console murale à deux étages pour porter les conduites')
def _():
    s = noirci()
    for y in (0,):
        profile('montant', (0, -.02, 0), (0, -.02, 1.1), s, .08, .08, .007, up=(1, 0, 0), type_='U') if False else A.planche('montant', (1.1, .09, .012), s, (0, -.006, .55), (0, PI / 2, PI / 2), ar=.002)
    for z in (.32, .92): profile('bras', (0, -.012, z), (0, -.86, z), s, .08, .05, .007, up=(0, 0, 1), type_='U'); A.contour('gousset', [(0, 0), (.36, .26), (.36, .29), (0, .29)], .010, s, (.02, -.012, z - .32), (0, 0, -PI / 2), .002)
    boulons([(x, -.012, z) for x in (0,) for z in (.12, .60, 1.02)], [(0, -1, 0)] * 3, .013, rouille_())
    for z, y, r in ((.36, -.30, .089), (.36, -.60, .089), (.96, -.42, .134)): t = np.linspace(-.12, PI + .12, 24); A.tube('etrier', np.r_[[(0.03, y + r + .004, z - .06)], np.stack([0 * t + .03, y + (r + .004) * np.cos(t), z + r + (r + .004) * np.sin(t)], 1), [(.03, y - r - .004, z - .06)]], .0065, piece(), 10); boulons([(.03, y + k * (r + .004), z - .056) for k in (-1, 1)], [(0, 0, 1)] * 2, .007)
@asset('nappe-de-tuyaux', 'tuyaux', 'pont de tuyaux : six conduites de tailles différentes sur deux portiques, 4 m')
def _():
    s = noirci(); I = inox(sale=.55); la = laiton_(); ro = _rou(); l = 4.0
    for x in (.6, 3.4):
        for y in (-.62, .62): profile('poteau', (x, y, .015), (x, y, 1.0), s, .12, .10, .008, up=(0, 1, 0)); A.planche('platine', (.22, .22, .015), s, (x, y, .008), ar=.002); boulons([(x + a, y + b, .015) for a in (-.08, .08) for b in (-.08, .08)], [(0, 0, 1)] * 4, .009, rouille_())
        profile('traverse', (x, -.80, .95 + .06), (x, .80, .95 + .06), s, .12, .10, .008); profile('traverse', (x, -.80, .45), (x, .80, .45), s, .10, .08, .007)
    z0 = 1.072; x = np.linspace(0, l, 26)
    for y, r, M, z in ((-.60, .085, I, z0), (-.36, .085, I, z0), (-.02, .16, ro, z0), (.30, .045, la, z0), (.42, .045, la, z0), (.62, .06, I, z0), (-.45, .11, ro, .502), (-.12, .055, I, .502), (.05, .055, I, .502), (.40, .13, I, .502)):
        o = A.tube('tube', np.stack([x, 0 * x + y, 0 * x + z + r + .004 * np.sin(x * 2.2 + y * 9)], 1), r, M, 36, bouts=False); attr(o, 'coule', lambda p: .5 - (p[:, 2] - z - r) / r * .5); attr(o, 'rouil', lambda p: .5 + 0 * p[:, 0] if M is ro else 0 * p[:, 0])
        for q, k in ((0, 1), (l, -1)):
            with au((q, y, z + r), (0, PI / 2 * k, 0)): cercle('levre', [(r * .93, 0, 'v'), (r, 0, 'v'), (r * .93, .3, 'v')], M, n=40, lis=1)
        with au((2.0 + y * .5, y, z + r + .004 * math.sin(2.2 * (2 + y * .5) + y * 9)), (0, PI / 2, 0)): (bride(r, ro if M is ro else piece(), nb=8 if r > .08 else 6) if r > .055 else collier(r, piece()))
        for q in (.6, 3.4): t = np.linspace(0, PI, 16); A.tube('etrier', np.r_[[(q + .02, y + r + .003, z - .02)], np.stack([0 * t + q + .02, y + (r + .003) * np.cos(t), z + r + (r + .003) * np.sin(t)], 1), [(q + .02, y - r - .003, z - .02)]], .005, piece(), 8)
@asset('pompe-a-biere', 'tuyaux', 'pompe centrifuge et son moteur vert sur châssis à roulettes')
def _():
    I = inox(rug=.18, sale=.2); v = acier(VERTF, .45, 'peinture_verte', .38); s = noirci()
    for y in (-.17, .17): A.tube('longeron', cintre([(-.42, y, .16), (.44, y, .16)], .05)[0], .018, I, 14)
    for x in (-.40, -.02, .42): A.tube('traverse', [(x, -.17, .16), (x, .17, .16)], .016, I, 14)
    for x in (-.36, .38):
        for y in (-.17, .17): A.tour('pneu', [(.030, -.016, 'v'), (.052, -.016), (.058, -.008), (.058, .008), (.052, .016), (.030, .016, 'v')], noir(), (x, y * 1.0, .058), (PI / 2, 0, 0), 36, 3); A.tour('jante', [(0, -.012), (.031, -.010, 'v'), (.031, .010, 'v'), (0, .012)], I, (x, y, .058), (PI / 2, 0, 0), 24, 2); [A.planche('chape', (.11, .030, .004), I, (x, y + k * .021, .10), (0, PI / 2, 0) if False else (PI / 2, 0, PI / 2) if False else (0, -PI / 2, PI / 2), ar=.001) for k in (-1, 1)]; A.tube('axe', [(x, y - .026, .058), (x, y + .026, .058)], .006, I, 10)
    A.planche('plateau', (.86, .34, .008), I, (0, 0, .182), ar=.003); zc = .345
    with au((.20, 0, zc), (0, PI / 2, 0)):
        A.tour('moteur', [(0, -.20, 'v'), (.085, -.20), (.112, -.185), (.118, -.16, 'v'), (.118, .15, 'v'), (.108, .175), (.05, .18, 'v'), (0, .18, 'v')], v, n=44, lis=3); a = np.arange(36) * TAU / 36; semer('ailettes', boite(.020, .0032, .27), [((.128 * math.cos(t), .128 * math.sin(t), -.005), np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])) for t in a if abs(math.sin(t - 0)) < .985 or True], v)
        cercle('capot', [(.122, .155, 'v'), (.134, .155, 'v'), (.134, .26), (.120, .275), (.03, .278, 'v'), (.03, .272, 'v'), (.115, .268), (.122, .25)], v, n=44, lis=3)
        for i in range(5): anneau('grille', .045 + i * .017, .0025, s, .281, 40, 6)
    A.planche('boite-bornes', (.13, .10, .06), v, (.17, 0, zc + .145), ar=.008); A.tube('cable', A.courbe([(.10, 0, zc + .15), (.02, .05, zc + .17), (-.10, .18, .25), (-.3, .20, .20), (-.46, .22, .19)], 60), .0065, noir(), 10)
    for x in (.10, .30): A.contour('patte', [(-.12, 0), (.12, 0), (.06, .07), (-.06, .07)], .05, v, (x, 0, .186), (0, 0, PI / 2), .004); 
    A.tour('lanterne', [(.09, 0, 'v'), (.075, .03), (.075, .10), (.10, .13, 'v')], v, (-.13, 0, zc), (0, PI / 2, 0), 40, 3)
    with au((-.13, 0, zc), (0, -PI / 2, 0)): A.tour('volute', [(0, 0, 'v'), (.125, 0), (.140, .015), (.140, .060), (.125, .078, 'v'), (.055, .090), (.045, .11), (.045, .20, 'v')], I, n=60, lis=4); boulons(rang(8, .118, .080), [(0, 0, 1)] * 8, .006); 
    with au((-.335, 0, zc), (0, PI / 2, 0)): collier(.045, piece())
    A.tube('refoulement', [(-.17, .095, zc), (-.17, .095, zc + .26)], .038, I, 30)
    with au((-.17, .095, zc + .26)): collier(.038, piece())
    A.tube('poignee', cintre([(.44, -.17, .16), (.44, -.17, .62), (.44, .17, .62), (.44, .17, .16)], .06)[0], .014, I, 14); plaque(.09, .05, [('POMPE 3', .42, .34), ('7,5 kW', .30, .72)], (.17, -.054, zc + .145), nom='plaque_pompe', fond=(200, 200, 196))
@asset('collecteur-robinets', 'tuyaux', 'rampe de six robinets sur collecteur, chacun son étiquette de cave')
def _():
    I = inox(sale=.35, rug=.2); la = laiton_(); l = 1.9; r = .06; x = np.linspace(-l / 2, l / 2, 20); A.tube('collecteur', np.stack([x, 0 * x, 0 * x + 1.0], 1), r, I, 40)
    for q in (-l / 2, l / 2):
        with au((q, 0, 1.0), (0, PI / 2, 0)): bride(r, piece(), nb=6)
    for i in range(6):
        q = -.75 + i * .30
        with au((q, -r + .01, 1.0)): purge(.036); A.tour('ecusson', [(.03, 0, 'v'), (.034, .01), (.022, .025)], la, rot=(PI / 2, 0, 0), n=28, lis=3)
        A.tube('montee', [(q, 0, 1.05), (q, 0, 1.52)], .020, I, 18); bague((q, 0, 1.065), (0, 0, 1), .021, .005, I); plaque(.12, .07, [(('AMBRÉE', 'BLONDE', 'BRUNE', 'DE GARDE', 'DOUZI', 'FONDS')[i], .40, .52)], (q, -.022, 1.22), nom=f'etiq{i}', fond=(222, 214, 190), encre=(110, 16, 20))
        with au((q, 0, 1.36), (0, 0, 0)): cadran(.034, (0, -.030, .0), nom='pression') if i % 2 == 0 else None
    for q in (-.62, .62): A.planche('montant', (1.72, .06, .010), noirci(), (q, .085, .86), (0, PI / 2, PI / 2), ar=.002); A.planche('patte', (.10, .05, .010), noirci(), (q, .04, .93), (0, 0, PI / 2), ar=.002); t = np.linspace(-.1, PI + .1, 18); A.tube('etrier', np.stack([0 * t + q, (r + .004) * np.sin(t - PI / 2), 1.0 + (r + .004) * np.cos(t - PI / 2) * -1], 1), .005, piece(), 8)
    x = np.linspace(-l / 2, l / 2, 9); A.tube('collecteur-haut', np.stack([x, 0 * x, 0 * x + 1.56], 1), .045, I, 30); A.contour('rigole', [(-.11, 0), (.11, 0), (.11, .06), (.104, .06), (.104, .006), (-.104, .006), (-.104, .06), (-.11, .06)], l, I, (0, -.17, .56), (0, 0, PI / 2), .0005)
    for q in (-l / 2 + .004, l / 2 - .004): A.planche('joue', (.22, .06, .004), I, (q, -.17, .59), (PI / 2, 0, PI / 2), ar=.001)
    for q in (-.62, .62): A.planche('console', (.30, .03, .006), noirci(), (q, -.05, .555), (0, 0, PI / 2), ar=.001)
