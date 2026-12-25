"""L'alphabet de Canal Pork 3000, dessine sur mesure (memes traits que le CANAL PORK de l'intro ; le O est un groin).
glyphe(c) -> (forme shapely, largeur), hauteur de capitale 1. masque(c, px) -> image 8 bits."""
import unicodedata, numpy as np, cv2
from shapely.geometry import LineString, Polygon, box, Point
from shapely.ops import unary_union as U
from shapely import affinity as A
S = .21; M = S / 2; T_, B_ = 1 - M, M
def P(*p): return Polygon(p)
def trait(pts, r=.20, ferme=False):
    """trait a bouts nets, coins arrondis de rayon r (sur l'axe)"""
    p = [np.array(q, float) for q in pts]; o = [] if ferme else [p[0]]; n = len(p)
    for i in (range(n) if ferme else range(1, n - 1)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]; u = (a - b) / np.linalg.norm(a - b); v = (c - b) / np.linalg.norm(c - b); th = np.arccos(np.clip(u @ v, -1, 1)); d = min(r / np.tan(th / 2), np.linalg.norm(a - b) * .5, np.linalg.norm(c - b) * .5); s, e = b + u * d, b + v * d
        for t in np.linspace(0, 1, 13): o.append((1 - t) ** 2 * s + 2 * t * (1 - t) * (b * .72 + (s + e) / 2 * .28) + t * t * e)
    if ferme: o.append(o[0]); return LineString(o).buffer(M, cap_style=2, join_style=1)
    o.append(p[-1]); return LineString(o).buffer(M, cap_style=2, join_style=1)
def rr(x0, y0, x1, y1, r): return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=14)
def barre(x0, x1, y): return box(x0, y - M, x1, y + M)
def _g(c):
    w = .94; R = w - M; mi = .5
    if c == 'O': return U([rr(0, 0, 1, 1, .30).difference(U([rr(.25, .29, .42, .71, .085), rr(.58, .29, .75, .71, .085)]))]), 1.0
    if c == '0': return trait([(M, B_), (M, T_), (R, T_), (R, B_)], .22, True), w
    if c == 'A': w = 1.0; return U([P((0, 0), (S * 1.15, 0), (.5 + S * .25, 1), (.5 - S * .35, 1)), P((w, 0), (w - S * 1.15, 0), (.5 - S * .25, 1), (.5 + S * .35, 1)), box(.29, .19, .71, .19 + S * .8)]), w
    if c == 'B': return U([trait([(M, T_), (.80 - M, T_), (.80 - M, .53), (M, .53)], .15), trait([(M, .50), (R - .02, .50), (R - .02, B_), (M, B_)], .17), box(0, 0, S, 1)]), w - .02
    if c == 'C': return trait([(w, T_), (M, T_), (M, B_), (w, B_)], .20).union(U([rr(w - S, .66, w, 1, .10).intersection(box(0, .66, w, 1)), rr(w - S, 0, w, .34, .10)])) if 0 else U([trait([(R, .68), (R, T_), (M, T_), (M, B_), (R, B_), (R, .32)], .20)]), w
    if c == 'D': return U([trait([(M, T_), (R, T_), (R, B_), (M, B_)], .22), box(0, 0, S, 1)]), w
    if c == 'E': return U([box(0, 0, S, 1), barre(0, .82, T_), barre(0, .74, mi), barre(0, .82, B_)]), .82
    if c == 'F': return U([box(0, 0, S, 1), barre(0, .80, T_), barre(0, .72, .47)]), .78
    if c == 'G': return trait([(R, .72), (R, T_), (M, T_), (M, B_), (R, B_), (R, .455), (.47, .455)], .18), w
    if c == 'H': return U([box(0, 0, S, 1), box(w - S, 0, w, 1), barre(0, w, mi)]), w
    if c == 'I': return box(0, 0, S, 1), S
    if c == 'J': return trait([(.72 - M, 1), (.72 - M, B_), (M, B_), (M, .34)], .20), .72
    if c == 'K': w = .92; return U([box(0, 0, S, 1), P((S + .03, .50), (w - S * 1.35, 1), (w, 1), (S + .26, .5), (w + .02, 0), (w + .02 - S * 1.35, 0))]), w
    if c == 'L': return trait([(M, 1), (M, B_), (.80, B_)], .10), .80
    if c == 'M': w = 1.10; return U([box(0, 0, S, 1), box(w - S, 0, w, 1), P((0, 1), (S * 1.25, 1), (w / 2, .46), (w - S * 1.25, 1), (w, 1), (w / 2 + S * .45, .16), (w / 2 - S * .45, .16))]), w
    if c == 'N': return U([box(0, 0, S, 1), box(w - S, 0, w, 1), P((0, 1), (S * 1.2, 1), (w, 0), (w - S * 1.2, 0))]), w
    if c == 'P': return U([trait([(M, T_), (.90 - M, T_), (.90 - M, .43), (M, .43)], .18), box(0, 0, S, 1)]), .90
    if c == 'Q': return U([trait([(M, B_), (M, T_), (R, T_), (R, B_)], .22, True), P((.50, .34), (.50 + S * 1.2, .34), (w + .06, -.06), (w + .06 - S * 1.3, -.06))]), w + .03
    if c == 'R': return U([trait([(M, T_), (.90 - M, T_), (.90 - M, .46), (M, .46)], .17), box(0, 0, S, 1), P((.36, .42), (.36 + S * 1.35, .42), (.94, 0), (.94 - S * 1.35, 0))]), .93
    if c == 'S': return trait([(R, .74), (R, T_), (M, T_), (M, mi), (R, mi), (R, B_), (M, B_), (M, .26)], .16), w
    if c == 'T': return U([barre(0, .88, T_), box(.44 - M, 0, .44 + M, 1)]), .88
    if c == 'U': return trait([(M, 1), (M, B_), (R, B_), (R, 1)], .22), w
    if c == 'V': w = 1.0; return U([P((0, 1), (S * 1.15, 1), (.5 + S * .25, 0), (.5 - S * .35, 0)), P((w, 1), (w - S * 1.15, 1), (.5 - S * .25, 0), (.5 + S * .35, 0))]), w
    if c == 'W': w = 1.36; h = lambda x: U([P((x, 1), (x + S * 1.1, 1), (x + .34 + S * .30, 0), (x + .34 - S * .42, 0)), P((x + .68, 1), (x + .68 - S * 1.1, 1), (x + .34 - S * .30, 0), (x + .34 + S * .42, 0))]); return U([h(0), h(.68 - .02)]), w - .02
    if c == 'X': return U([P((0, 1), (S * 1.35, 1), (w, 0), (w - S * 1.35, 0)), P((w, 1), (w - S * 1.35, 1), (0, 0), (S * 1.35, 0))]), w
    if c == 'Y': return U([P((0, 1), (S * 1.3, 1), (w / 2 + M, .40), (w / 2 - M, .40)), P((w, 1), (w - S * 1.3, 1), (w / 2 - M, .40), (w / 2 + M, .40)), box(w / 2 - M, 0, w / 2 + M, .46)]), w
    if c == 'Z': w = .88; return U([barre(0, w, T_), barre(0, w, B_), P((w, 1 - S), (w - S * 1.45, 1 - S), (0, S), (S * 1.45, S))]), w
    if c == '1': return U([box(.24, 0, .24 + S, 1), P((.24, 1), (0, .80), (0, .58), (.26, .76))]), .24 + S
    if c == '2': return trait([(M, .72), (M, T_), (R, T_), (R, mi), (M, mi), (M, B_), (w, B_)], .16), w
    if c == '3': return U([trait([(M, .74), (M, T_), (R, T_), (R, mi), (.28, mi)], .16), trait([(.28, mi), (R, mi), (R, B_), (M, B_), (M, .26)], .16)]), w
    if c == '4': return U([trait([(M, 1), (M, .36), (w + .02, .36)], .10), box(.62, 0, .62 + S, .72)]), w + .02
    if c == '5': return U([barre(0, .90, T_), box(0, .50, S, 1), trait([(M, .56), (R, .56), (R, B_), (M, B_), (M, .24)], .15), box(0, .56 - M, S, .8)]), w
    if c == '6': return U([trait([(M, B_), (M, .56), (R, .56), (R, B_)], .16, True), trait([(M, .3), (M, T_), (R, T_), (R, .76)], .18)]), w
    if c == '7': return U([trait([(M, .74), (M, T_), (R, T_)], .04) if 0 else barre(0, w, T_), P((w, 1 - S), (w - S * 1.3, 1 - S), (.22, 0), (.22 + S * 1.2, 0))]), w
    if c == '8': return U([trait([(M + .03, mi), (M + .03, T_), (R - .03, T_), (R - .03, mi)], .15, True), trait([(M, B_), (M, mi), (R, mi), (R, B_)], .15, True)]), w
    if c == '9': return A.rotate(_g('6')[0], 180, origin=(w / 2, .5)), w
    if c == '.': return box(0, 0, S, S), S
    if c == ',': return P((0, S), (S, S), (S, .02), (S * .35, -.18), (S * .02, -.18), (S * .32, 0), (0, 0)), S
    if c in "'’": return P((0, 1), (S, 1), (S * .82, .64), (S * .18, .64)), S
    if c in '-–': return barre(0, .46, .46), .46
    if c == '·': return box(0, .42, S * .8, .42 + S * .8), S * .8
    if c == ':': return U([box(0, .08, S, .08 + S), box(0, .60, S, .60 + S)]), S
    if c == '!': return U([box(0, 0, S, S * .95), P((0, 1), (S, 1), (S * .86, .32), (S * .14, .32))]), S
    if c == '?': return U([trait([(M, .72), (M, T_), (.84 - M, T_), (.84 - M, .52), (.42, .52), (.42, .29)], .15), box(.42 - M, 0, .42 + M, S * .92)]), .84
    if c == '/': return P((0, -.05), (S * 1.05, -.05), (.62, 1.05), (.62 - S * 1.05, 1.05)), .62
    if c == '+': return U([barre(0, .62, .48), box(.31 - M, .17, .31 + M, .79)]), .62
    if c == '%': return U([Point(.19, .81).buffer(.19).difference(Point(.19, .81).buffer(.06)), Point(.81, .19).buffer(.19).difference(Point(.81, .19).buffer(.06)), P((.12, 0), (.30, 0), (.88, 1), (.70, 1))]), 1.0
    if c == '&': return U([_g('8')[0], P((.50, .42), (.50 + S * 1.3, .42), (1.08, 0), (1.08 - S * 1.35, 0))]), 1.06
    if c in '«»': f = lambda x: P((x + .30, .82), (x + .30, .58), (x + .20, .46), (x + .30, .34), (x + .30, .10), (x, .46)); g = U([f(0), f(.34)]); return (g if c == '«' else A.scale(g, -1, 1, origin=(.32, .5))), .64
    if c in '()': g = trait([(.36, 1.04), (M, .86), (M, .14), (.36, -.04)], .25); return (g if c == '(' else A.scale(g, -1, 1, origin=(.18, .5))), .36
    return None
_AC = {'\u0301': lambda x: P((x - .02, 1.09), (x + .16, 1.32), (x + .40, 1.32), (x + .14, 1.09)), '\u0300': lambda x: P((x + .02, 1.09), (x - .16, 1.32), (x - .40, 1.32), (x - .14, 1.09)),
       '\u0302': lambda x: P((x - .30, 1.09), (x - .09, 1.32), (x + .09, 1.32), (x + .30, 1.09), (x + .11, 1.09), (x, 1.21), (x - .11, 1.09)), '\u0308': lambda x: U([box(x - .30, 1.10, x - .11, 1.28), box(x + .11, 1.10, x + .30, 1.28)]),
       '\u0327': lambda x: P((x - .07, .03), (x + .12, .03), (x + .10, -.08), (x + .17, -.16), (x + .10, -.27), (x - .16, -.27), (x - .16, -.17), (x + .02, -.17), (x - .05, -.08))}
_AC['\u0303'] = _AC['\u0302']
_m = {}
def glyphe(c):
    if c not in _m:
        c0 = {'Œ': 'OE', 'Æ': 'AE'}.get(c); n = unicodedata.normalize('NFD', c); g = _g(n[0]) or _g('?'); f, w = g
        for a in n[1:]:
            if a in _AC: f = f.union(_AC[a](w / 2))
        _m[c] = (f.buffer(-.012).buffer(.024, quad_segs=5).buffer(-.012), w)
    return _m[c]
def polis(t): return t.replace('Œ', 'OE').replace('Æ', 'AE').replace('…', '...').replace('—', '-').replace('\u00a0', ' ').replace('\u202f', ' ')
def masque(c, px, marge, haut):
    """capitale de px pixels, pied a la ligne haut, marge a gauche ; -> uint8"""
    f, w = glyphe(c); h = haut + int(px * .32) + marge; im = np.zeros((h, int(w * px) + 2 * marge), np.uint8); sh = 4; k = 1 << sh
    for p in (f.geoms if hasattr(f, 'geoms') else [f]):
        cs = [np.round((np.array(r.coords) * [px, -px] + [marge, haut]) * k).astype(np.int32) for r in (p.exterior, *p.interiors)]; cv2.fillPoly(im, cs, 255, cv2.LINE_AA, sh)
    return im
if __name__ == '__main__':
    r = []
    for l in ('ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', '0123456789.,!?', "ÉÈÊËÀÇÔÙÎ'-:&%", '«PORC» (3+1)/2·'):
        x = [np.pad(masque(c, 110, 14, 170), ((0, 0), (0, 0))) if c != ' ' else np.zeros((219, 50), np.uint8) for c in l]; q = np.hstack(x); r.append(np.pad(q, ((0, 0), (0, max(0, 1750 - q.shape[1]))))[:, :1750])
    cv2.imwrite('/tmp/alpha.png', np.vstack(r))
