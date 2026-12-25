"""Les Ranga Boyz en porko-citoyens : les six danseurs de Kevin Ranga, un costume de satin pailleté chacun, une silhouette chacun (voir ranga_mesures.py).
Kevin en costume de scène : historiques.py, kevin_scene.   python ranga_boyz.py ranga_rose sortie.blend"""
from historiques import *
from ranga_mesures import BOYZ

def boy(nom):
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
    plig = lambda P: .0035 * np.sin(P[:, 2] * 85 + 9 * np.abs(P[:, 0]) + 5 * P[:, 1]) * lisse(zv, zo + .04, P[:, 2]) * lisse(.04, .12, np.abs(P[:, 0]))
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
    piece('pantalon', lambda P: jb(P) - .0055 * np.sin(P[:, 2] * 115 + 11 * P[:, 0]) * lisse(kn[2], .11, P[:, 2]), (-q, -my - .06, .03), (q, my + .08, B['hanche'][0][2] + B['hanche'][1][2] + .05), .0052, sat, None, 60000)
    for n, k in (('R', -1), ('L', 1)):
        lier('pied.' + n); L_, W_, H_ = B['sab']; sabot('sab' + n, (k * ch[0], .040, .0), (k * .26, -1, 0), corne, L_, W_, H_); tube('chaus' + n, [(k * ch[0], .015, max(.045, W_ * .62 + .006)), (k * ch[0], .015, .105)], [W_ * .62, W_ * .60], blanc, .004)
        L = cote(A3, k); b = np.array(L[2]); u = unit(b - np.array(L[1])); R = B['bras']; lier(membre('bras.' + n, 'avant_bras.' + n, *L, .05)); tube('manche' + n, L, R, sat, f2=lambda P, d: d - plis(P, L, np.linalg.norm(np.subtract(L[1], L[0])), .09, .0055), cible=60000)
        lier('avant_bras.' + n); tube('manchette' + n, [b - u * .03, b + u * (R[2] * .55)], [R[2] * .93, R[2] * .90], blanc, .0038, f2=lambda P, d: smax(d, (P - b) @ V(*u) - R[2] * .72, .006)); e = unit(np.cross(u, (1, 0, 0))) * -1; bouton('bm' + n, b + u * R[2] * .45 + e * R[2] * .93, e, .008, or_)
        q_, vv, dd, E = prise(A3[2], A3[1], k); lier('main.' + n); main('main' + n, q_ + u * R[2] * .55, vv, dd, (None, pm), (TE, '#3A2220'), .45, .45, B['main'])
    tete_boy(nom, B, t, pm, chev, so, or_)

def tete_boy(nom, B, t, pm, chev, so, or_):
    TE = B['peau']; (a, b, c), (jx, jz, jr), (gx, gr, gz), (ex, ez, er) = B['crane'], B['jj'], B['g'], B['oeil']; cz = c + .010; CR, RC = V(0, .01, cz), V(a, b, c); uD, uG, lo_ = B['oreilles']; oz = B.get('oz', cz + .035); by = -b - .01
    lier(oreilles_os((a * .82, -.02, oz), t, .05)); oD, iD = oreille((a * .84, -.020, oz), uD, (.25, -1, .1), lo_, .070, .45, 1.5, .5, .020); oG, iG = oreille((-a * .84, -.020, oz), uG, (-.25, -1, .1), lo_, .070, .60, 1.5, .5, .020); gy = b + .082; GRO = ((0, -gy, gz), (gx, .028, gr), rot('x', -8)); BC = []; nx = gx * .36; RB = [.0025, .0052, .0056, .0025]
    def tete(P):
        d = ell(P, CR, RC); d = smin(d, smin(ell(P, (-jx, -.050, jz), (jr, jr * 1.04, jr * .90)), ell(P, (jx, -.050, jz), (jr, jr * 1.04, jr * .90)), .04), .06); d = smin(d, ell(P, (0, -b * .46, .0), (jr * .95, b * .50, .050)), .045); d = smin(d, boudin(P, [(0, -b * .6, gz + .004), (0, -gy + .024, gz)], [gx * 1.0, gx * .80]), .035); d = smin(d, ell(P, *GRO), .012)
        d = smin(smin(d, oD(P), .02), oG(P), .02); d = narines(P, d, nx, -gy - .028, gz + .002, (gx * .165, .030, gr * .31), .007); return smax(d, -boudin(P, BC, RB), .006) if BC else d
    BC += [sur(tete, (x, -.6, z), (0, 1, 0))[0] for x, z in B['bouche']]
    def col(v): k = base(v, TE); k = joues(k, v, (jx + jr * .42, by + .035, jz + .008), jr * .62, B['joue'], .65); k = teinte_groin(k, v, GRO, nx, -gy - .028, gz + .002, B['groin'], (gx * .15, .030, gr * .29)); k = blend(k, lisse(.0035, .0, boudin(v, BC, RB)), '#6E2028'); return {'c_peau': blend(blend(k, iD(v), B['groin']), iG(v), B['groin'])}
    piece('tete', tete, (-a - .25, -gy - .06, -.10), (a + .25, .24, cz + c + .16), .0041, pm, col, 56000, R0, t); pp = pp_(t); bb = dict(R=R0, t=t); paup = '#%02x%02x%02x' % tuple(int(int(TE[i:i + 2], 16) * .86) for i in (1, 3, 5))
    ey = -b + .030; yeux([dict(c=(k * ex, ey, ez), r=er, pup=.45, bas=.70, paup=paup, mat=pm) for k in (-1, 1)], t, '#1A0F12'); zs_ = ez + er + .024; sourcils_os(t, ex, ey - .03, zs_)
    if B['coupe'] != 'bol':
        for s in (-1, 1): lier('sourc.' + 'RL'[s > 0]); pp(f'sour{s}', poses_sur(tete, ((s * (ex - .046), zs_ - .006), (s * ex, zs_ + .005), (s * (ex + .046), zs_ - .008)), .001), [.007, .0115, .005], so)
    lier('tete'); globals()['coupe_' + B['coupe']](B, tete, CR, RC, chev, or_, pp, bb, t, (ex, ey, ez, er))

def degrade(B, f):
    """Du pied à la pointe : f(v) va de 0 à 1."""
    return lambda v: {'c_peau': blend(base(v, B['cheveux'][0]), np.clip(f(v), 0, 1).astype(F), B['cheveux'][1])}
def calotte(B, CR, RC, chev, bb, front=.62, nuque=-.30, haut=.010, sillons=0., f=None):
    """Les cheveux au ras du crâne : un front dégagé, les tempes derrière les oreilles."""
    x0, y0, z0 = CR; zf, zn = z0 + front * RC[2], z0 + nuque * RC[2]
    def g(P): az = np.arctan2(P[:, 0], P[:, 2] - z0); return smax(ell(P, CR, RC + haut) - sillons * np.sin(az * 34) * lisse(.03, .10, np.hypot(P[:, 0], P[:, 2] - z0)), -np.maximum(P[:, 1] * .9 + (P[:, 2] - zf) + .02, np.minimum(P[:, 1] - .055, P[:, 2] - zn)), .018)
    piece('calotte', g, CR - RC - .05, CR + RC + .05, .0044, chev, degrade(B, f or (lambda v: .15 + 0 * v[:, 0])), 16000, **bb)
def coupe_banane(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    calotte(B, CR, RC, chev, bb, .60, sillons=.0022, f=lambda v: lisse(CR[2], CR[2] + RC[2], v[:, 2]) * .6); zz = CR[2] + RC[2]; b = RC[1]
    ch = [(.0, .055, zz - .030), (0, -.045, zz + .002), (0, -b * .80, zz + .008), (0, -b - .050, zz + .066), (0, -b - .040, zz + .130), (0, -b * .45, zz + .170), (0, .030, zz + .120), (0, .085, zz + .030)]; R = [.030, .050, .056, .060, .062, .060, .050, .022]
    def g(P):
        d = np.full(len(P), 9., F)
        for x, k in ((-.066, .84), (-.022, 1.), (.024, 1.), (.068, .82)): d = smin(d, boudin(P - V(x, 0, (k - 1) * .10), ch, [r * (.62 + .1 * k) for r in R], 6), .020)
        return smin(d, ell(P, (0, -b * .50, zz + .078), (.112, .125, .098)), .030) - .0022 * np.sin(P[:, 0] * 330 + 25 * P[:, 2])
    piece('banane', g, (-.15, -b - .15, zz - .10), (.15, .15, zz + .25), .0044, chev, degrade(B, lambda v: lisse(zz + .0, zz + .17, v[:, 2]) * .9 + .1 * np.sin(v[:, 0] * 330)), 40000, **bb)
def grappe(P, pts, r, k=.012):
    """Une grappe de boules fondues : assez de boules pour un afro."""
    from scipy.spatial import cKDTree
    d, i = cKDTree(pts).query(P, k=4, workers=-1); d = d - r[i]; m = d.min(1); return (m - k * np.log(np.exp(-np.clip((d - m[:, None]) / k, 0, 30)).sum(1))).astype(F)
def coupe_boule(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    calotte(B, CR, RC, chev, bb, .60); C = np.array(CR) + (0, .035, .115); R = np.array((.235, .205, .190)); g = np.random.default_rng(5); n = 330; i = np.arange(n) + .5; z = 1 - 2 * i / n; ph = i * 2.39996; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); p = C + R * D * g.uniform(.95, 1.04, (n, 1)); ok = ~((p[:, 1] < -.03) & (p[:, 2] < CR[2] + RC[2] * .62)) & (p[:, 2] > CR[2] - .02) & ~((p[:, 1] < .02) & (p[:, 2] < CR[2] + .06)); p = p[ok]; r = g.uniform(.026, .037, len(p))
    coeur = lambda P: smax(ell(P, C, R * .90), -np.maximum(np.minimum(P[:, 1] + .01, 9), P[:, 2] - CR[2] - RC[2] * .66), .03)
    piece('afro', lambda P: smin(np.minimum(grappe(P, p, r, .0035), .2), coeur(P), .006), C - R - .06, C + R + .06, .0050, chev, degrade(B, lambda v: lisse(-.004, .030, ell(v, C, R)) * .75 + .25 * lisse(C[2] - .1, C[2] + .2, v[:, 2])), 70000, **bb)
def coupe_crete(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    A = np.radians(np.linspace(-42, 118, 10)); K = []
    for i, a in enumerate(A): d = np.array((0, np.sin(a), np.cos(a))); p = np.array(CR) + np.array(RC) * d * .90; l = .115 + .055 * np.sin(np.pi * (i + 1.2) / 11); e = unit(d + (0, .25, .10)); K.append((p, p + e * (l + .02), .044, .0055))
    def g(P):
        q = P.copy(); q[:, 0] = q[:, 0] * 1.55; d = np.full(len(P), 9., F)
        for a, b, ra, rb in K: d = smin(d, os_(q, a, b, ra, rb), .022)
        return d * .7 - .0012 * np.sin(np.arctan2(P[:, 1] - CR[1], P[:, 2] - CR[2]) * 60)
    piece('crete', g, (-.07, -.20, CR[2] - .16), (.07, .36, CR[2] + RC[2] + .23), .0040, chev, degrade(B, lambda v: lisse(.0, .15, ell(v, CR, RC))), 40000, **bb)
    for s in (-1, 1): lier('tete'); pp(f'anneau{s}', [np.array(CR) + np.array((s * (RC[0] * .84 + .075), -.045, .075)) + np.array((np.cos(x) * .018, 0, np.sin(x) * .018)) for x in np.linspace(0, 2 * np.pi, 10)], [.0042] * 10, or_, .0022) if s > 0 else None
def coupe_bol(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    ex, ey, ez, er = oe; C = np.array(CR) + (0, .012, .020); R = np.array(RC) + (.058, .056, .050); zb = ez + er * .62
    def g(P): az = np.arctan2(P[:, 0], -(P[:, 1] - C[1])); bas = zb - .20 * np.maximum(P[:, 1] + .02, 0) - .045 * lisse(.5, 1.6, np.abs(az)); return smax(ell(P, C, R) - .0032 * np.sin(az * 38) * lisse(C[2] + R[2] * .97, C[2] + R[2] * .6, P[:, 2]), bas - P[:, 2] + .0035 * np.sin(az * 19), .020)
    piece('bol', g, C - R - .05, C + R + .05, .0046, chev, degrade(B, lambda v: .75 * lisse(.42, .98, (v[:, 2] - C[2]) / R[2]) * lisse(1.02, .80, (v[:, 2] - C[2]) / R[2]) + .15), 50000, **bb)
    pp('epi', [(0, .02, C[2] + R[2] - .01), (.006, .03, C[2] + R[2] + .035), (.030, .02, C[2] + R[2] + .055)], [.010, .008, .003], chev, col=degrade(B, lambda v: .3 + 0 * v[:, 0]))
    yl = lambda x: ey - er - .013 + .55 * np.maximum(np.abs(x) - ex, 0) ** 1.15
    for k in (-1, 1):
        an = np.linspace(0, 2 * np.pi, 21); pp(f'lunette{k}', [(k * (ex + .001 + (er + .006) * np.cos(x)), yl(ex + (er + .006) * np.cos(x)), ez + (er + .006) * np.sin(x)) for x in an], [.0052] * 21, or_, .0022); pp(f'branche{k}', [(k * (ex + er + .007), yl(ex + er + .007), ez), (k * (RC[0] + .008), -.080, ez + .004), (k * (RC[0] + .010), -.02, ez)], [.0050] * 3, or_, .0024)
    pp('pont', [(-(ex - er - .004), yl(0), ez + .006), (0, yl(0) - .006, ez + .013), ((ex - er - .004), yl(0), ez + .006)], [.0048] * 3, or_, .0022)
def coupe_piques(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    calotte(B, CR, RC, chev, bb, .62, f=lambda v: 0 * v[:, 0]); g = np.random.default_rng(3); K = []
    for el, n, d0, l in ((88, 1, 0, .175), (58, 6, 30, .165), (26, 8, 0, .140), (-4, 6, 0, .115)):
        for i in range(n):
            a = np.radians(d0 + 360 * i / n if el > 20 else 18 + 144 * i / (n - 1)); e = np.radians(el); d = np.array((np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e))); p = np.array(CR) + np.array(RC) * d * .88
            if p[1] < -.02 and p[2] < CR[2] + RC[2] * .60 or el < 30 and p[1] < .0: continue
            K.append((p, p + unit(d + g.normal(0, .06, 3) + (0, .05, .12)) * (l + .02), .048, .0045))
    def f(P):
        d = np.full(len(P), 9., F)
        for a, b, ra, rb in K: d = smin(d, os_(P, a, b, ra, rb), .012)
        return d
    piece('piques', f, CR - RC - .20, CR + RC + .22, .0044, chev, degrade(B, lambda v: lisse(.03, .14, ell(v, CR, RC))), 40000, **bb)
def coupe_chignon(B, tete, CR, RC, chev, or_, pp, bb, t, oe):
    calotte(B, CR, RC, chev, bb, .56, sillons=.0030, haut=.012, f=lambda v: .25 + .25 * np.sin(np.arctan2(v[:, 0], v[:, 2] - CR[2]) * 34)); c = CR + V(0, .035, RC[2] + .072); r = .084
    def g(P): q = P - c; an = np.arctan2(q[:, 0], q[:, 1]); return ell(P, c, (r, r * .96, r * .82)) - .0050 * np.sin(an * 2 + q[:, 2] * 85)
    piece('chignon', g, c - .12, c + .12, .0038, chev, degrade(B, lambda v: .35 + .45 * np.sin(np.arctan2(v[:, 0] - c[0], v[:, 1] - c[1]) * 2 + (v[:, 2] - c[2]) * 85)), 24000, **bb); e = c - V(0, .004, .064); piece('bague', lambda P: np.hypot(np.hypot(P[:, 0] - e[0], P[:, 1] - e[1]) - .043, P[:, 2] - e[2]) - .011, e - .08, e + .08, .0032, or_, None, 5000, **bb)
    for s in (-1, 1): x = RC[0]; pp(f'meche{s}', [(s * x * .62, -RC[1] * .74, CR[2] + RC[2] * .60), (s * x * .92, -RC[1] * .72, CR[2] + RC[2] * .30), (s * (x * .98 + .012), -RC[1] * .60, CR[2] - .02), (s * (x * 1.0 + .006), -RC[1] * .66, CR[2] - .075)], [.007, .011, .010, .003], chev, col=degrade(B, lambda v: .4 + 0 * v[:, 0]))

ASSISES = {'ranga_' + n: [('calotte', 'tete')] for n, b in BOYZ.items() if b['coupe'] not in ('crete', 'bol')}
PERSOS.update({'ranga_' + n: (lambda n=n: boy(n)) for n in BOYZ})
if __name__ == '__main__':
    n, s = sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); fabriquer(n); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(s), compress=True); print(n, len(bpy.data.objects))
