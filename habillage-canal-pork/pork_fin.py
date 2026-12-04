"""La fin Canal Pork, image ET son, réglée comme dans le clip « Sous la neige de Douzi City » (v5, 20 nov. 2026).

La chronologie, à partir de l'instant G où l'image se fige (en secondes dans la vidéo) :
  G           l'image se fige. La musique CONTINUE normalement, à plein volume.
  G + 1,00    la neige arrive (0,45 s) ; au même instant la bande s'arrête : la musique ralentit et descend comme un vinyle
              qu'on arrête, sur 3,0 s (vitesse = (1 - u)^1,5, petit pleurage de 1,2 % à 1,3 Hz, filtre passe-bas à 5 kHz,
              volume qui baisse de 3 dB, puis fondu sur les 0,25 dernières secondes). Un souffle de neige à -27 dB pendant la neige.
  G + 1,45    l'écran bleu NO SIGNAL (3,55 s). Le son ralentit encore pendant 2,55 s sous le bleu : il ne s'éteint qu'à G + 4,0.
  G + 5,00    fin de la vidéo (le bleu tient encore 1 s, en silence).
Erreur à éviter : faire ralentir ou baisser la musique dès le gel, ou couper le son avant le bleu.

  vinyl_stop(audio, sr, t_stop) -> audio : le ralentissement, à partir de t_stop = G + 1 (audio float, mono ou stéréo, valeurs -1..1)
  end_audio(audio, sr, g)       -> audio : toute la fin (ralentissement + souffle de neige), longueur g + 5 s
  fin_frames(last_rgb, W, H, fps, t0) -> images de la fin (gel, neige, NO SIGNAL), avant le Porko Effect
FREEZE, SNOW, NOSIG = 1.0, 0.45, 3.55 sont les durées validées."""
import numpy as np
from scipy.signal import butter, sosfilt
FREEZE, SNOW, NOSIG, SLOW = 1.0, 0.45, 3.55, 3.0
_db = lambda x: 10 ** (x / 20)

def vinyl_stop(a, sr, t_stop):
    a = np.asarray(a, np.float64); st = a.ndim == 1
    if st: a = a[:, None]
    N = len(a); tc = int(t_stop * sr); n = int(SLOW * sr); uu = np.arange(n) / n
    speed = (1 - uu) ** 1.5 * (1 + 0.012 * np.sin(2 * np.pi * 1.3 * uu * SLOW)); pos = np.clip(tc + np.cumsum(speed), 0, N - 2)
    e = _db(-3.0 * uu); tl = int(0.25 * sr); e[-tl:] *= np.linspace(1, 0, tl) ** 2
    sos = butter(2, 5000, fs=sr, output="sos")
    slow = np.stack([sosfilt(sos, np.interp(pos, np.arange(N), a[:, c])) for c in range(a.shape[1])], 1) * e[:, None]
    out = np.zeros((tc + n, a.shape[1])); out[:tc] = a[:tc]; out[tc:tc + n] = slow
    return out[:, 0] if st else out

def end_audio(a, sr, g, seed=5):
    """a : la bande-son jusqu'au bout (au moins g + 4 s de musique) ; g : l'instant du gel. Renvoie g + 5 s de son."""
    out = vinyl_stop(a, sr, g + FREEZE); total = int(round((g + FREEZE + SNOW + NOSIG) * sr))
    if len(out) < total: out = np.concatenate([out, np.zeros((total - len(out),) + out.shape[1:])])
    out = out[:total]; i = int((g + FREEZE) * sr); sn = int((SNOW + 0.08) * sr)
    rng = np.random.default_rng(seed); nz = sosfilt(butter(2, [300, 7000], btype="band", fs=sr, output="sos"), rng.normal(0, 1, sn))
    nz = nz / np.sqrt((nz ** 2).mean()) * _db(-27) * np.minimum(np.arange(sn) / (0.004 * sr), 1) * np.clip((sn - np.arange(sn)) / (0.08 * sr), 0, 1)
    out[i:i + sn] += nz if out.ndim == 1 else nz[:, None]
    return out

def fin_frames(last_rgb, W, H, fps, seed=7):
    """Les images après le gel : last_rgb tenue FREEZE s, la neige SNOW s, puis NO SIGNAL NOSIG s (à passer ensuite dans le Porko Effect)."""
    from PIL import Image, ImageDraw, ImageFont
    rng = np.random.default_rng(seed); fr = []
    for _ in range(int(round(FREEZE * fps))): fr.append(last_rgb)
    for _ in range(int(round(SNOW * fps))):
        v = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8); fr.append(np.repeat(np.repeat(v, 2, 0), 2, 1)[..., None].repeat(3, 2))
    b = Image.new("RGB", (W, H), (20, 40, 200)); d = ImageDraw.Draw(b)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", int(30 * H / 576)); lw = d.textlength("NO SIGNAL", font=f)
    d.text(((W - lw) / 2 + 2, H / 2 - 15), "NO SIGNAL", font=f, fill=(0, 0, 60)); d.text(((W - lw) / 2, H / 2 - 17), "NO SIGNAL", font=f, fill=(235, 240, 255))
    blue = np.array(b)
    for _ in range(int(round(NOSIG * fps))): fr.append(blue)
    return fr
