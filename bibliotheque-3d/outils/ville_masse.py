"""Couennefort entière : la masse. Une grille de cases de 4 m ; chaque case a une hauteur en niveaux de 3,5 m, un bâtiment, un style et un quartier.
La brasserie déjà modélisée (couennefort_plan.py) garde sa place au milieu, ouverte à l'est : ses cases sont réservées.
python ville_masse.py      écrit la carte des hauteurs à l'écran"""
import numpy as np
I0, I1, J0, J1 = -36, 9, -20, 39      # cases : x = 4 i, y = 4 j
NI, NJ = I1 - I0, J1 - J0; N3 = 3.5
RESERVE = (-6, 9, 1, 22)      # la brasserie : i0, i1, j0, j1
def k(i, j): return i - I0, j - J0
class Masse:
    def __init__(s, graine=11):
        s.g = np.random.default_rng(graine); s.h = np.zeros((NI, NJ), int); s.b = np.full((NI, NJ), -1); s.st = []; s.toit = []; s.puits = {}; s.q = np.full((NI, NJ), '', object)
        s.lots(); s.creuser(); s.h[s.b < 0] = 0
    def pave(s, i0, i1, j0, j1, h, st, toit='plat'):
        n = len(s.st); s.st.append(st); s.toit.append(toit); a, b = k(i0, j0); c, d = k(i1, j1); a, b = max(a, 0), max(b, 0); s.h[a:c, b:d] = h; s.b[a:c, b:d] = n; return n
    def lots(s):
        """Le bloc : des bâtiments collés, de tailles inégales, jamais deux voisins de la même hauteur."""
        g = s.g
        def couper(i0, i1, j0, j1):
            w, d = i1 - i0, j1 - j0
            if w <= 6 and d <= 6 and (g.random() < .75 or max(w, d) <= 4): poser(i0, i1, j0, j1); return
            if w >= d: c = i0 + int(np.clip(round(w * g.uniform(.35, .65)), 2, w - 2)); couper(i0, c, j0, j1); couper(c, i1, j0, j1)
            else: c = j0 + int(np.clip(round(d * g.uniform(.35, .65)), 2, d - 2)); couper(i0, i1, j0, c); couper(i0, i1, c, j1)
        def poser(i0, i1, j0, j1):
            x, y = (i0 + i1) / 2, (j0 + j1) / 2; bord = min(x - I0, I1 - x, y - J0, J1 - y); u = .5 + .5 * np.sin(x * .21 + 1.3) * np.cos(y * .17 - .6)
            h = 8.6 + 3.4 * u + g.normal(0, 1.7) + min(bord, 6) * .16; h = int(np.clip(round(h), 5, 15)); st = g.choice(['crepi', 'beton', 'mixte', 'brique'], p=[.46, .22, .20, .12]); t = g.choice(['plat', 'houblon', 'tuiles', 'tole', 'zinc'], p=[.52, .17, .12, .11, .08])
            if min(i1 - i0, j1 - j0) < 3 and t == 'houblon': t = 'plat'
            s.pave(i0, i1, j0, j1, h, st, t)
            if g.random() < .45 and min(i1 - i0, j1 - j0) >= 4: a = i0 + int(g.integers(0, 2)); b = j0 + int(g.integers(0, 2)); s.pave(a, a + 2, b, b + 2, min(h + int(g.integers(1, 4)), 16), g.choice(['crepi', 'beton', 'mixte']), g.choice(['plat', 'zinc', 'tole']))      # une surélévation
        # quatre ailes autour de la brasserie
        couper(-36, -6, 6, 22); couper(-36, 9, -20, 6); couper(-36, 4, 22, 39)
    def vide(s, i0, i1, j0, j1, nom, h=0):
        a, b = k(i0, j0); c, d = k(i1, j1); a, b = max(a, 0), max(b, 0); s.h[a:c, b:d] = h; s.b[a:c, b:d] = -1 if h == 0 else s.pave(i0, i1, j0, j1, h, 'brique'); s.q[a:c, b:d] = nom; s.puits[nom] = (i0, i1, j0, j1, h)
    def creuser(s):
        a, b = k(RESERVE[0], RESERVE[2]); c, d = k(RESERVE[1], RESERVE[3]); s.h[a:c, b:d] = 0; s.b[a:c, b:d] = -2; s.q[a:c, b:d] = 'brasserie'      # jusqu'au pied du point de vue validé
        V = s.vide
        V(-16, -12, -6, 2, 'ficelles')              # la Cour des Ficelles
        V(-28, -25, 8, 17, 'puits-technique')       # le puits étroit, très profond
        V(-14, -11, 9, 13, 'puits-monte-charge')
        V(-22, -19, 27, 33, 'puits-nord'); V(-10, -6, 28, 31, 'puits-nord-2')
        V(-31, -28, -12, -8, 'puits-sud'); V(-3, 1, -13, -8, 'puits-sud-2')
        V(-22, -18, 8, 12, 'puits-central', 2); V(-31, -28, 25, 29, 'puits-ouest', 1)
        # les fentes : des passages à ciel ouvert, larges d'une case, qui relient les cours aux quais
        V(-15, -14, -20, -6, 'passage-sud'); V(-12, 9, -2, -1, 'passage-est'); V(-36, -28, 12, 13, 'passage-ouest'); V(-21, -20, 33, 39, 'passage-nord')
        # le contour n'est pas un rectangle : angles rabattus, cours de livraison
        V(-36, -33, -20, -15, 'dehors'); V(-36, -34, 30, 39, 'dehors'); V(-34, -31, 36, 39, 'dehors'); V(5, 9, -20, -17, 'dehors'); V(0, 4, 36, 39, 'dehors'); V(-26, -21, -20, -18, 'dehors'); V(-36, -35, -4, 4, 'dehors'); V(-8, -4, -20, -18, 'dehors'); V(-36, -34, 20, 24, 'dehors'); V(-16, -13, 37, 39, 'dehors'); V(-18, -14, -20, -19, 'dehors'); V(-36, -35, -15, -11, 'dehors')
        # en bordure, des corps plus bas : ateliers, remises, terrasses habitées
        for i0, i1, j0, j1, h, st, t in ((-36, -33, 14, 19, 6, 'brique', 'tole'), (-33, -29, -20, -17, 7, 'crepi', 'tuiles'), (3, 9, -8, -3, 6, 'brique', 'tole'), (5, 9, 1, 6, 7, 'mixte', 'plat'), (-8, -3, -20, -17, 5, 'brique', 'plat'), (-18, -12, 36, 39, 6, 'mixte', 'tuiles'), (-2, 4, 31, 36, 8, 'crepi', 'houblon')): s.pave(i0, i1, j0, j1, h, st, t)
        # de grands toits à houblon, comme des champs
        for i0, i1, j0, j1, h in ((-25, -18, -14, -7, 12), (-18, -11, 15, 21, 12), (-34, -29, -3, 5, 11), (-11, -5, 34, 39, 10), (-9, 1, -7, -3, 11)): s.pave(i0, i1, j0, j1, h, 'mixte', 'houblon')
        s.pave(-4, 5, -1, 1, 7, 'beton')      # sous le point de vue validé (0, 0, 28) : rien ne doit monter devant
        V(-26, -25, -14, -7, 'fente'); V(-11, -10, 16, 21, 'fente-2', 3); V(-10, -9, -7, -3, 'fente-3', 2); s.h[a:c, b:d] = 0; s.b[a:c, b:d] = -2
if __name__ == '__main__':
    M = Masse(); print('cases bâties', (M.b >= 0).sum(), 'bâtiments', len(M.st), 'hauteur moyenne', M.h[M.b >= 0].mean().round(1)); H = np.pad(M.h, 1); f = sum(np.maximum(H[1:-1, 1:-1] - np.roll(np.roll(H, a, 0), b, 1)[1:-1, 1:-1], 0).sum() for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); print('modules de façade', f)
    for j in range(NJ - 1, -1, -1): print('%4d' % (j + J0), ''.join('%3s' % ('.' if M.b[i, j] == -1 else '#' if M.b[i, j] == -2 else M.h[i, j]) for i in range(NI)))
