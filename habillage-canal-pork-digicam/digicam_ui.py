"""L'écran de l'appareil photo (rendu Canal Pork digicam) : c'est le pendant de l'affichage PLAY / SP / compteur du magnétoscope.

Deux couches très différentes :
  date_stamp(img, "'04 12 17")   la date ORANGE gravée dans la photo (data imprint, chiffres 7 segments qui bavent un peu),
                                  à poser sur l'image du capteur AVANT la compression (Digicam(..., date=...) le fait) ;
  LCD(W, H)                       l'interface de l'écran arrière, dessinée en VRAIS PIXELS d'écran LCD (480 x 360, agrandis
                                  sans lissage : 3 x 3 en 1440 x 1080) puis posée par-dessus l'image, nette.

    lcd = LCD(1440, 1080)
    lcd.begin()
    lcd.rec(t_rec)                      # ● REC qui clignote + chrono + temps restant
    lcd.battery(level=3, blink=False)   # pile en haut à droite (level 0 à 3 ; 0 : vide, rouge)
    lcd.icons()                         # mode vidéo, VGA, 30 i/s, flash auto
    lcd.af(lt)                          # cadre d'autofocus : blanc qui cherche, puis vert verrouillé (avec le bip, voir digicam_sfx)
    lcd.zoom(dz, lt)                    # barre de zoom W ––– T, partie numérique en orange
    lcd.playback(54, 120, frame)        # mode lecture : ▶ 100-0054, 54/120, réglages de prise de vue et histogramme de l'image
    lcd.message("BATTERIE ÉPUISÉE")     # message de l'appareil dans un cadre sombre
    out = lcd.compose(frame)            # pose l'écran sur l'image (frame RGB uint8 W x H)
Règle (comme le PLAY du magnétoscope, qui fatiguait Kenny quand il restait toute la vidéo) : l'interface s'affiche au début
d'un enregistrement et aux moments où l'histoire en a besoin (batterie, zoom, photo), pas en permanence. La date orange, elle,
peut rester (Kenny l'adore).
"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_UI = os.path.join(HERE, "polices", "ShareTechMono-Regular.ttf")
FONT_7SEG = os.path.join(HERE, "polices", "DSEG7Classic-BoldItalic.ttf")
WHITE, BLACK, RED, GREEN, ORANGE, YELLOW = (250, 250, 246), (8, 8, 10), (240, 40, 36), (80, 235, 90), (255, 150, 30), (255, 220, 60)

# ------------------------------------------------------------------------------------------------ date orange ----
_date_cache = {}
def date_stamp(img, text="'04 12 17", color=(255, 128, 20), rel_h=0.052, margin=(0.05, 0.06)):
    """grave la date orange en bas à droite de img (uint8 RGB, modifiée sur place). Format d'époque : 'AA MM JJ."""
    h, w = img.shape[:2]
    key = (text, w, h, color)
    if key not in _date_cache:
        size = max(int(h * rel_h), 8)
        f = ImageFont.truetype(FONT_7SEG, size)
        groups = text.replace("'", "").split()
        gap = int(size * 0.55); tw = sum(int(f.getlength(g)) for g in groups) + gap * (len(groups) - 1) + int(size * 0.45)
        pad = int(size * 0.6)
        L = Image.new("L", (tw + 2 * pad, size + 2 * pad), 0); d = ImageDraw.Draw(L)
        x = pad
        if text.startswith("'"):                                                   # l'apostrophe de l'année, un petit trait penché
            d.polygon([(x + size * 0.18, pad - size * 0.02), (x + size * 0.30, pad - size * 0.02), (x + size * 0.18, pad + size * 0.26), (x + size * 0.08, pad + size * 0.26)], fill=255)
            x += int(size * 0.45)
        for i, g in enumerate(groups):
            d.text((x, pad), g, font=f, fill=255); x += int(f.getlength(g)) + gap
        m = np.array(L).astype(np.float32) / 255
        glow = cv2.GaussianBlur(m, (0, 0), size * 0.10) * 0.9 + cv2.GaussianBlur(m, (0, 0), size * 0.35) * 0.45
        rim = np.clip(cv2.GaussianBlur(m, (0, 0), size * 0.07) * 1.4 - m, 0, 1) * 0.55                  # un liseré sombre pour se lire sur un ciel blanc
        _date_cache[key] = (m, np.clip(glow, 0, 1), rim)
    m, glow, rim = _date_cache[key]
    hh, ww = m.shape
    x0 = int(w * (1 - margin[0])) - ww; y0 = int(h * (1 - margin[1])) - hh
    x0, y0 = max(x0, 0), max(y0, 0); hh, ww = min(hh, h - y0), min(ww, w - x0)
    sub = img[y0:y0 + hh, x0:x0 + ww].astype(np.float32)
    c = np.array(color, np.float32); hot = np.minimum(c * 1.25 + 40, 255)
    sub = sub * (1 - rim[:hh, :ww, None]) + 0
    sub = sub + (c - sub * 0.4) * glow[:hh, :ww, None] * 0.55                                           # la bave orange autour
    sub = sub * (1 - m[:hh, :ww, None]) + hot * m[:hh, :ww, None]                                       # le cœur des segments, plus clair
    img[y0:y0 + hh, x0:x0 + ww] = np.clip(sub, 0, 255).astype(np.uint8)
    return img


# ------------------------------------------------------------------------------------------------ écran LCD ------
class LCD:
    def __init__(self, W=1440, H=1080, lcd=(480, 360)):
        self.W, self.H = W, H; self.lw, self.lh = lcd
        self.f = ImageFont.truetype(FONT_UI, 15); self.fs = ImageFont.truetype(FONT_UI, 12); self.fb = ImageFont.truetype(FONT_UI, 22)
        self.begin()

    def begin(self):
        self.im = Image.new("RGBA", (self.lw, self.lh), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.d.fontmode = "1"
        return self

    # petits outils : texte et formes avec le contour noir d'un pixel des écrans de l'époque
    def text(self, x, y, s, col=WHITE, font=None, anchor="la"):
        font = font or self.f
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
            self.d.text((x + dx, y + dy), s, font=font, fill=BLACK + (255,), anchor=anchor)
        self.d.text((x, y), s, font=font, fill=col + (255,), anchor=anchor)

    def shape(self, kind, xy, col=WHITE, width=1):
        fn = getattr(self.d, kind)
        if kind == "line":
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): fn([(a + dx, b + dy) for a, b in xy], fill=BLACK + (255,), width=width)
            fn(xy, fill=col + (255,), width=width)
        else:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): fn([(a + dx, b + dy) for a, b in xy], fill=BLACK + (255,))
            fn(xy, fill=col + (255,))

    def rect(self, x0, y0, x1, y1, col=WHITE, fill=False):
        self.d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), outline=BLACK + (255,), fill=(BLACK + (255,)) if fill else None)
        self.d.rectangle((x0, y0, x1, y1), outline=col + (255,), fill=(col + (255,)) if fill else None)

    # ---- éléments
    def rec(self, t_rec, remaining=107):
        """● REC (clignote à 1 Hz), chrono de l'enregistrement, temps restant sur la carte."""
        if (t_rec % 1.0) < 0.62:
            self.d.ellipse((13, 13, 25, 25), fill=BLACK + (255,)); self.d.ellipse((14, 14, 24, 24), fill=RED + (255,))
        self.text(30, 11, "REC", RED)
        s = int(t_rec); self.text(66, 11, f"{s // 60}:{s % 60:02d}")
        r = max(remaining - s, 0); self.text(14, 31, f"{r // 60}:{r % 60:02d}", WHITE, self.fs)
        self.rect(52, 33, 60, 43); self.d.line((54, 35, 58, 35), fill=WHITE + (255,))                  # petite carte mémoire

    def battery(self, level=3, blink=False, t=0.0, x=112, y=12):
        """pile (level 0 à 3 ; 0 : vide, rouge). En haut à gauche, à côté du chrono : le coin haut droit est au logo de la chaîne."""
        if blink and (t % 0.8) > 0.45: return
        col = RED if level == 0 or (blink and level <= 1) else WHITE
        self.rect(x, y, x + 28, y + 13, col); self.rect(x + 29, y + 4, x + 31, y + 9, col, fill=True)
        for i in range(level): self.d.rectangle((x + 3 + i * 8, y + 3, x + 8 + i * 8, y + 10), fill=(RED if col == RED else WHITE) + (255,))

    def icons(self, fps=30, flash="A"):
        """colonne de gauche, sous le chrono : mode vidéo, définition, cadence, flash."""
        x = 14; y = 52
        self.rect(x, y + 2, x + 15, y + 12); self.shape("polygon", [(x + 16, y + 7), (x + 22, y + 3), (x + 22, y + 11)])  # caméra
        self.text(x, y + 18, "VGA", WHITE, self.fs); self.text(x, y + 32, f"{fps} i/s", WHITE, self.fs)
        bx, by = x + 2, y + 52                                                                           # éclair du flash
        self.shape("polygon", [(bx + 6, by), (bx, by + 9), (bx + 5, by + 9), (bx + 2, by + 17), (bx + 10, by + 6), (bx + 5, by + 6), (bx + 8, by)], YELLOW)
        self.text(bx + 13, by + 4, flash, WHITE, self.fs)

    def af(self, lt, locked_at=0.45, size=(92, 70)):
        """cadre d'autofocus au centre : blanc qui cherche (il respire), puis vert quand c'est net ; disparaît ensuite."""
        if lt > locked_at + 1.0: return
        cx, cy = self.lw // 2, self.lh // 2; w, h = size
        if lt < locked_at:
            k = 1 + 0.12 * np.sin(lt * 30); col = WHITE
        else:
            k = 1.0; col = GREEN
        w, h = int(w * k / 2), int(h * k / 2); L = 12
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = cx + sx * w, cy + sy * h
                self.shape("line", [(x0, y0), (x0 - sx * L, y0)], col, 2); self.shape("line", [(x0, y0), (x0, y0 - sy * L)], col, 2)

    def zoom(self, dz, opt_max=3.0, dig_max=12.0):
        """barre de zoom en haut au centre : la partie optique en blanc, la partie numérique en orange (là où l'image pave)."""
        x0, x1, y = 168, 318, 20
        self.text(x0 - 14, y - 7, "W", WHITE, self.fs); self.text(x1 + 6, y - 7, "T", WHITE, self.fs)
        xo = x0 + int((x1 - x0) * np.log(opt_max) / np.log(dig_max))
        self.rect(x0, y - 3, xo, y + 3); self.rect(xo + 1, y - 3, x1, y + 3, ORANGE)
        p = x0 + int((x1 - x0) * np.clip(np.log(max(dz, 1)) / np.log(dig_max), 0, 1))
        self.rect(p - 2, y - 8, p + 2, y + 8, ORANGE if dz > opt_max else WHITE, fill=True)
        self.text(p, y + 11, f"x{dz:.1f}", ORANGE if dz > opt_max else WHITE, self.fs, anchor="ma")

    def playback(self, num, total, frame=None, folder=100, info="1/60   F2.8   ISO400"):
        """mode lecture : on feuillette les photos dans l'appareil (tout en haut à gauche ; le haut droit reste au logo)."""
        self.shape("polygon", [(14, 12), (14, 26), (25, 19)])
        self.text(32, 11, f"{folder}-{num:04d}")
        self.text(112, 11, f"{num}/{total}", WHITE, self.fs)
        if info: self.text(14, self.lh - 26, info, WHITE, self.fs)
        if frame is not None:                                                                            # l'histogramme de la vraie image
            Y = cv2.cvtColor(cv2.resize(frame, (160, 120)), cv2.COLOR_RGB2GRAY)
            hst = np.bincount((Y // 4).ravel(), minlength=64).astype(np.float32); hst = hst / (hst.max() + 1e-6)
            x0, y0, hw, hh = 14, 34, 64, 30
            self.d.rectangle((x0 - 1, y0 - 1, x0 + hw, y0 + hh), fill=(0, 0, 0, 150), outline=WHITE + (255,))
            for i, v in enumerate(hst):
                self.d.line((x0 + i, y0 + hh - 1, x0 + i, y0 + hh - 1 - int(v * (hh - 2))), fill=WHITE + (255,))

    def message(self, s, col=WHITE, y=None, icon=None, t=0.0):
        """message de l'appareil dans un cadre sombre (MÉMOIRE PLEINE, BATTERIE ÉPUISÉE...)."""
        y = self.lh // 2 if y is None else y
        w = int(self.fb.getlength(s)) + (44 if icon else 24); x0 = (self.lw - w) // 2
        self.d.rounded_rectangle((x0, y - 20, x0 + w, y + 20), 6, fill=(10, 10, 14, 205), outline=(90, 90, 100, 255))
        tx = x0 + 12
        if icon == "battery":
            if (t % 0.7) < 0.42:
                self.rect(tx, y - 8, tx + 18, y + 8, RED); self.rect(tx + 19, y - 3, tx + 21, y + 3, RED, fill=True)
            tx += 30
        self.text(tx, y - 12, s, col, self.fb)

    def compose(self, frame):
        """pose l'écran LCD (agrandi sans lissage : de vrais pixels d'écran) sur l'image."""
        a = np.array(self.im)
        if a[..., 3].max() == 0: return frame
        big = cv2.resize(a, (self.W, self.H), interpolation=cv2.INTER_NEAREST)
        al = big[..., 3:4].astype(np.float32) / 255
        ys, xs = np.nonzero(big[..., 3]); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out = frame.copy()
        sub = out[y0:y1, x0:x1].astype(np.float32)
        out[y0:y1, x0:x1] = (sub * (1 - al[y0:y1, x0:x1]) + big[y0:y1, x0:x1, :3] * al[y0:y1, x0:x1]).astype(np.uint8)
        return out
