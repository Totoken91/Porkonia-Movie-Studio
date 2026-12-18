"""Bruitages du rendu Canal Pork digicam, tous synthétisés (48 kHz, mono, valeurs -1..1).

L'appareil :   power_on()  power_off()  af_beep()  rec_beep()  shutter()  flash_charge()  zoom_motor(d)  battery_beeps()
La télé 2004 : whoosh(d)  sparkle()  boom()  bloop()  ting(f)  pad(freqs, d)  shine()
Le jingle de la chaîne garde son ADN (accord Cmaj9 au piano électrique FM, clochettes sol-si-ré) : fm_note / fm_bell.
Kenny n'aime pas les petits bruits secs (« tchik ») : le déclic d'obturateur est volontairement rond et discret,
les attaques sont toutes adoucies (3 à 8 ms), et rien ne claque à vide.

    mix = Mix(5.6); mix.add(0.20, power_on(), -6); audio = mix.render()       # placer des sons à la seconde près
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
def _n(d): return int(round(d * SR))
def _t(d): return np.arange(_n(d)) / SR
def _env(n, a=0.004, r=0.02):
    e = np.ones(n); ia, ir = min(_n(a), n), min(_n(r), n)
    if ia: e[:ia] = np.linspace(0, 1, ia) ** 1.5
    if ir: e[-ir:] *= np.linspace(1, 0, ir) ** 2
    return e
def lp(x, fc, o=2): return sosfilt(butter(o, fc, fs=SR, output="sos"), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, "highpass", fs=SR, output="sos"), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def db(x): return 10 ** (x / 20)

def reverb(x, secs=1.6, mix=0.3, damp=5000, seed=3):
    rng = np.random.default_rng(seed); L = _n(secs)
    ir = rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR * 6.9 / secs); ir = lp(ir, damp); ir /= np.sqrt(np.sum(ir ** 2))
    return x * (1 - mix) + fftconvolve(x, ir)[:len(x)] * mix * 2.0

def _norm(x, peak=0.8): m = np.abs(x).max(); return x / m * peak if m > 0 else x

# ------------------------------------------------------------------------------------------- les notes de la chaîne
def fm_note(f, d, amp=0.3, ratio=1.0, index=2.2, bell=False):
    """le piano électrique FM (et les clochettes) du jingle Canal Pork."""
    t = _t(d); I = index * np.exp(-t * (2.5 if bell else 6)); env = np.minimum(t / 0.004, 1) * np.exp(-t * (1.4 if bell else 2.2))
    y = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * ratio * t)) * env * amp
    if not bell: y += np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 40) * amp * 0.12
    return y * _env(len(y), 0.002, 0.03)
def fm_bell(f, d=1.4, amp=0.2): return fm_note(f, d, amp, ratio=3.5, index=1.6, bell=True)
def ting(f=2093.0, amp=0.25): return reverb(fm_note(f, 1.2, amp, ratio=3.5, index=1.2, bell=True), 1.2, 0.35, 7000)

def pad(freqs, d, amp=0.2, attack=0.35, release=0.8, bright=2600, seed=7):
    """nappe années 2000 : plusieurs dents de scie désaccordées, filtrées, attaque lente."""
    rng = np.random.default_rng(seed); t = _t(d); y = np.zeros(len(t))
    for f in freqs:
        for det in (-0.006, -0.002, 0.003, 0.007):
            ph = rng.uniform(0, 1); y += 2 * ((f * (1 + det) * t + ph) % 1) - 1
    y = lp(y / (4 * len(freqs)), bright, 2)
    e = np.minimum(t / attack, 1) * np.clip((d - t) / release, 0, 1)
    return reverb(y * e * amp, 2.2, 0.35, 6000)

# ------------------------------------------------------------------------------------------- l'appareil photo
def power_on():
    """allumage : le moteur de l'objectif qui sort, puis « pi-po » (deux notes douces)."""
    m = zoom_motor(0.42, up=True) * 0.6
    y = np.zeros(_n(0.75)); y[:len(m)] += m
    for i, f in enumerate((1318.5, 1975.5)):
        s = np.sin(2 * np.pi * f * _t(0.09)) * _env(_n(0.09), 0.005, 0.03) * 0.22; i0 = _n(0.30 + i * 0.10); y[i0:i0 + len(s)] += s
    return y

def power_off():
    y = np.zeros(_n(0.8))
    for i, f in enumerate((1975.5, 1318.5)):
        s = np.sin(2 * np.pi * f * _t(0.09)) * _env(_n(0.09), 0.005, 0.03) * 0.22; i0 = _n(i * 0.10); y[i0:i0 + len(s)] += s
    m = zoom_motor(0.45, up=False) * 0.5; y[_n(0.25):_n(0.25) + len(m)] += m
    return y

def af_beep():
    """le bip-bip de la mise au point."""
    y = np.zeros(_n(0.16))
    for i in range(2):
        s = np.sin(2 * np.pi * 2730 * _t(0.045)) * _env(_n(0.045), 0.003, 0.012) * 0.18; i0 = _n(i * 0.08); y[i0:i0 + len(s)] += s
    return y

def rec_beep():
    return np.sin(2 * np.pi * 2000 * _t(0.12)) * _env(_n(0.12), 0.004, 0.03) * 0.2

def battery_beeps(n=3):
    y = np.zeros(_n(0.16 * n + 0.1))
    for i in range(n):
        s = np.sin(2 * np.pi * 3150 * _t(0.07)) * _env(_n(0.07), 0.003, 0.015) * 0.16; i0 = _n(i * 0.16); y[i0:i0 + len(s)] += s
    return y

def shutter():
    """le déclic d'un compact numérique (un son joué par son petit haut-parleur) : deux temps, rond et discret, pas sec."""
    rng = np.random.default_rng(11); y = np.zeros(_n(0.32))
    for i0, g, f in ((0.0, 0.55, 2400), (0.075, 1.0, 1900)):
        n = _n(0.05); t = _t(0.05)
        body = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.010) + bp(rng.normal(0, 1, n), 900, 4500) * np.exp(-t / 0.006) * 0.5
        y[_n(i0):_n(i0) + n] += body * g * _env(n, 0.0025, 0.01)
    return reverb(lp(y, 6000) * 0.35, 0.5, 0.18, 6000)

def flash_charge(d=0.9):
    """le sifflement du flash qui se recharge (très discret)."""
    t = _t(d); f = 3200 + 4200 * (t / d) ** 0.7
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t / 0.05, 1) * np.clip((d - t) / 0.08, 0, 1) * 0.035

def zoom_motor(d, up=True, seed=5):
    """le petit moteur du zoom : souffle filtré + bourdonnement qui monte (ou descend)."""
    rng = np.random.default_rng(seed); t = _t(d)
    f0 = 140 + (60 if up else -40) * t / d
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * 0.25
    n = bp(rng.normal(0, 1, len(t)), 500, 3500) * 0.35
    y = lp(buzz, 1200) + n * (1 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return y * _env(len(t), 0.04, 0.06) * 0.22

# ------------------------------------------------------------------------------------------- la télé 2004
def whoosh(d=0.6, f0=300, f1=7000, amp=0.5, seed=9):
    """souffle qui passe : bruit dans un filtre qui balaie (la vitesse des titrages, des transitions)."""
    rng = np.random.default_rng(seed); t = _t(d); x = rng.normal(0, 1, len(t)); y = np.zeros(len(t)); blk = 256
    for i in range(0, len(t), blk):
        u = i / len(t); fc = f0 * (f1 / f0) ** u
        y[i:i + blk] = bp(x[max(0, i - 2048):i + blk], max(fc * 0.6, 40), min(fc * 1.6, SR / 2 - 100))[-len(y[i:i + blk]):]
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    return reverb(y * e * amp, 1.0, 0.25, 8000)

def sparkle(n=6, seed=4, amp=0.10, base=2093.0):
    """les éclats ✦ : quelques clochettes de verre très aiguës, en cascade."""
    rng = np.random.default_rng(seed); y = np.zeros(_n(1.6)); pent = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
    for i in range(n):
        f = base * pent[rng.integers(0, 6)] * (2 if rng.random() < 0.4 else 1)
        s = fm_note(f, 0.9, amp * (0.6 + 0.4 * rng.random()), ratio=3.5, index=1.0, bell=True); i0 = _n(i * 0.045 + rng.uniform(0, 0.02))
        y[i0:i0 + len(s)] += s[:len(y) - i0]
    return reverb(y, 1.4, 0.4, 9000)

def boom(amp=0.6):
    """l'impact grave (pas d'attaque sèche)."""
    t = _t(1.1); f = 38 + 30 * np.exp(-t / 0.08)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35) * np.minimum(t / 0.006, 1)
    rng = np.random.default_rng(2); y += lp(rng.normal(0, 1, len(t)), 180) * np.exp(-t / 0.05) * 0.5
    return y * amp

def bloop(amp=0.18):
    """une bulle qui éclot."""
    t = _t(0.14); f = 280 + 900 * (t / 0.14) ** 0.6
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.14) ** 2 * amp

def shine(amp=0.12):
    """le « brillant » qui accompagne un reflet sur du chrome : souffle aigu qui monte + une clochette."""
    y = hp(whoosh(0.5, 2000, 12000, amp, seed=21), 1500)
    s = ting(3136.0, amp * 0.8); out = np.zeros(max(len(y), _n(0.3) + len(s))); out[:len(y)] += y; out[_n(0.3):_n(0.3) + len(s)] += s
    return out

# ------------------------------------------------------------------------------------------- le mélangeur
class Mix:
    def __init__(self, dur, stereo=False):
        self.y = np.zeros(_n(dur) + 1)
    def add(self, t, s, gain_db=0.0):
        i0 = _n(t); s = np.asarray(s) * db(gain_db)
        if i0 < 0: s = s[-i0:]; i0 = 0
        m = min(len(s), len(self.y) - i0)
        if m > 0: self.y[i0:i0 + m] += s[:m]
        return self
    def render(self, peak=0.9):
        return _norm(self.y, peak)
