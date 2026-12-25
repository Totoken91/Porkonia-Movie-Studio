"""Les figures historiques en porko-citoyens : Kenny Desaintfuscien (un coton-tige bouclé), Fatbass (un caisson de basses), Martin Plaisir (un S), Kevin Ranga (un blazer sur son cintre).
Kenny, Fatbass et Kevin suivent leurs portraits de la Porkopédia, Martin Plaisir son modèle d'origine (moteur-3d/personnages/martin-plaisir.jpg).
python historiques.py nom sortie.blend, ou nom_objets pour la version qui tient ses objets     (FIN=1.6 pour un essai rapide)"""
from lot3 import *

def maille(nom, v, q, mat, attr=None):
    """Un maillage tout fait, attaché à l'os en cours."""
    o = objet(nom, V(*np.zeros(3)) + np.asarray(v, F), np.asarray(q), mat, attr or {}); attacher(o, v); PIECES.append(o); return o
def cordes(nom, L, mat, t=(0, 0, 0), n=8, col=None):
    """Des dizaines de tubes d'un coup : L = [(points, rayons)]. Sert aux boucles et aux locks, trop nombreuses pour les champs de distance."""
    VV, Q, k0 = [], [], 0; a = np.arange(n) * 2 * np.pi / n
    for p, r in L:
        p = np.asarray(p, float); r = np.asarray(r, float); g = np.gradient(p, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); p = np.vstack([p[0] - g[0] * r[0] * .95, p[0] - g[0] * r[0] * .7, p, p[-1] + g[-1] * r[-1] * .7, p[-1] + g[-1] * r[-1] * .95]); r = np.r_[r[0] * .02, r[0] * .68, r, r[-1] * .68, r[-1] * .02]; g = np.vstack([g[0], g[0], g, g[-1], g[-1]])
        e = repere(g[0], (.31, .52, .79))[:, 0].astype(float); E1 = []
        for d in g: e = e - d * (e @ d); e /= np.linalg.norm(e); E1.append(e)
        E1 = np.array(E1); E2 = np.cross(g, E1); m = len(p); VV.append((p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * E1[:, None] + np.sin(a)[None, :, None] * E2[:, None])).reshape(-1, 3))
        i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); Q.append(k0 + np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1)); k0 += m * n
    v = np.vstack(VV); return maille(nom, v + np.asarray(t, float), np.vstack(Q), mat, dict(repos=v))
def prise_main(nom, E, p, doigts, rayons, peau, corne, t):
    """Une main aux deux doigts sculptés sur l'objet : doigts = deux chemins dans le repère de la main (côté, dos, avant)."""
    g = lambda q: V(*p) + E @ V(*q) * t; D = [[g(q) for q in d] for d in doigts]; r = [x * t for x in rayons]; P0 = [g((0, 0, -.02)), g((0, 0, .015)), g((0, -.004, .040))]
    def f(P):
        d = boudin(P, P0, [.025 * t, .032 * t, .035 * t])
        for q in D: d = smin(d, boudin(P, q, r), .010 * t)
        return d
    def col(P):
        k = np.zeros(len(P), F)
        for q in D: k = np.maximum(k, lisse(.030 * t, .025 * t, np.linalg.norm(P - (q[-1] + unit(q[-1] - q[-2]) * .010 * t), axis=1)))
        return {'c_peau': blend(base(P, corne[0]), k, corne[1])}
    a = np.array([g((0, 0, 0))] + [x for q in D for x in q]); return piece(nom, f, a.min(0) - .07, a.max(0) + .07, .0032, peau, col, 14000)
def main_pince(nom, E, p, peau, corne, t, ep=.007):
    """L'objet plat passe dans la fente : un doigt devant, un doigt derrière. Son plan est celui du dos et de l'avant de la main."""
    x = ep / t + .0215; return prise_main(nom, E, p, [[(s * .010, 0, .030), (s * .038, 0, .062), (s * (x + .012), 0, .100), (s * x, 0, .140)] for s in (-1, 1)], [.027, .027, .025, .021], peau, corne, t)
def main_poing(nom, E, p, peau, corne, t, barre=.012, ecart=.024):
    """Les deux doigts font le tour d'une barre (une anse, un manche) dirigée selon le côté de la main. Rend le centre de la barre."""
    rc = barre / t + .0195; cy, cz = -.030, .078; a = np.radians([80, 35, -15, -65, -115, -160]); chemin = [(0, -.004, .035)] + [(0, cy + rc * np.sin(x), cz + rc * np.cos(x)) for x in a]
    prise_main(nom, E, p, [[(s * ecart, y, z) for _, y, z in chemin] for s in (-1, 1)], [.024, .023, .0215, .0205, .020, .0195, .0185], peau, corne, t); return V(*p) + E @ V(0, cy, cz) * t
def poses_sur(f, pts, dy=0.):
    """Des points (x, z) posés sur le devant du visage."""
    return [sur(f, (x, -.6, z), (0, 1, 0))[0] + V(0, dy, 0) for x, z in pts]
def jean(H, J, R_, ourlet, evase=0.):
    """Un pantalon d'un seul tenant : H = [ellipsoïdes du bassin], J = points d'une jambe (x > 0), R_ = rayons."""
    def f(P):
        d = np.full(len(P), 9., F)
        for c, r in H: d = smin(d, ell(P, c, r), .06)
        A, B = (smin(d, boudin(P, [(k * x, y, z) for x, y, z in J], R_), .03) for k in (-1, 1)); k = .03 * lisse(J[1][2], J[0][2], P[:, 2]) + 1e-4; d = np.minimum(A, B) - np.maximum(k - np.abs(A - B), 0) ** 2 / k * .25      # les jambes ne se collent qu'à l'entrejambe
        return smax(d, ourlet - P[:, 2], .008)
    return f
def poids_jambes(zh, zg, l=.05):
    def w(v): c = lisse(zh + .02, zh - .09, v[:, 2]); g = lisse(zg + l, zg - l, v[:, 2]); r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * (1 - g) * r, 'tibia.R': c * g * r, 'cuisse.L': c * (1 - g) * (1 - r), 'tibia.L': c * g * (1 - r)}
    return w

def paillettes(nom, coul):
    """Satin pailleté : chaque écaille penche à sa façon, quelques-unes attrapent la lumière."""
    m = M(nom); c = lin(coul); v = m.n('TexVoronoi', 0, Vector=m.objet(), Scale=165.); x = v.node; h, g, _ = m.sep(x.outputs['Color']); fonce = m.mel(m.math('MULTIPLY', h, .55), c, tuple(q * .45 for q in c)); eclat = m.math('MULTIPLY', m.math('GREATER_THAN', g, .84), m.math('LESS_THAN', v, .29)); clair = tuple(q * .25 + .75 for q in c)
    m.bosse(h, .0012, .55); m.met(m.b, Base_Color=m.mel(eclat, fonce, clair), Metallic=.35, Roughness=.34, Coat_Weight=.35, Coat_Roughness=.15, Emission_Color=clair, Emission_Strength=m.math('MULTIPLY', eclat, .55)); return m.m

def kenny(objets=False):
    """Un coton-tige : un corps tout simple en noir, et par-dessus une énorme boule de boucles."""
    TE = '#B97A58'; t = V(0, -.03, .90); A3 = ((.140, .0, .82), (.255, .03, .65), (.33, -.06, .50)); J3 = ((.078, .0, .47), (.094, -.015, .29), (.100, .015, .11)); corps(*A3, *J3, .50, .62, (0, -.01, .87)); TR = fondu('bassin', 'buste', .52, .70); lier(TR)
    pm = peau_mat('kd'); pull = pate('pull-kd', '#28262D', rug=.85); cote_ = pate('cotes-kd', '#1E1C22', rug=.85); den = pate('jean-kd', '#4A4C57', rug=.8); toile = pate('toile-kd', '#45424A', rug=.8); gom = pate('gomme-kd', '#EDE6D6'); chev = pate('boucles', '#2E1F1A', rug=.50, coat=.08); sourc = pate('sourcil-kd', '#231814', rug=.6); ecaille = uni('ecaille-kd', '#1E1715', .2, 0, 1.); or_ = uni('or-kd', '#D9A94A', .2, 1.); listing = pate('listing', attr='c_peau', rug=.8, grain=.2); laiton = uni('laiton-kd', '#B98A3E', .3, 1.); cuir = pate('ceinture-kd', '#1A1719', rug=.4)
    # le pull : ample, il blouse sur la ceinture
    def T(P): d = smin(ell(P, (0, .0, .785), (.185, .130, .135)), boudin(P, [(0, .005, .575), (0, -.005, .66), (0, .0, .78)], [.150, .160, .140]), .06); return d - .005 * np.sin(P[:, 2] * 75 + 9 * P[:, 0] + 3 * np.sin(P[:, 1] * 20)) * lisse(.74, .60, P[:, 2])
    lo, hi = (-.27, -.25, .44), (.27, .25, .96); piece('pull', lambda P: smax(T(P), .545 - P[:, 2], .02), lo, hi, .0048, pull, None, 30000)
    piece('bord-pull', lambda P: smax(np.abs(np.hypot(P[:, 0], P[:, 1]) - .146) - .012 - .0022 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 60), np.abs(P[:, 2] - .535) - .026, .008), lo, hi, .0040, cote_, None, 20000)
    lier('buste'); piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0] / 1.05, P[:, 1] + .008) - .083) - .015, np.abs(P[:, 2] - .893 - .16 * P[:, 1]) - .019, .010), (-.15, -.15, .82), (.15, .15, .96), .0038, cote_, None, 9000)
    lier(fondu('buste', 'tete', .87, .95)); tube('cou', [(0, .0, .84), (0, -.015, .97)], [.064, .066], pm, col=lambda v: {'c_peau': base(v, TE)})
    lier(poids_jambes(.47, .29)); f = jean([((0, .012, .490), (.158, .142, .085))], [(.080, .005, .46), (.096, -.014, .30), (.102, .004, .17), (.104, .018, .070)], [.094, .078, .076, .092], .045)
    piece('jean', lambda P: f(P) - .008 * np.sin(P[:, 2] * 125 + 14 * P[:, 0] + 10 * P[:, 1]) * lisse(.21, .10, P[:, 2]) - .004 * np.sin(P[:, 2] * 90 - 20 * P[:, 1]) * np.exp(-((P[:, 2] - .30) / .05) ** 2), (-.26, -.22, .02), (.26, .22, .60), .0046, den, None, 36000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); av = (k * .30, -1, 0); p0 = V(k * .103, .034, 0); L_, W_, h_ = .235, .064, .66; basket('bas' + n, p0, av, toile, gom, gom, L_, W_, h_); E_ = repere(av, (0, 0, 1)); next(o for o in PIECES if o.name == f'bas{n}bout').data.materials[0] = toile      # le bout reste sombre, comme sur la référence
        for i in range(3):      # les bandes claires sur le côté
            def bande(P, i=i): q = (P - p0) @ E_ / V(1, h_, 1); return smax(smin(ell(q, (0, .035, L_ * .55), (W_ * 1.02, .062, L_ * .46)), boudin(q, [(0, .04, .02), (0, .11, .015), (0, .17, .005)], [W_ * .92, W_ * .82, W_ * .80]), .035) - .004, np.maximum(np.maximum(np.abs(q[:, 2] - .078 - .026 * i + .45 * (q[:, 1] - .05)) - .0075, np.abs(q[:, 1] - .066) - .026), .022 - np.abs(q[:, 0])), .003)
            c = p0 + E_ @ V(0, .05, .08); piece(f'bande{n}{i}', bande, c - .14, c + .14, .0034, gom, None, 3000)
        # la manche roulée au coude, l'avant-bras nu
        L = cote(A3, k); a, b = np.array(L[1]), np.array(L[2]); u = unit(b - a); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); m_ = a + u * .035
        tube('manche' + n, [L[0], (np.array(L[0]) + a) / 2 + V(0, .005, 0), a, m_], [.082, .074, .068, .066], pull, f2=lambda P, d: d - plis(P, [L[0], a, m_], .16, .10, .006)); tube('roule' + n, [m_ - u * .022, m_ + u * .040], [.070, .064], pull, .004, f2=lambda P, d: smax(d - .007 * np.sin((P - m_) @ V(*u) * 230 + 3 * np.sin(np.arctan2((P - m_)[:, 2], (P - m_)[:, 1]) * 2)), np.abs((P - m_) @ V(*u) - .008) - .034, .010))
        tube('avbras' + n, [a + u * .03, (a + b) / 2, b], [.043, .040, .034], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n)
        if k > 0 or not objets: main('main' + n, q + u * .006, vv, dd, (None, pm), (TE, '#4A2C20'), .40, .30, 1.12)
        else: anse = main_poing('main' + n, E, q + u * .006, pm, (TE, '#4A2C20'), 1.12, .013, .0235)
    if objets:
        # la chope, par l'anse, dans la main droite
        import charger as B; from mathutils import Matrix
        q, _, _, E = prise(A3[2], A3[1], -1); EC = 1.50; c = B.poser('chope-douzi-pleine'); X_ = np.stack([-E[:, 2], E[:, 1], E[:, 0]], 1); o_ = anse - X_ @ V(.090, 0, .083) * EC; m = np.eye(4); m[:3, :3] = X_ * EC; m[:3, 3] = o_; c.matrix_world = Matrix(m.tolist()); c['os'] = 'main.R'
    # le listing perforé, coincé dans la ceinture, plié en accordéon
    lier('bassin'); os_neuf('papier', 'bassin', (.118, -.150, .530)); os_neuf('papier2', 'papier', (.120, -.165, .36)); nx, nz = 61, 300; X, Z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); pli = np.abs((Z * 6.0) % 2 - 1); H_ = .335
    vz = .545 - Z * H_; vx = .108 + X * .040 + .012 * (vz < 0) + Z * .014 * np.sin(Z * 5); vy = -.158 - .026 * (1 - pli) * lisse(.03, .15, Z) - .10 * (vx - .108) * -2.2 - .012 * Z; v = np.stack([vx, vy, vz], -1).reshape(-1, 3)
    ligne = ((Z * 48) % 1 < .40) & (np.abs(X) < .70) & (X < -.5 + 1.2 * np.abs(np.sin(np.floor(Z * 48) * 12.99))) & (((X * 9 + np.floor(Z * 48) * .37) % 1) < .8); trou = (np.hypot((np.abs(X) - .88) * .040, (((Z * 30) % 1) - .5) / 30 * H_) < .0027); c_ = blend(base(v, '#F4EFE4'), ligne.ravel() * .62, '#4A5674'); c_ = blend(c_, ((np.floor(Z * 48 / 4) % 2) * .55 * (np.abs(X) < .76)).ravel(), '#CFE3CF')
    i, j = np.meshgrid(np.arange(nz - 1), np.arange(nx - 1), indexing='ij'); garde_ = ~(trou[:-1, :-1] | trou[1:, 1:]).ravel(); q4 = np.stack([i * nx + j, (i + 1) * nx + j, (i + 1) * nx + j + 1, i * nx + j + 1], -1).reshape(-1, 4)[garde_]
    lier(lambda v: (lambda a, b: {'bassin': 1 - a, 'papier': a - b, 'papier2': b})(lisse(.525, .47, v[:, 2]), lisse(.40, .30, v[:, 2]) * lisse(.525, .47, v[:, 2]))); maille('listing', v, q4, listing, {'c_peau': c_})
    # la tête : fine, un groin droit, la bouche tranquille
    lier(oreilles_os((.150, -.03, .13), t, .05)); oD, iD = oreille((.140, -.035, .135), (.94, -.30, .10), (.25, -1, .1), .200, .070, .45, 1.6, .55, .019); oG, iG = oreille((-.140, -.035, .135), (-.94, -.30, .02), (-.25, -1, .1), .200, .070, .45, 1.6, .55, .019); GRO = ((0, -.232, .080), (.064, .026, .048), rot('x', -8)); BC = []
    def tete(P):
        d = ell(P, (0, .01, .150), (.160, .150, .165)); d = smin(d, smin(ell(P, (-.075, -.060, .050), (.085, .092, .078)), ell(P, (.075, -.060, .050), (.085, .092, .078)), .04), .05); d = smin(d, ell(P, (0, -.075, -.012), (.078, .075, .046)), .04); d = smin(d, boudin(P, [(0, -.10, .085), (0, -.208, .080)], [.064, .050]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, .022, -.258, .082, (.0105, .030, .015), .007); return smax(d, -boudin(P, BC, [.0025, .0050, .0058, .0050, .0025]), .006) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in ((-.040, .004), (-.020, .000), (.004, -.001), (.028, .002), (.048, .013))]
    def col(v):
        c = base(v, TE); c = joues(c, v, (.105, -.125, .055), .055, '#A85A42', .5); c = blend(c, .30 * lisse(.05, -.02, v[:, 2]) * lisse(-.02, -.09, v[:, 1]), '#7A4C3A'); c = teinte_groin(c, v, GRO, .022, -.258, .082, '#A5614C', (.0095, .030, .014)); c = blend(c, lisse(.0035, .0, boudin(v, BC, [.0025, .0050, .0058, .0050, .0025])), '#7A3A30'); return {'c_peau': blend(blend(c, iD(v), '#9F5C49'), iG(v), '#9F5C49')}
    piece('tete', tete, (-.40, -.32, -.10), (.40, .20, .34), .0040, pm, col, 55000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .066, -.118, .188), r=.056, pup=.46, bas=.72, paup='#A2694B', mat=pm) for k in (-1, 1)], t, '#1C100C'); sourcils_os(t, .066, -.15, .262)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * .024, .254), (s * .068, .266), (s * .110, .256))), [.009, .013, .006], sourc)
    # les lunettes : le haut en écaille, le bas en fil doré
    lier('tete'); yl = lambda x: -.196 + .55 * np.maximum(np.abs(x) - .070, 0) ** 1.15
    def cercle(a): c, s = np.cos(a), np.sin(a); return .058 * np.sign(c) * np.abs(c) ** .72, .046 * np.sign(s) * np.abs(s) ** .78
    for k in (-1, 1):
        P_ = lambda a: [(k * (.069 + cercle(x)[0]), yl(.069 + cercle(x)[0]), .186 + cercle(x)[1]) for x in a]; haut = P_(np.linspace(-.12, np.pi + .12, 11)); bas_ = P_(np.linspace(np.pi, 2 * np.pi, 13)); pp(f'monture{k}', haut, [.0085] + [.0105] * 9 + [.0085], ecaille, .0028); pp(f'fil{k}', bas_, [.0040] * 13, or_, .0020)
        pp(f'branche{k}', [(k * .126, yl(.126), .200), (k * .156, -.120, .196), (k * .166, -.03, .180)], [.0075, .0065, .006], ecaille, .0028)
    pp('pont', [(-.016, -.197, .196), (0, -.203, .202), (.016, -.197, .196)], [.0055] * 3, or_, .0022)
    # la boule de boucles : une masse sombre, puis des centaines de tire-bouchons
    os_neuf('afro', 'tete', V(0, .05, .22) + t); lier(lambda v: (lambda w: {'afro': w, 'tete': 1 - w})(lisse(.16, .30, np.linalg.norm((v - t - V(0, .04, .14)), axis=1)))); CC = V(0, .060, .215); RR = V(.262, .232, .250)
    piece('masse', lambda P: smax(ell(P, CC, RR * .93), -smax(smax(P[:, 1] + .015, P[:, 2] - .300, .03), np.abs(P[:, 0]) - .30, .03), .03), (-.30, -.24, -.08), (.30, .34, .50), .0055, chev, None, 14000, **bb)
    g = np.random.default_rng(7); N_ = 620; i = np.arange(N_) + .5; z = 1 - 2 * i / N_; ph = i * 2.39996; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); L = []
    def boucle(p, a, Rb, tours, pas, r):
        n = int(tours * 11) + 2; s = np.linspace(0, tours, n); E = repere(a, (.2, .3, .9)).astype(float); f0 = g.uniform(0, 6.28); sens = g.choice((-1, 1)); w = Rb * (.55 + .45 * np.minimum(s / .5, 1)) * (1 - .25 * s / tours); return np.asarray(p, float) + (np.cos(sens * 6.283 * s + f0) * w)[:, None] * E[:, 0] + (np.sin(sens * 6.283 * s + f0) * w)[:, None] * E[:, 1] + (s * pas)[:, None] * E[:, 2], r * (1 - .55 * lisse(.65, 1, s / tours))
    for d in D:
        p = np.array(CC) + np.array(RR) * d * .95; nrm = unit(d / np.array(RR))
        if (p[1] < -.035 and p[2] < .318) or p[2] < -.030 or (p[1] < .03 and p[2] < .02): continue
        front = lisse(-.04, -.14, p[1]) * lisse(.42, .30, p[2]); a = unit(nrm * (.9 - .5 * front) + g.normal(0, .42, 3) + np.array((0, -.15, -.95)) * front); L.append(boucle(p, a, g.uniform(.021, .031), g.uniform(1.5, 2.5), g.uniform(.018, .026), g.uniform(.0095, .0125)))
    for x, y, zz, dx in ((-.105, -.135, .318, -.1), (-.055, -.158, .335, .12), (-.005, -.164, .330, -.12), (.050, -.158, .338, .1), (.100, -.138, .320, .15), (.03, -.150, .350, -.2), (-.08, -.143, .350, .2)): L.append(boucle((x, y, zz), unit((dx, -.18, -1)), .017, 1.9, .020, .0095))      # la frange tombe en ressorts
    for s in (-1, 1):      # les tempes : la masse ne doit pas se voir de face
        for x in (.150, .185, .220, .250):
            for zz in np.arange(.03, .33, .036):
                if x < .17 and .06 < zz < .19: continue
                if ((x - .0) / .285) ** 2 + ((zz - .215) / .26) ** 2 > 1: continue
                L.append(boucle((s * (x + g.normal(0, .006)), -.005 + g.normal(0, .008), zz + g.normal(0, .006)), unit((s * .5 + g.normal(0, .3), -1, g.normal(-.2, .3))), g.uniform(.020, .027), 1.7, .019, .0105))
    for x, y, zz in ((.06, .05, .455), (-.10, .08, .445), (.17, .04, .40), (-.22, .02, .34), (.0, .12, .46), (.245, .05, .28)): d = unit((np.array((x, y, zz)) - np.array(CC)) + (0, 0, .05)); L.append(boucle((x, y, zz), d, .020, 3.0, .025, .0085))      # quelques rebelles
    cordes('boucles', L, chev, t)

def fatbass(objets=False):
    """Un caisson de basses : carré, massif, posé là. Lieutenant par la veste, DJ par le casque."""
    TE = '#8C5B45'; t = V(0, -.06, 1.12); A3 = ((.300, .02, .985), (.475, .05, .770), (.545, -.07, .560)); J3 = ((.150, .02, .42), (.172, -.02, .26), (.178, .02, .11)); corps(*A3, *J3, .46, .64, (0, -.01, 1.08)); TR = fondu('bassin', 'buste', .46, .76); lier(TR)
    pm = peau_mat('fb'); sweat = pate('sweat', '#D11F2A', rug=.8); mar = pate('vareuse', '#232A47', rug=.75); mar2 = pate('vareuse-revers', '#1A2038', rug=.6); den = pate('jean-fb', '#38415A', rug=.8); toile = pate('basket-fb', '#F0EBDF', rug=.6); rouge = pate('basket-r', '#C9242C'); gom = pate('gomme-fb', '#F7F3E9'); or_ = uni('or-fb', '#E8B548', .22, 1.); locks = pate('locks', '#2C1E19', rug=.62); alu = uni('alu', '#CDD0D6', .22, 1.); mousse = uni('coussin', '#19181C', .45, 0, .3); blanc = pate('coiffe', '#F7F4EC'); vernis = uni('visiere-fb', '#131216', .12, 0, 1.); vin = pate('vinyle', attr='c_peau', rug=.20, coat=.8, grain=.0); cord = pate('cordon', '#F3EEE2')
    def E_(P): d = smin(boudin(P, [(-.255, .015, .985), (0, .03, 1.005), (.255, .015, .985)], [.118, .150, .118]), ell(P, (0, .035, .79), (.345, .235, .265)), .13); d = smin(d, ell(P, (0, -.085, .690), (.345, .275, .215)), .12); return smin(d, ell(P, (0, -.06, .92), (.24, .175, .13)), .08)
    lo, hi = (-.50, -.46, .34), (.50, .44, 1.24)
    piece('sweat', lambda P: smax(E_(P) - .004 * np.sin(P[:, 2] * 60 + 6 * np.abs(P[:, 0])) * lisse(.66, .54, P[:, 2]), .480 - P[:, 2], .02), lo, hi, .0062, sweat, None, 36000)
    piece('bord-sweat', lambda P: smax(np.abs(E_(P + V(0, 0, -.035)) + .012) - .013 - .0024 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 70), np.abs(P[:, 2] - .485) - .028, .008), lo, hi, .0050, sweat, None, 24000)
    piece('poche', lambda P: smax(E_(P) - .016, np.maximum(np.maximum(np.abs(P[:, 0]) - .165 + .42 * np.maximum(P[:, 2] - .60, 0), np.abs(P[:, 2] - .605) - .070), P[:, 1]), .010), lo, hi, .0050, sweat, None, 12000)
    # la capuche, en bourrelet autour du cou
    lier('buste'); CA = [(.0, -.205, .985), (.115, -.165, 1.045), (.190, -.03, 1.115), (.150, .125, 1.130), (0, .185, 1.120), (-.150, .125, 1.130), (-.190, -.03, 1.115), (-.115, -.165, 1.045), (.0, -.205, .985)]; piece('capuche', lambda P: smin(boudin(P, CA, [.028, .040, .052, .062, .066, .062, .052, .040, .028]), ell(P, (0, .235, 1.035), (.165, .075, .115)), .05), (-.32, -.30, .86), (.32, .36, 1.24), .0055, sweat, None, 24000)
    for s in (-1, 1): p = [sur(E_, (s * x, -.8, z), (0, 1, 0))[0] + V(0, -.012, 0) for x, z in ((.034, .985), (.046, .92), (.052, .85), (.050, .79 - .03 * (s > 0)))]; tube(f'cordon{s}', p, [.0085] * 4, cord, .0028); tube(f'ferret{s}', [p[-1] + V(0, 0, .008), p[-1] - V(0, 0, .028)], [.0105, .0100], or_, .0028)
    # la vareuse, grande ouverte
    ou = lambda P: np.interp(P[:, 2], (.40, .55, .70, .85, 1.0, 1.08), (.215, .195, .165, .130, .100, .10)).astype(F)
    def coupe(P):      # le bas de la veste tombe droit, il ne remonte pas sous le ventre
        r = np.interp(P[:, 2], (.36, .50, .62, .74), (.318, .306, .292, .272)); j = smax((np.hypot(P[:, 0] / 1.19, P[:, 1] + .015) - r - .006 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 7) * lisse(.60, .40, P[:, 2])) * .85, P[:, 2] - .74, .02); return smin(E_(P) - .026, j, .05)
    fr = lambda P: smax(smax(smax(coupe(P), .385 - P[:, 2], .012), -(E_(P) - .004), .004), -np.maximum(np.abs(P[:, 0]) - ou(P), P[:, 1] + .0), .012)
    def ep(v): w = lisse(.24, .40, np.abs(v[:, 0])) * lisse(.80, .95, v[:, 2]) * .75; b = TR(v); return {'bassin': b['bassin'] * (1 - w), 'buste': b['buste'] * (1 - w), 'bras.R': w * (v[:, 0] < 0), 'bras.L': w * (v[:, 0] > 0)}
    lier(ep); piece('vareuse', fr, lo, hi, .0058, mar, None, 60000); lier(TR)
    for s in (-1, 1):
        lar = lambda P: .040 * lisse(.60, .90, P[:, 2]); piece(f'revers{s}', lambda P: smax(E_(P) - .042, np.maximum(np.abs(s * P[:, 0] - ou(P) - lar(P) * .9) - .008 - lar(P), np.maximum(np.maximum(P[:, 1] + .03, .62 - P[:, 2]), P[:, 2] - 1.05)), .010), lo, hi, .0052, mar2, None, 12000)
        for i, zz in enumerate((.56, .67, .78)): p, n = sur(fr, (s * (.262 - .02 * i), -.8, zz), (0, 1, 0)); bouton(f'b{s}{i}', p, n, .021, or_)
        # les galons d'épaule : trois barres d'or
        lier('bras.' + 'RL'[s > 0] if False else ep); PL = lambda P: smax(E_(P) - .046, np.maximum(np.abs(np.abs(P[:, 0]) - .265) - .090, np.maximum(np.abs(P[:, 1] - .015) - .050, .95 - P[:, 2])), .008); sx = lambda P: -s * P[:, 0]
        piece(f'patte{s}', lambda P: smax(PL(P), sx(P), .001), (s * .27 - .14, -.09, .93), (s * .27 + .14, .12, 1.22), .0045, mar2, None, 6000)
        for i in range(3): piece(f'galon{s}{i}', lambda P: smax(smax(E_(P) - .051, np.maximum(np.abs(s * P[:, 0] - .235 - .040 * i) - .0105, np.maximum(np.abs(P[:, 1] - .015) - .053, .95 - P[:, 2])), .004), sx(P), .001), (s * .27 - .14, -.09, .93), (s * .27 + .14, .12, 1.22), .0040, or_, None, 3500)
        lier(TR)
    lier(poids_jambes(.42, .26)); f = jean([((0, .015, .455), (.300, .235, .110))], [(.150, .02, .42), (.172, -.015, .28), (.180, .01, .17), (.180, .022, .078)], [.150, .122, .116, .132], .055); piece('jean', lambda P: f(P) - .009 * np.sin(P[:, 2] * 110 + 12 * P[:, 0]) * lisse(.24, .12, P[:, 2]), (-.42, -.34, .03), (.42, .34, .62), .0058, den, None, 34000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); basket('bas' + n, (k * .180, .048, 0), (k * .38, -1, 0), rouge, gom, gom, .265, .088, .80)
        L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); bras(n, k, A3, [.128, .110, .092], mar, None, .08, .009)
        for i, d_ in enumerate((.062, .032)): c_ = b - u * d_; tube(f'or{n}{i}', [c_ - u * .02, c_ + u * .02], [.101 + .002 * i, .099 + .002 * i], or_, .0042, f2=lambda P, d: smax(d, np.abs((P - c_) @ V(*u)) - .0085, .004))
        tube('poignet' + n, [b - u * .02, b + u * .030], [.076, .070], sweat, .0042, f2=lambda P, d: smax(d, (P - b) @ V(*u) - .034, .008)); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n)
        if objets: main_pince('main' + n, E, q + u * .030, pm, (TE, '#33201A'), 1.5)
        else: main('main' + n, q + u * .012, vv, dd, (None, pm), (TE, '#33201A'), .45, .45, 1.5)
    if objets:
        # le vinyle, tenu par le bord ; il a son os pour tourner
        q, _, _, E = prise(A3[2], A3[1], 1); g_ = lambda x, y, z: V(*q) + E @ V(x, y, z); c = V(*q) + E[:, 2] * (.030 + .130 + .180); nr = E[:, 0]; os_neuf('vinyle', 'main.L', c, c + nr * .06); lier('vinyle')
        def sillons(v): u_ = (v - c) @ E; r = np.hypot(u_[:, 1], u_[:, 2]); a = np.arctan2(u_[:, 1], u_[:, 2]); k = base(v, '#141318'); k = blend(k, .55 * (np.sin(r * 900) > .3) * (r > .072), '#2E2C35'); k = blend(k, .5 * (np.abs(np.sin(r * 62)) > .985) * (r > .075), '#56535F'); k = blend(k, lisse(.0655, .0640, r), '#D11F2A'); k = blend(k, lisse(.004, .002, np.abs(r - .052)), '#F6E9C8'); return {'c_peau': blend(k, (r < .046) * (np.abs(((a / 6.2832 * 6) % 1) - .5) < .10) * (r > .022), '#F6E9C8')}
        piece('vinyle', lambda P: (lambda u_: smax(smax(np.hypot(u_[:, 1], u_[:, 2]) - .180, np.abs(u_[:, 0]) - .0065, .005), .0065 - np.hypot(u_[:, 1], u_[:, 2]), .002))((P - c) @ E), c - .24, c + .24, .0032, vin, sillons, 130000)
        # la casquette de lieutenant, pincée par la visière
        q, _, _, E = prise(A3[2], A3[1], -1); lier('main.R'); up = unit(E[:, 0] * .912 + E[:, 2] * .41); av = unit(E[:, 0] * .41 - E[:, 2] * .912); K = np.stack([np.cross(up, -av), -av, up], 1).astype(F); c = V(*q) + E[:, 2] * (.030 + .200) - av * .175 + up * .066; Q = lambda P: (P - c) @ K; lo2, hi2 = c - .27, c + .27; rr = lambda q: np.hypot(q[:, 0], q[:, 1])
        piece('cas-bandeau', lambda P: (lambda q: smax(rr(q) - .128, np.abs(q[:, 2]) - .032, .008))(Q(P)), lo2, hi2, .0045, mousse, None, 9000); piece('cas-coiffe', lambda P: (lambda q: smin(ell(q, (0, .005, .062), (.180, .172, .040)), ell(q, (0, .0, .040), (.135, .135, .030)), .02))(Q(P)), lo2, hi2, .0050, blanc, None, 14000); piece('cas-jonc', lambda P: (lambda q: smax(np.abs(rr(q) - .131) - .006, np.abs(q[:, 2] + .020) - .008, .004))(Q(P)), lo2, hi2, .0040, or_, None, 6000)
        piece('cas-visiere', lambda P: (lambda q: smax(np.maximum(np.hypot(q[:, 0], q[:, 1] + .078) - .142, .105 - rr(q)), np.abs(q[:, 2] + .030 + .45 * np.maximum(-q[:, 1] - .10, 0)) - .007, .007) * .8)(Q(P)), lo2, hi2, .0042, vernis, None, 7000)
        piece('cas-insigne', lambda P: (lambda q: smin(ell(q, (0, -.130, .012), (.024, .012, .024)), smin(ell(q, (-.030, -.127, .006), (.022, .008, .010), rot('y', 25)), ell(q, (.030, -.127, .006), (.022, .008, .010), rot('y', -25)), .004), .006))(Q(P)), lo2, hi2, .0030, or_, None, 4000)
    # la tête : large et calme, la mâchoire carrée
    lier(oreilles_os((.150, -.03, .27), t, .05)); oD, iD = oreille((.135, -.035, .262), (.86, -.18, .42), (.15, -1, .2), .200, .078, .70, 1.4, .5, .026); oG, iG = oreille((-.135, -.035, .262), (-.86, -.18, .42), (-.15, -1, .2), .200, .078, .70, 1.4, .5, .026); GRO = ((0, -.268, .108), (.088, .032, .062), rot('x', -8)); BC = []
    def tete(P):
        d = ell(P, (0, .01, .165), (.200, .180, .170)); d = smin(d, smin(ell(P, (-.115, -.055, .050), (.125, .128, .105)), ell(P, (.115, -.055, .050), (.125, .128, .105)), .05), .06); d = smin(d, ell(P, (0, -.075, -.030), (.150, .125, .070)), .05); d = smin(d, boudin(P, [(0, -.12, .110), (0, -.240, .106)], [.090, .070]), .04); d = smin(d, ell(P, *GRO), .014)
        d = smin(smin(d, oD(P), .022), oG(P), .022); d = narines(P, d, .031, -.300, .110, (.014, .034, .019)); return smax(d, -boudin(P, BC, [.003, .0062, .0072, .0062, .003]), .007) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in ((-.052, .008), (-.026, .004), (.002, .003), (.032, .005), (.060, .017))]
    def col(v): c = base(v, TE); c = joues(c, v, (.150, -.150, .060), .075, '#A24E3E', .55); c = teinte_groin(c, v, GRO, .031, -.300, .110, '#9C5E52', (.013, .034, .018)); c = blend(c, lisse(.004, .0, boudin(v, BC, [.003, .0062, .0072, .0062, .003])), '#4E1F1E'); return {'c_peau': blend(blend(c, iD(v), '#9A5A50'), iG(v), '#9A5A50')}
    piece('tete', tete, (-.40, -.36, -.13), (.40, .24, .44), .0043, pm, col, 60000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .074, -.142, .212), r=.054, pup=.46, bas=.62, paup='#7A4B39', mat=pm) for k in (-1, 1)], t, '#160D0A'); sourcils_os(t, .074, -.175, .285); poil = pate('poil-fb', '#1F1512', rug=.65); lier('tete')
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * .026, .278), (s * .076, .291), (s * .126, .278))), [.010, .015, .007], poil)
    # une fine moustache et un bouc, au ras de la peau
    lier('tete')
    for s in (-1, 1): pp(f'mous{s}', poses_sur(tete, ((s * .012, .033), (s * .040, .035), (s * .068, .029), (s * .088, .020)), -.001), [.004, .007, .006, .002], poil, .0024)
    bouc = lambda P: smax(tete(P) - .0085 - .0025 * np.sin(P[:, 0] * 260 + 40 * P[:, 2]), smin(ell(P, (0, -.20, -.058), (.052, .10, .032)), ell(P, (0, -.20, -.017), (.010, .10, .009)), .004), .007); piece('bouc', bouc, (-.08, -.27, -.13), (.08, -.05, .01), .0026, poil, None, 9000, **bb)
    # les locks : tirées en arrière depuis le front, nouées, puis elles tombent dans le dos
    CR = V(0, .015, .175); RC = np.array((.205, .186, .176)); NO = np.array((0., .245, .205)); lier('tete'); piece('calotte', lambda P: smax(ell(P, CR, RC), -(P[:, 1] * 1.0 + np.maximum(P[:, 2] - .22, 0) * .85 + .005), .02), (-.25, -.22, .02), (.25, .26, .40), .0050, locks, None, 9000, **bb); g = np.random.default_rng(4); L = []
    def lock(p, r, n=9): p, _ = courbe(p, np.ones(len(p)), n); s = np.linspace(0, 1, len(p)); m = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); return p, r * (1 + .13 * np.sin(s * m * 260 + g.uniform(0, 6)) + .08 * np.sin(s * m * 95 + g.uniform(0, 6))) * np.where(s > .93, 1 - 4.5 * (s - .93), 1)
    for i, a in enumerate(np.linspace(-1.92, 1.92, 21)):      # la naissance des cheveux fait un arc d'une tempe à l'autre
        d0 = unit((np.sin(a) * 1.0, -.58 + .20 * abs(a), max(np.cos(a) * .80, -.12) + .12)); d1 = unit(NO - np.array(CR)); pts = []
        pts.append(np.array(CR) + RC * unit(d0 + np.array((0, -.10, 0))) * .93)
        for s in np.linspace(0, 1, 7): d = unit(d0 * (1 - s) + d1 * s + np.array((np.sin(a) * .5, 0, .28 * np.cos(a))) * s * (1 - s)); pts.append(np.array(CR) + RC * d * (1.035 + .05 * np.sin(np.pi * s)))
        L.append(lock(pts, .0185))
    for a in np.linspace(-1.25, 1.25, 13):      # et celles de la nuque, qui remontent vers le nœud
        d0 = unit((np.sin(a), .10 + .55 * np.cos(a), -.42)); d1 = unit(NO - np.array(CR)); L.append(lock([np.array(CR) + RC * d0 * .93] + [np.array(CR) + RC * unit(d0 * (1 - s) + d1 * s) * (1.035 + .03 * np.sin(np.pi * s)) for s in np.linspace(0, 1, 5)], .0185))
    cordes('locks', L, locks, t, 9); c = NO + (0, .010, 0); piece('elastique', lambda P: ell(P, c, (.070, .024, .066)), c - .09, c + .09, .0038, rouge, None, 3000, **bb)
    os_neuf('locks1', 'tete', NO + np.array(t), NO + np.array(t) + (0, .08, -.14)); os_neuf('locks2', 'locks1', NO + np.array(t) + (0, .085, -.16), NO + np.array(t) + (0, .09, -.32)); lier(lambda v: (lambda a, b: {'tete': 1 - a, 'locks1': a - a * b, 'locks2': a * b})(lisse(.0, .07, v[:, 1] - t[1] - NO[1]), lisse(.02, -.14, v[:, 2] - t[2]))); L = []
    for i in range(28): a = i * 2.4; e = np.sqrt((i + .5) / 28); x, y = np.cos(a) * e, np.sin(a) * e; l = g.uniform(.33, .47); L.append(lock([NO + (x * .03, -.01, y * .03), NO + (x * .055, .050 + y * .015, .012 + y * .03), NO + (x * .105, .095 + y * .035, -.09), NO + (x * .145, .095 + y * .045, -.09 - l * .45), NO + (x * .155 + g.normal(0, .012), .085 + y * .048, -.09 - l)], .0185))
    cordes('queue', L, locks, t, 9)
    # le casque : deux enceintes sur les oreilles
    lier('tete'); a = np.linspace(-.02, np.pi + .02, 15); AR = [(.248 * np.cos(x), .045 - .01 * np.sin(x), .115 + .300 * np.sin(x)) for x in a]; pp('arceau', AR, [.017] * 15, alu, .0035, plat=((0, 1, 0), 1.0)); pp('mousse-arc', AR[4:-4], [.026] * 7, mousse, .0040)
    for s in (-1, 1):
        def disque(nom, x0, x1, r, m, k=.012, n=9000): piece(nom + str(s), lambda P: smax(np.hypot(P[:, 1] - .015, P[:, 2] - .105) - r, np.maximum(x0 - s * P[:, 0], s * P[:, 0] - x1), k) , (min(s * .16, s * .36), -.13, -.03), (max(s * .16, s * .36), .16, .24), .0040, m, None, n, **bb)
        disque('coussin', .190, .240, .098, mousse, .022); disque('coque', .236, .282, .086, alu); disque('membrane', .270, .293, .060, mousse, .006); disque('dome', .270, .302, .024, or_, .010, 4000)

def martin():
    """Un S : tout part des hanches. Chemise bordeaux ouverte, pattes d'eph' crème, sabots noirs."""
    TE = '#F0918F'; t = V(0, -.03, 1.36); A3 = ((.128, .0, 1.165), (.270, .03, 1.000), (.380, -.05, .845)); J3 = ((.082, .0, .72), (.108, -.025, .42), (.152, .01, .13)); corps(*A3, *J3, .74, .90, (0, -.01, 1.30)); TR = fondu('bassin', 'buste', .76, 1.00); lier(TR)
    pm = peau_mat('mp'); satin = pate('satin-mp', '#7C0D22', rug=.40, coat=.10); creme = pate('creme-mp', '#F1E8D5', rug=.7); corne = uni('sabot-mp', '#141216', .14, 0, 1.); cuir = pate('ceinture-mp', '#17151A', rug=.3, coat=.4); or_ = uni('or-mp', '#EBB648', .2, 1.); cil = uni('cil-mp', '#1B1114', .4); so = pate('sourcil-mp', '#7C2F33', rug=.6)
    def T(P): d = smin(ell(P, (0, .0, 1.095), (.138, .098, .125)), boudin(P, [(0, .005, .80), (0, .0, .90), (0, -.002, 1.02)], [.100, .080, .096]), .06); return smin(d, boudin(P, [(-.118, .0, 1.165), (0, .005, 1.180), (.118, .0, 1.165)], [.054, .060, .054]), .05)
    def Tp(P): d = T(P); return smax(d, -ell(P, (0, -.118, 1.075), (.007, .035, .085)), .02)      # un sillon entre les pectoraux
    lo, hi = (-.24, -.20, .70), (.24, .20, 1.30); piece('torse', lambda P: smax(Tp(P), .80 - P[:, 2], .01), lo, hi, .0042, pm, lambda v: {'c_peau': base(v, TE)}, 20000)
    ou = lambda P: np.interp(P[:, 2], (.80, .915, .97, 1.10, 1.20, 1.26), (-.02, .0, .022, .062, .074, .074)).astype(F)
    ch = lambda P: smax(smax(smax(T(P) - .012, -(T(P) - .001), .003), np.maximum(.785 - P[:, 2], P[:, 2] - 1.232), .008), -np.maximum(np.abs(P[:, 0]) - ou(P), P[:, 1]), .008); piece('chemise', lambda P: ch(P) - .0028 * np.sin(P[:, 2] * 110 + 30 * np.abs(P[:, 0])) * np.exp(-((P[:, 2] - .90) / .06) ** 2), lo, hi, .0040, satin, None, 36000)
    # le grand col pelle à tarte
    lier('buste')
    for s in (-1, 1): piece(f'col{s}', lambda P: (lambda x, z: smax(T(P) - .026 + 0 * x, np.maximum(np.maximum(-(x - ou(P) + .004), P[:, 1] - .005), np.maximum((x - .066) * .80 + (z - 1.215) * .60 - .066, -(z - 1.120) * .80 - (x - .110) * -.35 + 0 * z)), .008))(s * P[:, 0], P[:, 2]), lo, hi, .0040, satin, None, 9000)
    piece('col-dos', lambda P: smax(smax(np.abs(np.hypot(P[:, 0] / 1.15, P[:, 1] + .0) - .076) - .008, np.abs(P[:, 2] - 1.232) - .028, .008), -.045 - P[:, 1], .008), (-.15, -.12, 1.15), (.15, .13, 1.30), .0036, satin, None, 8000)
    lier(TR); p, n = sur(ch, (.0, -.5, .875), (0, 1, 0)); bouton('b0', p, n, .010, or_); p, n = sur(ch, (.0, -.5, .835), (0, 1, 0)); bouton('b1', p, n, .010, or_)
    # la chaîne en or et son cube de porc
    lier('buste'); CH = [sur(Tp, (x, -.5, z), (0, 1, 0))[0] + V(0, -.006, 0) for x, z in ((-.066, 1.205), (-.050, 1.150), (-.026, 1.108), (0, 1.092), (.026, 1.108), (.050, 1.150), (.066, 1.205))]; tube('chaine', CH, [.0060] * 7, or_, .0024, f2=lambda P, d: d + .0020 * np.sin(abscisse(P, CH) * 520)); c = CH[3] + V(0, -.004, -.022); piece('pendentif', lambda P: (lambda q: smax(smax(np.abs(q[:, 0]) - .013, np.abs(q[:, 1]) - .008, .004), np.abs(q[:, 2]) - .015, .004))((P - c)), c - .035, c + .035, .0022, or_, None, 2500)
    lier(fondu('buste', 'tete', 1.24, 1.36)); tube('cou', [(0, .0, 1.18), (0, .0, 1.28), (0, -.02, 1.42)], [.058, .050, .056], pm, .004, col=lambda v: {'c_peau': base(v, TE)})
    # le pantalon : serré jusqu'au genou, immense en bas
    lier(poids_jambes(.70, .42, .07)); f = jean([((0, .022, .725), (.158, .140, .095)), ((-.062, .062, .700), (.088, .092, .085)), ((.062, .062, .700), (.088, .092, .085))], [(.084, .005, .68), (.107, -.022, .43), (.134, -.005, .25), (.156, -.005, .055)], [.094, .066, .086, .142], .040)
    piece('pantalon', lambda P: smax(f(P) + .010 * lisse(.34, .08, P[:, 2]) * np.sin(np.arctan2(np.abs(P[:, 0]) - .152, P[:, 1]) * 6), P[:, 2] - .815, .008), (-.36, -.26, .01), (.36, .28, .86), .0048, creme, None, 44000)
    lier('bassin'); piece('ceinture', lambda P: smax(np.abs(np.hypot(P[:, 0] / 1.05, P[:, 1] * 1.03 - .004) - .114) - .009, np.abs(P[:, 2] - .806) - .020, .006), (-.2, -.2, .75), (.2, .2, .87), .0040, cuir, None, 9000); p = V(0, -.122, .806); piece('boucle', lambda P: smax(np.abs(smax(np.abs(P[:, 0]) - .030, np.abs(P[:, 2] - .806) - .022, .008)) - .006, np.abs(P[:, 1] - p[1]) - .007, .004), p - .05, p + .05, .0026, or_, None, 4000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); sabot('sab' + n, (k * .155, .055, .0), (k * .32, -1, 0), corne, .27, .076, .090); L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); bras(n, k, A3, [.060, .049, .044], satin, None, .05, .0045)
        lier('avant_bras.' + n); tube('manchette' + n, [b - u * .055, b + u * .012], [.047, .062], satin, .0036, f2=lambda P, d: smax(d, np.abs((P - b) @ V(*u) + .020) - .036, .006)); p = b - u * .030 + unit(np.cross(u, (0, 1, 0))) * .053 * -k; bouton('bm' + n, p, unit(np.cross(u, (0, 1, 0))) * -k, .008, or_)
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .015, vv, dd, (None, pm), (TE, CORNE), .55, .35, 1.05)
    # la tête : ronde, un gros groin, deux oreilles dressées, le regard de velours
    lier(oreilles_os((.080, .02, .26), t, .03)); oD, iD = oreille((.078, .020, .235), (.52, .02, .95), (.25, -1, .1), .245, .066, .22, 1.4, .42, .024); oG, iG = oreille((-.078, .020, .235), (-.60, .02, .88), (-.25, -1, .1), .245, .066, .30, 1.4, .42, .024); GRO = ((0, -.222, .092), (.074, .028, .060), rot('x', -8)); BC = []
    def tete(P):
        d = ell(P, (0, .01, .150), (.152, .145, .150)); d = smin(d, smin(ell(P, (-.070, -.055, .062), (.092, .096, .082)), ell(P, (.070, -.055, .062), (.092, .096, .082)), .04), .05); d = smin(d, ell(P, (0, -.075, .000), (.070, .072, .046)), .04); d = smin(d, boudin(P, [(0, -.09, .095), (0, -.196, .092)], [.074, .060]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .018), oG(P), .018); d = narines(P, d, .026, -.250, .094, (.0115, .030, .018), .007); return smax(d, -boudin(P, BC, [.0025, .0052, .0060, .0050, .0025]), .006) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in ((-.040, .006), (-.014, .000), (.016, .002), (.044, .014), (.060, .030))]
    def col(v): c = base(v, TE); c = joues(c, v, (.110, -.115, .062), .060, '#E2565E', .75); c = teinte_groin(c, v, GRO, .026, -.250, .094, '#DB6468', (.0105, .030, .017)); c = blend(c, lisse(.0035, .0, boudin(v, BC, [.0025, .0052, .0060, .0050, .0025])), '#8E2436'); return {'c_peau': blend(blend(c, iD(v), '#D9666C'), iG(v), '#D9666C')}
    piece('tete', tete, (-.34, -.30, -.07), (.34, .22, .54), .0040, pm, col, 55000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .063, -.112, .192), r=.053, pup=.50, bas=.66, paup='#CF6470', mat=pm) for k in (-1, 1)], t, '#24100F'); sourcils_os(t, .063, -.14, .268)
    for s in (-1, 1):
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * .020, .258), (s * .064, .276), (s * .106, .260)), .001), [.007, .0100, .0045], so); lier('paup.' + 'RL'[s > 0]); cx = V(s * .063, -.112, .192 - .14 * .053 + .002); a_ = np.linspace(-.75, 1.05, 7); pp(f'trait{s}', [cx + V(s * np.sin(a), -np.cos(a), 0) * .060 for a in a_], [.0022, .0042, .0046, .0046, .0046, .0042, .0026], cil, .0020)      # le trait de la paupière

def ecran_porkanime(W=150, H=240):
    """L'écran du téléphone : un porkanimé dessiné point par point, sous-titre compris. Rend une image (H, W, 3) de 0 à 1."""
    from PIL import Image, ImageDraw
    k = 4; w, h = W * k, H * k; im = Image.new('RGB', (w, h), '#6FC6EE'); d = ImageDraw.Draw(im); X = lambda x: x * w; Y = lambda y: y * h
    for i in range(28): a = i * 2 * np.pi / 28; d.polygon([(X(.5), Y(.42))] + [(X(.5) + 1.2 * h * np.cos(a + s), Y(.42) + 1.2 * h * np.sin(a + s)) for s in (0, .10)], fill='#FFF3B0')
    e = lambda x, y, rx, ry, c: d.ellipse([X(x) - rx * w, Y(y) - ry * w, X(x) + rx * w, Y(y) + ry * w], fill=c)
    for s in (-1, 1): d.polygon([(X(.5 + s * .16), Y(.30)), (X(.5 + s * .40), Y(.13)), (X(.5 + s * .38), Y(.36))], fill='#F28FA6')
    e(.5, .30, .37, .30, '#5B3FA8'); e(.5, .44, .35, .33, '#FFC2CC')
    for x0, x1, x2, y in ((.14, .22, .40, .43), (.32, .44, .56, .40), (.50, .68, .78, .41), (.68, .84, .87, .45)): d.polygon([(X(x0), Y(.27)), (X(x2), Y(.27)), (X(x1), Y(y))], fill='#5B3FA8')
    for s in (-1, 1): e(.5 + s * .17, .455, .095, .125, '#1D1430'); e(.5 + s * .17, .470, .075, .090, '#2E8FE0'); e(.5 + s * .17 - .03, .430, .035, .042, '#FFFFFF'); e(.5 + s * .17 + .03, .490, .018, .020, '#FFFFFF'); e(.5 + s * .27, .535, .055, .028, '#FF8FA0')
    e(.5, .535, .085, .055, '#F07C93'); e(.47, .535, .017, .026, '#A33A55'); e(.53, .535, .017, .026, '#A33A55'); d.pieslice([X(.43), Y(.565), X(.57), Y(.635)], 0, 180, fill='#B5223A')
    d.rectangle([0, Y(.70), w, h], fill='#17141F')
    for y, l in ((.745, .74), (.785, .52)): d.rounded_rectangle([X(.5 - l / 2), Y(y), X(.5 + l / 2), Y(y + .020)], 6, fill='#FFE14A')
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
def kevin(objets=False, scene=False):
    """Un blazer resté sur son cintre : des épaules trop larges, rien dedans, et une grosse tête perdue qui dépasse."""
    TE = '#9A6445'; t = V(0, -.085, 1.085); A3 = ((.235, .015, .925), (.345, .045, .705), (.405, -.06, .515)); J3 = ((.068, .01, .47), (.082, -.018, .28), (.086, .015, .11)); corps(*A3, *J3, .50, .66, (0, -.04, 1.05)); TR = fondu('bassin', 'buste', .50, .74); lier(TR)
    pm = peau_mat('kv'); gris = pate('blazer', '#8D9098', rug=.85); gris2 = pate('blazer-revers', '#7C7F88', rug=.8); noir = pate('chemise-kv', '#25222A', rug=.6); anth = pate('pantalon-kv', '#34333B', rug=.8); cuir = uni('chaussure-kv', '#18161A', .22, 0, .8); chev = pate('cheveux-kv', '#1B1416', rug=.42, coat=.12); poil = pate('sourcil-kv', '#1A1213', rug=.6); bou = uni('bouton-kv', '#33323A', .35); bois = pate('bois-kv', '#B98250', rug=.6); curry = pate('curry', '#B8660E', rug=.22, coat=.8, grain=.4); coque = uni('coque-kv', '#1C1B22', .25, 0, .8); ecran = pate('ecran-kv', attr='c_peau', rug=.25, coat=.7, grain=.0); mouch = pate('mouchoir', '#E9E1CC', rug=.9)
    if scene: gris = anth = paillettes('satin-kv', '#E8A90C'); gris2 = pate('revers-or', '#A8700A', rug=.32, coat=.35, grain=.3); noir = pate('chemise-scene', '#F7F3EA', rug=.65); bou = uni('or-kv', '#F3C65A', .2, 1.); crav = pate('cravate-kv', '#17151B', rug=.35, coat=.2)
    lo, hi = (-.40, -.30, .34), (.40, .32, 1.08)
    # la chemise noire, un corps étroit
    E_ = lambda P: boudin(P, [(0, .012, .50), (0, .0, .70), (0, -.004, .845)], [.112, .122, .098])
    piece('chemise', lambda P: smax(E_(P), .47 - P[:, 2], .01), (-.2, -.2, .40), (.2, .2, 1.04), .0048, noir, None, 16000)
    for i, z in enumerate((.84, .76, .68, .60)): p, n = sur(E_, (0, -.5, z), (0, 1, 0)); bouton(f'bc{i}', p, n, .009, bou)
    # le blazer : les épaulettes font une barre, le reste pend tout droit
    def B_(P):
        z = P[:, 2]; th = np.arctan2(P[:, 0], -P[:, 1]); r = np.interp(z, (.40, .52, .66, .80, .92), (.182, .172, .160, .158, .150)).astype(F) + .005 * np.sin(th * 7 + 1) * lisse(.62, .42, z)
        c = smax((np.hypot(P[:, 0] / 1.38, P[:, 1] - .008) - r) * .88, z - .905, .05); return smin(c, boudin(P, [(-.255, .015, .932), (-.10, .018, .948), (.10, .018, .948), (.255, .015, .932)], [.066, .078, .078, .066]), .05)
    ou = lambda P: np.interp(P[:, 2], (.40, .55, .66, .80, .92, 1.0), (.120, .082, .056, .062, .078, .085)).astype(F)
    fr = lambda P: smax(smax(smax(B_(P), .425 - P[:, 2] + .06 * np.maximum(.10 - np.abs(P[:, 0]), 0), .010), -(B_(P) + .016), .005), -np.maximum(np.abs(P[:, 0]) - ou(P), P[:, 1]), .012)
    trou = lambda P: .080 - np.hypot(P[:, 0], P[:, 1] + .010)      # l'encolure
    fr2 = lambda P: smax(smax(fr(P), np.where(P[:, 2] > .90, trou(P), -.05).astype(F), .012), -np.maximum(np.abs(P[:, 0]) - .005, np.maximum(P[:, 2] - .56, .05 - P[:, 1])), .006)
    def ep(v): w = lisse(.20, .33, np.abs(v[:, 0])) * lisse(.78, .92, v[:, 2]) * .7; b = TR(v); return {'bassin': b['bassin'] * (1 - w), 'buste': b['buste'] * (1 - w), 'bras.R': w * (v[:, 0] < 0), 'bras.L': w * (v[:, 0] > 0)}
    lier(ep); piece('blazer', fr2, lo, hi, .0050, gris, None, 150000)      # peu réduit : la réduction laisse des grains sur un tissu clair
    lier(TR)
    for s in (-1, 1):
        def rv(P, s=s): x = s * P[:, 0] - ou(P); l = .052 * lisse(.60, .84, P[:, 2]) + .006; d = np.maximum(np.abs(x - l * .5) - l * .56, np.maximum(P[:, 1], np.maximum(.60 - P[:, 2], P[:, 2] - .955))); return smax(smax(B_(P) - .012, d, .006), -np.maximum(np.abs(P[:, 2] - .862 + .55 * (x - .03)) - .0055, .026 - x), .003)
        piece(f'revers{s}', lambda P: smax(rv(P), -(B_(P) + .004), .003), lo, hi, .0040, gris2, None, 12000)
        piece(f'rabat{s}', lambda P: smax(B_(P) - .010, np.maximum(np.maximum(np.abs(s * P[:, 0] - .172) - .046, np.abs(P[:, 2] - .575 - .10 * (s * P[:, 0] - .17)) - .017), P[:, 1]), .006), lo, hi, .0042, gris2, None, 5000)
    for i, z in enumerate((.635, .555)): p, n = sur(B_, (.098 + .012 * i, -.5, z), (0, 1, 0)); bouton(f'bz{i}', p, n, .015, bou)
    piece('poitrine', lambda P: smax(B_(P) - .006, np.maximum(np.maximum(np.abs(P[:, 0] - .178) - .032, np.abs(P[:, 2] - .775 - .12 * (P[:, 0] - .178)) - .009), P[:, 1]), .004), lo, hi, .0036, gris2, None, 3000)
    if scene:      # la cravate noire du groupe
        piece('cravate', lambda P: smax(smax(E_(P) - .010, np.maximum(np.abs(P[:, 0]) - np.interp(P[:, 2], (.55, .60, .86, .90), (.003, .027, .012, .011)).astype(F), P[:, 1]), .005), np.maximum(.55 - P[:, 2], P[:, 2] - .90), .004), lo, hi, .0036, crav, None, 7000); k_ = V(0, -.098, .893); piece('noeud', lambda P: ell(P, k_, (.021, .017, .022)), k_ - .05, k_ + .05, .0028, crav, None, 2000)
    # le mouchoir, froissé, qui pend de la poche
    p, n = sur(B_, (.172, -.5, .570), (0, 1, 0)); n = unit(n); os_neuf('mouchoir', 'bassin', p); lier('mouchoir'); E = repere(n, (0, 0, 1))
    def mo(P): q = (P - p) @ E; r = .030 + .018 * lisse(.02, -.06, q[:, 1]); a = q[:, 0]; return smax(smax(np.abs(q[:, 2] - .026 - .009 * np.sin(a * 130 + q[:, 1] * 40) - .006 * np.sin(q[:, 1] * 95 + a * 30)) - .0045, np.abs(a + .10 * (q[:, 1] + .03)) - r, .005), np.maximum(q[:, 1] - .012, -.082 - q[:, 1] - .45 * np.abs(a)), .005) * .7
    if not scene: piece('mouchoir', mo, V(*p) - .12, V(*p) + .12, .0028, mouch, None, 7000)
    # le col ouvert de la chemise
    lier('buste'); piece('col', lambda P: smax(smax(np.abs(np.hypot(P[:, 0], P[:, 1] + .016) - .070 - .16 * np.maximum(.965 - P[:, 2], 0)) - .0065, np.abs(P[:, 2] - .955 - .25 * P[:, 1]) - .034 - .30 * np.maximum(-P[:, 1] - .045, 0), .006), -np.maximum(np.abs(P[:, 0]) - .012 - .30 * np.maximum(P[:, 2] - .885, 0), P[:, 1]), .006), (-.15, -.16, .84), (.15, .13, 1.06), .0034, noir, None, 11000)
    lier(fondu('buste', 'tete', .95, 1.07)); tube('cou', [(0, .0, .86), (0, -.012, .96), (0, -.055, 1.12)], [.060, .052, .056], pm, .004, col=lambda v: {'c_peau': base(v, TE)})
    # le pantalon droit, un peu court, et les chaussures de ville
    lier(poids_jambes(.47, .29)); f = jean([((0, .012, .500), (.138, .122, .085))], [(.068, .008, .46), (.083, -.012, .30), (.087, .006, .17), (.088, .014, .085)], [.078, .064, .058, .064], .070)
    piece('pantalon', lambda P: f(P) - .005 * np.sin(P[:, 2] * 120 + 12 * P[:, 0]) * lisse(.20, .10, P[:, 2]), (-.24, -.20, .04), (.24, .20, .62), .0045, anth, None, 30000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); sabot('ch' + n, (k * .087, .045, .0), (k * .10, -1, 0), cuir, .225, .060, .070); tube('chaus' + n, [(k * .087, .014, .050), (k * .087, .014, .105)], [.040, .038], noir, .004)
        L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .07)); tube('manche' + n, L, [.074, .066, .060], gris, f2=lambda P, d: d - plis(P, L, np.linalg.norm(np.subtract(L[1], L[0])), .10, .0065), cible=90000); lier('avant_bras.' + n); tube('poignet' + n, [b - u * .03, b + u * .018], [.048, .046], noir, .0036, f2=lambda P, d: smax(d, (P - b) @ V(*u) - .022, .006))
        for i in range(3): c = b - u * (.020 + .022 * i) + unit(np.cross(u, (1, 0, 0))) * -.0605; bouton(f'bm{n}{i}', c, unit(np.cross(u, (1, 0, 0))) * -1, .0075, bou)
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n)
        if not objets: main('main' + n, q + u * .012, vv, dd, (None, pm), (TE, '#38221A'), .40, .55, 1.12)
        elif k < 0: barre = main_poing('main' + n, E, q + u * .020, pm, (TE, '#38221A'), 1.12, .012, .0235)
        else: main_pince('main' + n, E, q + u * .020, pm, (TE, '#38221A'), 1.12, .009)
    if objets:
        # la spatule de la marmite, tenue droite, encore pleine de curry
        q, _, _, E = prise(A3[2], A3[1], -1); lier('main.R'); ax = E[:, 0]; nr = unit(E[:, 1] + E[:, 2]); la = np.cross(nr, ax); K = np.stack([la, nr, ax], 1).astype(F); c = V(*barre); Q = lambda P: (P - c) @ K; bo = c + ax * .13
        def spa(P): q = Q(P); m = boudin(P, [c - ax * .115, c + ax * .02, c + ax * .19], [.0125, .0118, .0125]); w = .024 + .026 * lisse(.17, .25, q[:, 2]); return smin(m, smax(smax(np.abs(q[:, 0]) - w, np.abs(q[:, 1]) - .0085, .008), np.maximum(.165 - q[:, 2], q[:, 2] - .335 + 5. * q[:, 0] ** 2), .012), .012)
        piece('spatule', spa, bo - .27, bo + .27, .0036, bois, None, 16000)
        def cu(P):
            q = Q(P); lim = .225 + .020 * np.sin(q[:, 0] * 120 + 1) ; d = smax(spa(P) - .0085 - .0025 * np.sin(q[:, 0] * 170) * np.sin(q[:, 2] * 140), lim - q[:, 2], .010)
            for x, z0, l, r in ((-.030, .235, .075, .0085), (.006, .235, .125, .0095), (.034, .240, .050, .0080)): a = c + la * x - 0 * nr; y = .013; d = smin(d, boudin(P, [a + nr * y + ax * z0, a + nr * (y + .003) + ax * (z0 - l * .6), a + nr * (y + .003) + ax * (z0 - l)], [r * .9, r * .75, r * 1.35]), .008)
            for x, z, r in ((-.018, .290, .017), (.020, .270, .015), (.004, .318, .014)): d = smin(d, boule(P, c + la * x + nr * .012 + ax * z, r), .008)      # des morceaux de porc sous la sauce
            return d
        piece('curry', cu, bo - .27, bo + .27, .0032, curry, None, 16000)
        # le téléphone, pincé par le bas, l'écran vers nous
        q, _, _, E = prise(A3[2], A3[1], 1); lier('main.L'); u = E[:, 2]; c = V(*q) + u * (.020 + .118 + .115); nr = E[:, 0]; Q2 = lambda P: (P - c) @ E
        piece('telephone', lambda P: (lambda q: smax(smax(smax(np.abs(q[:, 1]) - .066, np.abs(q[:, 2]) - .115, .022), np.abs(q[:, 0]) - .0085, .005), 0 * q[:, 0] - 1, .001))(Q2(P)), c - .15, c + .15, .0030, coque, None, 9000); piece('objectif', lambda P: (lambda q: smax(np.hypot(q[:, 1] - .035, q[:, 2] - .080) - .015, np.abs(q[:, 0] + .009) - .004, .003))(Q2(P)), c - .15, c + .15, .0030, bou, None, 2000)
        im = ecran_porkanime(); H, W = im.shape[:2]; X, Z = np.meshgrid(np.linspace(-1, 1, W), np.linspace(1, -1, H)); lat = unit(np.cross(u, nr)); v = (np.asarray(c, float) + nr * .0092)[None] + X.ravel()[:, None] * lat * .058 + Z.ravel()[:, None] * u * .104
        i, j = np.meshgrid(np.arange(H - 1), np.arange(W - 1), indexing='ij'); q4 = np.stack([i * W + j, (i + 1) * W + j, (i + 1) * W + j + 1, i * W + j + 1], -1).reshape(-1, 4); lin_ = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4).reshape(-1, 3).astype(F); maille('ecran', v, q4, ecran, {'c_peau': lin_})
    # la tête : un œuf, une oreille qui écoute, l'autre qui a renoncé
    lier(oreilles_os((.130, -.02, .22), t, .05)); oD, iD = oreille((.120, -.020, .235), (.62, -.05, .78), (.25, -1, .1), .205, .072, .30, 1.5, .5, .021); oG, iG = oreille((-.135, -.025, .205), (-.95, -.22, -.12), (-.25, -1, .25), .205, .072, .75, 1.5, .5, .021); GRO = ((0, -.238, .098), (.070, .028, .052), rot('x', -8)); BC = []
    def tete(P):
        d = ell(P, (0, .01, .185), (.162, .155, .178)); d = smin(d, smin(ell(P, (-.078, -.055, .062), (.092, .098, .082)), ell(P, (.078, -.055, .062), (.092, .098, .082)), .04), .06); d = smin(d, ell(P, (0, -.070, -.004), (.085, .080, .052)), .045); d = smin(d, boudin(P, [(0, -.10, .102), (0, -.212, .098)], [.070, .055]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, .025, -.266, .100, (.0115, .030, .016), .007); return smax(d, -boudin(P, BC, [.0025, .0052, .0058, .0058, .0052, .0025]), .006) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in ((-.048, .010), (-.028, .018), (-.008, .008), (.014, .018), (.034, .009), (.052, .016))]      # la bouche qui hésite
    def col(v):
        c = base(v, TE); c = joues(c, v, (.112, -.130, .070), .055, '#96472F', .45); c = blend(c, .30 * np.exp(-((v[:, 2] - .034) / .012) ** 2) * lisse(.060, .035, np.abs(v[:, 0])) * lisse(-.08, -.12, v[:, 1]), '#3A241C')      # l'ombre d'une moustache
        c = teinte_groin(c, v, GRO, .025, -.266, .100, '#A65F50', (.0105, .030, .015)); c = blend(c, lisse(.0035, .0, boudin(v, BC, [.0025, .0052, .0058, .0058, .0052, .0025])), '#4E211B'); return {'c_peau': blend(blend(c, iD(v), '#A05B4B'), iG(v), '#A05B4B')}
    piece('tete', tete, (-.40, -.32, -.09), (.36, .22, .50), .0041, pm, col, 58000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .067, -.122, .208), r=.060, pup=.40, bas=.74, paup='#86533A', mat=pm) for k in (-1, 1)], t, '#1B100C'); sourcils_os(t, .067, -.155, .285)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * .014, .278), (s * .066, .290), (s * .122, .276))), [.013, .0185, .008], poil, f2=lambda P, d: d - .0018 * np.sin(P[:, 0] * 300 + 60 * P[:, 2]))
    # les cheveux : courts, épais, peignés sur le côté par quelqu'un d'autre
    lier('tete'); CR = np.array((0, .014, .188)); RC = np.array((.166, .160, .180)); piece('calotte', lambda P: smax(ell(P, V(*CR), RC + .008), -np.maximum(P[:, 1] * .9 + (P[:, 2] - .315) * 1.0 + .02 + .0 * P[:, 0], np.minimum(P[:, 1] - .075, P[:, 2] - .165)), .02), (-.24, -.22, .0), (.24, .26, .44), .0048, chev, None, 9000, **bb)
    g = np.random.default_rng(11); L = []; N_ = 420; i = np.arange(N_) + .5; z = 1 - 2 * i / N_; ph = i * 2.39996; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); RAIE = -.38
    for d in D:
        p = CR + RC * d
        if not (p[1] * .9 + (p[2] - .315) + .02 > .014 and (p[1] > -.005 or p[2] > .30) and p[2] > .070): continue
        dev = lisse(.02, -.10, p[1]) * lisse(.22, .32, p[2]); sens = 1. if d[0] > RAIE else -1.; a = np.array((sens * .75, -.35 - .35 * dev, -.55 * (1 - dev))); a = a if p[2] > .24 else np.array((sens * .1, -.12, -1.)); a = unit(a + g.normal(0, .13, 3)); q = d.copy(); l = g.uniform(.070, .100) * (.75 if p[2] < .2 else 1 - .30 * dev); pts = []
        for s in np.linspace(0, 1, 5): e = CR + RC * unit(q) * (1.0 + .045 * np.sin(np.pi * min(s, .75)) + dev * .22 * s * (1.3 - s)); pts.append(e); n = unit(q); q = unit(q) + (a - n * (a @ n)) * l / .165 / 4
        L.append((np.array(pts), np.array([.012, .0165, .0155, .0115, .0035])))
    for x, dx, h in ((.025, .5, .085), (-.02, -.35, .070), (.0, .1, .100)): p = CR + RC * unit((x * 5, .45, .95)) * .98; L.append((np.array([p, p + (dx * .02, .012, h * .5), p + (dx * h * .8, -.010, h)]), np.array([.013, .011, .003])))      # l'épi
    L = [courbe(p, r, 4) for p, r in L]; cordes('meches', L, chev, t, 8)

ASSISES = {n: [('calotte', 'tete')] for n in ('fatbass', 'fatbass_objets', 'kevin', 'kevin_objets', 'kevin_scene')}
PERSOS.update(kenny=kenny, fatbass=fatbass, martin=martin, kevin=kevin, kenny_objets=lambda: kenny(True), fatbass_objets=lambda: fatbass(True), kevin_objets=lambda: kevin(True), kevin_scene=lambda: kevin(scene=True))      # le modèle de base a les mains libres
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
