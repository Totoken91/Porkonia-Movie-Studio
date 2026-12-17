"""Le son « micro d'appareil photo » du rendu Canal Pork digicam (le pendant de pork_tape_audio.py, le son cassette du VHS).
Pour ce qui est censé avoir été ENREGISTRÉ par l'appareil : voix sur le vif, ambiance, vlog, reportage. Un compact de 2004
enregistre en mono, avec un petit micro collé au boîtier : bande étroite (22 kHz d'échantillonnage, rien au-dessus de 9 kHz),
peu de graves, un contrôle de gain automatique qui pompe (le niveau remonte dans les silences, s'écrase sur les cris),
un souffle de préampli, et le bruit de la main qui tient l'appareil.

    son = micro(son, sr)                 # float, mono ou stéréo, valeurs -1..1 ; renvoie du mono dupliqué en stéréo si stéréo
Ne pas l'appliquer à une MUSIQUE de clip posée au montage (dans « Casa déraille », la musique reste propre : Kenny l'a validé ainsi).
Comme le son cassette : une seule fois, sur toute la piste concernée.
"""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

def micro(a, sr, agc=1.0, souffle_db=-50, seed=7):
    a = np.asarray(a, np.float64); st = a.ndim == 2
    m = a.mean(1) if st else a.copy()
    m = sosfilt(butter(2, 180, "highpass", fs=sr, output="sos"), m)                   # petit micro : pas de graves
    m = sosfilt(butter(4, 8800, fs=sr, output="sos"), m)                              # 22 kHz d'échantillonnage
    m = resample_poly(resample_poly(m, 22050, sr), sr, 22050)[:len(m)]
    m = np.concatenate([m, np.zeros(max(0, len(a) - len(m)))])
    # contrôle de gain automatique : enveloppe lente qui ramène tout vers le même niveau (et pompe)
    env = np.sqrt(sosfilt(butter(1, 3.0, fs=sr, output="sos"), m * m) + 1e-8)
    g = (0.12 / (env + 0.02)) ** (0.55 * agc); g = np.minimum(g, 6.0)
    m = m * g
    m = np.tanh(m * 1.4) / np.tanh(1.4)                                               # le préampli sature doucement
    rng = np.random.default_rng(seed)
    hiss = sosfilt(butter(1, 1200, "highpass", fs=sr, output="sos"), rng.normal(0, 1, len(m)))
    m += hiss / np.std(hiss) * 10 ** (souffle_db / 20) * np.minimum(g / 3, 1.5)        # le souffle monte quand le gain monte
    hand = sosfilt(butter(2, 120, fs=sr, output="sos"), rng.normal(0, 1, len(m))) * 0.03  # la main sur le boîtier
    m += hand * (0.5 + 0.5 * np.sin(np.arange(len(m)) / sr * 0.7))
    m = m / max(np.abs(m).max(), 1e-6) * 0.89
    return np.stack([m, m], 1) if st else m
