"""Le logo Canal Pork en haut à droite, version 2004 (le pendant de pork_look.logo_layer du rendu VHS).
Le même logo (logo_canal.png), traité comme les logos de chaîne des années 2000 : reflet glossy sur le haut des lettres et
de la pastille, légère lueur, ombre douce ; toutes les 14 s un REFLET le traverse en biais et un éclat ✦ s'allume sur la
couronne. Au début de l'émission, il apparaît avec un petit « pop » (t_in).

    bug(frame, t, t_in=0.0)          # pose le logo sur frame (RGB uint8, toute taille ; 300 px de large en 1440 x 1080)
"""
import os, numpy as np, cv2
from PIL import Image
import y2k_titles as T

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "habillage-canal-pork", "logo_canal.png")
F32 = np.float32
_L = {}

def _layer(W, H):
    key = (W, H)
    if key in _L: return _L[key]
    k = W / 1440; lw = int(300 * k)
    im = Image.open(LOGO).convert("RGBA"); im = im.crop(im.getbbox())
    lh = int(im.height * lw / im.width); im = im.resize((lw, lh), Image.LANCZOS)
    a = np.array(im).astype(F32) / 255; rgb, al = a[..., :3], a[..., 3]
    pad = int(14 * k)
    rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); al = cv2.copyMakeBorder(al, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    h, w = al.shape
    yy = np.arange(h, dtype=F32)[:, None] / h
    gloss = np.clip(1 - (yy - 0.18) / 0.30, 0, 1) * (yy > 0.12) * 0.30                           # le reflet glossy sur le haut
    rgb = rgb * (1 - gloss[..., None]) + gloss[..., None]
    glow = np.clip(cv2.GaussianBlur(al, (0, 0), 6 * k) * 0.55, 0, 1)
    shad = np.clip(cv2.GaussianBlur(np.roll(np.roll(al, int(3 * k), 0), int(2 * k), 1), (0, 0), 3 * k) * 0.45, 0, 1)
    P = np.zeros((h, w, 3), F32); A = np.zeros((h, w), F32)
    P, A = T.over(P, A, np.zeros_like(P), shad)
    P, A = T.over(P, A, np.array([1.0, 0.92, 0.75], F32) * (glow * 0.35)[..., None], glow * 0.35)
    P, A = T.over(P, A, rgb * al[..., None], al)
    L = T.Layer(P * 0.94, A * 0.94, al)
    L.x, L.y = W - lw - int(0.035 * W) - pad, int(0.05 * H) - pad
    L.crown = (L.x + pad + lw * 0.535, L.y + pad + lh * 0.16)                                  # la couronne, au-dessus de la pastille
    _L[key] = L
    return L

def bug(frame, t, t_in=0.0, period=14.0):
    H, W = frame.shape[:2]; L = _layer(W, H); k = W / 1440
    ti = t - t_in
    if ti < 0: return frame
    sc = T._back(ti / 0.45) if ti < 0.6 else 1.0
    ph = ((t - t_in - 2.0) % period) / 0.7                                                       # le reflet qui passe
    gl = None
    if 0 < ph < 1:
        h, w = L.a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(F32)
        pos = -0.2 * w + ph * 1.4 * w
        gl = np.exp(-(((xx + yy * 0.6) - pos) / (0.10 * w)) ** 2) * L.fill * 0.85
    if abs(sc - 1) > 0.01:
        w, h = max(int(L.w * sc), 1), max(int(L.h * sc), 1)
        S = T.Layer(cv2.resize(L.rgb, (w, h)), cv2.resize(L.a, (w, h)))
        T.put(frame, S, L.x + (L.w - w) / 2, L.y + (L.h - h) / 2)
    else:
        T.put(frame, L, L.x, L.y, add=gl)
    if 0.45 < ph < 1.25:                                                                          # éclat sur la couronne au passage du reflet
        u = (ph - 0.45) / 0.8; T.put_sparkle(frame, L.crown[0], L.crown[1], 16 * k * np.sin(np.pi * u), np.sin(np.pi * u), warm=True)
    if ti < 0.5: T.put_sparkle(frame, L.crown[0], L.crown[1], 20 * k * (1 - ti / 0.5), 1 - ti / 0.5, warm=True)
    return frame
