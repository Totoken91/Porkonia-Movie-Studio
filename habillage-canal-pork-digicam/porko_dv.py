"""Porko DV : filtre « caméscope Mini-DV 2004 » (le look Y2K qui remplace le Porko Effect VHS pour les clips années 2000).

Ce qu'il simule, dans l'ordre où ça arrive dans un vrai caméscope DV grand public (capteur CCD 1/6", DV25) :
  objectif      : petite aberration chromatique sur les bords, léger vignetage ;
  capteur CCD   : exposition auto qui se recale à chaque début de prise, balance des blancs qui dérive puis se cale,
                  blancs écrêtés durs (numérique, pas le doux de la cassette), « smear » vertical sur les lumières fortes,
                  bruit de gain la nuit (grain + taches de couleur), obturation lente la nuit (traînées fantômes) ;
  traitement    : netteté du caméscope (halos blancs autour des contours), couleurs saturées, chaudes le jour,
                  verdâtres et sales dans les noirs la nuit ;
  compression   : DV25 = DCT 8x8 intra-image avec chroma 4:2:0 (en PAL) -> moustiques autour des contours, blocs sur le
                  bruit et les détails fins ; on passe vraiment par un codage DCT (JPEG, même principe que le DV) ;
  bande DV      : erreurs numériques = mosaïque de blocs (tuiles figées de l'image d'avant, blocs vert/rose, blocs
                  décalés), pas de neige ni de tracking : c'est du numérique.
Tout se fait en 768x576 (PAL carré 4:3), sortie agrandie ensuite.
  dv(img, fi, gain=0, ae=1.0, wb=(1,1,1), ghost=0.0) -> uint8 RGB 768x576
  mosaic(img, prev, s, rng) -> erreurs de bande DV (s de 0 à 1)
"""
import numpy as np, cv2

W, H = 768, 576
F32 = np.float32
_bank = {}


def _init():
    if _bank: return
    rng = np.random.default_rng(2004)
    nl, nc = [], []
    for _ in range(24):
        n = rng.standard_normal((H, W)).astype(F32)
        n = cv2.GaussianBlur(n, (0, 0), 0.6) * 1.6                     # grain capteur, un peu plus gros que le pixel
        nl.append(n)
        c = rng.standard_normal((H // 2, W // 2, 2)).astype(F32)
        c = cv2.GaussianBlur(c, (0, 0), 1.3) * 3.2                     # taches de couleur (chroma basse définition)
        nc.append(cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR))
    _bank["nl"], _bank["nc"] = nl, nc
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    _bank["vig"] = (1 - 0.16 * r2 ** 1.3).astype(F32)[..., None]
    k = 0.0045                                                         # aberration chromatique : R un peu plus grand, B plus petit
    _bank["mr"] = np.float32([[1 + k, 0, -k * W / 2], [0, 1 + k, -k * H / 2]])
    _bank["mb"] = np.float32([[1 - k, 0, k * W / 2], [0, 1 - k, k * H / 2]])
    _bank["prev"] = None


def dv(img, fi, gain=0.0, ae=1.0, wb=(1.0, 1.0, 1.0), ghost=0.0, q=None):
    """img : uint8 RGB 768x576. gain : 0 (plein jour) à 1 (nuit, gain à fond). ae : exposition (1 = calée)."""
    _init()
    if ghost > 0 and _bank["prev"] is not None:                          # obturation lente : l'image d'avant traîne
        img = cv2.addWeighted(img, 1 - ghost, _bank["prev"], ghost, 0)
    _bank["prev"] = img
    hot = img.min(2) >= 252                                               # vraies sources de lumière (lampes, phares, soleil)
    f = img.astype(F32) * (1 / 255)
    f[..., 0] = cv2.warpAffine(f[..., 0], _bank["mr"], (W, H), borderMode=cv2.BORDER_REFLECT)
    f[..., 2] = cv2.warpAffine(f[..., 2], _bank["mb"], (W, H), borderMode=cv2.BORDER_REFLECT)

    # --- capteur : exposition, balance des blancs, gain
    Y = f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114
    g = gain
    expo = ae * (1.0 + 0.55 * g)                                          # la nuit, le caméscope pousse le gain
    f = f * F32(expo)
    sh = np.clip(1 - Y * 2.2, 0, 1)[..., None]                            # ombres
    if g > 0:
        f = f + sh * F32(0.035 * g) * np.array([-0.4, 1.0, 0.35], F32)     # noirs verdâtres / cyan de la nuit
        f = f - F32(0.025 * g)                                            # noirs un peu bouchés
    warm = 1 - g
    f = f * (np.array(wb, F32) * np.array([1 + 0.035 * warm, 1.0, 1 - 0.045 * warm], F32))
    Y = f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114
    sat = 1.16 - 0.30 * g
    f = Y[..., None] + (f - Y[..., None]) * F32(sat)
    f = (f - 0.5) * F32(1.07) + 0.47

    # --- bruit du capteur (après le gain, donc plus fort la nuit)
    nl = _bank["nl"][fi % 24]; nc = _bank["nc"][(fi * 7) % 24]
    f = f + (nl * F32(0.010 + 0.040 * g))[..., None]
    a = F32(0.006 + 0.040 * g)
    f[..., 0] += nc[..., 0] * a; f[..., 2] += nc[..., 1] * a; f[..., 1] -= (nc[..., 0] + nc[..., 1]) * a * 0.3

    # --- netteté du caméscope : halos blancs autour des contours
    f = cv2.addWeighted(f, 1.9, cv2.GaussianBlur(f, (0, 0), 1.15), -0.9, 0)

    # --- smear du CCD : les lumières qui saturent laissent une traînée verticale sur toute la hauteur
    col = hot.mean(0).astype(F32)
    col = np.where(col > 0.25, 0, col)                                  # un ciel entier blanc : l'expo l'aurait géré, pas de smear
    if col.max() > 0.003:
        col = cv2.GaussianBlur(col[None, :], (0, 0), 1.0)[0]
        f = f + (np.clip(col * 2.2, 0, 0.30)[None, :, None] * np.array([1.0, 0.82, 0.92], F32) * F32(0.5 + 0.5 * g))

    f = f * _bank["vig"]
    u8 = np.clip(f * 255, 0, 255).astype(np.uint8)                         # écrêtage dur du numérique

    # --- compression DV25 : DCT 8x8 intra-image, chroma 4:2:0
    if q is None: q = int(74 - 18 * g)
    ok, buf = cv2.imencode(".jpg", u8[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)[..., ::-1].copy()


def mosaic(img, prev, s, rng, tint=True):
    """erreurs de bande DV : tuiles 16x16 figées (image d'avant), décalées, moyennées ou teintées vert/rose."""
    if s <= 0: return img
    out = img.copy(); B = 16; by, bx = H // B, W // B
    if prev is None: prev = img
    rows = rng.random(by) < (0.15 + 0.6 * s)                                # les erreurs tombent par rangées de macroblocs
    for r in np.nonzero(rows)[0]:
        y0 = r * B
        x_start = int(rng.integers(0, bx)); n = int(rng.integers(2, max(3, int(bx * (0.2 + 0.8 * s)))))
        mode = rng.random()
        xs, xe = x_start * B, min(W, (x_start + n) * B)
        if mode < 0.40:                                                   # tuiles figées de l'image d'avant
            out[y0:y0 + B, xs:xe] = prev[y0:y0 + B, xs:xe]
        elif mode < 0.65:                                                 # blocs moyennés (pavés)
            blk = out[y0:y0 + B, xs:xe].reshape(B, -1, B, 3).mean((0, 2)).astype(np.uint8)
            out[y0:y0 + B, xs:xe] = np.repeat(blk[None], B, 0).repeat(B, 1)[:, :xe - xs]
        elif mode < 0.85:                                                 # rangée décalée
            sh = int(rng.integers(-6, 7)) * B
            out[y0:y0 + B, xs:xe] = np.roll(out[y0:y0 + B], sh, 1)[:, xs:xe]
        elif tint:                                                        # blocs vert / rose typiques du DV
            c = np.array([40, 200, 60], np.uint8) if rng.random() < 0.5 else np.array([220, 60, 200], np.uint8)
            out[y0:y0 + B, xs:xe] = (out[y0:y0 + B, xs:xe] * 0.35 + c * 0.65).astype(np.uint8)
    return out
