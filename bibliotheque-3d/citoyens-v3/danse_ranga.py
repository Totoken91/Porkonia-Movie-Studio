"""La chorégraphie des Ranga Boyz sur « Sous la neige de Douzi City » : 32 temps, le premier refrain du morceau. Reprise de rb_dancer (moteur-3d), réécrite pour des corps à bras et jambes.
pas(b) prépare les appuis ; danser(i, b) rend la pose du danseur i au temps b. Un pied posé ne glisse jamais : il reste où il est jusqu'au pas suivant.
Les phrases : 1 en V, le balancier, la main tendue, on frappe en sautant ; 2 en ligne, la neige qui tombe des mains, en canon ; 3 sur deux rangs, le miroir et le tour sauté ; 4 le Ranga Style, le lasso, la pose."""
import math, numpy as np
from ranga_mesures import MOULE
P, PH, DEBUT = .6602, .191, 96      # un temps en secondes, le temps 0 du morceau, le temps où commence le refrain
QUI = ['kevin_scene', 'ranga_canard', 'ranga_violet', 'ranga_rose', 'ranga_bleu', 'ranga_rouge', 'ranga_nacre']      # 0 Kevin, puis ses voisins vers les ailes : impairs à droite du groupe, à gauche de l'image
V_ = [(0, -.35), (-.72, .10), (.72, .10), (-1.40, .55), (1.40, .55), (-2.05, 1.0), (2.05, 1.0)]
FORME = [V_, [(0, .15), (-.78, .15), (.78, .15), (-1.54, .20), (1.54, .20), (-2.28, .28), (2.28, .28)], [(0, -.30), (-1.12, -.15), (1.12, -.15), (-.55, .85), (.55, .85), (-2.05, .70), (2.05, .70)], [(0, -.45), (-.70, .02), (.70, .02), (-1.34, .46), (1.34, .46), (-1.94, .90), (1.94, .90)]]
VOYAGE = [(5.0, 8.4, 0, 1), (13.0, 16.4, 1, 2), (23.4, 26.0, 2, 3)]      # du temps, au temps, de quelle formation à laquelle
SAUTS = [(6.72, 7.42, .15, 0), (21.9, 22.95, .24, 360)]      # du temps, au temps, hauteur, tour
def doux(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def fen(b, a, e, m=.40): return doux(a - m, a + m, b) * (1 - doux(e - m, e + m, b))
def frappe(x): return x / (.42 + .58 * abs(x))      # un sinus qui arrive plus vite et reste un peu
def cote(i): return -1 if i % 2 else 1      # -1 : la moitié à gauche de l'image
def racine(i, b):
    """Où est le danseur, et son orientation en degrés."""
    x, y = FORME[0][i]
    for a, e, f, g in VOYAGE: k = doux(a, e, b); x += (FORME[g][i][0] - FORME[f][i][0]) * k; y += (FORME[g][i][1] - FORME[f][i][1]) * k
    x += .085 * math.sin(math.pi * (b - .5) / 2) * fen(b, -4, 5) - .05 * math.sin(math.pi * (b - .5)) * fen(b, 16, 21.5)      # le pas de côté
    tour = sum(t * doux(a + .05, e - .05, b) for a, e, h, t in SAUTS) * (cote(i) if i else 1); return x, y, tour + (-7 * x * (1 - fen(b, 8.4, 13)))
def en_l_air(b):
    for a, e, h, t in SAUTS:
        if a < b < e: u = (b - a) / (e - a); return 4 * h * u * (1 - u)
    return 0
def maison(i, k, b):
    """Où ce pied devrait être posé au temps b : (x, y, angle) dans la scène."""
    x, y, la = racine(i, b); c, s = math.cos(math.radians(la)), math.sin(math.radians(la)); fin = doux(27.6, 28.4, b); ec = MOULE['pied'] + .020 + .055 * fen(b, 23.6, 27.6) + (.07 if i else .05) * fin; av = 0
    m = cote(i) if i else -1
    if fin and i: av = (-.13 if k == m else .12) * fin      # la fente de la pose finale
    px, py = k * ec, av; return x + px * c - py * s, y + px * s + py * c, la + k * (9 + 6 * fin)
APPUIS = {}
def pas():
    """Les pas : un par temps, deux pendant les voyages et le Ranga Style. Le pied droit sur les temps pairs."""
    def pris(b): return any(a - .30 < b < e + .02 for a, e, _, _ in SAUTS)
    T = []; b, n = -4., 0
    while b < 28.6:
        vite = any(a <= b < e for a, e, _, _ in VOYAGE) or 23.4 <= b < 27.6; T.append((b, n % 2, .5 if vite else 1.)); b += .5 if vite else 1.; n += 1
    for i in range(7):
        for j, k in ((0, -1), (1, 1)):
            L = [(-9., -8.9, maison(i, k, -4), 0)]
            for b, q, d in T:
                if q != j: continue
                e = b; a = b - .46 * d if d == 1 else b - .44
                if pris(a) or pris(e): continue
                L.append((a, e, maison(i, k, min(b + .55 * d, 28.6)), .050 if d == 1 else .062))
            for a, e, h, t in SAUTS: L.append((a, e, maison(i, k, e + .1), None))
            L.sort(key=lambda q: q[0]); APPUIS[i, k] = L
def pied(i, k, b):
    """(x, y, hauteur, angle, avance du pas) du pied k."""
    L = APPUIS[i, k]; n = max(j for j, q in enumerate(L) if q[0] <= b); a, e, c, h = L[n]; o = L[n - 1][2] if n else c
    if b >= e: return (*c[:2], 0, c[2], 1)
    if h is None: x, y, la = maison(i, k, b); w = doux(a, a + .2, b) * (1 - doux(e - .2, e, b)); u = doux(a, e, b); la0 = o[2] + (c[2] - o[2]) * u; return (o[0] + (c[0] - o[0]) * u) * (1 - w) + x * w, (o[1] + (c[1] - o[1]) * u) * (1 - w) + y * w, en_l_air(b), la0 * (1 - w) + la * w, (b - a) / (e - a)
    u = (b - a) / (e - a); g = doux(0, 1, u); return o[0] + (c[0] - o[0]) * g, o[1] + (c[1] - o[1]) * g, h * math.sin(math.pi * u) ** 1.2, o[2] + (c[2] - o[2]) * g, u
def main_(p, vers, dos, coude): return np.array([p, vers, dos, coude], float)
def m_(k, x, y, z, vx, vy, vz, dx, dy, dz, cx=.9, cy=.45, cz=-.5): return main_((k * x, y, z), (k * vx, vy, vz), (k * dx, dy, dz), (k * cx, cy, cz))
HANCHE = lambda k: m_(k, .195, -.13, .765, -.75, -.45, -.35, .45, -.80, .3, 1, .55, .1)
HAUT = lambda k: m_(k, .400, -.13, 1.330, .40, -.12, .90, .72, .60, -.15, 1, .1, -.6)
JOUE = lambda k: m_(k, .279, -.175, 1.260, .10, -.12, 1, .75, .65, 0, 1, .1, -.75)
CLAP = lambda k: m_(k, .040, -.335, 1.000, 0, -.45, .89, 1, 0, 0, 1, .2, -.5)
GENOU = lambda k: m_(k, .250, -.24, .690, .05, -.45, -.9, .7, -.5, .3, 1, .5, 0)
def bras(i, b):
    """Les deux mains, dans le repère du buste."""
    w = math.pi * (b - .5 * ((i + 1) // 2) * fen(b, 8.6, 14.6)); s = frappe(math.sin(w + .35)); mg = cote(i); R = {}
    W = [fen(b, -9, 4), fen(b, 4, 6), fen(b, 6, 8), fen(b, 8, 16), fen(b, 16, 22), fen(b, 22, 24), fen(b, 24, 26), fen(b, 26, 28), fen(b, 28, 99)]
    for k in (-1, 1):
        H = []
        H.append(m_(k, .215 + .105 * s * k, -.270, .845 + .085 * s * k, -.15 + .3 * s * k, -1, .25, .6, 0, .8))      # le balancier
        tend = doux(3.9, 4.45, b) * (1 - doux(4.75, 5.35, b)); a = 1 if k == mg else 0      # « viens danser » : la main se tend, puis ramène au cœur
        H.append(m_(k, .10 + .10 * tend, -.250 - .150 * tend, .985 + .05 * tend, -.55 * (1 - tend) + .1, -1, .2 + .1 * tend, .2, .2 * (1 - tend) + .5 * tend, -1 * tend + .7 * (1 - tend)) if a else HANCHE(k)); H.append(CLAP(k))
        u = .5 - .5 * math.cos(w * .5); fl = .030 * math.sin(4 * w + k); H.append(GENOU(k) * (1 - u) + m_(k, .385, -.17, 1.320 + fl, .25, -.45, .75 + 3 * fl, .55, .5, .5, 1, .1, -.6) * u + np.array([(k * .16 * math.sin(math.pi * u), -.02, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)]))      # la neige tombe des mains
        r = .5 + .5 * mg * k * frappe(math.sin(w - .4)); H.append(HANCHE(k) * (1 - r) + HAUT(k) * r + np.array([(k * .13 * math.sin(math.pi * r), 0, 0), (k * .2, 0, 0), (0, 0, 0), (0, 0, 0)]) * (0 < r < 1))
        H.append(m_(k, .05, -.300, .900 + .035 * k, -.75, -.6, .1, .3, -.55, .8))      # bras fermés pour le tour
        g = math.sin(2 * w); H.append(m_(k, .035, -.340, .850 + .032 * k + .035 * g, -.70, -.70, -.1, .25, -.35, .9, 1, .35, -.1))      # Ranga Style : les rênes, poignets croisés
        H.append(m_(k, .350 + .055 * math.cos(4 * w), -.10 + .055 * math.sin(4 * w), 1.335, .15, -.1, 1, .7, .6, 0, 1, .1, -.5) if k == -1 else m_(k, .10, -.330, .860 + .03 * g, -.6, -.75, 0, .3, -.3, .9))      # le lasso
        H.append(JOUE(k) if k == (mg if i else -1) else HANCHE(k)); R[k] = sum(x * q for x, q in zip(W, H)) / sum(W)
    return R
def danser(i, b):
    x, y, la = racine(i, b); w = math.pi * (b - .5 * ((i + 1) // 2) * fen(b, 8.6, 14.6)); wb = math.pi * b; fin = doux(27.8, 28.7, b); calme = 1 - .82 * fin; s = -frappe(math.cos(wb - .55)); c2 = math.cos(2 * wb); mg = cote(i) if i else -1; z = en_l_air(b)
    vague = fen(b, 8.4, 15.6); u = .5 - .5 * math.cos(w * .5); gal = fen(b, 24, 27.8); amorti = sum(.055 * math.exp(-((b - e - .16) / .20) ** 2) + .055 * math.exp(-((b - a + .14) / .16) ** 2) for a, e, _, _ in SAUTS)
    dz = -.050 - .020 * c2 * calme - .085 * (1 - u) * vague - amorti - .025 * gal - (.055 if i else .015) * fin; R = bras(i, b); r = math.radians(-la); c_, s_ = math.cos(r), math.sin(r); p = dict(ou=(x, y, 0), lacet=la)
    for n, k in (('R', -1), ('L', 1)):
        q = R[k]; p['main.' + n] = dict(p=q[0], vers=q[1], dos=q[2], coude=q[3], sur='buste'); X, Y, h, an, uu = pied(i, k, b); dx, dy = X - x, Y - y; p['pied.' + n] = dict(p=(dx * c_ - dy * s_, dx * s_ + dy * c_, .105 + h), rx=min(h * 230, 20), rz=an - la, genou=(k * (.20 + .25 * gal + .2 * fin), -1, 0))
    hx = .5 * (p['pied.R']['p'][0] + p['pied.L']['p'][0]); hy = .5 * (p['pied.R']['p'][1] + p['pied.L']['p'][1])      # le bassin reste au-dessus des pieds
    p.update(bassin=(3 + 9 * (1 - u) * vague, 5.5 * s * calme - 5 * mg * fin * -1 * .8, 7 * math.sin(wb - .5) * calme), bassin_d=(.036 * s * calme + .5 * hx - .02 * mg * fin, .5 * hy + .030 * (1 - u) * vague + .01, dz + z),
        buste=(1 + 11 * (1 - u) * vague - 5 * u * vague + 5 * gal, -7.5 * frappe(-math.cos(wb - .95)) * calme + 6 * mg * fin, 8 * math.sin(wb - .9) * calme + 5 * mg * fin),
        tete=(1 + 4 * math.cos(2 * wb - .9) * calme - 7 * u * vague + 3 * (1 - u) * vague - 3 * fin - 4 * gal, 5 * frappe(-math.cos(wb - 1.5)) * calme - 8 * mg * fin, -.30 * la * (1 - fin) * (abs(la) < 40) - 6 * math.sin(wb - 1.1) * calme + 8 * mg * fin))
    cl = min([1] + [min(abs(b - q) / .16, 1) for q in ((2.6 + .23 * i) % 5 + 5 * j for j in range(-1, 7))]); clin = 1 - fen(b, 29.6, 30.5, .14)      # Kevin finit sur un clin d'œil
    p.update(ouvre=(.90 * cl, .90 * cl * (clin if i == 0 else 1)), regard=(-.12 * la if abs(la) < 40 else 0, 2 + 5 * u * vague), sourcils=(.004 + .004 * math.cos(2 * wb), -5)); return p
pas()
