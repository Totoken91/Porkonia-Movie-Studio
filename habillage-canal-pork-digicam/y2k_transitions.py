"""Transitions du rendu Canal Pork digicam (le pendant des effets de régie du rendu VHS : page, volet, mosaïque, iris...).
Chaque transition prend l'image qui part (A), l'image qui arrive (B), toutes deux RGB uint8 de même taille, et u de 0 à 1 ;
elle rend l'image du moment. Durée conseillée et bruitage entre parenthèses (digicam_sfx, à poser au début de la transition).

  declic(A, B, u)    l'APPAREIL PREND UNE PHOTO : l'obturateur noircit l'image, éclair blanc, B sort du blanc  (0,35 s ; shutter)
  lecture(A, B, u)   on FEUILLETTE les photos dans l'appareil : A file à gauche, B arrive de la droite           (0,40 s ; af_beep à -10 dB)
  zoom_num(A, B, u)  ZOOM NUMÉRIQUE : on plonge dans A jusqu'aux gros pixels, B en ressort                       (0,55 s ; zoom_motor)
  swoosh(A, B, u)    une TRAÎNÉE DE LUMIÈRE chrome balaie l'écran en biais et découvre B                        (0,45 s ; whoosh)
  bulle(A, B, u)     B apparaît dans une BULLE de verre qui grandit depuis le centre                            (0,55 s ; bloop + sparkle)
  etoile(A, B, u)    le volet ÉTOILE, ringard comme il faut, bordé d'éclats                                     (0,60 s ; sparkle)
Avec parcimonie : une coupe franche reste la règle ; une transition marque un changement de lieu, de moment ou de partie.
"""
import numpy as np, cv2
import y2k_titles as T

F32 = np.float32
def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _mix(A, B, m):
    """mélange A et B selon un masque m (H x W, 0 = A, 1 = B)."""
    m = m[..., None].astype(F32); return (A * (1 - m) + B * m).astype(np.uint8)

def declic(A, B, u):
    if u < 0.10: return (A.astype(F32) * (1 - u / 0.10) ** 1.5).astype(np.uint8)                 # l'obturateur se ferme
    if u < 0.17: return np.zeros_like(A)
    w = (1 - _cl((u - 0.17) / 0.83)) ** 2                                                           # éclair, B sort du blanc
    return np.clip(B.astype(F32) * (1 - w) + 255 * w, 0, 255).astype(np.uint8)

def lecture(A, B, u):
    H, W = A.shape[:2]; e = _ease(u); s = int(e * W); gap = max(int(W * 0.006), 2)
    out = np.zeros_like(A)
    if s < W: out[:, :W - s] = A[:, s:]
    if s > gap: out[:, W - s + gap:] = B[:, :s - gap]
    v = abs(np.sin(np.pi * u)); k = int(v * W * 0.05) | 1
    if k > 3: out = cv2.blur(out, (k, 1))
    return out

def _pixelate(img, b):
    H, W = img.shape[:2]; b = max(int(b), 1)
    if b <= 1: return img
    small = cv2.resize(img, (max(W // b, 1), max(H // b, 1)), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)

def _zoom(img, z):
    H, W = img.shape[:2]; M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT)

def zoom_num(A, B, u):
    H, W = A.shape[:2]
    if u < 0.5:
        v = u / 0.5; return _pixelate(_zoom(A, 1 + 3 * v ** 2), 1 + 30 * v ** 2 * W / 1440)
    v = 1 - (u - 0.5) / 0.5; return _pixelate(_zoom(B, 1 + 3 * v ** 2), 1 + 30 * v ** 2 * W / 1440)

_g = {}
def _grid(H, W):
    if (H, W) not in _g: yy, xx = np.mgrid[0:H, 0:W].astype(F32); _g[(H, W)] = (yy, xx)
    return _g[(H, W)]

def swoosh(A, B, u):
    H, W = A.shape[:2]; yy, xx = _grid(H, W); k = W / 1440
    p = -0.25 * W + _ease(u) * 1.5 * W
    d = (xx + (yy - H / 2) * 0.32) - p                                                              # distance à la traînée (en biais)
    out = _mix(A, B, (d < 0).astype(F32)).astype(F32) / 255
    core = np.exp(-(d / (22 * k)) ** 2); halo = np.exp(-(d / (150 * k)) ** 2)
    out += core[..., None] * np.array([1.0, 1.0, 1.0], F32) * 1.3 + halo[..., None] * np.array([0.25, 0.60, 1.0], F32) * 0.75
    edge = np.exp(-((d + 40 * k) / (14 * k)) ** 2) * 0.8                                            # liseré or derrière
    out += edge[..., None] * np.array([1.0, 0.72, 0.28], F32)
    out = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    cy = H * 0.5; cx = p
    T.put_sparkle(out, cx, cy, 70 * k * np.sin(np.pi * u), np.sin(np.pi * u))
    for i in range(8):
        tx = cx - (50 + i * 60) * k + (yy[0, 0] * 0); ty = cy + np.sin(i * 1.7 + u * 6) * 200 * k
        T.put_sparkle(out, tx - (ty - cy) * 0.32, ty, 26 * k * (1 - i / 8) * np.sin(np.pi * u), np.sin(np.pi * u) * (1 - i / 9), warm=i % 2 == 0)
    return out

def bulle(A, B, u):
    H, W = A.shape[:2]; yy, xx = _grid(H, W); k = W / 1440
    R = _ease(u) ** 1.2 * np.hypot(W, H) * 0.58; r = np.hypot(xx - W / 2, yy - H / 2)
    m = np.clip((R - r) / (3 * k), 0, 1)
    out = _mix(A, B, m).astype(F32) / 255
    if R > 2:
        ring = np.exp(-((r - R) / (6 * k)) ** 2); ang = np.arctan2(yy - H / 2, xx - W / 2) / (2 * np.pi)
        irid = np.stack([0.5 + 0.5 * np.cos(2 * np.pi * ang), 0.5 + 0.5 * np.cos(2 * np.pi * (ang + 0.33)), 0.5 + 0.5 * np.cos(2 * np.pi * (ang + 0.66))], -1)
        out += ring[..., None] * (0.6 + 0.4 * irid) * 0.9
        hl = np.exp(-(((xx - W / 2) + R * 0.45) ** 2 + ((yy - H / 2) + R * 0.55) ** 2) / (R * 0.18) ** 2) * (r < R) * 0.5
        out += hl[..., None]
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

def _star_mask(H, W, R, rot, k):
    n = 5; pts = []
    for i in range(2 * n):
        a = rot + i * np.pi / n; rad = R if i % 2 == 0 else R * 0.45
        pts.append((W / 2 + rad * np.sin(a), H / 2 - rad * np.cos(a)))
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255, lineType=cv2.LINE_AA)
    return m.astype(F32) / 255, pts

def etoile(A, B, u):
    H, W = A.shape[:2]; k = W / 1440
    R = _ease(u) ** 1.4 * np.hypot(W, H) * 1.25; m, pts = _star_mask(H, W, R, u * 0.6, k)
    out = _mix(A, B, m)
    if 0 < u < 0.95:
        for i, (x, y) in enumerate(pts[::2]):
            T.put_sparkle(out, x, y, 22 * k, 1.0, warm=i % 2 == 0)
    return out
