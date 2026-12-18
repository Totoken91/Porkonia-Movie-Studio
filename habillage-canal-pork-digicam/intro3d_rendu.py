"""Rend la plaque 3D de l'intro « Canal Pork 2004 » : intro3d/plaque_2004.mp4 (1440 x 1080, 50 i/s, de 0,40 s à 5,60 s,
260 images), que y2k_intro.py habille (objectif qui s'ouvre, halos, éclats, slogan, flash). Environ 17 min sur 2 cœurs.
À relancer seulement si la scène change (moteur-3d/p3d/intro2004.c, intro3d_anim.py, intro3d_lettres.py).
    python3 intro3d_rendu.py [--apercu]          (--apercu : 480 x 360, 1 échantillon, ~1 min, dans intro3d/apercu_2004.mp4)
Il faut gcc (avec OpenMP), ffmpeg, et la pastille de la chaîne : habillage-canal-pork/embleme.png."""
import os, sys, subprocess, shutil, tempfile, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); P3D = os.path.join(REPO, "moteur-3d", "p3d")
sys.path.insert(0, HERE)
import intro3d_anim as A

T0 = 0.40                                                            # avant 0,40 s, l'objectif est fermé : rien à rendre
apercu = "--apercu" in sys.argv
W, H, SPP = (480, 360, 1) if apercu else (1440, 1080, 2)
OUT = os.path.join(HERE, "intro3d", "apercu_2004.mp4" if apercu else "plaque_2004.mp4")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
work = tempfile.mkdtemp(prefix="intro2004_")
try:
    subprocess.run([sys.executable, os.path.join(HERE, "intro3d_lettres.py"), work], check=True)
    A.write(os.path.join(work, "params_2004.txt"))
    e = Image.open(os.path.join(REPO, "habillage-canal-pork", "embleme.png")).convert("RGBA"); e = e.crop(e.getbbox()).resize((512, 512), Image.LANCZOS)
    a = np.array(e).astype(np.float32); al = a[..., 3:] / 255                         # la pastille, posée sur de l'or (le podium)
    (a[..., :3] * al + np.array([120, 80, 20], np.float32) * (1 - al)).round().astype(np.uint8).tofile(os.path.join(work, "emb.rgb"))
    src = open(os.path.join(P3D, "p3d.h")).read().replace("#define W 512", "#define W IW").replace("#define H 384", "#define H IH").replace("#define FPS 25.0f", "#define FPS 50.0f")
    open(os.path.join(work, "p3d_core.h"), "w").write(src[:src.index("int main(int argc")])
    shutil.copy(os.path.join(P3D, "intro2004.c"), work)
    exe = os.path.join(work, "intro2004")
    subprocess.run(["gcc", "-O3", "-ffast-math", "-march=native", "-fopenmp", f"-DIW={W}", f"-DIH={H}", f"-I{work}", f"-I{P3D}",
                    os.path.join(work, "intro2004.c"), "-o", exe, "-lm"], check=True)
    f0, f1 = int(round(T0 * A.FPS)), int(round(A.DUR * A.FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "50", "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv444p", OUT], stdin=subprocess.PIPE)
    ren = subprocess.Popen([exe, str(f0), str(f1), str(SPP)], cwd=work, stdout=subprocess.PIPE)
    n = 0
    while True:
        b = ren.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        enc.stdin.write(b); n += 1
        if n % 20 == 0: print(f"{n}/{f1 - f0}", flush=True)
    ren.wait(); enc.stdin.close(); enc.wait()
    assert n == f1 - f0, f"{n} images au lieu de {f1 - f0}"
    print("ok", OUT, n, "images")
finally:
    shutil.rmtree(work, ignore_errors=True)
