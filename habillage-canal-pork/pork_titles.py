"""Titrages Canal Pork (validés par Kenny le 14 nov. 2026 ; cochon 3D à la place de la pastille le 15 nov. 2026) :
le cochon standard en 3D (rose, couronné, à quatre pattes) arrive en vrille, rebondit, puis tourne doucement sur lui-même
en trottinant ; un filet d'or part de sous lui, puis l'intitulé (or) et le titre (crème), cernés de noir, montent derrière
une fente, façon incrustation Canal+ des années 80. Pas de boîte ni de fond : le texte est posé directement sur l'image.
Le sprite du cochon : PIG_PATH, 96 vues 256x256 RGBA d'un tour complet, rendues par pigspin.c.
  canal_title(t, a, b, lab, tit, W=768, H=576, x=None, y=None) -> calque RGBA (PIL, W x H) pour l'image au temps t.
      Visible de a à b (au moins 2 s) : entrée sur 0,9 s, sortie sur les 0,7 dernières secondes.
      Par défaut, en bas à gauche d'une image 4:3 ; x, y : coin haut gauche de la pastille pour un autre cadrage.
  name_tag(text, x, y, W=768, H=576) -> calque RGBA : un nom en or cerné de noir, sans plaque (sous une webcam)."""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

PIG_PATH = _os.path.join(HAB, "pig.rgba")  # le cochon des titrages, rendu par pigspin.c
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GOLD, CREAM, INK = (232, 190, 90), (250, 246, 236), (12, 6, 10)
_txt, _pigs = {}, {}

def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _eout(x): return 1 - (1 - _cl(x)) ** 3
def _back(x, s=1.7): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)

def _outlined(font, s, fill, ow, shadow=0):
    w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=font)) + 2 * ow + 8; h = font.size + 2 * ow + 16
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if shadow: d.text((ow + shadow, ow + shadow), s, font=font, fill=(0, 0, 0, 170), stroke_width=ow, stroke_fill=(0, 0, 0, 170))
    d.text((ow, ow), s, font=font, fill=fill + (255,), stroke_width=ow, stroke_fill=INK + (255,))
    return L

def _pig_sprites(k):
    """les 96 vues du cochon, plus roses (l'effet VHS le délave en blanc), cernées de noir, à l'échelle de l'image."""
    if k not in _pigs:
        if _os.path.exists(PIG_PATH): raw = np.fromfile(PIG_PATH, np.uint8)
        else:
            import gzip; raw = np.frombuffer(gzip.open(PIG_PATH + ".gz").read(), np.uint8)       # le dépôt garde le sprite compressé
        raw = raw.reshape(96, 256, 256, 4)[:, 65:194, 56:200]
        disk = np.hypot(*np.mgrid[-5:6, -5:6]) <= 5.2
        sc = 0.73 * k; out = []
        for fr in raw:
            hsv = cv2.cvtColor(np.ascontiguousarray(fr[..., :3]), cv2.COLOR_RGB2HSV).astype(np.float32)
            hsv[..., 1] = np.clip(hsv[..., 1] * 1.9, 0, 255); hsv[..., 2] *= 0.9
            rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
            a = fr[..., 3].astype(np.float32) / 255
            rgb = rgb * a[..., None] + np.array(INK, np.float32) * (1 - a[..., None])
            im = Image.fromarray(np.dstack([rgb, np.maximum(a, ndi.maximum_filter(a, footprint=disk)) * 255]).astype(np.uint8), "RGBA")
            out.append(im.resize((max(int(im.width * sc), 1), max(int(im.height * sc), 1)), Image.LANCZOS))
        _pigs[k] = (out, 72 * sc, 119 * sc)  # sprites, centre en x, pieds en y
    return _pigs[k]

def _paste(L, im, x, y):
    if x >= L.width or y >= L.height or x + im.width <= 0 or y + im.height <= 0: return
    if x < 0 or y < 0: im = im.crop((max(-x, 0), max(-y, 0), im.width, im.height)); x, y = max(x, 0), max(y, 0)
    L.alpha_composite(im, (x, y))

def canal_title(t, a, b, lab, tit, W=768, H=576, x=None, y=None):
    k = min(W / 768, H / 576)                                    # échelle : 1 en 768x576 (PAL 4:3)
    key = (lab, tit, round(k, 3))
    if key not in _txt:
        _txt[key] = (_outlined(ImageFont.truetype(DJB, int(17 * k)), lab, GOLD, max(int(3 * k), 2)),
                     _outlined(ImageFont.truetype(BOLD, int(33 * k)), tit, CREAM, max(int(4 * k), 2), max(int(3 * k), 1)))
    TL, TT = _txt[key]
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ti, to = t - a, t - (b - 0.7)
    px = 34 * k if x is None else x; py = H - 198 * k if y is None else y      # coin haut gauche de la pastille
    R = 40 * k; cx, cy = px + R, py + R
    x0 = cx + R + 16 * k; top, bot = cy - 44 * k, cy + 38 * k
    for img, yt, dl in [(TL, cy - 36 * k, 0.45), (TT, cy - 18 * k, 0.57)]:     # les lignes montent derrière la fente, puis repartent par le haut
        yy = yt + (1 - _eout((ti - dl) / 0.32)) * 70 * k - _ease((to - (dl - 0.45) * 0.5) / 0.3) * 80 * k
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.alpha_composite(img, (int(x0), max(int(yy), 0)))
        ar = np.array(tmp); ar[:max(int(top), 0), :, 3] = 0; ar[int(bot):, :, 3] = 0; L.alpha_composite(Image.fromarray(ar))
    g = _ease((ti - 0.35) / 0.35) * (1 - _ease((to - 0.2) / 0.25))         # le filet d'or qui sort de la pastille
    if g > 0:
        xs = cx + R - 4 * k; xe = xs + (x0 - xs + TT.width) * g
        d.rectangle((xs, bot + 2 * k, xe, bot + 6 * k), fill=GOLD + (255,), outline=INK + (255,))
    s_in = _back(ti / 0.5); s_out = 1 - _ease((to - 0.3) / 0.3)
    if s_in > 0 and s_out > 0:                                             # le cochon : en vrille, rebond, puis il tourne en trottinant
        ang = (1 - _eout(ti / 0.7)) * 4 * np.pi + 1.6 * ti + _ease((to - 0.3) / 0.3) * 3 * np.pi
        P, fx, fy = _pig_sprites(round(k, 3))
        sp = P[int(round(ang / (2 * np.pi) * 96)) % 96]; sc = max(s_in * s_out, 0.02)
        if abs(sc - 1) > 0.01: sp = sp.resize((max(int(sp.width * sc), 1), max(int(sp.height * sc), 1)), Image.LANCZOS)
        _paste(L, sp, int(cx - fx * sc), int(cy + 42 * k - fy * sc))  # les pieds sur la ligne du filet d'or
    return L

def name_tag(text, x, y, W=768, H=576):
    k = min(W / 768, H / 576)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((x, y), text, font=ImageFont.truetype(DJB, int(14 * k)), fill=(236, 194, 96, 255), stroke_width=max(int(3 * k), 2), stroke_fill=INK + (255,))
    return L
