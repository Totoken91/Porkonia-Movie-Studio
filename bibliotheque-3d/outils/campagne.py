"""La campagne autour de Couennefort : arbres entiers, haies, murets, clôtures, maisons de bourg aux tuiles rouges, grange, église, et le bâtiment d'enduit crème de l'usine.
Arbres : le pied à z = 0, au centre. Haie, muret, clôture : modules de 4 m le long de x. Murs d'enduit : comme les façades de béton, modules de 4 m sur 3,5 m, face vers -y."""
import math, numpy as np, bpy
import atelier as A, loupe as Q, bourg as B, arpagnon as Z, arpagnon2 as Y, arpagnon3 as T, arpagnon4 as X4, couennefort as K
from arpagnon import N, TAU, une
from brasserie import au, attr, reunir, boite, semer, cercle, galva, acier, noirci, ondulee, rouille_, laiton_
PI = math.pi; LISTE = {}; F_ = Q.famille
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d

# ---------------------------------------------------------------- les arbres
@une
def ecorce(t='chene'):
    a, b = {'chene': ((.040, .034, .027), (.165, .145, .115)), 'peuplier': ((.075, .072, .060), (.27, .26, .22)), 'sapin': ((.035, .024, .017), (.13, .088, .062))}[t]
    m = N('ecorce ' + t); z = m.bruit(m.rep((2.5, 22, 22)), 1, 6, .65); f = m.bruit(m.rep(), 7, 5, .6); c = m.mix(z, a, b); c = m.mix(m.math('MULTIPLY', m.seuil(f, .54, .70), .7), c, (.10, .115, .045)); return F_(m.fin(c, .92, 0, m.relief(z, .02, 1.0)), 'croute')
def feuilles(P, D, l, w, mat, retombe=.35):
    """Une feuille par point P, vers D : pliée le long de sa nervure, douze triangles."""
    g = A.R; n = len(P); D = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9); S = np.cross(D, g.normal(0, 1, (n, 3)) + [0, 0, 1.2]); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; H = np.cross(S, D); t = (l * g.uniform(.7, 1.25, n))[:, None]; al = g.random(n)
    q = [(0, 0), (.16, 0), (.42, 0), (.74, 0), (1, 0), (.16, .60), (.42, 1), (.74, .68), (.16, -.60), (.42, -1), (.74, -.68)]; V = np.stack([P + t * (u * D + b * w / 2 * S + (abs(b) * w * .28 - retombe * u * u * .4) * H) for u, b in q], 1); rep = np.stack([np.c_[u * t, b * w / 2 * t, 0 * t] + al[:, None] * [7, 3, 5] for u, b in q], 1)
    f = [(0, 8, 1), (0, 1, 5), (1, 8, 9), (1, 9, 2), (1, 2, 6), (1, 6, 5), (2, 9, 10), (2, 10, 3), (2, 3, 7), (2, 7, 6), (3, 10, 4), (3, 4, 7)]; F = (np.array(f)[None] + (np.arange(n) * 11)[:, None, None]).reshape(-1, 3); o = A.maille('feuilles', V.reshape(-1, 3), F.tolist(), mat, repere=rep.reshape(-1, 3), angle=80, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, 11).astype(np.float32)); return o
def aiguilles(P, D, l, w, mat):
    """Une aiguille par point : un losange de deux triangles, plié en son milieu."""
    g = A.R; n = len(P); D = D / np.linalg.norm(D, axis=1)[:, None]; S = np.cross(D, g.normal(0, 1, (n, 3)) + [0, 0, 1]); S /= np.linalg.norm(S, axis=1)[:, None]; H = np.cross(S, D); t = (l * g.uniform(.7, 1.2, n))[:, None]; al = g.random(n); V = np.stack([P, P + t * (.4 * D + w * S), P + t * D, P + t * (.4 * D - w * .6 * S + w * .8 * H)], 1); rep = np.stack([np.c_[u * t, v * t * w, 0 * t] + al[:, None] * [7, 3, 5] for u, v in ((0, 0), (.4, 1), (1, 0), (.4, -1))], 1); F = (np.array([(0, 2, 1), (0, 3, 2)])[None] + (np.arange(n) * 4)[:, None, None]).reshape(-1, 3); o = A.maille('aiguilles', V.reshape(-1, 3), F.tolist(), mat, repere=rep.reshape(-1, 3), angle=80, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, 4).astype(np.float32))
def brindilles(A_, B_, r0, r1, mat):
    d = B_ - A_; l = np.linalg.norm(d, axis=1)[:, None] + 1e-9; u = d / l; x = np.cross(u, A.R.normal(0, 1, u.shape)); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(u, x); V = np.stack([c + r * (math.cos(a) * x + math.sin(a) * y) for c, r in ((A_, r0), (B_, r1)) for a in (0, TAU / 3, 2 * TAU / 3)], 1); n = len(A_)
    F = (np.array([(j, (j + 1) % 3, 3 + (j + 1) % 3, 3 + j) for j in range(3)] )[None] + (np.arange(n) * 6)[:, None, None]).reshape(-1, 4); A.maille('brindilles', V.reshape(-1, 3), F.tolist(), mat, angle=80)
def ramure(tronc, r_pied, C, mat, monte=.35, r_min=.012):
    """Relie chaque bouquet C au bois existant le plus proche, du dedans vers le dehors ; l'épaisseur suit le nombre de bouquets portés."""
    g = A.R; NO = [np.array(p, float) for p in tronc]; PA = [i - 1 for i in range(len(NO))]; bas = NO[0][2]; h0 = tronc[1][2]; ax = np.array(tronc); d0 = [np.linalg.norm(ax - c, axis=1).min() for c in C]; BR = []; CH = {}
    for i in np.argsort(d0):
        c = np.array(C[i]); a = np.array(NO); e = np.linalg.norm(a - c, axis=1) + 2.0 * np.maximum(0, a[:, 2] - c[2] + .15 * np.linalg.norm(a[:, :2] - c[:2], axis=1)) + 50 * (a[:, 2] < h0 - 1e-6); k = int(e.argmin()); p = NO[k]; l = np.linalg.norm(c - p); n = max(3, int(l / .35) + 1); t = np.linspace(0, 1, n + 1)[1:]; co = g.normal(0, .07, 3) * l; q = p + (c - p) * t[:, None] + (np.sin(t * PI) * l)[:, None] * np.array([0, 0, -monte * .35]) + np.sin(t * PI)[:, None] * co; ids = [k]
        for v in q: NO.append(v); PA.append(ids[-1]); ids.append(len(NO) - 1)
        BR.append(ids)
    w = np.zeros(len(NO)); 
    for ids in BR: w[ids[-1]] += 1
    for i in range(len(NO) - 1, 0, -1): w[PA[i]] += w[i]
    r = np.maximum(r_min, r_pied * (w / w[0]) ** .46); no = np.array(NO); m = len(tronc); rt = r[:m].copy(); rt[0] *= 1.45; A.tube('tronc', no[:m], rt, mat, 26)
    for ids in BR: q = r[ids].copy(); q[0] = min(q[0], q[1] * 1.25); q[-1] = r_min * .5; A.tube('branche', no[ids], q, mat, 9 if q[0] > .05 else 6)
    return no
def feuiller(C, ray, n_t, n_f, l, w, fe, ec, centre, plat=.75, tombe=0.0):
    """Autour de chaque bouquet : n_t brindilles, n_f feuilles le long de chacune."""
    g = A.R; C = np.asarray(C, float); n = len(C) * n_t; c = np.repeat(C, n_t, 0); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; o = c - centre; o /= np.linalg.norm(o, axis=1)[:, None] + 1e-6; d = d + .55 * o + [0, 0, .10 - tombe]; d *= [1, 1, plat]; ra = np.repeat(np.broadcast_to(ray, (len(C),)), n_t); e = c + d * (ra * g.uniform(.45, 1.0, n))[:, None]; e[:, 2] = np.maximum(e[:, 2], .08); brindilles(c, e, .007, .003, ec)
    t = g.uniform(.30, 1.02, (n, n_f, 1)); P = c[:, None] * (1 - t) + e[:, None] * t; P = P.reshape(-1, 3); D = np.repeat(e - c, n_f, 0); D = D / (np.linalg.norm(D, axis=1)[:, None] + 1e-9) + g.normal(0, .75, P.shape) + [0, 0, -.25 - tombe]; feuilles(P, D, l, w, fe)
def nuage(n, forme, ecart):      # des points bien répartis dans une forme : forme(n) tire au sort, on garde les plus écartés
    P = forme(n * 40); o = []; e = ecart
    while len(o) < n and e > .05:
        o = []
        for p in P:
            if not o or np.min(((np.array(o) - p) ** 2).sum(1)) > e * e: o.append(p)
            if len(o) == n: break
        e *= .9
    return np.array(o)
def boules(L, creux=.55):      # une couronne faite de grosses boules (centre, rayons) : on garde surtout la peau
    L = [(np.array(c, float), np.array(r, float)) for c, r in L]
    def f(n):
        g = A.R; i = g.integers(0, len(L), n); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; return np.array([L[k][0] + L[k][1] * v * u for k, v, u in zip(i, d, g.uniform(creux, 1, n))])
    return f
VERT, OLIVE, ROUX, SOMBRE = ((.070, .125, .028), (.026, .060, .014)), ((.105, .125, .030), (.040, .062, .015)), ((.225, .130, .028), (.105, .055, .014)), ((.032, .070, .026), (.012, .032, .013))
def _feuillu(H, tr, L, n, te, ray=.95, r=.30, l=.17, w=.62, nt=17, nf=12, ec='chene', creux=.55):
    C = nuage(n, boules(L, creux), 1.0); e = ecorce(ec); g = A.R; tronc = [(0, 0, -.15)] + [(g.normal(0, .05) * z, g.normal(0, .05) * z, z) for z in tr]; ramure(tronc, r, C, e); feuiller(C, ray, nt, nf, l, w, B.feuille(*te), e, np.array([0, 0, H * .5]))
@asset('chene', 'vegetation', 'grand chêne de campagne, couronne large : 13 m')
def _(): _feuillu(13, (1.9, 3.2, 4.6, 6.2, 8.0, 9.6), (((0, 0, 9.2), (3.6, 3.6, 3.2)), ((-3.1, .8, 6.6), (2.6, 2.5, 2.0)), ((3.2, -.4, 7.0), (2.7, 2.6, 2.2)), ((.4, -3.1, 6.4), (2.6, 2.4, 2.0)), ((-.4, 3.1, 7.2), (2.6, 2.4, 2.1)), ((0, 0, 6.6), (3, 3, 2))), 190, VERT, 1.05, .42)
@asset('tilleul-rond', 'vegetation', 'tilleul de bord de champ, couronne ovale : 10 m')
def _(): _feuillu(10, (1.7, 2.8, 4.0, 5.4, 7.0, 8.4), (((0, 0, 6.6), (2.6, 2.6, 3.2)), ((-.9, .6, 4.6), (2.2, 2.2, 1.9)), ((1.0, -.5, 4.9), (2.2, 2.2, 2.0))), 135, OLIVE, .92, .28)
@asset('arbre-roux', 'vegetation', 'arbre d\'octobre, feuillage roux clairsemé : 8 m')
def _(): _feuillu(8, (1.4, 2.4, 3.4, 4.6, 5.8), (((0, 0, 5.3), (2.4, 2.3, 2.3)), ((-1.2, -.6, 4.2), (1.6, 1.6, 1.4)), ((1.3, .7, 4.4), (1.6, 1.6, 1.4))), 90, ROUX, .85, .20, nt=15, nf=10)
@asset('peuplier', 'vegetation', 'peuplier d\'Italie, tout en hauteur : 18 m')
def _():
    C = nuage(175, lambda n: (lambda u, a, q: np.stack([np.cos(a) * q, np.sin(a) * q, 1.6 + 15.6 * u], 1))(A.R.random(n) ** .85, A.R.uniform(0, TAU, n), A.R.uniform(.35, 1, n) * 1), .8); u = (C[:, 2] - 1.6) / 15.6; C[:, :2] *= (1.55 * np.sin(PI * np.clip(u, 0, 1) ** .72) ** .6 + .10)[:, None]; e = ecorce('peuplier'); ramure([(0, 0, -.15), (0, 0, 1.0)] + [(A.R.normal(0, .05), A.R.normal(0, .05), z) for z in np.linspace(2.2, 16.8, 13)], .27, C, e, monte=1.0); feuiller(C, .80, 17, 11, .125, .85, B.feuille(*OLIVE), e, np.array([0, 0, 4.]), plat=1.25)
@asset('sapin', 'vegetation', 'sapin sombre, étages de branches qui retombent : 12 m')
def _():
    e = ecorce('sapin'); g = A.R; H = 12.0; A.tube('tronc', [(0, 0, -.1), (0, 0, 3), (0, 0, 8), (0, 0, H)], [.24, .18, .09, .012], e, 22); a_, b_ = [], []
    for z in np.arange(1.0, H - .15, .36):
        R_ = 2.55 * (1 - z / H) ** .82 + .10; m = max(5, int(5 + R_ * 3.0)); a0 = g.uniform(0, 6)
        for k in range(m):
            a = a0 + k * TAU / m + g.normal(0, .12); l = R_ * g.uniform(.78, 1.10); t = np.linspace(0, 1, 6); d = np.array([math.cos(a), math.sin(a), 0]); P = d * (t * l)[:, None] + np.array([0, 0, 1.0]) * (z - .30 * l * t + .16 * l * t ** 3)[:, None]; A.tube('branche', P, np.linspace(.022, .005, 6), e, 5); s = np.array([-d[1], d[0], 0]); n = max(4, int(l * 11))
            for u in np.linspace(.18, 1, n):
                c = np.array([np.interp(u, t, P[:, i]) for i in range(3)])
                for k2 in (-1, 1): a_.append(c); b_.append(c + (s * k2 * .85 + d * .65) * (.10 + .30 * l / 2.5 * (1 - abs(u - .45))) * g.uniform(.7, 1.2) + [0, 0, -.07])
    a_, b_ = np.array(a_), np.array(b_); brindilles(a_, b_, .005, .002, e); q = 27; t = g.uniform(.0, 1.02, (len(a_), q, 1)); P = (a_[:, None] * (1 - t) + b_[:, None] * t).reshape(-1, 3); D = np.repeat(b_ - a_, q, 0); D = D / np.linalg.norm(D, axis=1)[:, None] + g.normal(0, .55, P.shape); aiguilles(P, D, .080, .085, Q.matiere('aiguille', *SOMBRE, .45, 'lisse', 60, .0002))
def _touffe(n, forme, te, pied, ray=.34, **k):
    C = nuage(n, forme, .5); e = ecorce(); g = A.R; j = [min(range(len(pied)), key=lambda i: np.hypot(*(np.array(pied[i]) - c[:2]))) for c in C]
    for i, p in enumerate(pied):
        q = C[[a == i for a in j]]
        if len(q): ramure([(*p, -.08), (*p, .12), (p[0], p[1], .35)], .05, q, e, r_min=.006)
    feuiller(C, ray, 15, 11, k.pop('l', .080), .60, B.feuille(*te), e, np.array([0, 0, .5]), plat=.95)
@asset('haie', 'vegetation', 'haie champêtre, module de 4 m, 1,80 m de haut')
def _(): _touffe(150, lambda n: np.stack([A.R.uniform(-1.95, 1.95, n), A.R.uniform(-.42, .42, n), A.R.uniform(.25, 1.55, n)], 1), VERT, [(x, 0) for x in np.linspace(-1.7, 1.7, 7)])
@asset('buisson', 'vegetation', 'buisson rond et touffu : 2 m')
def _(): _touffe(85, boules((((0, 0, .85), (.95, .9, .80)), ((.5, .3, .6), (.6, .6, .5)))), OLIVE, [(0, 0), (.3, .2), (-.3, .1), (.1, -.3)])

# ---------------------------------------------------------------- les bords de chemin
@asset('muret-moellons', 'rue', 'muret de jardin en moellons, chaperon de pierre moussu : 4 m')
def _():
    p = T.calcaire(); [Y._mur(4.0, 1.15, s * .15, 0, p, s) for s in (-1, 1)]; A.planche('ame', (3.98, .30, 1.13), B.joint(), (0, 0, .565), ar=.004); g = A.R; x = -2.0
    while x < 1.99: l = min(g.uniform(.45, .8), 2 - x); l = 2 - x if 2 - x - l < .25 else l; A.planche('chaperon', (l - .012, .56, .11), p, (x + l / 2, g.normal(0, .006), 1.20), (g.normal(0, .012), 0, 0), ar=.022, jeu=.006); x += l
    C_ = np.c_[g.uniform(-1.95, 1.95, 90), g.uniform(-.24, .24, 90), np.full(90, 1.25)]; Y._mousse_sur(C_, .045)
@asset('cloture-pre', 'rue', 'clôture de pré : piquets de châtaignier et trois fils de fer, 4 m')
def _():
    b = Q.bois('fonce', cire=.05); g = A.R; f = rouille_()
    for x in (-1.0, 1.0): t = g.uniform(-.04, .04); A.tour('piquet', [(0, -.05), (.055, -.05), (.052, .6), (.050, 1.22), (.030, 1.30), (0, 1.32)], b, (x, 0, 0), (t, g.uniform(-.04, .04), 0), 18, 3)
    for z in (.40, .78, 1.14): A.tube('fil', [(x, -.056 if abs(x) in (1,) else -.05, z - .018 * math.cos(x * PI) ) for x in np.linspace(-2, 2, 33)], .0022, f, 5); [A.tour('cavalier', [(0, 0), (.006, 0), (.006, .02), (0, .02)], f, (x, -.052, z), (PI / 2, 0, 0), 8, 1) for x in (-1, 1)]
@asset('poteau-electrique', 'rue', 'poteau électrique de béton ajouré, ferrure et isolateurs : 9 m')
def _():
    b = K.beton((.46, .445, .40), .5, 'beton_poteau'); H = 9.0; tr = [[(-.05, z), (.05, z), (.05, z + .55), (-.05, z + .55)] for z in np.arange(1.2, 7.4, .85)]; A.contour('poteau', [(-.17, -.1), (.17, -.1), (.095, H), (-.095, H)], .20, b, (0, 0, 0), trous=tr, ar=.012); s = galva(.8); v = Q.matiere('isolateur', (.10, .045, .02), (.06, .025, .012), .12, 'lisse', 40, .0002)
    for z in (8.55, 8.0): A.planche('ferrure', (1.5, .06, .06), s, (0, -.14, z), ar=.004); [(A.tube('tige', [(x, -.14, z), (x, -.14, z + .16)], .010, s, 10), A.tour('isolateur', [(0, .10, 'v'), (.050, .10), (.055, .13), (.034, .15), (.050, .165), (.050, .19), (.030, .205), (.034, .235), (0, .245)], v, (x, -.14, z), n=26, lis=3)) for x in (-.66, .66)]
@asset('balle-de-foin', 'rue', 'balle de foin ronde, ficelée : 1,40 m')
def _():
    g = A.R; m = Q.matiere('foin', (.46, .34, .13), (.24, .165, .055), .92, 'poil', 160, .003, creux=1.0); A.sphere('ame', 1, m, (0, 0, .70), n=96, deforme=lambda p: np.c_[np.clip(p[:, 0] * 1.5, -1, 1) * .60, (p[:, 1:] / np.maximum(.35, np.hypot(p[:, 1], p[:, 2]))[:, None]) * .69] * (1 + .018 * A._bruit(p * 9, 1, 3))[:, None])
    n = 5200; a = g.uniform(0, TAU, n); x = g.uniform(-.60, .60, n); r = .685; P = np.c_[x, r * np.cos(a), .70 + r * np.sin(a)]; P[:, 2] = np.maximum(P[:, 2], .02); D = np.c_[g.normal(0, .35, n), -np.sin(a), np.cos(a)] + g.normal(0, .25, (n, 3)); feuilles(P, D, .17, .035, m, 0)
    n = 2600; r = .66 * np.sqrt(g.random(n)); a = g.uniform(0, TAU, n); s = np.sign(g.normal(0, 1, n)); P = np.c_[s * .60, r * np.cos(a), .70 + r * np.sin(a)]; D = np.c_[s * .25, -np.sin(a), np.cos(a)] + g.normal(0, .3, (n, 3)); feuilles(P, D, .13, .035, m, 0); [A.tube('ficelle', [(x, .698 * math.cos(t), .70 + .698 * math.sin(t)) for t in np.linspace(0, TAU, 60, endpoint=False)], .004, Q.matiere('ficelle_bleue', (.05, .16, .34), (.03, .10, .22), .7, 'tissu', 200, .0005), 6, ferme=True) for x in np.linspace(-.5, .5, 9)]

# ---------------------------------------------------------------- les maisons du bourg, aux tuiles rouges
def maison(nom, quoi, *a, tuile='halle', **k):
    def f():
        garde = Z.terre, Y.terre, Y.HC[0]; vt = T.vieille_tuile(tuile); Z.terre = B.terre; Y.terre = lambda t='rouge': vt; Y.HC[0] = 1.15; Y._fenetre, Y._lucarne, Y._porte = X4.fenetre, X4.lucarne, X4.porte
        try: Y.maison(*a, 'brune', **k)
        finally: (Z.terre, Y.terre, Y.HC[0]), Y._fenetre, Y._lucarne, Y._porte = garde, X4._fenetre, X4._lucarne, X4._porte
    LISTE[nom] = (f, 'maisons', quoi, None)
P_, F2 = 'porte', 'fenetre'; BLANC = (.62, .60, .54); BLEU = (.10, .20, .33)
maison('maison-tuiles-blanche', 'maison de bourg enduite de clair, toit de tuiles rouges, volets blancs', 9, (.66, .62, .52), BLANC, H1=2.9, H2=2.6, P=8.4, xs=(-2.9, 0, 2.9), chem=((-3.6, 3),), bas=((F2, -2.9), (P_, 0), (F2, 2.9)))
maison('maison-tuiles-bleue', 'maison de bourg ocre, toit de tuiles rouges, volets bleus', 7.6, (.58, .49, .36), BLEU, H1=2.9, H2=2.6, P=7.8, xs=(-2.3, 0, 2.3), chem=((3.0, 2),), bas=((P_, -2.3), (F2, 0), (F2, 2.3)))
maison('fermette', 'fermette de plain-pied, grand toit de tuiles rouges, deux lucarnes', 12.4, (.60, .555, .45), (.23, .13, .085), H1=2.55, H2=.55, P=8.2, xs=(), lucarnes=(-2.4, 2.4), chem=((-5.3, 3), (5.2, 2)), bas=((F2, -4.4), (F2, -1.9), (P_, .4), (F2, 3.0), (F2, 5.0)))
maison('maison-basse', 'petite maison de plain-pied, enduit gris, toit brun moussu', 7.4, (.48, .45, .385), (.21, .27, .22), H1=2.5, H2=.45, P=7.0, xs=(), chem=((2.7, 2),), bas=((F2, -2.2), (P_, .1), (F2, 2.3)), tuile='maison')
@asset('grange', 'maisons', 'grange de pierre aux tuiles rouges, grande porte de bois : 11 m')
def _():
    W, H, P, f = 11.0, 4.3, 8.6, 4.2; m = B.crepi((.47, .42, .335), .9); b = Q.bois('chene', cire=.05); vt = T.vieille_tuile('halle'); a0, a1, h = -1.75, 1.75, 3.5; mur = lambda l, h_, tr, pos, lac, g: A.place(K.mur(l, h_, tr, .45, m, g, .14, joints=False), pos, (0, 0, lac))
    mur(W, H, [(a0, a1, 0.0, h), (-4.3, -3.6, 1.9, 2.9), (3.5, 4.2, 1.9, 2.9)], (0, 0, 0), 0, 3); mur(W, H, [], (0, P, 0), PI, 5); mur(P, H, [(-.4, .4, 2.2, 3.2)], (W / 2, P / 2, 0), PI / 2, 6); mur(P, H, [], (-W / 2, P / 2, 0), -PI / 2, 7)
    for s in (-1, 1): v = np.array([(s * W / 2, 0, H - .02), (s * W / 2, P, H - .02), (s * W / 2, P / 2, H + f)]); A.maille('pignon', v, [(0, 1, 2)[::s]], m, repere=v); w = v - [s * .45, 0, 0]; A.maille('pignon', w, [(0, 1, 2)[::-s]], m, repere=w)
    no = Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001); [A.maille('noir', [(a, .30, c), (d, .30, c), (d, .30, e), (a, .30, e)], [(0, 1, 2, 3)], no) for a, d, c, e in ((-4.35, -3.55, 1.85, 2.95), (3.45, 4.25, 1.85, 2.95))]
    for i in range(16): x = a0 + (i + .5) * 3.5 / 16; A.planche('planche', (h - .05 - A.R.uniform(0, .03), 3.5 / 16 - .012, .035), b, (x, .10 + A.R.normal(0, .002), h / 2 - .01), (PI / 2, -PI / 2, 0), ar=.004, jeu=.003)
    for x0 in (a0 + .06, .03): [A.planche('traverse', (1.62, .16, .04), b, (x0 + .82, .065, z), (PI / 2, 0, 0), ar=.005) for z in (.5, 1.75, 3.0)]
    A.planche('linteau', (4.4, .40, .34), Q.bois('fonce', cire=.05), (0, .12, h + .16), ar=.03, jeu=.01, coupes=20)
    de = .45; pe = math.atan2(f, P / 2); l = (P / 2 + de) / math.cos(pe)
    from arpagnon2 import tuiles, faitiere, axes
    for s in (-1, 1): u = np.array([-s * 1.0, 0, 0]); v = np.array([0, -s * math.cos(pe), math.sin(pe)]); e = np.array([s * (W / 2 + .15), P / 2 + s * (P / 2 + de), H - de * math.tan(pe) + .06]); tuiles(e, u, v, W + .3, l, vt, w=.19, e=.135); z = np.cross(u, v); Z.blocs('volige', [e + u * (W + .3) / 2 + v * l / 2 - z * .04], (W + .28, l, .06), Q.bois('fonce', cire=.05), axes(u[None], z[None]), bas=True)
    faitiere((-W / 2 - .15, P / 2, H + f + .10), (W / 2 + .15, P / 2, H + f + .10), vt, .11, .34)
@asset('eglise-bourg', 'maisons', 'église de bourg, haut clocher carré, flèche d\'ardoise élancée et nef couverte de tuiles : 31 m')
def _(): K._eglise(4.6, 14.5, 29.0, tu=T.vieille_tuile('maison'), cr=(.47, .42, .33), ln=17.0, hn=6.6, f=5.0)

# ---------------------------------------------------------------- le bâtiment d'enduit crème, au milieu de l'usine
def enduit(): return K.beton((.60, .555, .435), .60, 'enduit_creme')
def _mur(tr=(), g=1, **k): return K.mur(K.LM, K.HM, tr, g=g, mat=enduit(), rouil=K.fers(g, 2), **k)
@asset('enduit-plein', 'facades', 'mur d\'usine enduit de crème, module plein de 4 m sur 3,5 m')
def _(): _mur(g=31)
@asset('enduit-descente', 'facades', 'mur d\'usine enduit de crème, descente de zinc et câbles')
def _():
    _mur(g=32); z = galva(.9); A.tube('descente', [(-1.2, -.085, 0), (-1.2, -.085, 3.5)], .055, z, 26, bouts=False); [cercle('manchon', [(.055, q, 'v'), (.064, q, 'v'), (.064, q + .09, 'v'), (.055, q + .09, 'v')], z, (-1.2, -.085, 0), n=30, lis=1) for q in (.02, 1.8, 3.38)]; n = noirci(); [A.tube('cable', [(1.1 + i * .05, -.02 - .012 * math.sin(t * 3 + i), t * 3.5) for t in np.linspace(0, 1, 14)], .010, n, 8) for i in range(3)]; A.planche('coffret', (.34, .16, .46), acier((.42, .42, .38), .6, 'tole_grise'), (1.15, -.09, 1.5), ar=.010)
@asset('enduit-fenetre-bleue', 'facades', 'mur d\'usine enduit de crème, petite fenêtre à cadre bleu')
def _(): a, b, c, d = -.6, .6, 1.15, 2.55; _mur([(a, b, c, d)], 33); K.appui(a, b, c); K.fenetre(a, b, c, d, 2, 2, mat=acier((.022, .085, .25), .7, 'bleu_fenetre', .42), y=.12)
@asset('enduit-fenetre', 'facades', 'mur d\'usine enduit de crème, fenêtre d\'atelier rouillée aux carreaux cassés')
def _(): a, b, c, d = -.85, .85, 1.0, 2.4; _mur([(a, b, c, d)], 34); K.appui(a, b, c); K.fenetre(a, b, c, d, 5, 4, casse=((1, 2), (3, 0), (4, 3)))
@asset('enduit-baie', 'facades', 'mur d\'usine enduit de crème, grande baie noire ouverte')
def _():
    a, b, c, d = -1.25, 1.25, .75, 2.75; _mur([(a, b, c, d)], 35); K.appui(a, b, c); no = Q.matiere('interieur_sombre', (.020, .016, .012), (.012, .010, .008), .9, 'pierre', 20, .001); A.maille('noir', [(a - .05, 1.4, c - .05), (b + .05, 1.4, c - .05), (b + .05, 1.4, d + .05), (a - .05, 1.4, d + .05)], [(0, 1, 2, 3)], no)
    for q in ([(a, .29, c), (a, 1.4, c), (a, 1.4, d), (a, .29, d)], [(b, 1.4, c), (b, .29, c), (b, .29, d), (b, 1.4, d)], [(a, .29, d), (a, 1.4, d), (b, 1.4, d), (b, .29, d)], [(a, 1.4, c), (a, .29, c), (b, .29, c), (b, 1.4, c)]): A.maille('dedans', q, [(0, 1, 2, 3)], enduit())
    n = noirci(); [A.tube('barre', [(a, .16, z), (b, .16, z)], .020, n, 14) for z in (c + .55, c + 1.0)]; A.tube('montant', [(0, .16, c), (0, .16, c + 1.0)], .020, n, 14); A.tube('conduite', [(a, .8, d - .3), (b, .8, d - .3)], .07, galva(.8), 20)
@asset('toit-croupe-tole', 'facades', 'toit à quatre pans en tôle ondulée, pour un bâtiment de 8 m sur 8 m')
def _():
    g = galva(1.0, (.33, .37, .43)); L_, D, h, fa = 8.7, 8.7, 2.5, 1.6; pas, am = .10, .013      # fa : longueur du faîtage
    def pan(l, t0, prof, lac):      # l : longueur de l'égout, t0 : longueur du haut
        nx = int(l / pas * 10); x = np.linspace(-l / 2, l / 2, nx + 1); lim = np.clip((l / 2 - np.abs(x)) / max(1e-6, (l - t0) / 2), .004, 1); nz = 22; t = np.linspace(0, 1, nz + 1)[:, None] * lim; X = np.broadcast_to(x, t.shape); o = am * np.cos(X / pas * TAU) + .010 * A._bruit(np.stack([X, t * 4, 0 * t], -1).reshape(-1, 3), 1.6, int(lac * 9) + 3).reshape(t.shape); pe = math.atan2(h, prof); V = np.stack([X, -D / 2 + t * prof - o * math.sin(pe), t * h + o * math.cos(pe)], -1).reshape(-1, 3); n = nx + 1; f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(nz) for j in range(nx)]; q = A.maille('tole', V, f, g, repere=V[:, [1, 0, 2]] + [lac * 3, 0, 0], angle=60); attr(q, 'rouil', lambda p: .12 + .40 * A._bruit(p, 1.1, 8)); attr(q, 'coule', lambda p: .5 + 0 * p[:, 0]); A.place(q, (0, 0, 0), (0, 0, lac))
    pan(L_, fa, D / 2, 0); pan(L_, fa, D / 2, PI); pan(D, .02, (L_ - fa) / 2, PI / 2); pan(D, .02, (L_ - fa) / 2, -PI / 2)
    F = [(-fa / 2, 0, h + .03), (fa / 2, 0, h + .03)]; [A.tube('faitiere', q, .075, g, 14) for q in ([F[0], F[1]], *[[(sx * L_ / 2, sy * D / 2, .03), F[0] if sx < 0 else F[1]] for sx in (-1, 1) for sy in (-1, 1)])]
    for s in range(4): A.planche('rive', (8.7, .10, .16), noirci(), (*[(0, -4.33), (4.33, 0), (0, 4.33), (-4.33, 0)][s], -.08), (0, 0, s * PI / 2), ar=.004)
    A.planche('souche', (.62, .62, 1.1), K.betonb(), (2.4, 1.2, 1.75), ar=.02, jeu=.005); A.tour('mitron', [(.12, 0), (.14, .03), (.10, .08), (.10, .40, 'v'), (.08, .40, 'v'), (.08, .05)], rouille_(), (2.4, 1.2, 2.3), n=30, lis=3)
