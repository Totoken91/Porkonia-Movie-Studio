"""Habille une video en Canal Pork 3000 : intro, logo d'angle, titrages, fin dans le bureau de demonstration.
   python3 monter.py video.mp4 sortie.mp4 [--titres titres.json] [--observation observation.json] [--sans-intro] [--fige]
titres.json : [[debut, fin, "INTITULE", "TITRE"], ...] en secondes de la video d'origine (3 s au moins par titre).
Les 6,2 dernieres secondes de la video continuent de jouer sur l'ecran du bureau pendant que la camera recule.
--fige : a la place, la derniere image reste figee et la musique 3000 l'accompagne (video dont la fin compte jusqu'au bout).
--observation : la vision du Ministere (cases, traits, fiches, hologrammes), voir observation_3000.py ; elle passe sous les titrages.
Sortie 4:3, 1440x1080, 25 i/s. Une video 16:9 est recadree au centre."""
import sys, os, json, subprocess, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fin_3000 as FI, son_3000 as SO
from titres_3000 import titre_3000, logo_3000, poser
W, H, FPS, SR = 1440, 1080, 25, 48000
def images(p):
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = q.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
def main():
    a = sys.argv[1:]; src, dst = a[0], a[1]; T = json.load(open(a[a.index('--titres') + 1])) if '--titres' in a else []; fige = '--fige' in a; tete = '--sans-intro' not in a
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'format=duration', '-of', 'csv=p=0', src])); n = int(d * FPS); rec = 0 if fige else int(FI.POP * FPS)
    if n <= rec + FPS: sys.exit('video trop courte : 7,2 s au moins, ou --fige')
    coupe = n - rec
    # son : video ramenee a -14 LUFS, intro au meme niveau, puis la fin (petit haut-parleur, ventilateur, disque qui s'arrete)
    a_son = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    x = SO.lire(src) if a_son else np.zeros((int(n / FPS * SR), 2)); x = np.pad(x, ((0, max(0, int(n / FPS * SR) - len(x))), (0, 0)))
    r = [l for l in subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src, '-vn', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if ' I: ' in l] if a_son else []; I = float(r[-1].split()[1]) if r else -70
    if I > -50: x = SO.limit(x * SO.db(-14 - I))
    OB = None
    if '--observation' in a:
        import observation_3000 as OV
        spec = json.load(open(a[a.index('--observation') + 1])); OB = OV.Observation(images(src), spec); b = OV.bruitages(spec, len(x) / SR); x = SO.limit(x + np.pad(b, ((0, max(0, len(x) - len(b))), (0, 0)))[:len(x)])
    c = int(coupe / FPS * SR); F = SO.outro(None if fige else np.concatenate([x[c:], x[-int(1.3 * SR):][::-1]])); son = ([SO.intro() * SO.db(-2.0)] if tete else []) + [x[:c], F]; tmp = dst + '.wav'; SO.save(tmp, np.concatenate(son))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', tmp, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    if tete:
        for im in images(ICI + '/Canal Pork 3000 - intro.mp4'): enc.stdin.write(im.tobytes())
    lo = logo_3000(W, H); src_i = images(src); der = None; vu = [0]
    def suivante():
        nonlocal der
        im = next(src_i, None)
        if im is None: return der
        t = vu[0] / FPS; i = vu[0]; vu[0] += 1; im = poser(OB.image(i, im) if OB else im, lo)
        for q in T:
            if q[0] <= t < q[1]: im = poser(im, titre_3000(t, *q, W, H))
        der = im; return im
    for i in range(coupe):
        im = suivante(); k = min(1, (i + 1) / 8); enc.stdin.write((im if k == 1 else (im * k).astype(np.uint8)).tobytes())
        if i % 250 == 0: print(f'corps {i}/{coupe}', flush=True)
    for im in FI.fin((lambda t: der) if fige else (lambda t: suivante())): enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); os.remove(tmp); print('ok', dst)
if __name__ == '__main__': main()
