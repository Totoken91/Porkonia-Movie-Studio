"""Les neutres : des gens ordinaires pour remplir les scènes sans voler la vedette. Un seul corps moyen, des couleurs sourdes, des variantes.
python lot5.py nom sortie.blend     (FIN=1.6 pour un essai rapide) ; un nouveau voisin = une ligne de plus dans GENS"""
from lot4 import *
GENS = dict(
    voisin=dict(peau='#F1B3A2', haut='#7F8C6B', bas='#5B5247', chemise='#E9E3D3', coiffe='raie', poil='#6B4630', large=1.0, joue=1.0, groin=1.0, oreille=(.88, .0, .48), chaussure='#4A2F24'),
    voisine=dict(gilet=True, peau='#F3BCAC', haut='#8A9BB0', bas='#6F5F6E', chemise='#EFE7D8', coiffe='carre', poil='#7A5236', large=.94, joue=.94, groin=.90, oreille=(.95, .0, .22), jupe=True, chaussure='#5E3A30', cils=True),
    passant=dict(peau='#E6A594', haut='#8C7355', bas='#4C5566', chemise='#C9D0D2', coiffe='casquette', poil='#4A3830', large=1.08, joue=1.08, groin=1.08, oreille=(.92, .0, -.15), veste=True, chaussure='#3A2A24'),
    retraite=dict(peau='#EFB6A6', haut='#7A6A78', bas='#6B6557', chemise='#DDD8C6', coiffe='couronne', poil='#C9C3B8', large=1.04, joue=1.04, groin=1.06, oreille=(.90, .0, -.30), veste=True, lunettes='#5A4030', moustache=True, chaussure='#4B3A30', taille=.96),
    mamie=dict(peau='#F4C4B6', haut='#9A7F8C', bas='#575A66', chemise='#EDE4DA', coiffe='chignon', poil='#D5CFC8', large=1.02, joue=1.02, groin=.92, oreille=(.93, .0, .05), jupe='longue', gilet=True, lunettes='#8A6A3C', chaussure='#3F3438', cils=True, taille=.87),
    lyceen=dict(peau='#F0AE9C', haut='#5E7480', bas='#4A5A74', chemise='#D9D4C8', coiffe='frange', poil='#8A6239', large=.86, joue=.90, groin=.94, oreille=(.86, .0, .52), capuche=True, basket=True, chaussure='#A8543E', taille=1.05),
    etudiante=dict(peau='#D99A86', haut='#B08A5A', bas='#5A6B86', chemise='#EFE7D8', coiffe='queue', poil='#3E2A22', large=.88, joue=.92, groin=.88, oreille=(.94, .0, .30), roule=True, basket=True, chaussure='#7F8A78', cils=True, taille=1.0),
    employe=dict(peau='#B67C69', haut='#5C616B', bas='#5C616B', chemise='#D5DCE0', coiffe='brosse', poil='#2B211E', large=.97, joue=.97, groin=1.0, oreille=(.93, .0, .12), veste=True, cravate='#7E4644', chaussure='#2E2624', taille=1.06),
    cliente=dict(peau='#8F5E50', haut='#A66E58', bas='#56604F', chemise='#E9DFCB', coiffe='boucles', poil='#241A18', large=1.12, joue=1.06, groin=.98, oreille=(.95, .0, .18), jupe=True, chaussure='#4A332B', cils=True, taille=.97),
    barbu=dict(peau='#EBAA97', haut='#6E5A4E', bas='#4E5358', chemise='#B9A98C', coiffe='bonnet', poil='#7A4A2E', large=1.06, joue=1.04, groin=1.08, oreille=(.93, .0, -.02), barbe=True, tricot='#7C4B45', chaussure='#40332B', taille=1.05),
    institutrice=dict(peau='#F2B9A8', haut='#5F7F78', bas='#7B6A58', chemise='#EDE6DA', coiffe='longs', poil='#A9743F', large=.92, joue=.94, groin=.90, oreille=(.95, .0, .10), jupe='longue', gilet=True, lunettes='#3A3440', chaussure='#54423A', cils=True, taille=1.02),
    papa=dict(peau='#DE9C89', haut='#7D8FA3', bas='#8A7D68', chemise='#8FA0B2', coiffe='arriere', poil='#2E2320', large=1.10, joue=1.05, groin=1.04, oreille=(.91, .0, .30), court=True, moustache=True, chaussure='#4C382E', taille=1.03),
    gardienne=dict(peau='#EDB3A4', haut='#8B7B8E', bas='#5E5A55', chemise='#E6DECF', coiffe='foulard', poil='#8D7A6A', large=1.10, joue=1.08, groin=1.02, oreille=(.95, .0, -.12), jupe=True, gilet=True, tricot='#4F6E72', chaussure='#46383A', cils=True, taille=.92),
    ecoliere=dict(peau='#F5BFB0', haut='#B4776C', bas='#59657A', chemise='#F0E8DA', coiffe='couettes', poil='#B5723C', large=1.0, joue=1.02, groin=.86, oreille=(.93, .0, .36), jupe=True, chaussure='#5B3F38', cils=True, taille=.70),
    ecolier=dict(peau='#A56C5B', haut='#E6DCC6', raies='#5B7A86', bas='#5C6250', chemise='#E6DCC6', coiffe='boucles', poil='#2A1E1A', large=.98, joue=1.0, groin=.90, oreille=(.88, .0, .46), court=True, ras=True, basket=True, chaussure='#6B7C9A', taille=.73))
def neutre(nom):
    g = GENS[nom]; TE = g['peau']; w = g['large']; X_ = nom[:3] + nom[-1]; t = V(0, -.03, .93); A3 = ((.160 * w, .0, .845), (.262 * w, .025, .655), (.300 * w, -.045, .485)); J3 = ((.085 * w, .0, .44), (.098 * w, -.020, .275), (.102 * w, .012, .105)); corps(*A3, *J3, .46, .60, (0, -.01, .90)); TR = fondu('bassin', 'buste', .46, .70)
    pm = peau_mat(X_); haut = pate('haut-' + X_, g['haut'], rug=.85, raies=(g['raies'], .062) if g.get('raies') else None); rz = raies_z if g.get('raies') else None; cote_ = pate('cote-' + X_, tuple_(g['haut'], .80), rug=.85); bas = pate('bas-' + X_, g['bas'], rug=.8); ch = pate('chemise-' + X_, g['chemise']); cuir = pate('cuir-' + X_, g['chaussure'], rug=.4); poil = pate('poil-' + X_, g['poil'], rug=.65); bt = uni('bouton-' + X_, '#3A302A', .35, 0, .5)
    # le tronc : épaules tombantes, petit ventre ; ni sphère, ni planche
    T = lambda P: smin(ell(P, (0, .012, .795), (.160 * w, .120, .125)), ell(P, (0, -.018 - .02 * (w - 1), .610), (.188 * w, .165 * w, .165)), .10); lo, hi = (-.34, -.30, .30), (.34, .30, 1.0); lier(TR)
    f_h = lambda P: smax(T(P) - .012 - .004 * np.sin(P[:, 2] * 80 + 9 * np.abs(P[:, 0])) * lisse(.60, .50, P[:, 2]) * lisse(.0, .10, np.abs(P[:, 0])), .475 - P[:, 2], .012)
    if g.get('veste'):      # une veste ouverte sur la chemise
        piece('chemise', lambda P: smax(T(P) - .002, .47 - P[:, 2], .01), lo, hi, .0048, ch, None, 14000); ouv = lambda P: .028 + .30 * np.clip(P[:, 2] - .74, 0, 1) + .16 * np.clip(.56 - P[:, 2], 0, 1)
        f_v = lambda P: smax(smax(T(P) - .020, -np.maximum(np.abs(P[:, 0]) - ouv(P), P[:, 1]), .012), .425 - P[:, 2] + .06 * P[:, 1], .012); piece('veste', f_v, lo, hi, .0048, haut, None, 26000)
        piece('col-v', lambda P: smax(T(P) - .030, np.maximum(np.maximum(np.abs(np.abs(P[:, 0]) - ouv(P) - .020) - .022, P[:, 1] + .01), .70 - P[:, 2]), .008), lo, hi, .0045, cote_, None, 9000)
        for i, z in enumerate((.55, .63, .71) if not g.get('cravate') else ()): p, n = sur(T, (0, -.7, z), (0, 1, 0)); bouton(f'b{i}', p, n, .010, bt)
        for s in (-1, 1): piece(f'poche{s}', lambda P: smax(f_v(P) - .007, np.maximum(np.maximum(np.abs(s * P[:, 0] - .125 * w) - .042, np.abs(P[:, 2] - .535) - .013), P[:, 1]), .006), lo, hi, .0042, cote_, None, 4000)
        if g.get('cravate'):
            cr = pate('cravate-' + X_, g['cravate'], rug=.6); piece('cravate', lambda P: smax(smax(T(P) - .012, np.abs(P[:, 0]) - np.interp(P[:, 2], (.50, .54, .84), (.004, .036, .017)).astype(F), .006), np.maximum(P[:, 1], P[:, 2] - .86), .005), lo, hi, .004, cr, None, 6000)
            lier('buste'); kn = V(0, -.126, .858); piece('noeud', lambda P: ell(P, kn, (.026, .018, .022)) + .25 * np.clip(kn[2] - P[:, 2], 0, 1), kn - .05, kn + .05, .003, cr, None, 2000); lier(TR)
    else:
        piece('pull', f_h, lo, hi, .0048, haut, rz, 26000); piece('cote-b', lambda P: smax(T(P) - .020 - .0025 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 44), np.abs(P[:, 2] - .490) - .024, .008), lo, hi, .0042, cote_, None, 14000)
        if g.get('capuche'):      # la poche ventrale, les cordons, la capuche tombée dans le dos
            piece('poche', lambda P: smax(T(P) - .025, np.maximum(np.maximum(np.abs(P[:, 0]) - .100 + .5 * np.maximum(P[:, 2] - .575, 0), P[:, 1]), np.abs(P[:, 2] - .575) - .048), .010), lo, hi, .0042, haut, None, 9000); lier('buste')
            piece('capuche', lambda P: smin(boudin(P, [(0, -.100, .862), (-.095, -.055, .885), (-.128, .035, .905), (0, .120, .905), (.128, .035, .905), (.095, -.055, .885), (0, -.100, .862)], [.026, .034, .040, .042, .040, .034, .026]), smax(ell(P, (0, .128, .840), (.108, .056, .095)), -ell(P, (0, .112, .925), (.085, .036, .060)), .012), .025), (-.22, -.20, .70), (.22, .26, 1.0), .0045, haut, None, 20000)
            for s in (-1, 1): a = [sur(T, (s * x, -.7, z), (0, 1, 0))[0] + V(0, -.018, 0) for x, z in ((.034, .845), (.040, .79), (.037, .735 + .02 * s))]; tube(f'cordon{s}', a, [.006, .006, .007], ch, .0028)
            lier(TR)
        if g.get('gilet'):      # un gilet boutonné
            piece('patte', lambda P: smax(T(P) - .018, np.maximum(np.maximum(np.abs(P[:, 0]) - .015, P[:, 1]), P[:, 2] - .86), .005), lo, hi, .0042, cote_, None, 5000)
            for i, z in enumerate((.53, .60, .67, .74, .81)): p, n = sur(T, (0, -.7, z), (0, 1, 0)); bouton(f'b{i}', p + n * .017, n, .010, ch)
    lier('buste')
    if g.get('ras'): piece('col-ras', lambda P: smax(T(P) - .017, np.abs(np.hypot(P[:, 0], P[:, 1] + .01) - .098) - .014, .008), (-.2, -.2, .80), (.2, .2, 1.0), .004, cote_, None, 6000)
    elif g.get('roule'): tube('col-roule', [(0, .002, .872), (0, -.010, .915)], [.106, .100], cote_, .0042, f2=lambda P, d: smax(np.abs(np.hypot(P[:, 0], P[:, 1] - .002) - .088) - .021 - .002 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 30), np.abs(P[:, 2] - .895 - .10 * P[:, 1]) - .030, .016))
    elif not g.get('capuche'): piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0], P[:, 1] + .006) - .092 - .10 * np.clip(.905 - P[:, 2], 0, 1)) - .010, np.abs(P[:, 2] - .895 - .16 * P[:, 1]) - .030, .008), (-.2, -.2, .80), (.2, .2, 1.0), .004, ch, None, 9000)
    for s in (-1, 1) if not (g.get('capuche') or g.get('roule') or g.get('ras')) else (): c = V(s * .040, -.112, .868); piece(f'pointe{s}', lambda P: smax(ell(P, c, (.040, .014, .036), rot('y', s * 28) @ rot('x', 22)), -.002 + s * -P[:, 0], .004), c - .06, c + .06, .0032, ch, None, 2500)
    # le bas
    mi = min(w, 1.)      # cuisses plus fines pour les minces, sinon les jambes se collent
    def pant(P):
        d = ell(P, (0, .008, .465), (.186 * w, .158 * w, .110))
        for k in (-1, 1): d = smin(d, boudin(P, [(k * .088 * w, .004, .43), (k * .100 * w, -.012, .28), (k * .102 * w, .010, .11)], [.112 * mi, .088 * mi, .080 * mi]) + .005 * lisse(.22, .12, P[:, 2]) * np.sin(P[:, 2] * 130 + 8 * P[:, 0]), .028)
        return smax(smax(d, .092 - P[:, 2], .008), P[:, 2] - .53, .01)
    def pw(v): c = lisse(.49, .29, v[:, 2]); q = lisse(.35, .20, v[:, 2]); r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * (1 - q) * r, 'tibia.R': c * q * r, 'cuisse.L': c * (1 - q) * (1 - r), 'tibia.L': c * q * (1 - r)}
    if g.get('jupe'):
        os_neuf('jupe', 'bassin', (0, .0, .46)); lier(lambda v: (lambda q: {'jupe': q, 'bassin': 1 - q})(lisse(.45, .33, v[:, 2])))
        zb = .235 if g['jupe'] != 'longue' else .150
        def ju(P): th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; r = np.interp(z, (zb - .015, .34, .46, .54), (.232, .215, .182, .150)).astype(F) + .009 * lisse(.46, .26, z) * np.sin(th * 10); e = np.hypot(P[:, 0] / w, P[:, 1] * 1.08) - r; return smax(smax(e, zb - z + .004 * np.sin(th * 10), .012), z - .54, .01) * .9
        piece('jupe', ju, lo[:2] + (zb - .055,), hi[:2] + (.6,), .0048, bas, None, 24000)
    else: lier(pw); piece('pantalon', pant, (-.30, -.25, .05), (.30, .25, .58), .0048, bas, None, 34000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k)
        if g.get('jupe'): lier(membre('cuisse.' + n, 'tibia.' + n, *J, .04)); tube('jambe' + n, J, [.070, .056, .046], pm, .0045, col=lambda v: {'c_peau': base(v, TE)}); lier('tibia.' + n); tube('chaussette' + n, [(J[2][0], .008, .085), (J[2][0], .002, .165)], [.052, .057], ch, .004, f2=lambda P, d: smax(d, P[:, 2] - .165, .008))
        lier('pied.' + n)
        if g.get('basket'): basket('bas' + n, (k * .105 * w, .062, 0), (k * .26, -1, 0), cuir, ch, ch, .235, .066, .80)
        else: sabot('sab' + n, (k * .105 * w, .050, 0), (k * .26, -1, 0), cuir, .215, .078, .080)
        if g.get('court'):      # manches courtes, avant-bras nus
            L = cote(A3, k); a, b, c = (np.array(x) for x in L); u = unit(c - b); ub = unit(b - a); e_ = a + (b - a) * .74; lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); tube('bras' + n, L, [.056, .050, .044], pm, .0045, col=lambda v: {'c_peau': base(v, TE)}); tube('manche' + n, [a, (a + b) / 2, b], [.076, .076, .078], haut, col=le_long(a, b) if rz else None, f2=lambda P, d: smax(d, (P - V(*e_)) @ V(*ub), .008)); tube('revers' + n, [e_ - ub * .010, e_ + ub * .010], [.080, .081], cote_, .0045, f2=lambda P, d: smax(d, np.abs((P - V(*e_)) @ V(*ub)) - .011, .006))
        else: u = bras(n, k, A3, [.074, .064, .054], haut, cote_, .05, .003)
        q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .016, vv, dd, (None, pm), (TE, CORNE), .35, .45, 1.10)
    lier(fondu('buste', 'tete', .87, .97)); tube('cou', [(0, .0, .85), (0, -.02, .99)], [.078, .082], pm, col=lambda v: {'c_peau': base(v, TE)})
    # la tête : ronde, un peu plus large que haute, sans rien de spectaculaire
    j, gr = g['joue'], g['groin']; GRO = ((0, -.243, .108), (.068 * gr, .028, .052 * gr), rot('x', -10)); CR = lambda P: ell(P, (0, .01, .165), (.196, .182, .180)); o = g['oreille']
    vols = [(CR, 0), (lambda P: ell(P, (-.092, -.066, .062), (.105 * j, .108, .086 * j)), .06), (lambda P: ell(P, (.092, -.066, .062), (.105 * j, .108, .086 * j)), .06), (lambda P: ell(P, (0, -.080, .005), (.090 * j, .095, .055)), .05), (lambda P: boudin(P, [(0, -.12, .098), (0, -.216, .104)], [.070 * gr, .056 * gr]), .04)]
    f = tete_porc(t, TE, pm, vols, GRO, (.023 * gr, -.271, .113, (.011, .030, .017)), ((.165, .01, .20), o, (.1, -1, .1), .165, .070, .35), '#DB7873', '#DF7F78', ((.125, -.150, .068), .064, '#E87468'), [(-.044, .016), (-.012, .006), (.022, .006), (.052, .018)], [.004, .007, .007, .004], '#8A3432', ((-.40, -.33, -.08), (.40, .24, .40)), .018, 45000)
    vt = lambda P: smin(smin(CR(P), smin(vols[1][0](P), vols[2][0](P), .06), .06), vols[3][0](P), .05)      # la tête sans les oreilles ni le groin
    lid = '#' + ''.join(f'{int(int(TE[i:i + 2], 16) * .93):02X}' for i in (1, 3, 5)); yeux([dict(c=(k * .066, -.138, .192), r=.053, pup=.47, paup=lid, mat=pm) for k in (-1, 1)], t); sourcils_os(t, .07, -.15, .262); pp = pp_(t); bb = dict(R=R0, t=t)
    for s in (-1, 1):
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .030, -.142, .258), (s * .070, -.136, .267), (s * .110, -.104, .256)], [.007, .010, .005], poil)
        if g.get('cils'):
            lier('paup.' + 'RL'[s > 0]); cx = V(s * .066, -.138, .192 - .14 * .053 + .003)
            for i, (a, l) in enumerate(((.65, .022), (1.05, .028))): d_ = V(s * np.sin(a), -np.cos(a), 0); p0 = cx + d_ * .058; pp(f'cil{s}{i}', [p0, p0 + d_ * l * .55 + V(0, 0, .003), p0 + d_ * l * .9 + V(0, 0, .012)], [.005, .0045, .002], uni('cil-n', '#2A1E1A', .5), .0025)
    lier('tete'); co = g['coiffe']; lo2, hi2 = (-.28, -.27, -.10), (.28, .28, .46)
    if g.get('lunettes'):
        mo = uni('monture-' + X_, g['lunettes'], .25, 0, 1.)
        for k in (-1, 1): c = V(k * .067, -.207, .190); piece(f'monture{k}', lambda P: np.hypot(np.hypot(P[:, 0] - c[0], P[:, 2] - c[2]) - .060, P[:, 1] - c[1] - .28 * np.maximum((P[:, 0] - c[0]) * k, 0)) - .0062, c - .09, c + .09, .003, mo, None, 8000, **bb); pp(f'branche{k}', [(k * .126, -.190, .194), (k * .186, -.090, .200), (k * .200, .0, .205)], [.0055, .005, .005], mo)
        pp('pont', [(-.010, -.207, .200), (0, -.213, .206), (.010, -.207, .200)], [.0055, .0055, .0055], mo)
    if g.get('moustache'):
        for s in (-1, 1): pp(f'moust{s}', [sur(f, (s * x, -.6, z), (0, 1, 0))[0] + V(0, -.004, 0) for x, z in ((.004, .040), (.045, .040), (.085, .024))], [.013, .017, .006], poil, .0032, f2=lambda P, d: d - .002 * np.sin(P[:, 0] * 260))
    if g.get('barbe'):      # courte et fournie, d'une oreille à l'autre, la bouche dégagée
        piece('barbe', lambda P: smax(smax(smax(vt(P) - .020 - .005 * np.abs(np.sin(P[:, 0] * 70 + 3 * np.sin(P[:, 2] * 40))), P[:, 2] - np.interp(np.abs(P[:, 0]), (0, .055, .10, .15, .185), (-.014, -.008, .022, .110, .190)).astype(F), .014), P[:, 1] - .045, .012), -.085 - P[:, 2], .02), lo2, hi2, .0040, poil, None, 26000, **bb)
        for s in (-1, 1): pp(f'moust{s}', [sur(f, (s * x, -.6, z), (0, 1, 0))[0] + V(0, -.004, 0) for x, z in ((.004, .042), (.045, .042), (.082, .026), (.098, -.004))], [.013, .018, .016, .010], poil, .0032)
    # la racine des cheveux : hauteur minimale selon la profondeur
    def calotte(y, z, e=.020, strie=.003, n=22, pole=(0, .03, .0), vers=(0, .1, 1)):      # les mèches rayonnent autour d'un axe : l'épi, le chignon ou l'élastique
        A = repere(vers, (1, .01, 0)); c = V(*pole)
        def f(P): q = (P - c) @ A; return smax(CR(P) - e - strie * np.abs(np.sin(np.arctan2(q[:, 0], q[:, 1]) * n / 2)) * lisse(.015, .09, np.hypot(q[:, 0], q[:, 1])), np.interp(P[:, 1], y, z).astype(F) - P[:, 2], .02)
        return f
    if co == 'raie':
        def ca(P): a = np.arctan2(P[:, 0] + .06, P[:, 2] - .10); front = -.055 - P[:, 1] - .9 * np.maximum(P[:, 2] - .29, 0); return smax(smax(CR(P) - .020 - .004 * np.sin(P[:, 1] * 95 + 2 * np.abs(a)), front, .02), np.interp(P[:, 1], (-.08, .0, .08, .2), (.27, .20, .09, .06)).astype(F) - P[:, 2], .02)
        piece('coiffe', ca, lo2, hi2, .0042, poil, None, 22000, **bb); pp('meche', [(-.085, .0, .345), (-.055, -.085, .336), (.030, -.128, .318), (.110, -.108, .290), (.165, -.055, .255)], [.028, .036, .038, .030, .010], poil, .0036, f2=lambda P, d: d - .0025 * np.sin((P[:, 2] - .5 * P[:, 1]) * 190)); pp('epi', [(-.04, .10, .335), (-.05, .115, .375), (-.075, .115, .392)], [.016, .011, .003], poil)
    elif co == 'couronne':      # le dessus du crâne est nu
        tf = [(V(.184 * np.sin(a), .010 - .172 * np.cos(a), .128 + .014 * np.sin(i * 2.1)), rot('z', np.degrees(a)) @ rot('x', -14)) for i, a in enumerate(np.radians(np.linspace(98, 262, 11)))]      # onze touffes d'une oreille à l'autre
        def ca(P):
            d = np.full(len(P), 9., F)
            for c, r_ in tf: d = smin(d, ell(P, c, (.040, .036, .074), r_), .010)
            return d
        piece('coiffe', ca, lo2, hi2, .0042, poil, None, 18000, **bb)
    elif co == 'chignon':
        ch_ = V(0, .085, .372); piece('coiffe', calotte((-.15, -.09, .0, .10), (.335, .285, .185, .03), .022, .005, 30, (0, .085, 0)), lo2, hi2, .0042, poil, None, 26000, **bb); piece('chignon', lambda P: ell(P, ch_, (.082, .080, .064)) - .005 * np.sin(np.arctan2(P[:, 0], P[:, 1] - ch_[1]) * 3 + np.hypot(P[:, 0], P[:, 1] - ch_[1]) * 130), ch_ - .11, ch_ + .11, .004, poil, None, 12000, **bb)
    elif co == 'queue':
        piece('coiffe', calotte((-.15, -.09, .0, .10), (.330, .275, .170, .03), .018, .004, 30, (.01, .06, .22), (.08, .32, .94)), lo2, hi2, .0042, poil, None, 26000, **bb); pp('frange', [(.02, -.110, .325), (-.070, -.150, .296), (-.140, -.112, .245), (-.182, -.060, .175)], [.022, .028, .022, .008], poil, .0036)
        os_neuf('meche', 'tete', V(.02, .110, .345) + t); pp('elastique', [(.016, .098, .322), (.024, .118, .362)], [.038, .036], uni('elastique', '#8C4A46', .6)); lier('meche')      # haute et un peu de côté : de face, on la voit
        pp('queue', [(.024, .116, .358), (.050, .150, .425), (.090, .220, .430), (.118, .272, .340), (.122, .285, .220), (.112, .272, .110), (.100, .262, .050)], [.030, .046, .058, .060, .052, .034, .007], poil, .004, f2=lambda P, d: d - .004 * np.sin(P[:, 0] * 150 + 8 * P[:, 2])); lier('tete')
    elif co == 'brosse':
        piece('coiffe', lambda P: smax(smax(smin(ell(P, (0, .012, .185), (.202, .190, .186)), CR(P) - .017, .01) - .0012 * np.sin(np.arctan2(P[:, 0], P[:, 1] - .03) * 46) * lisse(.03, .12, np.hypot(P[:, 0], P[:, 1] - .03)), np.interp(P[:, 1], (-.16, -.10, -.02, .03, .12), (.320, .285, .235, .120, .05)).astype(F) - P[:, 2], .012), P[:, 2] - .372, .03), lo2, hi2, .0042, poil, None, 26000, **bb)
    elif co == 'frange':
        piece('coiffe', calotte((-.12, -.05, .0, .10), (.300, .235, .150, .055), .024, .005, 26), lo2, hi2, .0042, poil, None, 26000, **bb)
        for i, (x0, x1, z1) in enumerate(((-.09, -.155, .225), (-.05, -.092, .272), (-.01, -.030, .268), (.035, .038, .276), (.080, .105, .264), (.11, .160, .222))): a = [(x, .01 - .182 * max(1 - (x / .196) ** 2 - ((z - .165) / .180) ** 2, 0) ** .5 - .010, z) for x, z in ((x0 * .8, .335), ((x0 + x1) / 2, .306 - 1.2 * x1 * x1), (x1, z1))]; pp(f'fr{i}', a, [.030, .031, .007], poil, .0036)
    elif co == 'bonnet':
        lai = pate('bonnet-' + X_, g['tricot'], rug=.95); rev = pate('revers-b-' + X_, tuple_(g['tricot'], .82), rug=.95); piece('coiffe', lambda P: smax(smax(CR(P) - .014 - .003 * np.sin(P[:, 0] * 120), .02 - P[:, 1] + .2 * (P[:, 2] - .2), .02), np.interp(P[:, 1], (.0, .08, .2), (.16, .06, .03)).astype(F) - P[:, 2], .02), lo2, hi2, .0044, poil, None, 16000, **bb)
        zc = lambda P: P[:, 2] - .270 + .34 * P[:, 1]; cot = lambda P: np.sin(np.arctan2(P[:, 0], P[:, 1] - .02) * 34) * lisse(.03, .10, np.hypot(P[:, 0], P[:, 1] - .02)); piece('casq', lambda P: smax(smin(CR(P) - .022, ell(P, (0, .045, .320), (.135, .130, .100)), .06) - .0035 * cot(P), -zc(P), .012), lo2, hi2, .0042, lai, None, 30000, **bb); piece('revers-b', lambda P: smax(CR(P) - .036 - .004 * cot(P), np.abs(zc(P) - .012) - .030, .014), lo2, hi2, .0042, rev, None, 22000, **bb)
    elif co == 'longs':      # raie au milieu, longs jusqu'aux omoplates
        def ca(P):
            r = smin(ell(P, (0, .030, .160), (.226, .200, .208)), ell(P, (0, .118, -.010), (.178, .070, .190)), .06); th = np.arctan2(P[:, 0], -(P[:, 1] - .03)); visage = np.maximum(np.abs(P[:, 0]) - np.interp(P[:, 2], (-.10, .10, .22, .33), (.178, .172, .140, .030)).astype(F), P[:, 1] + .030)
            d = r - .006 * np.abs(np.sin(th * 9 + .8 * np.sin(P[:, 2] * 14))) + .003 + .010 * np.exp(-(P[:, 0] / .009) ** 2) * lisse(.27, .31, P[:, 2]); return smax(smax(d, -visage, .025), -.165 - P[:, 2] + .05 * np.maximum(-P[:, 1], 0), .02)
        piece('coiffe', ca, (-.28, -.27, -.23), hi2, .0044, poil, None, 36000, **bb)
    elif co == 'arriere':      # peignés en arrière, les tempes dégarnies
        piece('coiffe', calotte((-.13, -.07, .0, .10), (.345, .300, .165, .045), .018, .003, 40, (0, .16, .10), (0, .75, .66)), lo2, hi2, .0042, poil, None, 26000, **bb)
        mx = [[(x * .85, -.112 + 1.4 * x * x, .322 - 1.6 * x * x), (x * .95, -.075, .352 - 1.5 * x * x), (x * 1.05, .010, .352 - 1.5 * x * x), (x, .110, .300 - 1.3 * x * x)] for x in (-.115, -.077, -.038, .0, .038, .077, .115)]
        def va(P):
            d = np.full(len(P), 9., F)
            for q in mx: d = smin(d, boudin(P, q, [.014, .027, .027, .010]), .016)
            return d - .0018 * np.sin(P[:, 0] * 330)
        piece('vague', va, (-.2, -.2, .2), (.2, .2, .42), .0040, poil, None, 20000, **bb)
    elif co == 'foulard':      # noué sous le menton ; les oreilles dépassent
        tis = pate('foulard-' + X_, g['tricot'], rug=.8, pois=('#D9CDB4', .050)); qp = lambda v: {'q': v - V(*t)}
        def fo(P): v_ = (np.sqrt((P[:, 0] / .172) ** 2 + ((P[:, 2] - .128) / .166) ** 2 + 1e-6) - 1) * .17; return smax(vt(P) - .020 - .003 * np.sin(P[:, 2] * 34 + 40 * P[:, 1]) * lisse(.0, .1, P[:, 1]), -np.maximum(v_, P[:, 1] + .015), .012)
        piece('coiffe', fo, lo2, hi2, .0042, tis, qp, 34000, **bb); piece('pointe-f', lambda P: smax(ell(P, (0, .175, -.010), (.120, .030, .110), rot('x', -8)), -.10 + 1.1 * np.abs(P[:, 0]) - P[:, 2] * 1.0, .012), (-.2, .08, -.18), (.2, .28, .16), .0042, tis, qp, 9000, **bb)
        c0 = V(0, -.150, -.058); piece('noeud-f', lambda P: ell(P, c0, (.026, .022, .022)), c0 - .05, c0 + .05, .003, tis, qp, 2500, **bb)
        for s in (-1, 1): pp(f'pan{s}', [c0 + V(s * .010, -.004, .0), c0 + V(s * .036, -.016, -.022), c0 + V(s * .056, -.014, -.064)], [.012, .022, .015], tis, .0032, col=qp)
    elif co == 'couettes':
        el = uni('elastique-' + X_, '#C9A24A', .5); cal = calotte((-.15, -.09, .0, .10), (.318, .270, .170, .04), .020, .004, 26, (0, .02, 0)); piece('coiffe', lambda P: cal(P) + .010 * np.exp(-(P[:, 0] / .009) ** 2), lo2, hi2, .0042, poil, None, 26000, **bb)
        for i, (x0, x1, z1) in enumerate(((-.03, -.120, .262), (-.01, -.060, .276), (.02, .066, .274), (.04, .125, .258))): pp(f'fr{i}', [(x, .01 - .182 * max(1 - (x / .196) ** 2 - ((z - .165) / .180) ** 2, 0) ** .5 - .008, z) for x, z in ((x0, .330), ((x0 + x1) / 2, .306), (x1, z1))], [.022, .028, .008], poil, .0036)
        for s, o_ in ((-1, 'R'), (1, 'L')): pp(f'elast{s}', [(s * .176, .092, .235), (s * .200, .100, .246)], [.030, .029], el); pp(f'couette{s}', [(s * .196, .098, .246), (s * .245, .110, .246), (s * .268, .112, .170), (s * .262, .100, .080), (s * .272, .092, .030)], [.026, .044, .050, .036, .006], poil, .004, f2=lambda P, d: d - .004 * np.sin(P[:, 1] * 150 + 8 * P[:, 2]))
    elif co == 'boucles':
        i = np.arange(150) + .5; ph = np.arccos(1 - 2 * i / 150); th = np.pi * (1 + 5 ** .5) * i; C_ = np.stack([np.cos(th) * np.sin(ph) * .200, .012 + np.sin(th) * np.sin(ph) * .186, .170 + np.cos(ph) * .190], 1); C_ = C_[C_[:, 2] > np.interp(C_[:, 1], (-.13, -.06, .0, .08), (.335, .265, .170, .02))]
        def ca(P):
            d = smax(CR(P) - .012, np.interp(P[:, 1], (-.13, -.06, .0, .08), (.320, .255, .165, .02)).astype(F) - P[:, 2], .02)
            for a, c in enumerate(C_): d = smin(d, boule(P, V(*c), .036 + .006 * np.sin(a * 2.4)), .010)
            return d
        piece('coiffe', ca, lo2, hi2, .0044, poil, None, 40000, **bb)
    elif co == 'carre':
        def ca(P):
            r = ell(P, (0, .030, .150), (.232, .205, .215)); th = np.arctan2(P[:, 0], -(P[:, 1] - .03)); visage = np.maximum(np.abs(P[:, 0]) - np.interp(P[:, 2], (-.05, .10, .22, .30), (.165, .172, .150, .090)).astype(F), np.maximum(P[:, 1] + .045, P[:, 2] - .290 - .10 * P[:, 0])); d = r - .006 * np.abs(np.sin(th * 9 + 6 * P[:, 2])) ** .8 * lisse(.350, .275, P[:, 2]) + .003 + .012 * np.exp(-((P[:, 0] - .055 + .02 * P[:, 1]) / .010) ** 2) * lisse(.27, .31, P[:, 2])
            return smax(smax(d, -visage, .025), -.020 + .02 * np.cos(th) - P[:, 2], .025)
        piece('coiffe', ca, lo2, hi2, .0044, poil, None, 34000, **bb); pp('barrette', [(.150, -.105, .275), (.186, -.070, .245)], [.012, .012], uni('barrette', '#D9B25A', .35, 0, .6), .0028)
    else:
        tw = pate('casquette-n', '#6E6A5E', rug=.95); piece('coiffe', lambda P: smax(smax(CR(P) - .014 - .003 * np.sin(P[:, 0] * 120), .02 - P[:, 1] + .2 * (P[:, 2] - .2), .02), np.interp(P[:, 1], (.0, .08, .2), (.18, .08, .05)).astype(F) - P[:, 2], .02), lo2, hi2, .0044, poil, None, 16000, **bb)
        cc = lambda P: P[:, 2] - .262 - .18 * P[:, 1]; piece('casq', lambda P: smax(smin(CR(P) - .024, ell(P, (0, -.012, .312), (.232, .226, .068), rot('x', 10)), .035), -cc(P), .012), lo2, hi2, .0044, tw, None, 24000, **bb); piece('visiere', lambda P: smax(ell(P, (0, -.165, .262), (.140, .105, .016), rot('x', 14)), P[:, 1] + .06, .01), lo2, hi2, .0038, tw, None, 7000, **bb); pp('bouton-c', [(0, .02, .376), (0, .02, .386)], [.014, .010], tw)
def tuple_(h, k): return '#' + ''.join(f'{int(int(h[i:i + 2], 16) * k):02X}' for i in (1, 3, 5))
ASSISES = {n: ([('coiffe', 'tete')] if g['coiffe'] != 'couronne' else []) + ([('casq', 'tete')] if g['coiffe'] in ('casquette', 'bonnet') else []) for n, g in GENS.items()}
PERSOS.clear(); PERSOS.update({n: (lambda n=n: neutre(n)) for n in GENS})
def a_la_taille(nom): k = GENS[nom].get('taille', 1.); a = fabriquer(nom); a.scale = (k, k, k)
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); a_la_taille(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
