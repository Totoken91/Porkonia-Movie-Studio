"""Montage VHS du petit film : python montage.py images film-taverne.mp4 sortie.mp4   (la valse vient du film d'essai de la taverne)"""
import sys, os, subprocess, wave, numpy as np, cv2
IM, SRC, OUT = sys.argv[1:4]; HV = os.path.dirname(os.path.abspath(__file__)) + '/../../habillage-canal-pork'; sys.path.insert(0, HV)
import pork_look, pork_vhs2, pork_vhs3, star_filter
SR = 48000; L = sorted(f for f in os.listdir(IM) if f.endswith('.png')); D = len(L) * .08; N = int(D * SR)
# --- la valse, prolongée en recollant à la mesure
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', '5.45', '-t', '11.2', '-i', SRC, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
e = np.abs(x.mean(1)); h = 480; e = e[:len(e) // h * h].reshape(-1, h).mean(1); d = np.maximum(np.diff(e, prepend=e[0]), 0); d -= d.mean(); lag = range(500, 900); c = [(d[k:] @ d[:-k]) / (len(d) - k) for k in lag]; P = (500 + int(np.argmax(c))) * h; print('reprise', P / SR)
f = int(.03 * SR); y = np.zeros((max(N, len(x)) + 20 * SR, 2), np.float32); fin = len(x) - f; y[:fin] = x[:fin]; w = np.linspace(0, 1, f)[:, None]; dep = fin - P; y[fin - f:fin] = x[fin - f:fin] * (1 - w) + x[dep - f:dep] * w; r = min(len(y) - fin, len(x) - dep); y[fin:fin + r] = x[dep:dep + r]; y = y[:N]
# --- les sabots du serveur et les chopes qui tintent
g = np.random.default_rng(2)
def pose(s, t, v, pan=0): i = int(t * SR); n = min(len(s), N - i); y[i:i + n] += s[:n, None] * v * np.array([math_(1 - pan), math_(1 + pan)], np.float32) if n > 0 and i >= 0 else 0
math_ = lambda a: np.sqrt(max(a, 0) / 2)
def clop(): t = np.arange(int(.09 * SR)) / SR; return (np.sin(2 * np.pi * (330 + g.uniform(-30, 30)) * t) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * 870 * t) * np.exp(-t * 110) + .25 * g.standard_normal(len(t)) * np.exp(-t * 300)).astype(np.float32)
def tinte(): t = np.arange(int(.35 * SR)) / SR; q = g.uniform(2300, 3400); return (np.sin(2 * np.pi * q * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * q * 2.41 * t) * np.exp(-t * 26)).astype(np.float32)
lv = np.sqrt((y ** 2).mean()); K = 1.55 * 2
for a, b, dec, pos in ((1.05, 3.3, 0, lambda t: 1 - 1.0 * (t - 1.0)), (7.4, 9.6, .3 - 7.4, lambda t: 0)):
    for k in range(80):
        t = (k + .5) / K - dec if dec else (k + .5) / K
        if a < t < b: p = float(np.clip(pos(t), -.9, .9)); pose(clop(), t, lv * 2.6 * (1 - .5 * abs(p)), p); pose(tinte(), t + .06, lv * .55 * (1 - .5 * abs(p)), p)
y[:960] *= np.linspace(0, 1, 960)[:, None]; k = int(.35 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; y *= .85 / np.abs(y).max()
v = wave.open(OUT + '.wav', 'w'); v.setnchannels(2); v.setsampwidth(2); v.setframerate(SR); v.writeframes((y * 32767).astype(np.int16).tobytes()); v.close()
# --- l'image : l'effet VHS de Canal Pork, inchangé, à 50 trames
W, H = 768, 576; pork_look.LOGO_PATH = HV + '/logo_canal.png'; pork_vhs2.TRACKING = []; pork_vhs2.CREASE = [(7.38, 2)]; pork_vhs3.OSD_UNTIL = 3.2; G = np.array(pork_look.logo_layer((W, H), 176, 'corner')).astype(np.float32); A = G[..., 3:] / 255; pork_vhs3._get(H, W)['prev'] = None
p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 960x720 -r 50 -i - -i "{OUT}.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 21 -maxrate 6000k -bufsize 12000k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "{OUT}"', shell=True, stdin=subprocess.PIPE)
for i, n in enumerate(L):
    q = cv2.resize(cv2.cvtColor(cv2.imread(f'{IM}/{n}'), cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_CUBIC); q = np.asarray(star_filter.star(q, n_max=6, thr=.3, gain=.8, L=20)).astype(np.float32); q = np.clip(q * (1 - A) + G[..., :3] * A, 0, 255).astype(np.uint8)
    for k in range(4): z = i * 4 + k; p.stdin.write(cv2.resize(pork_vhs3.vhs3(q, z / 50, z, out_wh=(1440, 1080)), (960, 720), interpolation=cv2.INTER_AREA).tobytes())
p.stdin.close(); p.wait(); print('film', D)
