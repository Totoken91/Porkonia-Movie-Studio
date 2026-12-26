"""Les Ranga Boyz en porko-citoyens : Kevin Ranga et ses six danseurs, un groupe de K-pop. Même corps, même visage, même costume de satin pailleté ;
chacun a sa couleur, ses lentilles et sa coupe (voir ranga_mesures.py).   python ranga_boyz.py ranga_rose sortie.blend"""
from historiques import *
from ranga_mesures import BOYZ

def boy(nom):
    """Le moule commun : épaules nettes, taille fine, jambes longues."""
    B = BOYZ[nom]; zo, zv, zt = B['z']; t = V(0, -.05, zt); A3, J3 = (B['S'], B['C'], B['P']), B['J']; sx, _, zs = B['S']; rs = B['rs']; zh = J3[0][2]; corps(*A3, *J3, zh + .04, zh + .45 * (zs - zh), (0, -.02, zt - .04)); TR = fondu('bassin', 'buste', zh + .02, zh + .75 * (zs - zh)); lier(TR)
    TE = B['peau']; pm = peau_mat(nom); sat = paillettes('satin-' + nom, B['costume']); rev = pate('revers-' + nom, B['revers'], rug=.32, coat=.35, grain=.3); blanc = pate('chemise-' + nom, '#F7F3EA', rug=.65); noir = pate('cravate-' + nom, '#17151B', rug=.35, coat=.2); or_ = uni('or-' + nom, '#EDB94C', .2, 1.); corne = uni('sabot-' + nom, '#1B1517', .16, 0, 1.); chev = pate('cheveux-' + nom, attr='c_peau', rug=.40, coat=.25, grain=.5); so = pate('sourcil-' + nom, B['sourcil'], rug=.6)
    # la veste croisée, fermée haut, sur chemise blanche et cravate noire
    def E_(P):
        d = boudin(P, [(-sx, .01, zs - .01), (0, .012, zs + .012), (sx, .01, zs - .01)], [rs, rs * 1.12, rs])
        for c, r in B['vol']: d = smin(d, ell(P, c, r), .075)
        return d
    m = max(r[0] for _, r in B['vol']); my = max(r[1] for _, r in B['vol']); lo, hi = (-m - .16, -my - .14, zo - .08), (m + .16, my + .14, zs + .18); w = min(.070, sx * .42)
    ou = lambda P: (w * np.clip((P[:, 2] - zv) / (zs + .03 - zv), 0, 1.3) ** .85 - .004).astype(F); fr = lambda P: smax(smax(smax(E_(P) - .020, zo - P[:, 2] + .10 * np.maximum(.05 - np.abs(P[:, 0]), 0), .012), -(E_(P) - .001), .004), -np.maximum(np.abs(P[:, 0]) - ou(P), np.maximum(P[:, 1], zv - P[:, 2])), .008)
    def ep(v): a = lisse(sx * .85, sx * 1.35, np.abs(v[:, 0])) * lisse(zs - .15, zs - .02, v[:, 2]) * .7; b = TR(v); return {'bassin': b['bassin'] * (1 - a), 'buste': b['buste'] * (1 - a), 'bras.R': a * (v[:, 0] < 0), 'bras.L': a * (v[:, 0] > 0)}
    plig = lambda P: .0022 * np.sin(P[:, 2] * 85 + 9 * np.abs(P[:, 0]) + 5 * P[:, 1]) * lisse(zv, zo + .04, P[:, 2]) * lisse(.04, .12, np.abs(P[:, 0]))
    lier(ep); piece('veste', lambda P: fr(P) - plig(P), lo, hi, .0052, sat, None, 90000); lier(TR)
    piece('plastron', lambda P: smax(E_(P) - .007, np.maximum(np.maximum(np.abs(P[:, 0]) - ou(P) - .016, P[:, 1]), zv - .02 - P[:, 2]), .004), lo, hi, .0044, blanc, None, 9000)
    lc = min(1., sx / .20)
    for s in (-1, 1):
        def rv(P, s=s): x = s * P[:, 0] - ou(P); h = (P[:, 2] - zv) / (zs - zv); l = (.012 + .046 * lisse(-.05, .72, h)) * lc; return smax(smax(smax(E_(P) - .031, np.maximum(np.abs(x - l * .5) - l * .55, np.maximum(P[:, 1] - .0, np.maximum(-.06 - h, h - 1.12))), .006), -(E_(P) - .010), .003), -np.maximum(np.abs(h - .78 + 2.2 * (x - .02)) - .022, .020 * lc - x), .003)
        piece(f'revers{s}', rv, lo, hi, .0038, rev, None, 12000)
    f = min(1.2, m / .20)
    for s in (-1, 1):
        for i in (0, 1): p, n = sur(fr, (s * .042 * f, -.8, zv - (.045 + .075 * i) * min(1.1, (zv - zo) / .22)), (0, 1, 0)); bouton(f'b{s}{i}', p, n, .013 * f ** .5, or_)
    lier('buste'); cr = lambda P: smax(smax(E_(P) - .015, np.maximum(np.abs(P[:, 0]) - np.interp(P[:, 2], (zv - .02, zv + .03, zs - .01, zs + .03), (.019, .022, .011, .010)).astype(F), P[:, 1]), .005), np.maximum(zv - .02 - P[:, 2], P[:, 2] - zs - .03), .004); piece('cravate', cr, lo, hi, .0034, noir, None, 6000)
    zc = zs + rs * .98; yc = -.004; piece('col', lambda P: smax(smax(np.abs(np.hypot(P[:, 0], P[:, 1] - yc) - .073) - .0075, np.abs(P[:, 2] - zc - .20 * P[:, 1]) - .030 - .22 * np.maximum(-P[:, 1] - .045, 0), .006), -np.maximum(np.abs(P[:, 0]) - .004 - .25 * np.maximum(P[:, 2] - zc + .02, 0), P[:, 1]), .005), (-.13, -.14, zc - .10), (.13, .13, zc + .09), .0034, blanc, None, 10000)
    k_ = sur(E_, (0, -.8, zs + .028), (0, 1, 0))[0] if zs + .028 < zc else V(0, -.08, zc); k_ = V(0, min(k_[1] - .006, -.080), zs + .030); piece('noeud', lambda P: smax(ell(P, k_, (.019, .015, .022)), P[:, 2] - k_[2] - .016, .004), k_ - .05, k_ + .05, .0028, noir, None, 2000)
    lier(fondu('buste', 'tete', zc - .01, zt + .02)); tube('cou', [(0, .0, zs), (0, -.004, (zs + zt) / 2 + .01), (0, -.035, zt + .05)], [.064, .055, .060], pm, .004, col=lambda v: {'c_peau': base(v, TE)})
    # le pantalon assorti, les sabots vernis
    lier(poids_jambes(zh + .01, J3[1][2] + .01)); (hx, hy, hz), kn, ch = J3; r = B['jr']; jb = jean([B['hanche']], [(hx, hy - .004, hz), (kn[0], kn[1] + .004, kn[2] + .01), ((kn[0] + ch[0]) / 2, 0, (kn[2] + ch[2]) / 2), (ch[0], ch[1], .078)], r, .060); q = m + .10
    piece('pantalon', lambda P: jb(P) - .0026 * np.sin(P[:, 2] * 105 + 11 * P[:, 0]) * lisse(kn[2] * .7, .11, P[:, 2]), (-q, -my - .06, .03), (q, my + .08, B['hanche'][0][2] + B['hanche'][1][2] + .05), .0052, sat, None, 60000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); L_, W_, H_ = B['sab']; sabot('sab' + n, (k * ch[0], .040, .0), (k * .26, -1, 0), corne, L_, W_, H_); tube('chaus' + n, [(k * ch[0], .015, max(.045, W_ * .62 + .006)), (k * ch[0], .015, .105)], [W_ * .62, W_ * .60], blanc, .004)
        L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); R = B['bras']; lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); tube('manche' + n, L, R, sat, f2=lambda P, d: d - plis(P, L, np.linalg.norm(np.subtract(L[1], L[0])), .07, .0034), cible=60000)
        lier('avant_bras.' + n); tube('manchette' + n, [b - u * .03, b + u * (R[2] * .55)], [R[2] * .93, R[2] * .90], blanc, .0038, f2=lambda P, d: smax(d, (P - b) @ V(*u) - R[2] * .72, .006)); e = unit(np.cross(u, (1, 0, 0))) * -1; bouton('bm' + n, b + u * R[2] * .45 + e * R[2] * .93, e, .008, or_)
        q_, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q_ + u * R[2] * .55, vv, dd, (None, pm), (TE, '#3A2220'), .45, .45, B['main'])
    tete_boy(nom, B, t, pm, chev, so, or_)

def yeux_idole(B, t, ex, ey, ez, er, pm):
    """De grands yeux de scène : lentilles de couleur, trait d'eye-liner relevé, fard assorti au costume, deux éclats. Mêmes os que pate.yeux."""
    m = X.M('iris-' + B['coupe']); a, h = m.attr('a'), m.attr('h'); deg = lambda p, q=.02: m.rampe(a, (p - q, 1.), (p + q, 0.)); iris = m.mel(h, lin(B['iris'][0]), lin(B['iris'][1])); c = m.mel(deg(.78), lin('#FBF8F2'), tuple(x * .30 for x in lin(B['iris'][0]))); c = m.mel(deg(.69, .03), c, iris); c = m.mel(deg(.36, .03), c, lin('#0C080A')); m.met(m.b, Base_Color=c, Roughness=.12, Coat_Weight=1., Coat_Roughness=.02)
    ecl = X.M('eclat'); ecl.met(ecl.b, Base_Color=(1, 1, 1), Emission_Color=(1, 1, 1), Emission_Strength=1.6); k = dict(R=np.eye(3), t=t); noir = '#1A0F12'
    for n, s in (('R', -1), ('L', 1)):
        c = V(s * ex, ey, ez); r = er; os_neuf('oeil.' + n, 'tete', c + V(*t)); os_neuf('paup.' + n, 'tete', c + V(*t)); lier('oeil.' + n)
        def att(v, c=c): u = (v - c) / r; u /= np.linalg.norm(u, axis=1, keepdims=True); return {'a': np.arccos(np.clip(-u[:, 1], -1, 1)), 'h': np.clip(.42 - u[:, 2] * 1.05, 0, 1)}
        piece('oeil' + n, lambda P: boule(P, c, r), c - r - .01, c + r + .01, .0020, m.m, att, 24000, **k)
        for i, (x, z, q) in enumerate(((-.24, .32, .155), (.26, -.24, .075))): e = c + unit((x, -1, z)) * r * .985; q = q * r; piece(f'eclat{i}{n}', lambda P: boule(P, e, q), e - q * 1.4, e + q * 1.4, q / 6, ecl.m, None, 1500, **k)
        bord = lambda P: -.14 * r + .20 * s * (P[:, 0] - c[0]) - (P[:, 2] - c[2])      # la paupière monte vers la tempe
        fard = lambda v: {'c_peau': blend(blend(base(v, B['peau']), .75 * lisse(-.050, -.008, bord(v)), B['fard']), lisse(-.0095, -.0070, bord(v)), noir)}
        lier('paup.' + n); piece('paup' + n, lambda P: smax(smax(boule(P, c, r + .0055), -boule(P, c, r - .002), .002), bord(P), .004), c - r - .02, c + r + .02, .0022, pm, fard, 16000, **k)
        w = [c + unit((s * np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b))) * (r + d) for a, b, d in ((.95, .06, .004), (1.25, .13, .006), (1.50, .24, .012))]; tube('cil' + n, w, [.0040, .0042, .0012], uni('liner', noir, .45), .0020, R=np.eye(3), t=t)
        lier('tete'); piece('bas' + n, lambda P: smax(smax(boule(P, c, r + .0030), -boule(P, c, r - .002), .002), (P[:, 2] - c[2]) - .10 * s * (P[:, 0] - c[0]) + .84 * r, .004), c - r - .02, c + r + .02, .0024, pm, lambda v: {'c_peau': blend(base(v, B['peau']), np.full(len(v), .15, F), B['fard'])}, 9000, **k)
    lier('tete')

def tete_boy(nom, B, t, pm, chev, so, or_):
    TE = B['peau']; (a, b, c), (jx, jz, jr), (gx, gr, gz), (ex, ez, er) = B['crane'], B['jj'], B['g'], B['oeil']; cz = c + .010; CR, RC = V(0, .01, cz), V(a, b, c); uD, uG, lo_ = B['oreilles']; oz = B.get('oz', cz + .035); by = -b - .01
    lier(oreilles_os((a * .82, -.02, oz), t, .05)); oD, iD = oreille((a * .84, -.020, oz), uD, (.25, -1, .1), lo_, .070, .45, 1.5, .5, .020); oG, iG = oreille((-a * .84, -.020, oz), uG, (-.25, -1, .1), lo_, .070, .60, 1.5, .5, .020); gy = b + .050; GRO = ((0, -gy, gz), (gx, .028, gr), rot('x', -10)); BC = []; nx = gx * .36; RB = [.0016, .0030, .0034, .0030, .0016]; LV = V(0, -9, 0)
    def tete(P):
        d = ell(P, CR, RC); d = smin(d, smin(ell(P, (-jx, -.050, jz), (jr, jr * 1.04, jr * .90)), ell(P, (jx, -.050, jz), (jr, jr * 1.04, jr * .90)), .04), .06); d = smin(d, ell(P, (0, -b * .46, .0), (jr * .95, b * .50, .050)), .045); d = smin(d, boudin(P, [(0, -b * .6, gz + .004), (0, -gy + .024, gz)], [gx * 1.05, gx * .78]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, nx, -gy - .028, gz + .002, (gx * .165, .030, gr * .31), .007); return smax(smin(d, ell(P, LV, (.017, .008, .0062)), .008), -boudin(P, BC, RB), .004) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in B['bouche']]; LV = V(0, BC[2][1] + .001, BC[2][2] - .0085)
    def col(v): k = base(v, TE); k = joues(k, v, (jx + jr * .42, by + .035, jz + .008), jr * .66, B['joue'], .50); k = teinte_groin(k, v, GRO, nx, -gy - .028, gz + .002, B['groin'], (gx * .15, .030, gr * .29)); k = blend(k, .85 * np.maximum(lisse(.0065, .0020, boudin(v, BC, RB)), lisse(.003, -.001, ell(v, LV, (.019, .014, .0078)))), B['levre']); k = blend(k, lisse(.0022, .0, boudin(v, BC, RB)), '#5A1420'); return {'c_peau': blend(blend(k, iD(v), B['groin']), iG(v), B['groin'])}
    piece('tete', tete, (-a - .25, -gy - .06, -.10), (a + .25, .24, cz + c + .16), .0041, pm, col, 56000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t)
    ey = -b + .034; yeux_idole(B, t, ex, ey, ez, er, pm); zs_ = ez + er + .022; sourcils_os(t, ex, ey - .03, zs_); ep_ = B.get('epais', 1.)
    for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * (ex - .040), zs_ - .002), (s * (ex + .008), zs_ + .007), (s * (ex + .046), zs_ + .001)), .001), [.0062 * ep_, .0072 * ep_, .0022], so)
    lier('tete'); globals()['coupe_' + B['coupe']](B, tete, CR, RC, chev, or_, pp, bb, t, (ex, ey, ez, er)); boucles(B, oD, a, oz, uD, lo_, or_, pp)

def boucles(B, o, a, oz, u, lo_, or_, pp):
    """Une créole et une pampille à chaque oreille."""
    for s in (-1, 1):
        p = V(s * a * .84, -.020, oz) + V(s * u[0], u[1], u[2]) * lo_ * .30 + V(s * .012, -.012, -.040); c = p - V(0, 0, .010); pp(f'creole{s}', [c + V(np.cos(x) * .006, np.cos(x) * -.013, np.sin(x) * .015) for x in np.linspace(0, 2 * np.pi, 13)], [.0030] * 13, or_, .0018); pp(f'pampille{s}', [c - V(0, 0, .014), c - V(0, 0, .034), c - V(0, 0, .046)], [.0016, .0040, .0016], or_, .0018)
def degrade(B, f):
    """Du pied à la pointe : f(v) va de 0 à 1."""
    return lambda v: {'c_peau': blend(base(v, B['cheveux'][0]), np.clip(f(v), 0, 1).astype(F), B['cheveux'][1])}
def lieu(CR, RC, az, el, h):
    """Un point au-dessus du crâne : az 0 devant, 90 à sa gauche ; el 90 au sommet, au-delà on redescend derrière."""
    a, e = np.radians(az), np.radians(el); d = np.array((np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))); return np.asarray(CR, float) + d * (np.asarray(RC, float) + h)
def raie_(CR, RC, x, e, h):
    """Comme lieu, mais en long : e va du front (0) à la nuque (180) en passant par le sommet, x écarte vers les tempes. Les mèches y restent parallèles."""
    x, e = np.radians(x), np.radians(e); d = np.array((np.sin(x), -np.cos(x) * np.cos(e), np.cos(x) * np.sin(e))); return np.asarray(CR, float) + d * (np.asarray(RC, float) + h)
def calotte(B, CR, RC, chev, bb, front=.62, nuque=-.12, haut=.010, sillons=0., f=None):
    """Les cheveux au ras du crâne : un front dégagé, les tempes derrière les oreilles."""
    x0, y0, z0 = CR; zf, zn = z0 + front * RC[2], z0 + nuque * RC[2]
    def g(P): az = np.arctan2(P[:, 0], P[:, 2] - z0); return smax(ell(P, CR, RC + haut) - sillons * np.sin(az * 34) * lisse(.03, .10, np.hypot(P[:, 0], P[:, 2] - z0)), -np.maximum(P[:, 1] * .9 + (P[:, 2] - zf) + .02, np.minimum(P[:, 1] - .055, P[:, 2] - zn)), .018)
    piece('calotte', g, CR - RC - .05, CR + RC + .05, .0044, chev, degrade(B, f or (lambda v: .05 + 0 * v[:, 0])), 16000, **bb)
def meches(nom, B, K, CR, RC, chev, bb, k=.0028, h=.0036, cible=70000, clair=(.020, .085)):
    """Des mèches modelées une à une. K : (points (az, el, hauteur) ou positions, rayons). La couleur s'éclaircit vers les pointes et au creux de chaque lumière."""
    L, G = [], np.random.default_rng(len(K)); K = [(pts if isinstance(pts, np.ndarray) else np.array([lieu(CR, RC, a, e, h_ * G.uniform(.72, 1.30) + .001) for a, e, h_ in pts]), rs) for pts, rs in K]; ton = G.uniform(0, .36, len(K))
    for pts, rs in K: p, r = courbe(pts, rs, 5); L.append((p.astype(F), r, (p - r[:, None]).min(0) - .03, (p + r[:, None]).max(0) + .03))
    def f(P):
        d = np.full(len(P), 9., F)
        for p, r, lo, hi in L:
            i = np.nonzero(((P > lo) & (P < hi)).all(1))[0]
            if not len(i): continue
            Q = P[i]; e = np.full(len(i), 9., F)
            for j in range(len(p) - 1): e = np.minimum(e, os_(Q, p[j], p[j + 1], r[j], r[j + 1]))
            d[i] = smin(d[i], e, k)
        return np.minimum(d, .03)
    A = np.vstack([l[0] for l in L]); S_ = np.concatenate([np.linspace(0, 1, len(l[0])) for l in L]); N_ = np.concatenate([np.full(len(l[0]), ton[i]) for i, l in enumerate(L)]); T_ = cKDTree(A); lo, hi = np.min([l[2] for l in L], 0), np.max([l[3] for l in L], 0)
    def col(v): i = T_.query(v, k=3)[1]; s, n = S_[i].mean(1), N_[i].mean(1); return degrade(B, lambda v: .08 + n + .35 * lisse(.35, 1., s) + .10 * lisse(*clair, ell(v, CR, RC)))(v)
    piece(nom, f, V(*lo), V(*hi), h, chev, col, cible, **bb)
def tour(g, n, r, h, fin, el0=84, az0=-180, az1=180, sens=8, dec=0.):
    """n mèches qui tombent du sommet ; fin(az) donne l'élévation de la pointe."""
    K = []
    for i in range(n):
        az = az0 + (az1 - az0) * (i + .5 + dec) / n; az += g.normal(0, 90 / n); s_ = sens * g.uniform(.4, 1.6); e = fin(az) + g.normal(0, 3.5); H = h * g.uniform(.8, 1.2); K.append(([(az - s_ * 2, el0, H * .7), (az - s_, el0 + (e - el0) * .35, H * 1.1), (az, el0 + (e - el0) * .72, H), (az + s_ * .8, e, H * .55)], [r * .8, r * 1.15, r * .95, r * .10]))
    return K
nuque_ = lambda av, ar: (lambda az: np.interp(abs(az), (0, 55, 75, 100, 122, 180), (av, av - 2, 34, 27, ar + 6, ar)))      # au-dessus des oreilles, plus bas derrière

def coupe_houppe(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """La banane d'origine, version idole : tout part en arrière avec du volume, deux mèches s'échappent."""
    calotte(B, CR, RC, chev, bb, .60); g = np.random.default_rng(1); K = tour(g, 23, .021, .016, nuque_(60, -24), az0=58, az1=302)
    for n, h, e0, dx in ((11, .100, 41, 0), (10, .110, 52, 4)):
        for x in np.linspace(-46, 46, n) + g.normal(0, 1.2, n): v = h * (.40 + .60 * np.cos(np.radians(x * 1.5))) * g.uniform(.90, 1.10); x += dx; K.append((np.array([raie_(CR, RC, x, e0, .004), raie_(CR, RC, x + 1, e0 + 7, v * .75), raie_(CR, RC, x * .96 + 4, e0 + 26, v), raie_(CR, RC, x * .92 + 7, e0 + 56, v * .72), raie_(CR, RC, x * .92 + 8, 128, .020), raie_(CR, RC, x * .9 + 8, 150 + g.normal(0, 4), .020)]), [.018, .024, .026, .023, .018, .003]))
    K += [([(14, 46, .020), (24, 40, .040), (33, 26, .034), (31, 13, .022)], [.012, .013, .009, .002]), ([(6, 46, .020), (10, 38, .040), (17, 27, .034), (14, 19, .026)], [.010, .010, .007, .002])]; meches('houppe', B, K, CR, RC, chev, bb, k=.0065)
def coupe_boucles(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """L'afro d'origine, version permanente : de vraies boucles, la frange sur le front, les côtés courts."""
    calotte(B, CR, RC, chev, bb, .60); g = np.random.default_rng(5); n = 330; i = np.arange(n) + .5; z = 1 - 2 * i / n; el = np.degrees(np.arcsin(z)); az = (i * 137.508) % 360 - 180; bas = np.interp(np.abs(az), (0, 60, 78, 100, 122, 180), (44, 44, 56, 48, 6, 2)); ok = el > bas; q, tn = [], []
    for a, e in [*zip(az[ok], el[ok]), *((k * 26., 90. + 5 * (k % 3)) for k in range(14))]:      # les dernières ferment le sommet
        h = .018 + .034 * np.clip((e - 5) / 60, 0, 1) * g.uniform(.7, 1.25); L = g.uniform(16, 24); s = g.choice((-1, 1)); f = g.uniform(0, 6.28); x = np.linspace(0, 1, 34); C = np.array([lieu(CR, RC, a + s * 7 * y, e - L * y, h * (1 - .25 * y)) for y in x]); d = C - np.asarray(CR); d /= np.linalg.norm(d, axis=1, keepdims=True); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(d, T); w = 2 * np.pi * 1.9 * x + f; q.append(np.c_[C + (N * np.cos(w)[:, None] + d * np.sin(w)[:, None]) * .0120 * (1 - .35 * x[:, None]), .0092 * np.interp(x, (0, .75, 1), (1, 1, .35))]); tn.append(np.full(34, g.uniform(0, .35)))
    q, tn = np.vstack(q), np.concatenate(tn); r = q[:, 3]; q = q[:, :3]; coeur = lambda P: smax(ell(P, CR, RC + (.022, .018, .026)), -np.maximum(P[:, 1] * .8 + P[:, 2] - CR[2] - RC[2] * .70, np.minimum(P[:, 1] - .06, P[:, 2] - CR[2] - .04)), .02); T_ = cKDTree(q)
    def f_(P): d, i = T_.query(P, k=6, workers=-1); return smin(np.minimum((d - r[i]).min(1).astype(F), .2), coeur(P), .005)
    def ton(v): i = T_.query(v)[1]; return .10 + tn[i] + .55 * lisse(.018, .066, ell(v, CR, RC))
    piece('boucles', f_, q.min(0) - .03, q.max(0) + .03, .0036, chev, degrade(B, ton), 120000, **bb)
def coupe_crete(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """La crête d'origine, version idole : côtés ras, une crête de mèches souples et la nuque longue."""
    calotte(B, CR, RC, chev, bb, .34, haut=.004); g = np.random.default_rng(3); K = []
    for i, e in enumerate(np.linspace(44, 146, 9)):
        for x in (-24, -8, 8, 24): x += 8 * (i % 2) - 4; H = (.140 - .0018 * abs(x)) * (1 - .035 * i) * g.uniform(.85, 1.12); q = raie_(CR, RC, x, e, .0); d = unit(q - np.asarray(CR)); w = unit(d * (.7, 1, 1) + (.10, .30, .35)); K.append((np.array([q, q + w * H * .5, q + w * H * .85 + (0, -.010, 0), q + w * H * 1.1 + (.006, -.030, -.004)]), [.026, .021, .012, .0018]))
    for i in range(11): az = 125 + 110 * i / 10; K.append(([(az, 40, .010), (az, 8, .018), (az * .9 + 18, -20, .018), (az * .85 + 27, -44 - 6 * (i % 2), .034)], [.018, .020, .017, .003]))
    K += [([(-10, 50, .02), (-20, 42, .040), (-30, 28, .034), (-28, 17, .024)], [.012, .013, .009, .002])]; meches('crete', B, K, CR, RC, chev, bb)
def coupe_frange(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """La coupe au bol d'origine, version idole : une frange légère, et les lunettes rondes."""
    ex, ey, ez, er = oe; calotte(B, CR, RC, chev, bb, .60); g = np.random.default_rng(7); K = tour(g, 30, .021, .024, nuque_(27, -26), sens=6) + tour(g, 24, .021, .032, nuque_(33, -8), sens=8, dec=.3) + tour(g, 7, .013, .030, lambda a: 22, az0=-46, az1=46, sens=5); meches('frange', B, K, CR, RC, chev, bb)
    yl = lambda x: ey - er - .010 + .55 * np.maximum(np.abs(x) - ex, 0) ** 1.15; ra = er * .985
    for k in (-1, 1): pp(f'lunette{k}', [(k * (ex + ra * np.cos(x)), yl(ex + ra * np.cos(x)), ez + ra * np.sin(x)) for x in np.linspace(0, 2 * np.pi, 25)], [.0036] * 25, or_, .0020); pp(f'branche{k}', [(k * (ex + ra), yl(ex + ra), ez), (k * (RC[0] + .006), -.080, ez + .010), (k * (RC[0] + .006), -.03, ez + .016)], [.0036] * 3, or_, .0020)
    pp('pont', [(-(ex - ra + .001), yl(0), ez + .006), (0, yl(0) - .004, ez + .012), ((ex - ra + .001), yl(0), ez + .006)], [.0034] * 3, or_, .0020)
def coupe_piques(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """Les piques d'origine, version idole : des mèches effilées qui partent en l'air et un peu de côté."""
    calotte(B, CR, RC, chev, bb, .60); g = np.random.default_rng(9); K = tour(g, 18, .019, .012, nuque_(60, -22), az0=75, az1=285)
    for i, e in enumerate(np.linspace(42, 142, 7)):
        for x in np.linspace(-50, 50, 6) + 5 * (i % 2) - 2.5: H = .118 * (1 - .28 * abs(x) / 50) * (1 - .30 * max(e - 90, 0) / 52) * g.uniform(.80, 1.12); q = raie_(CR, RC, x, e, .0); d = unit(q - np.asarray(CR)); w = unit(d + (.22, .10, .45) + g.normal(0, .07, 3)); K.append((np.array([q, q + w * H * .45, q + w * H * .8 + (.004, 0, 0), q + w * H + (.014, -.004, .002)]), [.029, .022, .012, .0018]))
    K += [([(a, 50, .012), (a + 8, 43, .034), (a + 16, 31, .030), (a + 18, 21 + d, .022)], [.014, .015, .011, .002]) for a, d in ((-44, 4), (-26, 0), (-6, 2), (12, 6))]; meches('piques', B, K, CR, RC, chev, bb)
def coupe_chignon(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """Le chignon d'origine, version idole : demi-queue haute, longueurs sur la nuque, deux mèches qui encadrent le visage."""
    calotte(B, CR, RC, chev, bb, .56); c = np.asarray(CR) + (0, .050, RC[2] + .045); g = np.random.default_rng(4); K = []
    for i in range(26): az = -118 + 236 * i / 25; e = np.interp(abs(az), (0, 50, 80, 118), (46, 42, 34, 14)); K.append(([(az, e, .003), (az * 1.02, e + (90 - e) * .4, .016), (az * 1.1, 84, .016)], [.013, .019, .013]))
    for i in range(12): az = 118 + 124 * i / 11; K.append(([(az, 62, .008), (az, 25, .018), (az, -8, .020), (az * .92 + 14, -34 - 5 * (i % 2), .026)], [.018, .021, .018, .003]))
    for s in (-1, 1): K += [([(s * 8, 50, .010), (s * 26, 45, .026), (s * 48, 31, .026), (s * 58, 8, .022), (s * 56, -14, .026)], [.012, .016, .014, .010, .002]), ([(s * 12, 52, .010), (s * 36, 47, .022), (s * 60, 32, .022), (s * 68, 14, .022)], [.012, .015, .012, .003])]
    meches('coiffe', B, K, CR, RC, chev, bb); r = .062
    def f(P): q = P - V(*c); an = np.arctan2(q[:, 0], q[:, 1]); return ell(P, V(*c), (r, r * .96, r * .84)) - .0042 * np.sin(an * 2 + q[:, 2] * 110)
    piece('chignon', f, V(*c) - .09, V(*c) + .09, .0032, chev, degrade(B, lambda v: .40 + .40 * np.sin(np.arctan2(v[:, 0] - c[0], v[:, 1] - c[1]) * 2 + (v[:, 2] - c[2]) * 110)), 24000, **bb); e = c - (0, .008, .044); piece('bague', lambda P: np.hypot(np.hypot(P[:, 0] - e[0], P[:, 1] - e[1]) - .034, P[:, 2] - e[2]) - .008, V(*e) - .06, V(*e) + .06, .0028, or_, None, 5000, **bb)
def coupe_raie(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    """Kevin : ses cheveux noirs, coiffés en rideau par quelqu'un de payé pour ça."""
    calotte(B, CR, RC, chev, bb, .60); g = np.random.default_rng(6); K = tour(g, 26, .020, .018, nuque_(60, -24), az0=68, az1=292)
    for s in (-1, 1):
        for j, (h, e1) in enumerate(((.040, 20), (.048, 28), (.044, 36), (.034, 44))): q = 6 + j * 3; K.append(([(-8 + s * 3, 60 + j * 9, .012), (-6 + s * (q + 12), 60 + j * 7, h), (s * (38 + j * 6), 44 + j * 4, h * .95), (s * (56 + j * 6), e1, h * .5)], [.018, .023, .021, .003]))
    K += [([(-6, 62, .012), (4, 56, .044), (14, 40, .040), (20, 25, .026)], [.012, .015, .012, .002])]; meches('rideau', B, K, CR, RC, chev, bb)

NOMS = {'kevin_scene': 'kevin', **{'ranga_' + n: n for n in BOYZ if n != 'kevin'}}
ASSISES = {n: [('calotte', 'tete')] for n in NOMS}
PERSOS.update({p: (lambda n=n: boy(n)) for p, n in NOMS.items()})
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
