"""Titrages Y2K du rendu Canal Pork digicam (le pendant de pork_titles.py, le titrage Canal+ années 80 du rendu VHS).

La télé des années 2000 : tout est en chrome, ça brille, ça glisse avec un flou de mouvement, ça scintille.
  - le cochon standard en CHROME (couronne d'or) arrive en vrille avec un petit rebond et une gerbe d'éclats ✦,
    puis tourne doucement en trottinant tant que le titre est là (même geste que le cochon rose du titrage VHS) ;
  - un SWOOSH bordeaux → or (les couleurs de la chaîne, version 2004) se dessine sous le texte depuis le cochon,
    avec un reflet glossy sur le dessus ;
  - l'intitulé en capitales larges (Michroma), blanc bleuté avec une lueur cyan ;
  - le titre en CHROME (M PLUS Rounded Black) : ciel bleu en haut, ligne d'horizon blanche, puis bordeaux qui remonte
    vers l'or en bas — le même chrome que le cochon —, contour bleu nuit, biseau clair, lueur cyan, ombre portée ;
    il arrive par la droite avec un flou de mouvement, puis un REFLET passe dessus et deux éclats scintillent ;
  - sortie : le texte file vers la gauche (flou), le swoosh se rétracte, le cochon repart en vrille.
Pas de bandeau ni de boîte derrière le texte (règle de Kenny, gardée ici aussi).

    title(frame, t, a, b, "PORKOPÉDIA · FIGURE HISTORIQUE", "KEVIN RANGA")    # pose le titrage sur frame (RGB uint8) ; visible de a à b
    name_tag(frame, t, a, b, "Guitare", "SOFIANE", x, y)                    # un nom (sans cochon), coin haut gauche (x, y) en pixels
    card(frame, t, a, b, "CASA DÉRAILLE", "LE CLIP")                         # titre plein écran (chapitre, titre de clip)
Le titrage se pose APRÈS l'effet Porko Digicam : c'est l'habillage de la chaîne, net, par-dessus l'image de l'appareil.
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


# ------------------------------------------------------------------------------------------------ le swoosh -----
_sw = {}
def swoosh_layer(length, k):
    """le swoosh bordeaux → or : un croissant effilé qui remonte au bout, reflet glossy sur le dessus."""
    key = (int(length), round(k, 3))
    if key in _sw: return _sw[key]
    ss = 3; th = 12 * k; rise = 24 * k; pad = int(20 * k)
    w, h = int(length + 2 * pad), int(rise + th * 2 + 2 * pad)
    s = np.linspace(0, 1, 400)
    cyl = pad + rise + th - rise * s ** 2.2                                              # la ligne médiane remonte vers le bout
    thick = th * np.sin(np.pi * np.clip(s * 0.92 + 0.04, 0, 1)) ** 0.7 * (0.35 + 0.65 * (1 - s) ** 0.5 + 0.25 * s)
    xs = pad + s * length
    top = [(x * ss, (y - t / 2) * ss) for x, y, t in zip(xs, cyl, thick)]; bot = [(x * ss, (y + t / 2) * ss) for x, y, t in zip(xs[::-1], cyl[::-1], thick[::-1])]
    im = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(im).polygon(top + bot, fill=255)
    m = cv2.resize(np.array(im).astype(F32) / 255, (w, h), interpolation=cv2.INTER_AREA)
    # couleur le long du swoosh : bordeaux profond → framboise → or → blanc au bout
    gx = _grad([(0, (96, 10, 34)), (0.35, (176, 28, 64)), (0.72, (236, 176, 74)), (1.0, (255, 246, 214))], w)[None]
    col = np.repeat(gx, h, 0)
    yy = np.arange(h, dtype=F32)[:, None]; cy_full = np.interp(np.arange(w), xs, cyl)[None, :]
    gloss = np.clip(1 - (yy - (cy_full - th * 0.55)) / (th * 0.55), 0, 1) * (yy < cy_full)  # le haut du croissant brille
    col = col * (1 - gloss[..., None] * 0.55) + gloss[..., None] * 0.55
    ring = np.clip(cv2.dilate(m, np.ones((3, 3), np.uint8)) - m, 0, 1) * 0.9
    glow = np.clip(cv2.GaussianBlur(m, (0, 0), 4 * k) * 0.8, 0, 1)
    P = np.zeros((h, w, 3), F32); A = np.zeros((h, w), F32)
    P, A = over(P, A, np.array([1.0, 0.75, 0.45], F32) * (glow * 0.45)[..., None], glow * 0.45)
    P, A = over(P, A, NAVY * ring[..., None], ring)
    P, A = over(P, A, col * m[..., None], m)
    L = Layer(P, A); L.pad = pad; L.xs, L.cy = xs, cyl; L.y_start = pad + rise + th
    _sw[key] = L
    return L


# ------------------------------------------------------------------------------------------------ titrage ------
def _glint(L, u, width=0.35):
    """un reflet blanc en biais qui traverse le remplissage du texte (u de 0 à 1)."""
    if L.fill is None or u <= 0 or u >= 1: return None
    h, w = L.a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(F32)
    pos = -0.3 * w + u * 1.6 * w
    band = np.exp(-(((xx + yy * 0.45) - pos) / (width * h)) ** 2)
    return band * L.fill * 0.9

def _moving(L, dx_px, alpha=1.0):
    """flou de mouvement horizontal proportionnel à la vitesse (le texte qui glisse)."""
    k = int(abs(dx_px)) | 1
    if k < 3: return L
    k = min(k, 151)
    return Layer(cv2.blur(L.rgb, (k, 1)), cv2.blur(L.a, (k, 1)), L.fill)

def title(frame, t, a, b, lab, tit, x=None, y=None):
    """le titrage Y2K, visible de a à b (au moins 2 s) : entrée sur ~0,8 s, sortie sur les 0,6 dernières secondes.
    Par défaut en bas à gauche (repère 768 x 576 : cochon centré en x = 74, pattes à y = 462) ; x, y : coin du repère."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576)
    ti, to = t - a, t - (b - 0.6)
    px = (34 * k if x is None else x) + 40 * k; feet = (H - 114 * k) if y is None else y + 82 * k
    TL = text_layer(tit, 40 * k, "chrome"); LL = text_layer(lab.upper(), 12.5 * k, "label", tracking=0.20)
    x_txt = px + 54 * k
    y_tit = feet - 50 * k                                                               # haut des capitales du titre
    y_lab = y_tit - 7 * k - (LL.y1 - LL.y0)                                             # l'intitulé juste au-dessus
    # le swoosh, dessiné depuis les pattes du cochon jusqu'après la fin du titre
    SW = swoosh_layer(TL.adv + 92 * k, k)
    u = _eout((ti - 0.16) / 0.45) * (1 - _ease((to - 0.10) / 0.35))
    if u > 0:
        cut = int(SW.pad + u * (SW.w - 2 * SW.pad)) + SW.pad
        sub = Layer(SW.rgb[:, :cut], SW.a[:, :cut]); put(frame, sub, px - 10 * k - SW.pad, feet - 3 * k - SW.y_start)
    # l'intitulé : glisse depuis la gauche, s'en va vers la droite
    la = _ease((ti - 0.28) / 0.30) * (1 - _ease(to / 0.25))
    if la > 0:
        dx = (1 - _eout((ti - 0.28) / 0.30)) * -40 * k + _ein(to / 0.25) * 60 * k
        put(frame, LL, x_txt + 14 * k - LL.pad + dx, y_lab - LL.y0, la)
        put_sparkle(frame, x_txt + 4 * k + dx, y_lab + (LL.y1 - LL.y0) / 2, 6 * k * (0.75 + 0.25 * np.sin(t * 7)), la, warm=True)
    # le titre : arrive par la droite (flou de mouvement, léger dépassement), reflet, éclats ; repart vers la gauche
    if ti > 0.32 and to < 0.45:
        e = _back((ti - 0.32) / 0.42, 1.2); x_in = (1 - e) * (W * 0.55)
        v_in = abs((1 - _back((ti - 0.30) / 0.42, 1.2)) - (1 - e)) * W * 0.55 * 2.2
        x_out = -_ein(to / 0.40) * W * 0.8; v_out = abs(_ein((to + 0.02) / 0.40) - _ein(to / 0.40)) * W * 0.8 * 2.2
        L = _moving(TL, max(v_in, v_out))
        gl = _glint(TL, (ti - 0.85) / 0.55) if (v_in + v_out) < 2 else None
        al = 1 - _ease((to - 0.25) / 0.20)
        put(frame, L, x_txt - TL.pad + x_in + x_out, y_tit - TL.y0, al, add=gl)
        if (v_in + v_out) < 2 and to < 0:                                              # deux éclats qui scintillent sur le titre
            tw1 = max(0.0, np.sin(t * 5.3)) ** 3; tw2 = max(0.0, np.sin(t * 4.1 + 2.0)) ** 3
            put_sparkle(frame, x_txt + TL.adv * 0.94, y_tit + 2 * k, 9 * k * (0.4 + 0.6 * tw1), tw1)
            put_sparkle(frame, x_txt + TL.adv * 0.20, y_tit + (TL.y1 - TL.y0) * 0.85, 7 * k * (0.4 + 0.6 * tw2), tw2)
    # le cochon chrome : vrille + rebond, gerbe d'éclats, puis il tourne en trottinant ; repart en vrille
    s_in = _back(ti / 0.45); s_out = 1 - _ease((to - 0.25) / 0.35)
    if s_in > 0.02 and s_out > 0.02:
        ang = (1 - _eout(ti / 0.7)) * 4 * np.pi + 1.4 * ti + _ease((to - 0.25) / 0.35) * 3 * np.pi
        put_pig(frame, px, feet, k, ang, max(s_in * s_out, 0.02))
    if 0.25 < ti < 0.80:                                                               # la gerbe d'éclats à l'atterrissage
        u = (ti - 0.25) / 0.55
        for i in range(7):
            ang = i / 7 * 2 * np.pi + 0.4; r = (14 + 46 * _eout(u)) * k
            put_sparkle(frame, px + np.cos(ang) * r, feet - 30 * k + np.sin(ang) * r * 0.8, 7 * k * (1 - u), 1 - u, warm=i % 2 == 0)
    return frame

def name_tag(frame, t, a, b, lab, name, x, y):
    """un nom incrusté (sans cochon) : petite étiquette lumineuse + le nom en chrome, reflet à l'arrivée."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.4)
    NL = text_layer(name, 26 * k, "chrome"); LL = text_layer(lab.upper(), 12 * k, "label", tracking=0.20)
    al = _ease(ti / 0.25) * (1 - _ease(to / 0.4)); dy = (1 - _eout(ti / 0.35)) * 14 * k
    y_name = y + (LL.y1 - LL.y0) + 5 * k
    put(frame, LL, x - LL.pad, y - LL.y0 + dy, al)
    put(frame, NL, x - NL.pad, y_name - NL.y0 + dy, al, add=_glint(NL, (ti - 0.3) / 0.5))
    put_sparkle(frame, x + NL.adv + 9 * k, y_name + (NL.y1 - NL.y0) * 0.3 + dy, 6 * k * (0.6 + 0.4 * np.sin(t * 6)), al)
    return frame


# ------------------------------------------------------------------------------------------------ écran titre ---
def _rays(W, H, t, cx, cy, col=(0.55, 0.85, 1.0), n=14):
    yy, xx = np.mgrid[0:H, 0:W].astype(F32); ang = np.arctan2(yy - cy, xx - cx)
    r = np.hypot(xx - cx, yy - cy) / max(W, H)
    v = (0.5 + 0.5 * np.cos(ang * n + t * 0.6)) ** 6 * np.exp(-r * 2.2)
    return v[..., None] * np.array(col, F32)

_bg = {}
def card(frame, t, a, b, tit, sub="", bg=None):
    """écran titre plein cadre Y2K : fond (l'image figée floutée et bleuie, ou le ciel numérique de la chaîne), rayons qui
    tournent, titre en chrome qui arrive en zoom avec un éclair, son reflet au sol, reflet qui passe, éclats, sous-titre."""
    if t < a or t > b: return frame
    H, W = frame.shape[:2]; k = min(W / 768, H / 576); ti, to = t - a, t - (b - 0.45)
    src = frame if bg is None else bg
    if bg is None or bg is True:
        key = (W, H)
        if key not in _bg:
            yy = np.linspace(0, 1, H, dtype=F32)[:, None, None]
            _bg[key] = (np.array([0.02, 0.05, 0.22], F32) * (1 - yy) + np.array([0.01, 0.01, 0.05], F32) * yy) * np.ones((1, W, 1), F32)
        base = _bg[key].copy()
    else:
        small = cv2.resize(src, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        base = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (W, H), interpolation=cv2.INTER_LINEAR).astype(F32) / 255
        base = base * 0.45 * np.array([0.7, 0.85, 1.2], F32)
    base = base + _rays(W, H, t, W / 2, H * 0.45) * 0.35
    fade = _ease(ti / 0.2) * (1 - _ease(to / 0.45))
    out = (frame.astype(F32) / 255) * (1 - fade) + np.clip(base, 0, 1) * fade
    out = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    TL = text_layer(tit, 78 * k, "chrome")
    if TL.adv > W * 0.86: TL = text_layer(tit, 78 * k * W * 0.86 / TL.adv, "chrome")
    sc = 1 + 0.45 * (1 - _eout((ti - 0.15) / 0.45)); al = _ease((ti - 0.15) / 0.25) * (1 - _ease(to / 0.35))
    L = TL
    if abs(sc - 1) > 0.01:
        w, h = int(TL.w * sc), int(TL.h * sc); L = Layer(cv2.resize(TL.rgb, (w, h)), cv2.resize(TL.a, (w, h)), cv2.resize(TL.fill, (w, h)))
    cx, cy = W / 2, H * 0.47
    x0, y0 = cx - L.w / 2, cy - (TL.y0 + TL.y1) / 2 * sc
    # le reflet au sol : le titre retourné, qui s'efface vers le bas
    ref = Layer(L.rgb[::-1].copy(), L.a[::-1].copy())
    fadev = np.clip(1 - (np.arange(ref.h) - (ref.h - 1 - TL.y1 * sc)) / ((TL.y1 - TL.y0) * sc * 0.9), 0, 1).astype(F32) ** 1.6
    ref.rgb *= fadev[:, None, None] * 0.35; ref.a *= fadev[:, None] * 0.35
    ys1 = TL.y1 * sc; put(out, ref, x0, (y0 + ys1 + 4 * k) - (L.h - 1 - ys1), al)
    put(out, L, x0, y0, al, add=_glint(L, (ti - 0.75) / 0.6))
    if 0.15 < ti < 0.45:                                                                # éclair d'arrivée
        f = 1 - (ti - 0.15) / 0.30; out = np.clip(out.astype(F32) + 255 * 0.55 * f ** 2, 0, 255).astype(np.uint8)
    if sub:
        SL = text_layer(sub.upper(), 14 * k, "label", tracking=0.35); sa = _ease((ti - 0.55) / 0.3) * (1 - _ease(to / 0.3))
        put(out, SL, cx - SL.adv / 2 - SL.pad, cy + 112 * k - SL.y0, sa)
        for sgn in (-1, 1): put_sparkle(out, cx + sgn * (SL.adv / 2 + 18 * k), cy + 112 * k + (SL.y1 - SL.y0) / 2, 7 * k, sa, warm=True)
    for i, (fx, fy, ph) in enumerate([(0.18, 0.30, 0.0), (0.84, 0.26, 1.7), (0.74, 0.70, 3.1), (0.24, 0.72, 4.4), (0.52, 0.18, 2.4)]):
        tw = max(0.0, np.sin(t * 3.1 + ph)) ** 4 * al
        put_sparkle(out, W * fx, H * fy, 12 * k * (0.5 + 0.5 * tw), tw, warm=i % 2 == 1)
    frame[:] = out
    return frame
