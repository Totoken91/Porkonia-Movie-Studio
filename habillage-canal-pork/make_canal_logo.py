import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
# make_canal_logo.py : recompose « Canal » avec les lettres C, a, n, a, l de « Channel », garde la médaille et « Pork »
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
src = Image.open(_os.path.join(HAB, "logo.png")).convert("RGBA"); im = np.array(src)
Hh, Ww = im.shape[:2]
R, G, A = im[..., 0].astype(int), im[..., 1].astype(int), im[..., 3]
red = (R > 50) & (R > 1.7 * G) & (A > 200); red[:, 1066:] = False
lab, n = ndi.label(red)
sizes = ndi.sum(red, lab, range(1, n + 1))
big = sorted([i + 1 for i in np.argsort(-sizes)[:8] if sizes[i] > 9000], key=lambda i: np.nonzero(lab == i)[1].min())
letters = ["C", "h", "a", "n", "n2", "e", "l"]; assert len(big) == 7
ids = dict(zip(letters, big))
dist = np.stack([ndi.distance_transform_edt(lab != ids[k]) for k in letters])
owner = dist.argmin(0); dmin = dist.min(0)
region = (A > 0) & (np.arange(Ww)[None, :] < 1066)
x_int = {k: (np.nonzero(lab == ids[k])[1].min(), np.nonzero(lab == ids[k])[1].max()) for k in letters}
def piece(k):
    i = letters.index(k); m = region & (owner == i) & (dmin < 40)
    p = im.copy(); p[..., 3] = np.where(m, im[..., 3], 0); return Image.fromarray(p)
out = Image.new("RGBA", (Ww, Hh), (0, 0, 0, 0)); x = x_int["C"][0]; gap = 10
for k in ["C", "a", "n", "a", "l"]:
    dx = int(x - x_int[k][0]); p = piece(k)
    if dx >= 0: out.alpha_composite(p, (dx, 0))
    else: out.alpha_composite(p.crop((-dx, 0, Ww, Hh)), (0, 0))
    x += (x_int[k][1] - x_int[k][0]) + gap
dx_l = (x - gap) - x_int["l"][1]
out.alpha_composite(src.crop((1066, 0, Ww, Hh)), (int(1066 + dx_l), 0))
out.crop(out.getbbox()).save(_os.path.join(HAB, "logo_canal.png"))
