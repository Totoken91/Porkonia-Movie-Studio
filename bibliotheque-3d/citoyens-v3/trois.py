"""Les trois premiers citoyens redessinés : le garde (un bloc), le serveur (un trait), la chanteuse (une boule).
Sculptés au repos, avec leur squelette ; les poses et les mouvements sont dans bouge.py et joue.py.
python trois.py nom sortie.blend     (FIN=1.6 pour un essai rapide)"""
from pate import *
CORNE = '#5A3B2E'
def peau_mat(n): return pate('peau-' + n, attr='c_peau', rug=.52, sss=.10)
def base(v, h): return np.tile(np.asarray(lin(h), F), (len(v), 1))
def bouton(nom, c, n, r, mat): c = V(*c); E = repere(n, (.01, .02, 1)); piece(nom, lambda P: smax(boule(P, c - E[:, 2] * r * .9, r * 1.35), -((P - c) @ E[:, 2]) - r * .35, .003), c - r * 1.6, c + r * 1.6, r / 5, mat, None, 1500)
def sur(f, p, d, n=60):
    """Le point de la surface f en partant de p vers d."""
    p, d = np.array([p], F), V(*unit(d))
    for _ in range(n): p = p + d * f(p)[:, None] * .7
    return p[0], gradient(f, p)[0]
def corps(S, EC, PO, HA, GE, CH, bas, haut, tete):
    """Le squelette commun, aux proportions de chacun : épaule, coude, poignet, hanche, genou, cheville (côté gauche), bassin, buste, base de la tête."""
    os_neuf('racine', None, (0, 0, 0)); os_neuf('bassin', 'racine', (0, 0, bas)); os_neuf('buste', 'bassin', (0, 0, haut)); os_neuf('tete', 'buste', tete)
    for n, k in (('R', -1), ('L', 1)):
        f = lambda p: (p[0] * k, p[1], p[2]); os_neuf('bras.' + n, 'buste', f(S), f(EC)); os_neuf('avant_bras.' + n, 'bras.' + n, f(EC), f(PO)); e, q = np.array(f(EC)), np.array(f(PO)); os_neuf('main.' + n, 'avant_bras.' + n, q, q + unit(q - e) * .1); os_neuf('cuisse.' + n, 'bassin', f(HA), f(GE)); os_neuf('tibia.' + n, 'cuisse.' + n, f(GE), f(CH)); os_neuf('pied.' + n, 'tibia.' + n, f(CH), (CH[0] * k, CH[1] - .1, CH[2]))
def cote(p, k): return tuple((x[0] * k, x[1], x[2]) for x in p)
def prise(PO, EC, k):
    """Repère de la main au repos : elle prolonge l'avant-bras, le dos vers le haut."""
    q, e = np.array(PO) * (k, 1, 1), np.array(EC) * (k, 1, 1); u = unit(q - e); return q, u, (0, -.3, 1), repere(u, (0, -.3, 1))
def oreilles_os(b, t, z):
    """Les oreilles suivent leur os, avec un raccord doux à la racine."""
    for n, k in (('R', -1), ('L', 1)): os_neuf('oreille.' + n, 'tete', V(b[0] * k, b[1], b[2]) + V(*t), V(b[0] * k * 1.5, b[1], b[2] + .03) + V(*t))
    def f(v): q = v - V(*t); d = lisse(abs(b[0]) + .01, abs(b[0]) + .01 + z, np.abs(q[:, 0])) * lisse(b[2] - .16, b[2] - .05, q[:, 2]); return {'tete': 1 - d, 'oreille.R': d * (q[:, 0] < 0), 'oreille.L': d * (q[:, 0] > 0)}
    return f
def garde():
    R = np.eye(3); t = V(0, -.03, 1.02); A3 = ((.27, .02, .90), (.46, .04, .71), (.60, -.02, .51)); J3 = ((.16, 0, .36), (.185, -.02, .245), (.20, -.01, .13)); corps(*A3, *J3, .36, .50, (0, .0, .95)); TR = fondu('bassin', 'buste', .38, .72); lier(TR); H, TE, SOM = '#23407E', '#E99A8E', '#7A3B1E'; pm = peau_mat('g'); drap = pate('drap', H); fonce = pate('drap-fonce', '#1A2F60'); noir = uni('botte', '#1B1718', .28, 0, .5); rouge = pate('rouge', '#B3262B'); or_ = uni('or', '#E0AE45', .25, 1.); poil = pate('poil-g', SOM, rug=.7)
    # le corps : une barrique, tout le poids devant
    def torse(P): d = ell(P, (0, -.035, .60), (.36, .33, .33)); d = smin(d, ell(P, (0, .02, .86), (.30, .20, .17)), .18); return d + .0
    def veste(P): d = torse(P); th = np.arctan2(P[:, 0], -P[:, 1]); d = smin(d, smax(ell(P, (0, -.02, .42), (.385, .345, .20)), .30 + .012 * np.sin(th * 7) - P[:, 2], .02), .05); return smax(d, .295 + .010 * np.sin(th * 5 + 1) - P[:, 2], .02)
    piece('veste', veste, (-.45, -.42, .25), (.45, .40, 1.08), .0065, drap, None, 40000)
    piece('pan', lambda P: smax(veste(P) - .006, np.maximum(np.abs(P[:, 0] - .055) - .006 - .02, P[:, 1]), .004), (-.1, -.45, .27), (.2, .0, 1.02), .005, fonce, None, 9000)
    piece('ceinture', lambda P: smax(veste(P) - .013, np.abs(P[:, 2] - .47 - .05 * P[:, 1]) - .034, .008), (-.45, -.45, .38), (.45, .42, .58), .005, noir, None, 16000)
    p, n = sur(veste, (.0, -.6, .455), (0, 1, 0)); piece('boucle', lambda P: smax(np.maximum(np.abs(P[:, 0]) - .058, np.abs(P[:, 2] - .455) - .046), np.abs(P[:, 1] - p[1] + .016) - .012, .010), (-.08, p[1] - .05, .39), (.08, p[1] + .02, .52), .004, or_, None, 4000)
    for i, z in enumerate((.60, .71, .82)):
        for x in (-.10, .16): p, n = sur(veste, (x * (1 - .10 * i), -.7, z), (0, 1, 0)); bouton(f'b{i}{x}', p, n, .021, or_)
    # les jambes, courtes, et les bottes
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .05)); tube(f'jambe{n}', [(k * .16, 0, .36), J[1], (k * .20, -.01, .13)], [.15, .130, .090], fonce, f2=lambda P, d: d - .005 * np.sin(P[:, 2] * 130 + 5 * P[:, 0])); lier('pied.' + n); s = k; piece(f'botte{n}', lambda P: smax(smin(boudin(P, [(s * .20, .0, .20), (s * .205, .0, .08)], [.124, .108]), ell(P, (s * .235, -.10, .055), (.105, .17, .085)), .06), -P[:, 2], .01), (s * .22 - .16, -.31, -.01), (s * .22 + .16, .15, .33), .006, noir, None, 12000)
        L = cote(A3, k); a, b = np.array(L[1]), np.array(L[2]); u = unit(b - a); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .07)); tube('manche' + n, L, [.115, .100, .083], drap, f2=lambda P, d: d - plis(P, L, .26, .09, .007)); tube('revers' + n, [b - u * .03, b + u * .06], [.090, .094], rouge, f2=lambda P, d: smax(d, np.abs((P - b) @ V(*u)) - .030, .008))
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n)
        if OBJETS and k > 0: from historiques import main_poing; PS = main_poing('main' + n, E, q + u * .01, pm, (TE, CORNE), 1.5, barre=.047, ecart=.027)
        else: main('main' + n, q + u * .01, vv, dd, (None, pm), (TE, CORNE), .40, .5 if k > 0 else .7, 1.5)
    # le saucisson tient dans le poing gauche
    if OBJETS: _, _, _, E = prise(A3[2], A3[1], 1); g = lambda x, y, z: PS + E @ V(x, y, z); lier('main.L'); sau = pate('saucisson', '#8C4136', rug=.6); S = [g(-.27, .004, -.004), g(-.09, 0, 0), g(.09, 0, 0), g(.27, .006, -.006)]; tube('saucisson', S, [.036, .047, .047, .035], sau, .004, f2=lambda P, d: d + .003 * np.maximum(np.abs(np.sin(abscisse(P, S) * 70)), 0) ** 8); fic = pate('ficelle', '#E8DCC0'); [tube(f'fic{i}', [a, b], [.012, .010], fic, .0025) for i, (a, b) in enumerate(((g(-.30, .004, -.004), g(-.35, .002, -.006)), (g(.30, .006, -.006), g(.35, .010, -.008))))]
    lier(TR)
    for s in (-1, 1): piece(f'epaulette{s}', lambda P: smax(ell(P, (s * .285, .01, .985), (.118, .104, .042), rot('y', s * 24)), -.0 * P[:, 0] - 1, .001), (s * .28 - .15, -.12, .88), (s * .28 + .15, .14, 1.07), .005, or_, None, 6000)
    piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0] / 1.15, P[:, 1] + .02) - .185) - .016, np.abs(P[:, 2] - .93 + .10 * P[:, 1]) - .045, .02), (-.3, -.3, .88), (.3, .25, 1.08), .005, rouge, None, 9000)
    # la tête : des bajoues plus larges que le crâne, le groin court et énorme
    lier(oreilles_os((.17, .03, .20), t, .06))
    oD, iD = oreille((.17, .03, .20), (.95, -.1, .16), (.1, -1, -.55), .235, .095, .55, 1.6, .5, .024); oG, iG = oreille((-.17, .03, .20), (-.95, -.1, .24), (-.1, -1, -.5), .235, .095, .50, 1.6, .5, .024)
    def tete(P):
        d = ell(P, (0, .02, .14), (.185, .175, .175)); d = smin(d, ell(P, (.005, .0, .25), (.162, .148, .130)), .04); d = smin(d, smin(ell(P, (-.145, -.045, .015), (.135, .135, .115)), ell(P, (.145, -.045, .015), (.135, .135, .115)), .05), .07); d = smin(d, ell(P, (0, -.03, -.075), (.21, .16, .085)), .03)
        g = boudin(P, [(0, -.10, .075), (0, -.225, .07)], [.12, .098]); d = smin(d, g, .05); d = smin(d, ell(P, (0, -.262, .078), (.125, .045, .098), rot('x', -8)), .02); d = smin(smin(d, oD(P), .03), oG(P), .03)
        for s in (-1, 1): d = smax(d, -ell(P, (s * .043, -.312, .083), (.021, .05, .034), rot('y', s * 12)), .012)
        return d
    def col(v):
        c = base(v, TE); c = blend(c, .75 * lisse(.05, .0, ell(v, (0, -.275, .078), (.13, .035, .10))), '#D8635F'); [None for _ in ()]
        for s in (-1, 1): c = blend(c, .6 * lisse(.09, .0, np.linalg.norm(v - V(s * .20, -.12, .04), axis=1)), '#DC5F58'); c = blend(c, lisse(.012, .0, ell(v, (s * .043, -.30, .083), (.018, .05, .031))), '#5B1F22')
        return {'c_peau': blend(blend(c, iD(v), '#D66C68'), iG(v), '#D66C68')}
    piece('tete', tete, (-.46, -.36, -.20), (.46, .24, .42), .0045, pm, col, 60000, R, t)
    yeux([dict(c=(k * .059, -.150, .205), r=.055, pup=.46, bas=.62, paup='#D9807A', mat=pm) for k in (-1, 1)], t); os_neuf('mou', 'tete', V(0, -.24, .0) + t); [os_neuf('sourc.' + n, 'tete', V(k * .075, -.19, .255) + t) for n, k in (('R', -1), ('L', 1))]
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .0035, R=R, t=t, **k)
    for s in (-1, 1):
        lier('mou'); pp(f'mou{s}', [(s * .005, -.292, -.015), (s * .075, -.290, -.040), (s * .155, -.245, -.035), (s * .225, -.20, .015), (s * .235, -.195, .060)], [.030, .042, .034, .020, .007], f2=lambda P, d: d - .0028 * np.sin(np.arctan2(P[:, 2] + .03, P[:, 1] + .27) * 9))
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .020, -.222, .236), (s * .072, -.218, .258), (s * .136, -.168, .256)], [.016, .026, .012])
        lier('tete'); pp(f'pate{s}', [(s * .185, -.035, .17), (s * .215, -.055, .10), (s * .215, -.075, .04)], [.022, .030, .016])
    # le képi, trop petit, tombé sur les sourcils
    K = rot('x', 11) @ rot('y', 7); kc = V(.01, -.035, .300)
    def cyl(P, z0, z1, r0, r1, k): q = (P - kc) @ K; z = q[:, 2]; r = r0 + (r1 - r0) * np.clip((z - z0) / (z1 - z0), 0, 1); return smax(np.hypot(q[:, 0], q[:, 1]) - r, np.maximum(z0 - z, z - z1), k)
    bb = dict(R=R, t=t); lo, hi = (-.25, -.33, .20), (.25, .25, .55)
    piece('kepi', lambda P: cyl(P, 0, .15, .150, .137, .016), lo, hi, .005, drap, None, 14000, **bb); piece('bande', lambda P: cyl(P, .0, .055, .155, .1525, .008), lo, hi, .005, rouge, None, 9000, **bb); piece('galon', lambda P: cyl(P, .053, .066, .156, .155, .004), lo, hi, .004, or_, None, 9000, **bb)
    piece('visiere', lambda P: (lambda q: smax(np.maximum(np.hypot(q[:, 0], q[:, 1] + .065) - .170, .10 - np.hypot(q[:, 0], q[:, 1])), np.abs(q[:, 2] - .002 + .30 * np.maximum(-q[:, 1] - .12, 0) + 1.1 * q[:, 0] ** 2 + .004) - .007, .008) * .7)((P - kc) @ K), lo, hi, .0045, noir, None, 9000, **bb)
    c = kc + K @ V(0, -.146, .105); piece('cocarde', lambda P: ell(P, c, (.026, .012, .026)), c - .04, c + .04, .003, or_, None, 3000, **bb)
PLAT = (-.8, 0, 1.2); CHOPES = ((-.105, .02, 200), (.075, -.085, 300), (.085, .10, 20))
def serveur():
    """Tout en longueur. Au repos, il est debout ; le plateau et le canotier ont leur os à eux."""
    R = np.eye(3); t = V(0, -.03, 1.53); TE = '#F5BFB2'; pm = peau_mat('s'); blanc = pate('chemise', '#F1EBDD'); gilet = pate('gilet', '#8E1F2B'); nr = pate('pantalon', '#27242C'); tab = pate('tablier', '#F4EEE2'); poil = pate('poil-s', '#D9822B', rug=.7); corne = pate('sabot', CORNE, rug=.35)
    A3 = ((.105, 0, 1.17), (.29, .02, .98), (.45, -.02, .78)); J3 = ((.055, 0, .74), (.072, -.02, .43), (.078, .0, .12)); corps(*A3, *J3, .76, .84, (0, -.01, 1.42)); TR = fondu('bassin', 'buste', .74, .98); lier(TR)
    TT = lambda P: smin(boudin(P, [(0, 0, .74), (0, .005, .90), (0, 0, 1.06), (0, 0, 1.18)], [.112, .108, .112, .100]), ell(P, (0, -.02, .87), (.125, .135, .11)), .06)
    piece('torse', lambda P: smax(TT(P), .745 - P[:, 2], .01), (-.22, -.25, .60), (.22, .22, 1.34), .0055, blanc, None, 20000); piece('gilet', lambda P: smax(TT(P) - .010, np.maximum(P[:, 2] - 1.19 - .9 * np.maximum(P[:, 1], -.3) * .5, .76 - P[:, 2]), .012), (-.22, -.25, .62), (.22, .22, 1.34), .0055, gilet, None, 20000); lier('bassin'); piece('culotte', lambda P: ell(P, (0, 0, .74), (.125, .115, .085)), (-.2, -.2, .6), (.2, .2, .9), .0055, nr, None, 9000)
    lier(fondu('buste', 'tete', 1.20, 1.44)); tube('cou', [(0, 0, 1.18), (0, .0, 1.32), (0, -.02, 1.47)], [.058, .050, .060], pm, col=lambda v: {'c_peau': base(v, TE)}); lier('buste'); nd = pate('noeud', '#1E1B22')
    for k in (-1, 1): c = V(k * .038, -.100, 1.195); piece(f'np{k}', lambda P: ell(P, c, (.040, .020, .028), rot('y', k * -14)), c - .1, c + .1, .003, nd, None, 4000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .06)); tube('jambe' + n, J, [.088, .068, .058], nr, f2=lambda P, d: d - plis(P, J, .31, .08, .005, .04)); lier('tibia.' + n); tube('chev' + n, [(k * .078, 0, .15), (k * .078, 0, .05)], [.036, .036], pm, col=lambda v: {'c_peau': base(v, TE)}); lier('pied.' + n); sabot('sab' + n, (k * .080, .045, 0), (k * .12, -1, 0), corne, .20, .070, .085)
        L = cote(A3, k); a, b = np.array(L[1]), np.array(L[2]); u = unit(b - a); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .055)); tube('manche' + n, L, [.062, .053, .050], blanc, f2=lambda P, d: d - plis(P, L, .27, .11, .005, .04)); tube('poignet' + n, [b - u * .02, b + u * .02], [.057, .057], blanc)
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .025, vv, dd, (None, pm), (TE, CORNE), .8 if OBJETS else .4, .20 if OBJETS else .4, 1.15)
    # le tablier : noué à la taille, deux os pour qu'il vole
    os_neuf('tablier', 'bassin', (0, -.10, .78)); os_neuf('tablier2', 'tablier', (0, -.15, .58))
    def tw(v): a = lisse(.82, .68, v[:, 2]) * lisse(.06, -.06, v[:, 1]); b = lisse(.66, .48, v[:, 2]) * a; return {'bassin': 1 - a, 'tablier': a - b, 'tablier2': b}
    lier(tw); piece('tablier', lambda P: smin(smax(np.abs(ell(P, (0, 0, .76), (.140, .148, .30))) - .006, np.maximum(np.abs(P[:, 2] - .785) - .030, -1.), .006), smax(np.abs(P[:, 1] + .150 - 2.2 * P[:, 0] ** 2 + .05 * np.clip(.78 - P[:, 2], 0, 1) - .014 * np.clip((.74 - P[:, 2]) / .3, 0, 1) * np.sin(P[:, 0] * 44)) * .75 - .006, np.maximum(np.maximum(np.abs(P[:, 0]) - .135 - .07 * np.clip(.78 - P[:, 2], 0, 1), P[:, 2] - .80), .40 + .015 * np.sin(P[:, 0] * 30) - P[:, 2]), .012), .02), (-.24, -.25, .36), (.24, .20, .86), .0055, tab, None, 22000)
    al = uni('etain', '#C9CDD2', .25, 1.); pc = V(*PLAT); os_neuf('plateau', 'racine', pc)
    if OBJETS: lier('plateau'); piece('plateau', lambda P: (lambda q: smax(np.minimum(np.abs(q[:, 2]) - .006, np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1]) - .222) - .007, np.abs(q[:, 2] - .012) - .016)), np.hypot(q[:, 0], q[:, 1]) - .229, .003))(P - pc), pc - .27, pc + .27, .0045, al, None, 14000)
    # la tête : une poire couchée, un groin interminable, les yeux qui sortent
    os_neuf('machoire', 'tete', V(0, -.05, -.05) + t); OO = oreilles_os((.075, .07, .16), t, .05)
    def tb(v): q = v - V(*t); w = lisse(-.030, -.100, q[:, 2]) * lisse(-.03, -.17, q[:, 1]); d = OO(v); d['tete'] = d['tete'] * (1 - w); d['machoire'] = w; return d
    lier(tb)
    oD, iD = oreille((.075, .07, .16), (.40, .95, .30), (.8, -.4, .3), .30, .070, .30, 1.4, .35, .017); oG, iG = oreille((-.075, .07, .16), (-.42, .95, .42), (-.8, -.4, .4), .26, .070, .20, 1.4, .35, .017); GR = [(0, -.05, .02), (0, -.18, .0), (0, -.31, .005), (0, -.37, .015)]
    def tete(P):
        d = ell(P, (0, .02, .075), (.118, .135, .145)); d = smin(d, boudin(P, GR, [.095, .070, .058, .060]), .06); d = smin(d, ell(P, (0, -.395, .02), (.076, .030, .066), rot('x', -14)), .015); d = smin(d, boudin(P, [(0, -.02, -.055), (0, -.14, -.095), (0, -.235, -.095)], [.075, .050, .036]), .025); d = smin(smin(d, oD(P), .02), oG(P), .02)
        d = smax(d, -ell(P, (0, -.225, -.065), (.040, .085, .022), rot('x', 10)), .010)
        for s in (-1, 1): d = smax(d, -ell(P, (s * .026, -.43, .026), (.0125, .035, .020)), .008)
        return d
    def col(v):
        c = base(v, TE); k = lisse(.018, .0, ell(v, (.085, -.02, .13), (.085, .115, .115)) + .008 * np.sin(v[:, 1] * 60)) ; c = blend(c, k, '#4A3A3C'); c = blend(c, .7 * lisse(.03, .0, ell(v, (0, -.41, .02), (.078, .025, .068))), '#E07F7C'); c = blend(c, lisse(.010, .0, ell(v, (0, -.225, -.065), (.040, .085, .020), rot('x', 10))), '#6A1C24')
        for s in (-1, 1): c = blend(c, .55 * lisse(.06, .0, np.linalg.norm(v - V(s * .09, -.10, .0), axis=1)), '#E98480'); c = blend(c, lisse(.009, .0, ell(v, (s * .026, -.43, .026), (.0115, .035, .019))), '#5B1F22')
        c = blend(c, iD(v), '#C9716E'); return {'c_peau': blend(c, iG(v), '#DF7F7B')}
    piece('tete', tete, (-.30, -.45, -.20), (.30, .48, .42), .004, pm, col, 60000, R, t)
    yeux([dict(c=(k * .055, -.095, .185), r=.058 + .003 * k, pup=.27, paup='#E59A90' if k < 0 else '#4A3A3C', mat=pm) for k in (-1, 1)], t); [os_neuf('sourc.' + n, 'tete', V(k * .06, -.105, .28) + t) for n, k in (('R', -1), ('L', 1))]; os_neuf('meche', 'tete', V(0, .02, .20) + t); os_neuf('gouttes', 'tete', V(.12, .0, .25) + t); os_neuf('canotier', 'tete', V(0, .02, .235) + t)
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .003, R=R, t=t, **k)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .022, -.115, .285 + .004 * s), (s * .060, -.115, .290), (s * .105, -.085, .262)], [.007, .011, .006]); lier('tete'); pp(f'mou{s}', [(s * .004, -.385, -.047), (s * .05, -.375, -.052), (s * .098, -.345, -.030), (s * .125, -.33, .004)], [.010, .013, .008, .003])
    lier('meche')      # les épis ne sortent que si le canotier s'est envolé
    for i, (x, l, z) in enumerate(() if not OBJETS else ((-.04, .15, .05), (0, .20, .085), (.045, .16, .03), (.02, .13, .13))): pp(f'mech{i}', [(x, -.02, .205), (x * 1.3, .06, .235 + z * .4), (x * 1.6, .06 + l, .22 + z)], [.026, .021, .004])
    # le canotier s'envole
    lier('canotier'); cc = V(0, .02, .235); C = rot('x', -8); pai = pate('paille', '#EBCB83', rug=.7); q_ = lambda P: (P - cc) @ C; bb = dict(R=R, t=t); lo, hi = cc - .2, cc + .2
    piece('canotier', lambda P: (lambda q: np.minimum(smax(np.hypot(q[:, 0], q[:, 1]) - .165, np.abs(q[:, 2]) - .007, .008), smax(np.hypot(q[:, 0], q[:, 1]) - .100, np.abs(q[:, 2] - .035) - .038, .010)))(q_(P)), lo, hi, .0045, pai, None, 14000, **bb); piece('ruban', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - .104, np.abs(q[:, 2] - .026) - .017, .003))(q_(P)), lo, hi, .0045, gilet, None, 9000, **bb)
    if OBJETS: lier('gouttes'); eau = uni('goutte', '#9FD4EC', .08, 0, 1.); [pp(f'gou{i}', [a, np.array(a) + V(*b)], [.013, .003], eau) for i, (a, b) in enumerate((((.17, .02, .27), (.03, .05, .02)), ((.19, -.05, .19), (.04, .04, .01)), ((.15, -.03, .33), (.03, .045, .03))))]
    # trois chopes, chacune son os : elles glissent
    import charger as B
    for i, (x, y, la) in enumerate(CHOPES): p = pc + V(x, y, .012); os_neuf(f'chope{i}', 'plateau', p); c = B.poser('chope-douzi-pleine', tuple(p), lacet=la) if OBJETS else {}; c['os'] = f'chope{i}'
def chanteuse():
    """Une boule à pois sous une choucroute ; elle tient la note."""
    R = np.eye(3); t = V(0, -.02, .70); A3 = ((.23, -.03, .57), (.39, -.03, .47), (.54, -.10, .38)); J3 = ((.12, -.02, .24), (.128, -.035, .15), (.13, -.02, .06)); corps(*A3, *J3, .24, .30, (0, .0, .66)); os_neuf('jupe', 'bassin', (0, 0, .40)); lier(lambda v: (lambda w: {'jupe': w, 'buste': 1 - w})(lisse(.44, .16, v[:, 2]))); TE = '#F29C9B'; pm = peau_mat('c'); robe = pate('robe', '#C8202F', pois=('#FBF3E4', .088)); uniR = pate('robe-unie', '#C8202F'); blanc = pate('creme', '#FBF3E4'); poil = pate('poil-c', '#F0C04A', rug=.55); corne = uni('vernis', '#8E1420', .2, 0, 1.); noir = uni('noir', '#1A1416', .4)
    def robef(P, e=0):
        th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; k = lisse(.40, .15, z); r = .335 * np.sqrt(np.clip(1 - ((z - .36) / .36) ** 2, .0, 1)); r = np.where(z < .40, .333 + .075 * k, r); r = r + k * .026 * np.sin(th * 9 + .6); return smax((np.hypot(P[:, 0], P[:, 1]) - r - e) * .75, np.maximum(.155 + .018 * np.sin(th * 9 + 2) - z, z - .70), .03)
    def qr(v): th = np.arctan2(v[:, 0], -v[:, 1]); return {'q': np.stack([th * .35014, v[:, 2] + .0 * th, 0 * th], 1)}
    piece('robe', robef, (-.47, -.47, .10), (.47, .47, .74), .006, robe, qr, 45000)
    piece('jupon', lambda P: smax(np.abs(robef(P + V(0, 0, .030)) + .022) - .012, P[:, 2] - .20, .004), (-.47, -.47, .08), (.47, .47, .24), .006, blanc, None, 20000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .04)); tube('jambe' + n, J, [.070, .055, .046], pm, col=lambda v: {'c_peau': base(v, TE)}); lier('pied.' + n); sabot('sab' + n, (k * .13, .015, 0), (k * .2, -1, 0), corne, .16, .066, .070)
        L = cote(A3, k); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); tube('bras' + n, L, [.066, .052, .038], pm, col=lambda v: {'c_peau': base(v, TE)}); lier('bras.' + n); u = unit(V(*L[1]) - V(*L[0])); c = V(*L[0]) + V(*u) * .02; e1 = repere(u, (0, 0, 1)); piece('ballon' + n, lambda P: ell(P, c, (.108, .108, .10)) + .008 * np.sin(np.arctan2((P - c) @ e1[:, 0], (P - c) @ e1[:, 1]) * 9) * lisse(.02, .08, np.linalg.norm(np.cross(P - c, u), axis=1)), c - .15, c + .15, .005, uniR, None, 12000); m_ = c + V(*u) * .085; tube('liseré' + n, [m_ - u * .012, m_ + u * .012], [.078, .078], blanc, f2=lambda P, d: smax(d, np.abs((P - m_) @ V(*u)) - .012, .006))
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + unit(np.array(L[2]) - L[1]) * .012, vv, dd, (None, pm), (TE, CORNE), .40, .45, 1.25, poing=OBJETS and k < 0)
    # le micro, en travers de la main droite
    if OBJETS: q, _, _, E = prise(A3[2], A3[1], -1); g = lambda x, y, z: V(*q) + E @ V(x, y, z); lier('main.R'); m0, m1 = g(-.11, -.048, .092), g(.07, -.048, .092); ax = unit(m1 - m0); ch = uni('chrome', '#D8DADF', .16, 1.); tube('mic', [m0, m1], [.017, .022], noir, .003); mt = m1 + ax * .045; EE = repere(ax, (0, -1, 0)); piece('micro', lambda P: (lambda q: ell(q, (0, 0, 0), (.046, .040, .060)) + .0016 * np.sin(q[:, 2] * 420))((P - mt) @ EE), mt - .08, mt + .08, .0024, ch, None, 24000)
    # la tête : ronde, posée à même la robe, le groin en l'air
    os_neuf('machoire', 'tete', V(0, -.03, .035) + t); OO = oreilles_os((.20, .02, .17), t, .05)
    def tb(v): q = v - V(*t); w = lisse(.060, .0, q[:, 2]) * lisse(-.03, -.12, q[:, 1]) * lisse(.17, .10, np.abs(q[:, 0])); d = OO(v); d['tete'] = d['tete'] * (1 - w); d['machoire'] = w; return d
    lier(tb)
    oD, iD = oreille((.20, .02, .17), (.95, .05, .05), (.0, -1, .25), .19, .080, .35, 1.6, .55, .02); oG, iG = oreille((-.20, .02, .17), (-.95, .05, .10), (.0, -1, .25), .19, .080, .35, 1.6, .55, .02); BO = ((0, -.205, .030), (.062, .10, .066), rot('x', 12))
    def tete(P):
        d = ell(P, (0, 0, .12), (.235, .205, .195)); d = smin(d, smin(ell(P, (-.12, -.09, .055), (.115, .105, .10)), ell(P, (.12, -.09, .055), (.115, .105, .10)), .04), .05); d = smin(d, ell(P, (0, -.10, -.010), (.105, .110, .080)), .05); d = smin(d, boudin(P, [(0, -.14, .145), (0, -.235, .160)], [.075, .062]), .035); d = smin(d, ell(P, (0, -.252, .164), (.078, .026, .060), rot('x', -20)), .012)
        d = smin(smin(d, oD(P), .025), oG(P), .025); d = smax(d, -ell(P, *BO), .014)
        for s in (-1, 1): d = smax(d, -ell(P, (s * .026, -.285, .172), (.0125, .034, .019)), .008)
        return d
    def col(v):
        c = base(v, TE); c = blend(c, .7 * lisse(.03, .0, ell(v, (0, -.265, .165), (.08, .022, .062))), '#DF6470')
        for s in (-1, 1): c = blend(c, .8 * lisse(.075, .02, np.linalg.norm(v - V(s * .165, -.155, .085), axis=1)), '#E9525F'); c = blend(c, lisse(.009, .0, ell(v, (s * .026, -.285, .172), (.0115, .034, .018))), '#5B1F22')
        e = ell(v, *BO); c = blend(c, lisse(.022, .013, e), '#C2182B'); c = blend(c, lisse(.003, -.002, e), '#4A0E18'); return {'c_peau': blend(blend(c, iD(v), '#DD6B71'), iG(v), '#DD6B71')}
    piece('tete', tete, (-.46, -.33, -.13), (.46, .24, .36), .0042, pm, col, 60000, R, t)
    lan = pate('langue', '#E2616C', rug=.35); bb = dict(R=R, t=t); lier('machoire'); piece('langue', lambda P: smax(ell(P, (0, -.165, -.012), (.040, .060, .022)), .004 - np.abs(P[:, 0]) - 0 * P[:, 1] - .004, .004), (-.06, -.25, -.05), (.06, -.08, .03), .003, lan, None, 4000, **bb); lier('tete'); piece('dents', lambda P: smax(ell(P, (0, -.190, .085), (.036, .030, .018)), -(P[:, 2] - .068), .004), (-.05, -.24, .05), (.05, -.14, .11), .003, uni('dent', '#FFF9EC', .3), None, 3000, **bb)
    yeux([dict(c=(k * .078, -.143, .215), r=.057, pup=.42, paup='#5FA8C8', mat=pm) for k in (-1, 1)], t); [os_neuf('sourc.' + n, 'tete', V(k * .085, -.16, .335) + t) for n, k in (('R', -1), ('L', 1))]; os_neuf('chou', 'tete', V(0, .06, .30) + t)
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .0035, R=R, t=t, **k)
    for s in (-1, 1):
        lier('paup.' + 'RL'[s > 0]); cx = V(s * .078, -.143, .215 - .14 * .057 + .004)
        for i, (a, l) in enumerate(((-.05, .034), (.40, .040), (.85, .042))): d_ = V(s * np.sin(a), -np.cos(a), 0); p0 = cx + d_ * .063; pp(f'cil{s}{i}', [p0, p0 + d_ * l * .55 + V(0, 0, .004), p0 + d_ * l * .9 + V(0, 0, .018)], [.0065, .006, .0025], noir)
        lier('tete'); pp(f'boucle{s}', [(s * .19, -.075, .21), (s * .235, -.10, .15), (s * .215, -.13, .10), (s * .185, -.125, .125)], [.034, .032, .024, .012]); c = V(s * .235, -.075, .065); piece(f'bo{s}', lambda P: boule(P, c, .026), c - .04, c + .04, .003, uni('perle', '#FFF3DE', .2, 0, 1.), None, 3000, **bb)
    # la choucroute, montée en spirale : elle plie
    lier(lambda v: (lambda w: {'chou': w, 'tete': 1 - w})(lisse(.36, .62, v[:, 2] - t[2])))
    def chou(P):
        z = P[:, 2]; th = np.arctan2(P[:, 0], -P[:, 1] + .05); d = ell(P, (0, .055, .30), (.218, .185, .155)); d = smin(d, ell(P, (.0, .065, .46), (.180, .160, .155)), .07); d = smin(d, ell(P, (.012, .07, .60), (.115, .108, .100)), .06); s = np.sin(th + z * 34); return d + .017 * np.abs(s) ** .6 * -1 + .012 + .003 * np.sin(th * 11 + z * 34 * 11 * .3)
    piece('chou', chou, (-.27, -.18, .12), (.27, .29, .76), .0045, poil, None, 45000, **bb); pp('frange', [(-.165, -.095, .30), (-.05, -.146, .366), (.09, -.134, .366), (.185, -.068, .29)], [.030, .055, .050, .022], f2=lambda P, d: d - .004 * np.sin((P[:, 2] - P[:, 1]) * 120)); 
    piece('bandeau', lambda P: smax(chou(P) - .012, np.abs(P[:, 2] - .425 + .25 * P[:, 1]) - .022, .006), (-.27, -.2, .30), (.27, .30, .55), .0045, uniR, None, 14000, **bb)
    for s in (-1, 1): c = V(-.115 + s * .042, -.090, .475 + s * .012); piece(f'nd{s}', lambda P: ell(P, c, (.050, .022, .034), rot('y', -20)), c - .07, c + .07, .0035, uniR, None, 4000, **bb)
ASSISES = dict(garde=[('kepi', 'tete'), ('visiere', 'tete')], chanteuse=[('chou', 'tete')])
PERSOS = dict(garde=garde, serveur=serveur, chanteuse=chanteuse)
def fabriquer(nom):
    PERSOS[nom](); a = squelette(nom); bpy.context.view_layer.update(); from mathutils import Matrix
    for o in [o for o in bpy.data.objects if 'os' in o]: b = a.data.bones[o['os']]; w = o.matrix_world.copy(); o.parent = a; o.parent_type = 'BONE'; o.parent_bone = b.name; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); o.matrix_basis = w
    for o in [o for o in bpy.data.objects if any(c.name.startswith('modèles') for c in o.users_collection) or 'sousbock' in o.name]: bpy.data.objects.remove(o, do_unlink=True)
    return a
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
