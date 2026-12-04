"""Channel Pork shared look: logo overlay + animated VHS effect."""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
LOGO_PATH = _os.path.join(HAB, "logo.png")
MONO = next(p for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
                        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
                        "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf"] if os.path.exists(p))
LOGO_TOP = 60
LOGO_W = 640

_rng = np.random.default_rng(7)
_logo = {}
_cache = {}


def logo_layer(size=(W, H), width=LOGO_W, pos="top"):
    """RGBA full-frame layer with the logo. pos: "top" (centred, vertical videos) or "corner" (top-right bug, 4:3)."""
    key = (size, width, pos)
    if key not in _logo:
        fw, fh = size
        im = Image.open(LOGO_PATH).convert("RGBA")
        im = im.crop(im.getbbox())
        h = int(im.height * width / im.width)
        im = im.resize((width, h), Image.LANCZOS)
        layer = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        xy = ((fw - width) // 2, LOGO_TOP) if pos == "top" else (fw - width - int(fw * 0.035), int(fh * 0.05))
        layer.alpha_composite(im, xy)
        _logo[key] = layer
    return _logo[key]


def _get(h, w):
    if (h, w) not in _cache:
        noise = [(_rng.normal(0, 9, (h // 2, w // 2, 1))).astype(np.float32) for _ in range(10)]
        noise = [cv2.resize(n, (w, h), interpolation=cv2.INTER_NEAREST)[..., None] for n in noise]
        rows = np.ones((h, 1, 1), np.float32)
        rows[1::3] = 0.86
        rows[2::3] = 0.93
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        font = ImageFont.truetype(MONO, int(46 * max(h, w) / 1920))
        _cache[(h, w)] = dict(noise=noise, scan=rows, gx=gx, gy=gy, font=font)
    return _cache[(h, w)]


def _osd(img_rgb, t, font):
    h, w = img_rgb.shape[:2]
    k = max(h, w) / 1920
    pil = Image.fromarray(img_rgb)
    d = ImageDraw.Draw(pil)
    blink = int(t * 1.5) % 2 == 0
    def txt(x, y, s):
        d.text((x + 3 * k, y + 3 * k), s, font=font, fill=(0, 0, 0))
        d.text((x, y), s, font=font, fill=(240, 240, 240))
    m = 48 * k
    if blink:
        txt(m, h - 160 * k, "PLAY ▶")
    txt(m, h - 90 * k, "SP")
    s = int(t)
    txt(w - 330 * k, h - 90 * k, f"0:{s // 60:02d}:{s % 60:02d}")
    return np.array(pil)


def vhs(img_rgb, t, fi):
    """img_rgb: HxWx3 uint8 RGB. Returns processed uint8 RGB."""
    H, W = img_rgb.shape[:2]
    C = _get(H, W)
    k = max(H, W) / 1920
    rs = np.random.default_rng(fi * 7919 + 13)
    f = img_rgb.astype(np.float32)

    # soft VHS luminance resolution
    small = cv2.resize(f, (int(W / 3), H // 2), interpolation=cv2.INTER_AREA)
    f = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) * 0.55 + cv2.GaussianBlur(f, (0, 0), 1.2) * 0.45

    # chroma bleed: blur chroma horizontally and shift it right
    ycc = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    for c in (1, 2):
        ch = cv2.blur(ycc[..., c], (19, 1))
        ycc[..., c] = np.roll(ch, 7, axis=1)
    ycc[..., 1:] = (ycc[..., 1:] - 128) * 1.18 + 128  # a bit oversaturated
    f = cv2.cvtColor(np.clip(ycc, 0, 255).astype(np.uint8), cv2.COLOR_YCrCb2RGB).astype(np.float32)

    # red/blue fringe
    f[..., 0] = np.roll(f[..., 0], 3, axis=1)
    f[..., 2] = np.roll(f[..., 2], -3, axis=1)

    # per-line horizontal wobble (subtle, slow)
    wob = (np.sin(np.arange(H) / 37.0 + t * 3.1) * 1.6 + rs.normal(0, 0.6, H)).astype(np.int32)
    # tracking band rolling down (period 6 s) with strong displacement
    band_y = int(((t / 6.0) % 1.0) * (H + 400)) - 200
    band_h = int(70 * k)
    lo, hi = max(band_y, 0), min(band_y + band_h, H)
    if hi > lo:
        wob[lo:hi] += rs.integers(8, 30, hi - lo)
    # occasional full glitch (few frames every ~5 s)
    if (fi % 150) in (0, 1, 2) and fi > 30:
        wob += rs.integers(-18, 18) + (rs.normal(0, 6, H)).astype(np.int32)
    mapx = (C['gx'] - wob[:, None].astype(np.float32))
    f = cv2.remap(f, mapx, C['gy'], cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    if hi > lo:
        streak = rs.random((hi - lo, W)) > 0.965
        f[lo:hi][streak] = 235
        f[lo:hi] = f[lo:hi] * 0.85 + 30

    # grade: lifted blacks, warm, scanlines, noise
    f = f * 0.9 + 14
    f[..., 0] *= 1.03
    f[..., 2] *= 0.95
    f = f * C['scan'] + C['noise'][fi % len(C['noise'])]
    # slight brightness flicker
    f *= 1.0 + 0.02 * np.sin(t * 23.0)
    # head-switching noise at the very bottom
    f[H - 22:] = np.roll(f[H - 22:], 25, axis=1) * 0.7 + rs.normal(0, 25, (22, W, 1))

    out = np.clip(f, 0, 255).astype(np.uint8)
    return _osd(out, t, C['font'])
