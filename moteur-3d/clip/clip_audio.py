"""Bande-son du clip : le jingle de la chaîne (5,4 s), puis le morceau de DJ Viteau tel quel (stéréo, sans le son cassette du Porko Effect,
pour ne pas l'abîmer), puis l'arrêt de bande façon vinyle : une seconde après le gel de l'image, la musique ralentit et descend sur 3 s.
  python3 clip_audio.py  -> clip_audio.wav (48 kHz stéréo), durée affichée"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
import os; sys.path.insert(0, os.environ.get("CANAL_PORK_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "habillage-canal-pork"))); import pork_intro
SR, INTRO, CUTP, FREEZE, SNOW, NOSIG = 48000, 5.4, 265.4, 1.0, 0.45, 3.55
db = lambda x: 10 ** (x / 20); rms = lambda x: float(np.sqrt((x ** 2).mean()))
with wave.open("song.wav") as w:
    assert w.getframerate() == SR; a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32768
N = len(a); tc = int((CUTP + FREEZE) * SR); D = 3.0; n = int(D * SR); uu = np.arange(n) / n
speed = (1 - uu) ** 1.5 * (1 + 0.012 * np.sin(2 * np.pi * 1.3 * uu * D)); pos = np.clip(tc + np.cumsum(speed), 0, N - 2)
e = db(-3.0 * uu); tl = int(0.25 * SR); e[-tl:] *= np.linspace(1, 0, tl) ** 2
lp = lambda x: sosfilt(butter(2, 5000, fs=SR, output="sos"), x)
slow = np.stack([lp(np.interp(pos, np.arange(N), a[:, c])) for c in (0, 1)], 1) * e[:, None]
total = INTRO + CUTP + FREEZE + SNOW + NOSIG; out = np.zeros((int(round(total * SR)), 2))
i0 = int(INTRO * SR); out[i0:i0 + tc] = a[:tc]; out[i0 + tc:i0 + tc + n] += slow[: len(out) - i0 - tc]
rng = np.random.default_rng(5); sn = int((SNOW + 0.08) * SR); noise = sosfilt(butter(2, [300, 7000], btype="band", fs=SR, output="sos"), rng.normal(0, 1, sn))      # la neige, à peine
noise = noise / rms(noise) * db(-27) * np.minimum(np.arange(sn) / (0.004 * SR), 1) * np.clip((sn - np.arange(sn)) / (0.08 * SR), 0, 1); out[i0 + tc:i0 + tc + sn] += noise[:, None]
_, _, jing = pork_intro.build_intro(64, 48, 25); jing = jing[: int(INTRO * SR)]
ref = rms(a[int(64 * SR): int(84 * SR)].mean(1))                                   # le niveau du premier refrain
jing = np.tanh(jing / rms(jing[int(0.4 * SR): int(2.0 * SR)]) * ref * db(-1.0)); out[: len(jing)] += jing[:, None]
print("durée", round(total, 2), "s ; crête", np.abs(out).max().round(3), "; jingle", round(20 * np.log10(rms(jing)), 1), "dB ; refrain", round(20 * np.log10(ref), 1), "dB")
with wave.open("clip_audio.wav", "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
