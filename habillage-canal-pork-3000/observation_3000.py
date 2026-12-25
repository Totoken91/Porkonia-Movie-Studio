"""Vision d'observation : le filtre du rendu 3000 (l'equivalent de la bande VHS ou du capteur digicam).
Le Ministere regarde l'image avec une machine du futur : le plan nait en fil de fer bleu puis un balayage le rend reel,
des cases fines se verrouillent sur les gens et les objets et les suivent, un trait droit en part vers une fiche
(donnees, schemas, hologramme en relief calcule d'apres l'image).
   python3 observation_3000.py video.mp4 sortie.mp4 observation.json        (ou monter.py --observation)
   O = Observation(images, spec) ; O.image(i, img) -> image habillee
observation.json : liste de plans
 [{"plan": [debut, fin], "cibles": [
    {"boite": [x, y, l, h], "repere": 1.2,       case dessinee a la main sur l'image de l'instant `repere` (1440x1080), suivie toute seule ensuite
                                                   "reperes": [[1, [..]], [3, [..]]] a la place : pour un sujet qui grossit vite ou que le suivi perd
     "a": .8, "b": 4.5,                          verrouillage et depart, en secondes (b facultatif : fin du plan)
     "fiche": [x, y], "nom": "LE TENANCIER", "code": "SUJET 0417", "lignes": [["MOUSTACHE", "CONFORME"]], "schema": {...}},
    {"boite": [...], "repere": 1, "a": 1.1, "note": "ECLAIRAGE", "vers": [dx, dy]}      petite case : une note au bout d'un trait
   ], "mesures": [[0, 1, "4,20 m"]]}]                trait cote entre deux cibles
schema : {"type": "relief", "haut": 330, "formes": [...]} hologramme de la cible (formes : ellipses facultatives, pour un beau volume) | {"type": "cochon"} | {"type": "anneau", "nom": "", "de": 0, "a": 100} |
         {"type": "courbe", "nom": ""} | {"type": "barres", "nom": "", "v": [..]}. "alerte": true met la fiche en corail (une par video au plus).
Pas de panneau ni de fond opaque derriere le texte : seulement une ombre douce."""
import os, sys, math, json, subprocess, tempfile, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
_fc = os.path.join(tempfile.gettempdir(), 'police3000.conf')
open(_fc, 'w').write(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><dir>{ICI}/polices</dir><cachedir>{tempfile.gettempdir()}/fc3000</cachedir></fontconfig>'); os.environ['FONTCONFIG_FILE'] = _fc
import cairocffi as cairo, cv2, alphabet_3000 as AL
W, H, FPS, F = 1440, 1080, 25, np.float32
BLEU, GLACE, CORAIL = (.42, .84, 1.0), (.86, .96, 1.0), (1.0, .42, .30)
def cl(x): return min(max(x, 0.0), 1.0)
def s(a, b, x): t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t)
def out(x): return 1 - (1 - cl(x)) ** 4
def h1(n): return math.modf(math.sin(n * 127.1 + 3.7) * 43758.5453)[0] % 1

# ---------------------------------------------------------------- suivi
def suivre(petites, i0, boite):
    """case [x, y, l, h] en 1440x1080 sur l'image i0 -> une case lissee par image (suivi CSRT dans les deux sens)"""
    k = petites[0].shape[1] / W; n = len(petites); R = np.zeros((n, 4)); b0 = tuple(int(round(v * k)) for v in boite)
    for ordre in (range(i0, n), range(i0, -1, -1)):
        T = cv2.TrackerCSRT_create() if hasattr(cv2, 'TrackerCSRT_create') else cv2.TrackerMIL_create(); T.init(petites[i0], b0); der = b0
        for i in ordre:
            if i != i0:
                ok, b = T.update(petites[i]); der = b if ok else der
            R[i] = np.array(der) / k
    c = np.stack([R[:, 0] + R[:, 2] / 2, R[:, 1] + R[:, 3] / 2, R[:, 2], R[:, 3]], 1); p = 12; q = np.pad(c, ((p, p), (0, 0)), 'reflect', reflect_type='odd')
    for j, sg in enumerate((2.0, 2.0, 5.0, 5.0)): q[:, j] = cv2.GaussianBlur(q[:, j:j + 1].astype(F), (1, 0) if 0 else (1, 2 * int(3 * sg) + 1), sg, sigmaY=sg)[:, 0]
    c = q[p:-p]; return np.stack([c[:, 0] - c[:, 2] / 2, c[:, 1] - c[:, 3] / 2, c[:, 2], c[:, 3]], 1)

# ---------------------------------------------------------------- dessin
def txt(c, t, x, y, px, col, al=1, w=500, esp=.06, ancre='g'):
    c.select_font_face(f'Mesure3000 {w}'); c.set_font_size(px); e = esp * px; L = [c.text_extents(q)[4] + e for q in t]; tot = sum(L) - e
    if ancre == 'd': x -= tot
    if ancre == 'm': x -= tot / 2
    c.set_source_rgba(*col, al)
    for q, l in zip(t, L): c.move_to(x, y); c.show_text(q); x += l
    return tot
def nom(c, t, x, y, px, col, n):
    """nom de la fiche, dans l'alphabet 3000 ; n lettres deja allumees (la derniere clignote plein)"""
    t = AL.polis(t)
    for i, q in enumerate(t):
        if q == ' ': x += .5 * px; continue
        g, l = AL.glyphe(q); a = cl(n - i)
        if a > 0:
            for p in getattr(g, 'geoms', [g]):
                for r in [p.exterior, *p.interiors]:
                    for j, (u, v) in enumerate(r.coords): (c.line_to if j else c.move_to)(x + u * px, y - v * px)
                    c.close_path()
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgba(*col, a); c.fill()
        x += (l + .17) * px
    return x
def larg_nom(t, px): return sum(.5 if q == ' ' else AL.glyphe(q)[1] + .17 for q in AL.polis(t)) * px
def trait(c, pts, g, col, al=1, w=2):
    """ligne brisee tiree a la fraction g ; rend le bout"""
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; r = sum(L) * g; c.move_to(*pts[0]); p = pts[0]
    for a, b, l in zip(pts, pts[1:], L):
        if r <= 0: break
        k = min(1, r / max(l, 1e-6)); p = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); c.line_to(*p); r -= l
    c.set_source_rgba(*col, al); c.set_line_width(w); c.stroke(); return p
def case(c, b, u, v, col, fin=False):
    """case de visee : u = temps depuis le verrouillage, v = 1 -> 0 au depart"""
    k = out(u / .42); m = (1 - k) * (60 if fin else 150); x, y, l, h = b; x -= m; y -= m; l += 2 * m; h += 2 * m; al = s(0, .12, u) * v * (1 if u > .5 or int(u * 24) % 2 == 0 or u < .3 else .35)
    c.set_line_width(2.2); c.set_source_rgba(*col, .78 * al); c.rectangle(x, y, l, h); c.stroke()
    q = min(l, h) * (.16 if not fin else .26); c.set_line_width(5 if not fin else 3.6); c.set_source_rgba(*col, al)
    for X, Y, a, e in ((x, y, 1, 1), (x + l, y, -1, 1), (x, y + h, 1, -1), (x + l, y + h, -1, -1)): c.move_to(X, Y + e * q); c.line_to(X, Y); c.line_to(X + a * q, Y)
    c.stroke()
    if not fin:
        c.set_line_width(2.4)
        for X, Y, a, e in ((x + l / 2, y, 0, 1), (x + l / 2, y + h, 0, -1), (x, y + h / 2, 1, 0), (x + l, y + h / 2, -1, 0)): c.move_to(X - a * 9, Y - e * 9); c.line_to(X + a * 9, Y + e * 9)
        c.stroke(); f = (u * .16) % 1 * 2 * (l + h); P = [(x, y), (x + l, y), (x + l, y + h), (x, y + h), (x, y)]     # le point qui fait le tour
        for A, B in zip(P, P[1:]):
            d = math.dist(A, B)
            if f <= d: X, Y = A[0] + (B[0] - A[0]) * f / d, A[1] + (B[1] - A[1]) * f / d; c.rectangle(X - 3.5, Y - 3.5, 7, 7); c.set_source_rgba(*GLACE, al * k); c.fill(); break
            f -= d
    return x, y, l, h

class Relief:
    """hologramme de la cible : silhouette detouree dans l'image, gonflee en volume, dessinee en tranches et tournee"""
    def __init__(o, img, b, haut=250, formes=None):
        x, y, l, h = [int(v) for v in b]; m = int(.12 * max(l, h)); x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(W, x + l + m), min(H, y + h + m); a = img[y0:y1, x0:x1]; k = 200 / max(h, 1); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        M = np.zeros(a.shape[:2], np.uint8); r = (int((x - x0) * k), int((y - y0) * k), int(l * k), int(h * k)); bg, fg = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(np.ascontiguousarray(a[..., ::-1]), M, r, bg, fg, 6, cv2.GC_INIT_WITH_RECT)
        m1 = ((M == 1) | (M == 3)).astype(np.uint8); m1 = cv2.morphologyEx(cv2.morphologyEx(m1, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m1)
        if n > 1: m1 = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
        vol = None
        if formes:                       # volume donne a la main : ellipses [cx, cy, rx, ry, avancee, epaisseur], en pixels de l'image
            yy, xx = np.mgrid[:a.shape[0], :a.shape[1]].astype(F); vol = np.full(a.shape[:2], -1e3, F)
            for cx, cy, rx, ry, av, ep in formes: q = 1 - (((xx / k + x0) - cx) / rx) ** 2 - (((yy / k + y0) - cy) / ry) ** 2; vol = np.where(q > 0, np.maximum(vol, (av + ep * np.sqrt(np.maximum(q, 0))) * k), vol)
            m1 = (vol > -999).astype(np.uint8)
        c = cv2.findContours(m1, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]; m1 = cv2.drawContours(m1 * 0, c, -1, 1, -1); o.m = m1; d = cv2.distanceTransform(m1, cv2.DIST_L2, 5); d = cv2.GaussianBlur(np.sqrt(np.maximum(2 * d * d.max() - d * d, 0)), (0, 0), 4) * m1; g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(F) / 255; g = g + 1.6 * (g - cv2.GaussianBlur(g, (0, 0), 5))
        if vol is not None: d = cv2.GaussianBlur(np.where(vol > -999, vol, 0), (0, 0), 1.6) / .85
        o.z = (d * .85 + 26 * (cv2.GaussianBlur(g, (0, 0), 2.5) - .5)) * m1; gz = np.abs(cv2.Sobel(o.z, cv2.CV_32F, 1, 0)) / 8; o.g = np.clip(.30 + 1.1 * (g - .55) + .34 * np.clip(gz, 0, 1.6), .16, 1.0); ys, xs = np.nonzero(m1); o.cx = (xs.min() + xs.max()) / 2; o.y0, o.y1 = ys.min(), ys.max(); o.k = haut / max(o.y1 - o.y0, 1); o.l = (xs.max() - xs.min()) * o.k
    def dessine(o, c, X, Y, t, g, al):
        """X, Y : centre du socle ; g : construction de bas en haut"""
        th = .62 * math.sin(t * 1.25); ct, st = math.cos(th), math.sin(th); fl = 1 - .16 * (h1(int(t * 25)) > .86); ymin = o.y1 - (o.y1 - o.y0) * g
        for y in np.arange(o.y1 - 1, max(ymin, o.y0), -3.4 / o.k * 1.5):
            yi = int(y); L = np.nonzero(o.m[yi])[0]
            if len(L) < 3: continue
            xs = np.arange(L[0], L[-1] + 1, 3); z = o.z[yi, xs]; ok = o.m[yi, xs]; u = X + ((xs - o.cx) * ct + z * st) * o.k; v = Y - (o.y1 - y) * o.k - (z * ct - (xs - o.cx) * st) * .10 * o.k; B = o.g[yi, xs]; tete = cl(1 - (y - ymin) / 9) if g < 1 else 0
            for a in range(0, len(xs) - 1):
                if ok[a] and ok[a + 1]: q = min(1, (B[a] + tete) * al * fl); c.set_source_rgba(.20 + .75 * q ** 3, .62 + .36 * q * q, 1, min(1, q * 1.25)); c.set_line_width(2.3); c.move_to(u[a], v[a]); c.line_to(u[a + 1] + .5, v[a + 1]); c.stroke()
        socle(c, X, Y + 14, max(60, o.l * .55), t, al)
def socle(c, X, Y, r, t, al):
    for i, q in enumerate((1, .72, .4)): c.save(); c.translate(X, Y); c.scale(1, .22); c.arc(0, 0, r * q, t * (1 + i) * .8, t * (1 + i) * .8 + (5.2 if i != 1 else 3.6)); c.restore(); c.set_line_width(2 if i else 2.6); c.set_source_rgba(*BLEU, al * (.95 - .2 * i)); c.stroke()
_co = {}
def cochon(c, X, Y, t, g, al, haut=290):
    """hologramme du cochon-vaisseau (les 72 vues du titrage), en lignes"""
    n = 72; i = int(round(6 * math.sin(t * 1.5))) % n          # il pivote de face, pour qu'on lise 3000 dans le groin
    if i not in _co:
        A = _co.setdefault('A', cv2.imread(ICI + '/assets/cochon_3000.png', -1)); h = A.shape[0] // 8; a = cv2.resize(A[i // 9 * h:(i // 9 + 1) * h, i % 9 * h:(i % 9 + 1) * h], (int(haut), int(haut)), interpolation=cv2.INTER_AREA).astype(F) / 255; m = a[..., 3]; y = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2GRAY); y = cv2.GaussianBlur(y, (0, 0), 1.6); e = np.clip(cv2.GaussianBlur(np.hypot(cv2.Sobel(y, cv2.CV_32F, 1, 0), cv2.Sobel(y, cv2.CV_32F, 0, 1)) * 1.5 - .12, (0, 0), .7).clip(0, 1) + .5 * np.hypot(cv2.Sobel(m, cv2.CV_32F, 1, 0), cv2.Sobel(m, cv2.CV_32F, 0, 1)), 0, 1); xb = np.linspace(-1, 1, m.shape[1]); v = np.clip(e + .30 * y * m + .10 * m, 0, 1) * np.clip((.77 - np.abs(xb)) * 25, 0, 1)[None, :] * (np.where(np.arange(len(m)) % 4 < 2, 1, .45)[:, None]); _co[i] = np.dstack([v * 255, v * (BLEU[1] + .2 * v) * 255, v * (BLEU[0] + .6 * v * v) * 255, v * 255]).clip(0, 255).astype(np.uint8)
    b = _co[i].copy(); y = int(len(b) * (1 - g)); b[:y] = 0; b[y:y + 3] = np.minimum(b[y:y + 3].astype(int) * 2, 255) if g < 1 else b[y:y + 3]; S = cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0]); c.set_source_surface(S, X - b.shape[1] / 2, Y - b.shape[0] + 26); c.paint_with_alpha(al * (1 - .16 * (h1(int(t * 25)) > .86))); socle(c, X, Y + 14, haut * .40, t, al)
def schema(c, q, x, y, u, v, col, prog, rel):
    """x, y : haut gauche ; u : temps depuis l'apparition du schema"""
    ty = q['type']; g = out(u / .8); al = v * s(0, .15, u)
    if ty == 'relief': rel.dessine(c, x + max(rel.l * .55, 66), y + 12 + q.get('haut', 250), u, s(0, .9, u), al); return
    if ty == 'cochon': cochon(c, x + 145, y + 286, u, s(0, .9, u), al); return
    if ty == 'anneau':
        r = 50; X, Y = x + r + 2, y + r + 2; val = q.get('de', 0) + (q.get('a', 100) - q.get('de', 0)) * (prog if q.get('suit') else g)
        for i in range(48):
            a = -math.pi / 2 + i / 48 * 2 * math.pi; on = i / 48 * 100 < val - .01; c.move_to(X + (r - 13) * math.cos(a), Y + (r - 13) * math.sin(a)); c.line_to(X + r * math.cos(a), Y + r * math.sin(a)); c.set_line_width(3.2); c.set_source_rgba(*(col if on else BLEU), al * (1 if on else .25)); c.stroke()
        c.set_line_width(1.5); c.arc(X, Y, r + 8, u * .9, u * .9 + 1.7); c.set_source_rgba(*col, al * .8); c.stroke(); txt(c, f'{val:.0f}', X, Y + 11, 32, GLACE, al, 600, .0, 'm'); txt(c, q.get('nom', ''), X + r + 24, Y - 2, 19, col, al); txt(c, q.get('sous', '%'), X + r + 24, Y + 24, 22, GLACE, al, 600)
    if ty == 'courbe':
        l, h = 250, 74; c.set_line_width(1.2); c.set_source_rgba(*BLEU, .35 * al)
        for i in range(6): c.move_to(x + i * l / 5, y); c.line_to(x + i * l / 5, y + h)
        c.move_to(x, y + h); c.line_to(x + l, y + h); c.stroke(); f = lambda z: .5 + .30 * math.sin(z * 2.1) + .16 * math.sin(z * 5.3 + 1) + .5 * math.exp(-((z * .55) % 2.4 - 1.2) ** 2 * 60) if not q.get('plat') else .12 + .012 * math.sin(z * 9)
        n = int(100 * g)
        for i in range(n + 1): (c.line_to if i else c.move_to)(x + i / 100 * l, y + h - h * .92 * cl(f(i / 100 * 5 + u * 1.3)))
        c.set_line_width(2.4); c.set_source_rgba(*col, al); c.stroke(); txt(c, q.get('nom', ''), x, y + h + 26, 19, BLEU, al)
    if ty == 'barres':
        for i, z in enumerate(q['v']): k = out((u - i * .05) / .5) * z / 100 * (1 + .03 * math.sin(u * 5 + i * 2)); c.rectangle(x + i * 21, y + 74 - 74 * k, 13, 74 * k); c.set_source_rgba(*col, al * (.35 + .6 * (i == len(q['v']) - 1))); c.fill()
        c.move_to(x, y + 78); c.line_to(x + len(q['v']) * 21 - 8, y + 78); c.set_line_width(1.6); c.set_source_rgba(*BLEU, al * .7); c.stroke(); txt(c, q.get('nom', ''), x, y + 102, 19, BLEU, al)

# ---------------------------------------------------------------- image
def fil_de_fer(img):
    """l'image telle que la machine la mesure : contours et courbes de niveau"""
    g = cv2.cvtColor(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY); b = cv2.bilateralFilter(g, 7, 40, 5).astype(F) / 255; gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1); m = np.hypot(gx, gy); e = np.clip((m - .10) * 2.0, 0, 1); d = cv2.GaussianBlur(b, (0, 0), 3) * 9; gr = np.hypot(cv2.Sobel(d, cv2.CV_32F, 1, 0), cv2.Sobel(d, cv2.CV_32F, 0, 1)) / 8 + 1e-3; iso = np.clip(1.25 - np.abs(d - np.round(d)) / gr, 0, 1) * np.clip(gr * 14, 0, 1)
    v = cv2.resize(np.clip(e + .42 * iso, 0, 1), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]; f = cv2.resize(b, (W, H))[..., None]; return np.clip(np.array([.012, .045, .10], F) + f * np.array([.02, .07, .14], F) + v * np.array([.34, .80, 1.0], F) + np.clip(v - .75, 0, 1) * .8, 0, 1)
_lut = None
def teinte(img):
    """etalonnage 3000 : noirs bleutes, blancs propres, contraste net"""
    global _lut
    if _lut is None: x = np.arange(256) / 255; c = x + .10 * np.sin(2 * np.pi * (x - .0)) * -.45; _lut = np.stack([np.clip(q, 0, 1) for q in (c * .985 - .012 * (1 - x), c * 1.0 + .010 * (1 - x), c * .985 + .045 * (1 - x) ** 2 + .012)], 1); _lut = (_lut * 255 + .5).astype(np.uint8).reshape(1, 256, 3)
    return cv2.LUT(img, _lut)
def cle(C, K): return min(range(len(K)), key=lambda i: abs(K[i][0] - C.get('repere', K[len(K) // 2][0])))
class Observation:
    DUR = .85
    def __init__(o, images, spec):
        """images : toutes les images (generateur accepte), gardees en petit pour le suivi"""
        o.spec = spec; besoin = {}
        for P in spec:
            for C in P['cibles']:
                if (C.get('schema') or {}).get('type') == 'relief': K = C.get('reperes') or [[C.get('repere', C['a'])]]; besoin[round(K[cle(C, K)][0] * FPS)] = None
        o.p = []
        for i, im in enumerate(images):
            o.p.append(cv2.resize(im, (720, 540), interpolation=cv2.INTER_AREA))
            if i in besoin: besoin[i] = im.copy()
        for P in spec:
            i0, i1 = round(P['plan'][0] * FPS), min(round(P['plan'][1] * FPS), len(o.p)); P['i'] = (i0, i1)
            for C in P['cibles']:
                K = C.get('reperes') or [[C.get('repere', C['a']), C.get('boite')]]; C['repere'], C['boite'] = K[cle(C, K)]; r = round(C['repere'] * FPS); C['c'] = suivre(o.p[i0:i1], r - i0, C['boite']) if not C.get('fixe') else np.tile(np.array(C['boite'], float), (i1 - i0, 1)); C.setdefault('b', P['plan'][1])
                if len(K) > 1:                                    # plusieurs reperes : le suivi est recale sur chacun
                    ki = [round(q[0] * FPS) - i0 for q in K]; ec = np.array([np.array(q[1]) - C['c'][i] for i, q in zip(ki, K)]); C['c'] = C['c'] + np.stack([np.interp(np.arange(i1 - i0), ki, ec[:, z]) for z in range(4)], 1)
                if r in besoin and (C.get('schema') or {}).get('type') == 'relief': C['rel'] = Relief(besoin[r], C['boite'], C['schema'].get('haut', 250), C['schema'].get('formes'))
        o.p = None
    def fiche(o, c, C, b, t, ombre):
        u, v = t - C['a'], 1 - s(C['b'] - .28, C['b'] - .02, t); col = CORAIL if C.get('alerte') else BLEU; x, y, l, h = case(c, b, u, v, col, 'note' in C)
        if 'note' in C:
            dx, dy = C.get('vers', [60, -46]); sx = 1 if dx > 0 else -1; A = (x + l if sx > 0 else x, y if dy < 0 else y + h); g = s(.25, .55, u); B = (A[0], A[1] + dy); n = C['note'][:int(max(0, u - .42) * 60)]; e = trait(c, [A, B, (B[0] + sx * abs(dx), B[1])] if dy else [(A[0], y + h / 2), (A[0] + dx, y + h / 2)], g, col, v, 2.2)
            if n: L = txt(c, n, e[0] + sx * 9, e[1] + 7, 20, GLACE, v, 500, .06, 'g' if sx > 0 else 'd'); ombre.append((e[0] + (0 if sx > 0 else -L - 12), e[1] - 16, L + 14, 32))
            return
        X, Y = C['fiche']; g = s(.28, .62, u); dr = X > x + l / 2; A = (x + l, y + min(h * .22, 60)) if dr else (x, y + min(h * .22, 60)); px = 34; LN = C['lignes']; lar = max([larg_nom(C['nom'], px)] + [330 if LN else 0]); bord = X - 20 if dr else X + lar + 20; M = (A[0] + (bord - A[0]) * .45, A[1]); yy = Y + 16; trait(c, [A, M, (M[0], yy), (bord, yy)], g, col, v, 2.6)
        c.rectangle(A[0] - 4.5, A[1] - 4.5, 9, 9); c.set_source_rgba(*col, v * s(.25, .3, u)); c.fill()
        if u < .55: return
        w = u - .55; sch = C.get('schema'); hl = 62 + 36 * len(LN); hs = {'relief': 50 + (sch or {}).get('haut', 250), 'cochon': 320, 'anneau': 122, 'courbe': 110, 'barres': 112}.get((sch or {}).get('type'), 0); tot = hl + hs + (14 if hs else 0)
        trait(c, [(bord, yy), (bord, Y - 6)], out(w / .3), col, v, 2.6); trait(c, [(bord, yy), (bord, Y + tot)], out(w / .5), col, v, 2.6); ombre.append((X - 26, Y - 14, lar + 52, tot + 22))
        nom(c, C['nom'], X, Y + px, px, GLACE if v == 1 else col, w * 34 if v == 1 else 99 * (v > .5)); txt(c, C.get('code', '')[:int(w * 45)], X, Y + px + 27, 19, col, v)
        for i, (a, z) in enumerate(LN):
            q = w - .28 - i * .13; yl = Y + 94 + i * 36
            if q <= 0: continue
            txt(c, a[:int(q * 50)], X, yl, 21, BLEU, v); txt(c, z[:int(max(0, q - .12) * 40)], X + lar, yl, 24, CORAIL if C.get('alerte') else GLACE, v, 600, .03, 'd'); trait(c, [(X, yl + 9), (X + lar, yl + 9)], out(q / .4), BLEU, .32 * v, 1.2)
        if sch and w > .45: schema(c, sch, X + (0 if hs else 0), Y + hl + 16, w - .45, v, col, cl((t - C['a']) / max(.1, C['b'] - .8 - C['a'])), C.get('rel'))
    def image(o, i, img):
        t = i / FPS; P = next((p for p in o.spec if p['i'][0] <= i < p['i'][1]), None); base = teinte(img)
        if P is None: return base
        j = i - P['i'][0]; u = j / FPS; f = base.astype(F) / 255; act = [C for C in P['cibles'] if C['a'] <= t < C['b']]
        # attention : autour des sujets verrouilles, le monde passe un peu en veille
        z = np.zeros((H // 8, W // 8), F); fo = 0
        for C in act:
            if 'note' in C: continue
            x, y, l, h = C['c'][j] / 8; a = s(.2, .7, t - C['a']) * (1 - s(C['b'] - .3, C['b'], t)); fo = max(fo, a); cv2.rectangle(z, (int(x - 2), int(y - 2)), (int(x + l + 2), int(y + h + 2)), 1.0, -1)
        if fo > 0: m = cv2.resize(cv2.GaussianBlur(z, (0, 0), 7), (W, H))[..., None]; g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)[..., None]; k = .30 * fo * (1 - np.clip(m * 1.15, 0, 1)); f = f * (1 - k) + (g * np.array([.50, .70, .90], F) + np.array([.0, .010, .03], F)) * k
        # verrouillage : la case passe en fil de fer, de haut en bas
        ff = None; av = u < o.DUR
        for C in act:
            w = t - C['a'] - .16
            if 'note' in C or not 0 < w < .62: continue
            ff = fil_de_fer(base) if ff is None else ff; x, y, l, h = [int(round(q)) for q in C['c'][j]]; x0, x1 = max(x, 0), min(x + l, W); ya, yb = y + h * s(.24, .62, w), y + h * s(0, .34, w); y0, y1 = int(max(ya, 0)), int(min(yb, H))
            if y1 > y0 and x1 > x0: f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * .25 + ff[y0:y1, x0:x1] * .75
        S = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(S); c.set_line_join(cairo.LINE_JOIN_MITER); om = []
        for a, b, tx in P.get('mesures', []):
            A, B = P['cibles'][a], P['cibles'][b]; w = t - max(A['a'], B['a']) - .7; v = 1 - s(min(A['b'], B['b']) - .3, min(A['b'], B['b']) - .05, t)
            if w > 0 and v > 0:
                (x, y, l, h), (X, Y, L, Q) = A['c'][j], B['c'][j]; p, q = ((x + l, y + h), (X, Y + Q)) if x < X else ((x, y + h), (X + L, Y + Q)); g = s(0, .4, w); trait(c, [p, q], g, BLEU, v, 2.4); n = 10; d = math.dist(p, q) + 1e-6; nx, ny = -(q[1] - p[1]) / d, (q[0] - p[0]) / d
                for i_ in range(n + 1):
                    if i_ / n <= g: r = 9 if i_ % 5 == 0 else 5; mx, my = p[0] + (q[0] - p[0]) * i_ / n, p[1] + (q[1] - p[1]) * i_ / n; c.move_to(mx - nx * r, my - ny * r); c.line_to(mx + nx * r, my + ny * r)
                c.set_source_rgba(*BLEU, v); c.stroke()
                if g == 1: L_ = txt(c, tx, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 34, 21, GLACE, v, 600, .04, 'm'); om.append(((p[0] + q[0]) / 2 - L_ / 2 - 8, (p[1] + q[1]) / 2 + 12, L_ + 16, 28))
        for C in act: o.fiche(c, C, C['c'][j], t, om)
        L = np.frombuffer(S.get_data(), np.uint8).reshape(H, W, 4); rgb = L[..., 2::-1].astype(F) / 255; al = L[..., 3]
        # ombre douce sous les lectures, sans bord visible
        z = np.zeros((H // 4, W // 4), F)
        for x, y, l, h in om: cv2.rectangle(z, (int(x / 4), int(y / 4)), (int((x + l) / 4), int((y + h) / 4)), .60, -1)
        z = np.maximum(cv2.GaussianBlur(z, (0, 0), 9), .75 * cv2.GaussianBlur(cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(F) / 255, (0, 0), 1.6)); z = cv2.resize(z, (W, H))[..., None]; f = f * (1 - z) + np.array([.0, .03, .07], F) * z
        q = cv2.resize(rgb, (W // 4, H // 4), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6) * .55 + cv2.GaussianBlur(q, (0, 0), 6) * .55, (W, H)); A = al[..., None].astype(F) / 255; f = f * (1 - A * .85) + rgb + gl * .8
        # naissance du plan : fil de fer, puis un balayage le rend reel
        if av:
            ff = fil_de_fer(base) if ff is None else ff; X = -120 + (W + 260) * s(.12, o.DUR, u); xx = np.arange(W, dtype=F)[None, :, None]; m = np.clip((X - xx) / 90, 0, 1); f = f * m + ff * (1 - m); r = np.exp(-np.abs(xx - X) / 5) * 1.0 + np.exp(-np.clip(X - xx, 0, None) / 90) * (xx < X) * .30; f = f + r * np.array([.45, .85, 1.0], F)
        return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)

# ---------------------------------------------------------------- son : balayage, verrouillages, frappe des fiches
def bruitages(spec, duree, SR=48000):
    x = np.zeros(int(duree * SR) + SR); r = np.random.default_rng(3); T = lambda d: np.arange(int(d * SR)) / SR
    def pose(t, y, g): i = int(t * SR); y = y[:max(0, len(x) - i)]; x[i:i + len(y)] += y * g
    def bip(f, d, k=30): t = T(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2.01 * f * t)) * np.exp(-t * k) * np.minimum(t / .002, 1)
    for P in spec:
        t = T(.95); f = 240 * 2 ** (2.6 * np.clip(t / .85, 0, 1)); n = r.normal(0, 1, len(t)); n = np.convolve(n, np.ones(6) / 6, 'same'); pose(P['plan'][0], (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + n * .5) * np.sin(np.pi * np.clip(t / .92, 0, 1)) ** 2, .10)
        for C in P['cibles']:
            a = C['a']; fin = 'note' in C
            for i, q in enumerate((1318, 1976) if not fin else (2637,)): pose(a + .30 + i * .07, bip(q, .25, 26 if not fin else 55), .13 if not fin else .045)
            if not fin:
                for i in range(int(8 + 5 * len(C['lignes']))): pose(a + .60 + i * .045 + r.uniform(0, .012), bip(3100 + 500 * (i % 3), .02, 260), .035)
                if C.get('schema'): t = T(.9); pose(a + 1.0, np.sin(2 * np.pi * (330 * t + 160 * t * t)) * np.sin(np.pi * t / .9) ** 2 * (.7 + .3 * np.sin(2 * np.pi * 31 * t)), .05)
    return np.repeat(x[:int(duree * SR), None], 2, 1)
if __name__ == '__main__':
    import monter as MO
    src, dst, js = sys.argv[1:4]; O = Observation(MO.images(src), json.load(open(js)))
    e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', dst], stdin=subprocess.PIPE)
    for i, im in enumerate(MO.images(src)): e.stdin.write(O.image(i, im).tobytes())
    e.stdin.close(); e.wait()
