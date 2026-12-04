"""Porko Effect v2 — audio: the soundtrack played back from a VHS linear audio track.
mono, wow & flutter, 90 Hz-9.5 kHz band, tape saturation, hiss, 50 Hz hum,
nothing else: since 15 Nov 2026 the tape incidents are silent (Kenny: the short sound cuts on creases, then the buzz and
level wobble during tracking errors, spoiled the audio). Creases and tracking errors now only show in the picture.
Usage: python3 pork_tape_audio.py in.wav out.wav [--cut SECONDS] [--t0 SECONDS]
  --cut : clock time of the tape cut (NO SIGNAL), no tape events after it
  --t0  : clock time of the first sample (0 when the file starts with the channel intro)
  or: from pork_tape_audio import tape_track
"""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt


def tape_track(x, sr, tracking=(), crease=(), tape_cut=None, seed=9, t0=0.0):
    """x: (n, 2) or (n,) float in -1..1 -> (n, 2). Event times are on the VHS clock; sample 0 of x is at clock time t0.
    Events after tape_cut (the deck's blue screen, no tape playing) are ignored."""
    m = x.mean(1) if x.ndim == 2 else x.copy()
    t = np.arange(len(m)) / sr
    speed = 1 + 0.0018 * np.sin(2 * np.pi * 0.55 * t) + 0.0007 * np.sin(2 * np.pi * 0.23 * t + 1) + 0.0005 * np.sin(2 * np.pi * 7.5 * t)
    pos = np.clip(np.cumsum(speed) - speed[0], 0, len(m) - 2)
    m = np.interp(pos, np.arange(len(m)), m)                       # wow & flutter
    m = sosfilt(butter(2, 90, "highpass", fs=sr, output="sos"), m)
    m = sosfilt(butter(4, 9500, fs=sr, output="sos"), m)           # SP linear track ~10 kHz
    m = np.tanh(m * 1.6) / np.tanh(1.6)                            # tape saturation
    rng = np.random.default_rng(seed)
    hiss = sosfilt(butter(1, 1500, "highpass", fs=sr, output="sos"), rng.normal(0, 1, len(m)))
    m += hiss / np.std(hiss) * 10 ** (-52 / 20)
    m += (np.sin(2 * np.pi * 50 * t) + 0.5 * np.sin(2 * np.pi * 150 * t)) * 10 ** (-64 / 20)
    # tape creases: nothing in the sound any more (the 0.15 to 0.25 s cuts were removed on 15 Nov 2026) ; `crease` is kept so callers do not change
    # tracking errors: nothing in the sound either (buzz and level wobble removed on 15 Nov 2026) ; `tracking` is kept so callers do not change
    m = m / np.abs(m).max() * 0.89
    return np.stack([m, m], 1)


if __name__ == "__main__":
    sys.path.insert(0, HAB)
    import pork_vhs2
    args = sys.argv[1:]; src, dst = args[0], args[1]
    opt = lambda k: float(args[args.index(k) + 1]) if k in args else None
    cut = opt("--cut") if "--cut" in args else (float(args[2]) if len(args) > 2 and not args[2].startswith("--") else None)
    t0 = opt("--t0") or 0.0
    with wave.open(src) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float64) / 32768
    trk = [e for e in pork_vhs2.TRACKING if cut is None or e[1] < cut - 0.5]
    cr = [e for e in pork_vhs2.CREASE if cut is None or e[0] < cut - 0.3]
    out = tape_track(a, sr, trk, cr, cut, t0=t0)
    with wave.open(dst, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    print("ok", dst, len(trk), "tracking,", len(cr), "creases")
