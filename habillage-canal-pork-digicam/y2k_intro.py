"""Intro canonique Porko Digicam V10 • Canal Pork 2004 • Le Matin."""
from pathlib import Path
import wave
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent / "v10"
MASTER = ROOT / "Canal-Pork-V10.mp4"
MIX = ROOT / "Canal-Pork-V10-Mix.wav"
CW, CH_, RATE, COUNT, SR = 1440, 1080, 50, 480, 48000
DUR = COUNT / RATE
F32 = np.float32

def build_audio():
    """Mix de référence stéréo (460800, 2), 48 kHz, flottants signés."""
    with wave.open(str(MIX), "rb") as wav:
        if wav.getparams()[:4] != (2, 2, SR, round(DUR * SR)):
            raise ValueError(f"Format incorrect pour {MIX}")
        return np.frombuffer(wav.readframes(wav.getnframes()), "<i2").reshape(-1, 2).astype(F32) / 32768


def _fit(img, W, H):
    """la composition 4:3 dans une image W x H : redimensionnée ; pour un autre format (Short vertical), posée au milieu, le ciel
    prolongé au-dessus et le sol en dessous (la première et la dernière ligne, étirées : le ciel continue)."""
    if (W, H) == (CW, CH_): return img
    if W * CH_ == H * CW: return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    sc = min(W / CW, H / CH_); w, h = round(CW * sc), round(CH_ * sc); x0, y0 = (W - w) // 2, (H - h) // 2
    mid = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    out = np.zeros((H, W, 3), np.uint8)
    top = cv2.resize(cv2.blur(mid[:3], (61, 1)), (W, 1), interpolation=cv2.INTER_LINEAR).astype(F32)
    bot = cv2.resize(cv2.blur(mid[-3:], (61, 1)), (W, 1), interpolation=cv2.INTER_LINEAR).astype(F32)
    if x0 > 0:
        out[:, :x0] = mid[:, :1]
        out[:, x0+w:] = mid[:, -1:]
    if y0 > 0:
        g = np.linspace(0.35, 1.0, y0, dtype=F32)[:, None, None]; out[:y0] = (top[-1:] * g).astype(np.uint8)
        g = np.linspace(1.0, 0.35, H - y0 - h, dtype=F32)[:, None, None]; out[y0 + h:] = (bot[:1] * g).astype(np.uint8)
    out[y0:y0 + h, x0:x0 + w] = mid
    return out



def build_intro(W, H, FPS):
    """Le montage échantillonne le master à t secondes, quelle que soit sa cadence."""
    if min(W, H, FPS) <= 0:
        raise ValueError("Dimensions et cadence positives requises")
    audio = build_audio()
    cap = cv2.VideoCapture(str(MASTER))
    if not cap.isOpened():
        raise OSError(f"Lecture H.264 impossible : {MASTER}")
    last = -1
    cached = None

    def frame(t):
        nonlocal last, cached
        index = max(0, min(COUNT - 1, int(t * RATE + 1e-6)))
        if index != last:
            if not cap.isOpened() and not cap.open(str(MASTER)):
                raise OSError(str(MASTER))
            if index < last or index > last + 8:
                if not cap.set(cv2.CAP_PROP_POS_FRAMES, index):
                    raise OSError(f"Position {index} inaccessible")
            else:
                for _ in range(last + 1, index):
                    if not cap.grab():
                        raise EOFError(str(MASTER))
            ok, bgr = cap.read()
            if not ok:
                raise EOFError(f"{MASTER} image {index}")
            cached = _fit(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), W, H)
            last = index
            if index == COUNT - 1:
                cap.release()
        return cached.copy()
    return DUR, frame, audio
