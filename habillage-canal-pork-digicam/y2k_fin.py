"""La fin du rendu Canal Pork digicam : « BATTERIE ÉPUISÉE » (le pendant de la fin NO SIGNAL du rendu VHS, pork_fin.py).

Chronologie, à partir de l'instant G où l'image se fige (en secondes dans la vidéo) :
  G         DERNIÈRE PHOTO : éclair du flash et déclic, l'image se fige. La musique CONTINUE normalement (même règle que le VHS) ;
  G + 1,00  l'appareil n'a plus de batterie : message « BATTERIE ÉPUISÉE » avec la pile rouge qui clignote, trois bips ;
            au même instant la musique BÉGAIE comme un CD qui saute (le pendant numérique du vinyle qui ralentit) : des bribes
            répétées de plus en plus courtes, de plus en plus abîmées, qui baissent, jusqu'à se couper à G + 2,35 ;
  G + 2,30  l'écran LCD s'éteint (le rétroéclairage tombe, il reste une lueur grise qui s'efface) ;
  G + 2,60  noir ; l'objectif rentre (moteur qui descend, « po-pi ») ;
  G + 3,80  fin de la vidéo.
Erreur à éviter : baisser ou abîmer la musique dès le gel, ou finir sur un simple fondu.

    frames = fin_frames(derniere_image, W, H, fps)     # les images de G à G + 3,8 (sur l'image déjà passée dans Porko Digicam)
    son = end_audio(son, sr, G)                         # toute la bande-son jusqu'à G + 3,8, fin comprise (float, mono ou stéréo)
"""
import numpy as np
import digicam_sfx as S
from digicam_ui import LCD

FREEZE, MSG, OFF, BLACK, END = 1.0, 1.30, 0.30, 1.20, 3.80
STUTTER = 1.35

def _cl(x): return min(max(x, 0.0), 1.0)

def fin_frames(last, W, H, fps):
    """images de la fin : gel avec l'éclair de la dernière photo, message batterie, extinction de l'écran, noir."""
    n = int(round(END * fps)); out = []
    for i in range(n):
        t = i / fps; f = last.astype(np.float32)
        if t < 0.22: f = f * (1 + 0.6 * (1 - t / 0.22)) + 255 * 0.55 * (1 - t / 0.22) ** 2          # éclair de la dernière photo
        if t >= FREEZE:
            dim = 1 - 0.18 * _cl((t - FREEZE) / 1.2); f = f * dim                                     # l'écran baisse
        if t >= FREEZE + MSG:                                                                          # le rétroéclairage tombe
            u = _cl((t - FREEZE - MSG) / OFF); f = f * (1 - u) ** 2 + 14 * (1 - _cl((t - FREEZE - MSG - OFF) / 0.5)) * (u > 0)
        img = np.clip(f, 0, 255).astype(np.uint8)
        if FREEZE <= t < FREEZE + MSG + 0.05:
            lcd = LCD(W, H).begin(); lcd.message("BATTERIE ÉPUISÉE", icon="battery", t=t - FREEZE); lcd.battery(0, blink=True, t=t)
            img = lcd.compose(img)
        out.append(img)
    return out

def stutter(a, sr, t0, dur=STUTTER, seed=3):
    """la musique qui bégaie comme un CD qui saute, à partir de t0 (s) : renvoie dur secondes de son."""
    rng = np.random.default_rng(seed); st = a.ndim == 1
    if st: a = a[:, None]
    out = np.zeros((int(dur * sr), a.shape[1])); pos = int(t0 * sr); i = 0; k = 0
    while i < len(out):
        u = i / len(out)
        L = int(sr * (0.14 - 0.10 * u) * rng.uniform(0.7, 1.2))                                    # des bribes de plus en plus courtes
        if rng.random() < 0.18: pos = max(int(t0 * sr) - int(rng.uniform(0.05, 0.25) * sr), 0)     # parfois la lecture saute en arrière
        g = a[pos:pos + L].copy()
        if len(g) < 8: break
        crush = int(1 + 5 * u ** 1.5)                                                              # de plus en plus abîmé (échantillonnage
        if crush > 1: g = np.repeat(g[::crush], crush, 0)[:len(g)]                                 # qui baisse, résolution qui baisse)
        lv = 2 ** (12 - 7 * u ** 1.2); g = np.round(g * lv) / lv
        f = min(int(0.004 * sr), len(g) // 4); e = np.ones(len(g)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        g = g * e[:, None] * 10 ** (-(18 * u ** 1.3) / 20)
        m = min(len(g), len(out) - i); out[i:i + m] += g[:m]; i += m + int(sr * rng.uniform(0.0, 0.02) * u)
        k += 1
    tail = int(0.03 * sr); out[-tail:] *= np.linspace(1, 0, tail)[:, None]
    return out[:, 0] if st else out

def end_audio(a, sr, g):
    """a : la bande-son (au moins jusqu'à G + 1) ; g : l'instant du gel. Renvoie g + 3,8 s de son, fin comprise."""
    a = np.asarray(a, np.float64); st = a.ndim == 1
    if st: a = a[:, None]
    total = int(round((g + END) * sr)); out = np.zeros((total, a.shape[1]))
    t1 = int((g + FREEZE) * sr); out[:min(t1, len(a))] = a[:min(t1, len(a))]
    s = stutter(a, sr, g + FREEZE); out[t1:t1 + len(s)] += s[:total - t1]
    def put(t, y, gdb):
        y = np.asarray(y) * 10 ** (gdb / 20); i = int(t * sr); m = min(len(y), total - i)
        if m > 0: out[i:i + m] += y[:m, None]
    put(g, S.shutter(), -2); put(g + FREEZE, S.battery_beeps(3), -4); put(g + FREEZE + MSG + OFF, S.power_off(), -2)
    return out[:, 0] if st else out
