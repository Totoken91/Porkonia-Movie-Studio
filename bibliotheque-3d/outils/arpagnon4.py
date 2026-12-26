"""Le deuxième dessin d'Arpagnon en pièces de la bibliothèque : la halle en modules, le sol en dalles qui se raccordent, neuf maisons mitoyennes.
Le dessin vient d'arpagnon3.py. Ici tout devient périodique : le creux du toit, les taches des tuiles et les vagues du pavage sont les mêmes aux deux bords d'un module.
Halle : longueur selon x, égouts vers -y et +y, pas de L ; monter.py assemble."""
import math, numpy as np, bpy
import atelier as A, loupe as Q, arpagnon as Z, arpagnon2 as Y, bourg as B, arpagnon3 as T
from arpagnon import N, TAU, une, axes
PI = math.pi; LISTE = {}; F_ = Q.famille
L = 3.63; ZE, ZF, LY = T.ZE, T.ZF, 7.0; RY = (-6.15, -2.05, 2.05, 6.15); BOUT = L + .90; CR = BOUT - 3.10      # pas des fermes, égout, faîte, demi-largeur, rangs de poteaux, bout de la croupe, départ du faîte
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d
def per(u, v, k, g, P=4.0, Pv=None):      # un bruit doux qui se répète tous les P mètres (et Pv, sinon libre) : des sinusoïdes à nombre entier de tours
    r = np.random.default_rng(g); s = 0; u, v = np.asarray(u, float), np.asarray(v, float)
    for i in range(9): a = round(r.normal(0, k) * P / TAU); b = r.normal(0, k); b = round(b * Pv / TAU) * TAU / Pv if Pv else b; s = s + np.sin(a * TAU / P * u + b * v + r.uniform(0, TAU)) / 3
    return s
def monde_per(m, px, py=None):
    """La position enroulée sur un cylindre (tour px) ou un tore aplati (px, py) : le bruit se raccorde d'un module à l'autre."""
    s = m.n('ShaderNodeSeparateXYZ', {0: m.n('ShaderNodeNewGeometry').outputs['Position']}).outputs; c = lambda o, x, p: m.math('MULTIPLY', m.math(o, m.math('MULTIPLY', x, TAU / p)), p / TAU)
    if not py: return m.n('ShaderNodeCombineXYZ', {0: c('COSINE', s[0], px), 1: c('SINE', s[0], px), 2: m.math('MULTIPLY', m.math('ABSOLUTE', s[1]), 1.38)}).outputs[0]
    return m.n('ShaderNodeCombineXYZ', {0: m.math('MULTIPLY_ADD', c('SINE', s[1], py), .6, c('COSINE', s[0], px)), 1: m.math('MULTIPLY_ADD', c('SINE', s[1], py), -.5, c('SINE', s[0], px)), 2: c('COSINE', s[1], py)}).outputs[0]

# ---------------------------------------------------------------- la halle
FAIT = [0.0]      # où est le bord du module : 0 pour la croupe, L/2 pour la travée
def fatigue(p):      # le toit creuse entre les fermes ; l'affaissement du faîte, lui, est donné à toute la halle par monter.py
    x, y, z = np.asarray(p, float).T; f = np.clip((z - ZE) / (ZF - ZE), 0, 1); u = x + FAIT[0]; q = np.array(p, float); q[:, 2] += -.060 * (1 - np.cos(TAU * u / L)) / 2 * (.35 + .65 * np.sin(PI * f)) + .022 * per(u, np.abs(y) + z, 1.3, 31, L) + .010 * per(u, np.abs(y) + z * .7, 3.6, 32, L); return q
def tuile():
    """vieille_tuile, avec ses grandes taches enroulées sur le pas de la halle."""
    ancien = T.monde
    def monde(m, e=1.0): return monde_per(m, L)
    T.monde = monde
    try: return T.vieille_tuile('halle')
    finally: T.monde = ancien
def pan(P0, P1, P2, P3, bord):
    """bord : la distance (le long de l'égout, depuis P0) du bord du module, pour que les rangs de tuiles tombent juste."""
    w = L / 24; e = .092; P0, P1, P2, P3 = (np.array(p, float) for p in (P0, P1, P2, P3)); u = P1 - P0; l = np.linalg.norm(u); u /= l; v = P3 - P0; v = v - u * (v @ u); h = np.linalg.norm(v); v /= h; zz = np.cross(u, v); a, b = (P3 - P0) @ u, (P2 - P0) @ u; g = A.R; nt = int(h / e); ns = int(l / w) + 3; dec = (bord % w) - w
    s, t = np.meshgrid(dec + np.arange(ns) * w, (np.arange(nt) + .5) * e); s = (s + (np.arange(nt)[:, None] % 2) * w / 2).ravel(); t = t.ravel(); k = (s > a * t / h - 1e-6) & (s < l + (b - l) * t / h - 1e-6); s, t = s[k], t[k]; n = len(s); s = s + g.normal(0, .006, n)
    gl = g.random(n); t = t + g.normal(0, .006, n) - .035 * (gl < .012); C = P0 + s[:, None] * u + t[:, None] * v; C2 = fatigue(C + v * .1); C = fatigue(C); V = C2 - C; V /= np.linalg.norm(V, axis=1)[:, None]; an = .186 + g.normal(0, .010, n) + .05 * (gl > .985); U = u + np.outer(g.normal(0, .026, n) + .10 * (gl < .012), v) + np.outer(g.normal(0, .009, n), zz); ZZ = np.cross(U, V); ZZ /= np.linalg.norm(ZZ, axis=1)[:, None]; V2 = V * np.cos(an)[:, None] - ZZ * np.sin(an)[:, None]; ZZ = np.cross(U, V2)
    return B.doux('vieilles tuiles', C + ZZ * (.038 + g.normal(0, .0012, n))[:, None], np.c_[w - g.uniform(.004, .012, n), np.full(n, e * 2.05), np.full(n, .0155)], tuile(), axes(np.cross(V2, ZZ), ZZ), .006, .0030, 2, 2, False, .004)
def toit(pans):      # pans : quatre coins et le bord ; tuiles, voliges, chevrons, chanlatte
    so = T.poutre('sombre'); cl = T.poutre()
    for P0, P1, P2, P3, bord in pans:
        P0, P1, P2, P3 = (np.array(p, float) for p in (P0, P1, P2, P3)); pan(P0, P1, P2, P3, bord); n = 34; U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); q = (P0 * (1 - U[..., None]) + P1 * U[..., None]) * (1 - V[..., None]) + (P3 * (1 - U[..., None]) + P2 * U[..., None]) * V[..., None]; i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); q = q.reshape(-1, 3); o = A.maille('voliges', np.r_[fatigue(q) - [0, 0, .032], fatigue(q) - [0, 0, .058]], np.r_[np.stack([i, i + 1, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, i + 1, i], 1) + n * n], so, angle=180)
        l = np.linalg.norm(P1 - P0); u = (P1 - P0) / l; m = round(l / .4034); s = (bord + (np.arange(-m - 2, m + 2) + .5) * L / 9); s = s[(s > .05) & (s < l - .05)]; m = len(s); v = P3 - P0; v = v - u * (v @ u); h = np.linalg.norm(v); v /= h; a, b = (P3 - P0) @ u, (P2 - P0) @ u; ht = np.minimum(np.where(s < a, s / max(a, 1e-6), 1), np.where(s > b, (l - s) / max(l - b, 1e-6), 1)) * h; z = np.cross(u, v); C = P0 + s[:, None] * u + (ht / 2 - .05)[:, None] * v - z * .135; Z.blocs('chevrons', C, np.c_[ht + .1, np.full(m, .09), np.full(m, .11)], so, axes(np.tile(v, (m, 1)), np.tile(-z, (m, 1))), ch=.008, bas=True, jeu=.007); T.planche('chanlatte', (l, .10, .05), cl, tuple((P0 + P1) / 2 - [0, 0, .078] + v * .05), (0, 0, math.atan2(u[1], u[0])), .008, .006, coupes=max(8, int(l * 3)))
def vieux(o, k=.012): s = int(A.R.integers(9999)); return T.etage_doux(o, lambda q: q + k * np.stack([A._bruit(q, 2.2, s + i) for i in range(3)], 1))
def sablieres(x0, x1):
    for y in RY: vieux(T.planche('sabliere', (x1 - x0, .30, .30), T.poutre() if abs(y) > 5 else T.poutre('sombre'), ((x0 + x1) / 2, y, ZE + .22), ar=.022, jeu=.012, coupes=30, seg=3), .008)
def entraits(x, clair): [vieux(T.planche('entrait', (RY[i + 1] - RY[i] - .01, .28, .32), T.poutre() if clair else T.poutre('sombre'), (x, (RY[i] + RY[i + 1]) / 2, ZE + .305), (0, 0, PI / 2), .022, .012, coupes=30, seg=3)) for i in range(3)]
def haut(f):
    ancien = T.fatigue; T.fatigue = fatigue
    try: f()
    finally: T.fatigue = ancien
@asset('halle-travee', 'halle', 'une travée du toit de la halle (pas de 3,63 m) : vieilles tuiles, voliges, chevrons, sablières ; se répète à volonté')
def _():
    FAIT[0] = L / 2; a, b = -L / 2, L / 2; toit([((a, -LY, ZE), (b, -LY, ZE), (b, 0, ZF), (a, 0, ZF), 0), ((b, LY, ZE), (a, LY, ZE), (a, 0, ZF), (b, 0, ZF), 0)]); sablieres(a + .003, b - .003); haut(lambda: T.aretier((a, 0, ZF + .06), (b, 0, ZF + .06)))
@asset('halle-croupe', 'halle', "le bout du toit de la halle, en croupe, côté x négatif ; à tourner de 180° pour l'autre bout")
def _():
    FAIT[0] = 0.; a = -BOUT; c = [(a, -LY, ZE), (0, -LY, ZE), (0, LY, ZE), (a, LY, ZE)]; f0, f1 = (-CR, 0, ZF), (0, 0, ZF)
    toit([(c[0], c[1], f1, f0, BOUT), (c[2], c[3], f0, f1, 0), (c[3], c[0], f0, f0, 0)]); sablieres(-L - .25, -.003); entraits(-L, True); up = np.array([0, 0, .06]); haut(lambda: [T.aretier(np.array(p) + up, np.array(q) + up) for p, q in ((c[0], f0), (c[3], f0), (f0, f1))])
@asset('halle-ferme', 'halle', 'la ferme de la halle, à poser au droit des poteaux : entraits, poinçon, arbalétriers')
def _():
    so = T.poutre('sombre'); entraits(0, False); T.planche('poincon', (ZF - ZE - .9, .24, .24), so, (0, 0, (ZF + ZE) / 2 - .1), (0, PI / 2, 0), .02, .01, coupes=30)
    for s in (-1, 1):      # les arbalétriers portent le toit ; deux jambes de force soulagent leur milieu
        a = math.atan2(ZF - ZE, LY); l = math.hypot(ZF - ZE, LY) - 1.5; d = np.array([0, -s * math.cos(a), math.sin(a)]); vieux(A.place(T.planche('arbaletrier', (l, .20, .24), so, ar=.02, jeu=.01, coupes=30), (0, s * LY * .47, (ZF + ZE) / 2 - .34), (0, -a, -s * PI / 2)), .008)
        p, q = np.array([0, s * .10, ZE + 1.55]), np.array([0, s * 2.55, ZE + 3.62]); m = q - p; vieux(A.place(T.planche('contrefiche', (np.linalg.norm(m), .15, .17), so, ar=.016, jeu=.008, coupes=20), tuple((p + q) / 2), (0, -math.atan2(m[2], abs(m[1])), s * PI / 2)), .006)
for _n, _q, _l in (('halle-poteau', 'poteau du milieu de la halle : chêne à peine équarri sur sa pile de calcaire, quatre jambes de force', (0, PI, PI / 2, -PI / 2)), ('halle-poteau-rive', 'poteau de rive de la halle, trois jambes de force (rien vers -y)', (0, PI, PI / 2)), ('halle-poteau-angle', "poteau d'angle de la halle, deux jambes de force (vers +x et +y)", (0, PI / 2))): LISTE[_n] = ((lambda l: lambda: T.poteau(0, 0, l))(_l), 'halle', _q, None)

# ---------------------------------------------------------------- le sol : des dalles de 4 m dont les bords s'emboîtent
D4 = 4.0
def terrain(x, y, creux): return .026 * per(x, y, .9, 3, D4, D4) + .012 * per(x, y, 2.6, 4, D4, D4) - (.045 * np.exp(-((x + 1.72) / .28) ** 2) if creux else 0)
def sol(graine, creux=False):
    """Les rangs, leurs départs et leurs vagues viennent d'un tirage commun à toutes les dalles : n'importe laquelle se pose à côté de n'importe quelle autre."""
    c = np.random.default_rng(404); g = np.random.default_rng(graine); h = c.uniform(.098, .140, 34); h *= D4 / h.sum(); y0 = -D4 / 2; C, D = [], []
    for l in h:
        d = c.uniform(0, .2); n = 27; W = g.uniform(.10, .20, n); W *= D4 / W.sum(); C.append(np.c_[-D4 / 2 + d + np.cumsum(W) - W / 2, np.full(n, y0 + l / 2)]); D.append(np.c_[W - g.uniform(.010, .022, n), np.full(n, l) - g.uniform(.010, .024, n)]); y0 += l
    C, D = np.concatenate(C), np.concatenate(D); x, y = C.T; vag = lambda x: .095 * per(x, y, 1.1, 11, D4, D4) + .030 * per(x, y, 3.6, 12, D4, D4); X = x + .05 * per(x, y, 1.3, 13, D4, D4); Y_ = y + vag(x); a = (vag(x + .05) - vag(x)) / .05; n = len(X); z = terrain(X, Y_, creux); nx = -(terrain(X + .1, Y_, creux) - z) / .1 + g.normal(0, .020, n); ny = -(terrain(X, Y_ + .1, creux) - z) / .1 + g.normal(0, .020, n); a = a + g.normal(0, .030, n); ep = .10
    ancien = T.monde; T.monde = lambda m, e=1.0: monde_per(m, D4, D4)
    try: pa, te = T.pave_use(), T.terre_joint()
    finally: T.monde = ancien
    B.doux('paves', np.c_[X, Y_, z - ep / 2 + g.normal(0, .0035, n) - .012 * (g.random(n) < .03)], np.c_[D, np.full(n, ep)], pa, axes(np.c_[np.cos(a), np.sin(a), -nx], np.c_[nx, ny, np.ones(n)]), .010, .0034, 4, 3, False)
    m = 134; u = np.linspace(-D4 / 2, D4 / 2, m); U, V = np.meshgrid(u, u); zz = terrain(U, V, creux) - .0105 + .0040 * per(U, V, 6, 21, D4, D4) + .0025 * per(U, V, 19, 22, D4, D4); i = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)).ravel(); A.maille('joint', np.stack([U, V, zz], -1).reshape(-1, 3), np.stack([i, i + 1, i + m + 1, i + m], 1), te, angle=180)
@asset('paves-uses', 'sol', 'dalle de vieux pavés de 4 m x 4 m, rangs ondulés selon x ; se raccorde à elle-même et aux deux autres')
def _(): sol(1)
@asset('paves-uses-2', 'sol', 'la même dalle de 4 m, autres pierres : à alterner pour varier')
def _(): sol(2)
@asset('paves-caniveau', 'sol', 'dalle de vieux pavés de 4 m, creusée en caniveau le long de son bord x négatif, au pied de la bordure')
def _(): sol(3, True)
@asset('bordure-usee', 'sol', 'bordure de trottoir en grès usé, 4 m selon y ; le trottoir est du côté x négatif, 8,5 cm plus haut')
def _():
    g = A.R; W = g.uniform(.75, 1.25, 4); W *= D4 / W.sum(); y = -D4 / 2 + np.cumsum(W) - W / 2; n = len(W); B.doux('bordure', np.c_[np.zeros(n), y, np.full(n, .015)], np.c_[W - .02, np.full(n, .19), np.full(n, .20)], T.pave_use(), axes(np.c_[g.normal(0, .006, n), np.ones(n), g.normal(0, .005, n)], np.tile([0, 0, 1.0], (n, 1))), .014, .0045, 24, 6, False)

# ---------------------------------------------------------------- ce qu'on voit dans les vitrines
_etalage = Y._etalage
def etalage(quoi, x, w):
    """Boucherie et boulangerie viennent d'arpagnon2 ; ici la crémerie, le café, la mercerie et le tabac."""
    if quoi in ('boucherie', 'boulangerie'): return _etalage(quoi, x, w)
    g = A.R; bo = A.bois('clair'); ligne = lambda pas, m=.10: x - w / 2 + m + (np.arange(int((w - 2 * m) / pas) + 1) + .0) * pas; tab = lambda z, y=.50, p=.40, m=None: A.planche('tablette', (w - .06, p, .03), m or bo, (x, y, z - .015), ar=.004)
    if quoi == 'cremerie':
        ma = A.uni('marbre', (.72, .70, .66), .12, .08, 8, .0002, c2=(.45, .43, .42)); tab(.96, .46, .52, ma); tab(1.36, .72, .34); tab(1.72, .80, .28); CR = [A.uni(n, c, .75, .12, 34, .0025, c2=c2) for n, c, c2 in (('croute comte', (.42, .235, .085), (.25, .12, .04)), ('croute tomme', (.36, .33, .27), (.20, .18, .14)), ('croute brie', (.78, .74, .62), (.62, .56, .42)), ('croute mimolette', (.50, .22, .05), (.30, .12, .03)))]; pa = A.uni('pate fromage', (.80, .60, .24), .45, .06, 40, .0006, sss=.3)
        def meule(X, y, z, r, h, m, part=0):
            if not part: return A.tour('meule', [(0, 0), (r * .94, 0), (r, h * .14), (r * 1.015, h * .5), (r, h * .86), (r * .94, h), (0, h)], m, (X, y, z), n=36)
            a = np.linspace(part, TAU, 30);  n = len(a); v = [(X, y, z), (X, y, z + h)] + [(X + r * math.cos(t), y + r * math.sin(t), z + k) for k in (0, h) for t in a]; A.maille('croute entamee', v, [(2 + i, 3 + i, 3 + n + i, 2 + n + i) for i in range(n - 1)] + [(1, 2 + n + i, 3 + n + i) for i in range(n - 1)] + [(0, 3 + i, 2 + i) for i in range(n - 1)], m, angle=40)
            for t, s in ((a[0], 1), (a[-1], -1)): d = np.array([math.cos(t), math.sin(t)]); q = np.array([d[1], -d[0]]) * s * .0015; f = [(X + q[0], y + q[1], z + .004), (X + d[0] * r * .985 + q[0], y + d[1] * r * .985 + q[1], z + .004), (X + d[0] * r * .985 + q[0], y + d[1] * r * .985 + q[1], z + h - .004), (X + q[0], y + q[1], z + h - .004)]; A.maille('pate', f, [(0, 1, 2, 3)[::s]], pa)
        for i, X in enumerate(ligne(.40, .24)): meule(X, .50, .96, .165, .10, CR[(0, 2, 3)[i % 3]], (0, 1.2, 0, 1.0)[i % 4]); (meule(X, .50, 1.061, .15, .09, CR[0]) if i % 4 == 0 else None)
        for i, X in enumerate(ligne(.24, .16)): [meule(X + g.uniform(-.01, .01), .74, 1.36 + k * .066, .088, .064, CR[(1, 3, 2)[i % 3]]) for k in range(1 + int(g.integers(3)))]
        la = A.uni('lait', (.86, .84, .78), .3, .04, 30, .0002); al = A.uni('capsule', (.55, .57, .60), .28, .1, 40, .0003); ve = A.verre('verre-lait', (.95, .98, .97), .02)
        for X in ligne(.13, .12): A.tour('bouteille de lait', [(0, 0), (.036, 0), (.040, .008), (.040, .140), (.030, .180), (.018, .205), (.018, .232), (0, .232)], la, (X, .80, 1.72), n=20); A.tour('capsule', [(.0215, .222), (.0215, .240), (0, .243)], al, (X, .80, 1.72), n=18)
    elif quoi == 'cafe':      # le comptoir du fond et ses bouteilles, un guéridon et deux tasses devant
        fo = A.bois('fonce'); tab(1.02, .92, .30, fo); tab(1.42, .96, .20, fo); tab(1.78, .96, .20, fo); T_ = [(.10, .22, .07), (.30, .12, .03), (.05, .12, .05), (.42, .30, .09), (.32, .035, .03), (.50, .48, .42)]; ve = [A.uni('verre teinte %d' % i, c, .07, .05, 30, .0001) for i, c in enumerate(T_)]; et = A.uni('papier etiquette', (.74, .66, .47), .7, .1, 60, .0002); li = A.uni('liege', (.42, .25, .115), .8, .1, 160, .0014, c2=(.26, .135, .055))
        for z in (1.42, 1.78):
            for X in ligne(.105, .10):
                if g.random() < .08: continue
                k = int(g.integers(6)); h = g.uniform(.23, .27); r = g.uniform(.032, .038); A.tour('bouteille', [(0, 0), (r * .93, 0), (r, .008), (r, h * .55), (r * .75, h * .68), (r * .38, h * .78), (r * .36, h * .96), (r * .46, h * .965), (r * .46, h), (0, h)], ve[k], (X, .96, z), n=20); A.tour('etiquette', [(r * 1.012, h * .16), (r * 1.012, h * .46)], et, (X, .96, z), n=20); A.tour('bouchon', [(r * .27, h), (r * .30, h + .016), (0, h + .017)], li, (X, .96, z), n=12)
        po = A.uni('faience tasse', (.80, .77, .70), .12, .04, 30, .0001); ca = A.uni('cafe noir', (.035, .014, .006), .08, .05, 30, .0001); la = A.metal('laiton'); me = A.metal('fer')
        for i, X in enumerate(ligne(.95, .48)):
            A.tour('gueridon', [(0, .735), (.27, .735), (.275, .742), (.275, .757), (.268, .762), (0, .762)], A.uni('marbre', (.72, .70, .66), .12, .08, 8, .0002, c2=(.45, .43, .42)), (X, .45, 0), n=48); A.tour('cercle', [(.276, .738), (.281, .744), (.281, .756), (.276, .762)], la, (X, .45, 0), n=48); A.tour('fut', [(0, .73), (.055, .73), (.024, .68), (.020, .40), (.030, .12), (.06, .07), (.17, .035), (.18, .02), (0, .02)], me, (X, .45, 0), n=28)
            for a in (.5, 3.4): u, v_ = X + .13 * math.cos(a), .45 + .13 * math.sin(a); A.tour('soucoupe', [(0, .762), (.030, .762), (.060, .772), (.061, .775), (.030, .767), (0, .767)], po, (u, v_, 0), n=30); A.tour('tasse', [(0, .768), (.020, .768), (.034, .790), (.038, .818), (.035, .818), (.031, .792), (.018, .775), (0, .775)], po, (u, v_, 0), n=30); A.tour('cafe', [(0, .808), (.034, .808)], ca, (u, v_, 0), n=24); A.tube('anse', [(u + .034 + .018 * math.sin(t), v_, .795 + .012 * math.cos(t)) for t in np.linspace(0, PI, 9)], .0035, po, 8)
        for X in ligne(.36, .30): A.tour('verre a pied', [(0, 0), (.030, 0), (.030, .003), (.004, .008), (.004, .070), (.030, .095), (.034, .130), (.029, .165), (.027, .165), (.031, .130), (.027, .098), (0, .076)], A.verre('verre-cafe', (.95, .97, .96), .02), (X, .90, 1.02), n=24)
    elif quoi == 'mercerie':
        C_ = [(.50, .035, .04), (.60, .30, .05), (.08, .20, .11), (.07, .13, .32), (.40, .10, .25), (.70, .62, .45), (.12, .10, .09), (.30, .45, .50), (.62, .20, .10), (.35, .28, .50)]; fi = [A.uni('ficelle fil %d' % i, c, .7, .12, 220, .0010) for i, c in enumerate(C_)]; to = [A.uni('drap %d' % i, c, .85, .12, 90, .0010) for i, c in enumerate(C_)]; tab(.94, .52, .50); tab(1.30, .78, .26); tab(1.60, .82, .22); tab(1.90, .84, .20)
        for z in (1.30, 1.60, 1.90):      # les bobines, rangées par couleur
            for i, X in enumerate(ligne(.070, .08)):
                for y in (.76, .84): k = (i // 3 + int(z * 7)) % 10; A.tour('bobine', [(0, 0), (.024, 0), (.024, .006), (.012, .010), (.012, .070), (.022, .074), (.022, .080), (0, .080)], bo, (X, y, z), n=14); A.tour('fil', [(.013, .010), (.021, .016), (.022, .040), (.021, .064), (.013, .070)], fi[k], (X, y, z), n=16)
        for i, X in enumerate(ligne(.30, .20)):      # des coupons pliés, en piles, et des rouleaux debout
            if i % 3 == 2: [A.tour('rouleau', [(0, 0), (.048, 0), (.050, .01), (.050, .60), (.048, .61), (0, .61)], to[(i + j * 3) % 10], (X + (j - .5) * .11, .52, .94), (0.06, .03 * j, 0), n=22) for j in range(2)]
            else: [A.planche('coupon', (.25 - g.uniform(0, .02), .30, .034), to[(i * 3 + j) % 10], (X + g.uniform(-.006, .006), .50, .957 + j * .035), (0, 0, g.normal(0, .02)), ar=.015, jeu=.003, seg=4, coupes=8) for j in range(3 + int(g.integers(4)))]
    else:      # le tabac : pots de faience, boîtes de cigares, paquets, pipes
        fo = A.bois('fonce'); tab(.94, .50, .46, fo); tab(1.32, .82, .24, fo); tab(1.62, .84, .20, fo); tab(1.92, .84, .20, fo); C_ = [(.42, .045, .035), (.07, .12, .28), (.62, .52, .30), (.09, .22, .12), (.70, .66, .56)]; pq = [A.uni('papier paquet %d' % i, c, .5, .1, 60, .0002) for i, c in enumerate(C_)]; bl = A.uni('papier bande', (.80, .76, .64), .5, .06, 60, .0002); po = A.uni('faience pot', (.74, .70, .60), .14, .06, 30, .0002); bu = A.uni('faience bleue', (.05, .10, .28), .14, .06, 30, .0002); br = A.bois('rouge')
        for z in (1.62, 1.92):
            for i, X in enumerate(ligne(.066, .08)): k = (i // 4 + int(z * 9)) % 5; [(A.planche('paquet', (.058, .024, .088), pq[k], (X, .80 + j * .028, z + .045), ar=.0015, jeu=.0005, coupes=1), A.planche('bande', (.0586, .0246, .020), bl, (X, .80 + j * .028, z + .062), ar=.001, jeu=0, coupes=1)) for j in range(1)]
        for i, X in enumerate(ligne(.25, .18)): A.tour('pot a tabac', [(0, 0), (.058, 0), (.066, .02), (.072, .08), (.066, .14), (.054, .160), (0, .160)], po, (X, .82, 1.32), n=32); A.tour('filet', [(.0725, .070), (.0735, .078), (.0725, .090)], bu, (X, .82, 1.32), n=32); A.tour('couvercle', [(0, .158), (.060, .158), (.060, .170), (.030, .186), (.010, .192), (.016, .206), (.010, .218), (0, .220)], po, (X, .82, 1.32), n=32)
        for i, X in enumerate(ligne(.34, .22)): [A.planche('boite a cigares', (.24, .17, .050), A.bois('clair') if (i + j) % 2 else br, (X + g.uniform(-.01, .01), .56, .966 + j * .052), (0, 0, g.normal(0, .03)), ar=.003) for j in range(1 + (i % 3))]
        for i, X in enumerate(ligne(.17, .16)): c = (X, .36, .955); A.tour('fourneau', [(0, 0), (.014, .001), (.021, .012), (.022, .030), (.020, .044), (.0135, .045), (.0125, .015), (0, .012)], br, c, n=24); A.tube('tuyau', [(X + .012, .36, .966), (X + .045, .36, .970), (X + .085, .36, .985), (X + .125, .36, .992)], [.008, .006, .005, .0045], A.uni('ivoire noir', (.02, .017, .015), .2, .05, 40, .0001), 12)
Y._etalage = etalage

# ---------------------------------------------------------------- les fenêtres : une vraie vitre, un vrai voilage aux plis inégaux, la pièce sombre derrière
_fenetre = Y._fenetre
@une
def penombre(): m = N('penombre'); z = m.bruit(m.rep(), 3, 4, .6); return F_(m.fin(m.mix(z, (.010, .013, .018), (.040, .046, .055)), .8, 0, None), 'lisse', .3)
def voilage(w, h, pli=1.0):
    g = A.R; V, F = [], []; ou = g.uniform(.05, .20) * w; n, k = 61, 9; s0 = int(g.integers(9999))
    for s in (-1, 1):
        d = len(V); t = np.linspace(0, 1, n); ov = ou * g.uniform(.6, 1.4)
        for zz in np.linspace(0, 1, k):
            x0, x1 = w / 2, ov * (.75 + .25 * math.sin(PI * zz)) + .012 * math.sin(3 * zz + s0); x = x0 + (x1 - x0) * (t + .012 * np.sin(TAU * 7.5 * t + s0 + s)); y = pli * .011 * (1.15 - .35 * zz) * np.sin(TAU * 7.5 * t + s0 + s + .5 * math.sin(2.5 * zz + s)) + .004 * np.sin(TAU * 17 * t + 2 * zz + s0); V += [(s * a, b, .012 + (h - .024) * zz) for a, b in zip(x, y)]
        q = [(d + i * n + j, d + i * n + j + 1, d + (i + 1) * n + j + 1, d + (i + 1) * n + j) for i in range(k - 1) for j in range(n - 1)]; F += q if s < 0 else [f[::-1] for f in q]
    return A.maille('carreau', V, F, A.uni('voile de lin', (.62, .59, .51), .85, .08, 160, .0006, c2=(.46, .43, .37)), angle=180, alea=.5)
_lucarne, _porte = Y._lucarne, Y._porte
@une
def cathedrale():      # la petite vitre des portes : un verre martelé, on ne voit que du clair et du sombre
    m = N('cathedrale'); p = m.rep(); z = m.bruit(m.rep((3, 3, 2)), 1.6, 2, .5); g = m.bruit(p, 95, 1, .3); c = m.mix(z, (.045, .055, .060), (.20, .215, .205)); c = m.mix(m.math('MULTIPLY', m.creux(.03), .7), c, (.16, .145, .12)); return F_(m.fin(c, .10, 0, m.relief(g, .0022, .7)), 'lisse', .4)
def porte(x, w, h, c):
    d = len(A.PIECES); _porte(x, w, h, c)
    for o in A.PIECES[d:]:
        if o.name.split('.')[0] == 'carreau': o.data.materials.clear(); o.data.materials.append(cathedrale())
def lucarne(x, y, z, volet, toit): _lucarne(x, y, z + .09, volet, toit)      # l'appui passe au-dessus des tuiles
def fenetre(x, z, w, h, volet=None, fleurs=False, cadre=True):
    d = len(A.PIECES); _fenetre(x, z, w, h, volet, fleurs, cadre)
    for i, o in enumerate(A.PIECES[d:]):
        if o.name.split('.')[0] == 'carreau': o.data.materials.clear(); o.data.materials.append(penombre()); A.place(o, (0, .085 if cadre else .030, 0)); j = d + i
    r = A.place(voilage(w - .10, h - .10, 1 if cadre else .6), (x, .195 if cadre else .160, z + .05)); v = A.planche('carreau', (w - .10, .004, h - .10), A.verre('vitre', (.97, .985, .98), .015), (x, .150 if cadre else .138, z + h / 2), ar=.0005, jeu=0, coupes=1, seg=1)
    for o in (v, r): A.PIECES.remove(o); A.PIECES.insert(j, o)      # la lucarne avance ses derniers morceaux : ils restent groupés

# ---------------------------------------------------------------- les maisons mitoyennes
BL, BRUN, SAUGE = (.31, .37, .42), (.20, .12, .08), (.22, .27, .22); CLAIR, SABLE, BIS, CREME = (.70, .65, .53), (.52, .46, .37), (.58, .53, .43), (.60, .56, .47)
def maison(nom, quoi, *a, **k):
    def f():
        garde = Z.terre, Y.terre, Y.HC[0]; vt = T.vieille_tuile('maison'); Z.terre = B.terre; Y.terre = lambda t='rouge': vt; Y.HC[0] = 1.65; Y._fenetre, Y._lucarne, Y._porte = fenetre, lucarne, porte
        try: k2 = dict(k); bt = k2.pop('vitrines', None); Y.maison(*a, 'brune', boutique=[dict(b, store=Z.toile(*b['store'])) for b in bt] if bt else None, **k2)
        finally: (Z.terre, Y.terre, Y.HC[0]), Y._fenetre, Y._lucarne, Y._porte = garde, _fenetre, _lucarne, _porte
    LISTE[nom] = (f, 'maisons', quoi, None)
v = lambda x, w, c, nom, store, quoi: dict(x=x, w=w, c=c, nom=nom, store=store, quoi=quoi); P_, F2 = 'porte', 'fenetre'
maison('maison-des-commerces', 'grande maison mitoyenne de 9,80 m : boulangerie et charcuterie au rez-de-chaussée, volets gris-bleu', 9.8, CLAIR, BL, H1=3.7, H2=3.3, P=8.4, xs=(-3.4, -.4, 2.3), lucarnes=(-3.0,), chem=((-4.2, 2), (1.2, 4)), vitrines=(v(-2.5, 3.0, (.42, .40, .36), 'BOULANGERIE', ((.66, .64, .58),), 'boulangerie'), v(2.3, 2.8, (.09, .13, .22), 'CHARCUTERIE', ((.78, .68, .20),), 'boucherie')))
maison('maison-cremerie', 'maison mitoyenne de 10,80 m : crèmerie au store jaune, porte et fenêtre', 10.8, CLAIR, (.32, .38, .42), H1=3.7, H2=3.1, P=8.4, xs=(-3.9, -1.2, 1.9, 4.2), lucarnes=(1.2,), chem=((4.2, 6),), vitrines=(v(-2.2, 3.4, (.10, .15, .22), 'CRÉMERIE', ((.72, .62, .16),), 'cremerie'),), bas=((P_, 2.2), (F2, 4.2)))
maison('maison-cafe', 'maison mitoyenne de 9 m : le Café de la Halle, store rouge rayé', 9, BIS, BL, H1=3.4, H2=3.0, xs=(-2.9, 0, 2.9), chem=((2.5, 4),), vitrines=(v(0, 3.2, Z.BORDEAUX, 'CAFÉ DE LA HALLE', ((.42, .03, .03), (.70, .64, .52)), 'cafe'),))
maison('maison-mercerie', 'maison mitoyenne de 9 m : mercerie, store vert rayé', 9, SABLE, BL, H1=3.4, H2=3.0, xs=(-2.9, 0, 2.9), chem=((2.5, 4),), vitrines=(v(0, 3.2, (.08, .16, .12), 'MERCERIE', ((.04, .16, .08), (.70, .64, .52)), 'mercerie'),))
maison('maison-tabac', 'maison mitoyenne de 9 m : tabac, store rouge rayé', 9, CREME, BL, H1=3.4, H2=3.0, xs=(-2.9, 0, 2.9), chem=((-2.5, 3),), vitrines=(v(0, 3.2, (.15, .20, .26), 'TABAC', ((.40, .05, .04), (.70, .64, .52)), 'tabac'),))
maison('maison-volets-bruns', 'maison mitoyenne de 8,40 m, enduit terre, volets bruns', 8.4, (.50, .43, .34), BRUN, H1=3.5, H2=2.9, P=8.4, xs=(-2.6, .4, 2.7), chem=((-3.3, 4),), bas=((P_, .4), (F2, -2.6), (F2, 2.7)))
maison('maison-volets-sauge', 'maison mitoyenne de 9 m, enduit crème, volets vert sauge, deux lucarnes', 9, CREME, SAUGE, H1=3.5, H2=3.1, xs=(-2.6, 0, 2.6), lucarnes=(-1.4, 1.4), chem=((-2.5, 3),), bas=((F2, -2.6), (P_, 0), (F2, 2.6)))
maison('maison-volets-bleus', 'maison mitoyenne de 9 m, enduit clair, volets gris-bleu, une lucarne', 9, CLAIR, BL, H1=3.7, H2=3.2, P=8.4, xs=(-2.9, .1, 3.0), lucarnes=(1.5,), chem=((-3.4, 3),), bas=((P_, .1), (F2, -2.9), (F2, 3.0)))
maison('maison-longue', 'longue maison basse de 12 m, volets gris-bleu', 12, (.55, .50, .41), BL, xs=(-4, 0, 4), chem=((3.5, 4),), bas=((F2, -4), (P_, 0), (F2, 4)))
