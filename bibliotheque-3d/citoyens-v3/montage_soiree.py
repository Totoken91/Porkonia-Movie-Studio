"""Le son et le montage de « Le discours » : python montage_soiree.py images film-taverne.mp4 sortie.mp4   (sans filtre ; la valse vient du film d'essai de la taverne)
La voix du notable est un trombone bouché : on entend qu'il parle, pas ce qu'il dit."""
import sys, os, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import joue_soiree as J
IM, SRC, OUT = sys.argv[1:4]; SR = 48000; D = sum(round(p[1] / .08) for p in J.PLANS) * .08; N = int(D * SR); g = np.random.default_rng(5); R = np.arange(N) / SR
debuts = np.cumsum([0] + [round(p[1] / .08) * .08 for p in J.PLANS])
def film(T, plan=None):
    """De l'heure de la scène à l'heure du film (le premier plan qui la montre)."""
    for k, p in enumerate(J.PLANS):
        if (plan is None or plan == k) and p[0] <= T < p[0] + p[1]: return debuts[k] + T - p[0]
def bande(x, a, b): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * np.clip((f / a) ** 2, 0, 1) / (1 + (f / b) ** 4), len(x))
# la valse, prolongée en recollant à la mesure
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', '5.45', '-t', '11.2', '-i', SRC, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
h = 480; e = np.abs(x)[:len(x) // h * h].reshape(-1, h).mean(1); d = np.maximum(np.diff(e, prepend=e[0]), 0); d -= d.mean(); P = (500 + int(np.argmax([(d[k:] @ d[:-k]) / (len(d) - k) for k in range(500, 900)]))) * h
f = int(.03 * SR); val = np.zeros(max(N, len(x)) + 20 * SR); fin = len(x) - f; val[:fin] = x[:fin]; w = np.linspace(0, 1, f)
while fin < N: dep = fin - P; val[fin - f:fin] = x[len(x) - 2 * f:len(x) - f] * (1 - w) + val[dep - f:dep] * w; r = P // 2; val[fin:fin + r] = val[dep:dep + r]; fin += r
val = val[:N] / np.sqrt((val[:N] ** 2).mean()); mix = val * np.interp(R, [0, .2, .8, film(5.6, 1), film(7.0, 2), film(8.7), film(9.0), film(11.0), film(11.3), D], [.0, .10, .055, .055, .10, .10, .05, .05, .11, .11])
sec = np.zeros(N)
def pose(s, t, v):
    if t is None: return
    i = int(t * SR); n = min(len(s), N - i)
    if n > 0 and i >= 0: sec[i:i + n] += s[:n] * v
# la rumeur : des dizaines de petites voix sans mots, qui s'arrêtent net quand les bières passent
rum = np.zeros(N)
for _ in range(260):
    t0 = g.uniform(-.2, D); m = int(g.uniform(.10, .26) * SR); t = np.arange(m) / SR; q = g.choice((110, 135, 160, 205, 235)) * g.uniform(.9, 1.15) * (1 + .12 * np.sin(np.pi * t / t[-1])); ph = 2 * np.pi * np.cumsum(q) / SR; F1 = g.uniform(350, 750); s = sum(np.sin(k * ph) / (1 + ((k * q - F1) / 160) ** 2) for k in range(1, 9)) * np.hanning(m); i = max(int(t0 * SR), 0); r = min(m, N - i); rum[i:i + r] += s[:r] * g.uniform(.4, 1)
rum += bande(g.standard_normal(N), 300, 1200) * .5; rum /= np.sqrt((rum ** 2).mean()); mix += rum * np.interp(R, [0, film(5.45, 1), film(5.75, 1), D], [.035, .035, .004, .004])
feu = np.zeros(N)
for t in g.uniform(0, D, 110): m = int(.02 * SR); i = int(t * SR); r = min(m, N - i); feu[i:i + r] += (g.standard_normal(m) * np.exp(-np.arange(m) / SR * 260))[:r] * g.uniform(.1, 1)
mix += bande(feu, 900, 6000) * .09
# le discours
def wah(t0, dur, q0, q1, v=1., fin=.0):
    m = int(dur * SR); t = np.arange(m) / SR; u = t / dur; q = q0 + (q1 - q0) * u + fin * np.clip(u - .6, 0, 1) ** 2 * 6; q = q * (1 + .008 * np.sin(2 * np.pi * 5.5 * t)); ph = 2 * np.pi * np.cumsum(q) / SR; F = 380 + 900 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 1.5; s = sum(np.sin(k * ph) * (.25 / k + 1 / (1 + ((k * q - F) / 200) ** 2)) for k in range(1, 15)); a = np.minimum(1, t / .025) * np.minimum(1, (dur - t) / .06); pose(s * a, t0, .125 * v)
T = .35
while T < 8.0:      # des phrases de trois à six syllabes, qui montent vers la fin du deuxième plan
    n = g.integers(3, 7); base = 150 + (28 if T > 4.4 else 0)
    for k in range(n):
        d_ = .15 + .07 * g.random() + (.16 if k == n - 1 else 0); q = base * 2 ** (g.choice((-3, 0, 2, 4, 5)) / 12)
        if T + d_ < 8.25: wah(film(T, 2 if T > 6.28 else None) if film(T, 2 if T > 6.28 else None) is not None else -9, d_, q, q * (.88 if k == n - 1 else 1.04), .75 if 6.28 < T < 8.4 else 1)
        T += d_ + .03
    T += .28
wah(film(8.42), .34, 150, 160, .9); wah(film(8.95), .55, 140, 150, .8, 40)      # « … hein ? »
wah(film(10.45), .5, 120, 92, .55)
# le serveur : sabots et chopes
def clop(): t = np.arange(int(.09 * SR)) / SR; return np.sin(2 * np.pi * (330 + g.uniform(-30, 30)) * t) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * 870 * t) * np.exp(-t * 110) + .25 * g.standard_normal(len(t)) * np.exp(-t * 300)
def tinte(): t = np.arange(int(.35 * SR)) / SR; q = g.uniform(2300, 3400); return np.sin(2 * np.pi * q * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * q * 2.41 * t) * np.exp(-t * 26)
def pas(T, cad, v, haut=1.):
    x = J.x_serveur(T) if cad == 3.1 else -3.2 + 1.35 * T; k = v / (1 + .35 * x * x); q = film(T, 1 if 4.6 < T < 6.2 else None) if T < 6.2 else film(T, 2) if T < 8.4 else film(T); pose(clop(), q, k)
    if cad == 3.1 and q: pose(tinte(), q + .06, k * .28)
for k in range(60):
    T = (k + .5) / 3.1
    if 4.9 < T < 8.2 or 10.8 < T < 13.6: pas(T, 3.1, .42)
for k in range(20):
    T = (k + .5) / (2 * 1.35 / .72)
    if T < 4.5: pas(T, 1, .07)
def goutte(q): t = np.arange(int(.3 * SR)) / SR; return (np.sin(2 * np.pi * q * t) + .3 * np.sin(2 * np.pi * 3.9 * q * t) * np.exp(-t * 30)) * np.exp(-t * 18)
for k, q in enumerate((988, 1047, 1109, 1175, 1245)): pose(goutte(q), film(8.62) + .035 * k, .035)      # les neutres clignent
pose(goutte(1319), film(13.3), .13); pose(goutte(1047), film(13.62), .13)      # l'écolier nous regarde
imp = np.exp(-np.arange(int(.35 * SR)) / SR * 14) * g.standard_normal(int(.35 * SR)); imp /= np.sqrt((imp ** 2).sum()); L_ = 2 ** int(np.ceil(np.log2(N + len(imp)))); salle = np.fft.irfft(np.fft.rfft(sec, L_) * np.fft.rfft(imp, L_), L_)[:N]
y = mix + sec + .22 * salle; y[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR)); y = np.tanh(y * .9 / np.percentile(np.abs(y), 99.9)); y *= .85 / np.abs(y).max()
v = wave.open(OUT + '.wav', 'w'); v.setnchannels(1); v.setsampwidth(2); v.setframerate(SR); v.writeframes((y * 32767).astype(np.int16).tobytes()); v.close()
if IM != '-': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '12.5', '-i', f'{IM}/%04d.png', '-i', OUT + '.wav', '-vf', 'fps=25,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('film', D)
