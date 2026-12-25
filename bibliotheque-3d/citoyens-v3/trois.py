"""Les trois premiers citoyens redessinés : le garde (un bloc), le serveur (un trait), la chanteuse (une boule).
python trois.py nom sortie.png vue[,vue] [largeur] [échantillons]     (FIN=1.6 pour un essai rapide)"""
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
def garde():
    R = rot('z', -8) @ rot('x', 4); t = V(0, -.03, 1.02); H, TE, SOM = '#23407E', '#E99A8E', '#7A3B1E'; pm = peau_mat('g'); drap = pate('drap', H); fonce = pate('drap-fonce', '#1A2F60'); noir = uni('botte', '#1B1718', .28, 0, .5); rouge = pate('rouge', '#B3262B'); or_ = uni('or', '#E0AE45', .25, 1.); poil = pate('poil-g', SOM, rug=.7)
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
    for s in (-1, 1): tube(f'jambe{s}', [(s * .16, 0, .36), (s * .185, -.01, .24), (s * .20, -.01, .13)], [.15, .135, .11], fonce, f2=lambda P, d: d - .005 * np.sin(P[:, 2] * 130 + 5 * P[:, 0])); piece(f'botte{s}', lambda P: smax(smin(boudin(P, [(s * .20, .0, .20), (s * .205, .0, .08)], [.112, .10]), ell(P, (s * .235, -.10, .055), (.105, .17, .085)), .06), -P[:, 2], .01), (s * .22 - .16, -.31, -.01), (s * .22 + .16, .15, .33), .006, noir, None, 12000)
    # un poing sur la hanche, un saucisson en guise de matraque sur l'épaule
    G = [(-.27, .02, .90), (-.47, .04, .80), (-.53, .00, .65), (-.425, -.13, .56)]; D = [(.27, .02, .90), (.45, -.02, .77), (.49, -.17, .66), (.41, -.33, .75)]
    for n, L in (('mg', G), ('md', D)): tube(n, L, [.115, .105, .092, .083], drap, f2=lambda P, d, L=L: d - plis(P, L, .24, .10, .007)); a, b = np.array(L[-2]), np.array(L[-1]); u = unit(b - a); tube(n + 'r', [b - u * .03, b + u * .06], [.090, .094], rouge, f2=lambda P, d, b=b, u=u: smax(d, np.abs((P - b) @ V(*u)) - .030, .008))
    main('maing', (-.385, -.175, .535), (.90, -.38, -.22), (-.3, -1, .3), (None, pm), (TE, CORNE), .35, .7, 1.45); main('maind', (.385, -.375, .785), (-.16, -.30, 1), (.1, -1, -.2), (None, pm), (TE, CORNE), .45, .95, 1.5)
    sau = pate('saucisson', '#8C4136', rug=.6); S = [(.18, -.50, .88), (.36, -.455, .945), (.50, -.41, .995), (.68, -.36, 1.07)]; tube('saucisson', S, [.040, .052, .053, .038], sau, .004, f2=lambda P, d: d + .003 * np.maximum(np.abs(np.sin(abscisse(P, S) * 70)), 0) ** 8)
    fic = pate('ficelle', '#E8DCC0'); [tube(f'fic{i}', [a, a + V(*u)], [.012, .016 if i % 2 else .008], fic, .0025) for i, (a, u) in enumerate(((V(.15, -.51, .87), (-.04, -.01, .0)), (V(.71, -.35, 1.08), (.04, .0, .03))))]
    for s in (-1, 1): piece(f'epaulette{s}', lambda P: smax(ell(P, (s * .285, .01, .985), (.115, .10, .032), rot('y', s * 24)), -.0 * P[:, 0] - 1, .001), (s * .28 - .15, -.12, .88), (s * .28 + .15, .14, 1.07), .005, or_, None, 6000)
    piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0] / 1.15, P[:, 1] + .02) - .185) - .016, np.abs(P[:, 2] - .93 + .10 * P[:, 1]) - .045, .02), (-.3, -.3, .88), (.3, .25, 1.08), .005, rouge, None, 9000)
    # la tête : des bajoues plus larges que le crâne, le groin court et énorme
    oD, iD = oreille((.17, .03, .20), (.95, -.1, .16), (.1, -1, -.55), .235, .095, .55, 1.6, .5, .024); oG, iG = oreille((-.17, .03, .20), (-.95, -.1, .24), (-.1, -1, -.5), .235, .095, .50, 1.6, .5, .024)
    def tete(P):
        d = ell(P, (0, .02, .14), (.185, .175, .175)); d = smin(d, smin(ell(P, (-.145, -.045, .015), (.135, .135, .115)), ell(P, (.145, -.045, .015), (.135, .135, .115)), .05), .07); d = smin(d, ell(P, (0, -.03, -.075), (.21, .16, .085)), .03)
        g = boudin(P, [(0, -.10, .075), (0, -.225, .07)], [.12, .098]); d = smin(d, g, .05); d = smin(d, ell(P, (0, -.262, .078), (.125, .045, .098), rot('x', -8)), .02); d = smin(smin(d, oD(P), .03), oG(P), .03)
        for s in (-1, 1): d = smax(d, -ell(P, (s * .043, -.312, .083), (.021, .05, .034), rot('y', s * 12)), .012)
        return d
    def col(v):
        c = base(v, TE); c = blend(c, .75 * lisse(.05, .0, ell(v, (0, -.275, .078), (.13, .035, .10))), '#D8635F'); [None for _ in ()]
        for s in (-1, 1): c = blend(c, .6 * lisse(.09, .0, np.linalg.norm(v - V(s * .20, -.12, .04), axis=1)), '#DC5F58'); c = blend(c, lisse(.012, .0, ell(v, (s * .043, -.30, .083), (.018, .05, .031))), '#5B1F22')
        return {'c_peau': blend(blend(c, iD(v), '#D66C68'), iG(v), '#D66C68')}
    piece('tete', tete, (-.46, -.36, -.20), (.46, .24, .42), .0045, pm, col, 60000, R, t)
    yeux([dict(c=(-.060, -.150, .205), r=(.056, .050, .058), regard=(.30, -1, -.10), pup=.46, haut=(-.05, 8), bas=(-.62, 0), paup='#D9807A', mat=pm), dict(c=(.060, -.150, .205), r=(.056, .050, .058), regard=(.22, -1, -.10), pup=.46, haut=(.10, -10), bas=(-.62, 0), paup='#D9807A', mat=pm)], R, t)
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .0035, R=R, t=t, **k)
    for s in (-1, 1):
        pp(f'mou{s}', [(s * .005, -.292, -.015), (s * .075, -.290, -.040), (s * .155, -.245, -.035), (s * .225, -.20, .015), (s * .235, -.195, .060)], [.030, .042, .034, .020, .007], f2=lambda P, d: d - .0028 * np.sin(np.arctan2(P[:, 2] + .03, P[:, 1] + .27) * 9))
        pp(f'sour{s}', [(s * .020, -.222, .236), (s * .072, -.218, .258), (s * .136, -.168, .256)], [.016, .026, .012])
        pp(f'pate{s}', [(s * .185, -.035, .17), (s * .215, -.055, .10), (s * .215, -.075, .04)], [.022, .030, .016])
    # le képi, trop petit, tombé sur les sourcils
    K = rot('x', 11) @ rot('y', 7); kc = V(.01, -.035, .300)
    def cyl(P, z0, z1, r0, r1, k): q = (P - kc) @ K; z = q[:, 2]; r = r0 + (r1 - r0) * np.clip((z - z0) / (z1 - z0), 0, 1); return smax(np.hypot(q[:, 0], q[:, 1]) - r, np.maximum(z0 - z, z - z1), k)
    bb = dict(R=R, t=t); lo, hi = (-.25, -.33, .20), (.25, .25, .55)
    piece('kepi', lambda P: cyl(P, 0, .15, .150, .137, .016), lo, hi, .005, drap, None, 14000, **bb); piece('bande', lambda P: cyl(P, .0, .055, .155, .1525, .008), lo, hi, .005, rouge, None, 9000, **bb); piece('galon', lambda P: cyl(P, .053, .066, .156, .155, .004), lo, hi, .004, or_, None, 9000, **bb)
    piece('visiere', lambda P: (lambda q: smax(np.maximum(np.hypot(q[:, 0], q[:, 1] + .065) - .170, .10 - np.hypot(q[:, 0], q[:, 1])), np.abs(q[:, 2] - .002 + .30 * np.maximum(-q[:, 1] - .12, 0) + 1.1 * q[:, 0] ** 2 + .004) - .007, .008) * .7)((P - kc) @ K), lo, hi, .0045, noir, None, 9000, **bb)
    c = kc + K @ V(0, -.146, .105); piece('cocarde', lambda P: ell(P, c, (.026, .012, .026)), c - .04, c + .04, .003, or_, None, 3000, **bb)
def serveur():
    """Il court vers la gauche de l'image, le plateau haut, le reste derrière."""
    R = rot('z', -44) @ rot('y', 0) @ rot('x', -4); t = V(-.33, -.02, 1.47); TE = '#F5BFB2'; pm = peau_mat('s'); blanc = pate('chemise', '#F1EBDD'); gilet = pate('gilet', '#8E1F2B'); nr = pate('pantalon', '#27242C'); tab = pate('tablier', '#F4EEE2'); poil = pate('poil-s', '#D9822B', rug=.7); corne = pate('sabot', CORNE, rug=.35)
    T = [(.07, 0, .70), (.03, 0, .86), (-.05, 0, 1.02), (-.13, 0, 1.17)]
    piece('torse', lambda P: smin(boudin(P, T, [.112, .108, .112, .105]), ell(P, (.0, -.0, .83), (.135, .125, .11)), .06), (-.32, -.25, .52), (.28, .25, 1.35), .0055, blanc, None, 20000)
    piece('gilet', lambda P: smax(smin(boudin(P, T, [.112, .108, .112, .105]), ell(P, (.0, -.0, .83), (.135, .125, .11)), .06) - .010, np.maximum((P - V(-.13, 0, 1.17)) @ V(*unit((-.45, 0, .9))) - .02, (V(.07, 0, .70) - P) @ V(*unit((-.3, 0, .95))) - .03), .012), (-.32, -.25, .52), (.28, .25, 1.35), .0055, gilet, None, 20000)
    # le cou, long, tendu vers l'avant
    tube('cou', [(-.14, 0, 1.19), (-.20, 0, 1.29), (-.29, -.0, 1.38)], [.058, .050, .058], pm, col=lambda v: {'c_peau': base(v, TE)}); 
    nd = pate('noeud', '#1E1B22'); c = V(-.222, -.052, 1.225)
    for s in (-1, 1): piece(f'np{s}', lambda P: ell(P, c + V(-.028 * s, -.022 * s, .018 * s), (.042, .022, .030), rot('y', -35)), c - .1, c + .1, .003, nd, None, 4000)
    # les jambes en grand écart
    A = [(.04, -.06, .68), (-.22, -.085, .66), (-.36, -.09, .52), (-.30, -.09, .34)]; B = [(.09, .06, .68), (.27, .07, .53), (.46, .075, .47), (.64, .08, .50)]
    for n, L, k in (('ja', A, .27), ('jb', B, .28)): tube(n, L, [.105, .082, .068, .062], nr, f2=lambda P, d, L=L, k=k: d - plis(P, L, k, .08, .006, .04))
    sabot('sa', (-.315, -.09, .20), (-.93, -.05, .36), corne, .19, .070, .085, haut=(.36, 0, .93)); sabot('sb', (.755, .08, .52), (-.25, 0, -.97), corne, .19, .070, .085, haut=(-.97, 0, .25))
    [tube(f'chev{i}', [a, b], [.040, .036], pm, col=lambda v: {'c_peau': base(v, TE)}) for i, (a, b) in enumerate((((-.30, -.09, .36), (-.295, -.09, .25)), ((.62, .08, .50), (.71, .08, .50))))]
    # le tablier : drapé sur la cuisse levée, il flotte derrière
    def tabl(P):
        d = smin(boudin(P, A, [.105, .082, .068, .062]), ell(P, (.05, 0, .74), (.135, .125, .12)), .04) - .013; d = smax(d, np.maximum(-.235 - P[:, 0], np.maximum(.60 - .5 * (P[:, 0] + .1) - P[:, 2], P[:, 0] - .10)), .012); u = np.clip((.70 - P[:, 2]) / .34, 0, 1)
        return smin(d, smax(np.abs(P[:, 1] + .150 + .03 * u - .020 * u * np.sin(P[:, 0] * 42 + 5 * u)) * .7 - .006, np.maximum(np.maximum(-.235 + .30 * u ** 1.6 - P[:, 0], P[:, 0] - .10 - .26 * u), np.maximum(P[:, 2] - .70, .37 + .02 * np.sin(P[:, 0] * 25) - P[:, 2])), .012), .03)
    piece('tablier', tabl, (-.32, -.30, .30), (.45, .20, .90), .0055, tab, None, 26000)
    # un bras au ciel avec le plateau, l'autre jeté en arrière
    H = [(-.12, .09, 1.14), (-.02, .22, 1.24), (-.02, .23, 1.44), (-.05, .19, 1.66)]; Q = [(-.12, -.10, 1.13), (.08, -.17, 1.07), (.25, -.19, 1.15), (.40, -.17, 1.30)]
    for n, L in (('bh', H), ('bq', Q)): tube(n, L, [.062, .055, .050, .052], blanc, f2=lambda P, d, L=L: d - plis(P, L, .2, .10, .006, .04)); a, b = np.array(L[-2]), np.array(L[-1]); u = unit(b - a); tube(n + 'p', [b, b + u * .03], [.058, .058], blanc)
    main('mh', (-.055, .185, 1.70), (-.05, -.05, 1), (0, -1, .0), (None, pm), (TE, CORNE), .8, .25, 1.1); main('mq', (.43, -.165, 1.335), (.7, .1, .7), (.7, .0, -.7), (None, pm), (TE, CORNE), 1., .1, 1.1)
    Z = rot('y', 13) @ rot('x', 7); pc = V(-.065, .175, 1.86); al = uni('etain', '#C9CDD2', .25, 1.)
    piece('plateau', lambda P: (lambda q: smax(np.minimum(np.abs(q[:, 2]) - .006, np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1]) - .222) - .007, np.abs(q[:, 2] - .012) - .016)), np.hypot(q[:, 0], q[:, 1]) - .229, .003))((P - pc) @ Z), pc - .27, pc + .27, .0045, al, None, 14000)
    # la tête : une poire couchée, un groin interminable, les yeux qui sortent
    oD, iD = oreille((.075, .07, .16), (.40, .95, .30), (.8, -.4, .3), .30, .070, .30, 1.4, .35, .017); oG, iG = oreille((-.075, .07, .16), (-.42, .95, .52), (-.8, -.4, .4), .30, .070, .20, 1.4, .35, .017); GR = [(0, -.05, .02), (0, -.18, .0), (0, -.31, .005), (0, -.37, .015)]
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
    yeux([dict(c=(-.052, -.095, .185), r=(.056, .052, .066), regard=(.42, -1, .02), pup=.24, haut=(-.78, 0), paup='#E59A90', mat=pm), dict(c=(.052, -.095, .185), r=(.060, .055, .072), regard=(.34, -1, .02), pup=.24, haut=(-.80, 0), paup='#4A3A3C', mat=pm)], R, t)
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .003, R=R, t=t, **k)
    for s in (-1, 1): pp(f'sour{s}', [(s * .022, -.115, .285 + .004 * s), (s * .060, -.115, .290), (s * .105, -.085, .262)], [.007, .011, .006]); pp(f'mou{s}', [(s * .004, -.385, -.047), (s * .05, -.375, -.052), (s * .098, -.345, -.030), (s * .125, -.33, .004)], [.010, .013, .008, .003])
    for i, (x, l, z) in enumerate(((-.04, .15, .05), (0, .20, .085), (.045, .16, .03), (.02, .13, .13))): pp(f'mech{i}', [(x, -.02, .205), (x * 1.3, .06, .235 + z * .4), (x * 1.6, .06 + l, .22 + z)], [.026, .021, .004])
    # le canotier s'envole
    cc = (V(.24, -.02, 1.70) - t) @ R; C = R.T @ rot('y', 38) @ rot('x', 22); pai = pate('paille', '#EBCB83', rug=.7); q_ = lambda P: (P - cc) @ C; bb = dict(R=R, t=t); lo, hi = cc - .2, cc + .2
    piece('canotier', lambda P: (lambda q: np.minimum(smax(np.hypot(q[:, 0], q[:, 1]) - .165, np.abs(q[:, 2]) - .007, .008), smax(np.hypot(q[:, 0], q[:, 1]) - .100, np.abs(q[:, 2] - .035) - .038, .010)))(q_(P)), lo, hi, .0045, pai, None, 14000, **bb); piece('ruban', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - .104, np.abs(q[:, 2] - .026) - .017, .003))(q_(P)), lo, hi, .0045, gilet, None, 9000, **bb)
    eau = uni('goutte', '#9FD4EC', .08, 0, 1.); [pp(f'gou{i}', [a, np.array(a) + V(*b)], [.013, .003], eau) for i, (a, b) in enumerate((((.17, .02, .27), (.03, .05, .02)), ((.19, -.05, .19), (.04, .04, .01)), ((.15, -.03, .33), (.03, .045, .03))))]
    # les chopes glissent
    import charger as B; bpy.context.view_layer.update()
    for (x, y, pen, la) in ((-.105, .02, 9, 200), (.075, -.085, 16, 300), (.085, .10, 12, 20)): p = pc + Z @ V(x, y, .012); PIECES.append(B.poser('chope-douzi-pleine', tuple(p), ech=1.0, rot=(5, pen, la)))
    mou = uni('mousse-vol', '#FFF6E0', .5); bi = uni('biere-vol', '#E08A1E', .06, 0, 1.)
    for i, (x, y, z, k) in enumerate(((.06, .10, 2.10, 1), (.12, .12, 2.13, .7), (.17, .09, 2.10, 1.1), (.23, .12, 2.04, .6), (.20, .13, 2.16, .5))): tube(f'vol{i}', [(x, y, z), (x + .03 * k, y, z + .012)], [.019 * k, .010 * k], mou if i % 2 else bi, .003)
def chanteuse():
    """Une boule à pois sous une choucroute ; elle tient la note."""
    R = rot('z', -14) @ rot('y', 13) @ rot('x', -13); t = V(.02, -.02, .70); TE = '#F29C9B'; pm = peau_mat('c'); robe = pate('robe', '#C8202F', pois=('#FBF3E4', .088)); uniR = pate('robe-unie', '#C8202F'); blanc = pate('creme', '#FBF3E4'); poil = pate('poil-c', '#F0C04A', rug=.55); corne = uni('vernis', '#8E1420', .2, 0, 1.); noir = uni('noir', '#1A1416', .4)
    def robef(P, e=0):
        th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; k = lisse(.40, .15, z); r = .335 * np.sqrt(np.clip(1 - ((z - .36) / .36) ** 2, .0, 1)); r = np.where(z < .40, .333 + .075 * k, r); r = r + k * .026 * np.sin(th * 9 + .6); return smax((np.hypot(P[:, 0], P[:, 1]) - r - e) * .75, np.maximum(.155 + .018 * np.sin(th * 9 + 2) - z, z - .70), .03)
    def qr(v): th = np.arctan2(v[:, 0], -v[:, 1]); return {'q': np.stack([th * .352, v[:, 2] + .0 * th, 0 * th], 1)}
    piece('robe', robef, (-.47, -.47, .10), (.47, .47, .74), .006, robe, qr, 45000)
    piece('jupon', lambda P: smax(np.abs(robef(P + V(0, 0, .030)) + .022) - .012, P[:, 2] - .20, .004), (-.47, -.47, .08), (.47, .47, .24), .006, blanc, None, 20000)
    for s, L in ((-1, [(-.12, -.02, .22), (-.13, -.03, .12), (-.13, -.035, .05)]), (1, [(.12, .0, .22), (.17, .02, .15), (.30, .04, .14)])): tube(f'j{s}', L, [.070, .055, .046], pm, col=lambda v: {'c_peau': base(v, TE)})
    sabot('s1', (-.13, .015, 0), (-.25, -1, 0), corne, .16, .066, .070); sabot('s2', (.345, .045, .10), (.55, -.45, .70), corne, .16, .066, .070, haut=(-.75, .1, .65))
    # les bras : le micro d'un côté, le ciel de l'autre
    A = [(-.23, -.08, .56), (-.36, -.21, .50), (-.33, -.36, .55), (-.225, -.44, .635)]; Bq = [(.24, -.03, .58), (.40, -.06, .64), (.53, -.08, .76), (.60, -.09, .93)]
    for n, L in (('a', A), ('b', Bq)): tube('bras' + n, L, [.066, .056, .048, .038], pm, col=lambda v: {'c_peau': base(v, TE)}); c = V(*L[0]) * .82 + V(*L[1]) * .18; piece('ballon' + n, lambda P: ell(P, c, (.112, .112, .10)) + .008 * np.sin(np.arctan2(P[:, 2] - c[2], P[:, 1] - c[1]) * 7) * lisse(.02, .08, np.hypot(P[:, 2] - c[2], P[:, 1] - c[1])), c - .15, c + .15, .005, uniR, None, 12000); u = unit(V(*L[1]) - V(*L[0])); m_ = V(*L[0]) * .82 + V(*L[1]) * .18 + V(*u) * .085; tube('liseré' + n, [m_ - u * .012, m_ + u * .012], [.078, .078], blanc, f2=lambda P, d, m_=m_, u=u: smax(d, np.abs((P - m_) @ V(*u)) - .012, .006))
    main('ma', (-.215, -.445, .645), (.75, -.15, .65), (-.5, -.8, .4), (None, pm), (TE, CORNE), .35, .8, 1.1); main('mb', (.605, -.09, .955), (.25, -.05, 1), (.2, 1, 0), (None, pm), (TE, CORNE), .45, .45, 1.35)
    m0, m1 = V(-.150, -.505, .600), V(-.105, -.525, .735); ax = unit(m1 - m0); ch = uni('chrome', '#D8DADF', .16, 1.); tube('mic', [m0 - ax * .06, m1], [.017, .022], noir, .003); mt = m1 + ax * .045; EE = repere(ax, (0, -1, 0)); piece('micro', lambda P: (lambda q: ell(q, (0, 0, 0), (.046, .040, .060)) + .0016 * np.sin(q[:, 2] * 420))((P - mt) @ EE), mt - .08, mt + .08, .0024, ch, None, 24000)
    # la tête : ronde, posée à même la robe, le groin en l'air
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
    lan = pate('langue', '#E2616C', rug=.35); bb = dict(R=R, t=t); piece('langue', lambda P: smax(ell(P, (0, -.165, -.012), (.040, .060, .022)), .004 - np.abs(P[:, 0]) - 0 * P[:, 1] - .004, .004), (-.06, -.25, -.05), (.06, -.08, .03), .003, lan, None, 4000, **bb); piece('dents', lambda P: smax(ell(P, (0, -.190, .085), (.036, .030, .018)), -(P[:, 2] - .068), .004), (-.05, -.24, .05), (.05, -.14, .11), .003, uni('dent', '#FFF9EC', .3), None, 3000, **bb)
    yeux([dict(c=(s * .078, -.150, .215), r=(.060, .050, .060), regard=(0, -1, 0), pup=.4, haut=(.62, s * 10), paup='#5FA8C8', mat=pm) for s in (-1, 1)], R, t)
    def pp(nom, pts, rs, m=poil, **k): return tube(nom, pts, rs, m, .0035, R=R, t=t, **k)
    for s in (-1, 1):
        for i, (a, l) in enumerate(((-.5, .034), (.1, .040), (.7, .042))): x = s * (.078 + .05 * np.sin(a)); y, z = -.150 - .050 * np.cos(a * .8), .185 - .010 * np.cos(a); pp(f'cil{s}{i}', [(x, y, z), (x + s * l * .5 * np.sin(a) , y - l * .5, z - .012), (x + s * l * np.sin(a) * 1.2, y - l * .85, z - .004)], [.0065, .006, .0025], noir)
        pp(f'sour{s}', [(s * .035, -.180, .318), (s * .085, -.172, .345), (s * .140, -.125, .325)], [.008, .011, .005], pate('sourcil', '#8A5A1E')); pp(f'boucle{s}', [(s * .19, -.075, .21), (s * .235, -.10, .15), (s * .215, -.13, .10), (s * .185, -.125, .125)], [.034, .032, .024, .012]); c = V(s * .235, -.075, .065); piece(f'bo{s}', lambda P: boule(P, c, .026), c - .04, c + .04, .003, uni('perle', '#FFF3DE', .2, 0, 1.), None, 3000, **bb)
    # la choucroute, montée en spirale
    def chou(P):
        z = P[:, 2]; th = np.arctan2(P[:, 0], -P[:, 1] + .05); d = ell(P, (0, .055, .30), (.218, .185, .155)); d = smin(d, ell(P, (.0, .065, .46), (.180, .160, .155)), .07); d = smin(d, ell(P, (.012, .07, .60), (.115, .108, .100)), .06); s = np.sin(th + z * 34); return d + .017 * np.abs(s) ** .6 * -1 + .012 + .003 * np.sin(th * 11 + z * 34 * 11 * .3)
    piece('chou', chou, (-.27, -.18, .12), (.27, .29, .76), .0045, poil, None, 45000, **bb); pp('frange', [(-.165, -.115, .30), (-.05, -.175, .372), (.09, -.160, .372), (.185, -.085, .29)], [.030, .055, .050, .022], f2=lambda P, d: d - .004 * np.sin((P[:, 2] - P[:, 1]) * 190)); 
    piece('bandeau', lambda P: smax(chou(P) - .012, np.abs(P[:, 2] - .425 + .25 * P[:, 1]) - .022, .006), (-.27, -.2, .30), (.27, .30, .55), .0045, uniR, None, 14000, **bb)
    for s in (-1, 1): c = V(-.12 + s * .042, -.105, .475 + s * .012); piece(f'nd{s}', lambda P: ell(P, c, (.050, .022, .034), rot('y', -20)), c - .07, c + .07, .0035, uniR, None, 4000, **bb)
PERSOS = dict(garde=garde, serveur=serveur, chanteuse=chanteuse)
if __name__ == '__main__':
    import voir; a = sys.argv[1:] + [''] * 4; bpy.ops.wm.read_factory_settings(use_empty=True); PERSOS[a[0]](); bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAUVE'], compress=True) if os.environ.get('SAUVE') else None; voir.studio('#7E8FA3'); mi = {'garde': (0, .68, 1.0), 'serveur': (.12, .98, 1.32), 'chanteuse': (.06, .72, .98)}[a[0]]; V3 = lambda *p: tuple(p)
    tz = {'garde': 1.15, 'serveur': 1.52, 'chanteuse': .88}[a[0]]; tx = {'garde': 0, 'serveur': -.42, 'chanteuse': .0}[a[0]]
    voir.VUES.update(pied=(V3(mi[0] - .7, -4.6, mi[1] + .25), V3(mi[0], 0, mi[1]), 78 / mi[2], 1.), visage=(V3(tx - .55, -2.6, tz + .12), V3(tx, -.08, tz), 78, 1.), dos=(V3(mi[0] + 1.5, 4.2, mi[1] + .3), V3(mi[0], 0, mi[1]), 50 / mi[2], 1.), droite=(V3(mi[0] + 2.6, -3.6, mi[1] + .3), V3(mi[0], 0, mi[1]), 78 / mi[2], 1.))
    for q in a[2].split(','): voir.photo(a[1].replace('.png', f'_{q}.png'), q, int(a[3] or 500), int(a[4] or 16)) if q else None
