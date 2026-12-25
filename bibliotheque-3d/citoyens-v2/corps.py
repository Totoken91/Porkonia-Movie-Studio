"""Le corps des citoyens, en pose de base sur le squelette d'origine : tête, yeux, paupières, bouche, mains, pieds, et les poids des os."""
import numpy as np, math
from formes import *; from matieres import lin
from scipy.interpolate import CubicSpline
B1, B2 = Bruit(1), Bruit(7); C = lambda h: np.array(lin(h), F)
def melc(a, b, k): return a * (1 - k[:, None]) + b * k[:, None]
def sym(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q
def courbe(p, n=160): p = np.array(p, float); return CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, n)).astype(F)
def tour_(P, c=(0, 0)): return np.arctan2(P[:, 0] - c[0], -(P[:, 1] - c[1]))
def boudin(p, r, n=160): return Nappe(courbe(p, n * 4), np.interp(np.linspace(0, 1, n * 4), np.linspace(0, 1, len(r)), r))
def devant(surf, p, h, sens=1):
    """Avance chaque point le long de y jusqu'à la hauteur h au-dessus de la surface (sens -1 : par le dos)."""
    p = np.array(p, F); p[:, 1] = -.42 * sens
    for _ in range(45): p[:, 1] += sens * np.clip(surf(p) - h, -.02, .02) * .8
    return p
# ------------------------------------------------------------------ le squelette (mètres, citoyen de taille 1)
EP, CO, PO, MA = V(.205, 0, .805), V(.373, .004, .737), V(.525, -.030, .658), V(.677, -.064, .579)
HA, GE, CH = V(.125, .0, .400), V(.138, -.030, .207), V(.138, .0, .060)
CT, KT, DZ = V(0, .01, .955), 1.27, -.030      # la tête est sculptée petite puis agrandie depuis le cou
def monde(P): return ((P - CT) * KT + CT + V(0, 0, DZ)).astype(F)
def natif(P): return ((P - CT - V(0, 0, DZ)) / KT + CT).astype(F)
class Corps:
    def __init__(s, gros=0.): s.g = gros
    def torse(s, P):
        k = 1 + .16 * s.g; d = ell(P, (0, -.030 * k, .545), (.244 * k, .232 * k, .206 * (1 + .05 * s.g))); d = smin(d, ell(P, (0, .005, .765), (.170 * (1 + .06 * s.g), .140 * (1 + .08 * s.g), .150)), .12); return smin(d, ell(P, (0, .02, .43), (.200 * k, .185 * k, .118)), .08)
    def bras(s, P, r=(.066, .054, .043)): Q = sym(P); return smin(os_(Q, EP, CO, r[0], r[1]), os_(Q, CO, PO, r[1], r[2]), .012)
    def jambes(s, P, r=(.106, .082, .066)): Q = sym(P); return smin(os_(Q, HA, GE, r[0], r[1]), os_(Q, GE, CH, r[1], r[2]), .02)
    def cou(s, P): return os_(P, (0, .01, .80), (0, .015, 1.0), .118, .112)
    def nu(s, P): return smin(smin(smin(s.torse(P), s.bras(P), .035), s.jambes(P), .02), s.cou(P), .04)
def main(P):
    Q = sym(P); t = (MA - PO) / np.linalg.norm(MA - PO); n = V(0, -1, -.15); n = n - t * (n @ t); n /= np.linalg.norm(n); s = np.cross(t, n); m = os_(Q, PO - t * .09, PO + t * .012, .037, .037); m = smin(m, ell(Q, PO + t * .046, (.043, .034, .043)), .02); k = np.zeros(len(P), F)
    for q in (1, -1): u = t * .91 + s * q * .41; r0 = PO + t * .054 + s * q * .018; r1 = r0 + (u * .6 + t * .4) * .064 + n * .010; f = os_(Q, r0, r1, .0240, .0195); al = le_long(Q, r0, r1) / np.linalg.norm(r1 - r0); o = lisse(.60, .66, al) * (f < .02); f = f - .0022 * o; m = smin(m, f, .010); k = np.where(f < .006, np.maximum(k, o), k)
    return m, k
def sabot(P):
    Q = sym(P); c = V(.137, -.030, .050); y = Q[:, 1]; b = ell(Q, c, (.068, .100, .062)); b = smin(b, ell(Q, c + V(0, .02, .03), (.060, .062, .045)), .03); b = b + .0030 * np.exp(-((Q[:, 2] - .068 - .15 * (y + .03)) / .006) ** 2); fe = np.maximum(np.abs(Q[:, 0] - .137) - .0045 - .10 * np.maximum(-y - .06, 0), y + .040); b = smax(b, -fe, .010); b = smax(b, .002 - Q[:, 2], .006); return smin(b, os_(Q, (.137, .0, .07), (.138, -.012, .24), .053, .064), .012)
def queue(): t = np.linspace(0, 1, 400); a = t * 4.4 * np.pi; r = .028 * lisse(0, .25, t); P = np.stack([r * np.sin(a), .200 + .125 * t, .455 + .045 * t + r * np.cos(a) - .028 * lisse(0, .25, t)], 1); return Nappe(P.astype(F), .0125 - .0075 * t)
# ------------------------------------------------------------------ la tête
def oreille(base, bout, larg, creux, pli=0, tombe=0, ep=.007, tour=(0, -1, 0)):
    a, b = V(*base), V(*bout); L = np.linalg.norm(b - a); ax = (b - a) / L; av = V(*tour); av = av - ax * (av @ ax); av /= np.linalg.norm(av); la = np.cross(ax, av); nu, nv = int(L / .0022), int(larg * 2.6 / .0022); u = np.linspace(0, 1, nu); ang = np.radians(pli) * lisse(.35, 1, u) + np.radians(tombe) * u ** 1.5
    dirs = np.cos(ang)[:, None] * ax + np.sin(ang)[:, None] * av; ctr = a + np.cumsum(dirs, 0) * L / nu; nor = -np.sin(ang)[:, None] * ax + np.cos(ang)[:, None] * av; w = larg * (np.sin(np.pi * np.clip(u * .80 + .20, 0, 1)) ** .72) * (.80 + .3 * (1 - u)); v = np.linspace(-1, 1, nv); q = creux * (1 - .45 * u[:, None]); th = v[None] * q; rc = (w / np.maximum(q[:, 0], .05))[:, None]
    P = ctr[:, None] + (rc * np.sin(th))[..., None] * la + (rc * (1 - np.cos(th)))[..., None] * nor[:, None]; U = np.stack(np.broadcast_arrays(u[:, None], v[None]), -1); e = ep * (1.15 - .55 * u[:, None]) * (1 - .35 * v[None] ** 4); return Nappe(P.reshape(-1, 3).astype(F), np.broadcast_to(e, P.shape[:2]).ravel(), U.reshape(-1, 2).astype(F))
OREILLES = {'droites': ((0, 0), (12, 0)), 'pliee': ((125, 0), (60, 0)), 'pliees': ((110, 0), (125, 0)), 'pointes': ((70, 0), (55, 0)), 'tombantes': ((30, 85), (40, 70)), 'etalees': ((45, 20), (45, 20))}
class Tete:
    """Tête Cinéma. Réglages (-1 à 1) : joues, museau, front, yeux ; oreilles : un nom de OREILLES ; look 'vrai' : la version moche."""
    def __init__(s, joues=0., museau=0., front=0., yeux=0., oreilles='pliee', sourire=0., paup=0., look='cinema', grandes=0., vert=False):
        s.j, s.m, s.f, s.look = joues, museau, front, look; vr = look == 'vrai'; s.vr = vr
        if not vr:
            s.oeil = V(.083 + .004 * yeux, -.133 + .004 * front, 1.198); s.ro = .0525 * (1 + .12 * yeux); s.haut, s.bas = 38 - 16 * paup, -40; s.biais = .10; s.groin = V(0, -.292 - .035 * museau, 1.083); s.rg = (.074 * (1 + .14 * museau), .056 * (1 + .14 * museau)); s.inc = 14; s.ep = .017; b = (.122, 1.044, 1.005, .979)
        else: s.oeil = V(.092, -.112, 1.196); s.ro = .0300; s.haut, s.bas = 24 - 10 * paup, -24; s.biais = .28; s.groin = V(0, -.385 - .03 * museau, 1.040); s.rg = (.062 * (1 + .1 * museau), .050 * (1 + .1 * museau)); s.inc = -4; s.ep = .015; b = (.086, 1.000, .980, .974)
        k = .0075; g = 1 + .35 * grandes; O = OREILLES[oreilles]; s.or_ = []
        for c, (pl, to) in zip((1, -1), O):
            if vr: s.or_.append(oreille((c * .110, .030, 1.285), (c * .360, -.05, 1.480), .108, .95, 60 if c > 0 else 40, 75 if c > 0 else 60, .0055, (c * .25, -1, -.5)))
            elif oreilles in ('tombantes', 'etalees') or vert: s.or_.append(oreille((c * .155, .02, 1.275), (c * (.155 + (.20 if not vert else .245) * g), -.005, 1.275 + (.20 if not vert else .095) * g), .084 if not vert else .074, 1.0, pl, to, k, (c * -.1, -1, -.25)))
            else: s.or_.append(oreille((c * .150, .02, 1.295), (c * (.150 + .175 * g), .0, 1.295 + .235 * g), .092, 1.05, pl, to, k, (c * -.15, -1, 0)))
        a = np.radians(s.inc); s.ag, s.hg = V(0, -math.cos(a), math.sin(a)), V(0, math.sin(a), math.cos(a)); w, zc, z1, z0 = b; zc += .010 + .014 * sourire; w *= 1 + .05 * sourire; s.wb = w; x = np.linspace(-w, w, 161); u = np.abs(x / w); z = z0 + (zc - z0) * (u ** 1.75); y = np.full_like(x, -.34 if not vr else -.40) + (.9 if not vr else 2.6) * np.abs(x)
        if vr: L = devant(s.masse, np.stack([x, y, z], 1), 0)
        else: L = coller(s.masse, np.stack([x, y, z], 1).astype(F), 0, 25)
        i = np.argsort(L[:, 0]); s.L = L[i]; s.wb = float(min(-s.L[0, 0], s.L[-1, 0]))
    def masse(s, P):
        Q = sym(P)
        if not s.vr:
            j, m, f = 1 + .13 * s.j, s.m, s.f; d = ell(P, (0, .035, 1.190 + .008 * f), (.205, .185, .162 * (1 + .08 * f))); d = smin(d, ell(Q, (.100 * j, -.045, 1.050), (.138 * j, .145 * (1 + .06 * s.j), .112 * j)), .11); d = smin(d, os_(P, (0, -.10, 1.065), (0, -.235 - .035 * m, 1.075), .118, .074 * (1 + .14 * m)), .07); d = smin(d, ell(Q, (.078, -.135, 1.262), (.055, .035, .022)), .05); d = smin(d, ell(P, (0, -.165, .972), (.072, .068, .040)), .045); d = smin(d, ell(Q, (.132 * j, -.130, 1.055), (.046, .040, .040)), .05); return smin(d, os_(P, (0, .02, .98), (0, .02, .90), .105, .110), .05)
        d = ell(P, (0, .065, 1.195), (.150, .160, .125)); d = smin(d, ell(Q, (.092, -.020, 1.060), (.105 * (1 + .12 * s.j), .135, .105)), .09); d = smin(d, os_(P, (0, -.06, 1.130), (0, -.345 - .03 * s.m, 1.040), .108, .058), .07); d = smin(d, os_(P, (0, -.08, 1.025), (0, -.318 - .03 * s.m, .985), .078, .036), .035); d = smin(d, ell(Q, (.080, -.095, 1.236), (.045, .040, .020), rot('y', 14)), .04); d = smin(d, os_(P, (0, .04, 1.00), (0, .03, .90), .115, .115), .06); d = smin(d, ell(Q, (.060, -.225, 1.055), (.032, .075, .034)), .035)
        r = np.linalg.norm(P - V(0, -.30, 1.115), axis=1); m = np.exp(-((P[:, 2] - 1.105) / .045) ** 2) * lisse(-.36, -.31, P[:, 1]) * lisse(-.13, -.2, P[:, 1]); d = d + .0035 * m * np.sin(r / .0175 * np.pi + B1(P, 14) * .8); e = np.linalg.norm(Q - s.oeil, axis=1); return d + .0022 * np.exp(-((e - .046) / .012) ** 2) * np.sin(e / .0075 * np.pi) + .0012 * B1(P, 45) * lisse(.92, 1.0, P[:, 2])
    def dans_groin(s, P): q = P - s.groin; return q[:, 0], q @ s.hg, q @ s.ag
    def fente(s, P):
        """Écart vertical à la ligne de la bouche, demi-ouverture sculptée, profondeur derrière les lèvres."""
        x = P[:, 0]; z = np.interp(x, s.L[:, 0], s.L[:, 2]); y = np.interp(x, s.L[:, 0], s.L[:, 1]); u = np.clip(np.abs(x) / s.wb, 0, 1); return P[:, 2] - z, .0078 * np.sqrt(1 - u ** 2 * .999), P[:, 1] - y
    def __call__(s, P):
        d = s.masse(P); Q = sym(P); u, v, w = s.dans_groin(P); ra, rb = s.rg; rr = np.sqrt((u / ra) ** 2 + (v / rb * (1 - .10 * np.where(v < 0, 1, -1))) ** 2 + 1e-9); pl = (rr - 1) * min(ra, rb) * .95 + .012; pr = np.abs(w) - s.ep * .3; di = np.sqrt(np.maximum(pl, 0) ** 2 + np.maximum(pr, 0) ** 2) + np.minimum(np.maximum(pl, pr), 0) - .012; di -= .0045 * np.exp(-((rr - .90) / .13) ** 2) * (w > 0); d = smin(d, di, .016)
        d = smax(d, -ell(np.stack([np.abs(u) - ra * .40 - .10 * v, v - .001, w - s.ep * .5 - .002], 1), (0, 0, 0), (ra * .17, rb * .40, .026)), .010)
        for o in s.or_: d = smin(d, o(P), .030)
        q = Q - s.oeil; ah, ab = np.radians(s.haut + 13), np.radians(s.bas - 9); e = np.linalg.norm(q, axis=1); z = q[:, 2] - s.biais * q[:, 0]; o = smax(z * math.cos(ah) + q[:, 1] * math.sin(ah), -(z * math.cos(ab) + q[:, 1] * math.sin(ab)), .008); o = smax(o, q[:, 1] + s.ro * .04, .006); ep = .0105 if not s.vr else .0075; d = smin(smax(d, -(e - s.ro - ep * .5), .012), smax(e - s.ro - ep, -o, .006), .015); d = np.maximum(d, -(e - s.ro - .0048 * s.ro / .0525))
        dz, g, dy = s.fente(P); pres = (np.abs(dz) < .06) & (np.abs(P[:, 0]) < s.wb + .03) & (dy < .09) & (dy > -.06); fe = np.maximum(np.maximum(np.abs(dz) - g, dy - .050), np.abs(P[:, 0]) - s.wb); d = np.where(pres, smax(d, -fe, .007), d); return d + .0009 * B2(P, 22)
    # ---- déformations du visage : la bouche est sculptée entrouverte, puis refermée
    def machoire(s, P, ouvre, large=0., coin=0.):
        dz, g, dy = s.fente(P); x = P[:, 0]; u = np.clip(np.abs(x) / s.wb, 0, 1.6); av = lisse(.085, .02, dy); bas = np.exp(-(np.maximum(-dz - .012, 0) / .055) ** 2) * (dz < 0) * av; haut = np.exp(-(np.maximum(dz - .010, 0) / .020) ** 2) * (dz >= 0) * av; c = np.sqrt(np.clip(1 - u ** 2, 0, 1)); D = np.zeros_like(P); D[:, 2] = bas * (np.minimum(1.88 * g, .0147 * c) - ouvre * c ** .8) + haut * (-.0004 * c + .10 * ouvre * c); r = lisse(.05, .0, np.abs(dz)) * av * lisse(1.5, .8, u); D[:, 0] = x * large * r; D[:, 1] = -np.abs(large) * .06 * r * c; D[:, 2] += coin * lisse(.45, 1., u) * r; return D
    def poids_oreilles(s, v): return [lisse(.0, .22, o.lieu(v)[1][:, 0]) * np.exp(-(np.maximum(o.lieu(v)[0], 0) / .012) ** 2) for o in s.or_]
    def couleurs(s, v, base, sombre=0.):
        """Les nuances se déduisent de la teinte de peau."""
        base = np.array(base, F); Q = sym(v); u, h, w = s.dans_groin(v); so = np.clip(1 - base.max() * 1.05, 0, 1); joue = base * V(.97, .62, .62) + V(.05, 0, 0) * (1 - so); groin = base * V(.95, .60, .60) + V(.02, .0, .0); creux = base * V(.86, .48, .47); noir = base * .10 + V(.045, .008, .010); c = np.repeat(base[None], len(v), 0)
        jx = V(.150 * (1 + .1 * s.j), -.12, 1.085) if not s.vr else V(.10, -.10, 1.08); c = melc(c, joue, .85 * np.exp(-(np.linalg.norm(Q - jx, axis=1) / .062) ** 2)); c = melc(c, joue, .5 * np.exp(-(np.linalg.norm(v - s.groin, axis=1) / .11) ** 2)); c = melc(c, creux, .5 * np.exp(-(np.maximum(np.linalg.norm(Q - s.oeil, axis=1) - s.ro - .008, 0) / .008) ** 2)); rr = np.sqrt((u / s.rg[0]) ** 2 + (h / s.rg[1]) ** 2); c = melc(c, groin, .8 * (1 - lisse(.93, 1.08, rr)) * lisse(-.012, -.002, w)); c = melc(c, noir, .85 * np.exp(-(np.sqrt(((np.abs(u) - s.rg[0] * .40) / .011) ** 2 + (h / .020) ** 2)) ** 4) * lisse(.012, 0, w) * (w > -.06))
        dz, g, dy = s.fente(v); ded = lisse(.002, .012, dy) * (dy < .075) * (np.abs(dz) < g + .004) * (np.abs(v[:, 0]) < s.wb); c = melc(c, V(.12, .012, .016), ded); c = melc(c, creux, .75 * np.exp(-((np.abs(dz) - g) / .0055) ** 2) * (np.abs(v[:, 0]) < s.wb) * (np.abs(dy) < .02) * (1 - ded))
        for o in s.or_: d, uv = o.lieu(v); N = gradient(o, v, .0015); c = melc(c, creux, .8 * np.exp(-(np.maximum(d, 0) / .006) ** 2) * lisse(0, .22, uv[:, 0]) * lisse(1., .72, np.abs(uv[:, 1])) * lisse(-.2, .5, -N[:, 1] * .8 + N[:, 2] * .1))
        if s.vr: c = melc(c, base * V(.42, .38, .36), .55 * lisse(1.1, 1.9, B1(v, 9)) * lisse(-.25, -.1, v[:, 1]))
        return c
    # ---- paupières : une peau qui glisse sur l'œil
    def paupieres(s, forme):
        """Rend (points, faces, numéros des bords du haut) ; forme : ouvert, mi_clos, fermes, contents."""
        h, b = s.haut, s.bas; fh, fb = {'ouvert': (h, b), 'mi_clos': (h * .15 - 4, b * .8), 'fermes': (-17, -18), 'contents': (h * .80, 6 if not s.vr else 2)}[forme]; R = s.ro + .0042 * s.ro / .0525; a = np.linspace(-np.pi / 2, np.pi / 2, 49); V_, F_, n0, bords = [], [], 0, []
        for c in (1, -1):
            for bord, fin in ((fh, h + 60), (fb, b - 60)):
                phi = np.radians(np.r_[bord, bord, np.linspace(bord, fin, 15)]); ra = np.r_[s.ro + .0004, R - .0006, np.full(15, R)]; ra[2] = R + .0004; ra[3:6] += np.array([.0006, .0005, .0002]); phi[1] -= .010 * np.sign(fin - bord); A, B = np.meshgrid(a, np.arange(17), indexing='xy'); Ph, Ra = phi[B], ra[B]; x = np.sin(A) * Ra; P = np.stack([c * x, -np.cos(A) * np.cos(Ph) * Ra, np.cos(A) * np.sin(Ph) * Ra + s.biais * x], -1).reshape(-1, 3) + s.oeil * V(c, 1, 1); i = np.arange(16 * 49).reshape(16, 49)[:, :-1].ravel(); f = np.stack([i, i + 1, i + 50, i + 49], 1); f = f if (c > 0) == (fin > bord) else f[:, ::-1]; V_.append(P); F_.append(f + n0); bords.append(n0 + 49); n0 += len(P)
        return np.concatenate(V_).astype(F), np.concatenate(F_), bords
    def globe(s, gx=0., gz=0., nat=.03):
        """Les deux yeux, tournés vers (gx, gz) ; l'iris suit les points."""
        a = np.linspace(0, np.pi, 60); b = np.linspace(0, 2 * np.pi, 73)[:-1]; A, B = np.meshgrid(a, b, indexing='ij'); S = np.stack([np.sin(A) * np.cos(B), np.sin(A) * np.sin(B), np.cos(A)], -1).reshape(-1, 3); i = np.arange(59 * 72).reshape(59, 72); f = np.stack([i, i + 72, np.roll(i, -1, 1) + 72, np.roll(i, -1, 1)], -1).reshape(-1, 4); V_, F_ = [], []
        for c in (1, -1): g = V(gx - c * nat, -1, gz); g /= np.linalg.norm(g); x = np.cross(g, V(0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(x, g); k = 1 + .035 * np.exp(-(A.ravel() / .5) ** 2); V_.append((S * k[:, None]) @ np.stack([x, y, g], 1).T * s.ro + s.oeil * V(c, 1, 1)); F_.append(f + (0 if c > 0 else len(S)))
        q = np.stack([np.cos(B.ravel()), np.sin(B.ravel()), A.ravel() * .25], 1); return np.concatenate(V_).astype(F), np.concatenate(F_), np.r_[A.ravel(), A.ravel()], np.r_[q, q]
# ------------------------------------------------------------------ les poids des os
OS = ['racine', 'bassin', 'buste', 'tete', 'queue'] + [n + c for n in ('bras', 'avant_bras', 'main', 'oreille', 'cuisse', 'tibia', 'pied') for c in ('.L', '.R')]
def poids(P, sorte='habit'):
    """Le poids de chaque os en chaque point, d'après la position dans la pose de base. sorte : habit, manteau, jupe, bras, jambe, pied, tete, queue."""
    n = len(P); W = {}; Q = sym(P); x, z = P[:, 0], P[:, 2]; g = lisse(-.03, .03, x)
    if sorte in ('tete', 'queue'): return {sorte: np.ones(n, F)}
    if sorte == 'pied': return {'pied.L': (x > 0).astype(F), 'pied.R': (x <= 0).astype(F)}
    s1 = le_long(Q, EP, CO); L1 = np.linalg.norm(CO - EP); s2 = le_long(Q, CO, PO); L2 = np.linalg.norm(PO - CO); bd = os_(Q, EP - (CO - EP) * .15, PO + (MA - PO), .06, .05); b = lisse(-.035, .055, s1) * (np.maximum(lisse(.066, .034, bd), lisse(.255, .295, Q[:, 0]) * (bd < .10)) if sorte != 'bras' else 1.) * (Q[:, 0] > .10); av = lisse(-.045, .045, le_long(Q, CO, PO)) * (s1 > L1 * .5); m = lisse(L2 - .030, L2 + .022, s2) * av; T = 1 - b
    if sorte in ('jambe', 'habit', 'jupe', 'manteau'):
        am = sorte in ('jupe', 'manteau'); j = lisse(.44, .33, z) * (.36 if am else 1.); g = lisse(-.17, .17, x) if am else g; ge = lisse(.255, .165, z) * (not am); pi = lisse(.105, .060, z) * (not am)
        for c, k in (('.L', g), ('.R', 1 - g)): W['cuisse' + c] = T * j * k * (1 - ge); W['tibia' + c] = T * j * k * ge * (1 - pi); W['pied' + c] = T * j * k * ge * pi
        T = T * (1 - j)
    bu = lisse(.50, .64, z); W['bassin'], W['buste'] = T * (1 - bu), T * bu
    for c, k in (('.L', x > 0), ('.R', x <= 0)): W['bras' + c], W['avant_bras' + c], W['main' + c] = b * (1 - av) * k, b * av * (1 - m) * k, b * m * k
    return {k: w.astype(F) for k, w in W.items() if w.max() > .002}
