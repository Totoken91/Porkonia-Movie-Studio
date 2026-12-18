"""Le logo « Canal Pork 2004 » à plat (2D) : « Canal » et « Pork » en chrome, la bulle de verre avec le cochon chrome entre
les deux. C'était le logo de la première intro digicam (remplacée le 18 déc. 2026, aujourd'hui en Frutiger Aero, y2k_intro.py) ;
l'interlude « économiseur d'écran » (y2k_interlude.py) s'en sert encore.
    L = Logo(W, H)                                   # le logo dessiné pour une image W x H (centré en L.cx, L.cy)
    logo_on(L, frame, x, y, ang, alpha, glint)       # le pose centré en (x, y) ; ang : rotation du cochon ; glint : reflet (0-1)
    logo_box(L)                                      # sa boîte (gauche, haut, droite, bas) dans le repère de L
"""
import numpy as np
import y2k_titles as T

F32 = np.float32


class Logo:
    def __init__(self, W, H):
        self.W, self.H = W, H; k = self.k = min(W / 768, H / 576)
        self.R = 80 * k; self.cx, self.cy = W / 2, H * 0.40
        self.bub = self._bubble_layer(self.R)
        self.words = {wd: T.text_layer(wd, 74 * k, "chrome") for wd in ("Canal", "Pork")}
        self.wC, self.wP = self.words["Canal"], self.words["Pork"]
        mid = (self.wC.y0 + self.wC.y1) / 2
        self.pos = {"Canal": (self.cx - self.R - 12 * k - self.wC.adv - self.wC.pad, self.cy - mid + 6 * k),
                    "Pork": (self.cx + self.R + 12 * k - self.wP.pad, self.cy - mid + 6 * k)}

    def _bubble_layer(self, R):
        k = self.k; n = int(R * 2 + 24 * k); c = n / 2
        yy, xx = np.mgrid[0:n, 0:n].astype(F32); dx, dy = (xx - c) / R, (yy - c) / R; r = np.hypot(dx, dy)
        inside = np.clip((1 - r) * R / 1.2, 0, 1)
        edge = np.clip(1 - np.abs(r - 0.97) * R / (3.0 * k), 0, 1)
        hue = (np.arctan2(dy, dx) / (2 * np.pi) + 0.5)
        irid = np.stack([0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.0)), 0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.33)),
                         0.5 + 0.5 * np.cos(2 * np.pi * (hue + 0.66))], -1)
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


def logo_on(L, out, x, y, ang, alpha=1.0, glint=None):
    """pose le logo de L centré en (x, y) sur out (RGB uint8)."""
    dx, dy = x - L.cx, y - L.cy; k = L.k
    ps = 1.80 * L.R / (130 * k)
    T.put_pig(out, L.cx + dx, L.cy + dy + L.R * 0.52, k * ps, ang, 1.0, alpha)
    T.put(out, L.bub, L.cx + dx - L.bub.w / 2, L.cy + dy - L.bub.h / 2, alpha)
    for wd in ("Canal", "Pork"):
        W_ = L.words[wd]; px, py = L.pos[wd]
        T.put(out, W_, px + dx, py + dy, alpha, add=None if glint is None else T._glint(W_, glint))
    return out


def logo_box(L):
    left = L.pos["Canal"][0] + L.wC.pad - 10 * L.k; right = L.pos["Pork"][0] + L.wP.pad + L.wP.adv + 10 * L.k
    return left, L.cy - L.R - 8 * L.k, right, L.cy + L.R + 10 * L.k
