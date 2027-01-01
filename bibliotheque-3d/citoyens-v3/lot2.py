"""Deuxième lot : le cuisinier (un champignon), le pépé au béret (un point d'interrogation), le punk à crête (un V).
python lot2.py nom sortie.blend     (FIN=1.6 pour un essai rapide)"""
from trois import *
import trois
R0 = np.eye(3)
def narines(P, d, x, y, z, r=(.014, .036, .020), k=.008):
    for s in (-1, 1): d = smax(d, -ell(P, (s * x, y, z), r), k)
    return d
def teinte_groin(c, v, groin, x, y, z, coul, r=(.013, .036, .019)):
    c = blend(c, .7 * lisse(.03, .0, ell(v, *groin)), coul)
    for s in (-1, 1): c = blend(c, lisse(.009, .0, ell(v, (s * x, y, z), r)), '#5B1F22')
    return c
def joues(c, v, p, r, coul, f=.65):
    for s in (-1, 1): c = blend(c, f * lisse(r, .01, np.linalg.norm(v - V(s * p[0], p[1], p[2]), axis=1)), coul)
    return c
def bras(n, k, A3, r, mat, revers=None, lg=.05, pli=.006):
    L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); lier(membre('bras.' + n, 'avant_bras.' + n, *L, lg)); s = np.linalg.norm(np.subtract(L[1], L[0])); tube('manche' + n, L, r, mat, f2=lambda P, d: d - plis(P, L, s, .10, pli)); rr = r[2] + .008
    if revers: tube('revers' + n, [b - u * .025, b + u * .035], [rr, rr + .003], revers, f2=lambda P, d: smax(d, np.abs((P - b) @ V(*u)) - .026, .008))
    return u
def sourcils_os(t, x, y, z): [os_neuf('sourc.' + n, 'tete', V(k * x, y, z) + t) for n, k in (('R', -1), ('L', 1))]
def basket(nom, p, avant, tige, blanc, lacet, L=.25, W=.066, h=1.):
    """Une vraie basket montante : semelle, bout rond, tige, lacets."""
    E = repere(avant, (0, 0, 1)); p = V(*p); q_ = lambda P: (P - p) @ E / V(1, h, 1); c = p + E @ V(0, .08, L * .4); m_ = max(.21, L * .5 + W + .04); lo, hi = c - m_, c + m_
    def pied(q, e): z = np.clip(q[:, 2], .0, L * .78); return np.hypot(q[:, 0], q[:, 2] - z) - (W + .012 * lisse(.0, L * .78, z) + e)
    haut = lambda q: smax(smin(ell(q, (0, .035, L * .55), (W * 1.02, .062, L * .46)), boudin(q, [(0, .04, .02), (0, .11, .015), (0, .17, .005)], [W * .92, W * .82, W * .80]), .035), .02 - q[:, 1], .006)
    piece(nom + 'tige', lambda P: haut(q_(P)), lo, hi, .0045, tige, None, 11000); piece(nom + 'semelle', lambda P: (lambda q: smax(pied(q, .006), np.abs(q[:, 1] - .019) - .019, .008))(q_(P)), lo, hi, .0045, blanc, None, 9000)
    piece(nom + 'bout', lambda P: (lambda q: smax(haut(q) - .005, L * .70 - q[:, 2], .006))(q_(P)), lo, hi, .0045, blanc, None, 6000)
    for i in range(4): z = L * (.50 - .085 * i); y = .10 + .020 * i; piece(f'{nom}lac{i}', lambda P: (lambda q: smax(np.abs(haut(q)) - .006, np.maximum(np.abs(q[:, 1] * .55 + (q[:, 2] - z) * -.3 - y * .55) - .006, np.maximum(np.abs(q[:, 0]) - .036, L * .08 - q[:, 2])), .003))(q_(P)), lo, hi, .0035, lacet, None, 2500)

def cuisinier():
    """Un champignon : petit, planté sur deux pattes courtes, sous une toque plus grosse que lui."""
    TE = '#F0A79A'; t = V(0, -.02, .66); A3 = ((.21, .0, .56), (.37, .02, .44), (.46, -.07, .32)); J3 = ((.11, 0, .22), (.13, -.02, .145), (.135, -.01, .07)); corps(*A3, *J3, .24, .34, (0, 0, .62)); TR = fondu('bassin', 'buste', .24, .46); lier(TR)
    pm = peau_mat('k'); bl = pate('veste-cuisine', '#F3EEE2'); tq = pate('toque', '#F8F4EA', rug=.7); bleu = pate('pantalon-k', '#33496E'); rouge = pate('foulard', '#C22A2E'); noir = pate('moustache-k', '#231A1C', rug=.4); corne = pate('sabot-k', CORNE, rug=.35); bt = uni('bouton-k', '#2B2A33', .3, 0, .6); al = uni('inox', '#CDD1D6', .2, 1.)
    def torse(P): d = ell(P, (0, -.045, .37), (.275, .265, .215)); return smin(d, ell(P, (0, .0, .54), (.215, .165, .12)), .12)
    veste = lambda P: smax(torse(P), .205 + .010 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 7) - P[:, 2], .02)
    lo, hi = (-.34, -.36, .15), (.34, .27, .70); piece('veste', veste, lo, hi, .0055, bl, None, 30000)
    def bord(P): return smax(veste(P) - .007, np.maximum(np.abs(P[:, 0] - .125 + .10 * (.62 - P[:, 2])) - .006, P[:, 1]), .004)
    piece('bord', bord, lo, hi, .0045, pate('ombre', '#D9D0BE'), None, 9000)
    for i, z in enumerate((.29, .38, .47)):
        for x in (-.075, .075): p, n = sur(veste, (x, -.7, z), (0, 1, 0)); bouton(f'b{i}{x}', p, n, .018, bt)
    lier('bassin'); piece('culotte', lambda P: ell(P, (0, -.01, .25), (.225, .21, .10)), (-.3, -.3, .1), (.3, .3, .4), .0055, bleu, None, 9000)
    # torchon coincé dans la ceinture
    p, n = sur(veste, (.15, -.7, .30), (0, 1, 0)); n = V(*unit((n[0], n[1], 0))); lar = np.cross(n, (0, 0, 1)); tube('torchon', [p + V(0, 0, .015), p + n * .012 - V(0, 0, .03), p + n * .016 - V(0, 0, .09), p + n * .010 - V(0, 0, .15)], [.030, .046, .056, .062], rouge, .004, plat=(tuple(n), .26), f2=lambda P, d: smax(d - .006 * np.sin((P - p) @ V(*lar) * 110) * lisse(p[2], p[2] - .08, P[:, 2]), p[2] - .165 + .010 * np.sin((P - p) @ V(*lar) * 60) - P[:, 2], .006))
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .04)); tube('jambe' + n, J, [.098, .082, .072], bleu); lier('pied.' + n); sabot('sab' + n, (k * .14, .035, 0), (k * .35, -1, 0), corne, .20, .082, .080)
        u = bras(n, k, A3, [.090, .078, .068], bl, bl, .05, .005); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .012, vv, dd, (None, pm), (TE, CORNE), .4, .5 if k > 0 else .6, 1.25, poing=OBJETS and k > 0)
    # la louche, dans la main gauche
    if OBJETS: q, _, _, E = prise(A3[2], A3[1], 1); g = lambda x, y, z: V(*q) + E @ V(x, y, z); lier('main.L'); a, b = g(.13, -.058, .099), g(-.36, -.058, .099); tube('manche-louche', [a, (a + b) / 2, b], [.011, .009, .009], al, .003); c = b + E @ V(-.064, -.002, 0); ax = E[:, 1]; piece('louche', lambda P: smax(np.abs(boule(P, c, .066)) - .005, (P - c) @ ax - .012, .004), c - .08, c + .08, .0032, al, None, 9000)
    lier('buste'); piece('foulard', lambda P: smin(smax(np.abs(np.hypot(P[:, 0] / 1.1, P[:, 1] + .01) - .150) - .026, np.abs(P[:, 2] - .615 + .25 * P[:, 1]) - .026, .02), smin(ell(P, (-.03, -.215, .575), (.034, .026, .060), rot('y', 22)), ell(P, (.035, -.215, .578), (.034, .026, .056), rot('y', -24)), .012), .02), (-.24, -.28, .48), (.24, .22, .72), .0045, rouge, None, 12000)
    # la tête : large, le menton dans le foulard, le groin levé avec mépris
    lier(oreilles_os((.185, .03, .12), t, .05)); oD, iD = oreille((.185, .03, .12), (.95, .05, -.35), (.1, -1, .0), .17, .080, .45, 1.6, .5, .022); oG, iG = oreille((-.185, .03, .12), (-.95, .05, -.25), (-.1, -1, .0), .17, .080, .45, 1.6, .5, .022); GRO = ((0, -.262, .118), (.088, .032, .070), rot('x', -24))
    def tete(P):
        d = smin(ell(P, (0, .02, .12), (.200, .175, .160)), ell(P, (0, .045, .22), (.166, .148, .140)), .05); d = smin(d, smin(ell(P, (-.125, -.07, .045), (.125, .125, .100)), ell(P, (.125, -.07, .045), (.125, .125, .100)), .04), .06); d = smin(d, ell(P, (0, -.07, -.015), (.14, .12, .07)), .04); d = smin(d, boudin(P, [(0, -.12, .095), (0, -.235, .110)], [.085, .070]), .04); d = smin(d, ell(P, *GRO), .014)
        d = smin(smin(d, oD(P), .025), oG(P), .025); d = narines(P, d, .031, -.296, .128, (.015, .036, .023))
        return smax(d, -boudin(P, [(-.050, -.188, -.008), (0, -.200, .004), (.050, -.188, -.008)], [.006, .011, .006]), .008)
    def col(v): c = base(v, TE); c = joues(c, v, (.165, -.155, .055), .085, '#E0604F', .8); c = teinte_groin(c, v, GRO, .031, -.296, .128, '#D9685F', (.014, .036, .022)); c = blend(c, lisse(.010, .0, boudin(v, [(-.050, -.188, -.008), (0, -.200, .004), (.050, -.188, -.008)], [.006, .011, .006])), '#8A2F2E'); return {'c_peau': blend(blend(c, iD(v), '#D66C68'), iG(v), '#D66C68')}
    piece('tete', tete, (-.42, -.35, -.12), (.42, .24, .34), .0042, pm, col, 60000, R0, t)
    yeux([dict(c=(k * .066, -.140, .228), r=.056, pup=.44, paup='#DE8A7E', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .07, -.165, .30); os_neuf('mou', 'tete', V(0, -.22, .07) + t); os_neuf('toque', 'tete', V(0, .02, .31) + t); os_neuf('toque2', 'toque', V(0, .02, .46) + t)
    def pp(nom, pts, rs, m=noir, **k): return tube(nom, pts, rs, m, .003, R=R0, t=t, **k)
    for s in (-1, 1): lier('mou'); pp(f'mou{s}', [(s * .004, -.258, .036), (s * .055, -.258, .022), (s * .130, -.235, .030), (s * .195, -.215, .080), (s * .195, -.215, .130), (s * .165, -.225, .134)], [.013, .017, .013, .009, .006, .003]); lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .022, -.166, .286), (s * .070, -.168, .302), (s * .124, -.130, .284)], [.009, .014, .006])
    # la toque : un bandeau, puis un nuage qui penche
    bb = dict(R=R0, t=t); K = rot('x', -6); kc = V(0, .045, .268)
    lier('toque'); piece('bandeau', lambda P: (lambda q: smax(np.abs(np.hypot(q[:, 0], q[:, 1] * 1.08) - .160 - .03 * q[:, 2]) - .013, np.abs(q[:, 2] - .075) - .080, .010))((P - kc) @ K), (-.25, -.25, .20), (.25, .30, .51), .0048, tq, None, 16000, **bb)
    def nuage(P):
        th = np.arctan2(P[:, 0], -(P[:, 1] - .03)); d = ell(P, (.0, .04, .66), (.400, .360, .200)); d = smin(d, ell(P, (-.17, -.02, .79), (.23, .23, .17)), .08); d = smin(d, ell(P, (.20, .07, .75), (.23, .23, .17)), .08); d = smin(d, ell(P, (0, .045, .425), (.186, .174, .085)), .08)
        return (d + .013 * np.abs(np.sin(th * 7 + .5 * np.sin(P[:, 2] * 9))) ** .7 * lisse(.98, .58, P[:, 2]) - .004) * .85
    lier(lambda v: (lambda w: {'toque2': w, 'toque': 1 - w})(lisse(.47, .70, v[:, 2] - t[2]))); piece('nuage', nuage, (-.48, -.40, .32), (.50, .48, 1.04), .006, tq, None, 45000, **bb)

CANNE = (0, -.44, 0)
def pepe():
    """Un point d'interrogation : le dos rond, la tête devant, tout le poids sur la canne."""
    TE = '#EDB5A6'; t = V(0, -.27, .80); A3 = ((.17, -.02, .80), (.27, -.05, .60), (.12, -.26, .54)); J3 = ((.085, .06, .40), (.10, .0, .235), (.105, .05, .09)); corps(*A3, *J3, .42, .55, (0, -.13, .86)); lier(fondu('bassin', 'buste', .40, .62))
    pm = peau_mat('p'); laine = pate('gilet-p', '#B9812F', rug=.85); cote_ = pate('cotes', '#8F5F1E', rug=.85); ch = pate('chemise-p', '#DCE3E6'); pan = pate('pantalon-p', '#5A5348'); feutre = pate('beret', '#24304F', rug=.9); blanc = pate('poil-p', '#F4F1EA', rug=.75); bois = pate('canne', '#6B3A1E', rug=.35); ecaille = uni('ecaille', '#3A2017', .2, 0, 1.); pan_t = pate('charentaise', '#8C2A2C', raies=('#2E4B3A', .034), rug=.85); sem = pate('semelle-p', '#E3D6BC')
    DOS = [(0, .055, .42), (0, .10, .58), (0, .095, .74), (0, -.02, .855)]; T = lambda P: smin(boudin(P, DOS, [.170, .195, .185, .115]), ell(P, (0, -.05, .53), (.155, .145, .13)), .08)
    gil = lambda P: smax(T(P), .385 - P[:, 2] + .25 * P[:, 1], .015); lo, hi = (-.27, -.27, .28), (.27, .36, 1.02)
    piece('gilet', gil, lo, hi, .0055, laine, None, 30000); piece('cote-bas', lambda P: smax(gil(P) - .010 - .003 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 46), np.abs(.415 - P[:, 2] + .25 * P[:, 1]) - .028, .008), lo, hi, .0045, cote_, None, 16000); piece('cote-dev', lambda P: smax(gil(P) - .009, np.maximum(np.maximum(np.abs(P[:, 0]) - .024, P[:, 1]), P[:, 2] - .80), .006), lo, hi, .0045, cote_, None, 9000)
    for i, z in enumerate((.47, .55, .63)): p, n = sur(gil, (.0, -.7, z), (0, 1, 0)); bouton(f'b{i}', p + n * .008, n, .016, ecaille)
    lier('bassin'); piece('culotte', lambda P: smin(ell(P, (0, .05, .40), (.165, .165, .10)), ell(P, (0, .13, .38), (.13, .11, .10)), .04), (-.25, -.2, .2), (.25, .32, .55), .0055, pan, None, 9000)
    lier('buste'); tube('col', [(0, -.045, .845), (0, -.10, .865)], [.112, .098], ch, col=None)
    lier(fondu('buste', 'tete', -.10, -.20, 1) if False else (lambda v: (lambda w: {'tete': w, 'buste': 1 - w})(lisse(-.10, -.20, v[:, 1])))); tube('cou', [(0, -.04, .84), (0, -.14, .87), (0, -.24, .88)], [.085, .078, .085], pm, col=lambda v: {'c_peau': base(v, TE)})
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .05)); tube('jambe' + n, [J[0], J[1], (J[2][0], J[2][1], .10)], [.105, .088, .086], pan, f2=lambda P, d: d - plis(P, J, .30, .10, .008, .05)); lier('pied.' + n)
        E = repere((k * .25, -1, 0), (0, 0, 1)); c = V(k * .105, .075, 0); q_ = lambda P: (P - c) @ E; lo2, hi2 = c - V(.16, .27, .02), c + V(.16, .12, .18)
        def at(v): return {'q': q_(v)}
        piece('charent' + n, lambda P: (lambda q: smax(smin(ell(q, (0, .035, .125), (.068, .062, .095)), ell(q, (0, .045, .02), (.062, .068, .075)), .04), .014 - q[:, 1], .006))(q_(P)), lo2, hi2, .0045, pan_t, at, 9000); piece('sem' + n, lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 2] - np.clip(q[:, 2], .015, .150)) - .068, np.abs(q[:, 1] - .010) - .010, .005))(q_(P)), lo2, hi2, .0045, sem, None, 5000)
        u = bras(n, k, A3, [.085, .072, .060], laine, cote_, .10, .003); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .01, vv, dd, (None, pm), (TE, CORNE), .35, .85 if OBJETS else .5, 1.12)
    # la canne, tenue à deux mains, reste plantée
    os_neuf('canne', 'racine', CANNE)
    if OBJETS: lier('canne'); x, y, _ = CANNE; tube('canne', [(x, y, .04), (x, y, .3), (x, y, .50), (x, y + .015, .555), (x, y + .07, .575), (x, y + .12, .545)], [.014, .015, .017, .019, .020, .020], bois, .0032); tube('bout-canne', [(x, y, .020), (x, y, .062)], [.020, .018], uni('gomme', '#222222', .7), .003)
    # la tête : longue, tombante ; les oreilles pendent, le groin aussi
    lier(oreilles_os((.125, .04, .15), t, .04)); oD, iD = oreille((.125, .05, .16), (.52, -.10, -1), (.5, -1, .2), .25, .072, -.35, 1.2, .10, .020); oG, iG = oreille((-.125, .05, .16), (-.52, -.10, -1), (-.5, -1, .2), .25, .072, -.35, 1.2, .10, .020); GRO = ((0, -.335, -.012), (.080, .030, .066), rot('x', 14))
    def tete(P):
        d = ell(P, (0, .02, .11), (.150, .160, .150)); d = smin(d, smin(ell(P, (-.085, -.08, .0), (.085, .11, .10)), ell(P, (.085, -.08, .0), (.085, .11, .10)), .04), .06); d = smin(d, boudin(P, [(0, -.08, .06), (0, -.20, .025), (0, -.305, -.005)], [.095, .078, .064]), .05); d = smin(d, ell(P, *GRO), .014); d = smin(d, ell(P, (0, -.14, -.085), (.062, .080, .045)), .03)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, .028, -.372, -.012, (.013, .036, .021)); d = d + .0035 * np.exp(-((P[:, 1] + .20) / .06) ** 2) * np.sin(P[:, 1] * 150) * lisse(.0, .06, P[:, 2]) 
        return smax(d, -boudin(P, [(-.060, -.215, -.060), (0, -.268, -.062), (.060, -.215, -.060)], [.007, .008, .007]), .008)
    def col(v): c = base(v, TE); c = joues(c, v, (.12, -.13, .01), .075, '#D9705F', .7); c = teinte_groin(c, v, GRO, .028, -.372, -.012, '#D4766C', (.012, .036, .020)); return {'c_peau': blend(blend(c, iD(v), '#CF7C74'), iG(v), '#CF7C74')}
    piece('tete', tete, (-.40, -.42, -.24), (.40, .24, .32), .0042, pm, col, 60000, R0, t)
    X0, Y0, Z0 = .072, -.150, .135; yeux([dict(c=(k * X0, Y0, Z0), r=.060, pup=.30, bas=.55, paup='#D9938A', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .075, -.17, .23)
    def pp(nom, pts, rs, m=blanc, **k): return tube(nom, pts, rs, m, .0032, R=R0, t=t, **k)
    # des loupes en guise de lunettes
    lier('tete'); bb = dict(R=R0, t=t); a_ = np.linspace(0, 2 * np.pi, 25)
    for k in (-1, 1): c = V(k * .078, -.247, .142); piece(f'monture{k}', lambda P: np.hypot(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .072, P[:, 1] - c[1] - .25 * np.maximum((P[:, 0] - c[0]) * k, 0)) - .0085, c - .10, c + .10, .003, ecaille, None, 9000, **bb); pp(f'branche{k}', [(k * .150, -.228, .150), (k * .165, -.10, .145), (k * .145, .02, .15)], [.007, .006, .006], ecaille)
    pp('pont', [(-.012, -.247, .152), (0, -.254, .160), (.012, -.247, .152)], [.007, .007, .007], ecaille)
    for s in (-1, 1):
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .018, -.186, .206), (s * .075, -.196, .216), (s * .138, -.160, .200), (s * .166, -.125, .165)], [.018, .030, .022, .006], f2=lambda P, d: d - .004 * np.sin(P[:, 0] * 160 + P[:, 2] * 90)); lier('tete'); pp(f'tempe{s}', [(s * .145, .02, .17), (s * .168, .0, .11), (s * .150, -.02, .05)], [.032, .030, .014], f2=lambda P, d: d - .004 * np.sin(P[:, 2] * 150 + P[:, 1] * 90))
    os_neuf('barbe', 'tete', V(0, -.17, -.11) + t); lier('barbe')
    BR = [((x, -.150 - .035 * (1 - abs(x) / .09), -.085), (x * 1.15, -.180 + abs(x) * .5, -.105 - l * .45), (x * .75 + .012, -.160 + abs(x) * .4, -.105 - l)) for x, l in ((0, .125), (-.045, .090), (.045, .095), (-.082, .050), (.082, .055), (-.022, .118), (.024, .112))] + [((x, -.10, -.09), (x, -.115, -.12), (x * .8, -.12, -.17)) for x in (-.055, -.018, .020, .058)]
    def barbe(P):
        d = ell(P, (0, -.142, -.100), (.092, .096, .060))
        for b in BR: d = smin(d, boudin(P, b, [.034, .032, .004]), .012)
        return d - .003 * np.sin(P[:, 0] * 260 + P[:, 2] * 60)
    piece('barbe', barbe, (-.15, -.29, -.27), (.15, -.01, .0), .0032, blanc, None, 22000, **bb)
    # le béret : une crêpe qui coule sur l'oreille
    B_ = rot('y', 16) @ rot('x', 8); bc = V(.02, .02, .245); lier('tete')
    def beret(P): q = (P - bc) @ B_; r = np.hypot(q[:, 0], q[:, 1]); q = q + np.stack([0 * r, 0 * r, .9 * np.maximum(r - .12, 0) ** 1.5], 1).astype(F); return (smin(ell(q, (.02, 0, .035), (.235, .215, .055)), ell(q, (0, 0, -.005), (.155, .155, .035)), .03) + .003 * np.sin(np.arctan2(q[:, 0], q[:, 1]) * 9 + r * 20) * lisse(.05, .18, r)) * .8
    piece('beret', beret, (-.32, -.30, .08), (.36, .34, .42), .0048, feutre, None, 24000, **bb); a = bc + B_ @ V(.02, 0, .085); pp('queue', [a, a + V(.005, 0, .022), a + V(.016, 0, .040)], [.010, .008, .007], feutre)

def punk():
    """Un V : tout en épaules, deux allumettes pour jambes, et la crête par-dessus."""
    TE = '#EFA9A6'; ROSE = '#FF2F92'; t = V(0, -.07, 1.13); A3 = ((.31, .01, 1.02), (.47, .04, .76), (.56, -.03, .50)); J3 = ((.075, 0, .56), (.095, -.02, .34), (.105, .01, .13)); corps(*A3, *J3, .58, .70, (0, -.02, 1.07)); TR = fondu('bassin', 'buste', .56, .82); lier(TR)
    pm = peau_mat('u'); cuir = pate('cuir', '#1D1B20', rug=.34, coat=.35); mail = pate('t-shirt', '#E9E4D6'); tart = pate('tartan', '#A81E2C', raies=('#2A1A22', .030), rug=.75); clou = uni('clou', '#D5D8DD', .18, 1.); toile = pate('toile', '#1F1E22'); gom = pate('gomme-b', '#F2EEE3'); crete = pate('crete', ROSE, rug=.5); corne = CORNE; or_ = uni('or-u', '#E7B64C', .2, 1.)
    def T(P): d = boudin(P, [(0, 0, .60), (0, .0, .76), (0, .01, .90)], [.112, .135, .175]); d = smin(d, boudin(P, [(-.25, .01, 1.0), (0, .03, 1.02), (.25, .01, 1.0)], [.130, .150, .130]), .12); return smin(d, ell(P, (0, -.05, .93), (.22, .14, .13)), .06)
    lo, hi = (-.46, -.30, .45), (.46, .30, 1.24); piece('tshirt', lambda P: smax(T(P), np.abs(P[:, 0]) - .15, .02), lo, hi, .006, mail, None, 24000)
    ouv = lambda P: .030 + .16 * np.clip(P[:, 2] - .64, 0, 1) * 1.4       # l'ouverture du blouson
    def ep(v): w = lisse(.17, .37, np.abs(v[:, 0])) * lisse(.80, .95, v[:, 2]) * .85; b = TR(v); return {'bassin': b['bassin'] * (1 - w), 'buste': b['buste'] * (1 - w), 'bras.R': w * (v[:, 0] < 0), 'bras.L': w * (v[:, 0] > 0)}
    lier(ep); bl = lambda P: smax(smax(T(P) - .016, .625 - P[:, 2] + .012 * np.sin(P[:, 0] * 22), .01), -np.maximum(np.abs(P[:, 0]) - ouv(P), P[:, 1] + .03), .012); piece('blouson', bl, lo, hi, .0055, cuir, None, 36000)
    lier(TR)
    for s in (-1, 1): piece(f'revers{s}', lambda P: smax(T(P) - .032, np.maximum(np.abs(s * P[:, 0] - ouv(P) - .035 * lisse(.70, .98, P[:, 2])) - .010 - .035 * lisse(.72, .98, P[:, 2]), np.maximum(np.maximum(P[:, 1] + .02, .72 - P[:, 2]), P[:, 2] - 1.03)), .008), lo, hi, .005, cuir, None, 9000)
    # les clous
    lier(ep)
    for s in (-1, 1):
        for i, (x, y) in enumerate(((.20, -.02), (.27, .03), (.27, -.06), (.34, -.01), (.21, .07))): p, n = sur(lambda P: T(P) - .016, (s * x, y, 1.5), (0, 0, -1)); n = unit(n + V(s * .3, 0, .4)); tube(f'pic{s}{i}', [p - V(*n) * .006, p + V(*n) * .030, p + V(*n) * .062], [.019, .011, .002], clou, .0028)
    lier('bassin'); piece('culotte', lambda P: ell(P, (0, 0, .575), (.122, .112, .085)), (-.2, -.2, .4), (.2, .2, .75), .0055, tart, lambda v: {'q': np.stack([np.arctan2(v[:, 0], -v[:, 1]) * .75 / 6.2832, 0 * v[:, 0], 0 * v[:, 0]], 1)}, 9000); cei = lambda P: smax(np.abs(np.hypot(P[:, 0] / 1.06, P[:, 1]) - .124) - .010, np.abs(P[:, 2] - .615 + .1 * P[:, 0]) - .020, .006); piece('ceinture', cei, (-.2, -.2, .5), (.2, .2, .7), .004, toile, None, 9000)
    for i in range(9): a = -1.3 + i * .325; c = V(np.sin(a) * .134 * 1.06, -np.cos(a) * .134, .615 - .1 * np.sin(a) * .14); piece(f'cl{i}', lambda P: boule(P, c, .012), c - .02, c + .02, .003, clou, None, 900)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .05)); tube('jambe' + n, J, [.074, .058, .052], tart, col=lambda v: {'q': np.stack([np.arctan2(v[:, 0] - np.interp(v[:, 2], (.13, .34, .56), (J[2][0], J[1][0], J[0][0])), -v[:, 1] - .01) * .42 / 6.2832, 0 * v[:, 0], 0 * v[:, 0]], 1)}, f2=lambda P, d: d - plis(P, J, .40, .08, .005, .04)); lier('pied.' + n); basket('bas' + n, (k * .105, .035, 0), (k * .30, -1, 0), toile, gom, gom, .24, .066)
        u = bras(n, k, A3, [.112, .088, .072], cuir, None, .06, .008); q, vv, dd, E = prise(A3[2], A3[1], k); lier('avant_bras.' + n); b = np.array(A3[2]) * (k, 1, 1); EE = repere(u, (0, 0, 1)); m_ = b + u * .015; tube('bracelet' + n, [m_ - u * .03, m_ + u * .03], [.060, .056], toile, f2=lambda P, d: smax(d, np.abs((P - m_) @ V(*u)) - .022, .006))
        for i in range(7): a = i * .898; d_ = EE[:, 0] * np.cos(a) + EE[:, 1] * np.sin(a); p = m_ + d_ * .054; tube(f'pb{n}{i}', [p, p + d_ * .020, p + d_ * .034], [.011, .006, .0015], clou, .0025)
        lier('main.' + n); main('main' + n, q + u * .045, vv, dd, (None, pm), (TE, corne), .75 if k > 0 else .4, .05 if k > 0 else .8, 1.45)
    lier(fondu('buste', 'tete', 1.04, 1.18)); tube('cou', [(0, .02, 1.0), (0, -.02, 1.10), (0, -.05, 1.20)], [.105, .092, .092], pm, col=lambda v: {'c_peau': base(v, TE)})
    # la tête : une mâchoire de boxeur, un petit crâne
    lier(oreilles_os((.120, .04, .17), t, .05)); oD, iD = oreille((.115, .04, .17), (.80, .10, .55), (.2, -1, .1), .20, .066, .20, 1.6, .75, .018); oG, iG = oreille((-.115, .04, .17), (-.80, .10, .55), (-.2, -1, .1), .20, .066, .20, 1.6, .75, .018); GRO = ((0, -.262, .075), (.092, .032, .064), rot('x', -4)); BC = [(-.085, -.180, -.040), (-.02, -.222, -.050), (.05, -.208, -.040), (.105, -.150, -.010)]
    def tete(P):
        d = ell(P, (0, .02, .155), (.135, .150, .130)); d = smin(d, smax(ell(P, (0, -.055, -.010), (.185, .165, .115)), -.095 - P[:, 2], .04), .07); d = smin(d, boudin(P, [(0, -.10, .080), (0, -.225, .075)], [.090, .076]), .04); d = smin(d, ell(P, *GRO), .014); d = smin(d, ell(P, (0, -.165, -.075), (.095, .058, .042)), .025)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, .033, -.300, .078, (.016, .036, .020)); d = smax(d, -np.maximum(np.abs(P[:, 2] - .35 + .0 * P[:, 0]) - .012, .22 - P[:, 0]), .004)
        return smax(d, -boudin(P, BC, [.005, .011, .011, .005]), .008)
    def col(v): c = base(v, TE); c = joues(c, v, (.14, -.12, .03), .08, '#DD6A72', .55); c = teinte_groin(c, v, GRO, .033, -.300, .078, '#D8666C', (.015, .036, .019)); c = blend(c, lisse(.009, .0, boudin(v, BC, [.005, .011, .011, .005])), '#7A262C'); k = lisse(.030, .010, ell(v, (0, .05, .20), (.128, .150, .115))) * lisse(-.10, -.05, v[:, 1]) * .28; c = blend(c, k, '#6B4A4E'); return {'c_peau': blend(blend(c, iD(v), '#D66C74'), iG(v), '#D66C74')}
    piece('tete', tete, (-.36, -.33, -.13), (.36, .24, .40), .0042, pm, col, 60000, R0, t)
    yeux([dict(c=(k * .060, -.120, .180), r=.052 + .002 * k, pup=.36, bas=.50, paup='#8E4A86', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .065, -.15, .245); lier('tete'); bb = dict(R=R0, t=t)
    def pp(nom, pts, rs, m, **k): return tube(nom, pts, rs, m, .003, R=R0, t=t, **k)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .018, -.170, .232), (s * .062, -.168, .252), (s * .118, -.120, .250)], [.010, .014, .006], pate('sourcil-u', '#5A2A3C'))
    def anneau(nom, c, n, r, e): n = V(*unit(n)); piece(nom, lambda P: (lambda q: (lambda a: np.hypot(np.linalg.norm(q - a[:, None] * n, axis=1) - r, a) - e)(q @ n))(P - c), c - r - .015, c + r + .015, .0025, or_, None, 5000, **bb)
    lier('tete'); anneau('anneau-groin', V(0, -.288, .030), (0, 1, 0), .024, .0055)
    # les anneaux d'oreille : ils percent le bord bas, donc leur plan est en travers de l'oreille
    lier('oreille.L'); u = unit((.80, .10, .55)); w = unit(np.array((.2, -1, .1)) - u * (np.array((.2, -1, .1)) @ u)); e = np.cross(u, w); e = e * -np.sign(e[2])
    for i, (a, rr) in enumerate(((.085, .021), (.128, .026))): p, _ = sur(tete, np.array((.115, .04, .17)) + u * a + e * .12, -e, 120); anneau(f'anneau{i}', p + V(*e) * rr * .45, u, rr, .005)
    lier('tete'); pp('curedent', [(.045, -.215, -.040), (.075, -.29, -.028), (.095, -.335, -.018)], [.004, .004, .002], pate('bois-u', '#D9B27A'))
    # la crête : sept lames qui s'ouvrent en éventail
    os_neuf('crete', 'tete', V(0, .03, .27) + t); lier(lambda v: (lambda w: {'crete': w, 'tete': 1 - w})(lisse(.27, .36, np.linalg.norm(v - V(*t) - V(0, .03, .0), axis=1))))
    def cr(P):
        d = np.full(len(P), 9., F)
        for i, a in enumerate(np.radians((-38, -20, -2, 16, 36, 58, 82))): u = V(*unit((.12 * (-1) ** i, np.sin(a), np.cos(a)))); L = (.20, .29, .35, .36, .32, .26, .18)[i]; o = V(0, .02, .15) + u * .10; m = o + u * (.03 + L * .5); d = smin(d, boudin(P, [o, m, o + u * (.05 + L)], [.052, .042, .004], 6, ((1, 0, 0), .72)), .016)
        return d
    piece('crete', cr, (-.17, -.28, .08), (.17, .50, .72), .0045, crete, None, 36000, **bb)

# ce que le contrôle vérifie : telle pièce doit être bien assise sur telle autre, tout autour
ASSISES = dict(cuisinier=[('bandeau', 'tete'), ('nuage', 'bandeau'), ('foulard', 'veste')], pepe=[('beret', 'tete')], punk=[('crete', 'tete'), ('ceinture', 'culotte')])
PERSOS.update(cuisinier=cuisinier, pepe=pepe, punk=punk)
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
