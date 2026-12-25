"""Troisième lot : l'enfant (une ampoule), la citoyenne aux longs cheveux (une cloche), le notable (un œuf sur pattes).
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
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + unit(b - a) * .005, vv, dd, (None, pm), (TE, CORNE), .45, .85 if k < 0 else .25, .86)
    # le sac à dos
    lier('buste'); boite = lambda P, c, r, k: smax(smax(np.abs(P[:, 0] - c[0]) - r[0], np.abs(P[:, 1] - c[1]) - r[1], k), np.abs(P[:, 2] - c[2]) - r[2], k)
    piece('sac', lambda P: boite(P, (0, .185, .300), (.105, .062, .105), .05), (-.16, .08, .15), (.16, .30, .46), .0045, sac, None, 9000); piece('poche', lambda P: boite(P, (0, .245, .265), (.070, .026, .050), .03), (-.12, .18, .18), (.12, .30, .35), .004, cuir, None, 5000)
    for s in (-1, 1): L = [np.array(sur(T, (s * x, y, z), (0, 1, 0) if y < 0 else (0, -1, 0))[0]) for x, y, z in ((.082, -.6, .245), (.086, -.6, .33), (.078, -.6, .395))]; tube(f'sangle{s}', [(s * .095, .150, .228), (s * .160, .060, .226), (s * .148, -.075, .222), *L, (s * .070, .0, .437), (s * .070, .10, .405), (s * .070, .15, .38)], [.013] * 9, cuir, .0035)
    # la sucette, dans la main droite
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
    """Une cloche : la chevelure tombe jusqu'au sol, on ne voit qu'un groin, une main et le bout des sabots."""
    TE = '#F2ABA0'; t = V(0, -.03, 1.10); A3 = ((.12, -.01, .98), (.24, -.05, .80), (.30, -.18, .64)); J3 = ((.07, 0, .48), (.08, -.02, .30), (.085, .0, .15)); corps(*A3, *J3, .50, .66, (0, -.01, 1.07)); lier(fondu('bassin', 'buste', .5, .75)); os_neuf('jupe', 'bassin', (0, 0, .80))
    pm = peau_mat('l'); robe = pate('robe-l', '#2F8F83', pois=('#F3D27A', .105)); cuir = pate('sabot-l', '#7A4524', rug=.4); bois = pate('plateforme', '#D7AE74'); chev = pate('cheveux', '#B4491C', rug=.45, coat=.15); blanc = pate('petale', '#FBF7EC'); coeur = pate('coeur', '#F2B632'); tige = pate('tige', '#4F8A3A'); manche = pate('manche-l', '#2F8F83')
    def Rb(P):
        th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; r = np.interp(z, (.22, .5, .80, .98, 1.07), (.255, .185, .125, .150, .085)); return smax((np.hypot(P[:, 0], P[:, 1]) - r - .010 * lisse(.6, .25, z) * np.sin(th * 8)) * .85, np.maximum(.235 - z, z - 1.07), .02)
    piece('robe', Rb, (-.30, -.30, .20), (.30, .30, 1.12), .0055, robe, lambda v: {'q': np.stack([np.arctan2(v[:, 0], -v[:, 1]) * 1.05 / 6.2832, v[:, 2], 0 * v[:, 0]], 1)}, 26000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .04)); tube('jambe' + n, J, [.065, .055, .048], pm, col=lambda v: {'c_peau': base(v, TE)}); lier('pied.' + n); av = (k * .3, -1, 0); sabot('sab' + n, (k * .088, .04, .070), av, cuir, .20, .072, .080); E = repere(av, (0, 0, 1)); p0 = V(k * .088, .04, 0)
        piece('semelle' + n, lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 2] - np.clip(q[:, 2], .0, .13)) - .070, np.abs(q[:, 1] - .040) - .040, .010))((P - p0) @ E), p0 - V(.24, .27, .02), p0 + V(.24, .14, .12), .0045, bois, None, 7000)
        L = cote(A3, k); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); u = unit(np.array(L[2]) - L[1]); b = np.array(L[2]); tube('manche' + n, L, [.066, .058, .098], manche, f2=lambda P, d: smax(d, (P - V(*b)) @ V(*u) + .012, .008)); tube('avbras' + n, [np.array(L[1]) + u * .08, b], [.036, .034], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .01, vv, dd, (None, pm), (TE, '#8E2F5A'), .70 if k > 0 else .4, .02 if k > 0 else .7, 1.15)
    lier(fondu('buste', 'tete', 1.03, 1.14)); tube('cou', [(0, .0, 1.02), (0, -.02, 1.16)], [.062, .066], pm, col=lambda v: {'c_peau': base(v, TE)})
    lier(oreilles_os((.12, .02, .16), t, .05)); GRO = ((0, -.285, .085), (.074, .028, .058), rot('x', -10)); BC = [(-.050, -.200, .010), (-.01, -.225, -.004), (.040, -.212, .002), (.070, -.180, .022)]
    def tete(P):
        d = ell(P, (0, .01, .14), (.150, .150, .165)); d = smin(d, smin(ell(P, (-.075, -.075, .050), (.085, .095, .080)), ell(P, (.075, -.075, .050), (.085, .095, .080)), .04), .05); d = smin(d, ell(P, (0, -.10, -.01), (.070, .085, .055)), .04); d = smin(d, boudin(P, [(0, -.10, .095), (0, -.255, .085)], [.078, .058]), .045); d = smin(d, ell(P, *GRO), .012); d = narines(P, d, .026, -.315, .090, (.012, .032, .018)); return smax(d, -boudin(P, BC, [.004, .008, .008, .004]), .007)
    def col(v): c = base(v, TE); c = joues(c, v, (.105, -.145, .055), .065, '#E8615F', .8); c = teinte_groin(c, v, GRO, .026, -.315, .090, '#E07A74', (.011, .032, .017)); return {'c_peau': blend(c, lisse(.008, .0, boudin(v, BC, [.004, .008, .008, .004])), '#A03A44')}
    piece('tete', tete, (-.22, -.35, -.09), (.22, .20, .34), .0040, pm, col, 50000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .060, -.130, .185), r=.052, pup=.44, paup='#B77BC0', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .06, -.15, .25); noir = uni('cil-l', '#1A1416', .4)
    for s in (-1, 1):
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .026, -.155, .236), (s * .064, -.160, .247), (s * .104, -.130, .234)], [.006, .009, .004], pate('sourcil-l', '#7A3014')); lier('paup.' + 'RL'[s > 0]); cx = V(s * .060, -.130, .185 - .14 * .052 + .003)
        for i, (a, l) in enumerate(((.25, .026), (.65, .032), (1.05, .034))): d_ = V(s * np.sin(a), -np.cos(a), 0); p0 = cx + d_ * .057; pp(f'cil{s}{i}', [p0, p0 + d_ * l * .55, p0 + d_ * l * .9 + V(0, 0, .012)], [.0055, .005, .002], noir, .0025)
    # la chevelure : une coque ouverte devant, tirée de mèches ; en haut elle suit la tête, en bas elle balance
    lier(lambda v: (lambda h, j: {'tete': h, 'buste': (1 - h) * (1 - j), 'jupe': (1 - h) * j})(lisse(1.02, 1.20, v[:, 2]), lisse(.98, .45, v[:, 2])))
    CC = V(0, -.015, 0); ZZ, RR = (.02, .10, .35, .70, 1.00, 1.18, 1.28, 1.36, 1.5), (.400, .395, .345, .290, .245, .228, .216, .216, .216)
    zf = np.linspace(0, 1.5, 300); rf = np.convolve(np.pad(np.interp(zf, ZZ, RR), 8, 'edge'), np.ones(17) / 17, 'valid')
    def chevf(P):
        q = P - CC; th = np.arctan2(q[:, 0], -q[:, 1]); z = q[:, 2]; r = np.interp(z, zf, rf); m = th + .10 * np.sin(z * 7 + 2 * np.sin(th)); r = r - .017 * np.abs(np.sin(m * 11)) ** .7 * lisse(1.45, 1.26, z) - .006 * np.sin(m * 37) * lisse(1.44, 1.25, z); ext = (np.hypot(q[:, 0], q[:, 1]) - r) * .72; ext = np.where(z > 1.28, ell(q, (0, 0, 1.28), (.216, .216, .190)) * .72 + (.216 - r) * .72, ext)
        ou = np.interp(z, (.0, .45, .82, 1.02, 1.16, 1.30, 1.37, 1.405), (.62, .34, .16, .40, .80, .86, .40, -.70)); fente = (np.abs(th) - ou) * np.maximum(r, .05)
        d = smax(ext, -(ext + .055), .015); d = np.where(z > 1.34, np.maximum(ext, -(ext + .09)), d); d = smax(d, -np.maximum(fente, q[:, 1] + .0), .022); return smax(d, .044 + .022 * np.sin(m * 11 + 1) - z, .012)
    piece('chevelure', chevf, (-.44, -.46, .0), (.44, .43, 1.50), .0062, chev, None, 90000)
    # une couronne de marguerites posée sur les cheveux
    lier('tete')
    for i in range(17):
        a = (i - 8) * 6.2832 / 17; z = 1.365 + .010 * np.sin(i * 2.1); p, n = sur(chevf, (np.sin(a) * .6, -np.cos(a) * .6 - .015, z), (-np.sin(a), np.cos(a), 0)) if abs(a) > .60 else sur(chevf, (np.sin(a) * .215, -.6, 1.425 - .06 * abs(a)), (0, 1, 0)); n = V(*unit(V(*n) + .5 * V(np.sin(a), -np.cos(a), .3))); E = repere(n, (0, .1, 1)); c = p + n * .006; r0 = .030 + .006 * (i % 3 == 1)
        def fl(P): u = (P - c) @ E; r = np.hypot(u[:, 0], u[:, 1]); f = np.arctan2(u[:, 1], u[:, 0]); return smax(r - r0 * (1.0 + .28 * np.cos(f * 7)), np.abs(u[:, 2] - r * .22) - .006, .005) * .7
        piece(f'fleur{i}', fl, c - .06, c + .06, .0026, blanc, None, 3500); piece(f'coeur{i}', lambda P: ell(P, c + n * .006, (.013, .013, .013)), c - .04, c + .04, .003, coeur, None, 900)

def notable():
    """Un œuf sur pattes : tout dans le ventre, le reste n'est que politesse."""
    TE = '#EBA294'; t = V(0, -.06, 1.06); A3 = ((.23, .0, .92), (.38, .03, .75), (.46, -.06, .57)); J3 = ((.10, .0, .44), (.11, -.02, .27), (.115, .01, .11)); corps(*A3, *J3, .46, .66, (0, -.01, 1.03)); TR = fondu('bassin', 'buste', .44, .80); lier(TR)
    pm = peau_mat('n'); frac = pate('frac', '#26232E', rug=.7); revers = pate('satin', '#17151C', rug=.25, coat=.4); gil = pate('gilet-n', '#6E2F6B', raies=('#8B4488', .036)); gris = pate('pantalon-n', '#8B8791', raies=('#5D5A66', .026)); blanc = pate('chemise-n', '#F6F2E8'); or_ = uni('or-n', '#E3B24A', .2, 1.); feutre = pate('chapeau', '#1B1920', rug=.35, coat=.35); ruban = pate('ruban-n', '#8E1F2B'); corne = uni('vernis-n', '#1B1718', .2, 0, .8); poil = pate('poil-n', '#C9C4BC', rug=.75)
    def E_(P): return smin(ell(P, (0, -.02, .70), (.350, .345, .310)), ell(P, (0, .0, .96), (.205, .175, .12)), .16)
    ang = lambda v, tour: {'q': np.stack([np.arctan2(v[:, 0], -v[:, 1]) * tour / 6.2832, 0 * v[:, 0], 0 * v[:, 0]], 1)}
    lo, hi = (-.42, -.42, .34), (.42, .40, 1.12); piece('gilet', lambda P: smax(E_(P), .50 - P[:, 2], .01), lo, hi, .006, gil, lambda v: ang(v, 60 * .036), 30000); lier('bassin'); piece('culotte', lambda P: smax(E_(P) + .004, P[:, 2] - .54, .01), lo, hi, .0055, gris, lambda v: ang(v, 60 * .026), 12000); lier(TR)
    piece('plastron', lambda P: smax(E_(P) - .006, np.maximum(np.abs(P[:, 0]) - .30 * np.clip(P[:, 2] - .80, 0, 1), P[:, 1]), .006), lo, hi, .0045, blanc, None, 7000)
    ou = lambda P: .075 + .42 * np.clip(.98 - P[:, 2], 0, 1) ** 1.25
    def fr(P): return smax(smax(E_(P) - .020, -np.maximum(np.abs(P[:, 0]) - ou(P), P[:, 1] + .02), .014), .555 - .10 * P[:, 1] - P[:, 2], .012)
    piece('frac', fr, lo, hi, .006, frac, None, 40000)
    for s in (-1, 1):
        piece(f'revers{s}', lambda P: smax(E_(P) - .034, np.maximum(np.abs(s * P[:, 0] - ou(P) - .030 * lisse(.62, .90, P[:, 2])) - .006 - .034 * lisse(.62, .90, P[:, 2]), np.maximum(np.maximum(P[:, 1] + .03, .62 - P[:, 2]), P[:, 2] - 1.00)), .008), lo, hi, .005, revers, None, 9000)
        n = 'RL'[s > 0]; os_neuf('basque.' + n, 'bassin', (s * .10, .30, .62)); lier(lambda v: (lambda w: {'bassin': 1 - w, 'basque.' + n: w})(lisse(.64, .50, v[:, 2]))); tube(f'basque{s}', [(s * .125, .245, .70), (s * .125, .318, .58), (s * .110, .335, .42), (s * .085, .320, .24)], [.075, .100, .092, .050], frac, .005, plat=((0, 1, 0), .20)); lier(TR)
    for s in (-1, 1): p, _ = sur(E_, (s * .085, .8, .66), (0, -1, 0)); bouton(f'bd{s}', p + V(0, .030, 0), (0, 1, .0), .018, or_)
    for i, z in enumerate((.58, .67, .76)): p, n = sur(E_, (0, -.8, z), (0, 1, 0)); bouton(f'b{i}', p, n, .015, or_)
    L = [sur(E_, (x, -.8, z), (0, 1, 0)) for x, z in ((.0, .67), (.045, .635), (.10, .625), (.15, .655), (.175, .70))]; tube('chaine', [p + n * .005 for p, n in L], [.0065] * 5, or_, .0025, f2=lambda P, d: d + .0022 * np.sin(abscisse(P, [p for p, _ in L]) * 420))
    # la lavallière et la médaille
    lier('buste'); c0 = V(*sur(E_, (0, -.8, .880), (0, 1, 0))[0]) - V(0, .016, 0)
    for s in (-1, 1): piece(f'lav{s}', lambda P: ell(P, c0 + V(s * .046, 0, .004), (.052, .024, .034), rot('y', s * -16)), c0 - .12, c0 + .12, .0032, ruban, None, 4000)
    piece('lavn', lambda P: boule(P, c0 - V(0, .012, 0), .020), c0 - .05, c0 + .05, .003, ruban, None, 1500); p, n = sur(fr, (-.225, -.8, .84), (0, 1, 0)); E = repere((0, 0, 1), n); piece('barrette', lambda P: (lambda q: smax(np.maximum(np.abs(q[:, 0]) - .018, np.abs(q[:, 2]) - .024), np.abs(q[:, 1]) - .010, .004))((P - p) @ E), p - .05, p + .05, .0028, ruban, None, 1500); p, n = sur(fr, (-.228, -.8, .792), (0, 1, 0)); E = repere((0, 0, 1), n); c = p + n * .008; piece('medaille', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 2]) - .024 * (1 + .10 * np.cos(np.arctan2(q[:, 0], q[:, 2]) * 8)), np.abs(q[:, 1]) - .007, .004))((P - c) @ E), c - .05, c + .05, .0025, or_, None, 3000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .05)); tube('jambe' + n, J, [.070, .056, .050], gris, .0045, col=lambda v: {'q': np.stack([np.arctan2(v[:, 0] - np.interp(v[:, 2], (.11, .27, .44), (J[2][0], J[1][0], J[0][0])), -v[:, 1]) * 13 * .026 / 6.2832, 0 * v[:, 0], 0 * v[:, 0]], 1)}); lier('pied.' + n); av = (k * .55, -1, 0); sabot('sab' + n, (k * .118, .040, 0), av, corne, .19, .068, .070); E = repere(av, (0, 0, 1)); p0 = V(k * .118, .040, 0)
        piece('guetre' + n, lambda P: (lambda q: smax(smin(ell(q, (0, .060, .060), (.069, .052, .072)), ell(q, (0, .11, .035), (.060, .050, .060)), .03), .028 - q[:, 1] + .25 * np.maximum(q[:, 2] - .05, 0), .008))((P - p0) @ E), p0 - V(.17, .19, .0), p0 + V(.17, .13, .20), .0042, blanc, None, 6000)
        u = bras(n, k, A3, [.088, .070, .056], frac, blanc, .06, .005); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .025, vv, dd, (None, pm), (TE, CORNE), .35, .15 if k < 0 else .8, 1.15)
    # la tête : petite, posée sur trois mentons
    lier(oreilles_os((.12, .03, .13), t, .04)); oD, iD = oreille((.118, .03, .13), (.92, .05, .10), (.1, -1, .0), .125, .056, .4, 1.6, .5, .017); oG, iG = oreille((-.118, .03, .13), (-.92, .05, .10), (-.1, -1, .0), .125, .056, .4, 1.6, .5, .017); GRO = ((0, -.225, .108), (.074, .028, .056), rot('x', -14)); BC = [(-.045, -.150, .018), (0, -.166, .026), (.045, -.150, .018)]
    def tete(P):
        d = smin(ell(P, (0, .01, .12), (.138, .132, .125)), ell(P, (0, .015, .195), (.128, .122, .095)), .04); d = smin(d, smin(ell(P, (-.085, -.045, .045), (.095, .100, .080)), ell(P, (.085, -.045, .045), (.095, .100, .080)), .03), .04); d = smin(d, ell(P, (0, -.045, -.022), (.155, .125, .052)), .016); d = smin(d, ell(P, (0, -.025, -.078), (.185, .150, .050)), .014); d = smin(d, boudin(P, [(0, -.09, .092), (0, -.200, .104)], [.072, .058]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .018), oG(P), .018); d = narines(P, d, .026, -.254, .112, (.012, .032, .018)); return smax(d, -boudin(P, BC, [.005, .008, .005]), .007)
    def col(v): c = base(v, TE); c = joues(c, v, (.125, -.110, .055), .065, '#D8504A', .8); c = teinte_groin(c, v, GRO, .026, -.254, .112, '#D3625C', (.011, .032, .017)); c = blend(c, lisse(.008, .0, boudin(v, BC, [.005, .008, .005])), '#8A2F2E'); return {'c_peau': blend(blend(c, iD(v), '#CF6A64'), iG(v), '#CF6A64')}
    piece('tete', tete, (-.30, -.30, -.15), (.30, .20, .31), .0040, pm, col, 55000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    yeux([dict(c=(k * .056, -.108, .172), r=.044, pup=.42, bas=.58, paup='#D9887C', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .058, -.13, .225)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .020, -.140, .212), (s * .060, -.142, .226), (s * .104, -.108, .214)], [.009, .014, .005], poil, f2=lambda P, d: d - .0025 * np.sin(P[:, 0] * 240)); lier('tete'); pp(f'favori{s}', [(s * .132, -.005, .155), (s * .165, -.050, .085), (s * .172, -.085, .025), (s * .125, -.130, .005)], [.020, .036, .040, .012], poil, .0036, f2=lambda P, d: d - .004 * np.sin(P[:, 2] * 170 + P[:, 1] * 120))
    # le monocle et sa chaînette
    lier('tete'); c = V(.058, -.156, .168); piece('monocle', lambda P: np.hypot(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .050, P[:, 1] - c[1] - .25 * np.maximum(P[:, 0] - c[0], 0)) - .0055, c - .08, c + .08, .0024, or_, None, 7000, **bb); lier(fondu('buste', 'tete', .93, 1.10)); T_ = lambda x, y, z: (x, y - .06, z + 1.06); p, n = sur(fr, (.135, -.8, .86), (0, 1, 0)); tube('chainette', [T_(.105, -.142, .150), T_(.185, -.150, .06), T_(.205, -.165, -.05), p], [.0035] * 4, or_, .0022)
    # le haut-de-forme, plus haut que raison
    lier('tete'); K = rot('y', -6) @ rot('x', -5); kc = V(0, .015, .232); q_ = lambda P: (P - kc) @ K; lo, hi = (-.26, -.26, .14), (.28, .28, .74); rh = lambda z: .122 + .030 * lisse(.12, .42, z) - .006 * np.sin(np.clip(z / .42, 0, 1) * np.pi)
    piece('chapeau', lambda P: (lambda q: smax((np.hypot(q[:, 0], q[:, 1]) - rh(q[:, 2])) * .95, np.maximum(-q[:, 2] - .0, q[:, 2] - .42), .010))(q_(P)), lo, hi, .005, feutre, None, 20000, **bb); piece('bord', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - .198, np.abs(q[:, 2] - 1.6 * q[:, 0] ** 2 + .35 * q[:, 1] ** 2) - .008, .007) * .85)(q_(P)), lo, hi, .0045, feutre, None, 14000, **bb); piece('ruban', lambda P: (lambda q: smax(np.hypot(q[:, 0], q[:, 1]) - rh(q[:, 2]) - .004, np.abs(q[:, 2] - .050) - .030, .003))(q_(P)), lo, hi, .0045, ruban, None, 10000, **bb)

ASSISES = dict(enfant=[('casquette', 'tete')], chevelue=[('chevelure', 'tete')], notable=[('chapeau', 'tete'), ('bord', 'tete'), ('frac', 'gilet')])
PERSOS.update(enfant=enfant, chevelue=chevelue, notable=notable)
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
