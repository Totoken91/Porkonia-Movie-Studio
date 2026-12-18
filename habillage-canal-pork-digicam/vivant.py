"""Donner vie à une image fixe de concert, pour qu'on croie à une vraie vidéo (18 déc. 2026, Kenny : « faire encore plus
l'illusion que c'est une vraie vidéo au lieu d'une image statique », sur « Minuit filtré »). Sur l'image propre, avant
le cadrage et l'appareil :

    les écrans de LED jouent : leurs points s'allument par motifs qui changent à chaque mesure (balayage, damier sur les
        temps, montée du bas), avec une pulsation sur la grosse caisse ;
    la lumière de la scène déborde : un éclat coloré qui pulse sur toute l'image ;
    la fumée de scène dérive lentement, éclairée par la couleur de la scène ;
    des faisceaux de lumière balaient la salle depuis le haut (plans larges) ;
    le public saute sur les temps : les têtes du bas de l'image bougent, en ordre dispersé (plans larges) ;
    le DJ hoche la tête sur les temps : le haut de l'image bouge un peu, la table de mixage reste en place (gros plans).

    v = Vivant(img, kind)            # kind : "large" (la pyramide, le public) ou "proche" (le DJ et les robots) ou "calme"
    out = v(t, beat, kick, energie)  # t en s ; beat : position en temps (float, 0 = un temps) ; kick 0-1 ; énergie 0-1
"""
import numpy as np, cv2

F32 = np.float32


def _noise(h, w, seed, scale):
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), F32); amp = 1.0
    for o in range(4):
        s = max(int(scale / 2 ** o), 2)
        n = rng.random((h // s + 3, w // s + 3)).astype(F32)
        acc += cv2.resize(n, (w + 3 * s, h + 3 * s), interpolation=cv2.INTER_CUBIC)[:h, :w] * amp; amp *= 0.5
    acc -= acc.min(); return acc / max(acc.max(), 1e-6)


class Vivant:
    def __init__(self, img, kind="large", seed=0):
        self.img = img.astype(F32) / 255; self.kind = kind; H, W = img.shape[:2]; self.H, self.W = H, W
        self.rng = np.random.default_rng(seed)
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(F32) / 255
        lum = self.img.mean(2)
        hf = cv2.GaussianBlur(np.abs(lum - cv2.GaussianBlur(lum, (0, 0), 1.5)), (0, 0), 3)   # les points de LED : beaucoup de détail fin
        m = ((hsv[..., 2] > 0.42) & ((hsv[..., 1] > 0.30) | (hsv[..., 2] > 0.85))).astype(F32) * np.clip((hf - 0.025) / 0.03, 0, 1)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        self.led = cv2.GaussianBlur(m, (0, 0), 2.0)[..., None]
        yy, xx = np.mgrid[0:H, 0:W].astype(F32); self.yy, self.xx = yy, xx
        cell = 26; self.cy, self.cx = (yy // cell).astype(np.int32), (xx // cell).astype(np.int32)
        self.cph = self.rng.random((self.cy.max() + 1, self.cx.max() + 1)).astype(F32)
        self.glow = cv2.GaussianBlur(self.img * self.led, (0, 0), 40) * 3.0                  # la couleur que la scène projette
        self.fog = [_noise(H, W * 2, seed + 11, 140), _noise(H, W * 2, seed + 23, 70)]
        self.fogcol = np.clip(cv2.GaussianBlur(self.img, (0, 0), 60) * 2.2 + 0.05, 0, 1)
        dark = (lum < 0.22).astype(F32) * np.clip((yy / H - 0.62) / 0.12, 0, 1)             # le public : le sombre du bas
        self.crowd = cv2.GaussianBlur(dark, (0, 0), 6)
        self.heads = self.rng.random(24).astype(F32)                                         # chaque bande de public a son rythme
        self.beams = [(self.rng.uniform(0.08, 0.92), self.rng.uniform(0, 6.3), self.rng.uniform(0.3, 0.8),
                       np.array([(1.0, 1.0, 1.0), (0.7, 0.85, 1.0), (1.0, 0.6, 0.6)][k % 3], F32)) for k in range(4)]

    def _pattern(self, beat):
        """le motif des écrans, qui change à chaque mesure."""
        bar = int(np.floor(beat / 4)); mode = (bar * 7 + 3) % 4; fb = beat % 1.0; H, W = self.H, self.W
        if mode == 0:                                                                          # balayage gauche-droite
            p = 0.5 + 0.5 * np.cos(2 * np.pi * (self.xx / W * 1.5 - beat * 0.5))
        elif mode == 1:                                                                        # damier qui s'inverse sur chaque temps
            p = ((self.cx + self.cy + int(np.floor(beat))) % 2).astype(F32) * 0.8 + 0.2
        elif mode == 2:                                                                        # ça monte du bas à chaque temps
            p = np.clip(1 - np.abs((1 - self.yy / H) - fb) * 3, 0, 1) * 0.7 + 0.3
        else:                                                                                  # cases qui clignotent au hasard
            p = (np.sin(2 * np.pi * (self.cph[self.cy, self.cx] + beat * 0.5)) > 0.2).astype(F32) * 0.75 + 0.25
        return p.astype(F32)

    def __call__(self, t, beat, kick, energie):
        H, W = self.H, self.W; img = self.img; e = float(energie)
        # 1. les écrans de LED jouent
        pat = self._pattern(beat) if e > 0.05 else np.full((H, W), 0.35, F32)
        gain = (0.45 + 0.75 * pat * (0.6 + 0.4 * e) + 0.35 * kick)[..., None]
        out = img * (1 - self.led) + img * self.led * gain
        # 2. la lumière de la scène qui déborde
        out = out + self.glow * (0.04 + 0.10 * kick * e)
        # 3. la fumée qui dérive
        sh = int(t * 9) % W; sh2 = int(t * 17) % W
        fog = self.fog[0][:, sh:sh + W] * 0.6 + self.fog[1][:, sh2:sh2 + W] * 0.4
        fog = np.clip((fog - 0.35) * 1.8, 0, 1) * (1 - self.yy / H * 0.6)
        out = out + (fog * (0.06 + 0.06 * e))[..., None] * self.fogcol
        # 4. les faisceaux (plans larges)
        if self.kind == "large" and e > 0.1:
            ys, xs = self.yy[::2, ::2], self.xx[::2, ::2]; acc = np.zeros(ys.shape + (3,), F32)
            for ox, ph, sp, col in self.beams:
                ang = 0.55 * np.sin(t * sp + ph); a = np.arctan2(xs - ox * W, ys + 0.05 * H) - ang
                b = np.exp(-(a / 0.035) ** 2) * np.exp(-ys / (H * 0.9))
                acc += b[..., None] * col * (0.5 + 0.5 * (np.sin(beat * np.pi) ** 8 if e > 0.6 else 1.0))
            acc = cv2.resize(cv2.GaussianBlur(acc, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
            out = out + acc * (0.10 + 0.18 * e)
        out = np.clip(out, 0, 1)
        # 5. le public qui saute / le DJ qui hoche la tête
        dy = None
        if self.kind == "large" and e > 0.1:
            band = np.minimum((self.xx / W * len(self.heads)).astype(np.int32), len(self.heads) - 1)
            ph = self.heads[band]
            jump = np.abs(np.sin(np.pi * (beat + ph * 0.35))) ** 2                             # chacun saute un peu à côté du temps
            dy = -self.crowd * jump * (5 + 9 * e)
        elif self.kind == "proche":
            nod = np.sin(np.pi * (beat % 1.0)) ** 2 * (2.5 + 4.0 * e)                       # la tête descend sur le temps
            w = np.clip(1 - (self.yy / H - 0.15) / 0.55, 0, 1) ** 1.5
            sway = 2.0 * np.sin(2 * np.pi * beat / 8)
            dy = -nod * w; dx = sway * w
            return cv2.remap((out * 255).astype(np.uint8), (self.xx - dx).astype(F32), (self.yy + dy).astype(F32),
                             cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        o8 = (out * 255).astype(np.uint8)
        if dy is not None:
            o8 = cv2.remap(o8, self.xx, (self.yy + dy).astype(F32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        return o8
