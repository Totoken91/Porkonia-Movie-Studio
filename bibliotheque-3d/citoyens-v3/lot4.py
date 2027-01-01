"""Quatrième lot : le citoyen en salopette (une armoire), le sportif au bandeau (une allumette), la chapka (une matriochka).
python lot4.py nom sortie.blend     (FIN=1.6 pour un essai rapide)"""
from lot3 import *
def tete_porc(t, TE, pm, vols, GRO, nar, ore, rose, groin_c, joue, bouche, br, bc, boite, ext=.02, cible=55000):
    """Une tête : des volumes fondus l'un dans l'autre, un groin, deux oreilles, une bouche en creux posée sur la surface.
    vols : [(volume, fondu)] ; nar : x, y, z, rayons ; ore : base, direction, face, longueur, largeur, courbure ; bouche : [(x, z)]"""
    b, u, w, L, W, bend = ore; lier(oreilles_os(b, t, .05)); m = lambda q, s: (s * q[0], q[1], q[2]); O = [oreille(m(b, s), m(u, s), m(w, s), L, W, bend, 1.6, .5, .020) for s in (-1, 1)]; BC = []; x, y, z, r = nar
    def f(P):
        d = vols[0][0](P)
        for g, k in vols[1:]: d = smin(d, g(P), k)
        d = smin(d, ell(P, *GRO), .013)
        for o, _ in O: d = smin(d, o(P), ext)
        d = narines(P, d, x, y, z, r, .007); return smax(d, -boudin(P, BC, br), .007) if BC else d
    BC += [sur(f, (a, -.7, c), (0, 1, 0))[0] for a, c in bouche]
    def col(v):
        c = base(v, TE); c = joues(c, v, joue[0], joue[1], joue[2], .75); c = teinte_groin(c, v, GRO, x, y, z, groin_c, tuple(np.array(r) * .92)); c = blend(c, lisse(.007, .0, boudin(v, BC, br)), bc)
        for _, i in O: c = blend(c, i(v), rose)
        return {'c_peau': c}
    piece('tete', f, V(*boite[0]), V(*boite[1]), .0041, pm, col, cible, R0, t); return f
def raies_z(v): return {'q': np.stack([v[:, 2], 0 * v[:, 0], 0 * v[:, 0]], 1)}
def le_long(a, b): u = unit(np.subtract(b, a)); return lambda v: {'q': np.stack([(v - V(*a)) @ V(*u), 0 * v[:, 0], 0 * v[:, 0]], 1)}

def salopette():
    """Une armoire : un bloc sur deux pieds courts, des mains comme des pelles, et un poussin sur l'épaule."""
    TE = '#F2B09C'; t = V(0, -.13, 1.07); A3 = ((.355, .0, .97), (.53, .03, .66), (.555, -.07, .37)); J3 = ((.155, .0, .40), (.170, -.02, .25), (.175, .01, .10)); corps(*A3, *J3, .40, .58, (0, -.06, 1.02)); TR = fondu('bassin', 'buste', .38, .72); lier(TR)
    pm = peau_mat('s'); mar = pate('mariniere', '#F3EEE1', raies=('#2B4470', .092)); jean = pate('salopette', '#3E6FA8', rug=.8); fonce = pate('couture', '#2C5080', rug=.8); piece_ = pate('rapiece', '#C9663A', rug=.8); or_ = uni('laiton-s', '#E0AE4C', .25, 1.); cuir = pate('sabot-s', '#4A2F24', rug=.35); poil = pate('poil-s', '#D79A4A', rug=.7); paille = pate('paille', '#E4C15C'); jaune = pate('poussin', '#F7CE3E', rug=.8); bec = uni('bec', '#EE8A2A', .4); noir = uni('noir-s', '#17110F', .2, 0, 1.)
    def T(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; d = smax(smax(x - .315 - .055 * lisse(.45, 1.0, z), np.abs(y - .01) - .205, .17), np.abs(z - .74) - .345, .17); return smin(d, ell(P, (0, -.085, .60), (.285, .235, .215)), .10)
    lo, hi = (-.46, -.42, .30), (.46, .32, 1.16); piece('mariniere', T, lo, hi, .006, mar, raies_z, 34000)
    # la salopette : tout le bas, une bavette devant, un dos plus court
    haut_ = lambda P: np.where(P[:, 1] < 0, np.interp(np.abs(P[:, 0]), (.0, .165, .215, .40), (.905, .895, .700, .660)), .70).astype(F)
    pente = lambda P: np.where((P[:, 1] < 0) & (np.abs(np.abs(P[:, 0]) - .19) < .032), .27, 1.).astype(F)      # sur les côtés raides de la bavette
    toile = lambda P: smax(T(P) - .014, (P[:, 2] - haut_(P)) * pente(P), .010); piece('salopette', lambda P: smax(toile(P), .37 - P[:, 2], .01), lo, hi, .0055, jean, None, 34000)
    piece('ourlet', lambda P: smax(T(P) - .019, np.abs(P[:, 2] - haut_(P) + .014) * pente(P) - .008, .004) * .8, lo, hi, .0048, fonce, None, 14000)
    def bret(P): x = np.abs(P[:, 0]); c = np.where(P[:, 1] < 0, .150, .150 - .10 * np.clip((1.0 - P[:, 2]) / .3, 0, 1)); return smax(T(P) - .020, np.maximum(np.abs(x - c) - .030, np.where(P[:, 1] < 0, .845, .66) - P[:, 2]), .006)
    piece('bretelles', bret, lo, hi, .0048, jean, None, 14000)
    for s in (-1, 1): p, n = sur(bret, (s * .150, -.8, .868), (0, 1, 0)); bouton(f'bt{s}', p, n, .026, or_)
    piece('poche', lambda P: smax(toile(P) - .010, np.maximum(np.maximum(np.abs(P[:, 0]) - .095, P[:, 1]), np.abs(P[:, 2] - .755) - .062), .010), lo, hi, .0045, fonce, None, 7000); p, n = sur(toile, (.045, -.8, .80), (0, 1, 0)); al = uni('inox-s', '#C9CDD2', .22, 1.)
    c = p + n * .012 + V(0, 0, .060); tube('cle', [p + n * .008 - V(0, 0, .04), c], [.013, .013], al, .003); piece('cle-tete', lambda P: smax(smax(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2] - .012) - .030, np.abs(P[:, 1] - c[1]) - .010, .004), -smax(np.abs(P[:, 0] - c[0]) - .012, c[2] + .014 - P[:, 2], .003), .003), c - .05, c + .06, .0028, al, None, 4000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .045)); tube('jambe' + n, [(J[0][0], J[0][1], .44), J[1], (J[2][0], J[2][1], .125)], [.150, .135, .130], jean, f2=lambda P, d: smax(d - .006 * np.sin(P[:, 2] * 95 + 7 * P[:, 0]) * lisse(.32, .2, P[:, 2]), .095 - P[:, 2], .008)); lier('tibia.' + n); piece('revers-j' + n, lambda P: smax(np.abs(np.hypot(P[:, 0] - J[2][0], P[:, 1] - J[2][1]) - .134) - .013, np.abs(P[:, 2] - .115) - .030, .010), (J[2][0] - .17, -.17, .06), (J[2][0] + .17, .19, .17), .0048, fonce, None, 7000)
        if k < 0: lier(membre('cuisse.' + n, 'tibia.' + n, *J, .045)); g = lambda P: boudin(P, [(J[0][0], J[0][1], .44), J[1], (J[2][0], J[2][1], .125)], [.150, .135, .130]); c1 = V(J[1][0] - .02, 0, .265); piece('rapiece', lambda P: smax(g(P) - .010, np.maximum(np.maximum(np.abs(P[:, 0] - c1[0]) - .050, np.abs(P[:, 2] - c1[2]) - .046), P[:, 1]), .010), c1 - V(.08, .24, .08), c1 + V(.08, .02, .08), .004, piece_, None, 5000)
        lier('pied.' + n); sabot('sab' + n, (k * .175, .055, 0), (k * .30, -1, 0), cuir, .27, .105, .095)
        L = cote(A3, k); a, b = np.array(L[0]), np.array(L[1]); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .06)); ub = unit(b - a); w = a + (b - a) * .80; tube('manche' + n, [a, (a + b) / 2, w], [.140, .122, .112], mar, col=le_long(a, b), f2=lambda P, d: smax(d, (P - V(*w)) @ V(*ub) - .01, .008)); tube('revers-m' + n, [w - ub * .012, w + ub * .012], [.124, .126], fonce, .0048, f2=lambda P, d: smax(d, np.abs((P - V(*w)) @ V(*ub)) - .030, .010)); tube('avbras' + n, [w - ub * .06, b, (b + np.array(L[2])) / 2 + V(k * .012, 0, 0), L[2]], [.096, .094, .100, .074], pm, col=lambda v: {'c_peau': base(v, TE)}); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q - unit(np.array(L[2]) - b) * .01, vv, dd, (None, pm), (TE, CORNE), .45, .55, 2.0)
    # le poussin
    lier('buste'); c = V(.375, -.03, 1.142); piece('poussin', lambda P: smin(ell(P, c, (.050, .058, .046)), boule(P, c + V(0, -.032, .058), .037), .018), c - .12, c + .13, .0032, jaune, None, 7000); h = c + V(0, -.032, .058)
    for s in (-1, 1): piece(f'oeilp{s}', lambda P: boule(P, h + V(s * .020, -.028, .009), .0075), h - .06, h + .06, .0018, noir, None, 700); piece(f'ailep{s}', lambda P: ell(P, c + V(s * .046, .010, .004), (.012, .034, .024)), c - .09, c + .09, .0028, jaune, None, 1500)
    piece('becp', lambda P: ell(P, h + V(0, -.040, -.002), (.010, .017, .007)), h - .07, h + .05, .002, bec, None, 900); tube('houppe', [h + V(0, 0, .030), h + V(0, .006, .052), h + V(0, .020, .058)], [.008, .006, .002], jaune, .0022)
    # la tête : une petite brique au large menton
    lier(fondu('buste', 'tete', .98, 1.12)); tube('cou', [(0, -.03, .98), (0, -.10, 1.12)], [.150, .135], pm, col=lambda v: {'c_peau': base(v, TE)})
    GRO = ((0, -.265, .082), (.083, .032, .062), rot('x', -8)); CR = lambda P: smin(ell(P, (0, .02, .17), (.150, .150, .135)), ell(P, (0, .0, .08), (.170, .155, .125)), .06)
    vols = [(CR, 0), (lambda P: ell(P, (-.105, -.055, .015), (.105, .115, .085)), .06), (lambda P: ell(P, (.105, -.055, .015), (.105, .115, .085)), .06), (lambda P: ell(P, (0, -.085, -.030), (.130, .110, .060)), .05), (lambda P: boudin(P, [(0, -.12, .075), (0, -.238, .078)], [.080, .066]), .04)]
    f = tete_porc(t, TE, pm, vols, GRO, (.029, -.297, .086, (.013, .034, .020)), ((.150, .02, .175), (.95, .0, -.05), (.1, -1, .15), .165, .075, .40), '#DB7470', '#DF7A6E', ((.135, -.140, .030), .070, '#E8685A'), [(-.066, -.030), (-.022, -.038), (.030, -.036), (.076, -.022)], [.004, .008, .008, .004], '#7E2B2A', ((-.40, -.35, -.13), (.40, .24, .36)))
    yeux([dict(c=(k * .060, -.128, .190), r=.048, pup=.52, paup='#E3907F', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .06, -.15, .25); pp = pp_(t)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .018, -.142, .252), (s * .062, -.142, .254), (s * .108, -.108, .236)], [.012, .016, .008], poil)
    lier('tete'); p = sur(f, (.076, -.7, -.022), (0, 1, 0))[0]; pp('brin', [p + V(-.01, .02, 0), p + V(.035, -.06, .004), p + V(.085, -.110, .030), p + V(.130, -.155, .060)], [.0045, .0045, .004, .003], paille); e = p + V(.085, -.110, .030)
    for i in range(6): d = V(.0085, -.0085, .0058) * i; s = (-1) ** i; g = e + d + V(s * .007, 0, s * .004 + .003); piece(f'grain{i}', lambda P: ell(P, g, (.008, .011, .007)), g - .02, g + .02, .0022, paille, None, 500, R=R0, t=t)
    # la mèche : trois vagues blondes posées sur le crâne
    for i, (x0, x1, h_) in enumerate(((-.105, -.060, .0), (-.045, .035, .018), (.030, .125, .006))): pp(f'meche{i}', [(x0, .10, .262), (x0 * .9, .02, .302 + h_), (x0 * .5 + x1 * .5, -.070, .300 + h_), (x1, -.128, .285 + h_), (x1 + .045, -.120, .312 + h_)], [.045, .058, .052, .036, .008], poil, .0036)
    pp('nuque', [(-.10, .11, .20), (0, .15, .20), (.10, .11, .20)], [.050, .058, .050], poil, .004)

def sportif():
    """Une allumette : des jambes qui n'en finissent pas, trois fois rien au-dessus, et la tête en feu."""
    TE = '#F59F8C'; t = V(0, -.02, 1.36); A3 = ((.115, .0, 1.235), (.27, .06, 1.08), (.20, -.13, .99)); J3 = ((.068, .0, .93), (.080, -.03, .51), (.085, .03, .115)); corps(*A3, *J3, .95, 1.07, (0, -.01, 1.30)); lier(fondu('bassin', 'buste', .96, 1.12))
    pm = peau_mat('b'); jaune = pate('debardeur', '#F2C230', rug=.75); bleu = pate('short-b', '#2F62B0', rug=.6); blanc = pate('eponge', '#F7F3EA', rug=.9); rouge = pate('raie-b', '#D23B34', rug=.85); tige = pate('basket-b', '#D23B34'); gom = pate('gomme-b', '#F5F1E6'); poil = pate('poil-b', '#5A2F1C', rug=.7); al = uni('sifflet', '#D5D9DE', .2, 1.); cor = pate('cordon', '#2F62B0'); eau = uni('sueur', '#BFE6F5', .05, 0, 1.)
    T = lambda P: smin(ell(P, (0, .0, 1.165), (.125, .092, .110)), ell(P, (0, -.012, 1.03), (.098, .088, .085)), .06); lo, hi = (-.22, -.20, .80), (.22, .20, 1.34)
    piece('buste', lambda P: T(P), lo, hi, .0042, pm, lambda v: {'c_peau': base(v, TE)}, 14000)
    ou = lambda P: 1.262 - 2.6 * np.maximum(.066 - np.abs(P[:, 0]), 0) * np.where(P[:, 1] < 0, 1.0, .6) - 5 * np.maximum(np.abs(P[:, 0]) - .094, 0)
    piece('debardeur', lambda P: smax(smax(T(P) - .009, P[:, 2] - ou(P), .006), .985 - P[:, 2], .006), lo, hi, .0038, jaune, None, 16000)
    piece('biais', lambda P: smax(T(P) - .013, np.maximum(np.abs(P[:, 2] - ou(P) + .006) * .45 - .005, np.abs(P[:, 0]) - .088), .004), lo, hi, .0036, rouge, None, 9000)
    lier('buste'); p, n = sur(T, (0, -.6, 1.115), (0, 1, 0)); w = p + n * .030
    for s in (-1, 1): tube(f'cordon{s}', [(s * .040, .062, 1.262), (s * .066, .0, 1.272), (s * .060, -.074, 1.225), (s * .030, -.112, 1.165), w + V(s * .004, 0, .016)], [.0055] * 5, cor, .0024)
    piece('sifflet', lambda P: smin(smax(np.hypot(P[:, 1] - w[1], P[:, 2] - w[2]) - .021, np.abs(P[:, 0] - w[0]) - .013, .005), smax(np.maximum(np.abs(P[:, 0] - w[0]) - .011, np.abs(P[:, 2] - w[2] - .012) - .008), np.abs(P[:, 1] - w[1] + .024) - .024, .004), .004), w - .07, w + .06, .0026, al, None, 4000)
    def sho(P):
        d = ell(P, (0, .005, .965), (.122, .108, .075))
        for k in (-1, 1): d = smin(d, os_(P, V(k * .066, .0, .95), V(k * .076, -.006, .845), .078, .092), .02)
        return smax(d, .835 + .05 * np.maximum(np.abs(P[:, 0]) - .07, 0) - P[:, 2], .006)
    def sw(v): c = lisse(.945, .86, v[:, 2]) * .85; r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * r, 'cuisse.L': c * (1 - r)}
    lier(sw); piece('short', sho, (-.24, -.18, .78), (.24, .18, 1.10), .0042, bleu, None, 18000); piece('bande', lambda P: smax(sho(P) - .005, np.maximum(np.abs(P[:, 1]) - .016, .10 - np.abs(P[:, 0])), .003), (-.24, -.18, .78), (.24, .18, 1.10), .0038, blanc, None, 5000); lier('bassin'); piece('elastique', lambda P: smax(T(P) - .016 - .002 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 50), np.abs(P[:, 2] - .995) - .017, .006), lo, hi, .0036, blanc, None, 8000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .05)); m2 = tuple((np.array(J[1]) + J[2]) / 2 + (0, .022, .06)); tube('jambe' + n, [J[0], tuple((np.array(J[0]) + J[1]) / 2 + (0, -.006, 0)), J[1], m2, J[2]], [.062, .054, .056, .060, .036], pm, .0045, col=lambda v: {'c_peau': joues(base(v, TE), v, (.080, -.09, .51), .06, '#EC6B5C', .6)}); lier('tibia.' + n)
        c0, c1 = np.array(J[2]), np.array(m2); g = lambda a: tuple(c0 + (c1 - c0) * a); tube('chaussette' + n, [g(-.05), g(.35), g(.80), g(1.02)], [.050, .056, .069, .071], blanc, .0045, f2=lambda P, d: smax(d - .0025 * np.sin(np.arctan2(P[:, 0] - c0[0], P[:, 1] - .03) * 22), P[:, 2] - g(1.02)[2], .006))
        for i, a in enumerate((.72, .88)): z = g(a); piece(f'raie{n}{i}', lambda P: smax(boudin(P, [g(.35), g(.80), g(1.02)], [.056, .069, .071]) - .006, np.abs(P[:, 2] - z[2]) - .011, .004), V(*z) - .12, V(*z) + .12, .004, rouge, None, 4000)
        lier('pied.' + n); basket('bas' + n, (k * .088, .085, 0), (k * .22, -1, 0), tige, gom, gom, .34, .078, .95)
        L = cote(A3, k); lier(membre('bras.' + n, 'avant_bras.' + n, *L, .04)); tube('bras' + n, L, [.040, .034, .030], pm, .004, col=lambda v: {'c_peau': base(v, TE)}); lier('avant_bras.' + n); b = np.array(L[2]); u = unit(b - np.array(L[1])); tube('poignet' + n, [b - u * .060, b - u * .012], [.045, .045], blanc, .004, f2=lambda P, d: smax(d, np.abs((P - V(*(b - u * .036))) @ V(*u)) - .028, .008)); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .004, vv, dd, (None, pm), (TE, CORNE), .35, .9, 1.05)
    lier(fondu('buste', 'tete', 1.25, 1.36)); tube('cou', [(0, .0, 1.23), (0, -.012, 1.40)], [.046, .050], pm, .0042, col=lambda v: {'c_peau': base(v, TE)})
    # la tête : un œuf haut, essoufflé
    GRO = ((0, -.226, .100), (.060, .024, .048), rot('x', -14)); CR = lambda P: ell(P, (0, .01, .175), (.150, .150, .195))
    vols = [(CR, 0), (lambda P: ell(P, (-.082, -.060, .060), (.085, .092, .075)), .05), (lambda P: ell(P, (.082, -.060, .060), (.085, .092, .075)), .05), (lambda P: ell(P, (0, -.070, -.005), (.080, .080, .055)), .05), (lambda P: boudin(P, [(0, -.11, .095), (0, -.204, .097)], [.060, .049]), .035)]
    f0 = tete_porc(t, TE, pm, vols, GRO, (.020, -.251, .106, (.0095, .028, .015)), ((.140, .01, .165), (.80, .0, .55), (.1, -1, .1), .175, .062, .30), '#DD6A66', '#E56A62', ((.108, -.130, .055), .070, '#E2473F'), [(-.038, .014), (-.012, .007), (.018, .007), (.046, .016)], [.006, .013, .013, .006], '#6E1E22', ((-.36, -.30, -.09), (.36, .22, .42)))
    yeux([dict(c=(k * .058, -.118, .190), r=.055, pup=.44, paup='#EA8874', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .06, -.14, .25); pp = pp_(t); bb = dict(R=R0, t=t)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .020, -.136, .256), (s * .060, -.132, .266), (s * .100, -.098, .252)], [.009, .013, .006], poil)
    lier('tete'); bz = lambda P: P[:, 2] - .308 - .10 * P[:, 1]
    piece('bandeau', lambda P: smax(CR(P) - .014 - .0015 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 60), np.abs(bz(P)) - .026, .010), (-.2, -.2, .2), (.2, .2, .4), .0038, blanc, None, 14000, **bb); piece('bandeau-r', lambda P: smax(CR(P) - .018, np.abs(bz(P)) - .008, .003), (-.2, -.2, .2), (.2, .2, .4), .0034, rouge, None, 9000, **bb)
    # les cheveux : une flamme au-dessus du bandeau
    lier('tete'); os_neuf('chou', 'tete', V(0, .02, .36) + t); lier(lambda v: (lambda w: {'chou': w, 'tete': 1 - w})(lisse(.35, .46, v[:, 2] - t[2])))
    ME = [([(-.075, .0, .33), (-.095, -.02, .41), (-.075, -.03, .47), (-.095, -.03, .51)], [.050, .042, .026, .004]), ([(-.02, -.045, .335), (-.03, -.06, .44), (.0, -.06, .53), (-.02, -.055, .60)], [.052, .048, .030, .004]), ([(.055, -.02, .335), (.075, -.03, .42), (.060, -.03, .50), (.085, -.025, .555)], [.052, .044, .027, .004]), ([(.01, .055, .335), (.01, .075, .43), (.03, .07, .50), (.02, .08, .545)], [.062, .050, .028, .004])]
    def flamme(P):
        d = smax(CR(P) - .012, .322 + .10 * P[:, 1] - P[:, 2], .01)
        for a, b in ME: d = smin(d, boudin(P, a, b), .012)
        return d
    piece('flamme', flamme, (-.19, -.18, .26), (.19, .20, .63), .0042, poil, None, 30000, **bb)
    lier('tete')
    for i, (x, z, r) in enumerate(((-.128, .225, .011), (.132, .175, .009))): p, n = sur(f0, (x, -.6, z), (0, 1, 0)); c = p + n * .004; piece(f'goutte{i}', lambda P: smin(boule(P, c, r), os_(P, c, c + V(0, 0, r * 2.2), r * .7, r * .1), .004), c - .03, c + .04, .0018, eau, None, 1500, **bb)

def chapka():
    """Une matriochka : un manteau rond, une écharpe, une chapka énorme, et juste assez de place pour un regard."""
    TE = '#7A5648'; t = V(0, -.03, .74); A3 = ((.215, .0, .66), (.345, -.01, .50), (.335, -.15, .385)); J3 = ((.09, .0, .26), (.095, -.01, .17), (.10, .0, .085)); corps(*A3, *J3, .26, .42, (0, -.01, .72)); TR = fondu('bassin', 'buste', .22, .52)
    pm = peau_mat('h'); drap = pate('manteau-h', '#A3243A', rug=.85); four = pate('fourrure', '#EFE3CB', rug=.95); poil = pate('fourrure-b', '#6B4630', rug=.95); laine = pate('echarpe', '#2F7F6B', raies=('#F1E6CC', .11), rug=.9); mouf = pate('moufle', '#2F7F6B', rug=.9); feutre = pate('valenki', '#A39A90', rug=.9); corde = pate('brandebourg', '#E8B64A', rug=.6); bois = uni('buchette', '#6B3A1E', .35); glace = uni('glacon', '#CFEFFA', .05, 0, 1.)
    def fou(P, d, a=.012, e=1.): x, y, z = (P * e).T; return d - a * (np.sin(46 * x + 3 * np.sin(31 * z)) * np.sin(43 * y + 3 * np.sin(29 * x)) + .8 * np.sin(52 * z + 3 * np.sin(33 * y) + 9 * x)) * .6
    rz = lambda z: np.interp(z, (.08, .16, .28, .42, .56, .68, .76), (.300, .325, .335, .310, .262, .215, .150)).astype(F)
    def C(P): return smax((np.hypot(P[:, 0], P[:, 1] * 1.08) - rz(P[:, 2])) * .85, np.maximum(.085 - P[:, 2], P[:, 2] - .76), .03)
    lo, hi = (-.40, -.40, .02), (.40, .40, .82); lier(TR); piece('manteau', C, lo, hi, .0055, drap, None, 34000)
    lier('bassin'); piece('ourlet-f', lambda P: fou(P, smax(C(P) - .022, np.abs(P[:, 2] - .125) - .040, .02)), lo, hi, .005, four, None, 34000)
    lier(TR); piece('parement', lambda P: fou(P, smax(C(P) - .014, np.maximum(np.abs(P[:, 0]) - .030, np.maximum(P[:, 1], .15 - P[:, 2])), .012), .008), lo, hi, .0048, four, None, 16000)
    for i, z in enumerate((.29, .41, .53)):
        for s in (-1, 1): L = [np.array(sur(C, (s * x, -.8, z + dz), (0, 1, 0))[0]) for x, dz in ((.036, .0), (.085, .012), (.130, .0), (.085, -.012), (.036, .0))]; tube(f'brand{i}{s}', L, [.0085] * 5, corde, .003)
        p, n = sur(C, (0, -.8, z), (0, 1, 0)); c = p + n * .022; piece(f'buch{i}', lambda P: smax(np.hypot(P[:, 1] - c[1], P[:, 2] - c[2]) - .013, np.abs(P[:, 0]) - .044, .010), c - .07, c + .07, .003, bois, None, 2000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k); lier(membre('cuisse.' + n, 'tibia.' + n, *J, .03)); tube('jambe' + n, J, [.080, .078, .076], feutre); lier('pied.' + n); E = repere((k * .28, -1, 0), (0, 0, 1)); c0 = V(k * .105, .05, 0)
        piece('botte' + n, lambda P: (lambda q: smax(smin(ell(q, (0, .055, .125), (.082, .075, .115)), ell(q, (0, .070, .03), (.080, .095, .085)), .04), -.002 - q[:, 1], .010))((P - c0) @ E), c0 - V(.2, .3, .02), c0 + V(.2, .14, .19), .005, feutre, None, 9000)
        u = bras(n, k, A3, [.105, .100, .088], drap, None, .06, .003); b = np.array(cote(A3, k)[2]); lier('avant_bras.' + n); piece('poignet-f' + n, lambda P: fou(P, smax(boudin(P, [b - u * .045, b + u * .020], [.100, .100]), np.abs((P - V(*(b - u * .012))) @ V(*u)) - .036, .02), .010), b - .16, b + .16, .0046, four, None, 12000)
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('moufle' + n, q + u * .018, vv, dd, (None, mouf), ('#2F7F6B', '#2F7F6B'), .35, .5, 1.35)
    # l'écharpe : deux tours et un pan
    lier(fondu('buste', 'tete', .70, .86)); ec = lambda v: {'q': np.stack([np.arctan2(v[:, 0], -v[:, 1]) * .19, 0 * v[:, 0], 0 * v[:, 0]], 1)}
    def tour(z0, R, r, inc): return lambda P: np.hypot(np.hypot(P[:, 0], P[:, 1] + .02) - R, (P[:, 2] - z0 - inc * P[:, 0]) * .8) - r + .004 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 38)
    piece('echarpe1', tour(.715, .170, .062, .06), (-.3, -.3, .58), (.3, .3, .85), .0048, laine, ec, 18000); piece('echarpe2', tour(.785, .160, .056, -.10), (-.3, -.3, .65), (.3, .3, .92), .0048, laine, ec, 18000)
    lier('buste'); a = V(.095, -.225, .705); PA = [a + V(0, .03, .01), a + V(.012, -.020, -.055), a + V(.030, -.050, -.160), a + V(.036, -.062, -.265)]; tube('pan', PA, [.052, .058, .062, .066], laine, .0042, plat=((.15, -1, .15), .32), col=lambda v: {'q': np.stack([v[:, 2], 0 * v[:, 0], 0 * v[:, 0]], 1)}, f2=lambda P, d: smax(d, a[2] - .262 + .010 * np.sin(P[:, 0] * 260) - P[:, 2], .005))
    # la tête : on ne voit que l'essentiel
    GRO = ((0, -.262, .100), (.078, .030, .060), rot('x', -8)); CR = lambda P: ell(P, (0, .02, .150), (.195, .180, .175))
    vols = [(CR, 0), (lambda P: ell(P, (-.105, -.070, .060), (.105, .110, .085)), .05), (lambda P: ell(P, (.105, -.070, .060), (.105, .110, .085)), .05), (lambda P: ell(P, (0, -.08, .0), (.10, .10, .06)), .05), (lambda P: boudin(P, [(0, -.13, .090), (0, -.236, .098)], [.078, .064]), .04)]
    tete_porc(t, TE, pm, vols, GRO, (.028, -.293, .105, (.012, .032, .018)), ((.180, .03, .10), (.95, .25, -.25), (.4, -1, .1), .085, .050, .25), '#A9685F', '#B26A62', ((.140, -.150, .070), .062, '#C4574E'), [(-.040, .010), (.0, .002), (.040, .010)], [.004, .007, .004], '#3E1B1A', ((-.36, -.34, -.08), (.36, .24, .36)))
    yeux([dict(c=(k * .076, -.140, .188), r=.058, pup=.52, paup='#5E4036', mat=pm) for k in (-1, 1)], t); sourcils_os(t, .08, -.17, .25); pp = pp_(t); bb = dict(R=R0, t=t); lier('tete')
    g0 = V(.022, -.290, .070); pp('glacon', [g0 + V(0, .022, .008), g0, g0 + V(0, -.004, -.030), g0 + V(0, -.004, -.062)], [.010, .010, .007, .0015], glace, .0022)
    # la chapka : une couronne de fourrure, une calotte de cuir, deux oreilles qui se relèvent à moitié
    H = lambda P: P[:, 2] - .282 - .10 * P[:, 1]
    calo = lambda P: smax(smin(CR(P) - .030, ell(P, (0, .03, .315), (.215, .205, .135)), .05), -.03 - H(P), .02); cuir = pate('cuir-h', '#8C5A34', rug=.6); piece('chapka', calo, (-.30, -.28, .15), (.30, .32, .50), .005, cuir, None, 22000, **bb)
    def cour(P): r = np.hypot(P[:, 0], P[:, 1] - .03); th = np.arctan2(P[:, 0], -(P[:, 1] - .03)); return fou(P, (np.hypot(r - .212, (H(P) - .045 - .034 * np.cos(th * 2)) * .72) - .068) * .85, .014)
    piece('couronne', cour, (-.36, -.34, .10), (.36, .40, .50), .005, poil, None, 60000, **bb)
    for n, s in (('R', -1), ('L', 1)):
        os_neuf('rabat.' + n, 'tete', V(s * .225, .04, .250) + t, V(s * .285, .02, .05) + t); lier(lambda v: (lambda w: {'rabat.' + n: w, 'tete': 1 - w})(lisse(.235, .13, v[:, 2] - t[2]))); PT = [(s * .215, .045, .275), (s * .252, .035, .160), (s * .282, .020, .040), (s * .325, .005, -.035)] if s > 0 else [(s * .215, .045, .275), (s * .290, .035, .200), (s * .365, .025, .185), (s * .425, .015, .235)]
        if s < 0: lier(lambda v: (lambda w: {'rabat.R': w, 'tete': 1 - w})(lisse(-.235, -.32, v[:, 0])))
        piece('rabat' + n, lambda P: fou(P, boudin(P, PT, [.080, .092, .092, .070], 8, ((1, 0, .25) if s > 0 else (.15, 0, 1), .48)), .012), V(*np.min(PT, 0)) - .14, V(*np.max(PT, 0)) + .14, .005, poil, None, 32000, **bb); q = PT[-1]; f_ = (s * .012, -.01, -.06); pp('lacet' + n, [np.array(q), np.add(q, f_), np.add(q, (s * .004, -.015, -.115))], [.007, .006, .006], corde); e = V(*np.add(q, (s * .004, -.015, -.125))); piece('pompon' + n, lambda P: fou(P, boule(P, e, .024), .005, 2.), e - .05, e + .05, .003, four, None, 3000, **bb)
    p, n_ = sur(cour, (0, -.8, .33), (0, 1, 0)); c = p + n_ * .002; piece('insigne', lambda P: smax(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .034, np.maximum(np.abs(P[:, 1] - c[1]) - .012, .009 - np.hypot(np.abs(P[:, 0] - c[0]) - .012, (P[:, 2] - c[2]) * .6)), .004), c - .06, c + .06, .003, uni('laiton-h', '#E0AE4C', .25, 1.), None, 3000, **bb)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .040, -.168, .246), (s * .080, -.168, .252), (s * .118, -.140, .244)], [.006, .010, .005], uni('sourcil-h', '#2A1914', .6))

ASSISES = dict(salopette=[('meche1', 'tete')], sportif=[('bandeau', 'tete'), ('flamme', 'tete')], chapka=[('chapka', 'tete'), ('couronne', 'chapka')])
PERSOS.clear(); PERSOS.update(salopette=salopette, sportif=sportif, chapka=chapka)
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
