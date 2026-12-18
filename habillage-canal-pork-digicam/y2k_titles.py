"""Titrages du rendu Canal Pork digicam : la boîte à outils (calques, texte chrome, éclats ✦, cochon chrome) et les titrages.

Les titrages sont en FRUTIGER AERO depuis le 18 déc. 2026 (y2k_aero.py) : la première version (cochon chrome qui tourne,
texte chrome, swoosh bordeaux → or) ressemblait trop au titrage VHS (Kenny). Petite orbe de verre qui gonfle, capitales
fines (Hind), titre en gel nacré qui sort lettre par lettre en rebondissant, ruban de lumière derrière, reflet.
Pas de bandeau ni de boîte derrière le texte (règle de Kenny, gardée ici aussi).

    title(frame, t, a, b, "PORKOPÉDIA · FIGURE HISTORIQUE", "KEVIN RANGA")    # chapitre ou lieu, visible de a à b (au moins 2 s)
    name_tag(frame, t, a, b, "Guitare", "SOFIANE", x, y)                    # un nom (x, y : coin haut gauche, en pixels)
    card(frame, t, a, b, "CASA DÉRAILLE", "LE CLIP", bg)                     # écran titre plein cadre
    credits(frame, t, a, b, "Casa déraille", "Artiste · Artiste", "mention") # le générique d'un clip, une seule fois au début
Les titrages se posent APRÈS l'effet Porko Digicam : c'est l'habillage de la chaîne, net, par-dessus l'image de l'appareil.
Toutes les tailles sont données pour une image 768 x 576 et suivent la taille de l'image (1440 x 1080, Short vertical...).
"""
import os, gzip, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
POL = os.path.join(HERE, "polices")
F_TITLE = os.path.join(POL, "MPLUSRounded1c-Black.ttf")
F_LABEL = os.path.join(POL, "Michroma-Regular.ttf")
PIG_PATH = os.path.join(HERE, "pig_chrome.rgba.gz")
F32 = np.float32
NAVY = np.array([12, 16, 52], F32) / 255
CYAN = np.array([90, 205, 255], F32) / 255
# le chrome : (position verticale dans la lettre, couleur) — ciel, horizon, bordeaux, or
CHROME = [(0.00, (52, 96, 210)), (0.20, (120, 170, 245)), (0.44, (225, 238, 255)), (0.50, (255, 255, 255)),
          (0.52, (78, 14, 34)), (0.62, (128, 30, 46)), (0.80, (226, 160, 78)), (1.00, (255, 238, 196))]
SILVER = [(0.00, (255, 255, 255)), (0.45, (214, 230, 250)), (0.55, (170, 196, 230)), (1.00, (240, 248, 255))]

def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _eout(x): return 1 - (1 - _cl(x)) ** 3
def _ein(x): return _cl(x) ** 3
def _back(x, s=1.9): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)


# ------------------------------------------------------------------------------------------------ calques ------
class Layer:
    """un calque prémultiplié (rgb déjà multiplié par alpha), plus le masque du remplissage pour les reflets."""
    def __init__(s, rgb, a, fill=None):
        s.rgb, s.a, s.fill = rgb, a, fill
        s.h, s.w = a.shape

def put(frame, L, x, y, alpha=1.0, add=None):
    """compose le calque L sur frame (RGB uint8) avec son coin haut gauche en (x, y)."""
    H, W = frame.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + L.w, W), min(y + L.h, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return frame
    a = L.a[y0 - y:y1 - y, x0 - x:x1 - x, None] * alpha
    c = L.rgb[y0 - y:y1 - y, x0 - x:x1 - x] * alpha
    sub = frame[y0:y1, x0:x1].astype(F32) * (1 / 255)
    out = c + sub * (1 - a)
    if add is not None: out = out + add[y0 - y:y1 - y, x0 - x:x1 - x, None] * alpha
    frame[y0:y1, x0:x1] = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    return frame

def over(dst_rgb, dst_a, src_rgb, src_a):
    return src_rgb + dst_rgb * (1 - src_a[..., None]), src_a + dst_a * (1 - src_a)

def _grad(stops, n):
    u = np.linspace(0, 1, n); P = np.array([s for s, _ in stops]); C = np.array([c for _, c in stops], F32) / 255
    return np.stack([np.interp(u, P, C[:, i]) for i in range(3)], 1).astype(F32)

def _shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]]); return cv2.warpAffine(m, M, (m.shape[1], m.shape[0]))

_cache = {}
def text_layer(s, size, style="chrome", tracking=0.0, only=None):
    """un texte Y2K prêt à poser. style : chrome (le titre), silver (chrome argent), label (petites capitales lumineuses).
    only=i : seulement la lettre i, à sa place dans le mot et avec le dégradé du mot entier (pour animer lettre par lettre)."""
    key = (s, int(size), style, tracking, only)
    if key in _cache: return _cache[key]
    ss = 2; font = ImageFont.truetype(F_LABEL if style == "label" else F_TITLE, int(size * ss))
    ow = max(1, int(size * (0.11 if style == "label" else 0.085) * ss)); pad = int(size * 0.7 * ss)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    adv = [d0.textlength(c, font=font) + tracking * size * ss for c in s]
    w = int(sum(adv) + 2 * pad); h = int(size * 1.45 * ss + 2 * pad)
    mf, ms = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0); df, ds = ImageDraw.Draw(mf), ImageDraw.Draw(ms)
    x = pad
    if only is not None:                                                                  # le dégradé suit le mot entier
        mw = Image.new("L", (w, h), 0); dw = ImageDraw.Draw(mw)
        for c, a in zip(s, adv): dw.text((x, pad), c, font=font, fill=255); x += a
        roww = np.nonzero(np.array(mw).max(1) > 76)[0]; x = pad
    for i, (c, a) in enumerate(zip(s, adv)):
        if only is None or i == only:
            df.text((x, pad), c, font=font, fill=255); ds.text((x, pad), c, font=font, fill=255, stroke_width=ow, stroke_fill=255)
        x += a
    fill = cv2.resize(np.array(mf).astype(F32) / 255, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    strk = cv2.resize(np.array(ms).astype(F32) / 255, (w // ss, h // ss), interpolation=cv2.INTER_AREA)
    hh, ww = fill.shape
    rows = np.nonzero(fill.max(1) > 0.3)[0]; y0, y1 = (rows[0], rows[-1]) if len(rows) else (0, hh - 1)
    if only is not None and len(roww): y0, y1 = roww[0] // ss, roww[-1] // ss
    if style == "label":
        col = np.ones((hh, 1, 3), F32) * np.array([0.93, 0.98, 1.0], F32)
    else:
        g = _grad(CHROME if style == "chrome" else SILVER, max(y1 - y0 + 1, 2)); col = np.ones((hh, 1, 3), F32)
        col[:y0] = g[0]; col[y0:y1 + 1, 0] = g; col[y1 + 1:] = g[-1]
    fillc = np.broadcast_to(col, (hh, ww, 3)).copy()
    if style != "label":                                                                  # biseau : bord du haut clair, bord du bas sombre
        e = max(1.0, size * 0.035)
        hl = np.clip(fill - _shift(fill, 0, e), 0, 1); dk = np.clip(fill - _shift(fill, 0, -e), 0, 1)
        fillc = fillc * (1 - hl[..., None] * 0.85) + hl[..., None] * 0.85
        fillc = fillc * (1 - dk[..., None] * 0.35)
    glow_s = size * (0.30 if style == "label" else 0.22)
    glow = np.clip(cv2.GaussianBlur(strk, (0, 0), glow_s) * (0.9 if style == "label" else 0.75), 0, 1)
    shad = np.clip(cv2.GaussianBlur(_shift(strk, size * 0.05, size * 0.07), (0, 0), size * 0.06), 0, 1) * 0.55
    rgb = np.zeros((hh, ww, 3), F32); a = np.zeros((hh, ww), F32)
    rgb, a = over(rgb, a, np.zeros_like(rgb), shad)
    ga = glow * 0.75; rgb, a = over(rgb, a, CYAN * ga[..., None], ga)
    rgb, a = over(rgb, a, NAVY * strk[..., None], strk)
    rgb, a = over(rgb, a, fillc * fill[..., None], fill)
    L = Layer(rgb, a, fill); L.pad = pad // ss; L.y0, L.y1 = y0, y1; L.adv = sum(adv) / ss
    _cache[key] = L
    return L

_sp = {}
def sparkle(size, warm=False):
    """un éclat ✦ (étoile à 4 branches, creusée) avec sa petite lueur."""
    key = (int(size), warm)
    if key not in _sp:
        n = int(size * 2.6) | 1; c = n / 2; R = size; r = size * 0.16; ss = 3
        im = Image.new("L", (n * ss, n * ss), 0); d = ImageDraw.Draw(im); pts = []
        for i in range(16):
            ang = i * np.pi / 8; rad = R if i % 4 == 0 else (r if i % 2 == 0 else r * 1.15)
            pts.append(((c + rad * np.sin(ang)) * ss, (c - rad * np.cos(ang)) * ss))
        d.polygon(pts, fill=255)
        m = cv2.resize(np.array(im).astype(F32) / 255, (n, n), interpolation=cv2.INTER_AREA)
        glow = cv2.GaussianBlur(m, (0, 0), size * 0.35) * 1.2
        col = np.array([1.0, 0.92, 0.65] if warm else [0.85, 0.95, 1.0], F32)
        a = np.clip(m + glow * 0.6, 0, 1); rgb = m[..., None] * 1.0 + (glow * 0.6)[..., None] * col
        _sp[key] = Layer(np.clip(rgb, 0, 1) * 1.0, a)
    return _sp[key]

def put_sparkle(frame, cx, cy, size, alpha=1.0, warm=False):
    if size < 1.5 or alpha <= 0: return
    L = sparkle(size, warm); put(frame, L, cx - L.w / 2, cy - L.h / 2, alpha)


# ------------------------------------------------------------------------------------------------ le cochon -----
_pig = {}
def _pig_sprites(k):
    if k not in _pig:
        raw = np.frombuffer(gzip.open(PIG_PATH).read(), np.uint8).reshape(96, 256, 256, 4)
        aa = raw[..., 3].max(0); ys, xs = np.nonzero(aa > 8)
        y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
        raw = raw[:, y0:y1, x0:x1]; sc = 0.78 * k; out = []
        for fr in raw:
            rgb = fr[..., :3].astype(F32) / 255; a = fr[..., 3].astype(F32) / 255
            w, h = max(int(fr.shape[1] * sc), 1), max(int(fr.shape[0] * sc), 1)
            rgb = cv2.resize(rgb * a[..., None], (w, h), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
            ring = np.clip(cv2.dilate(a, np.ones((3, 3), np.uint8), iterations=max(1, int(1.2 * k))) - a, 0, 1)   # contour bleu nuit
            glow = np.clip(cv2.GaussianBlur(a, (0, 0), 5 * k) * 0.7, 0, 1)
            P = np.zeros((h, w, 3), F32); A = np.zeros((h, w), F32)
            P, A = over(P, A, CYAN * (glow * 0.6)[..., None], glow * 0.6)
            P, A = over(P, A, NAVY * ring[..., None], ring)
            P, A = over(P, A, rgb, a)
            pad = int(8 * k); P = cv2.copyMakeBorder(P, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); A = cv2.copyMakeBorder(A, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
            out.append(Layer(P, A))
        feet = (raw[..., 3].max(0) > 8).any(1).nonzero()[0].max() * sc + int(8 * k)          # bas des pattes dans le sprite
        _pig[k] = (out, feet)
    return _pig[k]

def put_pig(frame, cx, feet_y, k, ang, scale=1.0, alpha=1.0):
    """k : la taille de base (un jeu de 96 vues est gardé par taille : passer les variations dans scale, pas dans k)."""
    kq = round(k * 20) / 20; scale = scale * k / kq                                     # tailles de base arrondies : peu de jeux en mémoire
    if len(_pig) > 6: _pig.clear()
    P, feet = _pig_sprites(kq)
    L = P[int(round(ang / (2 * np.pi) * 96)) % 96]
    if abs(scale - 1) > 0.01:
        w, h = max(int(L.w * scale), 1), max(int(L.h * scale), 1)
        L = Layer(cv2.resize(L.rgb, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(L.a, (w, h), interpolation=cv2.INTER_AREA))
    put(frame, L, cx - L.w / 2, feet_y - feet * scale, alpha)


# ------------------------------------------------------------------------------------------------ reflet -------
def _glint(L, u, width=0.35):
    """un reflet blanc en biais qui traverse le remplissage du texte (u de 0 à 1)."""
    if L.fill is None or u <= 0 or u >= 1: return None
    h, w = L.a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    pos = -0.3 * w + u * 1.6 * w
    band = np.exp(-(((xx + yy * 0.45) - pos) / (width * h)) ** 2)
    return band * L.fill * 0.9


# ------------------------------------------------------------------------------------------------ les titrages ---
def title(frame, t, a, b, lab, tit, x=None, y=None):
    """le titrage de chapitre ou de lieu, version Frutiger Aero (y2k_aero.titre)."""
    import y2k_aero as AE; return AE.titre(frame, t, a, b, lab, tit, x, y)

def name_tag(frame, t, a, b, lab, name, x, y):
    """un nom incrusté, version Frutiger Aero (y2k_aero.nom)."""
    import y2k_aero as AE; return AE.nom(frame, t, a, b, lab, name, x, y)

def card(frame, t, a, b, tit, sub="", bg=None):
    """l'écran titre plein cadre, version Frutiger Aero (y2k_aero.carte)."""
    import y2k_aero as AE; return AE.carte(frame, t, a, b, tit, sub, bg)

def credits(frame, t, a, b, tit, artistes, mention=""):
    """le générique d'un clip, une seule fois au début (y2k_aero.generique)."""
    import y2k_aero as AE; return AE.generique(frame, t, a, b, tit, artistes, mention)
