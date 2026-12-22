"""Titrage Canal Pork 3000. titre_3000(t, a, b, intitule, titre, W, H) -> calque RGBA (uint8, alpha droit) pour l'image au temps t.
Le vaisseau-cochon arrive en vrille, un tube neon corail se tire sous le texte, puis les lettres s'allument une par une
(neon, puis email ivoire a tranche d'or). A la fin, coupure de courant : tout s'eteint, le neon en dernier.
Visible de a a b (3 s au moins). Jamais de boite ni de bandeau derriere le texte.
   logo_3000(W, H) -> calque RGBA du logo d'angle, en haut a droite."""
import os, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); F = np.float32
sys.path.insert(0, ICI); import alphabet_3000 as AL
CORAIL, IVOIRE, OR = np.array([1, .36, .26], F), np.array([.97, .93, .86], F), np.array([.98, .72, .30], F)
NV, _c = 72, {}
def _cl(x): return min(max(x, 0.0), 1.0)
def _s(a, b, x): t = _cl((x - a) / (b - a)); return t * t * (3 - 2 * t)
def _cochon(k):
    if k not in _c:
        A = cv2.imread(ICI + '/assets/cochon_3000.png', -1); h = A.shape[0] // 8; n = max(8, int(round(h * k)))
        _c[k] = [cv2.resize(A[i // 9 * h:(i // 9 + 1) * h, i % 9 * h:(i % 9 + 1) * h][..., [2, 1, 0, 3]].astype(F) * [1, 1, 1, 1], (n, n), interpolation=cv2.INTER_AREA).astype(F) / 255 for i in range(NV)]
    return _c[k]
def _lettres(txt, px, maxw):
    """chaque lettre : (x, email RGBA premultiplie, neon), rendue en 3x puis reduite ; px = hauteur de capitale"""
    key = (txt, px, maxw)
    if key in _c: return _c[key]
    S = 3; txt = AL.polis(txt); esp, inter = .50, .165; larg = lambda: sum(esp if c == ' ' else AL.glyphe(c)[1] + inter for c in txt) - inter
    px = min(px, int(maxw / larg())); P = px * S; m = 6 * S; haut = (int(px * 1.36) + 6) * S; out = []; x = 0; e = P * .048
    for c in txt:
        if c == ' ': x += esp * px; continue
        g = AL.masque(c, P, m, haut); h, w = g.shape[0] // S * S, (g.shape[1] + S - 1) // S * S; g = cv2.copyMakeBorder(g[:h], 0, 0, 0, w - g.shape[1], cv2.BORDER_CONSTANT)
        d = cv2.distanceTransform((g > 127).astype(np.uint8), cv2.DIST_L2, 5); hg = cv2.GaussianBlur(np.minimum(d / e, 1), (0, 0), S * .5); gx = cv2.Sobel(hg, cv2.CV_32F, 1, 0, ksize=3) * e / 8; gy = cv2.Sobel(hg, cv2.CV_32F, 0, 1, ksize=3) * e / 8
        li = np.clip(.62 + .45 * gx + .95 * gy, .10, 1.6)[..., None]; bord = np.clip((e - d) / (S * .9) + .5, 0, 1)[..., None]; yy = ((haut - np.arange(h, dtype=F)) / P)[:, None, None]
        col = IVOIRE * (.84 + .22 * np.clip(yy, 0, 1)) * (1 - bord) + OR * li * 1.15 * bord; A = g[..., None].astype(F) / 255; q = lambda z: cv2.resize(z, (w // S, h // S), interpolation=cv2.INTER_AREA)
        tube = np.exp(-((d - e * 1.2) / (S * 1.1)) ** 2) * (g > 127); out.append((x - m / S, np.dstack([q((col * A).astype(F)), q(A[..., 0])]), q(tube.astype(F)))); x += (AL.glyphe(c)[1] + inter) * px
    _c[key] = (out, x - inter * px, h // S, haut // S, px); return _c[key]
def _pose(L, im, x, y):
    """im premultiplie (h, w, 4) pose sur L"""
    x, y = int(round(x)), int(round(y)); h, w = im.shape[:2]; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, L.shape[1]), min(y + h, L.shape[0])
    if x1 <= x0 or y1 <= y0: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x]; L[y0:y1, x0:x1] = s + L[y0:y1, x0:x1] * (1 - s[..., 3:])
def titre_3000(t, a, b, intitule, titre, W=1440, H=1080):
    if not a <= t < b: return np.zeros((H, W, 4), np.uint8)
    k = min(W / 1440, H / 1080); ti, to = t - a, t - (b - .75); y0 = int(H - 380 * k); h = int(290 * k); L = np.zeros((h, W, 4), F); G = np.zeros((h, W, 3), F)
    cx, cy = 152 * k, 150 * k; xt = 268 * k; maxw = W - xt - 70 * k
    lets, larg, lh, lb, px = _lettres(titre.upper(), int(50 * k), maxw); yb = 176 * k
    noir = _s(0, .62, to)                                                          # coupure de courant
    # ombre douce : lisible sur toutes les images, sans boite
    ex = _s(.30, .95, ti)
    # intitule
    f = ImageFont.truetype(ICI + '/polices/Montserrat-wght.ttf', int(25 * k)); f.set_variation_by_axes([700]); im = Image.new('L', (W, h), 0); d = ImageDraw.Draw(im); x = xt + 3 * k
    for i, c in enumerate(intitule.upper()): d.text((x, yb - px * (1.42 if any(AL.unicodedata.normalize('NFD', c) != c for c in titre.upper() if c != 'Ç') else 1.0) - 20 * k), c, font=f, fill=int(255 * _s(.55 + i * .014, .75 + i * .014, ti)), anchor='ls'); x += f.getlength(c) + 5 * k
    m = np.array(im, F)[..., None] / 255 * (1 - noir); L[...] = np.dstack([OR * np.array([1.0, 1.05, 1.15], F) * m, m])
    # lettres
    n = len(lets); pas = min(.045, .75 / max(n, 1))
    for i, (x, em, tb) in enumerate(lets):
        u = ti - .62 - i * pas
        if u <= 0: continue
        on = _s(.10, .30, u) * (1 - noir); neon = (math.exp(-max(u - .06, 0) / .16) * _s(0, .05, u) + .0) + .9 * math.sin(math.pi * _cl(to / .75)) * (to > 0); X, Y = xt + x, yb - lb
        if on > 0: _pose(L, em * on, X, Y)
        if neon > .02:
            X, Y = int(round(X)), int(round(Y)); hh, ww = tb.shape; x1, y1 = min(X + ww, W), min(Y + hh, h)
            if x1 > X >= 0 and y1 > Y >= 0: G[Y:y1, X:x1] += tb[:y1 - Y, :x1 - X, None] * CORAIL * neon * 1.5
    # tube neon
    g = _s(.28, .85, ti); ye = int(yb + 30 * k); xa, xb = int(cx + 78 * k), int(cx + 78 * k + (xt + larg - cx - 78 * k) * g); fl = 1 - .55 * (0 < ti - .85 < .30 and math.sin(ti * 90) > .2); st = fl * (1 - _s(.35, .75, to))
    if xb > xa + 4:
        cv2.line(L, (xa, ye), (xb, ye), (.10, .03, .02, .85 * float(1 - noir)), int(11 * k), cv2.LINE_AA); z = np.zeros((h, W), F); cv2.line(z, (xa, ye), (xb, ye), 1.0, max(2, int(5 * k)), cv2.LINE_AA); G += z[..., None] * (CORAIL * .72 + .28) * 1.3 * st
        if 0 < g < 1: cv2.circle(z := np.zeros((h, W), F), (xb, ye), int(7 * k), 1.0, -1, cv2.LINE_AA); G += z[..., None] * 2
    # cochon : vrille, puis il se balance
    s_in = _s(0, .55, ti); sc = (1.6 - .6 * s_in) if ti < .55 else 1.0; out = _s(.30, .75, to); ang = (1 - (1 - _cl(ti / .85)) ** 3 - 1) * 2 * math.pi * 1.5 + .34 * math.sin((ti - .85) * 1.5) * _s(.7, 1.6, ti) - out * 2.2 * math.pi
    sp = _cochon(round(k, 3))[int(round(ang / (2 * math.pi) * NV)) % NV]; sc *= 1 - .92 * out; q = cv2.resize(sp, None, fx=max(sc, .05), fy=max(sc, .05), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR); q = np.dstack([q[..., :3] * q[..., 3:], q[..., 3]]) * float(min(s_in * 1.6, 1) * (1 - _s(.6, .75, to))); _pose(L, q, cx - q.shape[1] / 2, cy - q.shape[0] / 2 + 2 * k)
    # halo du neon + ombre portee douce
    glow = sum(cv2.GaussianBlur(G, (0, 0), r * k) * w for r, w in ((3, .9), (10, 1.1), (28, 1.0))); E = G + glow; ea = np.clip(E.max(2, keepdims=True), 0, 1)
    om = np.clip(cv2.GaussianBlur(np.maximum(L[..., 3], np.clip(G.max(2), 0, 1)), (0, 0), 7 * k) * 1.25, 0, .72)[..., None]
    rgb = L[..., :3]; al = L[..., 3:]; al2 = al + om * (1 - al); rgb = rgb + E * (1 - .0 * al); alo = np.clip(np.maximum(al2, ea * .9), 0, 1)
    R = np.zeros((H, W, 4), np.uint8); R[y0:y0 + h] = (np.clip(np.dstack([np.clip(rgb, 0, None) / np.maximum(alo, 1e-3), alo]), 0, 1) * 255 + .5).astype(np.uint8); return R
def logo_3000(W=1440, H=1080, larg=330):
    k = min(W / 1440, H / 1080); a = cv2.imread(ICI + '/assets/logo_3000.png', -1)[..., [2, 1, 0, 3]].astype(F); a[..., :3] *= a[..., 3:] / 255; w = int(larg * k); h = int(a.shape[0] * w / a.shape[1]); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    om = cv2.GaussianBlur(cv2.copyMakeBorder(a[..., 3], 20, 20, 20, 20, cv2.BORDER_CONSTANT), (0, 0), 5 * k)[20:-20, 20:-20] * .55; al = a[..., 3] + om * (1 - a[..., 3] / 255); o = np.dstack([a[..., :3] / np.maximum(al, 1)[..., None] * 255, al])
    R = np.zeros((H, W, 4), np.uint8); x, y = W - w - int(W * .035), int(H * .045); R[y:y + h, x:x + w] = np.clip(o, 0, 255); return R
def poser(img, calque):
    a = calque[..., 3:].astype(F) / 255; return (img * (1 - a) + calque[..., :3] * a + .5).astype(np.uint8)
