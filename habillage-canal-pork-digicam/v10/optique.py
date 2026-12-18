"""Optique PORKON et utilitaires de rendu issus de l'habillage digicam."""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
POL = "polices"
CW, CH_ = 1440, 1080
F32 = np.float32
def _cl(x): return min(max(x, 0.0), 1.0)
def _ease(x): x = _cl(x); return x * x * (3 - 2 * x)
def _eout(x, p=3): return 1 - (1 - _cl(x)) ** p
def _back(x, s=1.7): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)


# ------------------------------------------------------------------------------------------------ le son ---------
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
