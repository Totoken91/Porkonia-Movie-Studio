"""Outro commune à toutes les vidéos Porko Digicam, indépendante du titre.
G : gel de la dernière image et déclic. Le son reste intact pendant une seconde.
G + 1,00 : rupture numérique, blocs DV, répétition du son et LCD anthracite NO SIGNAL.
G + 1,51 : recul vers le dos du PORKON. Le LCD se coupe à G + 4,99.
G + 5,87 : noir, fin du mouvement mécanique, silence à G + 6,20.
Le logo de chaîne reste uniquement pendant FREEZE. Les cadres sont calculés à la demande.
"""
import numpy as np
import digicam_sfx as S
from porkon_signal import Sequence

FREEZE, MSG, OFF, BLACK, END = 1.0, 3.68, 1.19, .33, 6.20
STUTTER = 1.35

def fin_frames(last, W, H, fps):
    if last.shape != (H,W,3) or fps<=0:
        raise ValueError("Format RGB ou cadence incorrecte")
    return Sequence(last, fps, END)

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
    """a : la bande-son (au moins jusqu'à G + 1) ; g : l'instant du gel. Renvoie g + 6,2 s de son, fin comprise."""
    a = np.asarray(a, np.float64); st = a.ndim == 1
    if st: a = a[:, None]
    total = int(round((g + END) * sr)); out = np.zeros((total, a.shape[1]))
    t1 = int((g + FREEZE) * sr); out[:min(t1, len(a))] = a[:min(t1, len(a))]
    s = stutter(a, sr, g + FREEZE); out[t1:t1 + len(s)] += s[:total - t1]
    def put(t, y, gdb):
        y = np.asarray(y) * 10 ** (gdb / 20); i = int(t * sr); m = min(len(y), total - i)
        if m > 0: out[i:i + m] += y[:m, None]
    put(g, S.shutter(), -6)
    # Microcoupures du décodeur et rentrée de l’objectif
    rng = np.random.default_rng(128)
    for t,d,gain in [(1.025,.16,-27),(1.205,.07,-29),(1.43,.052,-33),(1.72,.048,-33),(2.54,.041,-36),(3.93,.078,-35)]:
        n = round(sr*d)
        burst = rng.normal(0, .66, n)*np.hanning(n)
        put(g+t, burst, gain)
    put(g+1.50, S.zoom_motor(2.42,up=False,seed=5), -24)
    put(g+4.72, S.zoom_motor(.53,up=False,seed=12), -9)
    put(g+5.22, S.shutter()[:int(.067*S.SR)], -12)
    return out[:, 0] if st else out

