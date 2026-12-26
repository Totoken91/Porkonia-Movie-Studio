"""Le jeu de la petite scène « Le discours » : le notable déclame, les neutres vivent leur vie, puis tout le monde suit les bières.
T est l'heure de la scène en secondes, la même pour tous et dans tous les plans."""
import math
import joue, joue3, joue5
from joue import S, C, lis, mix, bosse, clin
DUREE = 14.2; ALLER, RETOUR = 5.2, 11.0      # quand le serveur entre, par la droite puis par la gauche
def x_serveur(T): return 3.1 - 2.75 * (T - ALLER) if T < 9 else -3.5 + 2.9 * (T - RETOUR)
Y = .0      # l'allée où l'on court
def cap(ou, x, y): return math.degrees(math.atan2(x - ou[0], ou[1] - y))      # 0 : vers la caméra ; > 0 : vers la droite de l'image
def tourne(p, a, k=1., haut=0):
    """Regarder dans la direction a : les yeux partent, la tête suit, le buste finit."""
    r = max(-84, min(84, (a - p['lacet'] + 180) % 360 - 180)) * k; b, q = p['buste'], p['tete']
    return dict(p, buste=(b[0], b[1], b[2] + .22 * r), tete=(q[0] * (1 - .5 * k) - haut * k, q[1] * (1 - .5 * k), q[2] * (1 - k) + .62 * r), regard=(p['regard'][0] * (1 - k) + .28 * r, p['regard'][1] * (1 - k) + .4 * haut * k))
def biere(ou, T, retard):
    """L'attention portée aux bières (0 à 1) et leur direction."""
    t = T - retard; k = lis(5.45, 5.85, t) * (1 - lis(13.75, 14.6, t)); g, d = (-1.6, 3.0) if ou[1] < 0 and ou[0] < 0 else (-3.2, 1.35) if ou[1] < 0 else (-3.2, 3.0)      # ceux du premier plan regardent par-dessus l'épaule, sans se dévisser la tête
    a, b = (cap(ou, max(g, min(d, x)), Y) for x in (x_serveur(min(t, 8.9)), x_serveur(max(t, 9.))))
    return a + (b - a) * lis(10.9, 11.3, t), k
GENS = {      # place, direction, retard à la bière, vers qui l'on se tourne pendant le discours (x, y) et quand
 'voisin': ((-2.30, .86), 48, .02, [(0, 9, -1.40, .95)]), 'barbu': ((-1.42, 1.00), -38, .10, [(0, 9, -2.30, .86)]),
 'institutrice': ((-.76, .76), 10, .05, [(.6, 3.2, -.75, -.60), (4.2, 9, .35, -.75)]), 'mamie': ((-.16, .72), 6, .30, [(2.6, 9, .35, -.75)]),
 'retraite': ((-2.02, -.60), 58, .14, [(0, 2.0, .35, -.75), (2.6, 9, -.9, .7)]), 'cliente': ((1.10, .86), 36, .04, [(0, 9, 1.80, .94)]), 'gardienne': ((1.80, .94), -42, .12, [(0, 9, 1.10, .86)]),
 'papa': ((3.00, 1.04), -24, .08, [(.3, 9, 2.42, .74)]), 'ecoliere': ((2.42, .74), -8, .0, [(1.2, 3.4, 3.00, 1.04)]), 'employe': ((-3.05, 1.30), 26, .16, [(0, 3, .4, .2)]),
 'etudiante': ((2.02, -.58), -52, .18, [(.2, 1.7, 1.2, .8), (3.0, 9, 1.4, -2.2)])}
def main_qui_parle(p, k, t, cote='R'):
    """Une main se lève et ponctue."""
    if k <= 0: return p
    s = -1 if cote == 'R' else 1; q = p['main.' + cote]; b = .5 + .5 * S(t / .62); v = dict(p=(s * .300, -.235 - .02 * b, .700 + .035 * b), vers=(s * .12, -.75 + .25 * b, .8), dos=(s * .35, .9, .5), coude=(s, .4, -.5))
    return dict(p, **{'main.' + cote: dict(q, **{c: mix(q[c], v[c], k) for c in v})}, tete=(p['tete'][0] + 3.5 * k * S(t / .62 + .2), p['tete'][1], p['tete'][2]))
PARLE = {'voisin': ('R', [(.3, 2.0), (3.6, 5.2)]), 'barbu': ('L', [(2.2, 3.5)]), 'cliente': ('R', [(1.6, 3.2)]), 'gardienne': ('R', [(3.3, 5.2)])}
def neutre(n, T):
    (x, y), lac, ret, vers = GENS[n]; i = list(GENS).index(n); p = getattr(joue5, n)(T + .37 * i, ou=(x, y, 0), lacet=lac)
    if n in PARLE:
        c, L = PARLE[n]; p = main_qui_parle(p, max(bosse(a, a + .3, b - .3, b, T) for a, b in L), T, c)
    a, w = 0, 0
    for t0, t1, u, v in vers:
        k = lis(t0 - .25, t0 + .25, T) * (1 - lis(t1 - .25, t1 + .25, T)); a, w = (cap((x, y), u, v), k) if k > w else (a, w)
    b, k = biere((x, y), T, ret); p = tourne(p, a, w * (1 - k), -5 if n in ('papa', 'institutrice') else 0); p = tourne(p, b, k, 5)
    o = p['ouvre']
    if n == 'mamie': d = 1 - lis(.2, 1.6, T) + lis(5.5, 5.7, T); o = tuple(q * (.12 + .88 * min(d, 1)) for q in o); p = dict(p, tete=(p['tete'][0] + 11 * (1 - min(d, 1)), *p['tete'][1:]))      # elle pique du nez
    e = lis(5.5, 5.8, T); o = tuple(q + (1.08 - q) * .6 * e * (q > .5) for q in o); c = clin(T, (8.6 + ret * .5, 10.2 + ret), .12)      # les yeux s'arrondissent, puis tous clignent presque ensemble
    return dict(p, ouvre=tuple(q * c for q in o), sourcils=(.003 + .009 * e, -2 - 5 * e))
def marche(T, ou, lacet, cadence=1.15, pas=.17, regard=(0, 0)):
    p = T * cadence; f = {}
    for n, k, d in (('R', -1, 0), ('L', 1, .5)):
        x = (p + d) % 1; f['pied.' + n] = dict(p=(k * .10, -pas * C(x), .105 + (.085 * -S(x) if x > .5 else 0)), rx=(-14 * C(x) if x < .5 else 26 * -S(x)), rz=k * 6)
        g = -C(x); f['main.' + n] = dict(p=(k * .300, -.05 + .15 * g, .485 + .04 * abs(g)), vers=(k * .15, -.30 + .4 * g, -1), dos=(k, -.1, .2), coude=(k * .5, 1, -.1), sur='buste')
    return dict(ou=ou, lacet=lacet, bassin=(3, -3 * S(p), 5 * C(p)), bassin_d=(.010 * S(p), 0, .012 * C(2 * p) - .020), buste=(2, 3 * S(p), -8 * C(p)), tete=(-2 + 2 * S(2 * p), 2 * S(p), 3 * C(p)), ouvre=(.86 * clin(T, (2.4,)), .97 * clin(T, (2.4,))), regard=regard, sourcils=(.003, -2), **f)
def passant(T):
    """Il traverse pendant le discours, jette un œil, et s'en va."""
    x = -3.2 + 1.35 * T; return tourne(marche(T, (x, .0, 0), 90, 1.35 / .72, .20), cap((x, .0), .35, -.75), .62 * bosse(1.7, 2.1, 2.7, 3.1, T))
def serveur(T): v = T > 9; return joue.serveur_objets(T, ou=(x_serveur(T), Y, 0), lacet=90 if v else -90, regard=(38, 2) if not v else (-30, 0))
N0 = (.35, -.75, 0)
def notable(T):
    """Il déclame, monte d'un cran, puis s'aperçoit que personne n'écoute."""
    fin = lis(8.7, 9.0, T); f = .6 + .8 * lis(4.4, 5.0, T); t = T if T < 8.7 else 8.7 + .25 * (T - 8.7); p = joue3.notable(t, ou=N0, lacet=-6, regard=(2, 0)); v = (1 - fin) * f; b = S(T / .55); c = S(T / 1.1)
    p = dict(p, buste=(p['buste'][0] - 2.5 * v * c, p['buste'][1], p['buste'][2] + 5 * v * S(T / 2.2)), tete=(p['tete'][0] + 4 * v * b - 5 * lis(4.6, 5, T) * (1 - fin), p['tete'][1] + 3 * v * c, p['tete'][2] + 9 * v * S(T / 2.2 + .1)), sourcils={'R': (.006 * v * (1 + b), 3), 'L': (.012 + .006 * v * b, -12)})
    u, w = S(T / 1.24), S(T / 2.9 + .1); m = p['main.R']; p['main.R'] = dict(m, p=(m['p'][0] - .07 * v * w, m['p'][1] - .06 * v * (1 - u), m['p'][2] + .10 * v * u - .02 * v), vers=(m['vers'][0] - .35 * v * w, m['vers'][1] - .30 * v * (1 - u), m['vers'][2]))      # la main lance chaque phrase
    p['bassin_d'] = (p['bassin_d'][0] + .035 * v * w, p['bassin_d'][1], p['bassin_d'][2] + .012 * v * u); p['bassin'] = (p['bassin'][0], p['bassin'][1] + 3 * v * w, p['bassin'][2] - 5 * v * w)
    m = p['main.R']; bas = lis(10.35, 10.95, T); g = dict(p=mix(m['p'], (-.430, -.10, .600), bas), vers=mix(m['vers'], (-.16, -.22, -1), bas), dos=mix(m['dos'], (-1, .15, .15), bas), coude=mix(m['coude'], (-.8, 1, -.1), bas)); p['main.R'] = dict(m, **{k: tuple(q) for k, q in g.items()})
    if .02 < bas < .98: d = p['main.R']; d['p'] = (d['p'][0] - .10 * math.sin(math.pi * bas), d['p'][1] - .16 * math.sin(math.pi * bas), d['p'][2]); d['vers'] = (d['vers'][0] - .3, d['vers'][1] - math.sin(math.pi * bas), d['vers'][2]); d['dos'] = (d['dos'][0] - .3, d['dos'][1], d['dos'][2] + .5 * math.sin(math.pi * bas))
    yeux = lis(9.0, 9.12, T) * (1 - lis(10.1, 10.25, T)); p['regard'] = (p['regard'][0] - 30 * yeux, 0); p = tourne(p, -100, .95 * lis(9.35, 9.7, T) * (1 - lis(10.1, 10.45, T)))      # un œil, puis toute la tête vers la salle
    a = cap(N0, max(-3.2, min(3.1, x_serveur(max(T - .15, 9.)))), Y); a = max(-90, a) if a < 0 else min(90, a); p = tourne(p, a, .95 * lis(11.35, 11.7, T), 4); o = .86 + .2 * lis(9.0, 9.2, T) * (1 - lis(10.3, 10.6, T)); c = clin(T, (1.5, 3.8, 10.6, 10.95), .14)
    return dict(p, ouvre=(o * .88 * c, min(1.05, o * 1.15) * c))
def ecolier(T):
    """Le seul qui écoute. À la fin, il nous regarde."""
    ou = (-.72, -.62, 0); p = joue5.ecolier(T, ou=ou, lacet=46); p = tourne(p, cap(ou, *N0[:2]), 1 - lis(12.35, 12.75, T), 13); p = tourne(p, cap(ou, .05, -4.2), lis(12.35, 12.75, T), 1)
    k = lis(12.5, 12.8, T); c = clin(T, (2.3, 5.1, 8.3, 9.9, 13.3, 13.62), .12); return dict(p, ouvre=(.95 * c, 1.03 * c), regard=mix(p['regard'], (-6, 0), k))
ACTEURS = dict({n: (lambda T, n=n: neutre(n, T)) for n in GENS}, passant=passant, serveur_objets=serveur, notable=notable, ecolier=ecolier)
def e(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
PLANS = [      # heure de début, durée, acteurs absents, caméra (position, visée, focale) selon le temps écoulé dans le plan
 (0, 4.6, ('serveur_objets',), lambda t: (e((.05, -4.35, 1.42), (.08, -4.10, 1.40), t / 4.6), (.08, 0, .98), 29.5)),
 (4.6, 1.68, ('passant', 'ecolier', 'retraite', 'etudiante'), lambda t: (e((.16, -2.62, 1.34), (.18, -2.50, 1.34), t / 1.7), (.40, -.60, 1.18), 35)),
 (6.16, 2.24, ('passant', 'ecolier', 'notable', 'retraite', 'etudiante'), lambda t: ((-1.18, -2.15, 1.16), (-1.24, .9, 1.02), 29)),
 (8.4, 5.8, ('passant',), lambda t: (e((.0, -4.10, 1.38), (-.05, -3.85, 1.32), lis(0, 5.8, t)), (.0, 0, .98), 30.5))]
