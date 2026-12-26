"""Troisième lot : l'enfant (une ampoule), la citoyenne aux longs cheveux (une vague), le notable (une poire en redingote).
python lot3.py nom sortie.blend     (FIN=1.6 pour un essai rapide)"""
from lot2 import *
def pp_(t): return lambda nom, pts, rs, m, h=.003, **k: tube(nom, pts, rs, m, h, R=R0, t=t, **k)

def enfant():
    """Une ampoule : une tête énorme sur un t-shirt trop grand, et une hélice qui rêve de décoller."""
    TE = '#F6B5A8'; t = V(0, -.01, .46); A3 = ((.105, .0, .385), (.20, .01, .30), (.275, -.04, .215)); J3 = ((.062, 0, .21), (.068, -.012, .14), (.070, 0, .075)); corps(*A3, *J3, .21, .28, (0, 0, .43)); lier(fondu('bassin', 'buste', .18, .34))
    pm = peau_mat('e'); rayures = pate('t-shirt-e', '#F6EFE0', raies=('#D2553A', .058)); short = pate('short-e', '#3D4A63'); toile = pate('toile-e', '#2C6E8F'); gom = pate('gomme-e', '#F5F1E6'); sac = pate('sac', '#D98A2B'); cuir = pate('sangle', '#7A4A26'); casq = pate('casquette', attr='c_peau', rug=.6); jaune = uni('helice', '#F4C534', .3, 0, .7); rouge = uni('helice-r', '#D9362F', .3, 0, .7)
    def q_z(v): return {'q': np.stack([v[:, 2], 0 * v[:, 0], 0 * v[:, 0]], 1)}
    def T(P):
        th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; r = np.interp(z, (.15, .24, .34, .40, .45), (.176, .156, .132, .112, .070)); r = r + .010 * lisse(.28, .16, z) * np.sin(th * 7); return smax((np.hypot(P[:, 0] / 1.06, P[:, 1]) - r) * .85, np.maximum(.158 + .006 * np.sin(th * 7 + 1) - z, z - .45), .016)
    lo, hi = (-.24, -.24, .12), (.24, .24, .48); piece('tshirt', T, lo, hi, .0045, rayures, q_z, 26000); lier('bassin'); piece('short', lambda P: ell(P, (0, 0, .195), (.128, .120, .062)), (-.2, -.2, .1), (.2, .2, .3), .0045, short, None, 6000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .03)); tube('jambe' + n, J, [.052, .044, .040], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); tube('shortj' + n, [J[0], (J[1][0], J[1][1], .150)], [.068, .070], short, .004); lier('pied.' + n); basket('bas' + n, (k * .072, .03, 0), (k * .35, -1, 0), toile, gom, gom, .19, .056, .62); tube('chaus' + n, [(k * .070, .005, .098), (k * .070, .002, .118)], [.045, .047], gom, .0035)
        L = cote(A3, k); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .04)); tube('bras' + n, L, [.042, .036, .031], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); lier('bras.' + n); a, b = np.array(L[0]), np.array(L[1]); tube('manche' + n, [a, a + (b - a) * .80], [.066, .072], rayures, .0042, col=lambda v: {'q': np.stack([(v - V(*a)) @ V(*unit(b - a)), 0 * v[:, 0], 0 * v[:, 0]], 1)}, f2=lambda P, d: smax(d, (P - V(*a)) @ V(*unit(b - a)) - .112, .008))
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + unit(b - a) * .005, vv, dd, (None, pm), (TE, CORNE), .45, .4 if k < 0 else .25, .86, poing=OBJETS and k < 0)
    # le sac à dos
    lier('buste'); boite = lambda P, c, r, k: smax(smax(np.abs(P[:, 0] - c[0]) - r[0], np.abs(P[:, 1] - c[1]) - r[1], k), np.abs(P[:, 2] - c[2]) - r[2], k)
    piece('sac', lambda P: boite(P, (0, .185, .300), (.105, .062, .105), .05), (-.16, .08, .15), (.16, .30, .46), .0045, sac, None, 9000); piece('poche', lambda P: boite(P, (0, .245, .265), (.070, .026, .050), .03), (-.12, .18, .18), (.12, .30, .35), .004, cuir, None, 5000)
    for s in (-1, 1): L = [np.array(sur(T, (s * x, y, z), (0, 1, 0) if y < 0 else (0, -1, 0))[0]) for x, y, z in ((.082, -.6, .245), (.086, -.6, .33), (.078, -.6, .395))]; tube(f'sangle{s}', [(s * .095, .150, .228), (s * .160, .060, .226), (s * .148, -.075, .222), *L, (s * .070, .0, .437), (s * .070, .10, .405), (s * .070, .15, .38)], [.013] * 9, cuir, .0035)
    # la sucette, dans la main droite
    if OBJETS:
        q, _, _, E = prise(A3[2], A3[1], -1); g = lambda x, y, z: V(*q) + E @ V(x, y, z); lier('main.R'); a, b = g(-.07, -.041, .069), g(.15, -.041, .069); tube('baton', [a, b], [.0065, .0065], gom, .0025); c = b + E[:, 0] * .070; suc = pate('sucette', attr='c_peau', rug=.18, coat=1.)
        def spirale(v): u = (v - c) @ E; r = np.hypot(u[:, 0], u[:, 1]); a = np.arctan2(u[:, 1], u[:, 0]); return {'c_peau': blend(np.tile(np.asarray(lin('#FFF4EC'), F), (len(v), 1)), lisse(-.15, .15, np.sin(a * 2 + r * 95)), '#E8315B')}
        piece('sucette', lambda P: (lambda u: smax(np.hypot(u[:, 0], u[:, 1]) - .082, np.abs(u[:, 2]) - .017, .022))((P - c) @ E), c - .11, c + .11, .0028, suc, spirale, 20000)
    # la tête
    lier(oreilles_os((.21, .03, .14), t, .05)); oD, iD = oreille((.21, .03, .15), (.90, .0, -.30), (.1, -1, .1), .185, .080, .5, 1.6, .5, .020); oG, iG = oreille((-.21, .03, .15), (-.90, .0, -.20), (-.1, -1, .1), .185, .080, .5, 1.6, .5, .020); GRO = ((0, -.268, .108), (.062, .024, .047), rot('x', -10)); BO = ((.012, -.195, .022), (.052, .070, .024), rot('y', -6)); CR = lambda P: ell(P, (0, .02, .17), (.235, .215, .200))
    def tete(P):
        d = CR(P); d = smin(d, smin(ell(P, (-.125, -.085, .065), (.120, .115, .095)), ell(P, (.125, -.085, .065), (.120, .115, .095)), .04), .06); d = smin(d, boudin(P, [(0, -.17, .100), (0, -.248, .106)], [.060, .050]), .035); d = smin(d, ell(P, *GRO), .012); d = smin(smin(d, oD(P), .022), oG(P), .022); d = narines(P, d, .021, -.292, .110, (.010, .028, .015), .006); return smax(d, -ell(P, *BO), .012)
    def col(v): c = base(v, TE); c = joues(c, v, (.155, -.165, .070), .075, '#EC6A66', .85); c = teinte_groin(c, v, GRO, .021, -.292, .110, '#E87C78', (.009, .028, .014)); c = blend(c, lisse(.004, -.003, ell(v, *BO)), '#7A1F2A'); return {'c_peau': blend(blend(c, iD(v), '#E0787A'), iG(v), '#E0787A')}
    piece('tete', tete, (-.44, -.32, -.06), (.44, .27, .40), .0042, pm, col, 60000, R0, t); pp = pp_(t); lier('tete'); bb = dict(R=R0, t=t)
    pp('langue', [(.020, -.175, .008), (.032, -.222, .004), (.044, -.250, -.018)], [.020, .021, .014], pate('langue-e', '#E2616C', rug=.35)); piece('dent', lambda P: boite(P, (-.012, -.200, .040), (.013, .009, .013), .008), V(-.05, -.23, .01), V(.03, -.17, .07), .002, uni('dent-e', '#FFF9EC', .3), None, 1500, **bb)
    yeux([dict(c=(k * .088, -.150, .195), r=.074, pup=.50, paup='#EFA095', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .09, -.18, .28); poil = pate('poil-e', '#8A4B22', rug=.7)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .050, -.180, .272), (s * .092, -.178, .284), (s * .138, -.148, .272)], [.006, .010, .005], poil)
    # des taches de rousseur et un pansement
    lier('tete'); p, n = sur(tete, (-.165, -.6, .085), (0, 1, 0)); E_ = repere((.8, 0, .5), n); piece('pansement', lambda P: (lambda u: smax(np.maximum(np.abs(u[:, 2]) - .034, np.abs(u[:, 0]) - .011), np.abs(tete(P) - .001) - .003, .004))((P - p) @ E_), p - .05, p + .05, .0025, pate('pansement', '#E9C79A'), None, 3000, **bb)
    # la casquette à hélice : la même courbe que le crâne, à peine plus grande
    def coupe(P): return .262 - .17 * P[:, 1] - P[:, 2]
    PAN = ('#D9362F', '#F4C534', '#2F6FA8', '#3E9A5A')
    def pan(v): i = np.floor((np.arctan2(v[:, 0], v[:, 1] - .02) + np.pi) / (np.pi / 4)).astype(int) % 4; return {'c_peau': np.array([lin(c) for c in PAN], F)[i]}
    piece('casquette', lambda P: smax(CR(P) - .016, coupe(P), .010), (-.28, -.25, .18), (.28, .28, .42), .0036, casq, pan, 40000, **bb); piece('visiere-e', lambda P: smax(ell(P, (0, .235, .238), (.150, .130, .016), rot('x', -14)), .10 - P[:, 1], .01), (-.2, .05, .15), (.2, .42, .32), .0036, casq, lambda v: {'c_peau': base(v, PAN[0])}, 7000, **bb)
    for i, (x, l) in enumerate(((-.05, .05), (.0, .065), (.045, .05))): pp(f'meche{i}', [(x, -.165, .285), (x * 1.2 + .010, -.205, .280), (x * 1.3 + .030, -.216, .280 - l * .6)], [.020, .017, .004], poil)
    top = V(0, .02, .383); pp('axe', [top - V(0, 0, .02), top + V(0, 0, .045)], [.007, .006], gom); piece('bille-e', lambda P: boule(P, top + V(0, 0, .052), .013), top - .03, top + .08, .003, rouge, None, 1500, **bb); os_neuf('helice', 'tete', top + V(0, 0, .035) + t); lier('helice')
    for s in (-1, 1): piece(f'pale{s}', lambda P: ell(P, top + V(s * .068, 0, .036), (.070, .024, .005), rot('x', s * 22)), top - .16, top + .16, .003, jaune if s > 0 else rouge, None, 3000, **bb)

def chevelue():
    """Une vague : un petit corps vif, emporté par une chevelure deux fois plus grosse que lui."""
    TE = '#F4AFA3'; t = V(0, -.03, 1.00); A3 = ((.105, .0, .87), (.21, .03, .71), (.27, -.05, .56)); J3 = ((.078, .0, .50), (.100, -.02, .30), (.120, .01, .13)); corps(*A3, *J3, .52, .64, (0, -.01, .96)); TR = fondu('bassin', 'buste', .54, .72)
    pm = peau_mat('l'); haut = pate('blouse-l', '#FBF0DC'); gil = pate('gilet-l', '#E0A126', rug=.8); jean = pate('patte-elephant', '#2E6E8E', rug=.75); bois = pate('plateforme', '#D7AE74'); chev = pate('cheveux', '#C4501B', rug=.5, coat=.10); blanc = pate('petale', '#FBF7EC'); coeur = pate('coeur', '#F2B632'); ceint = pate('ceinture-l', '#7A3E22', rug=.4); cuir = pate('sabot-l', '#8E3B2A', rug=.35); or_ = uni('or-l', '#E9BC52', .2, 1.)
    # le buste, une taille, des hanches
    lier(TR); T = lambda P: smin(ell(P, (0, .0, .82), (.125, .100, .125)), boudin(P, [(0, .005, .56), (0, .0, .68), (0, .0, .80)], [.120, .092, .105]), .06)
    lo, hi = (-.24, -.24, .40), (.24, .24, 1.0); piece('blouse', lambda P: smax(T(P), .575 - P[:, 2], .01), lo, hi, .0045, haut, None, 18000)
    gi = lambda P: smax(smax(T(P) - .014, -np.maximum(np.abs(P[:, 0]) - .030 - .12 * np.clip(.86 - P[:, 2], 0, 1), P[:, 1]), .012), np.maximum(.645 + .10 * P[:, 1] - P[:, 2], P[:, 2] - .905), .010); piece('gilet', gi, lo, hi, .0042, gil, None, 18000)
    # le pantalon d'un seul tenant : hanches, cuisses, puis deux pattes qui s'évasent
    def pant(P):
        d = ell(P, (0, .02, .515), (.168, .150, .095))
        for k in (-1, 1): d = smin(d, boudin(P, [(k * .080, .01, .50), (k * .100, -.012, .33), (k * .114, .005, .20), (k * .126, .0, .07)], [.098, .068, .080, .116]) + .007 * lisse(.32, .10, P[:, 2]) * np.sin(np.arctan2(P[:, 0] - k * .125, P[:, 1]) * 7), .028)
        return smax(smax(d, .052 + .012 * np.sin(P[:, 0] * 45) - P[:, 2], .008), P[:, 2] - .585, .01)
    def pw(v): c = lisse(.545, .345, v[:, 2]); g = lisse(.375, .225, v[:, 2]); r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * (1 - g) * r, 'tibia.R': c * g * r, 'cuisse.L': c * (1 - g) * (1 - r), 'tibia.L': c * g * (1 - r)}
    lier(pw); piece('pantalon', pant, (-.34, -.24, .02), (.34, .24, .64), .0048, jean, None, 36000); lier('bassin')
    piece('ceinture', lambda P: smax(np.abs(np.minimum(pant(P + V(0, 0, .02)), T(P)) - .010) - .009, np.abs(P[:, 2] - .572) - .020, .006), lo, hi, .0042, ceint, None, 9000); p, n = sur(T, (0, -.6, .572), (0, 1, 0)); c = p + n * .022; piece('boucle', lambda P: np.hypot(np.hypot(P[:, 0], P[:, 2] - c[2]) - .026, P[:, 1] - c[1]) - .008, c - .05, c + .05, .003, or_, None, 3000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); av = (k * .25, -1, 0); E = repere(av, (0, 0, 1)); p0 = V(k * .124, .045, 0); sabot('sab' + n, (k * .124, .045, .060), av, cuir, .23, .078, .080)
        piece('semelle' + n, lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 2] - np.clip(q[:, 2], .0, .16)) - .076, np.abs(q[:, 1] - .034) - .034, .010))((P - p0) @ E), p0 - V(.24, .30, .02), p0 + V(.24, .14, .12), .0045, bois, None, 7000)
        L = cote(A3, k); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); b = np.array(L[2]); u = unit(b - np.array(L[1])); tube('manche' + n, L, [.056, .046, .098], haut, .0045, f2=lambda P, d: smax(d - .005 * np.sin(np.arctan2((P - V(*b)) @ repere(u, (0, 0, 1))[:, 0], (P - V(*b)) @ repere(u, (0, 0, 1))[:, 1]) * 7) * lisse(-.10, .0, (P - V(*b)) @ V(*u)), (P - V(*b)) @ V(*u) + .004, .008)); tube('avbras' + n, [np.array(L[1]) + u * .06, b], [.034, .031], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .008, vv, dd, (None, pm), (TE, '#8E2F5A'), .5, .35, 1.08)
    lier(fondu('buste', 'tete', .90, 1.00)); tube('cou', [(0, .0, .88), (0, -.02, 1.04)], [.054, .058], pm, col=lambda v: {'c_peau': base(v, TE)})
    # la tête : un cœur, le groin retroussé, une bouche en coin
    lier(oreilles_os((.150, .0, .17), t, .05)); oD, iD = oreille((.145, .0, .175), (.92, -.05, .38), (.1, -1, .1), .165, .066, .35, 1.6, .55, .018); oG, iG = oreille((-.145, .0, .175), (-.92, -.05, .38), (-.1, -1, .1), .165, .066, .35, 1.6, .55, .018); GRO = ((0, -.238, .118), (.058, .024, .044), rot('x', -20)); BC = []
    CR = lambda P: ell(P, (0, .01, .160), (.172, .162, .168))
    def tete(P):
        d = CR(P); d = smin(d, smin(ell(P, (-.082, -.075, .068), (.090, .092, .075)), ell(P, (.082, -.075, .068), (.090, .092, .075)), .04), .05); d = smin(d, ell(P, (0, -.095, .000), (.062, .078, .048)), .05); d = smin(d, boudin(P, [(0, -.12, .105), (0, -.215, .114)], [.060, .046]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, .020, -.263, .124, (.0095, .028, .014), .006); return smax(d, -boudin(P, BC, [.004, .008, .009, .006, .003]), .006) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in ((-.040, .018), (-.008, .006), (.030, .008), (.060, .026), (.080, .048))]
    def col(v): c = base(v, TE); c = joues(c, v, (.115, -.140, .070), .060, '#EC6765', .8); c = teinte_groin(c, v, GRO, .020, -.263, .124, '#E6807A', (.0085, .028, .013)); c = blend(c, lisse(.006, .001, boudin(v, BC, [.004, .008, .009, .006, .003])), '#B8324A'); return {'c_peau': blend(blend(c, iD(v), '#DE7678'), iG(v), '#DE7678')}
    piece('tete', tete, (-.36, -.32, -.08), (.36, .20, .36), .0040, pm, col, 55000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .068, -.130, .192), r=.062, pup=.50, paup='#8E78C8', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .07, -.15, .27); noir = uni('cil-l', '#1A1416', .4)
    for s_ in (-1, 1):
        lier('sourc.' + 'RL'[s_ > 0]); pp(f'sour{s_}', [(s_ * .032, -.135, .258), (s_ * .074, -.120, .270), (s_ * .116, -.088, .256)], [.009, .014, .005], pate('sourcil-l', '#8A3812')); lier('paup.' + 'RL'[s_ > 0]); cx = V(s_ * .068, -.130, .192 - .14 * .062 + .003)
        for i, (a, l) in enumerate(((.45, .026), (.80, .034), (1.15, .040))): d_ = V(s_ * np.sin(a), -np.cos(a), 0); p0 = cx + d_ * .067; pp(f'cil{s_}{i}', [p0, p0 + d_ * l * .55 + V(0, 0, .004), p0 + d_ * l * .9 + V(0, 0, .020)], [.006, .0055, .002], noir, .0025)
    # la chevelure : une calotte de mèches depuis la raie, puis la vague, tordue comme une corde
    RA = .045
    def calotte(P):
        q = P - t; d = ell(q, (0, .030, .172), (.196, .186, .184)); a = np.arctan2(q[:, 0] - RA, q[:, 2] - .10); m = q[:, 1] * 30 + 2.2 * np.abs(a); d = d - .010 * np.abs(np.sin(m)) ** .7 + .004 + .016 * np.exp(-((q[:, 0] - RA) / .012) ** 2) * (q[:, 2] > .2)
        front = -.060 - q[:, 1] + .75 * np.maximum(q[:, 2] - .285, 0) * -1.6; bas = np.interp(q[:, 1], (-.10, .0, .06, .20), (.24, .13, .02, .0)) - q[:, 2]; return smax(smax(d, front, .02), bas, .02)
    MV = [(.0, .07, 1.20), (.05, .20, 1.11), (.15, .31, .93), (.27, .37, .72), (.38, .37, .51), (.52, .35, .36), (.71, .31, .32), (.85, .29, .44), (.81, .28, .59), (.71, .28, .58)]; RV = [.12, .165, .20, .195, .175, .150, .115, .085, .055, .035]
    cp, cr = courbe(MV, RV, 8); tg = np.gradient(cp, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); e1 = np.zeros_like(cp); x = np.array((0, 1., 0))
    for i in range(len(cp)): x = x - tg[i] * (x @ tg[i]); x /= np.linalg.norm(x); e1[i] = x
    e2 = np.cross(tg, e1); S01 = np.linspace(0, 1, len(cp)); BR = []
    # sept grosses mèches enroulées, qui se séparent en pointes de longueurs différentes
    for i, (fin, gros) in enumerate(((1., .50), (.86, .40), (.95, .54), (.74, .40), (.90, .48), (.80, .44), (.98, .38))):
        n_ = int(len(cp) * fin); q = np.linspace(0, 1, n_); f = i * 6.2832 / 7 + S01[:n_] * 4.2; ec = .64 * cr[:n_] + .050 * lisse(.62, 1., q) * (1 + .5 * np.sin(i * 2.1)); BR.append((cp[:n_] + (np.cos(f)[:, None] * e1[:n_] * .85 + np.sin(f)[:, None] * e2[:n_]) * ec[:, None], np.maximum(np.maximum(cr[:n_] * gros, .034) * np.sqrt(np.clip((1 - q) / .22, 0, 1)), .006)))
    k_ = int(len(cp) * .72); BR.append((cp[:k_], cr[:k_] * .50 * np.sqrt(np.clip((1 - np.linspace(0, 1, k_)) / .3, .01, 1))))
    def tubes(P, p, r, k=2):
        d = np.full(len(P), 9., F); p, r = p[::k], r[::k]
        for i in range(len(p) - 1): d = np.minimum(d, os_(P, p[i], p[i + 1], r[i], r[i + 1]))
        return d
    def vague(P):
        d = np.full(len(P), 9., F)
        for p, r in BR: d = smin(d, tubes(P, p, r), .005)
        return d
    # six os à la suite dans la vague ; bouge.Acteur.chaine les fait tomber, traîner et buter contre le corps
    SN = np.array([.10, .22, .34, .46, .58, .70, .86]); XN = np.stack([np.interp(SN, S01, cp[:, k]) for k in range(3)], 1); PM = np.concatenate([p for p, _ in BR]); RM = np.concatenate([q for _, q in BR]); SM = np.concatenate([S01[:len(p)] for p, _ in BR])
    for i in range(6): os_neuf(f'chev{i + 1}', f'chev{i}' if i else 'tete', XN[i], XN[i + 1])
    def vw(v):
        s1 = np.empty(len(v))      # la place le long de sa propre mèche : la boucle ne tire pas sur le tronc qu'elle frôle
        for i in range(0, len(v), 4000): d = np.linalg.norm(v[i:i + 4000, None] - PM[None], axis=2) - RM; g = np.exp(-(d - d.min(1, keepdims=True)) / .012); s1[i:i + 4000] = (g * SM).sum(1) / g.sum(1)
        a = [np.ones(len(v))] + [lisse(q - .085, q + .085, s1) for q in SN[:6]] + [np.zeros(len(v))]; return {n: a[i] - a[i + 1] for i, n in enumerate(['tete'] + [f'chev{i + 1}' for i in range(6)])}
    lier('tete'); lier(vw); piece('chevelure', lambda P: smin(calotte(P), vague(P), .035), (-.30, -.26, .02), (1.16, .68, 1.42), .0060, chev, None, 120000); lier('tete')
    # deux grandes mèches qui encadrent le visage, une boucle rebelle
    for nom, pts, rs in (('mecheD', [(RA, -.030, .338), (-.045, -.098, .316), (-.128, -.098, .262), (-.184, -.072, .160), (-.182, -.088, .030), (-.212, -.125, -.070), (-.258, -.125, -.048)], [.026, .040, .044, .042, .036, .024, .005]), ('mecheG', [(RA, -.030, .338), (.108, -.082, .304), (.166, -.060, .232), (.194, -.020, .130), (.186, .020, .030)], [.026, .034, .038, .040, .026]), ('rebelle', [(.02, .02, .345), (-.01, -.02, .405), (-.055, -.045, .420), (-.080, -.050, .390)], [.018, .015, .010, .003])): pp(nom, pts, rs, chev, .0034, f2=lambda P, d, pts=pts: d - .0035 * np.sin(np.arctan2(P[:, 2] - .16, P[:, 0]) * 3 + P[:, 1] * 150))
    # une grosse marguerite au-dessus de l'oreille
    c = V(*t) + V(.182, -.105, .262); n_ = V(*unit((.62, -1, .30))); E = repere(n_, (0, .1, 1))
    def fl(P): u = (P - c) @ E; r = np.hypot(u[:, 0], u[:, 1]); f = np.arctan2(u[:, 1], u[:, 0]); return smax(r - .058 * (1. + .26 * np.cos(f * 8)), np.abs(u[:, 2] - r * .25) - .009, .007) * .7
    piece('fleur', fl, c - .10, c + .10, .003, blanc, None, 7000); piece('coeur', lambda P: ell(P, c + n_ * .010, (.024, .024, .020)), c - .06, c + .06, .003, coeur, None, 2500)

def notable():
    """Une poire en redingote : le ventre passe devant, les épaules suivent, les jambes partent des hanches."""
    TE = '#EBA294'; t = V(0, -.04, 1.10); A3 = ((.195, .015, .955), (.33, .045, .77), (.41, -.05, .59)); J3 = ((.115, .03, .46), (.135, -.03, .28), (.135, .025, .11)); corps(*A3, *J3, .50, .66, (0, .0, 1.06)); TR = fondu('bassin', 'buste', .50, .78); lier(TR)
    pm = peau_mat('n'); frac = pate('frac', '#2B2836', rug=.7); revers = pate('satin', '#17151C', rug=.25, coat=.4); gil = pate('gilet-n', '#6E2F6B', raies=('#8B4488', .036)); gris = pate('pantalon-n', '#77737C', rug=.75); blanc = pate('chemise-n', '#F6F2E8'); or_ = uni('or-n', '#E3B24A', .2, 1.); feutre = pate('chapeau', '#1B1920', rug=.35, coat=.35); ruban = pate('ruban-n', '#8E1F2B'); corne = uni('vernis-n', '#1B1718', .2, 0, .8); poil = pate('poil-n', '#C9C4BC', rug=.75)
    # le tronc : une poitrine, un dos cambré, un ventre qui tombe en avant
    def E_(P): d = smin(ell(P, (0, .015, .945), (.205, .150, .125)), ell(P, (0, .035, .74), (.215, .165, .20)), .10); return smin(d, ell(P, (0, -.115, .665), (.262, .235, .195), rot('x', -14)), .11)
    lo, hi = (-.46, -.46, .24), (.46, .42, 1.14); xs = lambda v: {'q': np.stack([v[:, 0] + .018, 0 * v[:, 0], 0 * v[:, 0]], 1)}
    piece('gilet', lambda P: smax(E_(P), .505 + .30 * np.maximum(P[:, 1] + .12, 0) + .22 * np.minimum(np.abs(np.abs(P[:, 0]) - .055), .06) - P[:, 2], .010), lo, hi, .0055, gil, xs, 30000)
    # le pantalon d'un seul tenant, large en haut, serré à la cheville
    def pant(P):
        d = smin(ell(P, (0, .035, .52), (.225, .180, .125)), ell(P, (0, -.07, .56), (.215, .185, .105)), .06)
        for k in (-1, 1): d = smin(d, boudin(P, [(k * .105, .02, .47), (k * .130, -.018, .33), (k * .138, -.012, .22), (k * .136, .022, .105)], [.142, .116, .088, .066]) + .006 * lisse(.24, .13, P[:, 2]) * np.sin(P[:, 2] * 150 + 8 * P[:, 0]), .035)
        return smax(d - .004 * np.exp(-((np.abs(P[:, 0]) - .125) / .008) ** 2) * (P[:, 1] < .02), P[:, 2] - .62, .01)
    def pw(v): c = lisse(.53, .32, v[:, 2]); g = lisse(.355, .205, v[:, 2]); r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * (1 - g) * r, 'tibia.R': c * g * r, 'cuisse.L': c * (1 - g) * (1 - r), 'tibia.L': c * g * (1 - r)}
    lier(pw); piece('pantalon', pant, (-.32, -.32, .04), (.32, .28, .68), .005, gris, None, 36000); lier(TR)
    piece('plastron', lambda P: smax(E_(P) - .006, np.maximum(np.abs(P[:, 0]) - .34 * np.clip(P[:, 2] - .80, 0, 1), P[:, 1]), .006), lo, hi, .0045, blanc, None, 7000)
    ou = lambda P: np.interp(P[:, 2], (.28, .50, .66, .82, .98, 1.05), (.235, .215, .175, .115, .045, .03)).astype(F)
    # la redingote : cintrée dans le dos, évasée sur les hanches, fendue derrière
    def jupe(P):
        th = np.arctan2(P[:, 0], -(P[:, 1] - .0)); z = P[:, 2]; r = np.interp(z, (.27, .40, .52, .64, .72), (.360, .335, .300, .262, .235)) + .014 * lisse(.62, .34, z) * np.sin(th * 8 + 1); e = np.hypot(P[:, 0], (P[:, 1] - .0) / np.where(P[:, 1] > 0, .86, 1.0)) - r
        return smax(np.abs(e) * .8 - .010, np.maximum(.285 + .035 * np.cos(th) - z, z - .70), .010)
    def fr(P):
        d = smin(smax(E_(P) - .022, .60 - P[:, 2], .02), jupe(P), .045); d = smax(d, -np.maximum(np.abs(P[:, 0]) - ou(P), P[:, 1] + .02), .014); return smax(d, -np.maximum(np.abs(P[:, 0]) - .012 - .05 * np.clip(.56 - P[:, 2], 0, 1), np.maximum(P[:, 2] - .56, .05 - P[:, 1])), .008)
    os_neuf('jupe', 'bassin', (0, .02, .62)); lier(lambda v: (lambda b, w: {'buste': b['buste'] * (1 - w), 'bassin': b['bassin'] * (1 - w), 'jupe': w})(TR(v), lisse(.60, .42, v[:, 2]))); piece('frac', fr, lo, hi, .0055, frac, None, 60000); lier(TR)
    for s in (-1, 1): piece(f'revers{s}', lambda P: smax(E_(P) - .036, np.maximum(np.abs(s * P[:, 0] - ou(P) - .032 * lisse(.70, .92, P[:, 2])) - .006 - .036 * lisse(.70, .92, P[:, 2]), np.maximum(np.maximum(P[:, 1] + .03, .70 - P[:, 2]), P[:, 2] - 1.02)), .008), lo, hi, .0045, revers, None, 9000)
    for s in (-1, 1): p, n = sur(fr, (s * .075, .8, .665), (0, -1, 0)); bouton(f'bd{s}', p, n, .018, or_)
    for i, z in enumerate((.60, .68, .76, .84)): p, n = sur(E_, (0, -.8, z), (0, 1, 0)); bouton(f'b{i}', p, n, .014, or_)
    L = [sur(E_, (x, -.8, z), (0, 1, 0)) for x, z in ((.0, .68), (.035, .645), (.080, .632), (.120, .655), (.140, .695))]; tube('chaine', [p + n * .005 for p, n in L], [.0065] * 5, or_, .0025, f2=lambda P, d: d + .0022 * np.sin(abscisse(P, [p for p, _ in L]) * 420))
    # le col, la lavallière, la médaille
    lier('buste'); piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0], P[:, 1] + .02) - .128) - .010, np.abs(P[:, 2] - 1.035 - .10 * P[:, 1]) - .045, .008), (-.2, -.2, .93), (.2, .2, 1.14), .0042, blanc, None, 9000); c0 = V(*sur(E_, (0, -.8, .955), (0, 1, 0))[0]) - V(0, .016, 0)
    for s in (-1, 1): piece(f'lav{s}', lambda P: ell(P, c0 + V(s * .046, 0, .004), (.052, .024, .034), rot('y', s * -16)), c0 - .12, c0 + .12, .0032, ruban, None, 4000)
    piece('lavn', lambda P: boule(P, c0 - V(0, .012, 0), .020), c0 - .05, c0 + .05, .003, ruban, None, 1500); p, n = sur(fr, (-.165, -.8, .885), (0, 1, 0)); E = repere((0, 0, 1), n); piece('barrette', lambda P: (lambda q: smax(np.maximum(np.abs(q[:, 0]) - .018, np.abs(q[:, 2]) - .024), np.abs(q[:, 1]) - .010, .004))((P - p) @ E), p - .05, p + .05, .0028, ruban, None, 1500); p, n = sur(fr, (-.170, -.8, .838), (0, 1, 0)); E = repere((0, 0, 1), n); c = p + n * .008; piece('medaille', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 2]) - .024 * (1 + .10 * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 8)), np.abs(q[:, 1]) - .007, .004))((P - c) @ E), c - .05, c + .05, .0025, or_, None, 3000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); av = (k * .55, -1, 0); sabot('sab' + n, (k * .138, .055, 0), av, corne, .23, .082, .078); E = repere(av, (0, 0, 1)); p0 = V(k * .138, .055, 0)
        piece('guetre' + n, lambda P: (lambda q: smax(smin(ell(q, (0, .062, .070), (.083, .056, .085)), ell(q, (0, .12, .040), (.076, .055, .074)), .03), .028 - q[:, 1] + .25 * np.maximum(q[:, 2] - .06, 0), .008))((P - p0) @ E), p0 - V(.20, .22, .0), p0 + V(.20, .15, .22), .0042, blanc, None, 6000)
        lier('buste') ; u = bras(n, k, A3, [.092, .072, .056], frac, blanc, .06, .006); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .025, vv, dd, (None, pm), (TE, CORNE), .35, .15 if k < 0 else .8, 1.15)
    # la tête : ronde et pleine, le front dégagé, des bajoues qui retombent sur un double menton
    lier(oreilles_os((.150, .03, .185), t, .04)); oD, iD = oreille((.146, .03, .185), (.95, .05, -.06), (.1, -1, .0), .155, .068, .4, 1.6, .5, .018); oG, iG = oreille((-.146, .03, .185), (-.95, .05, -.06), (-.1, -1, .0), .155, .068, .4, 1.6, .5, .018); GRO = ((0, -.245, .122), (.084, .031, .064), rot('x', -12)); BC = [(-.034, -.163, -.016), (0, -.172, -.022), (.034, -.163, -.016)]; NA = (.029, -.277, .127); BL = '#D65F58'
    def tete(P):
        d = smin(ell(P, (0, .012, .150), (.166, .152, .150)), ell(P, (0, .015, .250), (.156, .145, .135)), .05)
        for k in (-1, 1): d = smin(d, ell(P, (k * .098, -.050, .060), (.108, .108, .098)), .045)
        d = smin(d, ell(P, (0, -.075, -.012), (.110, .095, .062)), .035); d = smin(d, ell(P, (0, -.030, -.055), (.150, .125, .048)), .022); d = smin(d, boudin(P, [(0, -.09, .105), (0, -.215, .118)], [.086, .068]), .04); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .022), oG(P), .022); d = narines(P, d, *NA, (.013, .034, .020)); return smax(d, -boudin(P, BC, [.004, .007, .004]), .007)
    def col(v): c = base(v, TE); c = joues(c, v, (.140, -.135, .115), .055, BL, .7); c = teinte_groin(c, v, GRO, *NA, '#D3625C', (.012, .034, .019)); c = blend(c, lisse(.008, .0, boudin(v, BC, [.004, .007, .004])), '#8A2F2E'); return {'c_peau': blend(blend(c, iD(v), '#CF6A64'), iG(v), '#CF6A64')}
    piece('tete', tete, (-.36, -.34, -.14), (.36, .22, .42), .0042, pm, col, 60000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .063, -.112, .226), r=.058, pup=.40, bas=.66, paup='#DB8C80', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .066, -.15, .300)
    # tout le poil est blanc et peigné dans le sens de la longueur : sourcils en broussaille, favoris, moustache à pointes relevées
    def meches(pts, n, amp, tour=0.):
        """Des sillons qui courent le long du poil, comme un coup de peigne."""
        c, _ = courbe(pts, np.ones(len(pts)), 24); T_ = np.gradient(c, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = V(0, -1, .2) - T_ * (T_ @ V(0, -1, .2))[:, None]; N_ /= np.linalg.norm(N_, axis=1, keepdims=True); B_ = np.cross(T_, N_); a = cKDTree(c)
        def f(P, d): _, k = a.query(P); q = P - c[k]; return (d - amp * np.cos(n * np.arctan2((q * B_[k]).sum(1), (q * N_[k]).sum(1)) + tour * k / len(c))).astype(F)
        return f
    for s in (-1, 1):
        S_ = [(s * .020, -.158, .292), (s * .068, -.166, .307), (s * .118, -.130, .300), (s * .144, -.105, .280)]; F_ = [(s * .160, -.010, .170), (s * .180, -.032, .115), (s * .184, -.062, .050), (s * .140, -.112, .008)]; M_ = [(s * .004, -.226, .050), (s * .056, -.232, .030), (s * .114, -.200, .026), (s * .162, -.158, .050), (s * .196, -.142, .098), (s * .190, -.150, .136)]
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', S_, [.012, .019, .013, .004], poil, f2=meches(S_, 5, .0024, s * 1.5)); lier('tete')
        pp(f'favori{s}', F_, [.018, .036, .046, .022], poil, .0036, f2=meches(F_, 8, .0038, s * 2)); pp(f'mous{s}', M_, [.022, .036, .034, .024, .013, .004], poil, .0034, f2=meches(M_, 7, .0034, s * 2.5))
    # le monocle et sa chaînette
    lier('tete'); c = V(.063, -.172, .224); piece('monocle', lambda P: np.hypot(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .064, P[:, 1] - c[1] - .30 * np.maximum(P[:, 0] - c[0], 0)) - .0058, c - .09, c + .09, .0026, or_, None, 7000, **bb); lier(fondu('buste', 'tete', .97, 1.14)); T_ = lambda x, y, z: (x, y - .04, z + 1.10); p, n = sur(fr, (.125, -.8, .90), (0, 1, 0)); tube('chainette', [T_(.126, -.153, .212), T_(.200, -.180, .160), T_(.222, -.182, .06), T_(.205, -.185, -.05), p], [.0035] * 5, or_, .0022)
    # le haut-de-forme, plus haut que raison
    lier('tete'); K = rot('y', -6) @ rot('x', -5); kc = V(0, .018, .342); q_ = lambda P: (P - kc) @ K; lo, hi = (-.29, -.29, .24), (.31, .31, .82); rh = lambda z: .140 + .030 * lisse(.12, .38, z) - .006 * np.sin(np.clip(z / .38, 0, 1) * np.pi)
    piece('chapeau', lambda P: (lambda q: smax((np.hypot(q[:, 0], q[:, 1]) - rh(q[:, 2])) * .95, np.maximum(-q[:, 2] - .0, q[:, 2] - .38), .010))(q_(P)), lo, hi, .005, feutre, None, 20000, **bb); piece('bord', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - .218, np.abs(q[:, 2] - 1.4 * q[:, 0] ** 2 + .15 * q[:, 1] ** 2) - .008, .007) * .85)(q_(P)), lo, hi, .0045, feutre, None, 14000, **bb); piece('ruban', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - rh(q[:, 2]) - .004, np.abs(q[:, 2] - .050) - .030, .003))(q_(P)), lo, hi, .0045, ruban, None, 10000, **bb)

ASSISES = dict(enfant=[('casquette', 'tete')], chevelue=[('mecheG', 'tete')], notable=[('chapeau', 'tete'), ('bord', 'tete'), ])
PERSOS.update(enfant=enfant, chevelue=chevelue, notable=notable)
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
