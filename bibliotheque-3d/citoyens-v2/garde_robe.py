"""La garde-robe des citoyens. Chaque habit est une fonction posée sur le corps ; Tenue garde la surface la plus haute, pour y poser boutons, foulards et cravates."""
import numpy as np, math
from formes import *; import matieres as X
from corps import *; from corps import B1, B2
from matieres import lin
from scipy.ndimage import gaussian_filter1d
N_ = [0]
def nom(b): N_[0] += 1; return f'{b}-{N_[0]}'
def assombrir(h, k=.6): h = h.lstrip('#'); return '#' + ''.join(f'{int(int(h[i:i + 2], 16) * k):02X}' for i in (0, 2, 4))
L1, L2 = np.linalg.norm(CO - EP), np.linalg.norm(PO - CO)
def q_corps(P, r=.22): return np.stack([tour_(P) * r, P[:, 2], P[:, 2] * 0], 1).astype(F)
def q_bras(P):
    Q = sym(P); a1, a2 = le_long(Q, EP, CO), le_long(Q, CO, PO); al = np.where(a2 > 0, L1 + a2, np.minimum(a1, L1)); t = (PO - EP) / np.linalg.norm(PO - EP); n = np.cross(t, V(0, 1, 0)); n /= np.linalg.norm(n); m = np.cross(t, n); r = Q - EP; return np.stack([np.arctan2(r @ n, -(r @ m)) * .06, al, al * 0], 1).astype(F)
def q_jambes(P): z = P[:, 2]; return np.stack([np.arctan2(P[:, 0] - np.sign(P[:, 0]) * .13, -P[:, 1]) * .09, z, z * 0], 1).astype(F)
def anneau(P, c, r, rt, a=1.): return np.sqrt((np.linalg.norm((P[:, :2] - V(*c[:2])) * V(1, a), axis=1) - r) ** 2 + (P[:, 2] - c[2]) ** 2) - rt
def boite(q, r, e): return np.linalg.norm(np.maximum(np.abs(q) - V(*r), 0), axis=1) + np.minimum((np.abs(q) - V(*r)).max(1), 0) - e
class Tenue:
    def __init__(s, corps, h=.003, fe=1.): s.c, s.h, s.P, s.S, s.fe = corps, h, [], corps.nu, fe; s.fils, s.fil_c = [], '#D9A24A'
    def piece(s, base, f, lo, hi, mat, attr=None, sorte='habit', n=16000, h=None):
        if base in ('veste', 'salopette', 'haut'):      # ce qui est caché dessous est retiré : plus léger, et rien ne perce quand le bras bouge
            for p in s.P:
                if 'v' not in p or p.get('rigide'): continue
                c = f(p['v']) < -.011; k = ~c[p['t']].all(1); u, i = np.unique(p['t'][k], return_inverse=True)
                if len(u) > 60: p['v'], p['t'], p['attr'] = p['v'][u], i.reshape(-1, 3), {a: x[u] for a, x in p['attr'].items()}
        v, t = mailler(f, lo, hi, h or s.h); v, t = alleger(v, t, int(n * s.fe), f); s.P.append(dict(nom=nom(base), v=v, t=t, mat=mat, attr=attr(v) if attr else {'q': q_corps(v)}, sorte=sorte)); return v, t
    def bouton(s, p, n, r, mat, trous=4, ep=.0035, sorte='habit'):
        t = V(0, 0, 1); a = np.cross(n, t); a /= np.linalg.norm(a); b = np.cross(n, a); R = np.stack([a, b, n], 1)
        def f(P):
            q = (P - p) @ R; d = np.hypot(q[:, 0], q[:, 1]); A, B = d - r + .001, np.abs(q[:, 2]) - ep * .5 + .001; k = np.hypot(np.maximum(A, 0), np.maximum(B, 0)) - .001 + np.minimum(np.maximum(A, B), 0); k = smax(k, -ell(q, (0, 0, ep * .5 + .0002), (r * .74, r * .74, ep * .42)), .001)
            for i in range(trous): x = 2 * math.pi * i / trous + .5; k = np.maximum(k, -(np.hypot(q[:, 0] - math.cos(x) * r * .28, q[:, 1] - math.sin(x) * r * .28) - r * .11))
            return k
        v, t = mailler(f, p - r - .006, p + r + .006, r / 14); v, t = alleger(v, t, 1500); s.P.append(dict(nom=nom('bouton'), v=v, t=t, mat=mat, attr={}, sorte=sorte, rigide=True))
    def bouton_a(s, x, z, r, mat, trous=4, dos=False, h=.0014): f = s.S; p = devant(f, V(x, 0, z)[None], h, -1 if dos else 1)[0]; s.bouton(p, gradient(f, p[None], .006)[0], r, mat, trous)
    def couture(s, L, f, long=.0052, vide=.003): s.fils += points(L, f, long, vide)
    def ruban(s, base, pts, larg, h, ep, mat, attr=None, f=None, n=5000, dos=False, bomb=0.):
        """Une bande posée devant : pts = [(x, z)...], larg = largeurs."""
        f = f or s.S; k = np.array(pts, float); u = np.linspace(0, 1, 240); w = np.linspace(0, 1, len(k)); L = CubicSpline(w, k)(u) if len(k) > 2 else np.stack([np.interp(u, w, k[:, i]) for i in (0, 1)], 1); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.stack([T[:, 1], -T[:, 0]], 1); lg = np.interp(u, np.linspace(0, 1, len(larg)), larg); v = np.linspace(-1, 1, 41); q = L[:, None] + S[:, None] * (v[None] * lg[:, None])[..., None]; P = np.stack([q[..., 0], q[..., 0] * 0, q[..., 1]], -1).reshape(-1, 3).astype(F); P = devant(f, P, h, -1 if dos else 1); P[:, 1] -= (bomb * (1 - np.broadcast_to(v[None], q.shape[:2]).ravel() ** 2)) * (-1 if dos else 1); lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; uv = np.stack(np.broadcast_arrays(v[None] * lg[:, None], lu[:, None]), -1).reshape(-1, 2).astype(F); N = Nappe(P, np.full(len(P), ep), uv); s.piece(base, N, P.min(0) - .02, P.max(0) + .02, mat, attr or (lambda v: {'q': np.c_[N.lieu(v)[1], v[:, 0] * 0].astype(F)}), n=n, h=min(s.h, ep * .9)); return N
    # -------------------------------------------------------------- les hauts
    def plis_bras(s, P): Q = sym(P); b = B1(P, 16); z = np.linalg.norm(Q - CO, axis=1); m = np.linalg.norm(Q - PO, axis=1); e = np.linalg.norm(Q - EP, axis=1); return .0050 * np.exp(-(z / .055) ** 2) * np.sin(z / .0115 + b * 2.4 + P[:, 1] * 30) + .0038 * np.exp(-((m - .045) / .05) ** 2) * np.sin(m / .0085 + b * 2) + .0040 * np.exp(-(e / .075) ** 2) * np.sin(le_long(Q, EP, CO) / .012 + b * 2.6)
    def base(s, P, e, r, k=.035): return smin(s.c.torse(P) - e, s.c.bras(P, r), k) - s.plis_bras(P) - .0022 * B2(P, 11)
    def manche(s, P, court):
        Q = sym(P); return np.where((Q[:, 0] > .20) & (s.c.bras(P) < .09), le_long(Q, EP, CO) - .105 if court else le_long(Q, CO, PO) - L2 + .006, -1.)
    def col_rond(s, P, r=.127, z=.955): return np.linalg.norm((P - V(0, 0, z)) * V(1, 1, .9), axis=1) - r
    def haut(s, mat, court=False, bord=None, e=.011, r=(.074, .062, .052), bas=.40, ras=.125):
        r = (r[0] + .006, r[1] + .010, r[2]) if court else r; plein = lambda P: s.base(P, e, r); f = lambda P: smax(smax(smax(plein(P), bas - P[:, 2], .004), -s.col_rond(P, ras), .005), s.manche(P, court), .005); at = lambda v: dict(q=q_corps(v), raie=v[:, 2], qb=q_bras(v), raieb=q_bras(v)[:, 1] + .012, bras=s.c.bras(v, r) - (s.c.torse(v) - e)); s.piece('haut', f, (-.56, -.33 - .05 * s.c.g, bas - .01), (.56, .30, .96), mat, at, n=30000)
        if bord: s.bord_manche(bord, court, r); s.bord_col(bord, plein, ras)
        s.S = f; return plein
    def bord_manche(s, mat, court, r, large=.014):
        a, b, w = (EP, CO, .105) if court else (CO, PO, L2 - .006); d = (b - a) / np.linalg.norm(b - a); c = a + d * w; ra = np.interp(w / np.linalg.norm(b - a), [0, 1], r[:2] if court else r[1:]) ; f = lambda P: (lambda Q: np.where(P[:, 0] == P[:, 0], smax(np.abs(np.linalg.norm(Q - a - ((Q - a) @ d)[:, None] * d, axis=1) - ra + (.004 if not court else -.001)) - .0042, np.abs((Q - c) @ d) - large, .004), 1))(sym(P)); n = np.cross(d, V(0, 1, 0)); n /= np.linalg.norm(n); m = np.cross(d, n)
        for k in (1, -1): cc = c * V(k, 1, 1); s.piece('poignet', f, cc - .10, cc + .10, mat, lambda v: (lambda r_: {'q': np.stack([np.arctan2(r_ @ n, r_ @ m) * ra, r_ @ d, r_[:, 0] * 0], 1)})(sym(v) - c), n=3000, h=s.h * .8)
    def bord_col(s, mat, plein, r=.127, ep=.0085): f = lambda P: np.sqrt(s.col_rond(P, r + .002) ** 2 + (plein(P) - .001) ** 2) - ep; s.piece('col', f, (-.18, -.20, .78), (.18, .18, .98), mat, lambda v: {'q': np.stack([tour_(v) * .12, v[:, 2] * 1.4, v[:, 0] * 0], 1)}, n=5000, h=s.h * .9)
    def chemise(s, mat, court=False, boutons='#F4F0E6', col=True, bas=.40):
        pl = s.haut(mat, court, None, bas=bas, ras=.120); s.bord_manche(mat, court, (.076, .064, .054), .018)
        if col: s.col_chemise(mat, pl)
        if boutons: s.patte(mat, boutons)
        return pl
    def patte(s, mat, boutons, z0=.535, z1=.84, n=5, r=.0075): s.ruban('patte', [(0, z1 + .02), (0, z0 - .04)], [.015, .015], .0022, .0024, mat); m = X.M(nom('nacre'), Base_Color=lin(boutons), Roughness=.25, Coat_Weight=.4).m; [s.bouton_a(0, z, r, m, 4, h=.0055) for z in np.linspace(z1, z0, n)]
    def col_chemise(s, mat, pl, h=.0045, long=.075):
        """Deux pointes rabattues et un pied de col."""
        a = np.linspace(.04, np.pi, 200); R, E = [], []
        for k in (1, -1):
            u, v = np.meshgrid(a, np.linspace(0, 1, 34), indexing='ij'); av = np.exp(-(u / .55) ** 2); r = .118 + .020 * v + .020 * v * av; dz = .030 * (1 - v) * 1. - (long * .45 + long * .60 * av) * v; P = np.stack([k * r * np.sin(u + .10 * v * av), .004 - r * np.cos(u + .10 * v * av), .905 - .030 * np.cos(u) + dz], -1).reshape(-1, 3).astype(F); R.append(P)
        P = np.concatenate(R)
        for _ in range(12): d = pl(P); m = d < h + .002; P[m] += gradient(pl, P[m]) * (h + .002 - d[m])[:, None]
        N = Nappe(P, np.full(len(P), .0024)); s.piece('col', N, P.min(0) - .02, P.max(0) + .02, mat, lambda v: {'q': np.stack([tour_(v) * .13, v[:, 2], v[:, 0] * 0], 1)}, n=8000, h=.0021)
    # -------------------------------------------------------------- vestes et manteaux
    def jupe_f(s, z0, r0, plis=14, amp=.008, haut=.56, k=.06, e=.024):
        """Le bas évasé d'une robe ou d'un manteau."""
        g = 1 + .10 * s.c.g; zz = [z0 - .05, z0, z0 + .10, .38, .50, haut]; rr = [r0, r0, r0 * .985, max(r0 * .93, .262 * g), .262 * g, .245 * g]
        def f(P): an = np.arctan2(P[:, 0], P[:, 1] + .02); r = np.interp(P[:, 2], zz, rr).astype(F); d = (np.hypot(P[:, 0], (P[:, 1] + .025) * 1.05) - r - amp * np.sin(an * plis + .8 * B1(P, 5)) * lisse(haut, z0 + .08, P[:, 2])) * .88; return smax(d, P[:, 2] - haut, .03)
        return f
    def veste(s, mat, bas=.40, ouv=None, ferme=False, revers=None, boutons=None, double=False, jupe=None, poches=True, e=.030, r=(.082, .070, .060), rb=.0105):
        """ouv(z) : demi-largeur de l'ouverture ; ferme : boutonnée jusqu'au col."""
        ouv = ouv or (lambda z: .004 + .24 * np.maximum(z - .60, 0) + .10 * np.maximum(.56 - z, 0)); ju = s.jupe_f(bas, jupe, 10, .006, e=e) if jupe else None; pl0 = lambda P: s.base(P, e, r); plein = (lambda P: smin(pl0(P), ju(P), .04)) if ju else pl0; vo = lambda P: np.where(P[:, 1] < .0, np.abs(P[:, 0]) - (ouv(P[:, 2]) if not ferme else 0.), .2); rc = .124
        def f(P):
            d = plein(P); d = np.where(P[:, 2] < .50, np.maximum(d, -(d + .0085)), d) if ju else d; d = smax(d, bas - P[:, 2], .004); d = smax(d, -s.col_rond(P, rc), .005); d = smax(d, s.manche(P, False) + .004, .005)
            if ferme: return d + .0022 * np.exp(-((P[:, 0] - (.062 if double else .012)) / .0022) ** 2) * (P[:, 1] < 0)
            return smax(d, -vo(P), .005)
        s.piece('veste', f, (-.57, -.40 - .05 * s.c.g, bas - .01), (.57, .36, .97), mat, lambda v: {'q': q_corps(v, .25), '_qb': q_bras(v), '_bras': s.c.bras(v, r) - s.c.torse(v) + e}, sorte='habit' if not ju else 'manteau', n=34000); s.S = lambda P: np.minimum(plein(P), 9)
        if revers and not ferme:
            R, E = [], []; ha = .62 if not double else .66
            for k in (1, -1): u, v = np.meshgrid(np.linspace(0, 1, 190), np.linspace(0, 1, 60), indexing='ij'); z = ha + (.905 - ha) * u; w = ouv(z) - .004; lg = .074 * np.sin(np.pi * np.clip(.10 + u * .78, 0, 1)) ** .7 * (1 + .32 * lisse(.70, .73, u)); P = np.stack([k * (w + lg * v), z * 0, z + .014 * v], -1).reshape(-1, 3).astype(F); R.append(devant(plein, P, .0062)); E.append(np.full(len(P), .0025))
            N = Nappe(np.concatenate(R), np.concatenate(E)); s.piece('revers', N, (-.26, -.36, ha - .03), (.26, .05, .95), revers, lambda v: {'q': q_corps(v, .25)}, n=9000, h=.0022); a = np.linspace(.75, 2 * np.pi - .75, 220); u, v = np.meshgrid(a, np.linspace(0, 1, 26), indexing='ij'); r_ = .124 + .022 * v; P = np.stack([r_ * np.sin(u), .004 - r_ * np.cos(u), .925 - .022 * np.cos(u) - .036 * v ** 1.5], -1).reshape(-1, 3).astype(F)
            for _ in range(10): d = plein(P); m = d < .006; P[m] += gradient(plein, P[m]) * (.006 - d[m])[:, None]
            s.piece('col-veste', Nappe(P, np.full(len(P), .0028)), P.min(0) - .02, P.max(0) + .02, revers, lambda v: {'q': q_corps(v, .13)}, n=6000, h=.0024)
        if poches:
            for k in (1, -1): s.ruban('rabat', [(k * .100, .505), (k * .175, .512)], [.017, .017], .0042, .0024, mat, n=1500)
        if boutons:
            z = {True: (.86, .765, .67, .575, .48), False: (.595,)}[ferme] if not double else (.80, .70, .60, .50)[0 if ferme else 1:]; z = [q for q in z if q > bas + .02]
            for q in z:
                for x in ((-.050, .050) if double else (.0,)): s.bouton_a(x, q, rb, boutons, 0 if 'laiton' in boutons.name else 4)
        return plein
    def zip(s, z0=.42, z1=.88, x=0.): ml = X.laiton(nom('zip'), '#C9CCD2'); P = devant(s.S, np.stack([np.where(np.arange(74) % 2, x + .0022, x - .0022), np.zeros(74), np.linspace(z1, z0, 74)], 1).astype(F), .0016); s.P.append(dict(nom=nom('zip'), tubes=[np.stack([p - V(.0028, 0, 0), p + V(.0028, 0, 0)]) for p in P], r=.0016, mat=ml, sorte='habit')); p = devant(s.S, V(x, 0, z1 - .01)[None], .004)[0]; s.piece('tirette', lambda Q: boite(Q - p + V(0, 0, .014), (.0040, .0012, .012), .0012), p - .04, p + .04, ml, n=600, h=.0012)
    def ceinture_cote(s, mat, z=.405, e=.026):
        f = lambda P: smax(np.abs(s.c.torse(P) - e + .006) - .006, np.abs(P[:, 2] - z) - .024, .006); s.piece('bord-cote', f, (-.35, -.36, z - .04), (.35, .34, z + .04), mat, n=7000)
    # -------------------------------------------------------------- robes et jupes
    def robe(s, mat, bas=.135, r0=.315, manches='courtes', plis=16, ceinture=None, bord=None, ras=.120):
        ju = s.jupe_f(bas, r0, plis, .013, .60, e=.014); r = {'courtes': (.090, .072, .060), 'longues': (.076, .064, .054)}[manches]; co = manches == 'courtes'; pl = lambda P: smin(s.base(P, .013, r), ju(P), .035)
        def f(P): d = pl(P); d = np.where(P[:, 2] < .46, np.maximum(d, -(d + .006)), d); return smax(smax(smax(d, bas + .010 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * plis / 2) - P[:, 2], .004), -s.col_rond(P, ras), .005), s.manche(P, co) + (.02 if co else 0), .005)
        s.piece('robe', f, (-.57, -.40, bas - .03), (.57, .36, .96), mat, lambda v: {'q': q_corps(v, .25), '_qb': q_bras(v), '_bras': s.c.bras(v, r) - s.c.torse(v) + .013}, sorte='manteau', n=42000); s.S = pl
        if ceinture: s.ceinture(ceinture, .605, .017, None, sur=pl); s.noeud(ceinture, (0, .605), .055, dos=True)
        if bord: s.bord_col(bord, pl, ras, .0070)
    def jupe(s, mat, bas=.135, r0=.315, plis=16):
        ju = s.jupe_f(bas, r0, plis, .013, .56); f = lambda P: smax(smax(np.maximum(ju(P), -(ju(P) + .006)), bas - P[:, 2], .004), P[:, 2] - .545, .004); s.piece('jupe', f, (-.36, -.40, bas - .02), (.36, .36, .56), mat, lambda v: {'q': q_corps(v, .25)}, sorte='jupe', n=26000)
    def ceinture(s, mat, z=.475, l=.016, boucle='#C99A45', e=.022, sur=None):
        g = s.c; f = lambda P: smax(np.abs(sur(P) - .0030 if sur else g.torse(P) - e) - .0042, np.abs(P[:, 2] - z) - l, .003); s.piece('ceinture', f, (-.37, -.40, z - .05), (.37, .37, z + .05), mat, n=6000)
        if boucle: S0 = s.S; s.S = lambda P: g.torse(P) - e - .004; p = devant(s.S, V(0, 0, z)[None], .003)[0]; m = X.laiton(nom('boucle'), boucle); s.piece('boucle', lambda P: np.minimum(np.maximum(boite(P - p, (.021, .0024, l * .95), .002), -boite(P - p, (.0145, .02, l * .55), .001)), os_(P, p + V(-.004, -.002, 0), p + V(.018, -.004, 0), .0019, .0019)), p - .05, p + .05, m, n=2200, h=.0016); s.S = S0
    # -------------------------------------------------------------- les bas
    def bas_f(s, r=(.114, .096, .086), e=.0165): return lambda P: smin(s.c.torse(P) - e, s.j(P, r), .028) - .0028 * B2(P, 9) - s.plis_entre(P)
    def j(s, P, r): z = P[:, 2]; Q = sym(P); a = np.arctan2(Q[:, 0] - .13, -P[:, 1]); b = B1(P, 13); return s.c.jambes(P, r) - .0056 * np.exp(-((z - .125) / .050) ** 2) * np.sin(z / .0088 + b * 2.2 + a * .7) - .0042 * np.exp(-((z - .26) / .045) ** 2) * np.sin(z / .0115 + b * 2.6 - a)
    def plis_entre(s, P): Q = sym(P); e = np.linalg.norm(Q - V(.02, -.14, .385), axis=1); return .0045 * np.exp(-(e / .09) ** 2) * np.sin((P[:, 2] + Q[:, 0] * .9) / .0105 + B1(P, 13) * 2)
    def pantalon(s, mat, revers=False, ceinture='#3A2417', haut=.49, bas=.085, r=(.114, .096, .086), poches=True, jean=False, boucle='#C99A45'):
        pl = s.bas_f(r); f = lambda P: smax(smax(pl(P) - (.0080 * lisse(.132, .127, P[:, 2]) if revers else 0.), P[:, 2] - haut, .004), bas - P[:, 2], .004); Q = sym
        us = lambda v: np.clip(np.exp(-((v[:, 2] - bas) / .004) ** 2) + .55 * np.exp(-(np.linalg.norm(sym(v) - V(.13, -.13, .235), axis=1) / .055) ** 2) + np.exp(-((v[:, 2] - .1325) / .003) ** 2) * revers, 0, 1); s.piece('pantalon', f, (-.34, -.34, bas - .01), (.34, .30, haut + .01), mat, lambda v: {'q': np.where((v[:, 2] < .36)[:, None], q_jambes(v), q_corps(v)), 'usure': us(v)}, sorte='jambe', n=26000); S0 = s.S; s.S = f
        if poches:
            for k in (1, -1): s.couture(np.array([(k * .10, -.25, .468), (k * .16, -.22, .440), (k * .205, -.15, .432)]), f)
        if jean:
            for k in (1, -1): s.couture(np.array([(k * .235, .0, .46), (k * .225, .0, .35), (k * .225, .0, .15)]), f)
            s.couture(np.array([(0, -.3, .46), (0, -.3, .36)]), f)
        s.S = S0
        if ceinture: s.ceinture(X.cuir(nom('cuir'), ceinture), haut - .012, .014, boucle, .0185)
    def salopette(s, mat, laiton):
        c = s.c; g = c.g; x0 = .118
        def zone(P): x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; b = z - (.585 + .015 * np.cos(x * 9)); de = np.where(y < .02, np.maximum(x - x0 + .10 * (z - .70), z - .782), .2); do = np.where(y >= .02, np.maximum(x - .105 + .55 * (z - .66), z - .74), .2); return smin(b, np.minimum(de, do), .075)
        r = (.118, .102, .092); pl = lambda P: smin(c.torse(P) - .0215, s.j(P, r), .028) - s.plis_entre(P) - .0028 * B2(P, 9); po = lambda P: np.where(P[:, 1] < 0, np.maximum(np.abs(P[:, 0]) - .066, np.maximum(P[:, 2] - .735, .628 + .35 * np.maximum(np.abs(P[:, 0]) - .045, 0) - P[:, 2])), 1)
        def f(P): z = P[:, 2]; d = pl(P) - .0040 * lisse(.0015, -.0015, po(P)) - .0085 * lisse(.142, .137, z); zo = zone(P); d = d - .002 * lisse(-.0165, -.0145, zo) * (z > .5); return smax(smax(d, zo, .0035), .094 - z, .004)
        us = lambda v: np.clip(np.exp(-((zone(v) + .002) / .004) ** 2) * (v[:, 2] > .3) + np.exp(-((v[:, 2] - .095) / .004) ** 2) + .55 * np.exp(-(np.linalg.norm(sym(v) - V(.13, -.13, .235), axis=1) / .055) ** 2) + np.exp(-((v[:, 2] - .1425) / .003) ** 2) + .7 * np.exp(-(po(v) / .0022) ** 2), 0, 1)
        s.piece('salopette', f, (-.34, -.36, .085), (.34, .30, .80), mat, lambda v: {'q': np.where((v[:, 2] < .40)[:, None], q_jambes(v), q_corps(v)), 'usure': us(v)}, n=44000); S0 = s.S; dess = lambda P: smin(S0(P), smax(pl(P), zone(P), .003), .035)
        for k in (1, -1):
            L = np.array([(k * .092, -.20, .745), (k * .098, -.17, .80), (k * .104, -.11, .87), (k * .108, -.03, .925), (k * .102, .05, .915), (k * .085, .12, .85), (k * .055, .19, .75), (k * .045, .22, .68)]); N, L, Sd, Nr = s.bretelle(L, dess, mat); p = L[16] + Nr[16] * .0042; s.bouton(p, Nr[16], .0125, laiton, 0)
            for e in (.0135, -.0135): l = reechant(L[6:-4] + Sd[6:-4] * e + Nr[6:-4] * .0028, .0012); s.fils += [l[i:i + 5] for i in range(0, len(l) - 4, 6)]
        x = lambda *p: np.array([(a, -.28, b) for a, b in p]); D = .0045
        for q in (x((-.0615, .728), (-.0615, .636), (-.045, .6325), (.045, .6325), (.0615, .636), (.0615, .728)), x((-.061, .7265), (.061, .7265)), x((-.061, .722), (.061, .722)), x((-.108, .773), (.108, .773)), x((0, .60), (0, .40)), x((.004, .60), (.004, .42))): s.couture(q, f)
        for k in (1, -1): s.couture(np.array([(k * .235, -.05, .575), (k * .20, -.13, .53), (k * .13, -.215, .515), (k * .118, -.235, .565)]), f); s.couture(np.array([(k * .23, .02, .55), (k * .225, .0, .40), (k * .235, .0, .25), (k * .235, .0, .15)]), f); w = np.linspace(-np.pi, np.pi, 60); s.couture(np.stack([k * .135 + .1 * np.sin(w), -.1 * np.cos(w), w * 0 + .1015], 1), f); p = coller(f, np.array([(k * .222, -.09, .50)]), .0014)[0]; s.bouton(p, gradient(f, p[None])[0], .0085, laiton, 0)
        s.S = lambda P: np.minimum(S0(P), smax(pl(P), zone(P), .003))
    def bretelle(s, L, surf, mat, large=.017, ep=.0026):
        L = coller(surf, courbe(L, 260), .0065); N = gradient(surf, L, .012); L = gaussian_filter1d(L, 9, axis=0, mode='nearest'); N = gaussian_filter1d(N, 14, axis=0); N /= np.linalg.norm(N, axis=1, keepdims=True); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True); v = np.linspace(-1, 1, 23); lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; P = (L[:, None] + S[:, None] * v[None, :, None] * large).astype(F); uv = np.stack(np.broadcast_arrays(v[None] * large, lu[:, None]), -1).reshape(-1, 2).astype(F); B = Nappe(P.reshape(-1, 3), np.full(P.shape[0] * 23, ep), uv); s.piece('bretelle', B, L.min(0) - .03, L.max(0) + .03, mat, lambda v: (lambda q: {'q': np.c_[q, q[:, 0] * 0], 'usure': np.exp(-((np.abs(q[:, 0]) - large) / .0025) ** 2)})(B.lieu(v)[1]), n=6000, h=.0021); return B, L, S, N
    def bretelles(s, mat, laiton):
        for k in (1, -1):
            L = np.array([(k * .085, -.24, .50), (k * .088, -.23, .64), (k * .096, -.17, .80), (k * .104, -.11, .87), (k * .108, -.03, .925), (k * .102, .05, .915), (k * .085, .12, .85), (k * .040, .21, .66), (k * .035, .22, .52)]); s.bretelle(L, s.S, mat, .011)
            s.bouton_a(k * .085, .515, .008, laiton, 0, h=.0075)
    def tablier(s, mat, long=.20, bavette=.80):
        x = np.linspace(-1, 1, 200); u, w = np.meshgrid(x, np.linspace(0, 1, 240), indexing='ij'); z = long + (bavette - long) * w; lg = .105 + .115 * lisse(.62, .53, z); P = devant(lambda P: np.minimum(s.S(P), smin(s.c.torse(P) - .026, s.c.jambes(P, (.125, .115, .110)), .08)), np.stack([u * lg, z * 0, z], -1).reshape(-1, 3).astype(F), .0065); P[:, 1] -= .006 * np.maximum(0, np.sin(P[:, 0] * 55)) * lisse(.42, .22, P[:, 2]); N = Nappe(P, np.full(len(P), .0024)); s.piece('tablier', N, P.min(0) - .02, P.max(0) + .02, mat, lambda v: {'q': np.stack([v[:, 0], v[:, 2], v[:, 0] * 0], 1), 'usure': v[:, 0] * 0}, sorte='jupe', n=16000, h=.0024); s.ceinture(mat, .575, .010, None, sur=s.S); s.noeud(mat, (0, .575), .06, dos=True)
        s.bretelle(np.array([(-.095, -.2, .79), (-.105, -.10, .885), (-.105, .02, .925), (-.06, .11, .90), (0, .13, .885), (.06, .11, .90), (.105, .02, .925), (.105, -.10, .885), (.095, -.2, .79)]), s.S, mat, .008)
    # -------------------------------------------------------------- autour du cou
    def foulard(s, mat, pend=None, r=.0245, tricot=False):
        """Foulard noué ; pend : longueur d'un pan d'écharpe qui tombe devant."""
        su = s.S; R = lambda t: .128 + .012 * np.cos(t); hz = lambda t: .925 - .040 * np.cos(t)
        def tr(P): t = tour_(P); r_, z = np.linalg.norm(P[:, :2] - V(0, .004), axis=1) - R(t), P[:, 2] - hz(t); an = np.arctan2(z, r_); b = B1(P, 9); return (np.sqrt(r_ ** 2 + (z / 1.35) ** 2) - (r + (.0032 * np.sin(an * 3 + t * 5 + b * 1.6) + .0016 * np.sin(an * 7 - t * 9 + b * 2)) * (1. if not tricot else .7))) * .8
        L, E = [], []
        if not pend:
            for k, x1, z1 in ((1, .085, .795), (-1, -.050, .785)): u, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(-1, 1, 51), indexing='ij'); w = .010 + .034 * np.sin(np.pi * np.clip(u * .62, 0, 1)) * (1 - lisse(.62, 1, u) * .92); p = devant(su, np.stack([.012 + (x1 - .012) * u + w * v * .75, u * 0, .868 + (z1 - .868) * u + k * w * v * .55], -1).reshape(-1, 3).astype(F), .0065); h = (.0025 + .006 * (1 - lisse(0, .5, u)) + .0035 * np.sin(v * 5 + u * 4) * lisse(0, .3, u)).ravel(); p[:, 1] -= h + .002 + .030 * (1 - lisse(0, .35, u.ravel())); L.append(p); E.append(np.full(len(p), .0019))
            pt = Nappe(np.concatenate(L), np.concatenate(E)); K = V(.012, -.172, .868); f = lambda P: smin(smin(tr(P), ell(P, K, (.024, .020, .021)) + .0018 * np.sin((P[:, 0] + P[:, 2] * .6) / .0036 + B1(P, 9)), .006), pt(P), .004); lo, hi = (-.19, -.31, .74), (.19, .18, 1.01)
        else:
            u, v = np.meshgrid(np.linspace(0, 1, 220), np.linspace(-1, 1, 61), indexing='ij'); w = .040 + .010 * u; p = devant(su, np.stack([-.060 - .020 * u + w * v, u * 0, .905 - pend * u], -1).reshape(-1, 3).astype(F), .009); p[:, 1] -= (.004 * np.sin(v * 4 + u * 3).ravel() + .022 * (1 - lisse(0, .22, u.ravel()))); pt = Nappe(p, np.full(len(p), .0050)); f = lambda P: smin(tr(P), pt(P), .008); lo, hi = (-.19, -.37, .88 - pend), (.19, .18, 1.01); g = np.random.default_rng(1); b = p.reshape(220, 61, 3)[-1, 3:-3:4]; s.P.append(dict(nom=nom('franges'), tubes=[courbe([q, q + V(g.normal(0, .003), -.004, -.014), q + V(g.normal(0, .005), -.002, -.032)], 8) for q in b for _ in (0, 1)], r=.0021, mat=mat, sorte='habit'))
        s.piece('foulard', f, lo, hi, mat, lambda v: {'q': np.where((tr(v) < .004)[:, None], np.stack([tour_(v) * .14 + .3, v[:, 2] * 1.2, v[:, 2] * 0], 1), np.stack([v[:, 0], v[:, 2], v[:, 0] * 0], 1))}, n=16000, h=.0026)
    def cravate(s, mat, z1=.50, f=None): f = f or s.S; s.ruban('cravate', [(0, .885), (.003, .74), (0, z1)], [.015, .027, .036, .004], .006, .0026, mat, f=f, bomb=.006, n=5000); p = devant(f, V(0, 0, .885)[None], .012)[0]; s.piece('noeud', lambda P: ell(P, p, (.024 * 1, .017, .020)) + .0012 * np.sin(P[:, 0] / .004), p - .05, p + .05, mat, n=2000)
    def noeud(s, mat, ou, l=.05, dos=False, haut=.55):
        """Un nœud papillon, ou un nœud de ceinture dans le dos."""
        k = -1 if dos else 1; p = devant(s.S, V(ou[0], 0, ou[1])[None], .014, k)[0]
        def f(P): q = P - p; x = np.abs(q[:, 0]); w = l * haut * (.30 + .70 * lisse(.0, l, x)); d = ell(np.stack([x - l * .55, q[:, 1] * 1., q[:, 2]], 1), (0, 0, 0), (l * .56, .013, 1.)) ; d = np.maximum(d, np.abs(q[:, 2]) - w) ; d = smax(d, x - l, .006) - .0022 - .0020 * np.sin(np.arctan2(q[:, 2], x + .006) * 9) * lisse(l, .01, x); return smin(d, ell(q, (0, -.004 * k, 0), (.011, .014, .014)), .004)
        s.piece('noeud', f, p - V(l + .02, .04, l + .02), p + V(l + .02, .04, l + .02), mat, n=5000, h=.0022)
    def echarpe_tri(s, c1='#1F3F95', c2='#F2ECDF', c3='#B5232B'):
        m = X.M(nom('sash')); x, y, _ = m.sep(m.attr('q', True)); a = m.mel(m.math('GREATER_THAN', x, -.012), lin(c1), lin(c2)); a = m.mel(m.math('GREATER_THAN', x, .012), a, lin(c3)); m.met(m.b, Base_Color=a, Roughness=.4, Sheen_Weight=.4); m.bosse(m.math('SINE', m.math('MULTIPLY', x, 2600.)), .0004, .5); s.ruban('echarpe', [(.150, .86), (.02, .68), (-.262, .49)], [.036, .036, .036], .0068, .0020, m.m, bomb=.002)
    def medaille(s, coul='#D9A83A', z=.66, r=.030, chaine=True):
        m = X.laiton(nom('or'), coul); s.bouton_a(0, z, r, m, 0, h=.006)
        if chaine: a = np.linspace(-2.7, 2.7, 74); t = np.abs(a) / 2.7; P = np.stack([.125 * np.sin(a) * (t > .0) * np.minimum(1, .15 + t * 1.6), a * 0, z + r + .004 + (.93 - z - r) * t ** .75], 1).astype(F); av = np.abs(a) < 1.9; P[av] = devant(s.S, P[av], .006); P = P[av]; s.P.append(dict(nom=nom('chaine'), maillons=P, r=.0068, mat=m, sorte='habit'))
    # -------------------------------------------------------------- les pieds
    def baskets(s, coul, semelle='#F3F0E8', lacets='#F6F3EC'):
        c = V(.138, -.040, 0); cu = X.tissu(nom('toile'), coul); ca = X.M(nom('gomme'), Base_Color=lin(semelle), Roughness=.45).m
        dov = lambda Q: ell(Q * V(1, 1, 0) + V(0, 0, 0), (c[0], c[1], 0), (.066, .122, 1.)); sol = lambda P: smax(dov(sym(P)), np.abs(P[:, 2] - .017) - .016, .006) + .0012 * np.sin(P[:, 1] * 420) * (np.abs(P[:, 2] - .012) < .006)
        def emp(P): Q = sym(P); d = smin(ell(Q, (c[0], -.085, .030), (.058, .072, .048)), ell(Q, (c[0], .012, .050), (.053, .066, .062)), .05); d = smin(d, os_(Q, (c[0], .012, .06), (c[0], .010, .115), .052, .054), .02); d = smax(d, P[:, 2] - .112, .006); d = smax(d, -(np.hypot(Q[:, 0] - c[0], Q[:, 1] - .010) - .046 + 9 * (P[:, 2] < .10)), .004); return smax(d, .024 - P[:, 2], .004)
        s.piece('basket', emp, (-.21, -.18, .01), (.21, .10, .125), cu, lambda v: {'q': np.stack([v[:, 1], v[:, 2], v[:, 0] * 0], 1)}, sorte='pied', n=12000, h=.0026); s.piece('semelle', sol, (-.22, -.18, -.005), (.22, .10, .045), ca, sorte='pied', n=6000, h=.0026); s.piece('bout', lambda P: smax(emp(P) - .0022, P[:, 1] + .105 + .5 * (P[:, 2] - .05), .003), (-.21, -.18, .02), (.21, -.07, .1), ca, sorte='pied', n=4000, h=.0024); La = []
        for k in (1, -1):
            for i in range(4): y = -.075 + i * .020; w = .016 + .002 * i; La.append(coller(emp, courbe([(k * c[0] - w, y, .12), (k * c[0], y + .006 * (-1) ** i, .13), (k * c[0] + w, y, .12)], 16), .0022, 14))
            q = coller(emp, V(k * c[0], -.010, .13)[None], .004)[0]; La += [courbe([q, q + V(a * .022, -.010, .008), q + V(a * .034, -.012, -.006), q + V(a * .012, -.004, -.004)], 14) for a in (1, -1)]
        s.P.append(dict(nom=nom('lacets'), tubes=La, r=.0024, mat=X.coton(nom('lacet'), lacets), sorte='pied'))
