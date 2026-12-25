"""Le son « en live » d'un concert filmé par le public (18 déc. 2026, demandé par Kenny pour « Minuit filtré » :
« qu'on ait l'impression que c'est un concert live »). Tout est synthétisé, aucune banque de sons :

    la musique passe dans la sono d'une grande salle : basses gonflées et un peu saturées, compression qui pompe,
        réverbération de salle (≈ 2,3 s), écho du mur du fond, aigus un peu ternis par la distance ;
    la foule : un brouhaha permanent qui suit l'énergie du morceau, des cris « wouuuh » qui montent (voix synthétisées par
        formants), des sifflets, une clameur à chaque drop, des applaudissements en rythme pendant les montées, une
        clameur de surprise quand le son coupe ;
    l'appareil qui filme : un peu de gain automatique qui respire, stéréo resserrée, bande légèrement réduite.

    out = concert(mus, sr, energie, drops=[t, ...], montees=[(a, b), ...], coupures=[(a, b), ...], tempo=125.0, b0=0.0)
        mus : la musique (n, 2) float ; energie(t) -> 0-1 (l'énergie de la partie) ; temps en secondes de la musique.
    Réglages en tête : FOULE (niveau de la foule), SALLE (part de réverbération).
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

FOULE, SALLE = 1.0, 0.30


def _bp(x, lo, hi, sr, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=sr, output="sos"), x, axis=0)
def _lp(x, f, sr, o=2): return sosfilt(butter(o, f, fs=sr, output="sos"), x, axis=0)
def _hp(x, f, sr, o=2): return sosfilt(butter(o, f, "highpass", fs=sr, output="sos"), x, axis=0)


def _env(n, sr, a, r):
    t = np.arange(n) / sr; return np.minimum(t / max(a, 1e-3), 1) * np.exp(-np.maximum(t - a, 0) / max(r, 1e-3))


def salle_ir(sr, rt60=2.3, seed=1):
    """la réponse d'une grande salle : quelques premières réflexions, puis une queue diffuse qui s'assombrit."""
    rng = np.random.default_rng(seed); n = int(rt60 * 1.2 * sr); t = np.arange(n) / sr
    ir = np.zeros((n, 2))
    for k in range(2):
        tail = rng.normal(0, 1, n) * np.exp(-6.9 * t / rt60) * np.minimum(t / 0.06, 1)
        lo = _lp(tail, 2200, sr); hi = tail - lo
        ir[:, k] = lo + hi * np.exp(-t / 0.35)                                       # les aigus meurent plus vite
        for d, g in ((0.023, 0.5), (0.041, 0.35), (0.067, 0.3), (0.118, 0.25)):    # premières réflexions
            i = int((d + 0.004 * k) * sr); ir[i, k] += g * (1 if rng.random() < 0.5 else -1) * 6
    return ir / np.sqrt((ir ** 2).sum(0, keepdims=True))


def sono(mus, sr):
    """la musique dans la sono : basses gonflées, saturation douce, compression qui pompe, salle, mur du fond."""
    x = mus.copy()
    b = _lp(x, 110, sr) * 0.9; x = x + b                                               # le sub de la sono
    x = np.tanh(x * 1.6) / np.tanh(1.6)                                                # la sono pousse un peu trop
    lvl = _lp(np.abs(x).mean(1), 8, sr, 1)                                              # le compresseur, lent : ça pompe
    g = 1 / (1 + 1.8 * np.maximum(lvl - np.median(lvl) * 0.9, 0)); x = x * g[:, None]
    wet = np.stack([fftconvolve(x[:, k], salle_ir(sr)[:, k])[:len(x)] for k in range(2)], 1)
    d = int(0.135 * sr); slap = np.zeros_like(x); slap[d:] = _lp(x[:-d], 1800, sr) * 0.18   # le mur du fond
    y = x * (1 - SALLE) + wet * SALLE * 1.6 + slap[:, ::-1]
    y = _lp(y, 11000, sr); y = _hp(y, 35, sr)                                           # la distance, et le micro qui ne descend pas
    return y


def _voix(rng, sr, d, f0, voyelle, montee):
    """un cri de la foule : une voix (dents de scie qui vibrent) passée dans les formants d'une voyelle."""
    n = int(d * sr); t = np.arange(n) / sr
    f = f0 * (1 + montee * np.minimum(t / (0.6 * d), 1)) * (1 + 0.025 * np.sin(2 * np.pi * rng.uniform(4.5, 6.5) * t))
    ph = np.cumsum(f) / sr; src = 2 * (ph % 1) - 1 + rng.normal(0, 0.25, n)
    F = {"ou": ((300, 0.9), (870, 0.35), (2250, 0.1)), "o": ((450, 0.9), (800, 0.5), (2830, 0.12)),
         "è": ((550, 0.9), (1770, 0.45), (2490, 0.2)), "a": ((750, 1.0), (1250, 0.55), (2600, 0.18))}[voyelle]
    v = sum(_bp(src, fc * 0.85, fc * 1.15, sr) * g for fc, g in F)
    a = min(0.15, d / 3); env = np.minimum(t / a, 1) * np.minimum((d - t) / (d * 0.45), 1)
    return v * np.clip(env, 0, 1) ** 1.3


def _sifflet(rng, sr, d):
    n = int(d * sr); t = np.arange(n) / sr; f0 = rng.uniform(2300, 3400)
    if rng.random() < 0.5: f = f0 * (1 + 0.06 * np.sign(np.sin(2 * np.pi * 9 * t)))        # le sifflet à roulette
    else: f = f0 * (1 + 0.25 * np.minimum(t / d, 1))                                       # le sifflement qui monte
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, sr, 0.03, d * 0.6) * 0.5


def _clap(rng, sr):
    n = int(0.06 * sr); x = _bp(rng.normal(0, 1, n), 900, 4200, sr) * _env(n, sr, 0.001, 0.012)
    return x


def foule(n, sr, energie, drops, montees, coupures, tempo, b0, seed=5):
    """toute la foule, en stéréo (n, 2)."""
    rng = np.random.default_rng(seed); out = np.zeros((n, 2)); T = n / sr
    def add(t, y, pan, g):
        i = int(t * sr)
        if i >= n or i < 0: return
        m = min(len(y), n - i); out[i:i + m, 0] += y[:m] * g * (1 - pan); out[i:i + m, 1] += y[:m] * g * (1 + pan)
    tt = np.arange(0, T, 0.05)
    e = np.array([energie(x) for x in tt])
    for c0, c1 in coupures: e = np.where((tt >= c0) & (tt < c1), 0.9, e)                # quand le son coupe, la foule s'entend
    for d in drops: e = e + 0.8 * np.exp(-np.maximum(tt - d, 0) / 2.5) * (tt >= d)
    e = np.clip(e, 0, 1.6)
    # le brouhaha : 24 bandes de bruit, chacune avec sa respiration lente
    base = np.zeros((n, 2)); ei = np.interp(np.arange(n) / sr, tt, e)
    for k in range(24):
        lo = 250 * 1.13 ** k; w = _bp(rng.normal(0, 1, (n, 2)), lo, lo * 1.25, sr)
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(0.1, 0.6) * np.arange(n) / sr + rng.uniform(0, 6))
        base += w * lfo[:, None] * (1.0 / (1 + k * 0.08))
    out += base * (0.010 + 0.045 * ei)[:, None]
    # les cris : plus nombreux quand ça monte, une salve à chaque drop
    t = 0.0
    while t < T:
        lam = 0.4 + 6.0 * np.interp(t, tt, e)                                            # cris par seconde
        t += rng.exponential(1 / lam)
        d = rng.uniform(0.5, 1.8); f0 = rng.uniform(170, 420)
        add(t, _voix(rng, sr, d, f0, rng.choice(["ou", "o", "è", "a"], p=[0.45, 0.25, 0.2, 0.1]), rng.uniform(0.0, 0.5)), rng.uniform(-0.8, 0.8), rng.uniform(0.004, 0.012))
        if rng.random() < 0.06 * np.interp(t, tt, e): add(t, _sifflet(rng, sr, rng.uniform(0.4, 1.2)), rng.uniform(-0.8, 0.8), rng.uniform(0.010, 0.025))
    for d in drops:                                                                        # la clameur du drop
        for _ in range(70):
            dd = rng.uniform(1.2, 3.2); add(d + rng.uniform(-0.1, 0.5), _voix(rng, sr, dd, rng.uniform(180, 450), rng.choice(["ou", "o", "a"]), rng.uniform(0.1, 0.6)), rng.uniform(-0.9, 0.9), rng.uniform(0.006, 0.013))
    for c0, c1 in coupures:                                                                # le son coupe : « ohhh » puis on crie pour que ça revienne
        for _ in range(60):
            add(c0 + rng.uniform(0.0, 0.6), _voix(rng, sr, rng.uniform(1.0, 2.5), rng.uniform(150, 320), "o", -0.15), rng.uniform(-0.9, 0.9), rng.uniform(0.006, 0.012))
    beat = 60.0 / tempo                                                                    # les mains sur les temps pendant les montées
    for a, b in montees:
        k0 = int(np.ceil((a - b0) / beat))
        for k in range(k0, int((b - b0) / beat)):
            tb = b0 + k * beat; u = (tb - a) / max(b - a, 1e-3)
            for _ in range(int(25 + 70 * u)):
                add(tb + rng.normal(0.012, 0.018), _clap(rng, sr), rng.uniform(-0.9, 0.9), rng.uniform(0.006, 0.016) * (0.5 + u))
    rev = salle_ir(sr, 2.0, seed=9)                                                         # la foule est dans la même salle
    wet = np.stack([fftconvolve(out[:, k], rev[:, k])[:n] for k in range(2)], 1)
    return (out * 0.7 + wet * 0.5) * FOULE


def concert(mus, sr, energie, drops=(), montees=(), coupures=(), tempo=125.0, b0=0.0):
    y = sono(mus, sr)
    ref = np.sqrt(np.mean(y[int(min(20, len(y) / sr / 2) * sr):] ** 2))
    f = foule(len(y), sr, energie, drops, montees, coupures, tempo, b0)
    f = f / max(np.sqrt(np.mean(f ** 2)), 1e-9) * ref * 0.33
    y = y + f
    m = y.mean(1, keepdims=True); y = m + (y - m) * 0.7                                    # l'appareil : stéréo resserrée
    lvl = _lp(np.abs(y).mean(1), 3, sr, 1); g = (np.median(lvl) / np.maximum(lvl, 1e-6)) ** 0.25   # son gain automatique respire
    y = y * np.clip(g, 0.6, 1.6)[:, None]
    return y / max(np.abs(y).max(), 1e-6) * 0.95
