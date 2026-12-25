"""Un porko-citoyen refait, en trois looks : cinema, marionnette, vrai.  python citoyen.py look sortie.png vue [largeur] [échantillons] [pas_mm]"""
import bpy, sys, os, math, time, numpy as np; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from formes import *; import matieres as X
from matieres import lin
B1, B2 = Bruit(1), Bruit(7); T0 = time.time()
def dit(*a): print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)
C = lambda h: np.array(lin(h), F)
def melc(a, b, k): return a * (1 - k[:, None]) + b * k[:, None]
def sym(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
# ---------------------------------------------------------------- les trois têtes
def oreille(base, bout, larg, creux, pli=0, tombe=0, ep=.007, tour=(0, -1, 0)):
    """Feuille creuse le long d'une courbe. pli : enroulement de la pointe vers l'avant, tombe : gravité. Rend une Nappe et ses (u, v)."""
    a, b = V(*base), V(*bout); L = np.linalg.norm(b - a); ax = (b - a) / L; av = V(*tour); av = av - ax * (av @ ax); av /= np.linalg.norm(av); la = np.cross(ax, av); nu, nv = int(L / .0022), int(larg * 2.6 / .0022); u = np.linspace(0, 1, nu); ang = np.radians(pli) * lisse(.35, 1, u) + np.radians(tombe) * u ** 1.5
    dirs = np.cos(ang)[:, None] * ax + np.sin(ang)[:, None] * av; ctr = a + np.cumsum(dirs, 0) * L / nu; nor = -np.sin(ang)[:, None] * ax + np.cos(ang)[:, None] * av
    w = larg * (np.sin(np.pi * np.clip(u * .80 + .20, 0, 1)) ** .72) * (.80 + .3 * (1 - u)); v = np.linspace(-1, 1, nv); th = v[None] * creux * (1 - .45 * u[:, None]); rc = (w / np.maximum(creux * (1 - .45 * u), .05))[:, None]
    P = ctr[:, None] + (rc * np.sin(th))[..., None] * la + ((rc * (1 - np.cos(th))) * 1.)[..., None] * nor[:, None]; U = np.stack(np.broadcast_arrays(u[:, None], v[None]), -1); e = ep * (1.15 - .55 * u[:, None]) * (1 - .35 * v[None] ** 4)
    return Nappe(P.reshape(-1, 3).astype(F), np.broadcast_to(e, P.shape[:2]).ravel(), U.reshape(-1, 2).astype(F))
class Tete:
    """Crâne, museau, yeux, paupières, bouche, oreilles. Les réglages changent d'un look à l'autre."""
    def __init__(s, look):
        s.k = look; s.miroir = True
        if look == 'cinema':
            s.oeil = V(.083, -.133, 1.198); s.ro = .0525; s.haut, s.bas = 38, -40; s.groin = V(0, -.292, 1.083); s.rg = (.074, .056); s.inc = 14; s.ep = .0075
            s.or_ = [oreille((.150, .02, 1.295), (.320, .0, 1.545), .092, 1.05, 125, 0, .0080, (-.15, -1, 0)), oreille((-.150, .02, 1.295), (-.335, .0, 1.530), .092, 1.05, 60, 0, .0080, (.15, -1, 0))]
            s.bouche = [(-.122, 1.042), (-.098, 1.006), (-.050, .985), (.0, .979), (.050, .985), (.098, 1.006), (.126, 1.050)]
        elif look == 'marionnette':
            s.oeil = V(.066, -.150, 1.212); s.ro = .043; s.haut, s.bas = 40, -65; s.groin = V(0, -.290, 1.105); s.rg = (.085, .066); s.inc = 6; s.ep = .012
            s.or_ = [oreille((.150, .01, 1.275), (.400, -.03, 1.40), .100, .9, 30, 62, .009, (0, -.55, -1)), oreille((-.150, .01, 1.275), (-.400, -.03, 1.43), .100, .9, 30, 45, .009, (0, -.55, -1))]
            s.bouche = [(-.125, 1.030), (-.09, 1.003), (-.045, .990), (0, .986), (.045, .990), (.09, 1.003), (.125, 1.030)]
        else:
            s.oeil = V(.092, -.112, 1.212); s.ro = .0265; s.haut, s.bas = 30, -26; s.groin = V(0, -.385, 1.040); s.rg = (.060, .049); s.inc = -4; s.ep = .0055
            s.or_ = [oreille((.110, .030, 1.285), (.355, -.05, 1.480), .108, .95, 60, 75, .0055, (.25, -1, -.5)), oreille((-.110, .030, 1.285), (-.365, -.05, 1.500), .108, .95, 40, 62, .0055, (-.25, -1, -.5))]
            s.bouche = None
        a = np.radians(s.inc); s.ag = V(0, -math.cos(a), math.sin(a)); s.hg = V(0, math.sin(a), math.cos(a)); s.ligne = None
        if look == 'vrai': pts = [(-.088, -.165, 1.002), (-.078, -.21, .978), (-.064, -.27, .978), (-.050, -.325, .985), (-.030, -.362, .985), (0, -.374, .982), (.030, -.362, .985), (.050, -.325, .985), (.064, -.27, .978), (.080, -.21, .980), (.092, -.160, 1.010)]
        else: pts = [(x, -.35 + abs(x) * 1.2, z) for x, z in s.bouche]
        from scipy.interpolate import CubicSpline
        p = np.array(pts); q = CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, 160)).astype(F); s.ligne = coller(s.masse, q, 0, 25); s.tb = cKDTree(reechant(s.ligne, .0015)); s.nb = len(s.tb.data)
    def masse(s, P):
        Q = sym(P); k = s.k
        if k == 'cinema':
            d = ell(P, (0, .035, 1.190), (.205, .185, .162)); d = smin(d, ell(Q, (.100, -.045, 1.050), (.138, .145, .112)), .11); d = smin(d, os_(P, (0, -.10, 1.065), (0, -.235, 1.075), .118, .074), .07); d = smin(d, ell(Q, (.078, -.135, 1.262), (.055, .035, .022)), .05); d = smin(d, ell(P, (0, -.165, .972), (.072, .068, .040)), .045); d = smin(d, ell(Q, (.132, -.130, 1.055), (.046, .040, .040)), .05); d = smin(d, os_(P, (0, .02, .98), (0, .02, .86), .105, .110), .05)
        elif k == 'marionnette':
            d = ell(P, (0, .02, 1.165), (.205, .185, .165)); d = smin(d, ell(P, (0, -.055, 1.050), (.208, .165, .112)), .10); d = smin(d, os_(P, (0, -.12, 1.09), (0, -.245, 1.10), .105, .083), .05); d = smin(d, ell(P, (0, -.150, .985), (.105, .070, .042)), .035); d = smin(d, os_(P, (0, .02, .98), (0, .02, .86), .098, .100), .03)
        else:
            d = ell(P, (0, .065, 1.195), (.150, .160, .125)); d = smin(d, ell(Q, (.092, -.020, 1.060), (.105, .135, .105)), .09); d = smin(d, os_(P, (0, -.06, 1.130), (0, -.345, 1.040), .108, .058), .07); d = smin(d, os_(P, (0, -.08, 1.025), (0, -.318, .985), .078, .036), .035); d = smin(d, ell(Q, (.080, -.095, 1.250), (.045, .040, .020), rot('y', 14)), .04); d = smin(d, os_(P, (0, .04, 1.00), (0, .03, .85), .115, .115), .06); d = smin(d, ell(Q, (.060, -.225, 1.055), (.032, .075, .034)), .035)
            r = np.linalg.norm((P - V(0, -.30, 1.115)) * V(1, 1, 1), axis=1); m = np.exp(-((P[:, 2] - 1.105) / .045) ** 2) * lisse(-.36, -.31, P[:, 1]) * lisse(-.13, -.2, P[:, 1]); d = d + .0035 * m * np.sin(r / .0175 * 2 * np.pi * .5 + B1(P, 14) * .8)     # rides du museau
            d = d + .0022 * np.exp(-((np.linalg.norm(Q - s.oeil, axis=1) - .046) / .012) ** 2) * np.sin(np.linalg.norm(Q - s.oeil - V(0, 0, -.01), axis=1) / .0075 * np.pi) + .0012 * B1(P, 45) * lisse(.92, 1.0, P[:, 2]) - .004 * np.exp(-((P[:, 2] - .955 + .15 * P[:, 1]) / .012) ** 2) * -1
        return d
    def dans_groin(s, P): q = P - s.groin; return q[:, 0], q @ s.hg, q @ s.ag
    def __call__(s, P, fin=True):
        d = s.masse(P); Q = sym(P); u, v, w = s.dans_groin(P); k = s.k; ra, rb = s.rg; ep = {'cinema': .017, 'marionnette': .022, 'vrai': .015}[k]
        vv = v / rb * (1 - .10 * np.where(v < 0, 1, -1) * 1); rr = np.sqrt((u / ra) ** 2 + vv ** 2 + 1e-9); plat = (rr - 1) * min(ra, rb) * .95; pro = np.abs(w) - ep * .3; a = np.stack([np.maximum(plat + .012, 0), np.maximum(pro, 0)], 0); disque = np.sqrt((a ** 2).sum(0)) + np.minimum(np.maximum(plat + .012, pro), 0) - .012; disque -= .0045 * np.exp(-((rr - .90) / .13) ** 2) * (w > 0); d = smin(d, disque, .016 if k != 'marionnette' else .006)
        if k == 'marionnette': n = ell(np.stack([np.abs(u) - .030, v - .002, w - ep * .45 - .012], 1), (0, 0, 0), (.0135, .022, .012)); d = smax(d, -n, .007)
        else:
            n = ell(np.stack([np.abs(u) - ra * .40 - .10 * v, v - .001, w - ep * .5 - .002], 1), (0, 0, 0), (ra * .17, rb * .40, .026)); d = smax(d, -n, .010)
        for o in s.or_: d = smin(d, o(P), .030 if k != 'marionnette' else .010)
        q = Q - s.oeil; ah, ab = np.radians(s.haut), np.radians(s.bas); e = np.linalg.norm(q, axis=1); biais = {'cinema': .10, 'marionnette': .0, 'vrai': .28}[k]; q2 = q[:, 2] - biais * q[:, 0]
        ouv = smax(q2 * math.cos(ah) + q[:, 1] * math.sin(ah), -(q2 * math.cos(ab) + q[:, 1] * math.sin(ab)), .008); ouv = smax(ouv, q[:, 1] + s.ro * .12, .006); lid = smax(e - s.ro - s.ep, -ouv, .005); hors = smax(d, -(e - s.ro - s.ep * .5), .004 if k == 'marionnette' else .012); d = smin(hors, lid, .004 if k == 'marionnette' else .014); d = np.maximum(d, -(e - s.ro - .0006))
        t, i = s.tb.query(P, distance_upper_bound=.05, workers=-1); t = np.where(np.isfinite(t), t, .05); b = np.minimum(i, s.nb - 1) / s.nb; r = {'cinema': .0052, 'marionnette': .0045, 'vrai': .0036}[k] * np.sin(np.pi * np.clip(b, .03, .97)) ** .35; d = smax(d, -(t - r), .008)
        d = d + (.0009 if k != 'marionnette' else .0014) * B2(P, 22) if fin else d
        return d
    def couleurs(s, v):
        Q = sym(v); u, h, w = s.dans_groin(v); pal = {'cinema': ('#F2A896', '#EA7F76', '#E97F78', '#E2736E', '#7A2C30'), 'marionnette': ('#EFA79B', '#E88C86', '#D9767A', '#D9767A', '#6B2A30'), 'vrai': ('#DB9C88', '#CC7A6C', '#C46F64', '#BE6A60', '#5A2826')}[s.k]; b, joue, groin, creux, noir = map(C, pal); c = np.repeat(b[None], len(v), 0)
        if s.k != 'marionnette':
            jx = {'cinema': (.150, -.12, 1.085), 'vrai': (.10, -.10, 1.08)}[s.k]; c = melc(c, joue, (1. if s.k == 'cinema' else .75) * np.exp(-(np.linalg.norm(Q - V(*jx), axis=1) / .062) ** 2)); c = melc(c, joue, .5 * np.exp(-(np.linalg.norm(v - s.groin, axis=1) / .11) ** 2)); c = melc(c, creux, .55 * np.exp(-(np.maximum(np.linalg.norm(Q - s.oeil, axis=1) - s.ro - .004, 0) / .009) ** 2))
        rr = np.sqrt((u / s.rg[0]) ** 2 + (h / s.rg[1]) ** 2); g = (1 - lisse(.93, 1.08, rr)) * lisse(-.012, -.002, w); c = melc(c, groin, g if s.k == 'marionnette' else g * .8)
        n = np.exp(-(np.sqrt(((np.abs(u) - s.rg[0] * .40) / .011) ** 2 + (h / .020) ** 2)) ** 4) * lisse(.012, .0, w); c = melc(c, noir, n * .85)
        t, _ = s.tb.query(v, workers=-1); c = melc(c, noir, np.exp(-(t / (.0050 if s.k == 'cinema' else .0042)) ** 2) * .9)
        for o in s.or_:
            d, uv = o.lieu(v); N = gradient(o, v, .0015); dedans = lisse(-.2, .5, (N * V(0, -.8, .0)).sum(1) + (N * (V(*(0, 0, -.4)) if s.k == 'marionnette' else V(0, -.2, .2))).sum(1)); k = np.exp(-(np.maximum(d, 0) / .006) ** 2) * lisse(.0, .22, uv[:, 0]) * lisse(1., .72, np.abs(uv[:, 1])); c = melc(c, creux, k * dedans * .85)
        if s.k == 'vrai': c = melc(c, C('#7A5548'), .55 * lisse(1.1, 1.9, B1(v, 9)) * lisse(-.25, -.1, v[:, 1]))
        return c
# ---------------------------------------------------------------- le corps et les habits
EP = {1: (.172, .005, .800), -1: (-.172, .005, .800)}; CO = {1: (.292, .040, .650), -1: (-.315, .015, .690)}; PO = {1: (.330, -.055, .515), -1: (-.415, -.080, .815)}
JB = ((.108, .0, .42), (.128, -.018, .22), (.135, .0, .07))
def torse(P): d = ell(P, (0, -.030, .545), (.244, .232, .206)); d = smin(d, ell(P, (0, .005, .765), (.170, .140, .150)), .12); return smin(d, ell(P, (0, .02, .43), (.200, .185, .118)), .08)
def bras(P, r=(.066, .054, .043)): return np.minimum(*(smin(os_(P, EP[c], CO[c], r[0], r[1]), os_(P, CO[c], PO[c], r[1], r[2]), .012) for c in (1, -1)))
def jambes(P, r=(.106, .082, .066)): Q = sym(P); return smin(os_(Q, *JB[:2], r[0], r[1]), os_(Q, *JB[1:], r[1], r[2]), .02)
def plis_bras(P):
    d = 0
    for c in (1, -1):
        s = le_long(P, EP[c], CO[c]); L = np.linalg.norm(V(*CO[c]) - V(*EP[c])); z = np.linalg.norm(P - V(*CO[c]), axis=1); m = np.linalg.norm(P - V(*PO[c]), axis=1); b = B1(P, 16)
        d = d + .0055 * np.exp(-(z / .060) ** 2) * np.sin(z / .0115 + b * 2.4 + P[:, 1] * 30) + .0045 * np.exp(-((m - .045) / .05) ** 2) * np.sin(m / .0085 + b * 2.) + .004 * np.exp(-(np.linalg.norm(P - V(*EP[c]), axis=1) / .075) ** 2) * np.sin(s / .012 + b * 2.6)
    return d
def maillot_plein(P): b = bras(P, (.074, .062, .052)); return smin(torse(P) - .011, b, .035) - plis_bras(P) - .0022 * B2(P, 11)
def maillot(P):
    d = maillot_plein(P); d = smax(d, .40 - P[:, 2], .004); d = smax(d, -(np.linalg.norm((P - V(0, .0, .955)) * V(1, 1, .9), axis=1) - .125), .005)
    for c in (1, -1): a = le_long(P, CO[c], PO[c]) - np.linalg.norm(V(*PO[c]) - V(*CO[c])); pres = np.linalg.norm(P - V(*PO[c]), axis=1) < .14; d = np.where(pres, smax(d, a - .010, .005), d)
    return d
def zone_salopette(P):
    """Négatif là où il y a du jean : jambes, bavette devant, dos plus bas."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; bas = z - (.585 + .015 * np.cos(x * 9)); dev = np.where(y < .02, np.maximum(x - .118 + .10 * (z - .70), z - .782), .2); dos = np.where(y >= .02, np.maximum(x - .105 + .55 * (z - .66), z - .74), .2); return smin(bas, np.minimum(dev, dos), .075)
def salopette_pleine(P):
    j = jambes(P, (.118, .102, .092)); z = P[:, 2]; Q = sym(P); a = np.arctan2(Q[:, 0] - .13, -P[:, 1]); b = B1(P, 13); j = j - .0062 * np.exp(-((z - .135) / .055) ** 2) * np.sin(z / .0088 + b * 2.2 + a * .7) - .0045 * np.exp(-((z - .27) / .045) ** 2) * np.sin(z / .0115 + b * 2.6 - a) ; d = smin(torse(P) - .0215, j, .028); e = np.linalg.norm(Q - V(.02, -.14, .385), axis=1)
    return d - .0045 * np.exp(-(e / .09) ** 2) * np.sin((z * 1. + Q[:, 0] * .9) / .0105 + b * 2.) - .0028 * B2(P, 9) - .0035 * np.exp(-((z - .585) / .02) ** 2) * (np.abs(P[:, 0]) > .1)
def poche(P): return np.where(P[:, 1] < 0, np.maximum(np.abs(P[:, 0]) - .066, np.maximum(P[:, 2] - .735, .628 + .35 * np.maximum(np.abs(P[:, 0]) - .045, 0) - P[:, 2])), 1)
def salopette(P):
    d = salopette_pleine(P); z = P[:, 2]; d = d - .0040 * lisse(.0015, -.0015, poche(P)); d = d - .0085 * lisse(.142, .137, z); d = d - .002 * lisse(-.0165, -.0145, zone_salopette(P)) * (z > .5); d = smax(d, zone_salopette(P), .0035); return smax(d, .094 - z, .004)
def mains(P, look):
    d = np.full(len(P), 1., F); k = np.zeros(len(P), F)
    for c in (1, -1):
        a, b = V(*CO[c]), V(*PO[c]); t = (b - a) / np.linalg.norm(b - a); n = V(0, -1, .1) if c < 0 else V(c * .6, -1, 0); n = n - t * (n @ t); n /= np.linalg.norm(n); s = np.cross(t, n); m = os_(P, b - t * .06, b + t * .012, .036, .037); m = smin(m, ell(P, b + t * .045, (.040, .030, .040)), .02)
        for q, o, L in ((1, .42, .060), (-1, .42, .060)):
            u = t * math.cos(o) + s * q * math.sin(o); r0 = b + t * .052 + s * q * .017; r1 = r0 + (u * .6 + t * .4) * L + n * .012; f = os_(P, r0, r1, .0225, .0185); al = le_long(P, r0, r1) / np.linalg.norm(r1 - r0); ong = lisse(.60, .66, al) * (f < .02); f = f - .0022 * ong * (look != 'marionnette'); m = smin(m, f, .010); k = np.where(f < .006, np.maximum(k, ong), k)
        d = np.minimum(d, m)
    return d, k
def sabots(P):
    Q = sym(P); c = V(.137, -.030, .050); y = Q[:, 1]; b = ell(Q, c, (.066, .098, .062)); b = smin(b, ell(Q, c + V(0, .02, .03), (.060, .062, .045)), .03); b = b + .0030 * np.exp(-((Q[:, 2] - .068 - .15 * (y + .03)) / .006) ** 2); fente = np.maximum(np.abs(Q[:, 0] - .137) - .0045 - .10 * np.maximum(-y - .06, 0), y + .040); b = smax(b, -fente, .010); b = smax(b, .002 - Q[:, 2], .006); return smin(b, os_(Q, (.137, .0, .07), (.130, -.01, .2), .052, .055), .012)
def queue(): t = np.linspace(0, 1, 400); a = t * 4.4 * np.pi; r = .028 * lisse(0, .25, t); P = np.stack([r * np.sin(a), .215 + .11 * t, .47 + .04 * t + r * np.cos(a) - .028 * lisse(0, .25, t)], 1); return Nappe(P.astype(F), .0125 - .0075 * t)
from scipy.ndimage import gaussian_filter1d
def bretelle(c, surf, large=.017):
    L = np.array([(c * .092, -.20, .745), (c * .098, -.17, .80), (c * .104, -.11, .87), (c * .108, -.03, .925), (c * .102, .05, .915), (c * .085, .12, .85), (c * .055, .19, .75), (c * .045, .22, .68)], F)
    from scipy.interpolate import CubicSpline
    L = coller(surf, CubicSpline(np.linspace(0, 1, len(L)), L)(np.linspace(0, 1, 260)).astype(F), .0065); N = gradient(surf, L, .012); L = gaussian_filter1d(L, 9, axis=0, mode='nearest'); N = gaussian_filter1d(N, 14, axis=0); N /= np.linalg.norm(N, axis=1, keepdims=True); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True); v = np.linspace(-1, 1, 23); lu = np.linspace(0, np.linalg.norm(np.diff(L, axis=0), axis=1).sum(), 260)
    P = (L[:, None] + S[:, None] * v[None, :, None] * large).astype(F); uv = np.stack(np.broadcast_arrays(v[None] * large, lu[:, None]), -1); return Nappe(P.reshape(-1, 3), np.full(P.shape[0] * 23, .0026), uv.reshape(-1, 2).astype(F)), L, S, N
def tour_(P, c=(0, 0)): return np.arctan2(P[:, 0] - c[0], -(P[:, 1] - c[1]))
def q_corps(P, r=.2): return np.stack([tour_(P) * r, P[:, 2], P[:, 2] * 0], 1)
def q_bras(P, plus=0):
    q = np.zeros((len(P), 3), F); s = np.zeros(len(P), F)
    for c in (1, -1):
        L1 = np.linalg.norm(V(*CO[c]) - V(*EP[c])); a1, a2 = le_long(P, EP[c], CO[c]), le_long(P, CO[c], PO[c]); k = lisse(-.02, .02, np.linalg.norm(P - V(*EP[c]), axis=1) - np.linalg.norm(P - V(*PO[c]), axis=1)); l = np.where(P[:, 0] * c > 0, 1, 0).astype(bool); al = a1 * (1 - k) + (L1 + a2) * k; t = V(*CO[c]) - V(*EP[c]); t /= np.linalg.norm(t); n = np.cross(t, V(0, 1, 0)); n /= np.linalg.norm(n); m = np.cross(t, n); r = P - V(*EP[c]); an = np.arctan2(r @ n, -(r @ m)); q[l] = np.stack([an * .06, al, al * 0], 1)[l]; s[l] = al[l]
    return q, s
def devant(surf, p, h):
    """Avance chaque point vers +y jusqu'à toucher la surface, à la hauteur h."""
    p = np.array(p, F); p[:, 1] = -.30
    for _ in range(40): p[:, 1] += np.clip(surf(p) - h, -.02, .02) * .8
    return p
def foulard(look, surf):
    """Un foulard roulé autour du cou, nœud devant et deux pointes."""
    a = lambda P: tour_(P); R = lambda t: .124 + .012 * np.cos(t); hz = lambda t: .925 - .040 * np.cos(t)
    def f(P):
        t = a(P); q = np.stack([R(t) * np.sin(t), -R(t) * np.cos(t) + .004, hz(t)], 1); r_, z = np.linalg.norm(P[:, :2] - V(0, .004), axis=1) - R(t), P[:, 2] - hz(t); an = np.arctan2(z, r_); b = B1(P, 9); d = np.sqrt((r_ / 1.) ** 2 + (z / 1.35) ** 2) - (.0245 + .0032 * np.sin(an * 3 + t * 5 + b * 1.6) + .0016 * np.sin(an * 7 - t * 9 + b * 2)); d = d * .8
        k = V(.012, -.168, .868); n = ell(P, k, (.024, .020, .021)) + .0018 * np.sin((P[:, 0] + P[:, 2] * .6) / .0036 + b); d = smin(d, n, .006)
        return smin(d, pt(P), .004)
    L = []; E = []
    for s, x1, z1 in ((1, .085, .795), (-1, -.050, .785)):
        u = np.linspace(0, 1, 60)[:, None]; v = np.linspace(-1, 1, 41)[None]; w = .010 + .034 * np.sin(np.pi * np.clip(u * .62, 0, 1)) * (1 - lisse(.62, 1, u) * .92); X_ = .012 + (x1 - .012) * u + w * v * .75; Z = .868 + (z1 - .868) * u + s * w * v * .55; Y = np.full_like(X_, -.24); p = np.stack([X_, Y, Z], -1).reshape(-1, 3).astype(F); p = devant(surf, p, .0045 + .0085 * lisse(.055, .075, np.abs(p[:, 0]))); h = (.0025 + .006 * (1 - lisse(0, .5, u)) + .0035 * np.sin(v * 5 + u * 4) * lisse(0, .3, u)).ravel(); p[:, 1] -= h + .002 + .030 * (1 - lisse(0, .35, np.broadcast_to(u, X_.shape).ravel())); L.append(p); E.append(np.full(len(p), .0019))
    pt = Nappe(np.concatenate(L), np.concatenate(E)); v, t = mailler(f, (-.19, -.25, .74), (.19, .18, 1.01), .0022); return v, t
def bouton(p, n, r, mat, trous=0, ep=.0035):
    """Un bouton tourné : rebord, creux, trous de couture."""
    t = V(0, 0, 1); a = np.cross(n, t); a /= np.linalg.norm(a); b = np.cross(n, a); R = np.stack([a, b, n], 1)
    def f(P):
        q = (P - p) @ R; d = np.hypot(q[:, 0], q[:, 1]); e = np.stack([np.maximum(d - r + .001, 0), np.maximum(np.abs(q[:, 2]) - ep * .5 + .001, 0)]); s = np.sqrt((e ** 2).sum(0)) - .001 + np.minimum(np.maximum(d - r + .001, np.abs(q[:, 2]) - ep * .5 + .001), 0); s = smax(s, -ell(q, (0, 0, ep * .5 + .0002), (r * .74, r * .74, ep * .42)), .001)
        for i in range(trous): x = 2 * math.pi * i / trous + .5; s = np.maximum(s, -(np.hypot(q[:, 0] - math.cos(x) * r * .28, q[:, 1] - math.sin(x) * r * .28) - r * .11))
        return s
    v, t = mailler(f, p - r - .006, p + r + .006, r / 26); return objet('bouton', v, t, mat)
# ---------------------------------------------------------------- poils et coiffures
def duvet(nom, v, t, sdf, n, long, r, mat, poids=None, graine=0, couche=.75, frise=0, col=None, pts=5, vers=None):
    """Poils courts couchés vers l'arrière et le bas ; frise > 0 : fibres de laine en désordre."""
    P, N = semer(v, t, n, poids, graine); g = np.random.default_rng(graine + 1); dr = (V(0, .55, -.8) if vers is None else vers(P)); dr = dr - N * (N * dr).sum(1, keepdims=True) if np.ndim(dr) > 1 else np.broadcast_to(dr, P.shape) - N * (N @ dr)[:, None]; dr = dr + g.normal(0, .35, P.shape); D = N * (1 - couche) + dr * couche; D /= np.linalg.norm(D, axis=1, keepdims=True); l = long * g.uniform(.5, 1.25, n)[:, None]; Q = np.zeros((n, pts, 3), F); Q[:, 0] = P - N * .0008; p = P.copy()
    for i in range(1, pts): D = D + (g.normal(0, frise, P.shape) if frise else -N * .06); D /= np.linalg.norm(D, axis=1, keepdims=True); p = p + D * l / (pts - 1); Q[:, i] = p
    c = None if col is None else col[cKDTree(v).query(P, workers=-1)[1]] * g.uniform(.85, 1.15, (n, 1)); return poils(nom, Q, r, r * .15 if not frise else r * .7, mat, c)
def coiffer(nom, v, t, sdf, racine, peigne, n, long, mat, r=.00022, meches=260, graine=3, haut=.02, serre=.75, pas=16, frise=0., pes=.0):
    """Mèches guides qui suivent le peigne sans entrer dans le crâne, puis brins groupés autour."""
    g = np.random.default_rng(graine); G, NG = semer(v, t, meches, racine, graine); R, NR = semer(v, t, n, racine, graine + 1)
    def tracer(P0, N0, L, br):
        p = P0.copy(); Q = [p - N0 * .001]; d = N0.copy()
        for i in range(1, pas):
            f = i / pas; w = peigne(p, f); d = d * .55 + (w + N0 * max(0, .9 - 2.2 * f) + V(0, 0, -pes * f)) * .45 + br * .12; d /= np.linalg.norm(d, axis=1, keepdims=True); p = p + d * L[:, None] / pas; s = sdf(p); m = haut * (.25 + 1.4 * math.sin(math.pi * min(1, f * 1.15 + .12))) ; bad = s < m
            if bad.any(): p[bad] += gradient(sdf, p[bad]) * (np.minimum(m - s[bad], .02) * .5)[:, None]
            Q.append(p.copy())
        return np.stack(Q, 1)
    LG = long(G) * g.uniform(.8, 1.15, meches); Q = tracer(G, NG, LG, g.normal(0, 1, G.shape)); d, i = cKDTree(G).query(R, k=1); f = np.linspace(0, 1, pas)[None, :, None]; off = (R - G[i])[:, None]; rl = g.uniform(.82, 1.0, n)[:, None, None]
    E = Q[i].copy(); k = f * rl * (pas - 1); a = np.clip(k.astype(int), 0, pas - 2)[..., 0]; w = k - a[..., None]; E = np.take_along_axis(E, a[..., None], 1) * (1 - w) + np.take_along_axis(E, a[..., None] + 1, 1) * w
    ph = g.uniform(0, 6.28, (meches, 1, 1))[i]; E = E + off * (1 - serre * lisse(.05, .95, f)) + g.normal(0, 1, (n, 1, 3)) * .0011 * f; E = E + frise * f * np.stack([np.sin(f[..., 0] * 22 + ph[..., 0]), np.cos(f[..., 0] * 22 + ph[..., 0]), np.sin(f[..., 0] * 17 + ph[..., 0])], -1)
    return poils(nom, E, r, r * .35, mat)
def sourcils(T, v, t, mat, dz, larg, n, long, r, inc=.12, dy=-.0):
    for c in (1, -1):
        o = T.oeil * V(c, 1, 1); p = lambda P: (np.exp(-((P[:, 2] - o[2] - dz - .010 * np.cos((P[:, 0] - o[0]) / larg * 1.5) - inc * (np.abs(P[:, 0]) - T.oeil[0]) * -1) / (.0042 * (1.2 - .5 * lisse(0, larg, np.abs(P[:, 0]) - T.oeil[0])))) ** 2) * (np.abs(P[:, 0] - o[0]) < larg) * (P[:, 1] < 0))
        duvet('sourcil', v, t, T, n, long, r, mat, p, 11 + c, .86, pts=6, vers=lambda P: np.stack([np.full(len(P), c * 1.), P[:, 0] * 0 + .3, .35 - 9 * np.maximum(np.abs(P[:, 0]) - T.oeil[0], 0)], 1))
# ---------------------------------------------------------------- assemblage
def yeux(T, mat, regard):
    a = np.linspace(0, np.pi, 90); b = np.linspace(0, 2 * np.pi, 121)[:-1]; A, Bb = np.meshgrid(a, b, indexing='ij'); S = np.stack([np.sin(A) * np.cos(Bb), np.sin(A) * np.sin(Bb), np.cos(A)], -1).reshape(-1, 3); i = np.arange(89 * 120).reshape(89, 120); f = np.stack([i, i + 120, np.roll(i, -1, 1) + 120, np.roll(i, -1, 1)], -1).reshape(-1, 4)
    for c in (1, -1): g = V(regard[0] - c * .03, -1, regard[1]); g /= np.linalg.norm(g); x = np.cross(g, V(0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(x, g); R = np.stack([x, y, g], 1); k = 1 + .045 * np.exp(-(A.ravel() / .5) ** 2); v = (S * k[:, None]) @ R.T * T.ro + T.oeil * V(c, 1, 1); d = np.stack([np.cos(Bb.ravel()), np.sin(Bb.ravel()), A.ravel() * .25], 1); objet('oeil', v, f, mat, {'a': A.ravel(), 'q': d})
def poser_tete(look):
    """Grosse tête, comme les citoyens d'origine : tout ce qui est sur la tête est agrandi depuis le cou et un peu penché."""
    from mathutils import Matrix, Euler
    k, dz = {'cinema': (1.27, -.030), 'marionnette': (1.24, -.030), 'vrai': (1.22, -.026)}[look]; c = Matrix.Translation((0, .01, .955)); M_ = Matrix.Translation((0, 0, dz)) @ c @ Euler((math.radians(2), math.radians(5), math.radians(-9))).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ c.inverted()
    for o in bpy.data.objects:
        n = o.name.split('.')[0]
        if n in ('tete', 'oeil', 'sourcil', 'cheveux', 'duvet', 'cils', 'fibres', 'laine', 'peluche', 'soies', 'moustaches', 'coutures-tete'): o.matrix_world = M_
def construire(look, h=.0025, poil_=1.):
    T = Tete(look); fe = look == 'marionnette'; P = X.feutre('feutre-peau', 'c_peau') if fe else X.peau('peau', 1.0 if look == 'cinema' else 1.9, .0 if look == 'cinema' else .6, .40 if look == 'cinema' else .25)
    v, t = mailler(T, (-.48, -.45, .84), (.48, .30, 1.62), h * .8); tv, tt = v, t; col = T.couleurs(v); objet('tete', v, t, P, {'c_peau': col, 'corne': np.zeros(len(v))}); dit('tête', len(t))
    peau = C({'cinema': '#F2A896', 'marionnette': '#EFA79B', 'vrai': '#DB9C88'}[look]); rouge = C('#E3887C'); f = lambda Q: mains(Q, look)[0]; v, t = mailler(f, (-.52, -.25, .38), (.44, .06, .97), h * .7); k = mains(v, look)[1]; cm = melc(np.repeat(peau[None], len(v), 0), rouge, .35 * lisse(0, 1, B1(v, 20))); cm = melc(cm, C('#7A4A3C'), k) if fe else cm; objet('mains', v, t, P, {'c_peau': cm, 'corne': k * (not fe)}); mv, mt, mc, mk = v, t, cm, k
    v, t = mailler(sabots, (-.23, -.16, 0), (.23, .10, .16), h * .7); k = 1 - lisse(.072, .078, v[:, 2] - .15 * (v[:, 1] + .03)); cs = np.repeat(peau[None], len(v), 0); cs = melc(cs, C('#6A3F33'), k) if fe else cs; objet('sabots', v, t, P, {'c_peau': cs, 'corne': k * (not fe)}); sv, st, sc = v, t, cs
    Qe = queue(); v, t = mailler(Qe, (-.06, .18, .40), (.06, .36, .58), h * .7); objet('queue', v, t, P, {'c_peau': np.repeat(peau[None], len(v), 0), 'corne': np.zeros(len(v))}); dit('mains, sabots')
    MJ = X.jersey('jersey', part=.42, manches=True); v, t = mailler(maillot, (-.50, -.28, .39), (.46, .24, .96), h); qb, al = q_bras(v); br = lisse(.004, -.004, bras(v, (.074, .062, .052)) - (torse(v) - .011) + .0); qc = q_corps(v); objet('maillot', v, t, MJ, {'q': qc, 'raie': v[:, 2], 'qb': qb, 'raieb': al + .012, 'bras': bras(v, (.074, .062, .052)) - (torse(v) - .011)}); dit('maillot', len(t))
    # poignets et col côtelés
    MB = X.jersey('cotes', a='#1F3358', b='#1F3358')
    for c in (1, -1):
        a, b = V(*CO[c]), V(*PO[c]); d = (b - a) / np.linalg.norm(b - a); p0, p1 = b - d * .012, b + d * .016; g = lambda Q: smax(np.abs(os_(Q, a, b + d * .05, .056, .046) + .001) - .0040, np.abs((Q - b) @ d - .002) - .014, .004); v, t = mailler(g, b - .085, b + .085, h * .7); r = v - b; n = np.cross(d, V(0, 1, 0)); n /= np.linalg.norm(n); m = np.cross(d, n); an = np.arctan2(r @ n, r @ m); objet('poignet', v, t, MB, {'q': np.stack([an * .047, r @ d, an * 0], 1), 'raie': an * 0})
    cc = V(0, .0, .955); bord = lambda Q: np.sqrt((np.linalg.norm((Q - cc) * V(1, 1, .9), axis=1) - .127) ** 2 + (maillot_plein(Q) - .001) ** 2) - .0085; v, t = mailler(bord, (-.16, -.17, .80), (.16, .17, .98), h * .8); objet('col', v, t, MB, {'q': np.stack([tour_(v) * .12, v[:, 2] * 1.4, v[:, 0] * 0], 1), 'raie': v[:, 0] * 0})
    ME = X.jean('jean') if not fe else X.feutre('feutre-bleu', coul=lin('#3E78B8')); v, t = mailler(salopette, (-.29, -.30, .085), (.29, .25, .80), h * .9); z = v[:, 2]; us = np.exp(-((zone_salopette(v) + .002) / .004) ** 2) * (z > .3) + np.exp(-((z - .095) / .004) ** 2) + .55 * np.exp(-(np.linalg.norm(sym(v) - V(.13, -.13, .235), axis=1) / .055) ** 2) + np.exp(-((z - .1425) / .003) ** 2) + .7 * np.exp(-(poche(v) / .0022) ** 2); Q = sym(v); jb = z < .40; q = np.where(jb[:, None], np.stack([np.arctan2(v[:, 0] - np.sign(v[:, 0]) * .125, -v[:, 1]) * .09, z, z * 0], 1), q_corps(v)); objet('salopette', v, t, ME, {'q': q, 'usure': np.clip(us, 0, 1)}); dit('salopette', len(t)); jv, jt = v, t
    MF = X.coton('fil', '#D9A24A' if not fe else '#F2E6C8'); ML = X.laiton() if not fe else X.M('bois', Base_Color=lin('#B5532E'), Roughness=.35, Coat_Weight=.5).m; surf = lambda Q: smin(maillot_plein(Q), smax(salopette_pleine(Q), zone_salopette(Q), .003), .008); S = []; rc = .00062 if not fe else .0014; lo, vi = (.0052, .0030) if not fe else (.011, .010)
    for c in (1, -1):
        nb, L, Sd, N = bretelle(c, lambda Q: smin(maillot_plein(Q), smax(salopette_pleine(Q), zone_salopette(Q), .003), .035)); v, t = mailler(nb, L.min(0) - .03, L.max(0) + .03, .0016); uv = nb.lieu(v)[1]; objet('bretelle', v, t, ME, {'q': np.c_[uv, uv[:, 0] * 0], 'usure': np.exp(-((np.abs(uv[:, 0]) - .017) / .0025) ** 2)})
        for e in (.0135, -.0135):
            l = reechant(L[6:-4] + Sd[6:-4] * e + N[6:-4] * .0028, .0012); k0, k1 = int(lo / .0012), int((lo + vi) / .0012); S += [l[i:i + k0 + 1] for i in range(0, len(l) - k0, k1)]
        p = L[16] + N[16] * .0042; bouton(p, N[16], .0125 if not fe else .0165, ML, 0 if not fe else 4)
    x = lambda *p: np.array([(a, -.26, b) for a, b in p]); D = .0045
    cp = [(-.066 + D, .728), (-.066 + D, .636), (-.045, .628 + D), (.045, .628 + D), (.066 - D, .636), (.066 - D, .728)]; S += points(x(*cp), salopette, lo, vi) + points(x((-.061, .7265), (.061, .7265)), salopette, lo, vi) + points(x((-.061, .722), (.061, .722)), salopette, lo, vi) + points(x((-.108, .773), (.108, .773)), salopette, lo, vi); S += points(x((0, .60), (0, .40)), salopette, lo, vi) + points(x((.004, .60), (.004, .42)), salopette, lo, vi)
    for c in (1, -1):
        S += points(np.array([(c * .235, -.05, .575), (c * .20, -.13, .53), (c * .13, -.215, .515), (c * .118, -.235, .565)]), salopette, lo, vi); S += points(np.array([(c * .23, .02, .55), (c * .225, .0, .40), (c * .235, .0, .25), (c * .235, .0, .15)]), salopette, lo, vi); w = np.linspace(-np.pi, np.pi, 60); S += points(np.stack([c * .135 + .1 * np.sin(w), -.1 * np.cos(w), w * 0 + .1015], 1), salopette, lo, vi); p = coller(salopette, np.array([(c * .222, -.09, .50)]), .0014)[0]; bouton(p, gradient(salopette, p[None])[0], .0085, ML, 0 if not fe else 2)
    fil('coutures', S, rc, MF); dit('coutures')
    v, t = foulard(look, surf); m = X.M('foulard') if not fe else None
    if fe: mf = X.feutre('feutre-rouge', coul=lin('#C23A34'))
    else:
        x_ = m.n('TexVoronoi', 0, Vector=m.attr('q', True), Scale=52., Randomness=0.); m.met(m.b, Base_Color=m.mel(m.rampe(x_, (.20, 1.), (.23, 0.)), lin('#A81F22'), lin('#F1E6D2')), Roughness=.8, Sheen_Weight=.35); w_ = m.n('TexNoise', 0, Vector=m.objet(), Scale=700.); m.bosse(w_, .0005, .5); mf = m.m
    objet('foulard', v, t, mf, {'q': np.stack([tour_(v) * .14 + .3, v[:, 2] * 1.2, v[:, 2] * 0], 1)})
    # yeux, poils
    if look == 'cinema':
        yeux(T, X.oeil('oeil', '#8A5426', '#2A1509', pup=.47, ir=.86, rose=.04), (-.10, .02)); MP = X.poil('duvet', '#FFE3D0', .5, .1, transp=.35); hors = lambda P: lisse(.075, .105, np.linalg.norm(P - T.groin, axis=1)) * (np.linalg.norm(sym(P) - T.oeil, axis=1) > T.ro + .009); duvet('duvet', tv, tt, T, int(150000 * poil_), .0075, .000045, MP, hors); duvet('duvet-mains', mv, mt, None, int(16000 * poil_), .006, .000045, MP, lambda P: mains(P, look)[1] < .1); MH = X.poil('cheveux', '#9A5F28', .30, .25); sourcils(T, tv, tt, X.poil('sourcils', '#6A3C1A', .3, .2), .071, .034, 1500, .015, .00026, .10)
        cils = X.poil('cils', '#4A2A18', .3, .1)
        rac = lambda P: lisse(-.012, .022, P[:, 2] - 1.318 + .75 * np.maximum(P[:, 1], 0) + .008 * B1(P, 40)) * lisse(.118, .095, np.abs(P[:, 0])) * (P[:, 2] < 1.40)
        def pg(P, f): av = lisse(.05, -.05, P[:, 1]); c = lisse(.045, .085, P[:, 0]); g = np.stack([-.95 * (1 - c) * av - .25 * (1 - av) + .55 * c, -.50 * av * (1 - 1.3 * f) + .9 * (1 - av), av * (.95 - 1.75 * f) - .45 * (1 - av) - .5 * c], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), .01)
        coiffer('cheveux', tv, tt, T, rac, pg, int(42000 * poil_), lambda P: .080 + .060 * lisse(.02, -.09, P[:, 1]) * lisse(.09, .03, P[:, 0]) - .03 * lisse(.05, .15, P[:, 1]), MH, .00016, 240, 5, .016, .70)
    elif fe:
        yeux(T, X.oeil('oeil', '#D08A2A', '#5A2E0C', '#F7F2E8', pup=.42, ir=.80, rose=0), (-.10, .0)); ML2 = X.laine('fibres', attr=True); hors = lambda P: (np.linalg.norm(sym(P) - T.oeil, axis=1) > T.ro + .004) * 1.; duvet('fibres', tv, tt, T, int(230000 * poil_), .0150, .00012, ML2, hors, 0, .45, .75, col, 7); duvet('fibres-mains', mv, mt, None, int(26000 * poil_), .007, .00007, ML2, None, 1, .55, .55, mc, 6); duvet('fibres-sabots', sv, st, None, int(16000 * poil_), .006, .00007, ML2, None, 1, .55, .55, sc, 6); duvet('fibres-jean', jv, jt, None, int(150000 * poil_), .006, .00006, X.laine('fibres-bleues', '#5A92CC'), None, 2, .6, .6, None, 5)
        MH = X.laine('laine', '#B9792F'); g = np.random.default_rng(4); R, N = semer(tv, tt, 520, lambda P: ((P[:, 2] > 1.268 - .5 * np.maximum(P[:, 1], 0) + .25 * np.maximum(-P[:, 1] - .05, 0)) & (np.abs(P[:, 0]) < .150) & (P[:, 2] < 1.40)).astype(F), 9); f = np.linspace(0, 1, 70); BR = []
        for p, n in zip(R, N):      # boucles de laine : chaque brin est un cordon torsadé
            a = np.cross(n, g.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(n, a); w = g.uniform(.012, .019); h_ = g.uniform(.022, .050); tr = g.uniform(1.1, 1.9); ax = p + n * (h_ * np.sin(f * np.pi * .75))[:, None] + a * (w * np.sin(f * 2 * np.pi * tr))[:, None] + b * (w * (1 - np.cos(f * 2 * np.pi * tr)) - w * .6)[:, None]
            for q in range(3): x = 2 * np.pi * (q / 3 + f * 9); BR.append(ax + (a * np.cos(x)[:, None] + n * np.sin(x)[:, None]) * .0023)
        poils('laine', np.array(BR), .0021, .0018, MH); 
        Bq = np.array(BR)[:, ::3].reshape(-1, 3); i = g.choice(len(Bq), int(60000 * poil_)); D = g.normal(0, 1, (len(i), 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); Z = np.stack([Bq[i] + D * .002, Bq[i] + D * .0045 + g.normal(0, .001, D.shape), Bq[i] + D * .007 + g.normal(0, .0025, D.shape)], 1); poils('peluche', Z, .00006, .00004, MH)
        for c in (1, -1):      # sourcils en feutrine cousue
            o = T.oeil * V(c, 1, 1); L = coller(T, np.array([(o[0] - .040 + .080 * a, -.17, o[2] + .060 + .013 * math.sin(a * 3.14)) for a in np.linspace(0, 1, 60)], F), .003); s = Nappe(np.concatenate([L + V(0, 0, z) for z in np.linspace(-.0055, .0055, 9)]), .0032); v, t = mailler(s, L.min(0) - .02, L.max(0) + .02, .0011); objet('sourcil', v, t, X.feutre('feutre-brun', coul=lin('#8A5520')))
        S = []; z = np.linspace(0, 1, 60); cr = np.stack([z * 0, -.17 + .30 * z, 1.30 + .13 * np.sin(z * 3.0)], 1); S += points(np.array([(0, -.20, 1.17), (0, -.18, 1.24), (0, -.155, 1.28)]), T, .010, .009, .001); n = 26
        for i in range(n):      # le groin est cousu à la main, point par point
            a = 2 * np.pi * i / n; e = lambda k, w: T.groin + V(math.cos(a) * T.rg[0] * k, 0, 0) + T.hg * math.sin(a) * T.rg[1] * k + T.ag * w; S.append(coller(T, reechant([e(1.06, -.010), e(1.17, -.030)], .003), .0009, 8))
        fil('coutures-tete', S, .0015, X.coton('fil-rouge', '#8C3440'))
    else:
        yeux(T, X.oeil('oeil', '#6E5A3C', '#1E140C', '#E9DCCB', pup=.40, ir=.95, rose=.9), (-.12, -.02)); MP = X.poil('soies', '#F4DDBF', .35, .2); hors = lambda P: lisse(.062, .095, np.linalg.norm(P - T.groin, axis=1)) * (np.linalg.norm(sym(P) - T.oeil, axis=1) > T.ro + .006) * (.45 + lisse(.0, .12, P[:, 1])); duvet('soies', tv, tt, T, int(52000 * poil_), .017, .000085, MP, hors, 0, .82); duvet('soies-mains', mv, mt, None, int(7000 * poil_), .013, .00008, MP, lambda P: mains(P, look)[1] < .1); duvet('moustaches', tv, tt, T, 130, .030, .00011, MP, lambda P: (np.linalg.norm(P - T.groin, axis=1) < .12) * (np.linalg.norm(P - T.groin, axis=1) > .065) * (P[:, 2] < 1.06), 5, .55); MH = X.poil('cheveux', '#9A6A38', .32, .3); sourcils(T, tv, tt, MP, .036, .034, 700, .014, .00013, .25)
        rac = lambda P: lisse(-.015, .025, P[:, 2] - 1.283 + .6 * np.maximum(P[:, 1], 0) + .010 * B1(P, 40)) * lisse(.105, .08, np.abs(P[:, 0])) * (P[:, 2] < 1.40)
        def pg(P, f): g = np.stack([-.55 + 0 * f + P[:, 0] * 0, np.where(P[:, 1] > .05, .9, -.55), .35 - .9 * f + P[:, 0] * 0], 1); return g / np.linalg.norm(g, axis=1, keepdims=True)
        coiffer('cheveux', tv, tt, T, rac, pg, int(30000 * poil_), lambda P: .095 + .02 * B1(P, 30), MH, .00017, 200, 5, .019, .72, pes=.35)
    if look != 'marionnette':      # cils
        ML3 = X.poil('cils', '#5A3420' if look == 'cinema' else '#F6E6CC', .3, .1); g = np.random.default_rng(2); Q = []
        for c in (1, -1):
            for a in np.linspace(-1.05, 1.05, 46 if look == 'cinema' else 60):
                a = a + g.normal(0, .02); th = np.radians(s_ := T.haut); d = V(math.sin(a) * c, -math.cos(a) * math.cos(th), math.cos(a) * math.sin(th)); o = T.oeil * V(c, 1, 1); p = o + d * (T.ro + T.ep * .75); p[2] += {'cinema': .10, 'vrai': .28}[look] * math.sin(a) * T.ro; L = T.ro * (.26 if look == 'cinema' else .55) * g.uniform(.8, 1.1) * (.55 + .45 * lisse(-1, .9, a)); up = d * .8 + V(c * .25 * math.sin(a), -.2, .75); up /= np.linalg.norm(up); f = np.linspace(0, 1, 6)[:, None]; Q.append(p + (d * .7 + V(0, -.3, -.1)) * L * f + up * L * .8 * f ** 2)
        poils('cils', np.array(Q), .0004 if look == 'cinema' else .00017, .00005, ML3)
    poser_tete(look); dit('poils'); return T
# ---------------------------------------------------------------- studio
def studio(fond='#B9A48C'):
    from mathutils import Vector
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .56, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    y = np.r_[np.linspace(-4, 4.2, 12), 4.2 + 1.2 * np.sin(np.linspace(0, np.pi / 2, 20))[1:], np.full(6, 5.4)]; z = np.r_[np.zeros(12), 1.2 - 1.2 * np.cos(np.linspace(0, np.pi / 2, 20))[1:], np.linspace(1.3, 9, 6)]; v = np.stack([np.r_[y * 0 - 9, y * 0 + 9], np.r_[y, y], np.r_[z, z]], 1); n = len(y); i = np.arange(n - 1); m = X.M('fond', Base_Color=lin(fond), Roughness=.9).m; objet('fond', v, np.stack([i, i + n, i + n + 1, i + 1], 1), m)
    def L(p, a, t, W, c):
        l = bpy.data.lights.new('l', 'AREA'); l.size = t; l.energy = W; l.color = c; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    L((-1.7, -2.2, 2.5), (0, 0, .85), 1.1, 78, (1, .93, .84)); L((2.4, -1.6, 1.5), (0, 0, .8), 1.8, 22, (.84, .92, 1)); L((1.5, 1.7, 2.3), (0, 0, 1.), .8, 85, (1, .9, .78)); L((-1.8, 1.5, 1.6), (0, 0, 1.), .7, 35, (.8, .88, 1))
VUES = {'attache': ((-.10, -.80, .82), (.02, -.15, .79), 100, 1.), 'pied': ((-.95, -3.55, .95), (-.02, 0, .80), 68, 1.25), 'visage': ((-.48, -2.0, 1.24), (.0, -.06, 1.19), 72, 1.), 'profil': ((-2.2, -1.3, 1.2), (0, -.05, 1.15), 80, 1.), 'macro': ((-.30, -.95, 1.22), (.01, -.2, 1.13), 100, 1.), 'habit': ((-.35, -1.25, .85), (.04, -.15, .68), 75, 1.)}
def photo(sortie, vue, W=700, spp=48):
    from mathutils import Vector
    s = bpy.context.scene; p, a, f, r = VUES[vue]; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); c.location = p; c.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; c.data.sensor_fit = 'VERTICAL' if r > 1 else 'AUTO'; c.data.sensor_height = 36; s.camera = c
    s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 12; s.render.resolution_x = W; s.render.resolution_y = int(W * r); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .55; s.cycles_curves.shape = 'RIBBONS'; s.render.filepath = sortie; bpy.ops.render.render(write_still=True); dit('photo', vue)
if __name__ == '__main__':
    a = sys.argv; bpy.ops.wm.read_factory_settings(use_empty=True); W = int(a[4]) if len(a) > 4 else 700; spp = int(a[5]) if len(a) > 5 else 48; h = float(a[6]) / 1000 if len(a) > 6 else .0025; construire(a[1], h, 1.); studio()
    for q in a[3].split(','): photo(a[2].replace('.png', f'_{q}.png'), q, W, spp)
