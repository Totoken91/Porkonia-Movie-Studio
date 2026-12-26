"""Le coin cheminée de la vieille taverne.
BIB=<dossier bibliotheque-3d> python coin.py coin.blend [finesse]     finesse : 1 (final), 2 et plus pour un essai rapide"""
import os, sys, math, time
import numpy as np
import bpy
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.environ['BIB']]
import charger as B
from kit import *

sortie, fin = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
R = np.random.default_rng(11)
IM = ICI + '/img/'
PAS = .006 * fin
t0 = time.time()
def dit(x): print(f'{time.time() - t0:5.0f} s  {x}', flush=True)

# ------------------------------------------------------------------ les matières
POUTRE = mat_bois('vieille poutre', lin('#50341f'), lin('#9a6a42'), lin('#bd9168'), .62, .12)
SOL = mat_bois('plancher usé', lin('#4a2f1b'), lin('#9c6f48'), lin('#c09a70'), .52, .22)
TABLE = mat_bois('table grasse', lin('#4a2a17'), lin('#a56d40'), lin('#cda270'), .42, .22)
CHARBON = mat_bois('bûche brûlée', lin('#080504'), lin('#1d1510'), lin('#2e241d'), .95)
DOUVE = mat_bois('douves', lin('#4a2e19'), lin('#a87748'), lin('#c39a6a'), .60, .10)
BUCHE = mat_bois('bûche fendue', lin('#6b4a2c'), lin('#b98f5c'), lin('#c9a478'), .85)
ECORCE = mat_bois('écorce', lin('#140e09'), lin('#3f3125'), lin('#5f4f3e'), .92)
PIERRE = mat_mineral('pierre et enduit')
FER = mat_metal('fer noir', lin('#3a3633'), .35, .5, sale=.7)
FERR = mat_metal('fer rouillé', lin('#4a4440'), .75, .6)
FONTE = mat_simple('fonte', lin('#1a1614'), .55, bosses=.002, freq=30, metal=.4)
CUIVRE = mat_metal('cuivre', lin('#c46a3c'), 0, .30, lin('#3f6b58') * .7)
LAITON = mat_metal('laiton', lin('#b98a3c'), 0, .30)
ETAIN = mat_metal('étain', lin('#8f8c86'), 0, .38)
CIRE = mat_simple('cire', lin('#e6d2a4'), .45, sss=.5, bosses=.0015, freq=40, varie=.18)
GRES = mat_points('grès', .30, .5)
CORDE = mat_simple('ficelle', lin('#a3835a'), .95, bosses=.001, freq=400, varie=.7)
NOIR = mat_simple('noir de fumée', lin('#0c0806'), .95)
FLAMME = mat_lueur('flamme', (1, .50, .13), 38)

# ------------------------------------------------------------------ murs
def mur(nom, us, vs, place, couvre, suie, g, trou=None, lattis=None, brique=False, bas=0.0, force=1.0):
    """us, vs : les deux axes (m) ; place(u, v) rend points et normales ; couvre(u, v) > 0 : l'enduit tient encore."""
    U, V = np.meshgrid(us, vs)
    P = p3(U, V, g * 3.7)
    if brique:
        dj, num, a, b = moellons(U, V, g, (.062, .068), (.19, .23), .006)
    else:
        dj, num, a, b = moellons(U, V, g)
    n = num.max() + 1
    f2, f9, f30 = fbm(P, 2.2, g + 1), fbm(P, 9, g + 2), fbm(P, 34, g + 3, 3)
    k = .35 if brique else 1
    haut = R.uniform(.020, .062, n)[num] * (.5 if brique else 1)
    nu = lisse(dj, -.003, .026 * (.5 if brique else 1)) ** .75 * haut + (a * R.normal(0, .009, n)[num] + b * R.normal(0, .009, n)[num]) * lisse(dj, 0, .03) * k + (.007 * f9 + .003 * f30) * k
    creux = lisse(dj, .020, -.004)
    joint = .010 + .007 * f9 + .003 * f30 - .012 * lisse(f2, .2, .8)
    h = np.maximum(nu, joint)
    tons = np.array([lin(c) for c in (('#7d452e', '#8a5236', '#6b3a28', '#94603f') if brique else ('#8d7e63', '#a08d6c', '#756b5a', '#a38a62', '#6a6257', '#8f7a5c'))])
    col = tons[R.integers(0, len(tons), n)][num] * R.uniform(.72, 1.18, n)[num][..., None] * (1 + .35 * f9 + .22 * f30)[..., None]
    col = col * (1 - .72 * creux)[..., None]
    if lattis is not None:
        L = lattis(U, V)
        i = np.floor(V / .042); ph = V / .042 - i
        w = .022 * np.sqrt(np.clip(1 - ((ph - .5) / .36) ** 2, 0, 1)) + .004 * bruit(p3(U * 2, i, 1), 1, g) + .002 * bruit(p3(U * 6, V * 90, 1), 1, g + 4)
        boue = lisse(fbm(P, 5, g + 11), .05, .35)
        hl = np.maximum(w, .004 + .018 * boue + .004 * f30)
        cl = np.where((w > .004 + .018 * boue)[..., None], lin('#7a5634') * (1 + .5 * bruit(p3(U * 5, V * 160, 2), 1, g))[..., None] * (.25 + .75 * lisse(w, .0, .015))[..., None], lin('#6f5638') * (1 + .4 * f30)[..., None])
        h = np.where(L, hl, h); col = np.where(L[..., None], cl, col)
    c = couvre(U, V) + .34 * fbm(P, 1.5, g + 7) + .10 * fbm(P, 7, g + 8) + .03 * f30
    fi = fissures(U, V, g + 9)
    fi2 = fissures(U, V, g + 10, .28, .0022) * lisse(c, .5, .1)
    he = .058 * (.55 if brique else 1) + .017 * fbm(P, 1.3, g + 12, 3) + .004 * fbm(P, 6, g + 13) + .0014 * f30
    e = lisse(c, 0, .035)
    h0 = h
    h = h + (np.maximum(he, h + .005) - h) * e - (.011 * fi + .007 * fi2) * e
    jus = lisse(fbm(p3(U * 5, V * .7, g), 1.2, g + 14), .05, .65)                      # coulures
    enduit = lin('#b3a283') * (1 + .20 * f2 + .16 * f9 + .08 * f30)[..., None]
    enduit = enduit * (1 - .50 * jus)[..., None] * (1 - .75 * np.maximum(fi, .8 * fi2))[..., None]
    enduit = enduit * (1 - .35 * lisse(fbm(P, 3.1, g + 15), .15, .6))[..., None]
    enduit = np.where((np.exp(-((c - .02) / .035) ** 2) > .35)[..., None], enduit * 1.18, enduit)      # cassure fraîche
    col = col * (1 - e)[..., None] + enduit * e[..., None]
    x = np.exp(-((V - 1.02 - .1 * f2) / .20) ** 2) * .38 * (bas == 0)                      # la bande où l'on s'appuie
    x = np.maximum(x, lisse(V + .18 * f2, .42, .02) * .6)
    col = col * (1 - x[..., None] * np.array([.75, .85, 1.0]))
    s = np.clip(suie(U, V) * (1 + .55 * f2 + .25 * f9), 0, .97)[..., None]
    col = col * (1 - s) + lin('#0b0705') * s
    p, N = place(U, V)
    v = (p + N * (h * force)[..., None]).reshape(-1, 3)
    q = quads(*U.shape)
    if trou is not None:
        t = trou(U, V).ravel()
        q = q[~t[q].all(1)]
    z = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 0]])
    if (z * N.reshape(-1, 3)[q[:, 0]]).sum() < 0:
        q = q[:, ::-1]
    return maillage(nom, v, q, PIERRE, dict(coul=np.clip(col, 0, 1).reshape(-1, 3), rug=np.clip(.86 - .25 * s[..., 0], .3, 1).ravel()))

XF, XA, AL, AN = 1.70, 3.28, .43, 1.00       # cheminée ; alcôve : axe, demi-largeur, naissance de l'arc
arche = lambda u, v, m=0: (np.abs(u - XA) < AL + m) & (v < AN + np.sqrt(np.clip((AL + m) ** 2 - (u - XA) ** 2, 0, None)))
fumee = lambda u, v: 1.25 * (np.abs(u - XF) < .72) * (v < 1.3) * lisse(v, -.2, .25) + .95 * np.exp(-((u - XF) / .75) ** 2) * lisse(v, .1, .5) + .55 * lisse(v, 1.7, 2.5) + .0 * u
def fond(u, v): return p3(u, 4.0, v), np.broadcast_to([0, -1.0, 0], (*u.shape, 3))
def couv_fond(u, v):
    g = np.where(u < .75, .55 - 1.5 * np.exp(-(((u + .12) / .30) ** 2 + ((v - 1.62) / .26) ** 2)) - 1.2 * np.exp(-(((u + 1.1) / .25) ** 2 + ((v - 1.0) / .2) ** 2)), -.25 + .62 * lisse(v, 1.25, 2.1))
    return g - 1.6 * lisse(v, .75, .55) - .5 * np.exp(-((u - XA) / .75) ** 2) * lisse(v, 1.9, 1.5)
mur('mur du fond', np.arange(-2.3, 4.02, PAS), np.arange(-.03, 2.52, PAS), fond, couv_fond, fumee, 3, lambda u, v: arche(u, v, .05),
    lambda u, v: (u < .72) & (v > .66))
fu, fv = (1.62, 2.52), (.88, 1.72)             # la fenêtre (y, z)
def droite(u, v): return p3(4.0, u, v), np.broadcast_to([-1.0, 0, 0], (*u.shape, 3))
mur('mur de droite', np.arange(-2.2, 4.0, PAS), np.arange(-.03, 2.52, PAS), droite,
    lambda u, v: .30 - 1.1 * np.exp(-(((u - 3.1) / .5) ** 2 + ((v - 1.2) / .5) ** 2)) - 1.0 * np.exp(-(((u - 1.05) / .32) ** 2 + ((v - 1.25) / .4) ** 2)) - .9 * lisse(v, .55, .3),
    lambda u, v: .5 * lisse(v, 1.75, 2.5) + .35 * np.exp(-((u - 4) / .4) ** 2), 21, lambda u, v: (u > fu[0]) & (u < fu[1]) & (v > fv[0]) & (v < fv[1]))
dit('murs')

# l'alcôve du fût
la = np.r_[0, AN, AN + math.pi * AL, 2 * AN + math.pi * AL]
def berceau(u, v):
    a = np.clip((u - AN) / AL, 0, math.pi)
    x = np.where(u < AN, -AL, np.where(u > la[2], AL, -AL * np.cos(a))); z = np.where(u < AN, u, np.where(u > la[2], la[3] - u, AN + AL * np.sin(a)))
    n = np.stack([np.where(u < AN, 1.0, np.where(u > la[2], -1.0, np.cos(a))), 0 * a, np.where((u < AN) | (u > la[2]), 0.0, -np.sin(a))], -1)
    return p3(XA + x * 1.04, 3.99 + v, z), n
mur("berceau de l'alcôve", np.arange(0, la[3], PAS * 1.3), np.arange(0, .95, PAS * 1.3), berceau, lambda u, v: -2 + 0 * u, lambda u, v: .35 + .3 * lisse(v, .2, .9), 31, bas=1)
mur("fond de l'alcôve", np.arange(XA - .6, XA + .6, PAS * 1.3), np.arange(0, 1.6, PAS * 1.3), lambda u, v: (p3(u, 4.90, v), np.broadcast_to([0, -1.0, 0], (*u.shape, 3))), lambda u, v: -2 + 0 * u, lambda u, v: .35 + 0 * u, 32, bas=1)
blanc = lin('#a3906c')
for i in range(9):                              # claveaux
    a = math.pi * (i + .5) / 9; r = AL + .115; l = R.uniform(.22, .27) if i != 4 else .31
    k = (AL - .02 + l / 2) if i != 4 else AL + .14
    def coin_(v, l=l): v = v.copy(); v[:, 2] *= 1 + v[:, 0] / l * .30; return v
    bloc('claveau', l, .40, math.pi * AL / 9 * 1.17, (XA + k * math.cos(a), 4.07, AN + k * math.sin(a)), (0, -math.degrees(a), 0), PIERRE, blanc, .018, .008 * fin, .008, .12, forme=coin_)
for c in (-1, 1):                               # piédroits
    z = 0
    for j in range(5):
        l, hh = (.30, .20)[j % 2], AN / 5
        if c > 0: l = min(l, 4.0 - XA - AL + .02)
        bloc('piédroit', l, .42, hh * .985, (XA + c * (AL + l / 2 - .015), 4.065, z + hh / 2), (R.normal(0, .5), R.normal(0, .5), R.normal(0, 1)), PIERRE, blanc, .018, .008 * fin, .008, .08); z += hh

# ------------------------------------------------------------------ la cheminée
suif = lin('#8a7a62')
for c in (-1, 1):
    z = 0
    for j, hh in enumerate((.27, .22, .25, .21, .20)):
        bloc('jambage', .31 + R.uniform(-.015, .03), .84, hh * .985, (XF + c * .80, 3.57 + R.uniform(-.015, .015), z + hh / 2), (0, 0, R.normal(0, .8)), PIERRE, suif, .024, .009 * fin, .012, .25 + .1 * j); z += hh
    bloc('corbeau', .27, .30, .15, (XF + c * .80, 3.10, 1.20), (0, 0, R.normal(0, 2)), PIERRE, suif, .04, .008 * fin, .012, .35)
bois('manteau', 2.28, .34, .29, (XF, 3.05, 1.41), (0, -1.0, .6), POUTRE, .009 * fin, .008 * fin, .03, .006, 9, -.035, .05, .012, sale=.25, teinte=.9, graine=501)
for x, l, h in ((1.13, .62, .11), (1.75, .60, .12), (2.33, .55, .105)):
    bloc('pierre du foyer', l, .46, h, (x, 2.97, h / 2), (R.normal(0, .8), R.normal(0, .8), R.normal(0, 1.2)), PIERRE, suif * .8, .03, .009 * fin, .010, .30)
def hotte(u, v):
    t = (v - 1.5) / 1.0; w, d = 1.02 - .30 * t, .82 - .20 * t
    P = np.stack([-w + 0 * u, 0 * u, 0 * u], -1); L = 2 * d + 2 * w; s = u * L
    # contour arrondi : gauche, face, droite
    def pt(s):
        x = np.where(s < d, -w, np.where(s > d + 2 * w, w, s - d - w)); y = np.where(s < d, -s, np.where(s > d + 2 * w, -(L - s), -d)); return np.stack([x, y], -1)
    q = sum(pt(np.clip(s + e, 0, L)) for e in np.linspace(-.09, .09, 13)) / 13; a = sum(pt(np.clip(s + e + .01, 0, L)) - pt(np.clip(s + e - .01, 0, L)) for e in np.linspace(-.09, .09, 13))
    n = np.stack([a[..., 1], -a[..., 0]], -1); n = -n / (np.linalg.norm(n, axis=-1)[..., None] + 1e-9); n = n * np.sign((n * (q - [0, -.3])).sum(-1))[..., None]
    return p3(XF + q[..., 0], 4.0 + q[..., 1], v), np.concatenate([n, .22 + 0 * n[..., :1]], -1)
mur('hotte', np.linspace(0, 1, int(3.5 / PAS)), np.arange(1.52, 2.5, PAS), hotte, lambda u, v: .52 - 1.25 * np.exp(-(((u - .36) / .07) ** 2 + ((v - 2.02) / .20) ** 2)) - 1.0 * np.exp(-(((u - .70) / .05) ** 2 + ((v - 1.66) / .13) ** 2)),
    lambda u, v: .80 * np.exp(-((u - .53) / .17) ** 2) * lisse(v, 2.45, 1.5) + .4 * lisse(v, 1.9, 2.5), 41, brique=True, bas=1)
dit('cheminée')
# le foyer : cendres, chenets, bûches, braises
x, y = np.meshgrid(np.arange(1.0, 2.4, .010 * fin), np.arange(3.0, 4.0, .010 * fin)); P = p3(x, y, 1)
h = .105 + .05 * np.exp(-(((x - XF) / .36) ** 2 + ((y - 3.62) / .2) ** 2)) + .014 * fbm(P, 6, 2) + .008 * fbm(P, 26, 3); h = np.where(y < 3.16, np.minimum(h, .05), h)
gr = lin('#8c8378') * (1 + .5 * fbm(P, 12, 4))[..., None]; k = lisse(fbm(P, 9, 6), .1, .5)[..., None]; gr = gr * (1 - .85 * k)
maillage('cendres', p3(x, y, h).reshape(-1, 3), quads(*x.shape), PIERRE, dict(coul=np.clip(gr, 0, 1).reshape(-1, 3), rug=np.full(x.size, .95)))
m, T, b = __import__('kit')._arbre('braise'); K = Noeuds(T); o_ = K.objet(); n1 = K.bruit(o_, 26, 5, .65); n2 = K.bruit(o_, 90, 3)
K.L.new(K.mel(K.rampe(n2, (.4, 0), (.6, 1)), lin('#0b0706'), lin('#5b5450')), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95
K.L.new(K.rampe(n1, (.50, (0, 0, 0)), (.58, (.70, .07, .002)), (.72, (1, .33, .02))), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.5; K.L.new(K.relief(n1, .008), b.inputs['Normal']); BRAISE = m
for i in range(46):
    a, r = R.uniform(0, TAU), R.uniform(0, 1) ** .6; bloc('tison', R.uniform(.03, .08), R.uniform(.025, .05), R.uniform(.02, .045), (XF + .33 * r * math.cos(a), 3.60 + .16 * r * math.sin(a), .165 + .02 * R.uniform()), tuple(R.uniform(0, 180, 3)), BRAISE, r=.010, pas=.007 * fin, rude=.006)
def buche(p, L, r, rot, mat, sale=0.0, fend=5):
    return bois('bûche', L, 2 * r, 2 * r * R.uniform(.8, 1), p, rot, mat, .012 * fin, .010 * fin, r * .82, .004, fend, R.uniform(-.02, .02), .2, .014, sale=sale)
buche((XF - .02, 3.70, .27), .82, .070, (0, 3, 4), CHARBON); buche((XF + .04, 3.55, .26), .74, .062, (0, -4, -7), CHARBON); buche((XF, 3.63, .375), .66, .060, (0, 9, 16), CHARBON)
buche((XF - .10, 3.60, .25), .5, .05, (0, 0, 50), BRAISE, 0); buche((XF + .15, 3.62, .30), .42, .045, (0, 24, -40), BRAISE, 0)
for c in (-1, 1):                               # chenets
    x = XF + c * .37
    cordon('chenet', courbe([(x, 3.95, .20), (x, 3.40, .20), (x, 3.32, .21), (x, 3.31, .45)], 8), .014, FONTE); tourne('pomme', [(0, 0), (.020, .004), (.012, .02), (.032, .045), (.036, .065), (.022, .092), (0, .10)], 20, LAITON, pos=(x, 3.31, .44)); cordon('pied', courbe([(x - .09, 3.29, .115), (x - .05, 3.30, .16), (x, 3.31, .20), (x + .05, 3.30, .16), (x + .09, 3.29, .115)], 6), .012, FONTE)
# plaque de fonte au porc couronné
feuille('plaque de fonte', .72, .56, FONTE, (XF, 3.90, .52), n=60, f=lambda x, z: .02 + .012 * (np.maximum(np.abs(x) / .36, np.abs(z) / .28) > .88)); feuille('porc de la plaque', .44, .44, mat_image('porc de fonte', IM + 'marque.png', .5, True), (XF, 3.872, .54), n=2)
# crémaillère et chaudron
xc = XF - .16
for i in range(11):
    a = np.linspace(0, TAU, 13); z = 1.42 - i * .052; e = np.stack([.016 * np.cos(a), 0 * a, .032 * np.sin(a)], -1)
    if i % 2: e = e[:, [1, 0, 2]]
    cordon('maillon', e + [xc, 3.56, z], .0050, FER, 6, bouts=False)
cordon('anse', courbe([(xc - .165, 3.56, .72), (xc - .13, 3.56, .82), (xc, 3.56, .875), (xc + .13, 3.56, .82), (xc + .165, 3.56, .72)], 8), .007, FER)
tourne('chaudron', [(0, .0), (.09, .012), (.155, .06), (.178, .13), (.165, .20), (.150, .225), (.172, .245), (.172, .255), (.150, .250), (.140, .22), (.155, .13), (.13, .06), (0, .05)], 56, FER, pos=(xc, 3.56, .485)); tourne('potée', [(0, .19), (.1, .193), (.145, .19)], 40, mat_simple('potée', lin('#7a3c12'), .2, bosses=.006, freq=30), pos=(xc, 3.56, .485))
cordon('louche', courbe([(xc + .05, 3.52, .70), (xc + .13, 3.44, .86), (xc + .19, 3.38, 1.0)], 8), .006, ETAIN)

# les flammes : un volume qui rayonne
def flammes(c, d):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = d; o.name = 'flammes'; m = bpy.data.materials.new('feu'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); K = Noeuds(T); q = K.objet(); s = K.N.new('ShaderNodeSeparateXYZ'); K.L.new(q, s.inputs[0]); x, y, z = s.outputs
    h = K.m('ADD', z, .5); w1 = K.bruit(K.ech(q, (4.0, 2.5, 2.6)), 1, 3, .5); w2 = K.bruit(K.ech(q, (11, 6, 5.5)), 1, 2, .5); f = None
    dec = K.m('ADD', K.m('MULTIPLY', K.m('SUBTRACT', w1, .5), K.m('MULTIPLY', h, .62)), K.m('MULTIPLY', K.m('SUBTRACT', w2, .5), K.m('MULTIPLY', h, .22)))
    for cx, cy, ht, la in ((-.30, .02, .52, .085), (-.17, -.10, .78, .10), (-.02, .08, .97, .115), (.10, -.12, .66, .095), (.21, .05, .84, .10), (.33, -.03, .44, .08)):
        t = K.m('DIVIDE', h, ht); u = K.m('SUBTRACT', 1.0, t); gros = K.m('MULTIPLY', K.m('POWER', K.m('MAXIMUM', u, 0.0), .75), la)      # pointue en haut
        d = K.m('SQRT', K.m('ADD', K.m('POWER', K.m('SUBTRACT', K.m('ADD', x, dec), cx), 2), K.m('POWER', K.m('MULTIPLY', K.m('SUBTRACT', K.m('ADD', y, dec), cy), .55), 2)))
        g_ = K.m('SUBTRACT', 1.0, K.m('DIVIDE', d, K.m('MAXIMUM', gros, .0005))); f = g_ if f is None else K.m('MAXIMUM', f, g_)
    n = K.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; K.L.new(f, n.inputs[0]); n.inputs[1].default_value = 0; n.inputs[2].default_value = .75; f = n.outputs[0]
    c = K.rampe(f, (.0, (.9, .10, .003)), (.45, (1, .27, .015)), (1, (1, .58, .10))); e = K.N.new('ShaderNodeEmission'); K.L.new(c, e.inputs[0]); K.L.new(K.m('MULTIPLY', f, 42), e.inputs[1]); K.L.new(e.outputs[0], K.N.new('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m); return o
flammes((XF + .03, 3.62, .62), (.82, .42, .80))
dit('feu')

# ------------------------------------------------------------------ charpente
for y, z in ((2.15, 2.18), (.30, 2.20), (-1.7, 2.2)):
    bois('poutre maîtresse', 6.5, .25, .27, (.95, y, z), (0, 0, R.normal(0, .3)), POUTRE, .011 * fin, .009 * fin, .032, .0075, 16, .035, .06, .014, sale=.30, teinte=.95)
for x in np.arange(-2.15, 4.0, .43):
    if abs(x - XF) < .75: L, y = 5.3, .60
    else: L, y = 6.2, .95
    bois('solive', L, .115 + R.uniform(-.015, .02), .13, (x + R.normal(0, .02), y, 2.375), (0, 0, 90 + R.normal(0, .5)), POUTRE, .016 * fin, .010 * fin, .02, .005, 6, .015, .1, .010, sale=.40, teinte=.8)
y = -2.2
while y < 4.05:
    w = R.uniform(.16, .27); bois('plafond', 6.4, w - R.uniform(.004, .012), .03, (.95, y + w / 2, 2.455 + R.uniform(0, .008)), (R.normal(0, .8), 0, 0), POUTRE, .03 * fin, .018 * fin, .006, 0, 3, .006, 0, .004, sale=.5, teinte=.8); y += w
xp = .34
bois('poteau', 2.02, .235, .23, (xp, 2.15, 1.08), (0, -90, 14), POUTRE, .009 * fin, .008 * fin, .035, .009, 14, .035, .10, .014, teinte=1.05, graine=77); bloc('dé de pierre', .37, .36, .20, (xp, 2.15, .08), (0, 0, 12), PIERRE, suif * .8, .035, .008 * fin, .012)
for c in (-1, 1):
    def arc(v, c=c): v = v.copy(); v[:, 2] += .10 * (1 - (v[:, 0] / .42) ** 2) * -1; return v
    bois('aisselier', .82, .12, .15, (xp + c * .33, 2.15, 1.80), (0, -47 if c > 0 else -133, 0), POUTRE, .010 * fin, .008 * fin, .022, .006, 5, 0, .05, .008, forme=arc)
for x, z0, z1, rx in ((-1.62, .6, 2.4, 1), (-.62, .6, 2.4, -1.5), (.46, .6, 2.4, 1.2)):
    bois('colombe', z1 - z0, .17, .13, (x, 3.95, (z0 + z1) / 2), (0, -90 + rx, 0), POUTRE, .010 * fin, .008 * fin, .025, .007, 7, .02, .08, .010, sale=.1)
bois('sablière', 3.1, .17, .15, (-.80, 3.93, .61), (0, .6, 0), POUTRE, .010 * fin, .008 * fin, .028, .007, 8, .015, .05, .010, sale=.15); bois('écharpe', 1.55, .12, .14, (-1.12, 3.955, 1.42), (0, -62, 0), POUTRE, .010 * fin, .008 * fin, .022, .006, 5, .03, .05, .010)
dit('charpente')

# ------------------------------------------------------------------ le sol
x, y = np.meshgrid(np.arange(-2.3, 4.05, PAS * .95), np.arange(-2.2, 4.95, PAS * .95)); P = p3(x, y, 2)
dj, num, (dx) = dalles(x, y, 6, .46, .06); n = num.max() + 1; f2, f9, f30 = fbm(P, 1.6, 1), fbm(P, 9, 2), fbm(P, 36, 3, 3)
h = R.uniform(-.008, .010, n)[num] + (dx * R.normal(0, .020, (n, 2))[num]).sum(-1) + .006 * f2 + .0035 * f9 + .0014 * f30
h = h - .005 * lisse(fbm(P, 5.5, 8, 3), .25, .4) * R.integers(0, 2, n)[num]                     # la pierre qui s'est délitée
pas_ = np.exp(-((x - .55 - .5 * np.sin(y * .9)) / .55) ** 2)                                  # là où tout le monde passe
h = h - .010 * pas_ * lisse(dj, 0, .12)
bord = lisse(dj, .001, .020); fe = fissures(x, y, 15, .9, .0025) * (R.uniform(size=n) < .35)[num]
terre = -.016 + .004 * f9 + .003 * f30; h = np.maximum(terre, h * bord + (1 - bord) * -.022) - .006 * fe * bord
tons = np.array([lin(c) for c in ('#5a4f43', '#6b5d4c', '#4d463f', '#75654f', '#5f5a52', '#504338')]); col = tons[R.integers(0, 6, n)][num] * R.uniform(.75, 1.2, n)[num][..., None] * (1 + .35 * f9 + .2 * f30 + .15 * f2)[..., None] * (1 + .35 * pas_)[..., None]
j = lisse(dj, .014, .002)[..., None]; col = col * (1 - j) + lin('#1b130c') * (1 + .5 * f30)[..., None] * j; col *= (1 - .8 * fe)[..., None]
tch = lisse(fbm(P, 2.6, 30, 4), .22, .42)[..., None] * .5; col *= 1 - tch
rug = .60 - .26 * pas_ * (1 - j[..., 0]) + .30 * j[..., 0] + .12 * f9 - .1 * tch[..., 0]
s = .85 * np.exp(-(((x - XF) / .95) ** 2 + ((y - 2.85) / .42) ** 2)); s = np.clip(s * (1 + .8 * f9), 0, .92)[..., None]; col = col * (1 - s) + lin('#1a1512') * s; rug = rug + .3 * s[..., 0]
def flaque(cx, cy, r, niv, c, g):                                                            # la bière renversée suit les creux
    global h, col, rug
    d = np.hypot((x - cx) / r, (y - cy) / (r * .62)) + .55 * fbm(P, 3.2, g) + .12 * f9; m = lisse(d, .82, .74) * lisse(niv - h, -.001, .0015); h = h * (1 - m) + niv * m; col = col * (1 - .62 * m[..., None]) + c * .30 * m[..., None]; rug = rug * (1 - m) + .035 * m; k = np.exp(-((d - .80) / .05) ** 2) * .5; col = col * (1 - k)[..., None]
flaque(.42, .30, .46, .0015, lin('#5a2c08'), 50); flaque(1.9, 2.05, .26, .000, lin('#3a1d08'), 51)
for _ in range(26):                                                                       # ronds et gouttes
    cx, cy, r = R.uniform(-.8, 2.7), R.uniform(-.8, 2.8), R.uniform(.015, .06); m = lisse(np.hypot(x - cx, y - cy) + .012 * f9, r, r * .8); col *= (1 - .45 * m)[..., None]; rug = rug - .25 * m
maillage('dallage', p3(x, y, h).reshape(-1, 3), quads(*x.shape), PIERRE, dict(coul=np.clip(col, 0, 1).reshape(-1, 3), rug=np.clip(rug, .03, 1).ravel()))
sol = lambda a, b_: float(h[np.clip(int((b_ + 2.2) / (PAS * .95)), 0, h.shape[0] - 1), np.clip(int((a + 2.3) / (PAS * .95)), 0, h.shape[1] - 1)])
# l'estrade sous la fenêtre
ZE = .185; xe = 2.86
clou = tourne('clou', [(0, .0025), (.005, .002), (.007, 0)], 10, FER); clou.location = (0, 0, -5)
def clouer(p, rot=(0, 0, 0)): o = clou.copy(); S.collection.objects.link(o); o.location = p; o.rotation_euler = [math.radians(a) for a in rot]; return o
for i in range(6):
    w = .195; X = xe + (i + .5) * w; bois('estrade', 2.52, w - R.uniform(.007, .014), .045, (X, 1.80 + R.normal(0, .012), ZE - .022 + R.uniform(-.004, .004)), (R.normal(0, 1.0), 0, 90 + R.normal(0, .25)), SOL, .009 * fin, .007 * fin, .010, 0, 5, R.uniform(-.004, .006), .02, .003, .012, graine=300 + i, teinte=R.uniform(.8, 1.2))
    for yy in (.60, 1.75, 3.0):
        for q in (-.05, .055): clouer((X + q, yy + R.normal(0, .01), ZE + .0005))
bois('nez de l’estrade', 2.58, .10, .19, (xe - .035, 1.80, .085), (0, 0, 90), SOL, .008 * fin, .007 * fin, .022, .004, 7, 0, .02, .006, .010, teinte=.85); bois('bout de l’estrade', 1.22, .08, .15, (3.42, .545, .075), (0, 0, 0), SOL, .009 * fin, .008 * fin, .015, .003, 4, 0, .02, .006, teinte=.8)
feuille('rustine de tôle', .24, .17, FERR, (3.22, .95, ZE + .003), (-90, 0, 8), 24, lambda x, z: .002 + .0015 * np.sin(x * 40) * np.sin(z * 33))
for a in (-.10, -.03, .04, .105):
    for c in (-.072, .072): clouer((3.22 + a, .95 + c + a * .14, ZE + .005))
dit('sol')

# ------------------------------------------------------------------ la fenêtre
yc, zc = sum(fu) / 2, sum(fv) / 2
bois('linteau', 1.24, .20, .19, (4.06, yc, fv[1] + .07), (0, 1, 90), POUTRE, .009 * fin, .008 * fin, .025, .008, 8, .015, .04, .010); bloc('appui', .98, .46, .09, (4.12, yc, fv[0] - .025), (0, 0, 90), PIERRE, suif, .02, .008 * fin, .008)
for c in (-1, 1): bloc('tableau', .42, .07, .90, (4.18, yc + c * .455, zc), (0, 0, c * 7), PIERRE, lin('#b09468'), .012, .009 * fin, .009)
for c in (-1, 0, 1): bois('montant', .86, .045 + .015 * abs(c), .05, (4.30, yc + c * .40, zc), (0, -90, 0), SOL, .009 * fin, .007 * fin, .006, 0, 2, 0, 0, .003, teinte=.7)
for z, w in ((fv[0] + .04, .06), (zc - .10, .028), (zc + .14, .028), (fv[1] - .05, .06)): bois('traverse', .84, .045, w, (4.30, yc, z), (0, 0, 90), SOL, .009 * fin, .007 * fin, .005, 0, 1, 0, 0, .002, teinte=.7)
m, T, b = __import__('kit')._arbre('vitre'); K = Noeuds(T); b.inputs['Base Color'].default_value = (.55, .68, .72, 1); b.inputs['Roughness'].default_value = .12; b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.2; K.L.new(K.relief(K.bruit(K.objet(), 9, 3), .02), b.inputs['Normal'])
feuille('vitres', .80, .80, m, (4.31, yc, zc), (0, 0, -90), 2); m = mat_lueur('soir', (.10, .20, .52), 1.1); feuille('dehors', 5, 4, m, (4.75, yc + .6, zc), (0, 0, -90), 2)
cordon('tringle', [(4.20, fu[0] - .02, zc + .06), (4.20, yc, zc + .052), (4.20, fu[1] + .02, zc + .06)], .005, LAITON)
for c in (-1, 1): feuille('rideau', .42, .44, mat_image('dentelle', IM + 'dentelle.png', .9, True), (4.20, yc + c * .215, zc - .165), (0, 0, -90), 60, lambda x, z, c=c: .018 * np.sin(x * 62 + c) * (1 - z * .7) + .006 * np.sin(x * 25))

# ------------------------------------------------------------------ meubles
def plateau(L, W, H, p, lac, n, mat, g, epais=.055, bord=.24):
    """Une table de planches sur deux tréteaux."""
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); l = lambda a, b_, z: (p[0] + a * c - b_ * s, p[1] + a * s + b_ * c, p[2] + z)
    w = W / n
    for i in range(n): bois('plateau', L + R.uniform(-.03, .03), w - R.uniform(.003, .008), epais, l(R.normal(0, .008), (i - (n - 1) / 2) * w, H - epais / 2 + R.uniform(-.002, .002)), (R.normal(0, .6), 0, lac), mat, .007 * fin, .006 * fin, .012, .0015, 6, R.uniform(0, .004), .015, .003, .009, eclats=1.0, graine=g + i, teinte=R.uniform(.85, 1.15))
    for a in (-1, 1):
        x = a * (L / 2 - bord); bois('semelle', W * .92, .10, .07, l(x, 0, .035), (0, 0, lac + 90), mat, .010 * fin, .008 * fin, .02, .005, 3, 0, 0, .006, teinte=.7); bois('chapeau', W * .86, .08, .06, l(x, 0, H - epais - .03), (0, 0, lac + 90), mat, .010 * fin, .008 * fin, .012, .004, 3, 0, 0, .004, teinte=.7)
        for k in (-1, 1): bois('jambe', H - .16, .085, .075, l(x, k * W * .19, (H - epais) / 2), (0, -90 + 0, lac + 90) if False else (k * 13, -90, lac), mat, .010 * fin, .008 * fin, .018, .006, 3, 0, .1, .006, teinte=.75)
    bois('entretoise', L - bord * 1.5, .05, .085, l(0, 0, H * .36), (0, 0, lac), mat, .010 * fin, .008 * fin, .012, .005, 3, .012, .05, .006, teinte=.75); return l
def banc(L, p, lac, g, rot=0):
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); l = lambda a, b_, z: (p[0] + a * c - b_ * s, p[1] + a * s + b_ * c, p[2] + z)
    bois('assise', L, .27, .065, l(0, 0, .335), (0, 0, lac), TABLE, .008 * fin, .007 * fin, .024, .005, 6, .010, .03, .008, .014, eclats=1.2, graine=g)
    for a in (-1, 1):
        for b_ in (-1, 1): bois('pied', .34, .055, .055, l(a * (L / 2 - .17), b_ * .085, .165), (b_ * 13, -90 + a * 9, lac), TABLE, .010 * fin, .008 * fin, .022, .006, 2, 0, .2, .005, teinte=.75)
lac = 11; T1 = plateau(1.62, .74, .64, (1.42, .82, 0), lac, 3, TABLE, 400); banc(1.35, T1(-.05, -.66, 0), lac + 4, 420); banc(1.25, T1(.1, .66, 0), lac - 3, 421)
T2 = plateau(.62, .56, .60, (3.36, 2.06, ZE), -4, 3, TABLE, 430, .045)
def chaise(p, lac):
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); l = lambda a, b_, z: (p[0] + a * c - b_ * s, p[1] + a * s + b_ * c, p[2] + z)
    for a in (-1, 1):
        cordon('pied', courbe([l(a * .16, -.15, 0), l(a * .16, -.15, .17), l(a * .155, -.15, .35)], 8), [.017 + .003 * math.sin(i) for i in range(17)], TABLE); cordon('dossier', courbe([l(a * .15, .17, 0), l(a * .15, .15, .34), l(a * .16, .20, .74)], 8), .017, TABLE)
        for z in (.12, .22): cordon('barreau', [l(a * .16, -.15, z), l(a * .15, .155, z + .01)], .010, TABLE, 8)
    for z in (.10, .20): cordon('barreau', [l(-.16, -.15, z), l(.16, -.15, z)], .010, TABLE, 8)
    for z in (.48, .59, .70): bois('barrette', .32, .014, .055, l(0, .165 + (z - .34) * .12, z), (0, 0, lac), TABLE, .009 * fin, .006 * fin, .006, .002, 1, 0, 0, .003)
    # la paille : quatre triangles de torons
    x, y = np.meshgrid(np.linspace(-.185, .185, 150), np.linspace(-.175, .175, 150)); k = np.maximum(np.abs(x) / .185, np.abs(y) / .175); z = .352 - .022 * (1 - k ** 3) + .0035 * np.abs(np.sin(k * 70)) + .002 * fbm(p3(x, y), 40, 3, 2)
    V = p3(x * c - y * s + p[0], x * s + y * c + p[1], z + p[2]).reshape(-1, 3); cc = lin('#d8b06a') * (.45 + .6 * np.abs(np.sin(k * 70)))[..., None] * (1 + .3 * fbm(p3(x, y), 25, 5, 2))[..., None]; maillage('paille', V, quads(150, 150), PIERRE, dict(coul=np.clip(cc, 0, 1).reshape(-1, 3), rug=np.full(x.size, .8)))
chaise((3.10, 1.50, ZE), 158)
dit('meubles')

# ------------------------------------------------------------------ le fût de l'alcôve
def fut(p, r, L, g, rot=(90, 0, 0)):
    N = 22; rr = np.random.default_rng(g); w = np.cumsum(rr.uniform(.8, 1.2, N)); w = w / w[-1] * TAU; te = rr.uniform(.9, 1.35, N); ds = rr.normal(0, .003, N)
    def douve(a): i = np.searchsorted(w, a % TAU) % N; b0 = np.where(i > 0, w[i - 1], 0); d = np.minimum(a % TAU - b0, w[i] - a % TAU) * r; return i, d
    ven = lambda z: r * (.84 + .16 * (1 - (2 * z / L) ** 2))
    def f(v, a): i, d = douve(a); k = 1 + (ds[i] - .007 * np.exp(-(d / .004) ** 2) + .0025 * fbm(p3(a * 9, v[:, 2] * 2, g), 2, g)) / r; v = v.copy(); v[:, :2] *= k[:, None]; return v
    def at(v, a): i, d = douve(a); n = len(v); return dict(rep=np.stack([v[:, 2] + i * 3, a * r, np.full(n, i * 1.7)], -1), noir=np.exp(-(d / .004) ** 2), usure=np.zeros(n), sale=.25 * lisse(fbm(p3(a * 3, v[:, 2] * 3, g), 1.4, g), 0, .6), teinte=te[i], bout=np.zeros(n), cer=np.zeros(n), alea=np.zeros(n))
    zz = np.linspace(-L / 2, L / 2, 60); racine = bpy.data.objects.new('fût', None); S.collection.objects.link(racine); racine.location = p; racine.rotation_euler = [math.radians(a) for a in rot]; ob = []
    ob.append(tourne('douves', [(ven(z), z) for z in zz] + [(ven(L / 2) - .028, L / 2), (ven(L / 2) - .036, L / 2 - .045)], 420, DOUVE, at, f=f, lisser=3))
    ob.append(tourne('douves', [(ven(-L / 2) - .036, -L / 2 + .045), (ven(-L / 2) - .028, -L / 2), (ven(-L / 2), -L / 2)], 420, DOUVE, at, f=f))
    # le fond : des planches
    R0 = ven(L / 2) - .030; x, y = np.meshgrid(np.linspace(-R0, R0, 220), np.linspace(-R0, R0, 220)); i = np.floor((y + R0) / .105); d = np.abs((y + R0) / .105 - i - .5) * .105; d = .0525 - d; k = np.maximum(1, np.hypot(x, y) / R0); x, y = x / k, y / k; n = x.size
    z = L / 2 - .045 - .006 * np.exp(-(d / .003) ** 2) + .002 * bruit(p3(0, i, g), 1.7, g)
    for s, nom in ((1, 'fond'), (-1, 'arrière')):      # les deux bouts du tonneau : le second est le premier, retourné
        ob.append(maillage(nom + ' du fût' if s < 0 else nom, p3(s * x, y, s * z).reshape(-1, 3), quads(220, 220), DOUVE, dict(rep=np.stack([x + i * 2 + 5 * (s < 0), y, i * 1.3], -1).reshape(-1, 3), noir=np.exp(-(d / .003) ** 2).ravel(), usure=np.zeros(n), sale=.2 * lisse(np.hypot(x, y) / R0, .75, 1).ravel(), teinte=((1.65 if s > 0 else 1.25) + .3 * bruit(p3(i, 0, g), 1.3, g)).ravel(), bout=np.zeros(n), cer=np.zeros(n), alea=np.zeros(n))))
        ob.append(bois('barre', R0 * 1.62, .075, .028, (0, -.185, s * (L / 2 - .030)), (0, 0, 0), DOUVE, .008, .007, .008, .002, 3))
    for z, l in ((L / 2 - .025, .040), (L / 2 - .15, .034), (.13, .034), (-.13, .034), (-L / 2 + .15, .034), (-L / 2 + .025, .04)):
        ob.append(tourne('cercle', [(ven(z - l / 2) + .001, z - l / 2), (ven(z - l / 2) + .006, z - l / 2 + .002), (ven(z + l / 2) + .006, z + l / 2 - .002), (ven(z + l / 2) + .001, z + l / 2)], 96, FERR, f=lambda v, a: v * np.array([1, 1, 1]) + .0012 * fbm(v, 12, 3)[:, None] * [1, 1, 0]))
    for o in ob: o.parent = racine
    return racine
fut((XA, 4.40, .60), .395, .74, 9)
feuille('marque au fer', .40, .40, mat_image('marque', IM + 'marque.png', .8, True), (XA, 4.40 - .37 + .045 - .0035, .66), n=2) if False else None
feuille('marque au fer', .42, .42, mat_image('marque', IM + 'marque.png', .8, True), (XA, 4.012, .655), n=2)
for y in (4.18, 4.66): bois('chantier', .84, .12, .20, (XA, y, .10), (0, 0, R.normal(0, 2)), POUTRE, .010 * fin, .008 * fin, .02, .008, 6, 0, 0, .01)
for c in (-1, 1): bois('cale', .16, .14, .11, (XA + c * .27, 4.18, .245), (0, c * 32, 0), POUTRE, .010, .008, .012, .006, 1)
tourne('robinet', [(0, 0), (.026, 0), (.028, .02), (.020, .03), (.018, .10), (.024, .11), (.024, .135), (.014, .145), (0, .147)], 28, DOUVE, lambda v, a: dict(rep=v[:, [2, 0, 1]] + 4, teinte=np.full(len(v), .8)), (XA + .02, 4.03, .33), (97, 0, 0)); tourne('clé du robinet', [(0, 0), (.012, 0), (.012, .05), (.026, .06), (.026, .085), (0, .09)], 20, DOUVE, lambda v, a: dict(rep=v[:, [2, 0, 1]] + 7, teinte=np.full(len(v), .7)), (XA + .02, 3.93, .33))
feuille('carton', .17, .113, mat_image('carton', IM + 'carton.jpg', .9), (XA + .22, 3.985, .44), (0, 6, -8), 12, lambda x, z: .012 * np.sin(x * 14)); cordon('ficelle', courbe([(XA + .05, 3.98, .355), (XA + .12, 3.97, .46), (XA + .215, 3.975, .49)], 8), .0022, CORDE, 6)
seau = tourne('seau', [(0, .004), (.085, .004), (.09, 0), (.115, .16), (.119, .165), (.113, .165), (.085, .012), (0, .012)], 48, mat_metal('zinc', lin('#7d8084'), .25, .45), pos=(XA + .03, 3.83, sol(XA, 3.83) + .002)); tourne('fond de seau', [(0, .05), (.093, .05)], 32, mat_simple('bière du seau', lin('#5a2c08'), .06, varie=.1), pos=(XA + .03, 3.83, .002))
dit('fût')

# ------------------------------------------------------------------ petits objets
def chope(p, lac=0, ech=1.0, g=0, rot=None, bleu='#2f4a78', coul='#b9ae9a', h=.175):
    """La chope de grès gris à décor bleu de cobalt, celle des photos de Porkopédia."""
    rr = np.random.default_rng(g); pr = [(0, .006), (.050, .006), (.058, 0), (.063, .008), (.058, .018), (.062, .05), (.063, .10), (.057, h - .028), (.054, h - .012), (.058, h - .004), (.055, h), (.050, h - .003), (.050, .10), (.052, .02), (0, .016)]
    def at(v, a):
        n = fbm(v + g, 28, g); z = v[:, 2]; c = lin(coul) * rr.uniform(.8, 1.1) * (1 + .22 * n + .15 * fbm(v + g, 140, g, 2))[:, None]
        q = (np.sin(a * 5) * .022 + .078 + .006 * n); tige = np.exp(-((z - q) / .0045) ** 2); fl = 0
        for k in range(5): u = (a - (k + .5) * TAU / 5 + math.pi) % TAU - math.pi; d = np.hypot(u * .062, z - .085); fl = np.maximum(fl, lisse(d + .006 * np.cos(np.arctan2(z - .085, u * .062) * 6), .021, .017) - .8 * lisse(d, .008, .006))
        f = np.clip(np.maximum(np.maximum(tige, fl), np.maximum(np.exp(-((z - .026) / .003) ** 2), np.exp(-((z - .140) / .0035) ** 2))) * (.8 + .5 * n), 0, 1) * (np.hypot(v[:, 0], v[:, 1]) > .0535); c = c * (1 - f[:, None]) + lin(bleu) * f[:, None]
        c = c * (1 - .6 * lisse(z, .012, 0))[:, None]; return dict(coul=np.clip(c, 0, 1))
    r = bpy.data.objects.new('chope de grès', None); S.collection.objects.link(r); r.location = p; r.scale = (ech,) * 3; r.rotation_euler = [math.radians(a) for a in (rot or (0, 0, lac))]
    a = tourne('grès', pr, 72, GRES, at, lisser=5); b_ = cordon('anse', courbe([(.052, 0, .142), (.085, 0, .150), (.108, 0, .115), (.098, 0, .062), (.056, 0, .040)], 10), [.011 - .002 * math.sin(i / 40 * math.pi) for i in range(41)], GRES, 12, lambda v: dict(coul=lin(coul) * .85 * (1 + .25 * fbm(v + g, 40, g))[:, None])); a.parent = b_.parent = r; return r
def biere(p, ech, z=.150): tourne('mousse', [(0, z + .010), (.03, z + .012), (.050, z), (.050, z - .02)], 40, mat_simple('mousse', lin('#e9dcc0'), .7, sss=.3, bosses=.004, freq=120, varie=.15), f=lambda v, a: v + [0, 0, 1] * (.006 * fbm(v, 45, 3))[:, None], pos=p).scale = (ech,) * 3
lampes = []
def flamme(p, e=1.0):
    o = tourne('flamme de bougie', [(0, 0), (.0055, .006), (.0075, .014), (.0055, .028), (.0022, .042), (0, .052)], 16, FLAMME, pos=p, lisser=5); o.scale = (e,) * 3; o.visible_shadow = False; lampes.append((p[0], p[1], p[2] + .03 * e))
def bougie(p, h=.13, r=.019, g=0, allumee=True, base=True):
    rr = np.random.default_rng(g); c = rr.uniform(0, TAU, 6); l = rr.uniform(.3, 1, 6)
    def f(v, a):
        k = np.zeros(len(v)); z = v[:, 2] / h
        for x, y in zip(c, l): d = np.abs((a - x + math.pi) % TAU - math.pi); k = np.maximum(k, np.exp(-(d / .22) ** 2) * lisse(z, 1 - y - .06, 1 - y + .05))
        s = np.hypot(v[:, 0], v[:, 1]) > r * .8; v = v.copy(); v[:, :2] *= (1 + s * (.34 * k + .10 * fbm(v + g, 40, g)))[:, None]; v[:, 2] += (z > .9) * .010 * fbm(np.c_[np.cos(a), np.sin(a), 0 * a], 1.5, g); return v
    tourne('bougie', [(0, 0), (r, 0), (r, h * .97), (r * .85, h), (r * .5, h - .010), (0, h - .012)], 64, CIRE, f=f, pos=p, lisser=14)
    if base: tourne('cire fondue', [(0, .010), (r * 1.6, .008), (r * 2.3, .003), (r * 2.5, 0)], 60, CIRE, f=lambda v, a: v * np.c_[(1 + .35 * fbm(np.c_[np.cos(a), np.sin(a), 0 * a], 1.8, g))[:, None].repeat(2, 1), np.ones(len(v))], pos=p)
    cordon('mèche', [(p[0], p[1], p[2] + h - .014), (p[0] + .002, p[1], p[2] + h + .008)], .0016, NOIR, 6)
    if allumee: flamme((p[0] + .001, p[1], p[2] + h + .002))
def assiette(p, r=.115, mat=ETAIN, rot=(0, 0, 0)): return tourne('assiette', [(0, .004), (r * .62, .004), (r * .70, .010), (r, .020), (r * 1.01, .023), (r * .99, .024), (r * .70, .014), (r * .6, .008), (0, .008)], 64, mat, f=lambda v, a: v + [0, 0, 1] * (.0012 * fbm(v, 12, 2))[:, None], pos=p, rot=rot)
def pose(l, a, b_, H): x, y, z = l(a, b_, H); return (x, y, z + .001)
G = B.poser
# la grande table : on vient de la quitter
t = lambda a, b_: pose(T1, a, b_, .637)
G('planche-charcuterie', t(.06, .02), ech=1.25, lacet=22); G('miche', t(-.40, .02), ech=1.15, lacet=50); G('fromage', t(.55, .16), ech=.85, lacet=200); G('chope-douzi-entamee', t(.42, -.24), ech=1.4, lacet=-60)
chope(t(-.62, .24), 200, 1.3, 1); biere(t(-.62, .24), 1.3); chope(t(.70, .02), 20, 1.3, 2, coul='#a99f8f'); chope(t(-.70, -.02), 250, 1.3, 3, bleu='#5a3a2a')
q = t(.12, .28); chope((q[0], q[1], q[2] + .078), g=4, rot=(90, 0, 65), ech=1.25)
bougie(t(-.13, -.02), .10, .024, 1); bougie(t(-.19, .035), .055, .026, 2); bougie(t(-.075, .05), .15, .018, 3)
# cartes, pièces, couteau planté
cm = mat_simple('dos de carte', lin('#7a2a20'), .5, freq=300); cb = mat_simple('carte', lin('#cdbb92'), .6, freq=50)
for i in range(9): a, b_ = (.20 + R.uniform(-.09, .09), -.26 + R.uniform(-.06, .05)); x, y, z = t(a, b_); feuille('carte', .055, .085, cm if i % 3 else cb, (x, y, z + .001 + i * .0009), (-90, 0, R.uniform(0, 360)), 6, lambda x, z: .004 * (x / .03) ** 2)
for i in range(7): x, y, z = t(-.44 + R.uniform(-.08, .08), -.27 + R.uniform(-.05, .05)); tourne('pièce', [(0, .002), (.011, .002), (.012, .001), (.012, 0)], 22, LAITON if i % 2 else CUIVRE, pos=(x, y, z + .0006 * i))
x, y, z = t(.46, -.02); L_ = np.array([(-.016, 0), (.016, 0), (.017, .10), (0, .16), (-.016, .13)]); 
v = np.array([(a, s_ * .0018, b_) for s_ in (-1, 1) for a, b_ in L_]); f_ = [(0, 1, 2, 3), (0, 3, 4, 4)]
lame = feuille('lame', .032, .15, ETAIN, (x, y, z + .065), (12, 14, 40), 8, lambda x, z: 0 * x); bois('manche', .11, .026, .020, (x - .031, y + .012, z + .19), (0, -76, 0), TABLE, .005, .004, .008, 0, 1, teinte=.5)
# la table pour une personne, près de la fenêtre
t = lambda a, b_: pose(T2, a, b_, .597)
def bol(p, r, c, g): tourne('bol', [(0, .004), (r * .5, 0), (r * .55, .012), (r * .95, r * .45), (r, r * .62), (r * .95, r * .63), (r * .88, r * .45), (0, r * .16)], 56, GRES, lambda v, a: dict(coul=np.clip(lin(c) * (1 + .3 * fbm(v + g, 30, g))[:, None] * np.where(v[:, 2] > r * .5, .45, 1)[:, None], 0, 1)), pos=p); tourne('soupe', [(0, r * .42), (r * .88, r * .42)], 40, mat_simple('soupe', lin('#8a4a16'), .18, bosses=.003, freq=60), pos=p)
bol(t(-.03, -.08), .095, '#7a4526', 5); chope(t(.17, .10), 40, 1.15, 6); bougie(t(-.19, .12), .16, .018, 7); x, y, z = t(.13, -.10); cordon('cuillère', courbe([(x, y - .07, z + .004), (x, y, z + .007), (x, y + .05, z + .006)], 6), [.0035] * 9 + [.011, .015, .013, .006], ETAIN); G('miche', t(-.20, -.17), ech=.55, lacet=20)
# le manteau : cent ans de bibelots
zm = 1.555; bois('tablette', 2.06, .25, .035, (XF, 3.07, zm - .016), (0, -1, .6), POUTRE, .008 * fin, .007 * fin, .008, .003, 5, 0, 0, .004, .006); zz = lambda x: zm + .004 + (x - XF) * .0175
for i, (x, k) in enumerate(((.84, 1.0), (.985, 1.12), (2.42, 1.05), (2.56, .9))): chope((x, 3.06 + R.normal(0, .015), zz(x)), R.uniform(150, 390), k, 20 + i, coul=('#b9ae9a', '#8a6a48')[i % 2], bleu=('#2f4a78', '#3a2010')[i % 2])
for x, r in ((1.18, .115), (1.33, .095)): assiette((x, 3.16, zz(x) + r * .97), r, ETAIN, (78, 0, R.uniform(-6, 6)))
bougie((1.47, 3.04, zz(1.47)), .09, .022, 11); bougie((1.53, 3.07, zz(1.53)), .14, .018, 12); G('bouteille-ambree', (2.20, 3.05, zz(2.2)), ech=.95, lacet=20); G('bouteille-eau-de-vie', (2.30, 3.08, zz(2.3)), ech=.95, lacet=-15); G('bouteille-ambree', (2.10, 3.10, zz(2.1)), ech=.85, lacet=170)
def cadre(im, W, H, p, rot=(0, 0, 0), e=.030):
    r = bpy.data.objects.new('cadre', None); S.collection.objects.link(r); r.location = p; r.rotation_euler = [math.radians(a) for a in rot]; o = [feuille('image', W, H, mat_image(im, IM + im, .35), (0, 0, 0), n=2)]
    for c in (-1, 1): o += [bois('baguette', W + 2 * e, .022, e, (0, -.004, c * (H + e) / 2), (0, 0, 0), POUTRE, .008, .005, .006, 0, 1, eclats=.8), bois('baguette', H, .022, e, (c * (W + e) / 2, -.004, 0), (0, 90, 0), POUTRE, .008, .005, .006, 0, 1)]
    for q in o: q.parent = r
cadre('brassefort.jpg', .30, .20, (1.80, 3.10, zz(1.8) + .137), (-9, 1, -2))
# murs : affiche, carte, craie
feuille('affiche', .33, .47, mat_image('affiche', IM + 'affiche.jpg', .9), (.02, 3.905, 1.40), (0, 2.5, 0), 24, lambda x, z: .004 * fbm(p3(x, z), 7, 1) + .05 * lisse(x + z, .27, .40)); [clouer((.02 + a, 3.898, 1.40 + b_), (90, 0, 0)) for a, b_ in ((-.15, .22), (-.15, -.22), (.15, -.21))]
feuille('traits à la craie', .15, .32, mat_image('craie', IM + 'craie.png', 1, True), (xp + .035, 2.012, 1.28), (0, 1, 14), 2)
cadre('carte.jpg', .52, .33, (3.93, 3.18, 1.66), (0, 2, -90)); bois('étagère', 1.0, .20, .035, (-1.12, 3.80, 1.72), (0, .8, 0), POUTRE, .009, .008, .008, .003, 4)
for i in range(5): chope((-1.5 + i * .19, 3.80, 1.735 + i * -.002), R.uniform(0, 360), R.uniform(.9, 1.1), 30 + i, coul=('#b9ae9a', '#8a6a48', '#a39a8c')[i % 3])
dit('objets')

# ------------------------------------------------------------------ ce qui pend
def crochet(x, y, z, l=.06): cordon('crochet', courbe([(x, y, z + .02), (x, y, z - l), (x + .018, y, z - l - .02), (x + .034, y, z - l + .004)], 6), .0034, FER, 6)
zb = lambda x: 2.045 - .030 * (1 - ((x - .95) / 3.25) ** 2)
for x, e, a in ((.80, .92, 20), (1.06, .78, 100), (2.98, .85, -30)): G('jambon', (x, 2.10, zb(x) - .75 * e + .03), lacet=a, ech=e)
for i, x in enumerate((-.62, -.42, -.24)): crochet(x, 2.06, zb(x)); an = R.uniform(35, 75); chope((x + .017 + .095 * math.cos(math.radians(an)), 2.06 + .095 * math.sin(math.radians(an)), zb(x) - .079 - .104), 0, 1.05, 40 + i, rot=(0, -84, an))      # pendues par l'anse
def tresse(x, y, z, n, c, r, g):
    rr = np.random.default_rng(g); cordon('queues', courbe([(x, y, z), (x + .01, y, z - n * .02), (x, y, z - n * .042)], 10), .011, mat_simple('fanes', lin('#8f7a4c'), .9, bosses=.003, freq=200), 8)
    for i in range(n): a = i * 2.4 + rr.uniform(-.3, .3); k = r * rr.uniform(.8, 1.15); tourne('tête', [(0, -k * .82), (k * .7, -k * .7), (k, -k * .1), (k * .72, k * .55), (k * .22, k * .95), (k * .10, k * 1.5), (0, k * 1.52)], 28, c, f=lambda v, w: v * np.c_[(1 + .05 * np.cos(w * 9))[:, None].repeat(2, 1), np.ones(len(v))], pos=(x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, z - .06 - i * .036), rot=(rr.uniform(-30, 30), rr.uniform(-30, 30), 0), doux=True)
AIL = mat_simple('ail', lin('#d8cbb4'), .55, sss=.15, freq=25, varie=.4); OIGNON = mat_simple('oignon', lin('#a8622c'), .35, freq=30, varie=.5)
tresse(2.50, 2.05, zb(2.50), 13, AIL, .034, 1); tresse(2.72, 2.06, zb(2.72), 10, OIGNON, .044, 2)
# guirlande de houblon sec le long de la poutre
HOU = mat_simple('houblon', lin('#7d8440'), .85, sss=.1, bosses=.002, freq=200, varie=.7)
def cone(v, w): z = v[:, 2]; v = v.copy(); v[:, :2] *= (1 + .20 * np.sign(np.sin(z * 620 + np.floor(w * 5 / TAU) * 2)) * np.abs(np.sin(w * 2.5)))[:, None]; return v
co = tourne('cône', [(0, -.022), (.010, -.016), (.015, -.004), (.013, .010), (.006, .019), (0, .021)], 20, HOU, f=cone, lisser=6); co.location = (0, 0, -5)
for a, b_, n in (((-.9, 2.00, 2.16), (.22, 2.0, 2.16), 90), ((.50, 2.0, 2.12), (2.9, 2.0, 2.10), 170)):
    for i in range(n): k = R.uniform(); o = co.copy(); S.collection.objects.link(o); q = np.array(a) * (1 - k) + np.array(b_) * k; o.location = q + [0, R.normal(0, .016), -.05 * abs(math.sin(k * 9)) + R.normal(0, .022)]; o.rotation_euler = R.uniform(0, 6.3, 3); o.scale = (R.uniform(.7, 1.25),) * 3
G('chapelet-saucisses', (XF + .02, 2.90, 1.92), ech=1.0); 
for c in (-1, 1): clouer((XF + .02 + c * .60, 3.14, 1.92), (90, 0, 0))
# cuivres pendus au manteau
def poele(x, r, l, z=1.33, y=2.868): tourne('poêle', [(0, .002), (r * .85, 0), (r, .035), (r * 1.02, .036), (r * .86, .006), (0, .008)], 56, CUIVRE, f=lambda v, a: v + [0, 0, 1] * (.0015 * fbm(v, 14, 1))[:, None], pos=(x, y - .006, z - l - r), rot=(86, 0, 0)); cordon('queue', [(x, y, z), (x, y - .012, z - l * .5), (x, y - .010, z - l - r * .1)], [.006, .005, .008], FER, 8); clouer((x, y - .003, z), (90, 0, 0))
poele(.80, .085, .13); poele(2.60, .10, .12); poele(2.42, .065, .11)
LA = [(-.02, .30, 1.60, 1.10), (3.08, 1.02, 1.60, 1.0), (3.62, 3.30, 1.42, .85)]
for x, y, z, e in LA: G('lanterne', (x, y, z), ech=e, lacet=R.uniform(0, 90)); cordon('chaînette', [(x, y, z + .36 * e), (x + .003, y, z + .40 * e), (x, y, 2.10 if y < .5 else 2.33)], .004, FER, 6)

# ------------------------------------------------------------------ par terre
for i, (a, b_) in enumerate([(a, b_) for b_ in range(5) for a in range(5 if b_ % 2 == 0 else 4)]):   # le tas de bois
    r = R.uniform(.058, .075); x = -.32 + (a + .5 * (b_ % 2)) * .152 + R.normal(0, .008); z = .075 + b_ * .128
    if R.uniform() < .5: buche((x, 3.70 + R.normal(0, .02), z), .46, r, (0, 0, 90 + R.normal(0, 3)), ECORCE, 0, 2)
    else: bois('bois fendu', .46, r * 1.9, r * 1.6, (x, 3.70 + R.normal(0, .02), z), (R.uniform(-30, 30), 0, 90 + R.normal(0, 3)), BUCHE, .010 * fin, .009 * fin, .012, .006, 4, 0, .1, .010)
G('panier-osier', (.93, 2.72, .0), ech=.9, lacet=25); buche((.93, 2.72, .20), .42, .045, (0, 20, 30), ECORCE); buche((.90, 2.76, .22), .40, .04, (0, -14, 60), ECORCE)
G('tonneau', (-.95, 3.35, .0), ech=1.1, lacet=30); G('chope-douzi-vide', (-.85, 3.28, .815), ech=1.3, lacet=30); bougie((-1.05, 3.36, .815), .12, .02, 14)
cordon('tisonnier', courbe([(2.72, 3.50, .02), (2.74, 3.62, .5), (2.76, 3.74, .98), (2.76, 3.77, 1.04), (2.74, 3.74, 1.06)], 8), .008, FERR); cordon('pelle', courbe([(2.62, 3.10, .10), (2.66, 3.2, .5), (2.70, 3.26, .92)], 8), .008, FERR)
cordon('manche à balai', [(3.90, 3.62, .28), (3.93, 3.74, .8), (3.95, 3.86, 1.36)], .013, DOUVE, 10)
for i in range(120): a = R.uniform(0, TAU); r = .02 + .055 * R.uniform() ** .5; cordon('brin', [(3.90 + .3 * r * math.cos(a), 3.62 + .3 * r * math.sin(a), .33), (3.895 + .8 * r * math.cos(a), 3.60 + .7 * r * math.sin(a), .16), (3.89 + 1.5 * r * math.cos(a), 3.58 + 1.1 * r * math.sin(a), .012)], .0022, CORDE, 4)
G('tabouret', (.02, 1.18, .165), rot=(83, 0, 35)); G('chope-douzi-vide', (.50, .38, .075), ech=1.35, rot=(90, 0, 150))
# sciure, paille, miettes
br = maillage('brin de paille', np.array([(-.5, -.012, 0), (.5, -.012, 0), (.5, .012, .004), (-.5, .012, .004)]) * [.06, .06, 1], [(0, 1, 2, 3)], mat_simple('paille sèche', lin('#b8924e'), .8, varie=.5)); br.location = (0, 0, -5); mi = bloc('miette', .009, .007, .006, (0, 0, -5), (0, 0, 0), BUCHE, r=.002, pas=.002, rude=.001)
for i in range(900):
    x, y = R.uniform(-1.1, 2.8), R.uniform(-.9, 3.0)
    if fbm(p3(x, y, 9), 1.3, 77, 2) < .02 and i % 5: continue
    o = (br if i % 3 else mi).copy(); S.collection.objects.link(o); o.location = (x, y, sol(x, y) + .003); o.rotation_euler = (R.normal(0, .08), R.normal(0, .08), R.uniform(0, 6.3)); o.scale = (R.uniform(.4, 1.6), R.uniform(.7, 1.6), 1)
for i in range(7): x, y = .95 + R.normal(0, .07), .12 + R.normal(0, .06); bloc('tesson', R.uniform(.02, .05), R.uniform(.02, .04), .008, (x, y, sol(x, y) + .006), (R.normal(0, 14), R.normal(0, 14), R.uniform(0, 360)), GRES, lin('#b9ae9a'), .003, .004, .001)
TO = mat_image('toile', IM + 'toile.png', .9, True)
for p, rot, s in (((3.93, 3.90, 2.30), (0, 0, -45), .62), ((.46, 2.10, 2.03), (0, 0, 0), .34), ((3.98, .55, 2.31), (0, 0, -90), .5)): feuille('toile', s, s, TO, (p[0] + (s / 2 if rot[2] == 0 else -.0) - (s * .35 if rot[2] == -45 else 0), p[1] - (s * .35 if rot[2] == -45 else 0), p[2] - s / 2), rot, 12, lambda x, z: .04 * np.cos(x * 4))
dit('par terre')

# ------------------------------------------------------------------ la lumière : rien que le feu, les bougies et un reste de soir
def lampe(p, w, c, t=.05, typ='POINT', vers=None, nom='l'):
    l = bpy.data.lights.new(nom, typ); l.energy = w; l.color = c
    if typ == 'AREA': l.size = t
    else: l.shadow_soft_size = t
    o = bpy.data.objects.new(nom, l); S.collection.objects.link(o); o.location = p
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    return o
from mathutils import Vector
l1 = lampe((XF + .05, 3.40, .55), 80, (1, .50, .20), .16, nom='feu'); l2 = lampe((XF - .15, 3.55, .95), 26, (1, .46, .17), .12, nom='feu haut'); l3 = lampe((XF, 3.22, .22), 9, (1, .32, .08), .15, nom='braises')
# le cœur du feu éclaire la salle, pas les bûches qu'il touche : elles auraient l'air peintes en blanc
ct = bpy.data.collections.new('au cœur du feu')
for o in S.objects:
    if o.type == 'MESH' and o.name.split('.')[0] in ('bûche', 'tison', 'cendres', 'chaudron', 'louche', 'plaque de fonte', 'chenet', 'pied', 'pomme') and 3.2 < sum((o.matrix_basis @ Vector(c)).y for c in o.bound_box) / 8 < 4 and 1 < sum((o.matrix_basis @ Vector(c)).x for c in o.bound_box) / 8 < 2.4: ct.objects.link(o)
for l in (l1, l2, l3):
    l.light_linking.receiver_collection = ct
for q in ct.collection_objects: q.light_linking.link_state = 'EXCLUDE'
lampe((XF + .05, 3.36, .62), 7, (1, .46, .16), .14, nom='feu sur les bûches')
for p in lampes: lampe(p, 6, (1, .64, .33), .012, nom='bougie')
for o in S.objects:
    if 'verre' in o.name: o.visible_shadow = False      # sinon la vitre éteint la bougie
for x, y, z, e in LA: lampe((x, y, z + .16 * e), 15, (1, .66, .36), .03, nom='lanterne')
lampe((XA + .1, 4.35, 1.22), 5, (1, .62, .32), .05, nom='alcôve'); lampe((4.55, yc, zc + .15), 60, (.36, .52, 1), .8, 'AREA', (3.0, yc - .1, .3), 'soir')
for o in S.objects:
    if o.name.startswith(('soir', 'salle')): o.visible_camera = o.visible_transmission = o.visible_glossy = False
lampe((-1.3, -2.0, 1.9), 110, (1, .76, .56), 1.8, 'AREA', (1.2, 2.0, .7), 'salle')
w = bpy.data.worlds.new('w'); S.world = w; w.color = (.0, .0, .0)
try: w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10
except Exception as e: print(e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sortie), compress=False); print(sum(len(o.data.polygons) for o in S.objects if o.type == 'MESH') // 1000, 'k faces'); dit('rangé')
