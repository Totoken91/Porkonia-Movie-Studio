"""L'intro de chaîne du rendu Canal Pork digicam, « Canal Pork 2004 » (5,6 s, toute taille, toute cadence).
C'est le pendant de l'intro « banc-titre fanfare » du rendu VHS, et elle en garde l'ADN : les clochettes sol-si-ré,
l'accord Cmaj9 au piano électrique FM, les lettres qui arrivent par paires depuis le centre (l+P, a+o, n+r, a+k, puis le C),
le petit « ti-ling » de la fin. Là où la télé VHS « accroche le signal », ici c'est l'APPAREIL PHOTO qui s'allume.

  0,20 s  l'écran de l'appareil s'allume (moteur de l'objectif qui sort, « pi-po ») ;
  0,32 s  l'écran de démarrage de l'appareil : PORKON, la marque d'appareils photo de Porkonia, en chrome argent,
          sur les trois clochettes de la chaîne (sol, si, ré) jouées comme une mélodie de démarrage ;
  1,05 s  souffle et éclair blanc : on entre dans le monde Canal Pork 2004 — ciel numérique bleu nuit, rayons qui tournent,
          bokeh or et cyan, bulles qui montent, et l'HORIZON CHROME (ligne d'or, bordeaux dessous) ;
  1,15 s  la bulle de verre arrive du fond en tournoyant, le cochon chrome dedans ; elle se pose sur l'accord (impact grave),
          gigote comme de la gelée, gerbe d'éclats ;
  2,10 s  les lettres en chrome arrivent par paires depuis le centre, une clochette chacune (do, mi, sol, si, do) ;
  2,95 s  le logo complet : accord, cascade d'éclats, un LENS FLARE traverse l'écran, un reflet passe sur les lettres ;
  3,30 s  « 100 % NUMÉRIQUE » s'affiche dessous (comme les chaînes qui annonçaient le passage au numérique) ;
  4,25 s  la bulle fait un clin d'œil d'éclat ✦ avec le « ti-ling » ;
  5,15 s  FLASH : l'appareil prend la photo (déclic rond), et l'émission commence dans le blanc.

    DUR, frame, audio = build_intro(1440, 1080, 50)     # frame(t) -> image RGB uint8 ; audio : mono 48 kHz, brut
"""
import os, numpy as np, cv2
import y2k_titles as T
import digicam_sfx as S

DUR = 5.6
F32 = np.float32
PAIRS = [2.10, 2.30, 2.50, 2.70, 2.90]
HIT, TAG, WINK, FLASH = 2.95, 3.30, 4.25, 5.15

def _cl(x): return min(max(x, 0.0), 1.0)


# ------------------------------------------------------------------------------------------------ le son ---------
def build_audio():
    m = S.Mix(DUR)
    m.add(0.20, S.power_on(), -3)
    for i, f in enumerate((783.99, 987.77, 1174.66)):                          # les clochettes de la chaîne = mélodie de démarrage
        m.add(0.45 + i * 0.16, S.reverb(S.fm_bell(f, 1.4, 0.22), 1.6, 0.35), 0)
    m.add(0.80, S.whoosh(0.35, 400, 9000, 0.5), -8)
    m.add(1.05, S.sparkle(5, seed=1, amp=0.09), -6)
    m.add(1.15, S.whoosh(0.72, 150, 3000, 0.6, seed=3), -6)                    # la bulle qui arrive du fond
    T_ = 1.85
    m.add(T_, S.boom(0.7), -2)
    for i, f in enumerate((130.81, 196.0, 246.94, 293.66, 329.63)):          # l'accord Cmaj9 du jingle, au piano électrique FM
        m.add(T_ + i * 0.012, S.fm_note(f, 2.6, 0.22), -1)
    m.add(T_, S.fm_note(65.41, 2.6, 0.34, ratio=1, index=0.6), -1)
    m.add(T_, S.pad([261.63, 329.63, 392.0, 493.88, 587.33], DUR - T_, 0.20, attack=0.5, release=0.6), -4)
    m.add(T_ + 0.05, S.bloop(0.16), -6); m.add(T_ + 0.18, S.bloop(0.10), -9)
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


# ------------------------------------------------------------------------------------------------ l'image --------
class _Intro:
    def __init__(self, W, H):
        self.W, self.H = W, H; k = self.k = min(W / 768, H / 576)
        rng = np.random.default_rng(2004)
        yy, xx = np.mgrid[0:H, 0:W].astype(F32); self.xx, self.yy = xx, yy
        v = yy / H
        sky = np.stack([0.01 + 0.10 * v ** 2, 0.02 + 0.16 * v ** 1.6, 0.10 + 0.38 * v ** 1.2], -1)      # bleu nuit qui s'éclaircit vers l'horizon
        hz = self.hz = H * 0.74
        below = np.clip((yy - hz) / (H - hz), 0, 1)[..., None]
        ground = np.array([0.20, 0.02, 0.07], F32) * (1 - below) + np.array([0.04, 0.0, 0.02], F32) * below   # bordeaux sous l'horizon
        self.base = np.where((yy < hz)[..., None], sky, ground).astype(F32)
        self.line = (np.exp(-((yy - hz) / (2.2 * k)) ** 2)[..., None] * np.array([1.6, 1.25, 0.6], F32)
                     + np.exp(-((yy - hz) / (26 * k)) ** 2)[..., None] * np.array([0.55, 0.32, 0.10], F32) * (yy < hz)[..., None])
        self.ang = np.arctan2(yy - H * 0.40, xx - W / 2); self.rr = np.hypot(xx - W / 2, yy - H * 0.40) / max(W, H)
        self.bokeh = [(rng.uniform(0, W), rng.uniform(0, hz), rng.uniform(6, 26) * k, rng.uniform(-8, 8) * k, rng.uniform(-14, -3) * k,
                       rng.choice([0, 1]), rng.uniform(0.15, 0.45)) for _ in range(26)]
        self.bubbles = [(rng.uniform(0.05, 0.95) * W, rng.uniform(0, 1), rng.uniform(4, 11) * k, rng.uniform(0.07, 0.16)) for _ in range(18)]
        self._disc = {}
        # la bulle et le cochon
        self.R = 80 * k; self.cx, self.cy = W / 2, H * 0.40
        self.bub = self._bubble_layer(self.R)
        # les mots en chrome, découpés en lettres
        self.words = {}
        for wd in ("Canal", "Pork"):
            L = T.text_layer(wd, 74 * k, "chrome"); self.words[wd] = L
        self.wC, self.wP = self.words["Canal"], self.words["Pork"]
        mid = (self.wC.y0 + self.wC.y1) / 2
        self.pos = {"Canal": (self.cx - self.R - 12 * k - self.wC.adv - self.wC.pad, self.cy - mid + 6 * k),
                    "Pork": (self.cx + self.R + 12 * k - self.wP.pad, self.cy - mid + 6 * k)}
        self.letters = []                                                            # chaque lettre rendue seule, à sa place dans le mot
        for wd in ("Canal", "Pork"):
            lst = []
            for i in range(len(wd)):
                L = T.text_layer(wd, 74 * k, "chrome", only=i)
                cols = np.nonzero(L.a.max(0) > 0.004)[0]; x0, x1 = int(cols[0]), int(cols[-1]) + 1
                lst.append((wd, i, x0, x1, T.Layer(L.rgb[:, x0:x1], L.a[:, x0:x1], L.fill[:, x0:x1])))
            self.letters.append(lst)
        self.TAGL = T.text_layer("100 % NUMÉRIQUE", 16 * k, "label", tracking=0.32)
        self.PK = T.text_layer("PORKON", 66 * k, "silver"); self.PKs = T.text_layer("DIGITAL CAMERA", 10 * k, "label", tracking=0.45)

    def _bubble_layer(self, R):
        k = self.k; n = int(R * 2 + 24 * k); c = n / 2
        yy, xx = np.mgrid[0:n, 0:n].astype(F32); dx, dy = (xx - c) / R, (yy - c) / R; r = np.hypot(dx, dy)
        inside = np.clip((1 - r) * R / 1.2, 0, 1)
        edge = np.clip(1 - np.abs(r - 0.97) * R / (3.0 * k), 0, 1)
        hue = (np.arctan2(dy, dx) / (2 * np.pi) + 0.5)
        irid = np.stack([0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.0)), 0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.33)), 0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.66))], -1)
        tint_a = inside * (0.10 + 0.45 * r ** 4)                                     # le verre se voit surtout sur les bords
        tint = np.array([0.55, 0.80, 1.0], F32)
        hl = np.clip(1 - np.hypot((dx + 0.38) / 0.42, (dy + 0.52) / 0.22), 0, 1) ** 1.2 * inside      # grand reflet du haut
        spot = np.clip(1 - np.hypot((dx + 0.52) / 0.07, (dy + 0.20) / 0.07), 0, 1) ** 1.5           # petit point de lumière
        low = np.clip(1 - np.hypot((dx - 0.35) / 0.45, (dy - 0.70) / 0.14), 0, 1) ** 2 * inside * 0.5 # lumière qui remonte en bas à droite
        P = np.zeros((n, n, 3), F32); A = np.zeros((n, n), F32)
        P, A = T.over(P, A, tint * tint_a[..., None], tint_a)
        ea = edge * 0.85; P, A = T.over(P, A, (0.55 + 0.45 * irid) * ea[..., None], ea)
        la = low * 0.6; P, A = T.over(P, A, np.array([1.0, 0.85, 0.55], F32) * la[..., None], la)
        ha = hl * 0.75; P, A = T.over(P, A, np.ones(3, F32) * ha[..., None], ha)
        sa = np.clip(spot * 1.2, 0, 1); P, A = T.over(P, A, np.ones(3, F32) * sa[..., None], sa)
        return T.Layer(P, A)

    def disc(self, r, col, soft=0.35):
        key = (int(r), col, soft)
        if key not in self._disc:
            n = int(r * 2 + 6); c = n / 2; yy, xx = np.mgrid[0:n, 0:n].astype(F32); d = np.hypot(xx - c, yy - c) / r
            a = np.clip((1 - d) / soft, 0, 1) * (0.55 + 0.45 * d ** 2)
            self._disc[key] = T.Layer(np.array(col, F32) * a[..., None], a)
        return self._disc[key]

    def world(self, t):
        W, H, k = self.W, self.H, self.k
        rays = (0.5 + 0.5 * np.cos(self.ang * 12 + t * 0.5)) ** 8 * np.exp(-self.rr * 2.4)
        f = self.base + rays[..., None] * np.array([0.07, 0.15, 0.33], F32) + self.line
        out = (np.clip(f, 0, 1) * 255).astype(np.uint8)
        for (x, y, r, vx, vy, warm, a) in self.bokeh:                                 # bokeh qui dérive
            xx = (x + vx * t * 10) % W; yy = (y + vy * t * 10) % self.hz
            col = (1.0, 0.78, 0.40) if warm else (0.45, 0.80, 1.0)
            D = self.disc(r, col); T.put(out, D, xx - D.w / 2, yy - D.h / 2, a * (0.6 + 0.4 * np.sin(t * 2 + x)))
        for (x, y0, r, sp) in self.bubbles:                                          # petites bulles qui montent
            y = ((y0 - t * sp) % 1.0) * self.hz; D = self.disc(r, (0.75, 0.9, 1.0), soft=0.12)
            T.put(out, D, x + np.sin(t * 2 + y0 * 9) * 6 * k - D.w / 2, y - D.h / 2, 0.35)
        return out

    def letter(self, wd, i, x0, x1):
        L = self.words[wd]; return T.Layer(L.rgb[:, x0:x1], L.a[:, x0:x1], L.fill[:, x0:x1])

    def flare(self, out, t):
        u = (t - HIT) / 0.85
        if not 0 < u < 1: return out
        W, H, k = self.W, self.H, self.k; e = np.sin(np.pi * u) ** 1.2
        sx, sy = -0.10 * W + u * 1.2 * W, H * 0.33 - np.sin(np.pi * u) * 0.04 * H
        y0, y1 = int(max(sy - 40 * k, 0)), int(min(sy + 40 * k, H))
        xx = self.xx[y0:y1]; yy = self.yy[y0:y1]
        streak = np.exp(-((yy - sy) / (2.4 * k)) ** 2) * np.exp(-np.abs(xx - sx) / (0.45 * W)) * 1.2
        glow = np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / (34 * k) ** 2) * 1.4
        add = (streak[..., None] * np.array([0.55, 0.80, 1.0], F32) + glow[..., None]) * e
        sub = out[y0:y1].astype(F32) / 255; out[y0:y1] = (np.clip(sub + add, 0, 1) * 255).astype(np.uint8)
        cx, cy = W / 2, H / 2                                                        # les fantômes de l'objectif, sur la ligne source → centre
        for fct, r, col in ((0.55, 16, (0.4, 0.9, 1.0)), (1.25, 34, (1.0, 0.45, 0.8)), (1.65, 10, (1.0, 0.85, 0.4)), (2.1, 52, (0.5, 0.7, 1.0))):
            gx, gy = sx + (cx - sx) * fct, sy + (cy - sy) * fct; D = self.disc(r * k, col, soft=0.6)
            T.put(out, D, gx - D.w / 2, gy - D.h / 2, 0.22 * e)
        return out

    def frame(self, t):
        W, H, k = self.W, self.H, self.k
        if t < 0.20: return np.zeros((H, W, 3), np.uint8)
        if t < 1.10:                                                                  # l'appareil s'allume : écran de démarrage PORKON
            lcd = _cl((t - 0.20) / 0.12)
            out = np.zeros((H, W, 3), np.uint8); out[:] = (np.array([6, 8, 16]) * lcd).astype(np.uint8)
            a = _cl((t - 0.32) / 0.15) * (1 - _cl((t - 1.0) / 0.10))
            if a > 0:
                gl = T._glint(self.PK, (t - 0.55) / 0.40)
                T.put(out, self.PK, W / 2 - self.PK.adv / 2 - self.PK.pad, H * 0.44 - (self.PK.y0 + self.PK.y1) / 2, a, add=gl)
                T.put(out, self.PKs, W / 2 - self.PKs.adv / 2 - self.PKs.pad, H * 0.44 + 44 * k - self.PKs.y0, a * _cl((t - 0.45) / 0.2))
                T.put_sparkle(out, W / 2 + self.PK.adv / 2 + 10 * k, H * 0.44 - 26 * k, 12 * k * np.sin(np.pi * _cl((t - 0.62) / 0.35)), np.sin(np.pi * _cl((t - 0.62) / 0.35)))
            if t > 0.95:
                w = _cl((t - 0.95) / 0.15) ** 2; out = (out * (1 - w) + 255 * w).astype(np.uint8)
            return out
        out = self.world(t)
        # la bulle et le cochon : arrivent du fond en tournoyant, se posent à 1,85 s, gigotent
        ub = _cl((t - 1.15) / 0.70)
        if ub > 0:
            s = 0.08 + 0.92 * (1 - (1 - ub) ** 3)
            wob = np.exp(-max(t - 1.85, 0) / 0.25) * np.sin(max(t - 1.85, 0) * 26) * 0.12 if t > 1.85 else 0.0
            sx, sy = s * (1 + wob), s * (1 - wob)
            ang = (1 - ub) ** 2 * 7.0 + t * 1.3
            spin_y = self.cy + (1 - ub) ** 2 * -60 * k
            ps = 1.80 * self.R / (130 * k)                                            # le cochon remplit la bulle
            T.put_pig(out, self.cx, spin_y + self.R * 0.52 * sy, k * ps, ang, min(sx, sy), min(1, ub * 3))
            B = self.bub
            if abs(sx - 1) > 0.01 or abs(sy - 1) > 0.01:
                w, h = max(int(B.w * sx), 1), max(int(B.h * sy), 1); B = T.Layer(cv2.resize(B.rgb, (w, h)), cv2.resize(B.a, (w, h)))
            T.put(out, B, self.cx - B.w / 2, spin_y - B.h / 2, min(1, ub * 3))
        if 1.85 < t < 2.45:                                                           # gerbe d'éclats à l'atterrissage
            u = (t - 1.85) / 0.6
            for i in range(10):
                a = i / 10 * 2 * np.pi; r = (self.R * 1.05 + 90 * k * (1 - (1 - u) ** 2))
                T.put_sparkle(out, self.cx + np.cos(a) * r, self.cy + np.sin(a) * r * 0.85, 11 * k * (1 - u), 1 - u, warm=i % 2 == 0)
        # les lettres
        if t < HIT + 0.12:
            for wd_list in self.letters:
                for (wd, i, x0, x1, LL) in wd_list:
                    order = (len("Canal") - 1 - i) if wd == "Canal" else i
                    tp = PAIRS[min(order, 4)] - 0.24
                    if t < tp: continue
                    u = _cl((t - tp) / 0.24); e = 1 - (1 - u) ** 3
                    L = LL; px, py = self.pos[wd]
                    sc = 1 + 2.2 * (1 - e) ** 2
                    if sc > 1.01:
                        w, h = max(int(L.w * sc), 1), max(int(L.h * sc), 1)
                        bl = int(10 * k * (1 - e)) * 2 + 1
                        L = T.Layer(cv2.GaussianBlur(cv2.resize(L.rgb, (w, h)), (bl, bl), 0), cv2.GaussianBlur(cv2.resize(L.a, (w, h)), (bl, bl), 0))
                    cxl = px + (x0 + x1) / 2; cyl = py + self.words[wd].h / 2
                    T.put(out, L, cxl - L.w / 2, cyl - L.h / 2, e)
                    if 0.9 < u < 1 or (t - tp) < 0.5 and u >= 1:
                        v = _cl((t - tp - 0.24) / 0.3)
                        T.put_sparkle(out, cxl, py + self.words[wd].y0 + 2 * k, 10 * k * (1 - v), 1 - v, warm=True)
        else:
            for wd in ("Canal", "Pork"):
                L = self.words[wd]; px, py = self.pos[wd]
                T.put(out, L, px, py, 1.0, add=T._glint(L, (t - (HIT + 0.20)) / 0.55))
        if t > HIT:                                                                   # éclats qui scintillent autour du logo
            for i, (fx, fy, ph) in enumerate(((0.22, 0.27, 0.3), (0.79, 0.30, 1.9), (0.62, 0.55, 3.0), (0.33, 0.56, 4.2))):
                tw = max(0.0, np.sin((t - HIT) * 4.2 + ph)) ** 4
                T.put_sparkle(out, W * fx, H * fy, 10 * k * (0.5 + 0.5 * tw), tw, warm=i % 2 == 1)
        self.flare(out, t)
        if t > TAG:
            a = _cl((t - TAG) / 0.30); L = self.TAGL
            T.put(out, L, W / 2 - L.adv / 2 - L.pad, self.cy + self.R + 26 * k - L.y0, a)
            for sgn in (-1, 1): T.put_sparkle(out, W / 2 + sgn * (L.adv / 2 + 16 * k), self.cy + self.R + 26 * k + (L.y1 - L.y0) / 2, 7 * k, a, warm=True)
        if WINK < t < WINK + 0.6:                                                     # le clin d'œil d'éclat
            u = (t - WINK) / 0.6; T.put_sparkle(out, self.cx - self.R * 0.40, self.cy - self.R * 0.45, 26 * k * np.sin(np.pi * u), np.sin(np.pi * u))
        if 1.10 <= t < 1.40:                                                          # sortie du blanc de l'allumage
            w = (1 - (t - 1.10) / 0.30) ** 2; out = (out * (1 - w) + 255 * w).astype(np.uint8)
        if t > FLASH - 0.05:                                                          # le flash de la photo
            w = _cl((t - (FLASH - 0.05)) / 0.10); w = w if t < FLASH + 0.1 else 1 - 0.45 * _cl((t - FLASH - 0.1) / 0.35)
            out = (out * (1 - w) + 255 * w).astype(np.uint8)
        return out


def logo_on(I, out, x, y, ang, alpha=1.0, glint=None):
    """pose le logo Canal Pork 2004 (Canal + bulle avec le cochon chrome + Pork) de l'intro I, centré en (x, y)."""
    dx, dy = x - I.cx, y - I.cy; k = I.k
    ps = 1.80 * I.R / (130 * k)
    T.put_pig(out, I.cx + dx, I.cy + dy + I.R * 0.52, k * ps, ang, 1.0, alpha)
    T.put(out, I.bub, I.cx + dx - I.bub.w / 2, I.cy + dy - I.bub.h / 2, alpha)
    for wd in ("Canal", "Pork"):
        L = I.words[wd]; px, py = I.pos[wd]
        T.put(out, L, px + dx, py + dy, alpha, add=None if glint is None else T._glint(L, glint))
    return out

def logo_box(I):
    """boîte du logo (gauche, haut, droite, bas) dans le repère de l'intro I."""
    left = I.pos["Canal"][0] + I.wC.pad - 10 * I.k; right = I.pos["Pork"][0] + I.wP.pad + I.wP.adv + 10 * I.k
    return left, I.cy - I.R - 8 * I.k, right, I.cy + I.R + 10 * I.k


def build_intro(W, H, FPS):
    I = _Intro(W, H)
    return DUR, I.frame, build_audio()
