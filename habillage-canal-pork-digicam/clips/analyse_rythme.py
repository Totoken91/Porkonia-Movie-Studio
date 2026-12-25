"""Le rythme d'une musique pour caler un clip : les coups de grosse caisse et les attaques (onsets), avec leur force.
    python3 analyse_rythme.py musique.wav rythme.npz
Sortie (np.load) : kick_t, kick_s (grosse caisse : temps en s, force), on_t, on_s (toutes les attaques).
Le clip s'en sert pour faire « cogner » l'image sur la grosse caisse (kick) et pour caler les coupes sur une vraie attaque
(snap). Pour Casa déraille : environ 1 000 kicks et 1 000 attaques sur 3 min 40."""
import sys, numpy as np, librosa
from scipy.signal import butter, sosfilt

y, sr = librosa.load(sys.argv[1], sr=44100, mono=True)
HOP = 160
def norm(x): return x / (np.median(x[x > 0]) + 1e-9)
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=HOP, backtrack=False, delta=0.03, wait=8)
low = sosfilt(butter(4, 150, fs=sr, output="sos"), y)
envk = librosa.onset.onset_strength(y=low, sr=sr, hop_length=HOP)
kk = librosa.onset.onset_detect(onset_envelope=envk, sr=sr, hop_length=HOP, backtrack=False)
t = lambda f: librosa.frames_to_time(f, sr=sr, hop_length=HOP)
ek = norm(envk) / 12
np.savez(sys.argv[2], kick_t=t(kk), kick_s=np.clip(ek[kk], 0, 2), on_t=t(on), on_s=norm(env)[on] / 5)
print(len(kk), "kicks,", len(on), "attaques")
