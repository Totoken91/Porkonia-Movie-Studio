"""Couennefort entière, montée à partir de la masse (ville_masse.py) : quelle pièce, où, et quelles lampes. Ni Blender ni image ici : le plan sert au rendu (ville_vue.py) comme à la visite en temps réel.
python ville.py brasserie.json sortie.json      brasserie.json : la brasserie déjà montée, relevée par scene_tirer.py
Façades : lacet 0 regarde vers -y, 90 vers +x, 180 vers +y, -90 vers -x."""
import json, math, sys, numpy as np
from terrain import relief_ville
from ville_masse import Masse, I0, I1, J0, J1, NI, NJ, RESERVE, k
N3 = 3.5; COTES = {'S': (0, -1, 0), 'E': (1, 0, 90), 'N': (0, 1, 180), 'O': (-1, 0, -90)}; PI = math.pi
class Plan:
    def __init__(s): s.N = {}; s.I = []; s.L = []; s.F = []; s.zones = []; s.zone = 'ville'
    def mat(s, nom, M, teinte=None): s.I.append([s.N.setdefault(nom, len(s.N)), *[round(float(v), 4) for v in M], *([teinte] if teinte is not None else [])]); s.zones.append(s.zone)
    def pose(s, nom, x, y, z, lacet=0, ech=1, teinte=None):
        e = ech if isinstance(ech, tuple) else (ech,) * 3; a = math.radians(lacet); c, q = math.cos(a), math.sin(a); s.mat(nom, (c * e[0], -q * e[1], 0, x, q * e[0], c * e[1], 0, y, 0, 0, e[2], z), teinte)
    def axes(s, nom, p, X, Z, ech=(1, 1, 1), teinte=None): X = np.array(X, float); X /= np.linalg.norm(X); Z = np.array(Z, float); Y = np.cross(Z, X); Y /= np.linalg.norm(Y); Z = np.cross(X, Y); R = np.stack([X, Y, Z], 1) * ech; s.mat(nom, np.c_[R, p].ravel(), teinte)
    def lampe(s, x, y, z, w, c=(1, .58, .24), r=.12, feu=0): s.L.append(dict(t='POINT', w=w, c=list(c), m=[[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]], r=r, s=[0, 0], f='', a=0)); feu and s.F.append([x, y, z, feu, 0.0])
    COUDE = {'calorifuge': .62, 'inox': .30, 'laiton': .20, 'rouille': .42}
    def tuyau(s, fam, *pts, ech=1.0):
        r = s.COUDE[fam] * ech; p = [np.array(q, float) for q in pts]; d = [(b - a) / np.linalg.norm(b - a) for a, b in zip(p, p[1:])]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            u = a + d[i] * (r if i else 0); v = b - d[i] * (r if i < len(d) - 1 else 0); l = np.linalg.norm(v - u); n = max(1, round(l / (3 * ech))) if l > 1.8 * ech else 0; h = (0, 0, 1) if abs(d[i][2]) < .5 else (0, -1, 0)
            if n: [s.axes(f'tuyau-{fam}-long', u + d[i] * (l / n * j), d[i], h, (l / n / 3, ech, ech)) for j in range(n)]
            elif l > .02: s.axes(f'tuyau-{fam}-court', u, d[i], h, (l, ech, ech))
            if i < len(d) - 1: s.axes(f'tuyau-{fam}-coude', v, d[i], d[i + 1], (ech,) * 3)
class Mur:      # un repère de façade : x le long, y vers l'intérieur
    def __init__(s, P, x, y, lacet): s.P, s.x, s.y, s.l = P, x, y, lacet; a = math.radians(lacet); s.c, s.s = math.cos(a), math.sin(a)
    def p(s, x, y=0, z=0): return (s.x + x * s.c - y * s.s, s.y + x * s.s + y * s.c, z)
    def pose(s, nom, x, y=0, z=0, lacet=0, ech=1, teinte=None): a = s.p(x, y, z); s.P.pose(nom, *a, s.l + lacet, ech, teinte)

CREPIS = [(1, .97, .90), (.96, .90, .78), (1.02, .88, .74), (.86, .86, .82), (1.04, .98, .84), (.90, .78, .66), (.80, .84, .80), (1.0, .84, .78), (1.05, 1.02, .95)]
BETONS = [(1.55, 1.45, 1.20), (1.35, 1.28, 1.10), (1.15, 1.12, 1.02), (1.6, 1.42, 1.12)]
BRIQUES = [(1, 1, 1), (.84, .82, .82), (1.10, 1.0, .92), (.92, .86, .80)]
FEN_C = ['crepi-fenetre', 'crepi-fenetre-allumee', 'crepi-fenetre-habitee', 'crepi-deux-fenetres', 'crepi-petite-fenetre']; P_FEN = [.30, .24, .14, .20, .12]
def batir(P, M):
    g = np.random.default_rng(5); H, B = M.h, M.b; dedans = lambda a, b: 0 <= a < NI and 0 <= b < NJ; ht = lambda a, b: H[a, b] if dedans(a, b) else 0; bat = lambda a, b: B[a, b] if dedans(a, b) else -1
    nb = len(M.st); TC = [CREPIS[int(v)] for v in g.integers(0, len(CREPIS), nb)]; TB = [BETONS[int(v)] for v in g.integers(0, 4, nb)]; TR = [BRIQUES[int(v)] for v in g.integers(0, 4, nb)]; stats = {}
    def ecart(a, b, dx, dy, L):      # combien de cases libres devant, à ce niveau, et ce qu'il y a au bout
        n = 0
        while n < 9 and ht(a + dx * (n + 1), b + dy * (n + 1)) <= L: n += 1; 
        return n
    # --- les façades, front par front
    for nom, (dx, dy, la) in COTES.items():
        lat = (1, 0) if dx == 0 else (0, 1); fait = np.zeros((NI, NJ), bool)
        for a in range(NI):
            for b in range(NJ):
                if fait[a, b] or B[a, b] < 0 or ht(a + dx, b + dy) >= H[a, b]: continue
                run = []; u, v = a, b
                while dedans(u, v) and B[u, v] == B[a, b] and ht(u + dx, v + dy) < H[u, v]: run.append((u, v)); fait[u, v] = 1; u += lat[0]; v += lat[1]
                if la in (180, -90): run = run[::-1]      # de gauche à droite quand on fait face au mur
                front(P, M, g, run, nom, dx, dy, la, B[a, b], ht, bat, ecart, TC, TB, TR)
    toits(P, M, g, ht, bat, TC)
def front(P, M, g, run, nom, dx, dy, la, n, ht, bat, ecart, TC, TB, TR):
    H = M.h; st = M.st[n]; w = len(run); u0, v0 = run[0]; X, Y = (u0 + I0) * 4, (v0 + J0) * 4; coin = {0: (X, Y), 90: (X + 4, Y), 180: (X + 4, Y + 4), -90: (X, Y + 4)}[la]; m = Mur(P, *coin, la); haut = H[run[0]]; bas = [ht(u + dx, v + dy) for u, v in run]; B0 = min(bas); q = [M.q[u + dx, v + dy] if 0 <= u + dx < M.h.shape[0] and 0 <= v + dy < M.h.shape[1] else 'bord' for u, v in run]; E = [[ecart(u, v, dx, dy, L) for L in range(haut)] for u, v in run]; large = max(max(e[b:] or [0]) for e, b in zip(E, bas)); vers_bras = any(x == 'brasserie' for x in q); cour = any('puits' in x or x == 'ficelles' for x in q); ficelles = any(x == 'ficelles' for x in q)
    galerie = (w >= 3 and large >= 2 and not vers_bras and haut - B0 >= 3 and st != 'brique' and (ficelles or g.random() < (.62 if cour else .34))); esc = galerie and w >= 3; rangs = set(L for L in range(max(1, B0 + 1), haut) if ficelles or g.random() < .82) if galerie else set(); pente = 2 + int(g.integers(0, 3)); monte = not galerie and w >= 2 and large >= 2 and g.random() < (.30 if cour else .10) and haut - B0 >= 5; cm = int(g.integers(0, w)); tub = g.random() < .36 and haut - B0 >= 3 and not ficelles; ct = int(g.integers(1, w)) if w > 1 else 0
    pv = .30 + .25 * g.random()
    for c, (u, v) in enumerate(run):
        for L in range(bas[c], haut):
            e = E[c][L]; z = L * N3; r = g.random(); brq = st == 'brique' or (L < pente and st in ('crepi', 'mixte', 'beton') and g.random() < (.93 if L < pente - 1 else .6)); fente = e <= 1; t = None; galet = L in rangs and not (esc and c == w - 1)
            if monte and c == cm: p = 'crepi-plein' if st != 'beton' else 'facade-pleine'
            elif brq:
                if L == 0 and e >= 2 and r < .20: p = 'brique-porche'
                elif L == 0 and e >= 2 and r < .34: p = 'brique-quai-ouvert'
                elif r < (.20 if fente else .44): p = 'brique-arche-vitree'
                elif r < (.34 if fente else .66): p = 'brique-fenetre'
                else: p = 'brique-pleine'
            elif st == 'beton' or (st == 'mixte' and L >= (haut * 2) // 3):
                p = g.choice(['facade-pleine', 'facade-pleine-2', 'facade-fenetre', 'facade-fenetre-allumee', 'facade-deux-fenetres', 'facade-verriere', 'facade-loggia'], p=[.26, .14, .17, .12, .14, .09, .08] if not fente else [.48, .26, .10, .05, .11, 0, 0])
                if galet and g.random() < .5: p = 'facade-porte'
            elif galet: p = g.choice(['crepi-porte-palier', 'crepi-deux-portes', 'crepi-boucherie', 'crepi-fenetre-allumee', 'crepi-fenetre', 'crepi-deux-fenetres', 'crepi-brique'], p=[.27, .17, .05, .17, .14, .12, .08])
            elif fente: p = g.choice(['crepi-plein', 'crepi-brique', 'crepi-descente', 'crepi-petite-fenetre', 'crepi-fenetre'], p=[.34, .22, .16, .16, .12])
            elif r < pv: p = g.choice(['crepi-plein', 'crepi-brique', 'crepi-descente'], p=[.38, .36, .26])
            else: p = g.choice(FEN_C, p=P_FEN)
            t = TR[n] if p.startswith('brique') else TB[n] if p.startswith('facade') else TC[n]; t = [round(x * (1 + .05 * g.normal()), 3) for x in t] if g.random() < .5 else list(t)
            d = (.004 if c == w - 1 else 0), (.004 if c == 0 else 0); m.pose(p, c * 4 + 2 + (d[1] - d[0]) / 2, 0, z, ech=((4 - d[0] - d[1]) / 4, 1, 1) if sum(d) and la in (0, 180) else 1, teinte=t)
            if p == 'crepi-porte-palier' and g.random() < .8: P.lampe(*m.p(c * 4 + 2.12, -.42, z + 2.35), 9)
            if p == 'brique-porche': P.lampe(*m.p(c * 4 + 2, -.5, z + 3.1), 26, feu=.25)
            if p == 'brique-quai-ouvert': P.lampe(*m.p(c * 4 + 2, .8, z + 2.6), 45, (.86, 1, .66))
            if galet: m.pose('coursive-habitee' if g.random() < .36 else 'coursive', c * 4 + 2, 0, z); c == 0 and m.pose('coursive-bout', .03, 0, z)
            elif p in ('crepi-fenetre', 'crepi-fenetre-allumee') and e >= 1 and g.random() < .24 and L > bas[c]: m.pose('balcon', c * 4 + 2, 0, z + .03)
            elif p == 'brique-pleine' and e >= 2 and g.random() < .10 and L < 3: m.pose('lierre', c * 4 + 2, -.02, z, ech=(1.6, 1, 1.5))
        if esc and c == w - 1:
            for L in range(max(B0, bas[c]), haut):
                if (L + 1 in rangs or L in rangs or L == bas[c]): m.pose('escalier-facade', c * 4 + 2, 0, L * N3)
    top = haut * N3
    if monte:
        for L in range(bas[cm], haut): m.pose('gaine-monte-charge', cm * 4 + 2, 0, L * N3)
        m.pose('monte-charge-treuil', cm * 4 + 2, -.85, top + .2); m.pose('monte-charge-cabine', cm * 4 + 2, -.9, bas[cm] * N3 + .1 + N3 * int(g.integers(0, max(1, haut - bas[cm] - 1))))
    if tub:
        for L in range(max(bas[ct], bas[max(0, ct - 1)]), haut): m.pose('faisceau-de-tuyaux', ct * 4, 0, L * N3, ech=(.85 if w > 1 else .6, 1, 1))
    if not galerie and not vers_bras and large >= 2 and w >= 2 and g.random() < .42:      # une conduite qui court, puis descend
        f = g.choice(['inox', 'rouille', 'calorifuge'], p=[.5, .3, .2]); e = 1.0 if f != 'calorifuge' else .7; L = int(g.integers(B0 + 1, haut)) if haut - B0 > 1 else B0; z = L * N3 + 3.28; x1 = w * 4 - .7; y = -.55; P.tuyau(f, m.p(.1, y, z), m.p(x1, y, z), m.p(x1, y, max(bas[-1] * N3 + .1, 0)), ech=e)
        if g.random() < .5: P.tuyau('inox', m.p(.1, -.32, z - .42), m.p(x1 - .6, -.32, z - .42), m.p(x1 - .6, -.32, max(bas[-1] * N3 + .1, 0)), ech=.8)
    for c in range(w):      # le couronnement
        if M.toit[n] in ('plat', 'houblon') and H[run[c]] == haut: m.pose('corniche-beton', c * 4 + 2, 0, top, ech=(1, 1, .8), teinte=TB[n])
    # entre deux murs qui se font face : linge, câbles, passerelles
    if nom in ('S', 'O'):
        for c, (u, v) in enumerate(run):
            for L in range(max(bas[c], 1), haut):
                e = E[c][L]; 
                if not 1 <= e <= 6 or not (0 <= u + dx * (e + 1) < M.h.shape[0] and 0 <= v + dy * (e + 1) < M.h.shape[1]) or ht(u + dx * (e + 1), v + dy * (e + 1)) <= L or bat(u + dx * (e + 1), v + dy * (e + 1)) < 0 or vers_bras: continue
                r = g.random(); z = L * N3
                if e == 1 and r < .085: P.axes('passerelle-grillagee', m.p(c * 4 + 2, -2, z + .05), (dx, dy, 0), (0, 0, 1)); continue
                k_ = 'corde-a-linge' if r < .22 else 'corde-a-linge-2' if r < .33 else 'cables-tendus' if r < .44 else None
                if not k_ or (e > 4): continue
                x = c * 4 + g.uniform(.6, 3.4); z += g.uniform(2.3, 3.3); l = 4 * e; f = .035 * l; zz = lambda t: z - f * 4 * t * (1 - t)
                for q_ in range(e): t0, t1 = q_ / e, (q_ + 1) / e; A_, B_ = np.array(m.p(x, -l * t0, zz(t0))), np.array(m.p(x, -l * t1, zz(t1))); d = B_ - A_; P.axes(k_, (A_ + B_) / 2, d, (0, 0, 1), (np.linalg.norm(d) / 4, 1, 1))
def toits(P, M, g, ht, bat, TC):
    for n in range(len(M.st)):
        C = np.argwhere(M.b == n)
        if not len(C): continue
        h = M.h[tuple(C[0])]; z = h * N3; i0, j0 = C.min(0); i1, j1 = C.max(0) + 1; plein = len(C) == (i1 - i0) * (j1 - j0); t = M.toit[n]; w, d = i1 - i0, j1 - j0; x0, y0 = (i0 + I0) * 4, (j0 + J0) * 4; creux = any('puits' in str(M.q[tuple(c)]) or 'fente' in str(M.q[tuple(c)]) for c in C)
        if creux: t = 'plat'
        if t in ('tuiles', 'zinc', 'tole') and plein and min(w, d) >= 2:
            enx = w >= d; L_, D_ = (w, d) if enx else (d, w); loc = (lambda x, y: (x0 + x, y0 + y)) if enx else (lambda x, y: (x0 + w * 4 - y, y0 + x)); la = 0 if enx else 90; nom = 'toit-tuiles-pan' if t == 'tuiles' else 'toit-zinc-pan'; hp = 1.9 if t == 'tuiles' else 1.0
            for q in range(D_ // 2):
                for a in range(L_): P.pose(nom, *loc(a * 4 + 2, q * 8 + 2), z + .05, la); P.pose(nom, *loc(a * 4 + 2, q * 8 + 6), z + .05, la + 180); t == 'tuiles' and P.pose('faitage-de-tuiles', *loc(a * 4 + 2, q * 8 + 4), z + 2.02, la)
                for a, s in ((0, -90), (L_ * 4, 90)): P.pose('pignon-de-toit', *loc(a + (.02 if a == 0 else -.02), q * 8 + 4), z, la + s, (1, 1, hp / 1.9), TC[n])
            if D_ % 2:
                for a in range(L_): P.pose('toit-plat', *loc(a * 4 + 2, D_ * 4 - 2), z, 90 * int(g.integers(0, 4)))
                P.pose('corniche-beton', *loc(L_ * 2, D_ * 4), z, la + 180, (L_, 1, .8))
            for _ in range(1 + L_ // 3): P.pose('souche-de-cheminees', *loc(g.uniform(2, L_ * 4 - 2), 4 + 8 * int(g.integers(0, D_ // 2)) + g.choice([-1.2, 1.2])), z + hp * .45, la + 90 * int(g.integers(0, 2)), .9)
            if g.random() < .6: P.pose('antenne-rateau', *loc(g.uniform(1, L_ * 4 - 1), 4), z + hp - .1, g.uniform(0, 360))
            continue
        for (a, b) in C: P.pose('toit-plat', (a + I0) * 4 + 2, (b + J0) * 4 + 2, z + .01, 90 * int(g.integers(0, 4)))
        S = {(a, b) for a, b in map(tuple, C)}; libre = list(S); g.shuffle(libre); libre = [tuple(x) for x in libre]; ce = lambda c: ((c[0] + I0) * 4 + 2, (c[1] + J0) * 4 + 2); vue = lambda c: any(ht(c[0] + a, c[1] + b) < h for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if creux:
            if len(C) >= 4:
                for c in libre[::3]: x, y = ce(c); P.pose(g.choice(['cuve-a-chapeau', 'cuve-moyenne', 'cuve-fermentation', 'extracteur-toit', 'palette-de-futs']), x, y, z + .03, g.uniform(0, 360)); g.random() < .5 and P.lampe(x + 1.5, y, z + 3.2, 60, feu=.2)
            continue
        if h == 7 and -4 <= i0 + I0 and i1 + I0 <= 5 and j0 + J0 >= -1 and j1 + J0 <= 1: continue      # sous le point de vue validé : toit nu
        if t == 'houblon' or t in ('tuiles', 'zinc', 'tole') and not plein and g.random() < .4:
            for c in S:
                x, y = ce(c); dd = all((c[0] + a, c[1] + b) in S for a in (-1, 0, 1) for b in (-1, 0, 1))
                if dd or (not vue(c) and g.random() < .8): [P.pose('houblonniere-rang', x, y + o, z + .02, 180 * int(g.integers(0, 2))) for o in (-1, 1)]
                elif g.random() < .55: P.pose('bac-houblon', x + g.uniform(-.1, .1), y + g.uniform(-.7, .7), z + .02, 90 * (not ((c[0] - 1, c[1]) in S and (c[0] + 1, c[1]) in S)))
            bord = [c for c in libre if vue(c)]; bord and P.pose('table-de-toit', *ce(bord[0]), z + .02, g.uniform(0, 360)); len(bord) > 2 and P.pose('serre-de-toit', *ce(bord[1]), z + .02, 90 * int(g.integers(0, 2))); continue
        pris = 0; L_ = []
        if len(C) >= 4: L_.append(('edicule-escalier', (1, 1, 1), 90 * int(g.integers(0, 4)), .5))
        L_ += [(k_, e, None if r is None else 90 * int(g.integers(0, 4)), j) for k_, pr, e, r, j in (('citerne-sur-pieds', .42, (1, 1, 1), None, .6), ('cabanon-de-toit', .48, (1, 1, 1), 1, .3), ('serre-de-toit', .32, (1, 1, 1), 1, .1), ('verriere-de-toit', .26, (1, 1, 1), 1, 0), ('bac-houblon', .70, (1, 1, 1), 1, .2), ('bac-houblon', .55, (1, 1, 1), 1, .2), ('bac-houblon', .4, (1, 1, 1), 1, .2), ('table-de-toit', .42, (1, 1, 1), None, .8), ('barbecue-fut', .18, (1, 1, 1), None, 1), ('extracteur-turbine', .6, (1, 1, 1), None, 1.2), ('extracteur-turbine', .5, (1, 1, 1), None, 1.2), ('extracteur-toit', .5, (1, 1, 1), None, 1.2), ('souche-de-cheminees', .4, (1, 1, 1), 1, .6), ('antenne-rateau', .55, (1, 1, 1), None, 1), ('cuve-a-chapeau', .12, (1, 1, 1), None, .5), ('cheminee-usine', .05, (.8, .8, .8), None, .2), ('pile-de-caisses', .15, (1, 1, 1), None, 1)) if g.random() < pr]
        for (k_, e, r, j), c in zip(L_, libre): x, y = ce(c); P.pose(k_, x + g.uniform(-j, j), y + g.uniform(-j, j), z + .02, g.uniform(0, 360) if r is None else r, e); k_ == 'cabanon-de-toit' and P.lampe(x, y - 2.0, z + 2.4, 8); k_ == 'barbecue-fut' and P.lampe(x, y, z + 1.3, 14, (1, .3, .06))
        if len(C) >= 6 and g.random() < .55 and w >= 2: y = y0 + g.uniform(1, d * 4 - 1) if plein else ce(libre[0])[1]; f = g.choice(['inox', 'rouille']); plein and P.tuyau(f, (x0 + .8, y, z + .35), (x0 + w * 4 - 1.2, y, z + .35), (x0 + w * 4 - 1.2, y, z + 1.5))
def rue(M):
    """Les cases pavées : cours et fentes du bloc, la rue qui en fait le tour, le terminal à l'est."""
    cone = lambda x, y: (y > 84 and x > -24) or (x > 34 and y > 26); o = set()
    for i in range(I0 - 3, I1 + 30):
        for j in range(J0 - 3, J1 + 2):
            x, y = i * 4 + 2, j * 4 + 2; dans = I0 <= i < I1 and J0 <= j < J1
            if dans: M.b[k(i, j)] == -1 and o.add((i, j))
            elif not cone(x, y) and (i < I1 + 5 or -20 <= j < 2): o.add((i, j))
    return o
MAISONS = {'maison-tuiles-blanche': (9.03, 9.45), 'maison-tuiles-bleue': (7.63, 8.84), 'maison-basse': (7.43, 8.05), 'fermette': (12.43, 9.25), 'maison-volets-bruns': (8.43, 9.45), 'maison-volets-bleus': (9.03, 9.45), 'maison-rose': (7.43, 8.24), 'maison-longue': (12.03, 8.25), 'maison-grise': (4.83, 8.24), 'maison-volets-sauge': (9.03, 8.25), 'grange': (11.33, 9.68)}
def hauteur(x, y): return float(relief_ville(np.array([x]), np.array([y]))[0])
def faubourg(P, M, g):
    """De l'autre côté de la rue : des rangs de maisons, leurs jardins, des arbres."""
    P.zone = 'faubourg'; noms = list(MAISONS); ob = []
    libre = lambda x, y, r: all((x - a) ** 2 + (y - b) ** 2 > (r + q) ** 2 for a, b, q in ob)
    def rang(x, y, ux, uy, la, l, creux):      # des maisons côte à côte, la porte sur la rue
        t = 0
        while t < l:
            n = str(g.choice(noms, p=np.array([2, 2, 2, 1, 2, 1, 1, 1, 1.5, 1, .8]) / 15.3)); w, d = MAISONS[n]
            if t + w > l: break
            if g.random() < creux: e = g.uniform(5, 12); cx, cy = x + ux * (t + e / 2) - uy * 4, y + uy * (t + e / 2) + ux * 4; P.pose(str(g.choice(['tilleul-rond', 'chene', 'arbre-roux', 'buisson'])), cx, cy, hauteur(cx, cy), g.uniform(0, 360), g.uniform(.5, .8)); ob.append((cx, cy, 4)); t += e; continue
            r = g.uniform(0, .9); cx, cy = x + ux * (t + w / 2) - uy * r, y + uy * (t + w / 2) + ux * r; m = .5 * (d + 1); P.pose(n, cx, cy, hauteur(cx, cy) + .02, la, teinte=[round(v, 3) for v in np.array([.92, .90, .84]) * (1 + .06 * g.normal(size=3))]); ob.append((cx - uy * m, cy + ux * m, max(w, d) * .62)); t += w + (.02 if g.random() < .7 else g.uniform(1, 4))
    # u le long du rang, la façade tournée vers la ville : vers +y au sud, vers +x à l'ouest
    rang(44, -93, -1, 0, 180, 205, .10); rang(-157, -90, 0, -1 * -1, 90, 250, .10)
    for k_ in range(1, 5): rang(50 - g.uniform(0, 20), -93 - 27 * k_, -1, 0, 180 if k_ % 2 else 180, 200 - 10 * k_, .16 + .08 * k_); rang(-157 - 27 * k_, -96 + g.uniform(0, 30), 0, 1, 90, 240 - 16 * k_, .16 + .08 * k_)
    for _ in range(420):
        a = g.uniform(0, 2 * PI); x, y = 4 + (190 + g.exponential(60)) * math.cos(a), 30 + (165 + g.exponential(60)) * math.sin(a)
        if (y > 84 and -.14 * y < x < .7 * y) or (-156 < x < 162 and -92 < y < 168) or not libre(x, y, 4): continue
        P.pose(str(g.choice(['chene', 'tilleul-rond', 'arbre-roux', 'buisson', 'haie', 'sapin'], p=[.3, .3, .1, .15, .1, .05])), x, y, hauteur(x, y) - .05, g.uniform(0, 360), g.uniform(.6, 1.1)); ob.append((x, y, 3))
    for y in range(-76, 130, 22): P.pose('lampadaire-douzi', -154.6, y, 0, 90); P.lampe(-153.6, y, 4.9, 90, feu=.25)
    for x in range(-130, 36, 22): P.pose('lampadaire-douzi', x, -90.6, 0, 180); P.lampe(x, -89.6, 4.9, 90, feu=.25)
def sols(P, M, g):
    """Le pavé des cours et du terre-plein, les quais à l'est, les fonds de puits."""
    res = {(i, j) for i in range(RESERVE[0], RESERVE[1]) for j in range(RESERVE[2], RESERVE[3])}
    for i, j in sorted((rue(M) - res) | {(i, j) for i in range(RESERVE[0], RESERVE[1]) for j in range(RESERVE[2], 6)}): P.pose('sol-de-quai', i * 4 + 2, j * 4 + 2, 0, 90 * int(g.integers(0, 4)))
    bord = rue(M); tt = {(i, j) for (i, j) in bord if i >= I1 + 5}
    for (i, j) in tt:      # le terminal est sur un remblai tenu par un mur
        for dx, dy, la in COTES.values():
            q = (i + dx, j + dy)
            if q in bord: continue
            cx, cy = i * 4 + 2 + dx * 2, j * 4 + 2 + dy * 2; P.pose('mur-de-soutenement', cx, cy, -3.5, la); P.pose('garde-corps-jaune', cx - dx * .25, cy - dy * .25, 0, la)
    # la Cour des Ficelles et les autres fonds
    for nom, (i0, i1, j0, j1, h) in M.puits.items():
        x0, x1, y0, y1 = i0 * 4, i1 * 4, j0 * 4, j1 * 4
        if h or not (nom.startswith('puits') or nom == 'ficelles'): continue
        for _ in range(max(2, (i1 - i0) * (j1 - j0) // 5)): P.pose(g.choice(['cuve-fermentation', 'cuve-a-chapeau', 'palette-de-futs', 'pile-de-caisses', 'cuve-ibc', 'cuve-moyenne']), g.uniform(x0 + 3, x1 - 3), g.uniform(y0 + 3, y1 - 3), .02, g.uniform(0, 360))
        for z in (3.0, 12, 22): P.lampe((x0 + x1) / 2, (y0 + y1) / 2, z, 150 if z < 5 else 90, r=.5)
def quais(P, M, g):
    """Les quais périphériques, au pied de la façade est, et le terminal de la Douzi Ambrée."""
    P.zone = 'quais'; X = I1 * 4
    for j in range(J0 + 4, 1):
        y = j * 4 + 2
        if j in (-2,): continue
        if j == J0 + 4: P.pose('quai-escalier', X + 2, y - 2, 0, 0) if False else None
        P.pose('quai-beton', X + 2, y, 0, 90); j < 1 and P.pose('auvent-de-quai', X, y, 1.1, 90)
        if g.random() < .55: P.pose(g.choice(['palette-de-futs', 'pile-de-caisses', 'cuve-ibc', 'transpalette', 'chariot-boucher', 'pile-de-bacs']), X + g.uniform(1, 2.6), y + g.uniform(-1, 1), 1.1, g.uniform(0, 360))
        if j % 2: P.lampe(X + 2.2, y, 5.3, 130, (1, .78, .44), .3)
    for y, v in ((-58, 'camion-brasseur'), (-50, 'camion-brasseur'), (-38, 'camion-citerne'), (-24, 'camion-brasseur'), (-15, 'camion-brasseur')): P.pose(v, X + 4.35 + (9.2 if 'citerne' in v else 8.75), y, .01, 180 + g.uniform(-1.5, 1.5))
    P.pose('quai-escalier', X + 4, -5.4, 0, 90); P.pose('quai-escalier', X + 4, -62.6, 0, 90); [P.pose('bollard-jaune', X + 4.5, y, 0) for y in (-61, -54, -46, -42, -30, -20, -11)]
    # le terminal : deux rangs de cuves géantes, le pipeline, les hangars
    P.zone = 'terminal'; XT = 76
    for a in range(5):
        for b in range(2): x, y = XT + a * 10.5, -62 + b * 11; P.pose('cuve-terminal', x, y, 0, 0 if b == 0 else 180, (1, 1, 1 - .10 * ((a + b) % 2))); 
        P.lampe(XT + a * 10.5, -56.5, 7, 300, (1, .52, .20), .4, .5)
    zc = 7.36
    def ligne(x0, x1, y, z): n = round((x1 - x0) / 4); [P.pose('grande-conduite', x0 + i * 4, y, z) for i in range(n)]; [P.pose('portique-conduite', x0 + i * 4, y, 0) for i in range(2, n, 3)]
    ligne(X - 1, XT + 47, -31, zc); P.axes('grande-conduite-coude', (XT + 47, -31, zc), (1, 0, 0), (0, -1, 0)); [P.axes('grande-conduite', (XT + 48.7, -32.7 - 4 * i, zc), (0, -1, 0), (0, 0, 1)) for i in range(6)]; [P.pose('portique-conduite', XT + 48.7, -38 - 12 * i, 0, 90) for i in range(2)]; P.axes('grande-conduite-coude', (XT + 48.7, -56.7, zc), (0, -1, 0), (0, 0, -1)); P.axes('grande-conduite', (XT + 48.7, -58.4, zc - 1.7), (0, 0, -1), (1, 0, 0), (1.35, 1, 1))
    ligne(X - 1, X + 23, -71, zc + 3.4) if False else None
    for a in range(5): P.tuyau('calorifuge', (XT + a * 10.5, -46.7, 1.2), (XT + a * 10.5, -40, 1.2), (XT + a * 10.5, -40, 5.9), ech=1.1)
    def hangar(x, y, nx, ny, portes=()):
        for la, n, (cx, cy) in ((0, nx, (x, y)), (90, ny, (x + nx * 4, y)), (180, nx, (x + nx * 4, y + ny * 4)), (-90, ny, (x, y + ny * 4))): m = Mur(P, cx, cy, la); [m.pose('hangar-porte' if (la, i) in portes else 'hangar-terminal', i * 4 + 2) for i in range(n)]; [P.lampe(*m.p(i * 4 + 2, -.6, 4.6), 60, feu=.3) for i in range(n) if (la, i) in portes]
        for i in range(nx):
            for q in range(ny // 2): P.pose('toit-zinc-pan', x + i * 4 + 2, y + q * 8 + 2, 7.1, 0); P.pose('toit-zinc-pan', x + i * 4 + 2, y + q * 8 + 6, 7.1, 180)
        for q in range(ny // 2): P.pose('pignon-de-toit', x + .05, y + q * 8 + 4, 7.05, -90, (1, 1, .53)); P.pose('pignon-de-toit', x + nx * 4 - .05, y + q * 8 + 4, 7.05, 90, (1, 1, .53))
        [P.pose('verriere-de-toit', x + i * 4 + 2, y + 4, 8.05, 0, .8) for i in range(1, nx - 1, 3)]; [P.pose('extracteur-turbine', x + i * 4 + 1, y + 2.5, 7.9) for i in range(0, nx, 2)]
    hangar(XT - 2, -20, 11, 4, {(0, 1), (0, 4), (0, 7), (0, 9), (-90, 1)}); hangar(XT + 34 + 12, -20, 4, 4, {(0, 1), (-90, 2)}) if False else None
    for x, y, la, v in ((XT + 3, -27, 12, 'camion-citerne'), (XT + 18, -26.3, -4, 'camion-citerne'), (XT + 34, -38.5, 184, 'camion-citerne'), (56, -66, 92, 'camion-citerne'), (61, -12, 78, 'camion-brasseur')): P.pose(v, x, y, .01, la)
    for _ in range(26): P.pose(g.choice(['cuve-ibc', 'palette-de-futs', 'pile-de-caisses', 'palette-de-futs']), XT + g.uniform(0, 42), g.choice([-22.5, -45, -69]) + g.uniform(-.6, .6), .01, g.choice([0, 90]) + g.uniform(-8, 8))
    [P.pose('bollard-jaune', XT - 5 + 3 * i, -44.5, 0) for i in range(17)]; [(P.lampe(x, y, 8.2, 420, (1, .50, .18), .3, .6), P.pose('lampe-sodium', x, y + .7, 8.2, 0, 1.6)) for x, y in ((60, -30.2), (84, -30.2), (108, -30.2))]
    # au sud et à l'ouest, des remises et de quoi vivre au pied du mur
    P.zone = 'quais'
    for _ in range(44): a = g.uniform(I0 * 4, I1 * 4); P.pose(g.choice(['palette-de-futs', 'pile-de-caisses', 'cuve-ibc', 'caisse-bleue', 'bac-de-ramassage']), a, J0 * 4 - g.uniform(1.0, 2.4), .01, g.uniform(0, 360))
    for x, y, la, v in ((-60, -88, 90, 'fourgonnette'), (-20, -87, -90, 'fourgonnette-boucherie'), (10, -88, 84, 'camion-brasseur'), (-110, -87, 90, 'fourgonnette')): P.pose(v, x, y, .01, la)
def interieurs(P, M, g):
    """Les lieux du manifeste, à l'intérieur du bloc, à leur vraie place."""
    V = []; BL = (1, .80, .56)      # dedans, des ampoules blanc chaud : au sodium de la rue, tout virait à l'orange
    def lampe(x, y, z, w, c=BL, r=.14): P.lampe(x, y, z, w * 2.4, c, r)
    def piece(x, y, z, nx, ny, mur, sol, plaf, ouv=(), zp=N3, teinte=None):      # une salle : murs tournés vers l'intérieur
        for la, n, (cx, cy) in ((0, nx, (x, y + ny * 4)), (-90, ny, (x + nx * 4, y + ny * 4)), (180, nx, (x + nx * 4, y)), (90, ny, (x, y))):
            m = Mur(P, cx, cy, la)
            for i in range(n):
                q = mur(la, i) if (la, i) not in ouv else ouv[(la, i)]; q and m.pose(q, i * 4 + 2, 0, z, teinte=teinte)
        for i in range(nx):
            for j in range(ny): sol and P.pose(sol, x + i * 4 + 2, y + j * 4 + 2, z + .01, 0 if sol == 'sol-de-cave' else 90 * int(g.integers(0, 4))); plaf and P.pose(plaf, x + i * 4 + 2, y + j * 4 + 2, z + zp - .12)
    # --- le Fond des Cuves : huit travées sur quatre, à l'ouest de la Cour des Ficelles
    P.zone = 'fond-des-cuves'; x, y = -96, -20; nx, ny = 8, 4; piece(x, y, 0, nx, ny, lambda a, i: 'brique-pleine' if (i + a) % 3 else 'brique-arche-vitree', 'sol-de-cave', None, {(-90, 1): None})
    for i in range(nx):
        for j in range(ny):
            cx, cy = x + i * 4 + 2, y + j * 4 + 2; P.pose('voute-brique', cx, cy, 0)
            if (i + j) % 2 == 0: P.pose('suspension-emaillee', cx, cy, 3.22); lampe(cx, cy, 2.35, 34)
    for i in range(0, 6, 1): P.pose('cuve-couchee', x + i * 4 + 2, y + 1.9, .02, 90, .92) if i % 3 != 2 else P.pose('foudre-debout', x + i * 4 + 2, y + 1.8, .02, 20 * i)
    [P.pose('porte-frigo', x + i * 4 + 2, y + ny * 4 - .02, 0) for i in (1, 3, 5)]; [P.pose('rayonnage-viande', x + i * 4 + 2, y + ny * 4 - .3, 0) for i in (0, 4)]; P.pose('rack-a-futs', x + 26, y + 15.7, 0); [P.pose('rail-de-jambons', x + i * 4 + 2, y + 10, 3.15, 90) for i in range(1, 7, 2)]; [P.pose('pile-de-bacs', x + a, y + b, 0, r) for a, b, r in ((7.2, 11, 12), (15, 13.2, -8), (22.5, 6, 30))]; [P.pose('chariot-plateaux', x + a, y + b, 0, r) for a, b, r in ((10.4, 12.3, 5), (18.5, 7, 70))]; P.pose('tuyau-souple', x + 13, y + 6, .02, 40); P.pose('pompe-a-biere', x + 12, y + 4.7, .02, 15)
    V += [dict(nom='Fond des Cuves', de=[x + 26.6, y + 6.3, 1.65], vers=[x + 6, y + 2.6, 1.3])]
    for q, f in ((3.02, 'inox'), (2.86, 'laiton')): P.tuyau(f, (x + .3, y + 8 - .9, q), (x + 31.5, y + 8 - .9, q), ech=.9)
    # --- la Traversée tiède : un couloir à l'étage, de la cour au monte-charge
    P.zone = 'traversee-tiede'; x, y, z = -44, -18, 7.0; n = 8; [P.pose('couloir-tiede', x + i * 4 + 2, y, z + .02) for i in range(n)]; [lampe(x + i * 4 + 2, y, z + 2.35, 15, (1, .66, .34), .3) for i in range(n)]; P.pose('passe-plat-mure', x + 14, y + 1.145, z + .02); P.pose('crepi-porte-palier', x + n * 4, y, z, -90); P.pose('crepi-porte-palier', x - .05, y, z, 90); [P.pose('fut-inox', x + a, y + b, z + .03, 40 * a) for a, b in ((20.5, .78), (21.1, .80), (6.2, -.80))]; P.pose('diable-a-futs', x + 22.2, y + .72, z + .03, 200); P.pose('boitier-appel', x + 30.4, y + 1.14, z + 1.35)
    V += [dict(nom='Traversée tiède', de=[x + 2.2, y - .25, z + 1.62], vers=[x + 24, y + .25, z + 1.3])]
    # --- la cuisine commune, au quatrième, fenêtres sur la Cour des Ficelles
    P.zone = 'cuisine-commune'; x, y, z = -73.2, -4, 10.5; piece(x, y, z, 2, 2, lambda a, i: 'crepi-plein', 'sol-carrele', 'plafond-de-logement', {(180, 0): 'crepi-porte-palier', (-90, 0): 'crepi-fenetre', (-90, 1): 'crepi-fenetre-habitee'}, teinte=[1.0, .90, .70]); P.pose('evier-cuisine', x + 1.2, y + 7.97, z); P.pose('gaziniere', x + 2.35, y + 7.97, z); P.pose('etagere-vaisselle', x + 1.5, y + 7.97, z + 1.62); P.pose('radiateur-fonte', x + 5.4, y + 7.97, z); P.pose('etagere-vaisselle', x + .03, y + 5.2, z + 1.3, 90)
    for a, b in ((3.4, 4.2), (4.85, 4.2)): P.pose('table-formica', x + a, y + b, z + .01)
    [P.pose('chaise-formica', x + a, y + b, z + .01, r + g.uniform(-14, 14)) for a, b, r in ((3.0, 5.0, 0), (3.9, 5.05, 0), (5.1, 5.0, 0), (3.1, 3.4, 180), (4.4, 3.35, 180), (5.3, 3.4, 180), (6.3, 4.2, -90))]; P.pose('suspension-emaillee', x + 4.1, y + 4.2, z + 3.3, 0); lampe(x + 4.1, y + 4.2, z + 2.45, 70, BL, .1); lampe(x + 2, y + 6.8, z + 2.5, 22); P.pose('chope-douzi-pleine', x + 3.6, y + 4.3, z + .76); P.pose('miche', x + 4.5, y + 4.25, z + .76, 20); P.pose('planche-charcuterie', x + 5.1, y + 4.1, z + .76, 70)
    V += [dict(nom='Cuisine commune', de=[x + 7.3, y + .9, z + 1.62], vers=[x + 2.2, y + 6.0, z + 1.15])]
    # --- l'atelier de réparation du monte-charge, sous le puits
    P.zone = 'atelier-monte-charge'; x, y = -72, 36; piece(x, y, 0, 3, 2, lambda a, i: 'brique-pleine', 'sol-de-cave', None, {(0, 2): None, (0, 1): None}); P.pose('brique-pleine', x + 6, y + 8, 0)
    for i in range(3): [P.pose('voute-brique', x + i * 4 + 2, y + j * 4 + 2, 0) for j in range(2)]; P.pose('suspension-emaillee', x + i * 4 + 2, y + 3.9 if i == 1 else y + 2.4, 3.2); lampe(x + i * 4 + 2, y + 3.9 if i == 1 else y + 2.4, 2.35, 42)
    P.pose('etabli-etau', x + 2.2, y + 7.6, 0); P.pose('panneau-outils', x + 2.0, y + 7.96, 1.15); P.pose('etagere-pieces', x + .40, y + 3.2, 0, 90); P.pose('etagere-pieces', x + 5.9, y + 7.6, 0); P.pose('moteur-electrique', x + 4.2, y + 4.6, 0, 35); P.pose('moteur-electrique', x + 7.6, y + 1.6, 0, -60); P.pose('grille-monte-charge', x + 10, y + 7.9, 0, 0, (1.2, 1, 1)); P.pose('boitier-appel', x + 8.35, y + 7.72, 1.35); P.pose('monte-charge-cabine', x + 10, y + 9.2, .05, 0, (1.25, 1.1, 1)); P.pose('noeud-de-conduites', x + 11.96, y + 3, 0, -90); lampe(x + 10, y + 9, 2.2, 24, (.95, .9, .7))
    V += [dict(nom='Atelier du monte-charge', de=[x + 9.4, y + .8, 1.62], vers=[x + 3.0, y + 6.6, 1.1])]
    # --- le Changement d'Équipe : le bar de zinc, au pied de la cour
    P.zone = 'changement-d-equipe'; x, y = -48, 8; piece(x, y, 0, 3, 2, lambda a, i: 'brique-pleine' if a in (0, 90) else 'brique-arche-vitree', 'sol-carrele', 'plafond-de-logement', {(180, 1): 'brique-porche'}); P.pose('zinc-de-comptoir', x + 4.0, y + 6.3, .01); P.pose('zinc-de-comptoir', x + 6.45, y + 6.3, .01); P.pose('etagere-vaisselle', x + 4, y + 7.97, 1.2); P.pose('etagere-vaisselle', x + 6, y + 7.97, 1.2); P.pose('affiche-mille-chopes', x + 8.2, y + 7.95, 1.6)
    for a, b in ((3, 2.2), (6.6, 2.8), (9.8, 3.6)): P.pose('table-formica', x + a, y + b, .01, g.uniform(-12, 12)); [P.pose('chaise-formica', x + a + c, y + b + d, .01, r + g.uniform(-15, 15)) for c, d, r in ((-.35, .8, 0), (.35, .85, 0), (.1, -.8, 180))]; [P.pose(k_, x + a + g.uniform(-.4, .4), y + b + g.uniform(-.2, .2), .775) for k_ in ('chope-douzi-entamee', 'chope-douzi-vide')]; P.pose('suspension-emaillee', x + a, y + b, 3.25); lampe(x + a, y + b, 2.42, 40)
    lampe(x + 5.2, y + 6.2, 2.6, 40); P.pose('tonneau-en-perce', x + 10.6, y + 7.2, .01, 180) ; V += [dict(nom='Changement d’Équipe', de=[x + 10.9, y + 1.0, 1.62], vers=[x + 4.2, y + 6.0, 1.15])]
    return V
def monter(bras, graine=11):
    M = Masse(graine); P = Plan(); g = np.random.default_rng(77); P.zone = 'brasserie'
    S = json.load(open(bras)) if bras else dict(pieces=[], inst=[], lampes=[], feux=[])
    loin = {'eglise-bourg', 'maison-tuiles-blanche', 'maison-tuiles-bleue', 'fermette', 'maison-basse', 'grange', 'muret-moellons', 'haie', 'cloture-pre', 'poteau-electrique', 'balle-de-foin', 'chene', 'tilleul-rond', 'arbre-roux', 'buisson', 'sapin', 'peuplier'}
    def gene(x, y):
        a, b = math.floor(x / 4) - I0, math.floor(y / 4) - J0; return any(0 <= u < NI and 0 <= v < NJ and M.b[u, v] >= 0 for u in range(a - 1, a + 2) for v in range(b - 1, b + 2)) or (-157 < x < 160 and -93 < y < 24)
    for i in S['inst']:
        n = S['pieces'][i[0]]
        if n == 'reste' or (n in loin and gene(i[4], i[8])): continue
        P.zone = 'campagne' if n in loin else 'brasserie'; P.mat(n, i[1:13], i[13] if len(i) > 13 else None)
    P.L = list(S['lampes']); P.F = list(S['feux']); P.zone = 'ville'; batir(P, M); P.zone = 'sols'; sols(P, M, g); quais(P, M, g); V = interieurs(P, M, g); faubourg(P, M, g)
    def perce(i, z):      # la Traversée passe d'un bloc à l'autre : ce que la ville y avait posé s'en va
        n = list(P.N)[i[0]]; w = [(i[1] * a + i[4], i[5] * a + i[8]) for a in (-1.9, -1, 0, 1, 1.9)] if n.startswith(('crepi', 'brique', 'facade', 'enduit')) else [(i[4], i[8])]
        return z == 'ville' and any(-43.7 < a < -12.3 and -18.9 < b < -17.1 for a, b in w) and 6.9 <= i[12] < 10.2
    G = [k for k, (i, z) in enumerate(zip(P.I, P.zones)) if not perce(i, z)]; P.I = [P.I[k] for k in G]; P.zones = [P.zones[k] for k in G]; return M, P, V
if __name__ == '__main__':
    bras, sortie = sys.argv[1:3]; M, P, V = monter(bras); json.dump(dict(pieces=[str(n) for n in P.N], variantes={}, inst=P.I, lampes=P.L, feux=P.F, zones=P.zones, vues=V), open(sortie, 'w'), default=float); import collections; c = collections.Counter(i[0] for i in P.I); nm = list(P.N); print(len(P.I), 'posées', len(P.N), 'pièces', len(P.L), 'lampes', dict(collections.Counter(P.zones))); print(', '.join(f'{nm[a]} {b}' for a, b in c.most_common(70)))

