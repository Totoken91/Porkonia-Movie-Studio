"""L'intro de chaîne du rendu Canal Pork digicam, « Canal Pork 2004 » (5,6 s) : l'objectif, les nuages, le cochon chrome.
Quatrième version (18 déc. 2026). Refusées : la 2D à bulle de verre (« assez moche »), la 3D en studio bleu nuit (« zéro mood
Y2K »), le logo en gel bordeaux avec une couronne en gel (« dégueulasse »). Validé par Kenny : le voyage dans l'objectif et dans
les nuages. Il a demandé le retour du cochon chrome pour le logo. L'ADN sonore de la chaîne reste : les clochettes sol-si-ré,
l'accord Cmaj9 au piano électrique FM, les lettres qui arrivent par paires (l+P, a+o, n+r, a+k, puis le C), le « ti-ling ».

  0,20 s  dans le noir, un appareil photo PORKON argenté s'allume face à nous : la diode s'allume, l'objectif sort ;
  0,45 s  le diaphragme s'ouvre en trois crans, sur les trois clochettes (sol, si, ré) : derrière, la brume lumineuse ;
  0,80 s  on plonge dans l'objectif, et on traverse un nuage : la brume file vers nous ;
  1,85 s  l'accord : on sort du nuage, le soleil éclate en haut à gauche, le ciel bleu au-dessus d'une mer de nuages ;
          le cochon chrome (3D, couronne d'or) monte des nuages en vrille et grandit, les rubans de lumière se dessinent ;
  2,10 s  « Canal » et « Pork » en chrome (Rubik Black Italic, ciel bleu / horizon / sol chaud dans le métal) jaillissent
          de derrière le cochon par paires, une clochette et un éclat chacune ;
  2,95 s  le cochon saute, fait un tour sur lui-même et se pose de face entre les deux mots (petit écrasement), un reflet
          passe sur le chrome, les rubans s'illuminent, quelques bulles montent ;
  3,30 s  « 100 % NUMÉRIQUE » en lettres fines bleu nuit, à la Windows Live ;
  4,25 s  clin d'œil : étoile sur la couronne du cochon, « ti-ling » ;
  5,15 s  FLASH : l'appareil prend la photo, et l'émission commence dans le blanc.

Le ciel vient de ciel/ciel_2004.jpg (rendu une fois par ciel/nuages.c) ; le cochon de pig_chrome_hd.rgba.gz (pigchrome.c) ;
le chrome, les rubans, les bulles et la typo de y2k_aero.py. Pas de pastille ni d'orbe avec le logo dedans.

    DUR, frame, audio = build_intro(1440, 1080, 50)     # frame(t) -> image RGB uint8 ; audio : mono 48 kHz, brut
Toute taille d'image : la composition est en 4:3 ; ailleurs (Short vertical) elle est posée au milieu, ciel prolongé.
"""
import os, gzip, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import y2k_titles as T
import y2k_aero as AE
import digicam_sfx as S

HERE = os.path.dirname(os.path.abspath(__file__))
POL = os.path.join(HERE, "polices")
DUR = 5.6
PAIRS = [2.10, 2.30, 2.50, 2.70, 2.90]
KEY_ON, HIT, TAG, WINK, FLASH = 1.85, 2.95, 3.30, 4.25, 5.15
CW, CH_ = 1440, 1080                        # la composition (4:3)
F32 = np.float32

def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _eout(x, p=3): return 1 - (1 - _cl(x)) ** p
def _back(x, s=1.7): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)


# ------------------------------------------------------------------------------------------------ le son ---------
def build_audio():
    m = S.Mix(DUR)
    m.add(0.20, S.power_on(), -3)                                               # l'appareil s'allume, l'objectif sort
    for i, f in enumerate((783.99, 987.77, 1174.66)):                          # les clochettes de la chaîne = les trois crans du diaphragme
        m.add(0.45 + i * 0.16, S.reverb(S.fm_bell(f, 1.4, 0.22), 1.6, 0.35), 0)
    m.add(0.80, S.whoosh(0.35, 400, 9000, 0.5), -8)                            # on plonge dans l'objectif
    m.add(1.05, S.sparkle(5, seed=1, amp=0.09), -6)
    m.add(1.15, S.whoosh(0.72, 150, 3000, 0.6, seed=3), -6)                    # la montée vers l'accord
    T_ = KEY_ON
    m.add(T_, S.boom(0.7), -2)
    for i, f in enumerate((130.81, 196.0, 246.94, 293.66, 329.63)):          # l'accord Cmaj9 du jingle, au piano électrique FM
        m.add(T_ + i * 0.012, S.fm_note(f, 2.6, 0.22), -1)
    m.add(T_, S.fm_note(65.41, 2.6, 0.34, ratio=1, index=0.6), -1)
    m.add(T_, S.pad([261.63, 329.63, 392.0, 493.88, 587.33], DUR - T_, 0.20, attack=0.5, release=0.6), -4)
    for t, f in zip(PAIRS, (523.25, 659.26, 783.99, 987.77, 1046.5)):        # une clochette par paire de lettres
        m.add(t, S.reverb(S.fm_bell(f, 1.2, 0.2), 1.2, 0.3), -2)
        m.add(t - 0.12, S.whoosh(0.18, 1500, 9000, 0.25, seed=int(f)), -14)
    m.add(HIT, S.boom(0.5), -6)
    for i, f in enumerate((261.63, 392.0, 493.88, 587.33, 659.26)):
        m.add(HIT + i * 0.010, S.fm_note(f, 2.2, 0.16), -2)
    m.add(HIT, S.sparkle(8, seed=7, amp=0.10, base=1567.98), -3)
    m.add(HIT + 0.05, S.shine(0.14), -4)
    m.add(TAG, S.sparkle(4, seed=12, amp=0.06, base=2637.0), -8)
    m.add(WINK + 0.02, S.ting(1567.98, 0.20), -4); m.add(WINK + 0.10, S.ting(2093.0, 0.18), -4)   # le « ti-ling »
    m.add(FLASH - 0.55, S.flash_charge(0.5), -6)
    m.add(FLASH - 0.25, S.whoosh(0.30, 800, 12000, 0.35, seed=5), -10)
    m.add(FLASH, S.shutter(), -2)
    y = m.render(0.85)
    n = len(y); i0 = int((DUR - 0.35) * S.SR); u = np.arange(n - i0) / max(n - i0, 1); y[i0:] *= 0.5 + 0.5 * np.cos(np.pi * u)
    return y


# ------------------------------------------------------------------------------------------------ l'appareil -----
# rayons en hauteurs d'image : collerette chromée, bague moletée, bague gravée, bague noire brillante, diaphragme
R_COL, R_HOOD, R_TXT, R_IN, R_IRIS = 0.535, 0.50, 0.47, 0.405, 0.385

class _Camera:
    """la face avant d'un compact numérique de 2004 (PORKON, argent brossé) et son objectif, dessinés pour l'image CW x CH_."""
    def __init__(self):
        W, H = CW, CH_; self.cx, self.cy = W / 2, H / 2
        yy, xx = np.mgrid[0:H, 0:W].astype(F32)
        self.dx, self.dy = xx - self.cx, yy - self.cy
        self.rad = np.hypot(self.dx, self.dy) / H; self.ang = np.arctan2(self.dy, self.dx)
        self.lit = np.cos(self.ang + 2.356).astype(F32)                               # 1 en haut à gauche (la lumière), -1 en bas à droite
        self.body = self._body()
        self.text = self._text_ring()

    def _body(self):
        W, H = CW, CH_; rng = np.random.default_rng(5)
        v = np.linspace(0, 1, H, dtype=F32)[:, None, None]
        base = np.array([0.80, 0.81, 0.84], F32) * (1 - v) + np.array([0.56, 0.57, 0.61], F32) * v              # aluminium : clair en haut
        brush = cv2.blur(rng.normal(0, 1, (H, W)).astype(F32), (241, 1)) * 0.20 + cv2.blur(rng.normal(0, 1, (H, W)).astype(F32), (31, 1)) * 0.025
        img = base * (1 + brush[..., None])
        sheen = np.exp(-((np.arange(W, dtype=F32)[None, :] * 0.6 + np.arange(H, dtype=F32)[:, None] - 0.30 * H) / (0.16 * H)) ** 2)
        img = img + sheen[..., None] * 0.10                                                   # le reflet large du boîtier bombé
        shadow = np.exp(-np.clip(self.rad - R_COL, 0, None) / 0.018)                           # l'ombre de la collerette sur le boîtier
        img = img * (1 - 0.45 * shadow[..., None])
        pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(pil)
        def engrave(xy, s, font, anchor="la"):                                                # lettres gravées : creux sombre, bord clair dessous
            d.text((xy[0] + 2, xy[1] + 2), s, font=font, fill=(236, 238, 242), anchor=anchor)
            d.text(xy, s, font=font, fill=(58, 60, 68), anchor=anchor)
        mich = lambda sz: ImageFont.truetype(os.path.join(POL, "Michroma-Regular.ttf"), int(sz))
        mono = lambda sz: ImageFont.truetype(os.path.join(POL, "ShareTechMono-Regular.ttf"), int(sz))
        engrave((0.024 * W, 0.030 * H), "PORKON", mich(0.042 * H))
        engrave((0.026 * W, 0.092 * H), "DIGITAL CAMERA", mono(0.021 * H))
        engrave((0.047 * W, 0.84 * H), "5.0", mich(0.055 * H)); engrave((0.047 * W, 0.915 * H), "MEGA PIXELS", mono(0.024 * H))
        engrave((0.972 * W, 0.935 * H), "3x OPTICAL ZOOM", mono(0.022 * H), anchor="ra")
        x0, y0, x1, y1 = int(0.828 * W), int(0.032 * H), int(0.975 * W), int(0.128 * H)       # la fenêtre du flash, givrée et striée
        d.rounded_rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), 14, fill=(70, 72, 80))
        d.rounded_rectangle((x0, y0, x1, y1), 11, fill=(222, 226, 232))
        for x in range(x0 + 8, x1 - 4, 7): d.line((x, y0 + 4, x, y1 - 4), fill=(200, 205, 214), width=2)
        d.rounded_rectangle((x0 + 6, y0 + 5, x1 - 6, y0 + (y1 - y0) * 0.38), 8, fill=(246, 248, 252))
        self.led = (0.795 * W, 0.072 * H)                                                     # la diode (s'allume en vert)
        r = 0.016 * H; d.ellipse((self.led[0] - r - 3, self.led[1] - r - 3, self.led[0] + r + 3, self.led[1] + r + 3), fill=(64, 66, 72))
        d.ellipse((self.led[0] - r, self.led[1] - r, self.led[0] + r, self.led[1] + r), fill=(40, 52, 44))
        return np.array(pil).astype(F32) / 255

    def _text_ring(self):
        """les inscriptions de la bague avant, en blanc cassé (calque RGBA, CW x CH_)."""
        W, H = CW, CH_; ss = 2
        im = Image.new("L", (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
        font = ImageFont.truetype(os.path.join(POL, "Michroma-Regular.ttf"), int(0.024 * H * ss))
        r = (R_TXT + R_IN) / 2 * H * ss; cx, cy = W * ss / 2, H * ss / 2
        def arc(s, a_mid, top=True):
            adv = [d.textlength(c, font=font) * 1.18 for c in s]; tot = sum(adv); a = a_mid - (tot / 2 / r if top else -tot / 2 / r)
            for c, w in zip(s, adv):
                am = a + (w / 2 / r if top else -w / 2 / r)
                g = Image.new("L", (int(w * 2 + 8), int(font.size * 2)), 0); ImageDraw.Draw(g).text((g.width / 2, g.height / 2), c, font=font, fill=255, anchor="mm")
                g = g.rotate(-np.degrees(am) - (90 if top else -90), resample=Image.BICUBIC, expand=True)
                im.paste(255, (int(cx + r * np.cos(am) - g.width / 2), int(cy + r * np.sin(am) - g.height / 2)), g)
                a += (w / r if top else -w / r)
        arc("PORKON ZOOM LENS 3x", -np.pi / 2, True)
        arc("5.8-17.4 mm  1:2.8-4.9", np.pi / 2, False)
        a = cv2.resize(np.array(im).astype(F32) / 255, (W, H), interpolation=cv2.INTER_AREA)
        return a

    def draw(self, scene, S_, ap, psi, light, led):
        """pose l'appareil sur scene (RGB float 0-1) : échelle S_ (1 = l'objectif tient dans l'image, > 1 : on plonge dedans),
        ouverture ap du diaphragme (fraction du rayon), rotation psi de la bague, éclairage light (0-1), diode led (0-1)."""
        W, H = CW, CH_; u = self.rad / S_; px = 1.0 / (S_ * H)                                 # u : rayon dans l'objectif ; px : un pixel
        def inside(r): return np.clip((r - u) / px + 0.5, 0, 1)
        M = cv2.getRotationMatrix2D((self.cx, self.cy), 0, S_)
        body = cv2.warpAffine(self.body, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        if led > 0:                                                                          # la diode verte
            lx, ly = self.cx + (self.led[0] - self.cx) * S_, self.cy + (self.led[1] - self.cy) * S_
            y0, y1, x0, x1 = int(max(ly - 60 * S_, 0)), int(min(ly + 60 * S_, H)), int(max(lx - 60 * S_, 0)), int(min(lx + 60 * S_, W))
            if y1 > y0 and x1 > x0:
                yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32); rr = np.hypot(xx - lx, yy - ly) / (0.016 * H * S_)
                g = (np.clip(1.2 - rr, 0, 1) + 0.5 * np.exp(-rr ** 2 / 4)) * led
                body[y0:y1, x0:x1] = body[y0:y1, x0:x1] * (1 - np.clip(g, 0, 1)[..., None] * 0.6) + g[..., None] * np.array([0.35, 1.0, 0.45], F32)
        out = body
        lit = self.lit
        col = (0.55 + 0.38 * lit) * (0.7 + 0.3 * np.sin(np.pi * np.clip((u - R_HOOD) / (R_COL - R_HOOD), 0, 1)))   # collerette chromée
        out = out * (1 - inside(R_COL)[..., None]) + (col[..., None] * np.array([0.97, 0.98, 1.0], F32)) * inside(R_COL)[..., None]
        knurl = 0.10 + 0.035 * (0.5 + 0.5 * np.cos(self.ang * 360)) + 0.05 * np.clip(lit, 0, 1)                    # bague moletée
        knurl = knurl + 0.25 * np.exp(-((u - R_HOOD + 0.004) / 0.002) ** 2) * np.clip(lit, 0, 1)
        m = inside(R_HOOD)[..., None]; out = out * (1 - m) + knurl[..., None] * m
        ring = 0.045 + 0.02 * np.clip(lit, 0, 1)                                                                  # bague gravée, noir mat
        m = inside(R_TXT)[..., None]; out = out * (1 - m) + ring[..., None] * m
        M2 = cv2.getRotationMatrix2D((self.cx, self.cy), np.degrees(psi), S_)
        txt = cv2.warpAffine(self.text, M2, (W, H), flags=cv2.INTER_LINEAR) * inside(R_TXT) * (1 - inside(R_IN))
        out = out * (1 - txt[..., None] * 0.85) + txt[..., None] * 0.85 * np.array([0.92, 0.92, 0.88], F32)
        gl = 0.025 + 0.55 * np.exp(-((self.ang + 2.356) / 0.32) ** 2) * np.exp(-((u - (R_IN + R_IRIS) / 2) / 0.006) ** 2)   # bague brillante
        m = inside(R_IN)[..., None]; out = out * (1 - m) + gl[..., None] * m
        # le diaphragme : 6 lames autour d'une ouverture hexagonale qui tourne en s'ouvrant
        if ap < 1.3:
            a = ap * R_IRIS * S_ * H; phi = 0.45 + 1.1 * ap
            V = [(self.cx + a * np.cos(phi + k * np.pi / 3), self.cy + a * np.sin(phi + k * np.pi / 3)) for k in range(6)]
            Rb = (R_IRIS + 0.012) * S_ * H
            idx = np.zeros((H, W), np.uint8)
            Es = []
            for k in range(6):
                P1, P2 = np.array(V[k]), np.array(V[(k + 1) % 6]); e = P2 - P1
                c = np.array([self.cx, self.cy]); f_ = P2 - c; qa = e @ e; qb = 2 * f_ @ e; qc = f_ @ f_ - Rb * Rb
                s_ = (-qb + np.sqrt(max(qb * qb - 4 * qa * qc, 0))) / (2 * qa); Es.append(P2 + s_ * e)
            for k in range(6):
                E1, E0 = Es[k], Es[(k - 1) % 6]
                a1, a0 = np.arctan2(E1[1] - self.cy, E1[0] - self.cx), np.arctan2(E0[1] - self.cy, E0[0] - self.cx)
                if a0 > a1: a0 -= 2 * np.pi
                arcp = [(self.cx + Rb * 1.02 * np.cos(x), self.cy + Rb * 1.02 * np.sin(x)) for x in np.linspace(a1, a0, 24)]
                poly = np.array([V[k], V[(k + 1) % 6], *arcp, E0], np.float64)
                cv2.fillPoly(idx, [np.round(poly * 16).astype(np.int32)], k + 1, lineType=cv2.LINE_8, shift=4)
            base = np.array([0, 0.205, 0.235, 0.190, 0.225, 0.180, 0.215], F32)[idx]
            blade = base * (0.72 + 0.45 * np.clip(u / R_IRIS, 0, 1)) + 0.06 * np.clip(lit, 0, 1)
            blade = blade[..., None] * np.array([0.95, 0.97, 1.04], F32)
            bl = np.zeros((H, W, 3), np.uint8)
            for k in range(6):                                                                 # les bords des lames : un trait sombre, un liseré clair
                p0, p1 = V[(k + 1) % 6], Es[k]
                cv2.line(bl, (int(p0[0] * 16), int(p0[1] * 16)), (int(p1[0] * 16), int(p1[1] * 16)), (255, 0, 0), max(int(2 * S_), 2), cv2.LINE_AA, 4)
                d_ = np.array(p1) - np.array(p0); nrm = np.array([-d_[1], d_[0]]) / (np.linalg.norm(d_) + 1e-6) * 2.5 * S_
                cv2.line(bl, (int((p0[0] + nrm[0]) * 16), int((p0[1] + nrm[1]) * 16)), (int((p1[0] + nrm[0]) * 16), int((p1[1] + nrm[1]) * 16)),
                         (0, 255, 0), max(int(S_), 1), cv2.LINE_AA, 4)
            blade = blade * (1 - bl[..., 0:1].astype(F32) / 255 * 0.85) + bl[..., 1:2].astype(F32) / 255 * 0.22
            # l'ouverture : distance à l'hexagone, bord net
            dx_, dy_ = self.dx, self.dy
            dh = np.full((H, W), -1e9, F32)
            for k in range(6):
                na = phi + np.pi / 6 + k * np.pi / 3
                dh = np.maximum(dh, dx_ * np.cos(na) + dy_ * np.sin(na) - a * np.cos(np.pi / 6))
            mb = np.clip(dh + 0.5, 0, 1) * inside(R_IRIS + 0.004)
            out = out * (1 - mb[..., None]) + blade * mb[..., None]
            hole = (1 - np.clip(dh + 0.5, 0, 1)) * inside(R_IRIS + 0.004)
        else:
            hole = inside(R_IRIS + 0.004)
        out = out * (1 - hole[..., None]) + scene * hole[..., None]
        # le verre de l'objectif : reflets du traitement (violet, vert) et d'une fenêtre
        g = inside(R_IN)
        coat = (np.exp(-((u - 0.30) / 0.03) ** 2) * np.exp(-((self.ang + 2.05) / 0.45) ** 2))[..., None] * np.array([0.30, 0.10, 0.42], F32)
        coat = coat + (np.exp(-((u - 0.33) / 0.025) ** 2) * np.exp(-((self.ang - 0.95) / 0.40) ** 2))[..., None] * np.array([0.08, 0.30, 0.12], F32)
        coat = coat + (np.exp(-((u - 0.20) / 0.05) ** 2) * np.exp(-((self.ang + 2.25) / 0.16) ** 2) * 0.22)[..., None]
        out = out + coat * g[..., None]
        outside = 1 - inside(R_IRIS + 0.004)                                                  # l'éclairage touche l'appareil, pas l'image
        return out * (1 - outside[..., None] * (1 - light))


# ------------------------------------------------------------------------------------------------ l'habillage ----
# ------------------------------------------------------------------------------------------------ l'habillage ----
def _glow(img, bloom, streak):
    """halo des hautes lumières et traînées horizontales (objectif anamorphique, discret) ; uint8 -> uint8."""
    W, H = img.shape[1], img.shape[0]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = cv2.subtract(small, np.full_like(small, 150))
    g = cv2.addWeighted(cv2.GaussianBlur(hi, (0, 0), 3), 0.9 * bloom, cv2.GaussianBlur(hi, (0, 0), 12), 1.3 * bloom, 0)
    if streak > 0:
        hi2 = cv2.subtract(small, np.full_like(small, 205)).astype(F32)
        st = cv2.GaussianBlur(hi2, (0, 0), sigmaX=36, sigmaY=0.7) * (np.array([0.45, 0.80, 1.0], F32) * 2.6 * streak)
        g = cv2.add(g, np.clip(st, 0, 255).astype(np.uint8))
    return cv2.add(img, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR))


def _star(out, x, y, size, alpha, warm=False):
    """reflet en étoile de filtre « cross screen » : quatre longs rayons fins (deux en diagonale, plus courts) et un cœur
    lumineux, en ajout de lumière — il se voit même sur le chrome clair, ses rayons débordent sur le fond."""
    if size < 2 or alpha <= 0.01: return
    H, W = out.shape[:2]; R = int(size)
    x0, x1, y0, y1 = int(max(x - R, 0)), int(min(x + R + 1, W)), int(max(y - R, 0)), int(min(y + R + 1, H))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32); dx, dy = np.abs(xx - x), np.abs(yy - y)
    w = max(size * 0.024, 0.9)
    rays = np.exp(-dy / w) * np.exp(-dx / (size * 0.42)) + np.exp(-dx / w) * np.exp(-dy / (size * 0.42))
    du, dv = np.abs((xx - x) + (yy - y)) / 1.414, np.abs((xx - x) - (yy - y)) / 1.414
    rays = rays + 0.45 * (np.exp(-du / w) * np.exp(-dv / (size * 0.14)) + np.exp(-dv / w) * np.exp(-du / (size * 0.14)))
    core = np.exp(-((dx ** 2 + dy ** 2) / (size * 0.06) ** 2)) * 1.1 + np.exp(-((dx ** 2 + dy ** 2) / (size * 0.18) ** 2)) * 0.18
    col = np.array([1.0, 0.90, 0.62] if warm else [0.80, 0.93, 1.0], F32)
    add = (np.clip(rays, 0, 1.5)[..., None] * col + core[..., None]) * (255 * alpha)
    out[y0:y1, x0:x1] = np.clip(out[y0:y1, x0:x1].astype(F32) + add, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------------ l'habillage ----
def _glow(img, bloom, streak):
    """halo des hautes lumières et traînées horizontales (objectif anamorphique, discret) ; uint8 -> uint8."""
    W, H = img.shape[1], img.shape[0]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = cv2.subtract(small, np.full_like(small, 150))
    g = cv2.addWeighted(cv2.GaussianBlur(hi, (0, 0), 3), 0.9 * bloom, cv2.GaussianBlur(hi, (0, 0), 12), 1.3 * bloom, 0)
    if streak > 0:
        hi2 = cv2.subtract(small, np.full_like(small, 205)).astype(F32)
        st = cv2.GaussianBlur(hi2, (0, 0), sigmaX=36, sigmaY=0.7) * (np.array([0.45, 0.80, 1.0], F32) * 2.6 * streak)
        g = cv2.add(g, np.clip(st, 0, 255).astype(np.uint8))
    return cv2.add(img, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR))


def _star(out, x, y, size, alpha, warm=False):
    """reflet en étoile de filtre « cross screen » : quatre longs rayons fins (deux en diagonale, plus courts) et un cœur
    lumineux, en ajout de lumière — il se voit même sur le chrome clair, ses rayons débordent sur le fond."""
    if size < 2 or alpha <= 0.01: return
    H, W = out.shape[:2]; R = int(size)
    x0, x1, y0, y1 = int(max(x - R, 0)), int(min(x + R + 1, W)), int(max(y - R, 0)), int(min(y + R + 1, H))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(F32); dx, dy = np.abs(xx - x), np.abs(yy - y)
    w = max(size * 0.024, 0.9)
    rays = np.exp(-dy / w) * np.exp(-dx / (size * 0.42)) + np.exp(-dx / w) * np.exp(-dy / (size * 0.42))
    du, dv = np.abs((xx - x) + (yy - y)) / 1.414, np.abs((xx - x) - (yy - y)) / 1.414
    rays = rays + 0.45 * (np.exp(-du / w) * np.exp(-dv / (size * 0.14)) + np.exp(-dv / w) * np.exp(-du / (size * 0.14)))
    core = np.exp(-((dx ** 2 + dy ** 2) / (size * 0.06) ** 2)) * 1.1 + np.exp(-((dx ** 2 + dy ** 2) / (size * 0.18) ** 2)) * 0.18
    col = np.array([1.0, 0.90, 0.62] if warm else [0.80, 0.93, 1.0], F32)
    add = (np.clip(rays, 0, 1.5)[..., None] * col + core[..., None]) * (255 * alpha)
    out[y0:y1, x0:x1] = np.clip(out[y0:y1, x0:x1].astype(F32) + add, 0, 255).astype(np.uint8)



def _douceur(img, force):
    """le halo doux des seules très hautes lumières (le reflet, le soleil, le gel) : uint8 -> uint8."""
    W, H = img.shape[1], img.shape[0]
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = cv2.subtract(small, np.full_like(small, 228))
    g = cv2.addWeighted(cv2.GaussianBlur(hi, (0, 0), 3), 1.2 * force, cv2.GaussianBlur(hi, (0, 0), 10), 1.6 * force, 0)
    return cv2.add(img, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR))


class _Brume:
    """la traversée du nuage : des voiles de brume (bruit fractal) qui filent vers la caméra, de plus en plus clairsemés."""
    def __init__(self):
        rng = np.random.default_rng(31); w, h = 720, 540
        acc = np.zeros((h, w), F32)
        for k, a in ((6, 1.0), (12, 0.55), (24, 0.30), (48, 0.16), (96, 0.08)):           # bruit fractal 2D
            acc += cv2.resize(rng.random((max(h * k // w, 2), k)).astype(F32), (w, h), interpolation=cv2.INTER_CUBIC) * a
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        self.tex = np.clip((acc - 0.35) / 0.45, 0, 1) ** 1.4
        self.depth = [0.35 + i * 0.36 for i in range(6)]

    def __call__(self, base, t, dens):
        """pose la brume sur base (float RGB 0-1) ; dens : 1 dans le nuage, 0 dehors."""
        if dens <= 0.002: return base
        H, W = base.shape[:2]
        out = base * (1 - dens * 0.92) + np.array([0.74, 0.81, 0.92], F32) * dens * 0.92        # le gris-bleu lumineux du nuage
        for i, z0 in enumerate(self.depth):
            z = ((z0 - (t - 0.4) * 1.6) % 2.2) + 0.15                                     # chaque voile avance vers nous
            sc = 1.0 / z; a = _ease((2.3 - z) / 0.6) * _ease((z - 0.15) / 0.25) * dens
            if a < 0.01: continue
            M = cv2.getRotationMatrix2D((360, 270), 7 * i + t * 4, sc * W / 720)
            M[:, 2] += (W / 2 - 360, H / 2 - 270)
            lay = cv2.warpAffine(self.tex, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            sh = cv2.warpAffine(self.tex, M + np.float32([[0, 0, 10], [0, 0, 14]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            col = np.array([0.98, 0.99, 1.0], F32) - (np.clip(sh - lay, 0, 1) * 0.55)[..., None] * np.array([0.55, 0.42, 0.18], F32)
            m = (lay * a * 0.80)[..., None]
            out = out * (1 - m) + col * m
        return out


def _rot(L, ang, sc=1.0):
    """un calque tourné (degrés) et mis à l'échelle autour de son centre."""
    h, w = L.a.shape; n = int(max(w, h) * 1.45 * max(sc, 0.05)) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[:, 2] += (n / 2 - w / 2, n / 2 - h / 2)
    f = lambda x: cv2.warpAffine(x, M, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return T.Layer(f(L.rgb), f(L.a), None if L.fill is None else f(L.fill))


class _CochonHD:
    """le cochon chrome en grand (pig_chrome_hd.rgba.gz : 96 vues 512 x 512 d'un tour, rendues par moteur-3d/p3d/pigchrome.c
    avec la focale 4.2), cerné d'un fin trait bleu nuit et d'une lueur cyan comme les lettres. Vue 48 : de face."""
    PATH = os.path.join(HERE, "pig_chrome_hd.rgba.gz")
    def __init__(self, hauteur):
        raw = np.frombuffer(gzip.open(self.PATH).read(), np.uint8).reshape(96, 512, 512, 4)
        aa = raw[..., 3].max(0); ys, xs = np.nonzero(aa > 8)
        self.raw = raw[:, max(ys.min() - 6, 0):ys.max() + 7, max(xs.min() - 6, 0):xs.max() + 7]
        self.sc = hauteur / (ys.max() - ys.min()); self.cache = {}
        feet = (self.raw[..., 3].max(0) > 8).any(1).nonzero()[0].max()
        self.feet = feet * self.sc
    def layer(self, ang, scale=1.0):
        i = int(round(ang / (2 * np.pi) * 96)) % 96; q = round(scale * 40) / 40; key = (i, q)
        if key in self.cache: return self.cache[key]
        if len(self.cache) > 260: self.cache.clear()
        fr = self.raw[i]; sc = self.sc * q
        w, h = max(int(fr.shape[1] * sc), 1), max(int(fr.shape[0] * sc), 1)
        a = fr[..., 3].astype(F32) / 255; rgb = fr[..., :3].astype(F32) / 255 * a[..., None]
        rgb = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        pad = int(26 * q) + 4
        rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        ring = np.clip(cv2.dilate(a, np.ones((5, 5), np.uint8)) - a, 0, 1)
        glow = np.clip(cv2.GaussianBlur(a, (0, 0), 9 * q + 1) * 0.9, 0, 1) * 0.55
        P = np.zeros(rgb.shape, F32); A = np.zeros(a.shape, F32)
        P, A = T.over(P, A, np.array([0.45, 0.85, 1.0], F32) * glow[..., None], glow)
        P, A = T.over(P, A, np.array([0.02, 0.06, 0.22], F32) * ring[..., None], ring)
        P, A = T.over(P, A, rgb, a)
        L = T.Layer(P, A, a); L.pad = pad; self.cache[key] = L
        return L
    def put(self, img, cx, feet_y, ang, scale=1.0, alpha=1.0, add=None):
        L = self.layer(ang, scale); q = round(scale * 40) / 40
        T.put(img, L, cx - L.w / 2, feet_y - (self.feet * q + L.pad), alpha, add=add)
        return L


class _Intro:
    """le logo : le cochon chrome sort des nuages en tournant, « Canal » et « Pork » en chrome jaillissent de derrière
    lui par paires, il saute, fait un tour et se pose de face entre les deux mots, comme sur le logo de la chaîne."""
    def __init__(self):
        self.k = CH_ / 576
        self.cam = _Camera()
        self.brume = _Brume()
        self.cx, self.base = 720.0, 560.0                                                         # centre et ligne de pied du logo
        size = 150; self.size = size
        self.pig = _CochonHD(300)
        gapL, gapR = 112, 104
        self.letters = []
        order = {("Canal", 4): 0, ("Pork", 0): 0, ("Canal", 3): 1, ("Pork", 1): 1, ("Canal", 2): 2, ("Pork", 2): 2,
                 ("Canal", 1): 3, ("Pork", 3): 3, ("Canal", 0): 4}                              # l+P, a+o, n+r, a+k, puis le C
        for wd in ("Canal", "Pork"):
            Wd = AE.chrome(wd, size, "argent")
            x0 = self.cx - gapL - Wd.adv - Wd.pad if wd == "Canal" else self.cx + gapR - Wd.pad
            y0 = self.base - Wd.y1
            for i in range(len(wd)):
                L = AE.chrome(wd, size, "argent", only=i); cols = np.nonzero(L.a.max(0) > 0.02)[0]
                c0, c1 = int(cols[0]), int(cols[-1]) + 1; rows = np.nonzero(L.fill.max(1) > 0.3)[0]
                sub = T.Layer(L.rgb[:, c0:c1].copy(), L.a[:, c0:c1].copy(), L.fill[:, c0:c1].copy())
                self.letters.append(dict(L=sub, x=x0 + c0, y=y0, top=y0 + rows[0], land=PAIRS[order[(wd, i)]]))
        self.TAG = AE.humaniste("100 % NUMÉRIQUE", 34, 500, col=(0.05, 0.22, 0.55), tracking=0.32, ombre=None, lueur=0.95)

    # --- le monde après l'objectif
    def bob(self, t): return 3.0 * np.sin(t * 2.1), 2.5 * np.sin(t * 1.7 + 1.0)                # le logo flotte

    def hero_scale(self, t): return 1.0 + 0.045 * _ease((t - HIT) / (DUR - HIT))              # on s'approche doucement

    def scene(self, t):
        W, H, k = CW, CH_, self.k
        z = 1.16 - 0.12 * _eout((t - 1.50) / 0.75) + 0.05 * _ease((t - 2.4) / (DUR - 2.4))      # on monte au-dessus de la mer de nuages
        bg = AE.ciel(z, 0.0, -25.0 * _ease((t - 1.5) / 1.2)).astype(F32) / 255
        if t > KEY_ON - 0.05:                                                                   # les rubans de lumière
            rv = _eout((t - KEY_ON) / 0.85, 2)
            pulse = 1.0 + 0.9 * np.exp(-max(t - HIT, 0) / 0.35) * (t > HIT)
            bg = bg + AE.rubans(t, W, H, reveal=rv, force=0.70 * pulse)
        dens = 1.0 - _ease((t - 1.45) / 0.50)
        out = self.brume(bg, t, dens)
        img = (np.clip(out, 0, 1) * 255).astype(np.uint8)
        if t > KEY_ON - 0.12:                                                                   # le soleil éclate à la sortie du nuage
            e = np.exp(-max(t - KEY_ON, 0) / 0.45) * _ease((t - (KEY_ON - 0.12)) / 0.12)
            if e > 0.01:
                yy, xx = np.mgrid[0:H:4, 0:W:4].astype(F32)
                g = np.exp(-(((xx + 0.04 * W) / (0.36 * W)) ** 2 + ((yy - 0.02 * H) / (0.34 * H)) ** 2)) * e * 0.62
                g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
                img = cv2.add(img, (g[..., None] * np.array([255, 245, 225], F32)).astype(np.uint8))
                _star(img, int(0.03 * W), int(0.05 * H), 380 * e, 0.75 * e, warm=True)
        if t > HIT - 0.3: AE.bulles(img, t, HIT - 0.3, DUR, (W * 0.10, H * 0.30, W * 0.90, H * 0.92), n=5, seed=9)
        self.hero(img, t)
        return img

    def pig_state(self, t):
        """(x, ligne de pied, angle, échelle, alpha) : il monte des nuages en vrille, grandit, puis saute et se pose de face."""
        FRONT = np.pi
        if t < HIT:
            u = (t - (KEY_ON - 0.05)) / 0.55
            sc = 1.18 * _back(u, 2.0); al = _cl(u * 3)
            rise = (1 - _eout(u, 3)) * 260
            ang = FRONT + 5.5 * np.pi * (1 - _eout((t - (KEY_ON - 0.05)) / 1.15, 2)) + 0.9 * np.sin((t - KEY_ON) * 2.2)
            return self.cx, self.base + rise + 40, ang, sc, al
        u = _cl((t - HIT) / 0.42)
        hop = 175 * np.sin(np.pi * u) if u < 1 else 0.0
        sc = 1.18 + (1.0 - 1.18) * _eout(u, 2)
        ang = FRONT + 0.9 * np.sin((HIT - KEY_ON) * 2.2) * (1 - _ease(u)) + 2 * np.pi * _ease(u)
        y = self.base + 40 * (1 - _eout(u, 2)) - hop
        if u >= 1:                                                                              # atterrissage : petit écrasement, puis il se balance
            d = t - HIT - 0.42
            sc *= 1 + 0.07 * np.exp(-d / 0.09) * np.cos(d * 38)
            ang = FRONT + 0.20 * np.sin(d * 2.4) * _ease(d / 0.5)
        return self.cx, y, ang, sc, 1.0

    def hero(self, img, t):
        W, H, k = CW, CH_, self.k
        bx, by = self.bob(t); hs = self.hero_scale(t)
        ox, oy = self.cx + bx, self.base - 120 + by
        def place(x, y): return ox + (x - self.cx) * hs, oy + (y - (self.base - 120)) * hs
        # les lettres jaillissent de derrière le cochon, par paires
        for d in self.letters:
            land = d["land"]; u = (t - (land - 0.24)) / 0.24
            if u <= 0: continue
            L = d["L"]; fx, fy = place(d["x"] + L.w / 2, d["y"] + L.h / 2)
            e = _eout(u, 3); x = ox + (fx - ox) * e; y = oy + (fy - oy) * e
            sc = (0.20 + 0.80 * _back(u, 2.4)) * hs
            LL = AE._scaled(L, sc)
            gl = AE.reflet(LL, (t - (HIT + 0.10 + 0.04 * (d["x"] - 300) / 100)) / 0.55, largeur=0.20, force=0.85) if t > HIT else None
            T.put(img, LL, x - LL.w / 2, y - LL.h / 2, min(1.0, u * 3), add=gl)
        # le cochon
        x, fy, ang, sc, al = self.pig_state(t)
        if sc > 0.03 and al > 0:
            px, py = place(x, fy)
            L = self.pig.layer(ang, sc * hs)
            gl = AE.reflet(L, (t - (HIT + 0.55)) / 0.45, largeur=0.30, force=0.6) if t > HIT + 0.55 else None
            self.pig.put(img, px, py, ang, sc * hs, al, add=gl)
        # éclats : les lettres qui se posent, le cochon qui atterrit, le clin d'œil sur la couronne
        for d in self.letters:
            v = (t - (d["land"] - 0.02)) / 0.40
            if 0 < v < 1:
                x_, y_ = place(d["x"] + d["L"].w * 0.7, d["top"] + 6); T.put_sparkle(img, x_, y_, 11 * k * np.sin(np.pi * v), np.sin(np.pi * v) ** 0.6)
        cx_, cy_ = place(self.cx + 4, self.base - 300 * 0.93)
        for t0, sz, warm in ((KEY_ON + 0.25, 70, False), (HIT + 0.44, 90, False), (WINK - 0.04, 110, True)):
            v = (t - t0) / 0.55
            if 0 < v < 1: e = np.sin(np.pi * v) ** 0.8; _star(img, cx_, cy_, sz * k * e, e, warm=warm); T.put_sparkle(img, cx_, cy_, 12 * k * e, e, warm=warm)
        if t > HIT + 0.6:                                                                       # quelques scintillements sur le chrome
            for (fx, fy, ph) in ((0.20, 0.47, 0.3), (0.77, 0.46, 2.1), (0.36, 0.52, 3.6)):
                tw = max(0.0, np.sin((t - HIT) * 3.2 + ph)) ** 8
                if tw > 0.03: T.put_sparkle(img, fx * W, fy * H, 10 * k * (0.5 + 0.5 * tw), tw)
        if t > TAG:                                                                             # le slogan
            a = _ease((t - TAG) / 0.40); L = self.TAG; x_, y_ = place(self.cx, self.base + 52)
            T.put(img, L, x_ - L.adv / 2 - L.pad, y_ - L.y0 + (1 - a) * 10 * k, a)

    def frame(self, t):
        W, H, k = CW, CH_, self.k
        if t < 0.20: return np.zeros((H, W, 3), np.uint8)
        img = self.scene(t) if t >= 0.40 else np.zeros((H, W, 3), np.uint8)
        img = _douceur(img, 0.30 + (0.30 if KEY_ON < t < KEY_ON + 0.6 else 0.0))
        if t < 1.06:                                                                            # l'appareil, vu de face, et son diaphragme
            S_ = 0.86 + 0.14 * _back((t - 0.20) / 0.25, 2.2) if t < 0.80 else 1 + 3.4 * _cl((t - 0.80) / 0.26) ** 2.4
            ap = 0.03
            for t0, v in ((0.45, 0.30), (0.61, 0.50), (0.77, 0.70)):
                if t >= t0: ap = ap + (v - ap) * _back((t - t0) / 0.09, 2.0)
            if t > 0.80: ap = ap + (1.35 - ap) * _ease((t - 0.80) / 0.16)
            psi = -0.30 * (1 - _ease((t - 0.20) / 0.30)); light = _ease((t - 0.20) / 0.14); led = 1.0 if t > 0.22 else 0.0
            scene = img.astype(F32) / 255
            if t > 0.80:
                z = 1.10 - 0.10 * _ease((t - 0.80) / 0.26)
                scene = cv2.warpAffine(scene, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            img = (np.clip(self.cam.draw(scene, S_, ap, psi, light, led), 0, 1) * 255).astype(np.uint8)
        if t > FLASH - 0.05:                                                                    # le flash de la photo
            w = _cl((t - (FLASH - 0.05)) / 0.10); w = w if t < FLASH + 0.1 else 1 - 0.45 * _cl((t - FLASH - 0.1) / 0.35)
            img = cv2.addWeighted(img, 1 - w, np.full_like(img, 255), w, 0)
        return img


def _fit(img, W, H):
    """la composition 4:3 dans une image W x H : redimensionnée ; pour un autre format (Short vertical), posée au milieu, le ciel
    prolongé au-dessus et le sol en dessous (la première et la dernière ligne, étirées : le studio continue)."""
    if (W, H) == (CW, CH_): return img
    if abs(W / H - CW / CH_) < 0.01: return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    sc = min(W / CW, H / CH_); w, h = int(CW * sc), int(CH_ * sc); x0, y0 = (W - w) // 2, (H - h) // 2
    mid = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    out = np.zeros((H, W, 3), np.uint8)
    top = cv2.resize(cv2.blur(mid[:3], (61, 1)), (W, 1), interpolation=cv2.INTER_LINEAR).astype(F32)
    bot = cv2.resize(cv2.blur(mid[-3:], (61, 1)), (W, 1), interpolation=cv2.INTER_LINEAR).astype(F32)
    if y0 > 0:
        g = np.linspace(0.35, 1.0, y0, dtype=F32)[:, None, None]; out[:y0] = (top[-1:] * g).astype(np.uint8)
        g = np.linspace(1.0, 0.35, H - y0 - h, dtype=F32)[:, None, None]; out[y0 + h:] = (bot[:1] * g).astype(np.uint8)
    out[y0:y0 + h, x0:x0 + w] = mid
    return out


def build_intro(W, H, FPS):
    I = _Intro()
    return DUR, (lambda t: _fit(I.frame(t), W, H)), build_audio()
