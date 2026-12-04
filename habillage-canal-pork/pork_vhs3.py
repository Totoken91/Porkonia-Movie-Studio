"""Porko Effect v3 : le v2, avec en plus toute la chaîne télé simulée dans le domaine du signal.

Le v2 simule la cassette. Le v3 simule aussi ce qui arrive avant et après elle :
  l'émission    : l'image part en vrai signal PAL composite (sous-porteuse couleur 4,43 MHz modulée en quadrature,
                  283,7516 cycles par ligne, composante V inversée une ligne sur deux, séquence de 4 images) ;
  le magnéto    : il sépare ce signal comme un vrai VHS, luma filtrée vers 3 MHz (il y reste un peu de sous-porteuse :
                  les points qui grouillent sur les couleurs vives), chroma prise par un passe-bande autour de 4,43 MHz
                  (qui emporte les détails fins de la luma : ils ressortent en arcs-en-ciel, le 'cross-colour') ;
  la lecture    : démodulation avec l'erreur de phase de la bande ligne par ligne, ligne à retard PAL (moyenne de deux
                  lignes de la même trame), bande passante 'colour-under' qui bave vers la droite.
En plus : les couleurs vives grouillent (le niveau de chroma varie le long de la bande), les objets clairs laissent
une légère traînée sombre vers la droite, la bande 'vit' (grain, bruit de couleur et flottement du haut de l'image
varient lentement, avec de petites averses de drop-outs).
Depuis le 15 nov. 2026 (demandes de Kenny) : plus d'affichage AUTO TRACKING, et le pli de bande est adouci (CREASE_K). Tout le reste (trames entrelacées, netteté du magnéto, incidents de bande, erreurs de base de temps,
commutation de têtes, niveaux, affichage PLAY/SP/compteur) est le code du v2, inchangé.

Usage : comme vhs2 :  vhs3(rgb_uint8, t_seconds, frame_index, out_wh=(W, H)) ; appeler dans l'ordre des images.
        colour=0 coupe la couleur (télé sans signal : neige en noir et blanc, comme un 'colour killer').
Les incidents de bande se règlent toujours dans pork_vhs2.TRACKING / pork_vhs2.CREASE.
"""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import sys, numpy as np, cv2
from scipy.signal import lfilter
from scipy import fft as sfft
from PIL import Image, ImageDraw
sys.path.insert(0, HAB)
import pork_vhs2 as v2

SD = 576
F32 = np.float32
XC = 0.8        # cross-colour: 1 = what the physics gives (version douce validée par Kenny le 15 nov. 2026 ; 1.5 avant)
DC = 0.3        # subcarrier left in the luma (dot crawl): 1 = what the filters give (0.55 avant le 15 nov. 2026)
CREASE_K = 0.4   # force du pli de bande : 1 = le pli d'origine, que Kenny trouvait « trop puissant » (15 nov. 2026)
OSD_UNTIL = 8.4  # PLAY / SP / compteur seulement au début de la bande : l'intro de 5,4 s puis 3 s d'émission (15 nov. 2026)
_st = {}


def _get(sh, sw):
    k = (sh, sw)
    if k not in _st:
        gx, gy = np.meshgrid(np.arange(sw, dtype=F32), np.arange(sh, dtype=F32))
        fc = 230.548 / sw                                   # subcarrier cycles per pixel (4.43361875 MHz x 52 us active line)
        L = np.arange(sh)
        carr = []
        for F in range(4):                                  # the PAL sequence repeats every 4 frames
            nline = F * 625 + np.where(L % 2 == 1, 313, 0) + L // 2
            tline = F * 625 + np.where(L % 2 == 1, 312.5, 0.0) + L // 2
            ph = 2 * np.pi * (((283.7516 * tline) % 1.0)[:, None] + fc * gx.astype(np.float64))
            sgn = np.where(nline % 2 == 0, 1.0, -1.0)
            carr.append((np.sin(ph).astype(F32), (sgn[:, None] * np.cos(ph)).astype(F32), sgn.astype(F32)))
        f = sfft.rfftfreq(sw)
        bp = np.exp(-0.5 * ((f - fc) / 0.040) ** 2).astype(F32)   # the deck's chroma band-pass
        _st[k] = dict(gx=gx, gy=gy, prev=None, carr=carr, bp=bp, font=v2._get(sh, sw)["font"])
    return _st[k]


def vhs3(img_rgb, t, fi, osd=True, out_wh=None, colour=1.0):
    H, W = img_rgb.shape[:2]
    sc = SD / min(H, W)
    sh, sw = int(round(H * sc)), int(round(W * sc))
    s = max(sw / 768.0, 0.75)
    C = _get(sh, sw)
    rs = np.random.default_rng(fi * 7919 + 13)
    yy = np.arange(sh, dtype=F32)

    # ---- 576 lines, interlaced: the second field comes from the previous frame
    cur = (img_rgb if (sh, sw) == (H, W) else cv2.resize(img_rgb, (sw, sh), interpolation=cv2.INTER_AREA)).astype(F32) / 255.0
    x = cur.copy()
    if C["prev"] is not None:
        x[1::2] = C["prev"][1::2]
    C["prev"] = cur

    R, G, B = x[..., 0], x[..., 1], x[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    U = 0.492 * (B - Y)
    V = 0.877 * (R - Y)

    e, band_c = v2._tracking_env(t)
    g = CREASE_K if v2._crease(t) else 0.0
    # the tape is alive: slow drifts of the noise floor, of the colour noise, of the flagging at the top; dropout showers
    nz = 1 + 0.30 * np.sin(0.37 * t + 1.3) * np.sin(0.13 * t + 0.4) + 0.15 * np.sin(1.9 * t + 2.0)
    cz = 1 + 0.50 * np.sin(0.23 * t + 2.1) * np.sin(0.09 * t + 0.3)
    flag = max(0.15, 1 + 0.7 * np.sin(0.41 * t + 0.7) + 0.4 * np.sin(1.3 * t))
    shower = 7.0 if np.sin(0.53 * t + 0.2) * np.sin(0.19 * t + 1.7) > 0.8 else 0.0

    # ---- the broadcast: composite PAL (luma to ~5 MHz, chroma to ~1.3 MHz, quadrature-modulated on the subcarrier)
    Yb = cv2.GaussianBlur(Y, (0, 0), sigmaX=0.55 * s, sigmaY=0.3)
    cs, cc, sgn = C["carr"][(fi // 2) % 4]
    Cm = cv2.GaussianBlur(U, (0, 0), sigmaX=1.5 * s, sigmaY=0.3) * cs + cv2.GaussianBlur(V, (0, 0), sigmaX=1.5 * s, sigmaY=0.3) * cc

    # ---- the deck records. Luma: ~3 MHz low-pass on the composite (a trace of subcarrier survives), then at playback
    #      the sharpness circuit (halos + ringing trailing right of edges)
    Y = cv2.GaussianBlur(Yb + DC * Cm, (0, 0), sigmaX=0.95 * s, sigmaY=0.35)
    hp = Y - cv2.GaussianBlur(Y, (0, 0), sigmaX=3.2 * s, sigmaY=0.1)
    r, th = 0.70, 2 * np.pi / (6.5 * s)
    ring = lfilter([1.0], [1.0, -2 * r * np.cos(th), r * r], hp, axis=1).astype(F32)
    Y = Y + 0.42 * hp + 0.07 * ring
    #      streaking: the FM channel recovers slowly after a long bright stretch -> a faint dark trail to its right
    Y -= 0.07 * lfilter([0.008], [1, -0.992 ** (1 / s)], Y - Y.mean(1, keepdims=True), axis=1).astype(F32)

    #      Chroma: band-pass around the subcarrier. Fine luma detail sits in that band too and is recorded as colour.
    Cb = sfft.irfft(sfft.rfft(Cm + XC * Yb, axis=1) * C["bp"], n=sw, axis=1).astype(F32)

    # ---- playback: demodulation, with the tape's line-by-line chroma phase and level flutter; PAL delay line
    U = 2 * Cb * cs
    V = 2 * Cb * cc
    eps = (rs.normal(0, 0.05 + 0.5 * e + 0.6 * g, sh)).astype(F32)
    ce, se = np.cos(eps)[:, None], (sgn * np.sin(eps))[:, None]
    gain = (1 + rs.normal(0, 0.035, sh)).astype(F32)[:, None]
    U, V = (U * ce - V * se) * gain, (U * se + V * ce) * gain
    U = 0.5 * (U + np.roll(U, 2, 0)); V = 0.5 * (V + np.roll(V, 2, 0))        # same field: two lines apart
    #      colour-under is ~500 kHz wide -> heavy smear to the right, delayed against the luma
    a1 = 0.80 ** (1 / s); a2 = 0.55 ** (1 / s)
    U = lfilter([1 - a1], [1, -a1], U, axis=1); V = lfilter([1 - a1], [1, -a1], V, axis=1)
    U = lfilter([1 - a2], [1, -a2], U, axis=1).astype(F32); V = lfilter([1 - a2], [1, -a2], V, axis=1).astype(F32)
    kx = int(2 * round(3 * s) + 1)
    U = cv2.GaussianBlur(U, (kx, 1), 1.0 * s); V = cv2.GaussianBlur(V, (kx, 1), 1.0 * s)   # removes what is left at twice the subcarrier
    cd = int(round(2.5 * s)); U = np.roll(U, cd, 1); V = np.roll(V, cd, 1)
    cn = rs.standard_normal((2, (sh + 1) // 2, sw)).astype(F32)
    cn = lfilter([0.08], [1, -0.92], cn, axis=2).astype(F32) * 4.9
    cn = np.repeat(cn, 2, axis=1)[:, :sh]
    dark = np.clip(1.0 - Y * 1.4, 0.25, 1.0)
    U = U * (1 + cn[0] * 0.06 * cz) + cn[0] * 0.018 * dark * cz        # saturated colours crawl; dark areas get colour noise
    V = V * (1 + cn[1] * 0.06 * cz) + cn[1] * 0.018 * dark * cz
    hue = np.deg2rad(2.0 + 1.6 * np.sin(t * 0.23) + 0.7 * np.sin(t * 1.07))
    sat = 1.08 * colour
    U, V = (U * np.cos(hue) - V * np.sin(hue)) * sat, (U * np.sin(hue) + V * np.cos(hue)) * sat

    # ---- from here on: the v2 tape, unchanged (plus the slow drifts above)
    n = rs.standard_normal((sh, sw)).astype(F32)
    n = cv2.blur(n, (max(2, int(3 * s)), 1)) * 1.5
    Y += n * (0.012 + 0.010 * np.clip(1 - Y, 0, 1)) * nz
    for _ in range(rs.poisson(14 + 260 * e + 200 * g)):
        y0 = rs.integers(0, sh); x0 = rs.integers(0, sw); L = int(rs.integers(2, 10) * s)
        Y[y0, x0:x0 + L] += rs.uniform(0.15, 0.55)

    shift = rs.normal(0, 0.32 * s, sh).astype(F32)
    if e > 0:
        yc = (band_c + 0.025 * np.sin(t * 1.9) + 0.01 * rs.normal()) * sh
        bh = (0.03 + 0.035 * e) * sh
        wb = np.exp(-((yy - yc) / bh) ** 2).astype(F32)
        tear = rs.uniform(4, 42, sh).astype(F32) * (rs.random(sh) > 0.35)
        shift += wb * e * tear * s + e * rs.normal(0, 0.9 * s, sh).astype(F32)
        streak = (rs.random((sh, sw)) > 0.975).astype(F32)
        streak = cv2.blur(streak, (int(14 * s), 1)) * 5.0
        band = wb[:, None] * e
        Y = Y * (1 - 0.45 * band) + band * (0.25 + 0.6 * np.clip(streak, 0, 1) + 0.12 * n)
        U *= 1 - 0.85 * band; V *= 1 - 0.85 * band

    if g:
        yc = rs.uniform(0.25, 0.75) * sh; bh = rs.uniform(0.08, 0.18) * sh
        wc = np.exp(-((yy - yc) / bh) ** 4).astype(F32) * g      # g = CREASE_K : tout le pli s'adoucit avec lui
        shift += wc * (rs.normal(0, 9 * s, sh).astype(F32) * (rs.random(sh) > 0.4)
                       + (18 * s * np.sin(yy / rs.uniform(6, 18) + rs.uniform(0, 6))).astype(F32))
        shift += rs.normal(0, 1.2 * s * g, sh).astype(F32)
        slip = int(round(int(rs.integers(-10, 10)) * g))
        Y, U, V = np.roll(Y, slip, 0), np.roll(U, slip, 0), np.roll(V, slip, 0)
        b = wc[:, None]
        stripes = (rs.random(sh) > 0.8).astype(F32)[:, None] * b
        U = U * (1 - 0.8 * b) + 0.05 * stripes * np.sin(C["gx"] / (4 * s) + fi)
        V = V * (1 - 0.8 * b) + 0.05 * stripes * np.cos(C["gx"] / (6 * s) - fi)
        st = cv2.blur(rs.standard_normal((sh, sw)).astype(F32), (int(30 * s), 1)) * 3.5
        Y = Y * (1 - 0.45 * b) + b * (0.22 + 0.22 * np.clip(st, -0.6, 1.2))

    for _ in range(rs.poisson(1.1 + shower + 4 * e + 35 * g)):
        y0 = int(rs.integers(0, sh - 2)); x0 = int(rs.integers(0, sw - 8)); L = int(rs.integers(6, 150) * s)
        x1 = min(sw, x0 + L); m_ = x1 - x0
        tail = np.exp(-np.arange(m_, dtype=F32) / (m_ * 0.35 + 1))
        v = rs.uniform(0.6, 1.0) if rs.random() < 0.75 else 0.03
        for y in ([y0, y0 + 1] if rs.random() < 0.5 else [y0]):
            Y[y, x0:x1] = Y[y, x0:x1] * (1 - tail) + v * tail + rs.normal(0, 0.04, m_).astype(F32) * tail
            U[y, x0:x1] *= 1 - tail; V[y, x0:x1] *= 1 - tail

    shift += (0.85 * s * np.sin(yy / 19.0 + t * 2.3) * (0.55 + 0.45 * np.sin(t * 0.61))).astype(F32)
    shift += (0.5 * s * np.sin(yy / 71.0 - t * 0.9)).astype(F32)
    ntop = max(4, int(sh * 0.022)); shift[:ntop] += (np.linspace(1, 0, ntop) ** 2 * 6 * s * flag).astype(F32)
    nhs = max(5, int(sh * 0.017)); ramp = np.linspace(0, 1, nhs).astype(F32)
    shift[-nhs:] += (5 + 24 * ramp) * s + rs.normal(0, 1.5 * s, nhs).astype(F32)
    if rs.random() < 0.02:
        shift += rs.normal(0, 2.5 * s)
    ml, mr = int(9 * s), int(7 * s)
    for P in (Y, U, V):
        P[:, :ml] = 0; P[:, sw - mr:] = 0
    mapx = C["gx"] - shift[:, None]
    Y = cv2.remap(Y, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    U = cv2.remap(U, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    V = cv2.remap(V, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    hs0 = sh - nhs
    Y[hs0:hs0 + 1] = np.clip(Y[hs0:hs0 + 1] + 0.35 + rs.normal(0, 0.15, (1, sw)).astype(F32), 0, 1.1)
    Y[hs0:] += rs.normal(0, 0.06, (nhs, sw)).astype(F32)
    if rs.random() < 0.6:
        Y[:2] *= 0.3

    Y *= 1 + 0.012 * np.sin(t * 1.9) + 0.008 * np.sin(t * 0.43 + 1)
    Y += 0.30 * cv2.GaussianBlur(np.clip(Y - 0.72, 0, None), (0, 0), 5 * s)
    Y = np.where(Y > 0.88, 0.88 + (Y - 0.88) * 0.5, Y)
    Y = 0.03 + Y * 0.95

    R = Y + V / 0.877; Bc = Y + U / 0.492; G = (Y - 0.299 * R - 0.114 * Bc) / 0.587
    out = np.stack([R * 1.03, G, Bc * 0.94], -1)
    out = out * 0.965 + np.roll(out, int(13 * s), 1) * 0.035
    out = (np.clip(out, 0, 1) * 255).astype(np.uint8)

    if osd:
        if t < OSD_UNTIL: out = v2._osd(out, t, C["font"], s)   # PLAY / SP / compteur : seulement au début de la bande
        # plus d'affichage AUTO TRACKING pendant les décrochages (retiré à la demande de Kenny le 15 nov. 2026)
    return cv2.resize(out, out_wh or (W, H), interpolation=cv2.INTER_CUBIC)
