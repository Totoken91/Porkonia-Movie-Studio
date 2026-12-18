"""L'intro de chaîne du rendu Canal Pork digicam, « Canal Pork 2004 » (5,6 s), en IMAGES DE SYNTHÈSE (refaite le 18 déc. 2026 :
Kenny trouvait la première, toute en 2D, « assez moche »). Le pendant de l'intro « banc-titre fanfare » du rendu VHS ; elle en
garde l'ADN sonore : les clochettes sol-si-ré, l'accord Cmaj9 au piano électrique FM, les lettres qui arrivent par paires depuis
le centre (l+P, a+o, n+r, a+k, puis le C), le petit « ti-ling » de la fin.

  0,20 s  dans le noir, un appareil photo PORKON argenté s'allume face à nous : la diode s'allume, l'objectif sort ;
  0,45 s  le diaphragme s'ouvre en trois crans, sur les trois clochettes (sol, si, ré) : derrière, des reflets dans le noir ;
  0,80 s  on plonge dans l'objectif ;
  1,05 s  le monde Canal Pork 2004, dans la pénombre : un cochon en chrome, couronné d'or, tourne sur un podium-médaillon en
          or gravé de la pastille, un trait de lumière glisse sur lui ; la caméra tourne tout près ;
  1,85 s  l'accord : la lumière s'allume d'un coup, le néon cyan de l'anneau géant grésille et s'allume, la caméra recule ;
  2,10 s  « Canal » et « Pork » sortent du sol miroir par paires, en laque bordeaux et or, une clochette et un éclat chacune ;
  2,95 s  le logo complet : une impulsion de lumière fait le tour de l'anneau (avec son reflet d'objectif), un reflet passe
          sur les lettres, cascade d'éclats ;
  3,30 s  « 100 % NUMÉRIQUE » s'affiche dessous (comme les chaînes qui annonçaient le passage au numérique) ;
  4,25 s  le cochon s'est arrêté de trois quarts face à nous : éclat dans l'œil, « ti-ling » ;
  5,15 s  FLASH : l'appareil prend la photo, et l'émission commence dans le blanc.

La 3D vient de la plaque intro3d/plaque_2004.mp4 (1440 x 1080, 50 i/s), rendue par intro3d_rendu.py avec le moteur
moteur-3d/p3d (scène : moteur-3d/p3d/intro2004.c ; mouvements : intro3d_anim.py). Elle n'est pas dans le dépôt (les .mp4 y
sont ignorés) : le premier build_intro la fabrique (≈ 20 min sur 2 cœurs), ensuite elle sert telle quelle. Ce module
l'habille : l'appareil et son diaphragme, les halos et les traînées de lumière, les éclats, le reflet d'objectif, le slogan,
le flash, et le son.

    DUR, frame, audio = build_intro(1440, 1080, 50)     # frame(t) -> image RGB uint8 ; audio : mono 48 kHz, brut
Toute taille d'image : la composition est en 4:3 ; ailleurs (Short vertical) elle est posée au milieu sur un fond flou.
"""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import y2k_titles as T
import digicam_sfx as S
import intro3d_anim as A
import intro3d_lettres as LT

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.join(HERE, "intro3d", "plaque_2004.mp4")
POL = os.path.join(HERE, "polices")
DUR = A.DUR
PAIRS, KEY_ON = A.PAIRS, A.KEY_ON
HIT, TAG, WINK, FLASH = 2.95, 3.30, 4.25, 5.15
P0 = 0.40                                   # début de la plaque 3D
CW, CH_ = 1440, 1080                        # la composition (4:3)
F32 = np.float32

def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _back(x, s=1.7): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)


# ------------------------------------------------------------------------------------------------ le son ---------
def _neon_buzz():
    """le néon qui s'allume : un bourdonnement électrique qui grésille au rythme du clignotement de l'image (intro3d_anim)."""
    d = 0.5; t = np.arange(int(d * S.SR)) / S.SR
    hum = sum(np.sin(2 * np.pi * 100 * h * t + h) / h for h in range(1, 9))
    crackle = np.random.default_rng(3).normal(0, 1, len(t)) * 0.6
    g = np.zeros(len(t))
    for i, on in enumerate([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1]):
        g[int(i * 0.02 * S.SR):int((i + 1) * 0.02 * S.SR)] = on
    g[int(0.22 * S.SR):] = np.exp(-(t[int(0.22 * S.SR):] - 0.22) / 0.10)                 # tient, puis se fond dans l'accord
    g = np.convolve(g, np.ones(48) / 48, mode="same")
    return S.bp((hum + crackle) * g, 90, 3500) * 0.25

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
    m.add(T_, _neon_buzz(), -16)                                               # le néon de l'anneau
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


# ------------------------------------------------------------------------------------------------ la plaque 3D ---
class _Plate:
    """lit la plaque image par image (un ffmpeg qui avance ; il repart si on recule ou saute loin)."""
    @staticmethod
    def _probe(path):
        info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames",
                               "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
        return info if len(info) == 3 and info[2].isdigit() else None

    def __init__(self):
        if self._probe(PLATE) is None:                                                        # pas dans le dépôt (les .mp4 y sont ignorés) :
            print("y2k_intro : je fabrique la plaque 3D de l'intro (une seule fois, ≈ 20 min)...", flush=True)   # on la rend au premier usage
            subprocess.run(["python3", os.path.join(HERE, "intro3d_rendu.py")], check=True)
        path = PLATE; info = self._probe(PLATE)
        self.path = path; self.w, self.h, self.n = int(info[0]), int(info[1]), int(info[2])
        self.p, self.i, self.buf = None, -1, None

    def _open(self, i):
        if self.p: self.p.kill(); self.p.wait()
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{i / 50.0:.4f}", "-i", self.path, "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.i = i - 1

    def get(self, i):
        i = min(max(i, 0), self.n - 1)
        if i == self.i and self.buf is not None: return self.buf
        if self.p is None or i < self.i or i > self.i + 25: self._open(i)
        nb = self.w * self.h * 3
        while self.i < i:
            b = self.p.stdout.read(nb)
            if len(b) < nb: self.i = i; break
            self.buf = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3); self.i += 1
        if self.buf.shape[0] != CH_: self.buf = cv2.resize(self.buf, (CW, CH_), interpolation=cv2.INTER_LINEAR)
        return self.buf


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


class _Intro:
    def __init__(self):
        self.k = CH_ / 576
        self.plate = _Plate()
        self.cam = _Camera()
        self.ang, _ = A.turntable()
        lay, adv = LT.layout()
        self.tops = {}                                                                         # le haut de chaque lettre, en 3D
        c, s = np.cos(A.YAW), np.sin(A.YAW)
        for i, (wd, ch, x0, x1, top) in enumerate(lay):
            sg = -1 if wd == "Canal" else 1
            xw = (x0 + x1) / 2 - (adv["Canal"] if wd == "Canal" else 0)                      # dans le repère du mot (pivot = bout intérieur)
            q = np.array([xw, top, -0.22]) * A.WS
            ca, sa = np.cos(-sg * A.YAW), np.sin(-sg * A.YAW)
            self.tops[(wd, i if wd == "Canal" else i - 5)] = np.array([sg * A.GAP + ca * q[0] + sa * q[2], q[1], -sa * q[0] + ca * q[2]])
        self.TAGL = T.text_layer("100 % NUMÉRIQUE", 16 * self.k, "label", tracking=0.32)
        self.disc = {}

    def pig_point(self, P, t):
        """un point du cochon (repère du modèle : pattes en y = 0, regarde vers +z) dans la scène, à l'instant t."""
        a = self.ang[min(int(round(t * A.FPS)), len(self.ang) - 1)]
        x, y, z = P[0] * A.PS, P[1] * A.PS + A.CH, P[2] * A.PS
        return np.array([np.cos(a) * x + np.sin(a) * z, y, -np.sin(a) * x + np.cos(a) * z])

    def scr(self, P, t):
        x, y, z = A.project(P, t, CW, CH_); return x, y, z > 0.1

    def ghost(self, r, col):
        key = (int(r), col)
        if key not in self.disc:
            n = int(r * 2 + 6); c = n / 2; yy, xx = np.mgrid[0:n, 0:n].astype(F32); d = np.hypot(xx - c, yy - c) / r
            a = np.clip((1 - d) / 0.6, 0, 1) * (0.5 + 0.5 * d ** 2)
            self.disc[key] = T.Layer(np.array(col, F32) * a[..., None], a)
        return self.disc[key]

    def flare(self, out, t):
        """le reflet d'objectif qui suit l'impulsion de lumière sur l'anneau (seulement quand elle est au-dessus du sol)."""
        if not HIT - 0.05 < t < HIT + 0.85: return
        _, _, _, _, _, chase, pulse = A.lights(t)
        e = max(np.cos(chase), 0) ** 0.7 * pulse / 4.0
        if e < 0.02: return
        P = np.array([A.RR * np.sin(chase), A.RR * np.cos(chase), A.RZ - A.RT * 0.8])
        sx, sy, ok = self.scr(P, t)
        if not ok: return
        k = self.k; W, H = CW, CH_
        y0, y1 = int(max(sy - 30 * k, 0)), int(min(sy + 30 * k, H))
        if y1 > y0:
            xx = np.arange(W, dtype=F32)[None, :]; yy = np.arange(y0, y1, dtype=F32)[:, None]
            st = np.exp(-((yy - sy) / (2.6 * k)) ** 2) * np.exp(-np.abs(xx - sx) / (0.11 * W)) * 0.9 * e
            st = st + np.exp(-((yy - sy) ** 2 + (xx - sx) ** 2) / (16 * k) ** 2) * 0.8 * e
            add = st[..., None] * np.array([0.55, 0.85, 1.0], F32)
            out[y0:y1] = np.clip(out[y0:y1].astype(F32) + add * 255, 0, 255).astype(np.uint8)
        cx, cy = W / 2, H / 2
        for fct, r, col in ((0.45, 14, (0.4, 0.9, 1.0)), (1.30, 30, (1.0, 0.45, 0.8)), (1.70, 9, (1.0, 0.85, 0.4)), (2.20, 46, (0.5, 0.7, 1.0))):
            gx, gy = sx + (cx - sx) * fct, sy + (cy - sy) * fct; D = self.ghost(r * k, col)
            T.put(out, D, gx - D.w / 2, gy - D.h / 2, 0.30 * e)

    def sparkles(self, out, t):
        k = self.k
        def at(P, t0, dur=0.38, size=12, warm=False, peak=1.0):
            u = (t - t0) / dur
            if 0 < u < 1:
                x, y, ok = self.scr(P, t)
                if ok: T.put_sparkle(out, x, y, size * k * np.sin(np.pi * u) * peak, np.sin(np.pi * u) ** 0.6, warm)
        crown = self.pig_point((0, 1.80, 0.9), t)
        at(crown, 1.05, 0.40, 11)                                                             # le premier reflet dans le noir
        at(crown, KEY_ON - 0.02, 0.45, 16, warm=True)                                         # la lumière s'allume
        for i, land in enumerate(PAIRS):                                                      # chaque paire de lettres (l+P ... C) : un éclat chacune
            for key in ([("Canal", 4 - i), ("Pork", i)] if i < 4 else [("Canal", 0)]):
                at(self.tops[key] + np.array([0, 0.10, 0]), land - 0.02, 0.36, 12, warm=True)
        for j, (P, dt) in enumerate(((crown, 0.02), (self.tops[("Canal", 0)], 0.10), (self.tops[("Pork", 3)], 0.17),
                                     (np.array([0, A.RR + A.RT, A.RZ]), 0.24), (np.array([0, A.CH, -A.CR]), 0.31))):
            at(P, HIT + dt, 0.42, 15 if j == 0 else 12, warm=j % 2 == 0)                     # cascade d'éclats sur le logo complet
        if t > HIT + 0.7:                                                                     # puis quelques scintillements
            for j, (P, ph) in enumerate(((crown, 0.3), (self.tops[("Canal", 4)], 1.9), (self.tops[("Pork", 0)], 3.1),
                                         (np.array([-A.RR * 0.71, A.RR * 0.71, A.RZ]), 4.4))):
                tw = max(0.0, np.sin((t - HIT) * 3.6 + ph)) ** 6
                if tw > 0.02:
                    x, y, ok = self.scr(P, t)
                    if ok: T.put_sparkle(out, x, y, 9 * k * (0.5 + 0.5 * tw), tw, warm=j % 2 == 1)
        if WINK - 0.04 < t < WINK + 0.55:                                                     # le clin d'œil : une étoile dans l'œil
            u = (t - (WINK - 0.04)) / 0.59; e = np.sin(np.pi * u) ** 0.8
            x, y, ok = self.scr(self.pig_point((-0.2, 1.26, 1.37), t), t)
            if ok: _star(out, x, y, 75 * k * e, e); T.put_sparkle(out, x, y, 14 * k * e, e)
        for t0, P, sz in ((KEY_ON - 0.01, crown, 60), (HIT + 0.02, crown, 70)):                # des étoiles sur la couronne (lumière, logo)
            u = (t - t0) / 0.45
            if 0 < u < 1:
                x, y, ok = self.scr(P, t)
                if ok: _star(out, x, y, sz * k * np.sin(np.pi * u) ** 0.7, np.sin(np.pi * u), warm=True)

    def frame(self, t):
        W, H, k = CW, CH_, self.k
        if t < 0.20: return np.zeros((H, W, 3), np.uint8)
        if t >= P0:
            key, env, *_ = A.lights(t)
            bloom = 0.55 + 0.9 * max(env - 1.0, 0) + (0.35 if HIT < t < HIT + 0.9 else 0)
            img = _glow(self.plate.get(int(round((t - P0) * A.FPS))), bloom, 0.7 if t > KEY_ON else 0.4)
        else:
            img = np.zeros((H, W, 3), np.uint8)
        if t < 1.06:                                                                          # l'appareil, vu de face, et son diaphragme
            S_ = 0.86 + 0.14 * _back((t - 0.20) / 0.25, 2.2) if t < 0.80 else 1 + 3.4 * _cl((t - 0.80) / 0.26) ** 2.4
            steps = [(0.45, 0.30), (0.61, 0.50), (0.77, 0.70)]; ap = 0.03
            for t0, v in steps:
                if t >= t0: ap = ap + (v - ap) * _back((t - t0) / 0.09, 2.0)
            if t > 0.80: ap = ap + (1.35 - ap) * _ease((t - 0.80) / 0.16)
            psi = -0.30 * (1 - _ease((t - 0.20) / 0.30))
            light = _ease((t - 0.20) / 0.14)
            led = 1.0 if t > 0.22 else 0.0
            scene = img.astype(F32) / 255
            if t > 0.80:                                                                      # le monde 3D se rapproche aussi un peu
                z = 1.10 - 0.10 * _ease((t - 0.80) / 0.26)
                scene = cv2.warpAffine(scene, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            out = self.cam.draw(scene, S_, ap, psi, light, led)
            img = (np.clip(out, 0, 1) * 255).astype(np.uint8)
        else:
            img = img.copy()
        self.flare(img, t)
        self.sparkles(img, t)
        if t > TAG:                                                                           # le slogan, sous le logo
            a = _cl((t - TAG) / 0.30); L = self.TAGL
            x_c = self.scr(np.array([0, 0, 0]), t)[0]
            y = H * 0.885
            T.put(img, L, x_c - L.adv / 2 - L.pad, y - L.y0, a)
            for sgn in (-1, 1): T.put_sparkle(img, x_c + sgn * (L.adv / 2 + 16 * k), y + (L.y1 - L.y0) / 2, 7 * k, a, warm=True)
        if t > FLASH - 0.05:                                                                  # le flash de la photo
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
