"""Channel Pork VHS v2 — tape playback emulated in the signal domain, not a filter on top of the picture.

Pipeline per frame (what a real VHS rip goes through):
  broadcast picture (with the channel bug) -> PAL SD 576 lines, interlaced fields
  -> Y/U/V split -> luma bandwidth limit + VCR "sharpness" peaking with ringing
  -> colour-under chroma: PAL delay-line vertical average, very low bandwidth smeared to the right, delayed vs luma,
     horizontal colour-noise streaks, slow hue drift
  -> time-base errors per line (jitter, edge wave, top flagging, head-switching skew at the bottom),
     jagged black blanking edges
  -> tape defects: streaky luma grain, sparse snow, oxide dropouts (white streaks with a tail),
     tracking-error episodes and tape creases at scheduled moments
  -> VCR levels (black setup, soft white clip, highlight bloom, AGC pumping), slight ghost
  -> VCR OSD (pixel font, overlaid by the deck) -> capture upscale to the output size.
Usage: frame = vhs2(rgb_uint8, t_seconds, frame_index). Call in order (keeps the previous field).
TRACKING / CREASE can be overridden: [(start, end, strength, band_centre_0to1)], [(time, n_frames)].
"""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import numpy as np, cv2
from scipy.signal import lfilter
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = _os.path.join(HAB, "vt323.woff")
SD = 576
F32 = np.float32


def _schedule(seed=11, dur=7200.0):
    rng = np.random.default_rng(seed)
    trk, t = [], rng.uniform(10, 22)
    while t < dur:
        d = rng.uniform(1.2, 3.0)
        trk.append((t, t + d, rng.uniform(0.5, 1.0), rng.uniform(0.55, 0.92)))
        t += d + rng.uniform(20, 45)
    cr, t = [], rng.uniform(6, 15)
    while t < dur:
        cr.append((t, int(rng.integers(2, 6))))
        t += rng.uniform(14, 35)
    return trk, cr


TRACKING, CREASE = _schedule()
_st = {}


def _get(sh, sw):
    k = (sh, sw)
    if k not in _st:
        gx, gy = np.meshgrid(np.arange(sw, dtype=F32), np.arange(sh, dtype=F32))
        _st[k] = dict(gx=gx, gy=gy, prev=None, font=ImageFont.truetype(FONT_PATH, int(min(sh, sw) * 0.058)))
    return _st[k]


def _tracking_env(t):
    for a, b, s, c in TRACKING:
        if a - 0.3 <= t <= b + 0.5:
            e = min(1.0, (t - a + 0.3) / 0.3) * min(1.0, (b + 0.5 - t) / 0.5)
            return max(e, 0.0) * s, c
    return 0.0, 0.8


def _crease(t):
    return any(0 <= t - a < n * 0.04 for a, n in CREASE)


def _osd(img, t, font, s):
    """VCR on-screen display, overlaid by the deck on top of the tape signal (so it stays crisp and blocky)."""
    pil = Image.fromarray(img)
    d = ImageDraw.Draw(pil)
    d.fontmode = "1"  # no anti-aliasing: blocky like a real OSD generator
    h, w = img.shape[:2]
    def txt(x, y, s_):
        d.text((x + 2, y + 2), s_, font=font, fill=(0, 0, 0))
        d.text((x, y), s_, font=font, fill=(236, 238, 236))
    m = int(w * 0.045)
    fs = font.size
    if int(t * 1.5) % 2 == 0:
        txt(m, h - int(h * 0.165), "PLAY")
        x0 = m + d.textlength("PLAY ", font=font); y0 = h - int(h * 0.165) + fs * 0.22; sz = fs * 0.5
        for dx, col in ((2, (0, 0, 0)), (0, (236, 238, 236))):
            d.polygon([(x0 + dx, y0 + dx), (x0 + dx, y0 + sz + dx), (x0 + sz * 0.9 + dx, y0 + sz / 2 + dx)], fill=col)
    txt(m, h - int(h * 0.105), "SP")
    sec = int(t)
    c = f"0:{sec // 60:02d}:{sec % 60:02d}"
    txt(w - m - d.textlength(c, font=font), h - int(h * 0.105), c)
    return np.array(pil)


def vhs2(img_rgb, t, fi, osd=True, out_wh=None):
    """out_wh: final (W, H) after the capture upscale; default = input size (pass SD frames + out_wh to save time)."""
    H, W = img_rgb.shape[:2]
    sc = SD / min(H, W)
    sh, sw = int(round(H * sc)), int(round(W * sc))
    s = max(sw / 768.0, 0.75)  # horizontal parameters are per line; tuned for a 768-wide PAL SD line
    C = _get(sh, sw)
    rs = np.random.default_rng(fi * 7919 + 13)
    yy = np.arange(sh, dtype=F32)

    # ---- PAL SD, interlaced: the second field comes from the previous frame (combing on motion, like a real rip)
    cur = cv2.resize(img_rgb, (sw, sh), interpolation=cv2.INTER_AREA).astype(F32) / 255.0
    x = cur.copy()
    if C["prev"] is not None:
        x[1::2] = C["prev"][1::2]
    C["prev"] = cur

    R, G, B = x[..., 0], x[..., 1], x[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    U = 0.492 * (B - Y)
    V = 0.877 * (R - Y)

    e, band_c = _tracking_env(t)
    g = _crease(t)

    # ---- luma: ~3 MHz bandwidth, then the deck's sharpness circuit (halos + ringing trailing right of edges)
    Y = cv2.GaussianBlur(Y, (0, 0), sigmaX=1.25 * s, sigmaY=0.45)
    hp = Y - cv2.GaussianBlur(Y, (0, 0), sigmaX=3.2 * s, sigmaY=0.1)
    r, th = 0.70, 2 * np.pi / (6.5 * s)
    ring = lfilter([1.0], [1.0, -2 * r * np.cos(th), r * r], hp, axis=1).astype(F32)
    Y = Y + 0.42 * hp + 0.07 * ring

    # ---- chroma: colour-under is ~500 kHz wide -> heavy smear to the right; PAL delay line averages two lines
    U = 0.5 * (U + np.roll(U, 1, 0)); V = 0.5 * (V + np.roll(V, 1, 0))
    a1 = 0.80 ** (1 / s); a2 = 0.55 ** (1 / s)
    U = lfilter([1 - a1], [1, -a1], U, axis=1); V = lfilter([1 - a1], [1, -a1], V, axis=1)
    U = lfilter([1 - a2], [1, -a2], U, axis=1).astype(F32); V = lfilter([1 - a2], [1, -a2], V, axis=1).astype(F32)
    cd = int(round(2.5 * s)); U = np.roll(U, cd, 1); V = np.roll(V, cd, 1)
    cn = rs.standard_normal((2, (sh + 1) // 2, sw)).astype(F32)
    cn = lfilter([0.08], [1, -0.92], cn, axis=2).astype(F32) * 4.9
    cn = np.repeat(cn, 2, axis=1)[:, :sh]
    dark = np.clip(1.0 - Y * 1.4, 0.25, 1.0)
    U += cn[0] * 0.028 * dark; V += cn[1] * 0.028 * dark
    hue = np.deg2rad(2.0 + 1.6 * np.sin(t * 0.23) + 0.7 * np.sin(t * 1.07))
    sat = 1.14
    U, V = (U * np.cos(hue) - V * np.sin(hue)) * sat, (U * np.sin(hue) + V * np.cos(hue)) * sat

    # ---- tape grain: horizontally streaky luma noise (bandwidth-limited), sparse snow
    n = rs.standard_normal((sh, sw)).astype(F32)
    n = cv2.blur(n, (max(2, int(3 * s)), 1)) * 1.5
    Y += n * (0.020 + 0.016 * np.clip(1 - Y, 0, 1))
    for _ in range(rs.poisson(14 + 260 * e + 200 * g)):
        y0 = rs.integers(0, sh); x0 = rs.integers(0, sw); L = int(rs.integers(2, 10) * s)
        Y[y0, x0:x0 + L] += rs.uniform(0.15, 0.55)

    # ---- tracking-error band (episodes): noise bar with torn lines and lost colour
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

    # ---- tape crease: a few frames of violent tearing, vertical slip, rainbow chroma
    if g:
        # the crease hits a band of the picture: torn, wavy lines, colour lost, a few lines with chroma stripes
        yc = rs.uniform(0.25, 0.75) * sh; bh = rs.uniform(0.08, 0.18) * sh
        wc = np.exp(-((yy - yc) / bh) ** 4).astype(F32)
        shift += wc * (rs.normal(0, 9 * s, sh).astype(F32) * (rs.random(sh) > 0.4)
                       + (18 * s * np.sin(yy / rs.uniform(6, 18) + rs.uniform(0, 6))).astype(F32))
        shift += rs.normal(0, 1.2 * s, sh).astype(F32)
        slip = int(rs.integers(-10, 10))  # vertical jump of the whole picture
        Y, U, V = np.roll(Y, slip, 0), np.roll(U, slip, 0), np.roll(V, slip, 0)
        b = wc[:, None]
        stripes = (rs.random(sh) > 0.8).astype(F32)[:, None] * b
        U = U * (1 - 0.8 * b) + 0.05 * stripes * np.sin(C["gx"] / (4 * s) + fi)
        V = V * (1 - 0.8 * b) + 0.05 * stripes * np.cos(C["gx"] / (6 * s) - fi)
        st = cv2.blur(rs.standard_normal((sh, sw)).astype(F32), (int(30 * s), 1)) * 3.5
        Y = Y * (1 - 0.45 * b) + b * (0.22 + 0.22 * np.clip(st, -0.6, 1.2))

    # ---- oxide dropouts: white (or black) streaks with a decaying tail, colour lost under them
    for _ in range(rs.poisson(1.1 + 4 * e + 35 * g)):
        y0 = int(rs.integers(0, sh - 2)); x0 = int(rs.integers(0, sw - 8)); L = int(rs.integers(6, 150) * s)
        x1 = min(sw, x0 + L); m_ = x1 - x0
        tail = np.exp(-np.arange(m_, dtype=F32) / (m_ * 0.35 + 1))
        v = rs.uniform(0.6, 1.0) if rs.random() < 0.75 else 0.03
        for y in ([y0, y0 + 1] if rs.random() < 0.5 else [y0]):
            Y[y, x0:x1] = Y[y, x0:x1] * (1 - tail) + v * tail + rs.normal(0, 0.04, m_).astype(F32) * tail
            U[y, x0:x1] *= 1 - tail; V[y, x0:x1] *= 1 - tail

    # ---- time-base errors: edge wave, top flagging, head-switching skew at the bottom; jagged blanking edges
    shift += (0.85 * s * np.sin(yy / 19.0 + t * 2.3) * (0.55 + 0.45 * np.sin(t * 0.61))).astype(F32)
    shift += (0.5 * s * np.sin(yy / 71.0 - t * 0.9)).astype(F32)
    ntop = max(4, int(sh * 0.022)); shift[:ntop] += (np.linspace(1, 0, ntop) ** 2 * 6 * s).astype(F32)
    nhs = max(5, int(sh * 0.017)); ramp = np.linspace(0, 1, nhs).astype(F32)
    shift[-nhs:] += (5 + 24 * ramp) * s + rs.normal(0, 1.5 * s, nhs).astype(F32)
    if rs.random() < 0.02:  # rare horizontal jolt of the whole picture
        shift += rs.normal(0, 2.5 * s)
    ml, mr = int(9 * s), int(7 * s)
    for P in (Y, U, V):
        P[:, :ml] = 0; P[:, sw - mr:] = 0
    mapx = C["gx"] - shift[:, None]
    Y = cv2.remap(Y, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    U = cv2.remap(U, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    V = cv2.remap(V, mapx, C["gy"], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    # head-switching line: bright noisy seam, noisy lines below it
    hs0 = sh - nhs
    Y[hs0:hs0 + 1] = np.clip(Y[hs0:hs0 + 1] + 0.35 + rs.normal(0, 0.15, (1, sw)).astype(F32), 0, 1.1)
    Y[hs0:] += rs.normal(0, 0.06, (nhs, sw)).astype(F32)
    if rs.random() < 0.6:
        Y[:2] *= 0.3  # a couple of half-blanked lines at the very top

    # ---- VCR levels: AGC pumping, highlight bloom, soft white clip, black setup
    Y *= 1 + 0.012 * np.sin(t * 1.9) + 0.008 * np.sin(t * 0.43 + 1)
    Y += 0.30 * cv2.GaussianBlur(np.clip(Y - 0.72, 0, None), (0, 0), 5 * s)
    Y = np.where(Y > 0.84, 0.84 + (Y - 0.84) * 0.42, Y)
    Y = 0.05 + Y * 0.93

    R = Y + V / 0.877; Bc = Y + U / 0.492; G = (Y - 0.299 * R - 0.114 * Bc) / 0.587
    out = np.stack([R * 1.03, G, Bc * 0.94], -1)
    out = out * 0.965 + np.roll(out, int(13 * s), 1) * 0.035  # faint cable ghost
    out = (np.clip(out, 0, 1) * 255).astype(np.uint8)

    if osd:
        out = _osd(out, t, C["font"], s)
    # ---- capture card: SD -> output size
    big = cv2.resize(out, out_wh or (W, H), interpolation=cv2.INTER_CUBIC)
    return big
