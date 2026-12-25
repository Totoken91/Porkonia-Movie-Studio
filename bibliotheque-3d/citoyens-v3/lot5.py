"""Les neutres : des gens ordinaires pour remplir les scènes sans voler la vedette. Un seul corps moyen, des couleurs sourdes, des variantes.
python lot5.py nom sortie.blend     (FIN=1.6 pour un essai rapide) ; un nouveau voisin = une ligne de plus dans GENS"""
from lot4 import *
GENS = dict(
    voisin=dict(peau='#F1B3A2', haut='#7F8C6B', bas='#5B5247', chemise='#E9E3D3', coiffe='raie', poil='#6B4630', large=1.0, joue=1.0, groin=1.0, oreille=(.88, .0, .48), chaussure='#4A2F24'),
    voisine=dict(peau='#F3BCAC', haut='#8A9BB0', bas='#6F5F6E', chemise='#EFE7D8', coiffe='carre', poil='#7A5236', large=.94, joue=.94, groin=.90, oreille=(.95, .0, .22), jupe=True, chaussure='#5E3A30', cils=True),
    passant=dict(peau='#E6A594', haut='#8C7355', bas='#4C5566', chemise='#C9D0D2', coiffe='casquette', poil='#4A3830', large=1.08, joue=1.08, groin=1.08, oreille=(.92, .0, -.15), veste=True, chaussure='#3A2A24'))
def neutre(nom):
    g = GENS[nom]; TE = g['peau']; w = g['large']; X_ = nom[:3] + nom[-1]; t = V(0, -.03, .93); A3 = ((.160 * w, .0, .845), (.262 * w, .025, .655), (.300 * w, -.045, .485)); J3 = ((.085 * w, .0, .44), (.098 * w, -.020, .275), (.102 * w, .012, .105)); corps(*A3, *J3, .46, .60, (0, -.01, .90)); TR = fondu('bassin', 'buste', .46, .70)
    pm = peau_mat(X_); haut = pate('haut-' + X_, g['haut'], rug=.85); cote_ = pate('cote-' + X_, tuple_(g['haut'], .80), rug=.85); bas = pate('bas-' + X_, g['bas'], rug=.8); ch = pate('chemise-' + X_, g['chemise']); cuir = pate('cuir-' + X_, g['chaussure'], rug=.4); poil = pate('poil-' + X_, g['poil'], rug=.65); bt = uni('bouton-' + X_, '#3A302A', .35, 0, .5)
    # le tronc : épaules tombantes, petit ventre ; ni sphère, ni planche
    T = lambda P: smin(ell(P, (0, .012, .795), (.160 * w, .120, .125)), ell(P, (0, -.018 - .02 * (w - 1), .610), (.188 * w, .165 * w, .165)), .10); lo, hi = (-.34, -.30, .30), (.34, .30, 1.0); lier(TR)
    f_h = lambda P: smax(T(P) - .012 - .004 * np.sin(P[:, 2] * 80 + 9 * np.abs(P[:, 0])) * lisse(.60, .50, P[:, 2]) * lisse(.0, .10, np.abs(P[:, 0])), .475 - P[:, 2], .012)
    if g.get('veste'):      # une veste ouverte sur la chemise
        piece('chemise', lambda P: smax(T(P) - .002, .47 - P[:, 2], .01), lo, hi, .0048, ch, None, 14000); ouv = lambda P: .028 + .30 * np.clip(P[:, 2] - .74, 0, 1) + .16 * np.clip(.56 - P[:, 2], 0, 1)
        f_v = lambda P: smax(smax(T(P) - .020, -np.maximum(np.abs(P[:, 0]) - ouv(P), P[:, 1]), .012), .425 - P[:, 2] + .06 * P[:, 1], .012); piece('veste', f_v, lo, hi, .0048, haut, None, 26000)
        piece('col-v', lambda P: smax(T(P) - .030, np.maximum(np.maximum(np.abs(np.abs(P[:, 0]) - ouv(P) - .020) - .022, P[:, 1] + .01), .70 - P[:, 2]), .008), lo, hi, .0045, cote_, None, 9000)
        for i, z in enumerate((.55, .63, .71)): p, n = sur(T, (0, -.7, z), (0, 1, 0)); bouton(f'b{i}', p, n, .010, bt)
        for s in (-1, 1): piece(f'poche{s}', lambda P: smax(f_v(P) - .007, np.maximum(np.maximum(np.abs(s * P[:, 0] - .125 * w) - .042, np.abs(P[:, 2] - .535) - .013), P[:, 1]), .006), lo, hi, .0042, cote_, None, 4000)
    else:
        piece('pull', f_h, lo, hi, .0048, haut, None, 26000); piece('cote-b', lambda P: smax(T(P) - .020 - .0025 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 44), np.abs(P[:, 2] - .490) - .024, .008), lo, hi, .0042, cote_, None, 14000)
        if g.get('jupe'):      # un gilet boutonné
            piece('patte', lambda P: smax(T(P) - .018, np.maximum(np.maximum(np.abs(P[:, 0]) - .015, P[:, 1]), P[:, 2] - .86), .005), lo, hi, .0042, cote_, None, 5000)
            for i, z in enumerate((.53, .60, .67, .74, .81)): p, n = sur(T, (0, -.7, z), (0, 1, 0)); bouton(f'b{i}', p + n * .017, n, .010, ch)
    lier('buste'); piece('col', lambda P: smax(np.abs(np.hypot(P[:, 0], P[:, 1] + .006) - .092 - .10 * np.clip(.905 - P[:, 2], 0, 1)) - .010, np.abs(P[:, 2] - .895 - .16 * P[:, 1]) - .030, .008), (-.2, -.2, .80), (.2, .2, 1.0), .004, ch, None, 9000)
    for s in (-1, 1): c = V(s * .040, -.112, .868); piece(f'pointe{s}', lambda P: smax(ell(P, c, (.040, .014, .036), rot('y', s * 28) @ rot('x', 22)), -.002 + s * -P[:, 0], .004), c - .06, c + .06, .0032, ch, None, 2500)
    # le bas
    def pant(P):
        d = ell(P, (0, .008, .465), (.186 * w, .158 * w, .110))
        for k in (-1, 1): d = smin(d, boudin(P, [(k * .088 * w, .004, .43), (k * .100 * w, -.012, .28), (k * .102 * w, .010, .11)], [.112, .088, .080]) + .005 * lisse(.22, .12, P[:, 2]) * np.sin(P[:, 2] * 130 + 8 * P[:, 0]), .028)
        return smax(smax(d, .092 - P[:, 2], .008), P[:, 2] - .53, .01)
    def pw(v): c = lisse(.49, .29, v[:, 2]); q = lisse(.35, .20, v[:, 2]); r = lisse(.012, -.012, v[:, 0]); return {'bassin': 1 - c, 'cuisse.R': c * (1 - q) * r, 'tibia.R': c * q * r, 'cuisse.L': c * (1 - q) * (1 - r), 'tibia.L': c * q * (1 - r)}
    if g.get('jupe'):
        os_neuf('jupe', 'bassin', (0, .0, .46)); lier(lambda v: (lambda q: {'jupe': q, 'bassin': 1 - q})(lisse(.45, .33, v[:, 2])))
        def ju(P): th = np.arctan2(P[:, 0], -P[:, 1]); z = P[:, 2]; r = np.interp(z, (.22, .34, .46, .54), (.232, .215, .182, .150)).astype(F) + .009 * lisse(.46, .26, z) * np.sin(th * 10); e = np.hypot(P[:, 0] / w, P[:, 1] * 1.08) - r; return smax(smax(e, .235 - z + .004 * np.sin(th * 10), .012), z - .54, .01) * .9
        piece('jupe', ju, lo[:2] + (.18,), hi[:2] + (.6,), .0048, bas, None, 24000)
    else: lier(pw); piece('pantalon', pant, (-.30, -.25, .05), (.30, .25, .58), .0048, bas, None, 34000)
    for n, k in (('R', -1), ('L', 1)):
        J = cote(J3, k)
        if g.get('jupe'): lier(membre('cuisse.' + n, 'tibia.' + n, *J, .04)); tube('jambe' + n, J, [.070, .056, .046], pm, .0045, col=lambda v: {'c_peau': base(v, TE)}); lier('tibia.' + n); tube('chaussette' + n, [(J[2][0], .008, .085), (J[2][0], .002, .165)], [.052, .057], ch, .004, f2=lambda P, d: smax(d, P[:, 2] - .165, .008))
        lier('pied.' + n); sabot('sab' + n, (k * .105 * w, .050, 0), (k * .26, -1, 0), cuir, .215, .078, .080)
        u = bras(n, k, A3, [.074, .064, .054], haut, cote_, .05, .003); q, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q + u * .016, vv, dd, (None, pm), (TE, CORNE), .35, .45, 1.10)
    lier(fondu('buste', 'tete', .87, .97)); tube('cou', [(0, .0, .85), (0, -.02, .99)], [.078, .082], pm, col=lambda v: {'c_peau': base(v, TE)})
    # la tête : ronde, un peu plus large que haute, sans rien de spectaculaire
    j, gr = g['joue'], g['groin']; GRO = ((0, -.243, .108), (.068 * gr, .028, .052 * gr), rot('x', -10)); CR = lambda P: ell(P, (0, .01, .165), (.196, .182, .180)); o = g['oreille']
    vols = [(CR, 0), (lambda P: ell(P, (-.092, -.066, .062), (.105 * j, .108, .086 * j)), .06), (lambda P: ell(P, (.092, -.066, .062), (.105 * j, .108, .086 * j)), .06), (lambda P: ell(P, (0, -.080, .005), (.090 * j, .095, .055)), .05), (lambda P: boudin(P, [(0, -.12, .098), (0, -.216, .104)], [.070 * gr, .056 * gr]), .04)]
    f = tete_porc(t, TE, pm, vols, GRO, (.023 * gr, -.271, .113, (.011, .030, .017)), ((.165, .01, .20), o, (.1, -1, .1), .165, .070, .35), '#DB7873', '#DF7F78', ((.125, -.150, .068), .064, '#E87468'), [(-.044, .016), (-.012, .006), (.022, .006), (.052, .018)], [.004, .007, .007, .004], '#8A3432', ((-.40, -.33, -.08), (.40, .24, .40)), .018, 45000)
    lid = '#' + ''.join(f'{int(int(TE[i:i + 2], 16) * .93):02X}' for i in (1, 3, 5)); yeux([dict(c=(k * .066, -.138, .192), r=.053, pup=.47, paup=lid, mat=pm) for k in (-1, 1)], t); sourcils_os(t, .07, -.15, .262); pp = pp_(t); bb = dict(R=R0, t=t)
    for s in (-1, 1):
        lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', [(s * .030, -.142, .258), (s * .070, -.136, .267), (s * .110, -.104, .256)], [.007, .010, .005], poil)
        if g.get('cils'):
            lier('paup.' + 'RL'[s > 0]); cx = V(s * .066, -.138, .192 - .14 * .053 + .003)
            for i, (a, l) in enumerate(((.65, .022), (1.05, .028))): d_ = V(s * np.sin(a), -np.cos(a), 0); p0 = cx + d_ * .058; pp(f'cil{s}{i}', [p0, p0 + d_ * l * .55 + V(0, 0, .003), p0 + d_ * l * .9 + V(0, 0, .012)], [.005, .0045, .002], uni('cil-n', '#2A1E1A', .5), .0025)
    lier('tete'); co = g['coiffe']; lo2, hi2 = (-.28, -.27, -.10), (.28, .28, .44)
    if co == 'raie':
        def ca(P): a = np.arctan2(P[:, 0] + .06, P[:, 2] - .10); front = -.055 - P[:, 1] - .9 * np.maximum(P[:, 2] - .29, 0); return smax(smax(CR(P) - .020 - .004 * np.sin(P[:, 1] * 95 + 2 * np.abs(a)), front, .02), np.interp(P[:, 1], (-.08, .0, .08, .2), (.27, .20, .09, .06)).astype(F) - P[:, 2], .02)
        piece('coiffe', ca, lo2, hi2, .0042, poil, None, 22000, **bb); pp('meche', [(-.085, .0, .345), (-.055, -.085, .336), (.030, -.128, .318), (.110, -.108, .290), (.165, -.055, .255)], [.028, .036, .038, .030, .010], poil, .0036, f2=lambda P, d: d - .0025 * np.sin((P[:, 2] - .5 * P[:, 1]) * 190)); pp('epi', [(-.04, .10, .335), (-.05, .115, .375), (-.075, .115, .392)], [.016, .011, .003], poil)
    elif co == 'carre':
        def ca(P):
            r = ell(P, (0, .030, .150), (.232, .205, .215)); th = np.arctan2(P[:, 0], -(P[:, 1] - .03)); visage = np.maximum(np.abs(P[:, 0]) - np.interp(P[:, 2], (-.05, .10, .22, .30), (.165, .172, .150, .090)).astype(F), np.maximum(P[:, 1] + .045, P[:, 2] - .290 - .10 * P[:, 0])); d = r - .006 * np.abs(np.sin(th * 9 + 6 * P[:, 2])) ** .8 * lisse(.350, .275, P[:, 2]) + .003 + .012 * np.exp(-((P[:, 0] - .055 + .02 * P[:, 1]) / .010) ** 2) * lisse(.27, .31, P[:, 2])
            return smax(smax(d, -visage, .025), -.020 + .02 * np.cos(th) - P[:, 2], .025)
        piece('coiffe', ca, lo2, hi2, .0044, poil, None, 34000, **bb); pp('barrette', [(.150, -.105, .275), (.186, -.070, .245)], [.012, .012], uni('barrette', '#D9B25A', .35, 0, .6), .0028)
    else:
        tw = pate('casquette-n', '#6E6A5E', rug=.95); piece('coiffe', lambda P: smax(smax(CR(P) - .014 - .003 * np.sin(P[:, 0] * 120), .02 - P[:, 1] + .2 * (P[:, 2] - .2), .02), np.interp(P[:, 1], (.0, .08, .2), (.18, .08, .05)).astype(F) - P[:, 2], .02), lo2, hi2, .0044, poil, None, 16000, **bb)
        cc = lambda P: P[:, 2] - .262 - .18 * P[:, 1]; piece('casq', lambda P: smax(smin(CR(P) - .024, ell(P, (0, -.012, .312), (.232, .226, .068), rot('x', 10)), .035), -cc(P), .012), lo2, hi2, .0044, tw, None, 24000, **bb); piece('visiere', lambda P: smax(ell(P, (0, -.165, .262), (.140, .105, .016), rot('x', 14)), P[:, 1] + .06, .01), lo2, hi2, .0038, tw, None, 7000, **bb); pp('bouton-c', [(0, .02, .376), (0, .02, .386)], [.014, .010], tw)
def tuple_(h, k): return '#' + ''.join(f'{int(int(h[i:i + 2], 16) * k):02X}' for i in (1, 3, 5))
ASSISES = {n: [('coiffe', 'tete')] + ([('casq', 'tete')] if g['coiffe'] == 'casquette' else []) for n, g in GENS.items()}
PERSOS.clear(); PERSOS.update({n: (lambda n=n: neutre(n)) for n in GENS})
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
