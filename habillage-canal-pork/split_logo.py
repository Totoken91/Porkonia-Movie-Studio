"""Découpe le logo Canal Pork (logo.png du Drive) en calques animables.
- Lettres C a n a l / P o r k (+ h, n2, e de « Channel ») : chaque lettre a un contour doré complet et propre. On garde
  l'or d'origine (dégradé compris) sur les 8 premiers pixels autour du rouge, puis on redessine le liseré brun et
  l'anticrénelage, pour que la lettre tienne seule, même là où son contour était partagé avec la voisine.
- Médaillon : anneau doré, fond rouge sans le cochon, cochon_tete (contour + visage), yeux, groin, couronne,
  cochon_contour (contour seul) et cochon_complet (tout le cochon d'un bloc). L'or est détouré avec son ombre portée.
Sortie : calques/ (dans ce dossier)/*.png + layout.json (positions dans logo_canal.png, mêmes coordonnées).
"""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import json, os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

OUT = _os.path.join(HAB, "calques"); os.makedirs(OUT, exist_ok=True)
src = Image.open(_os.path.join(HAB, "logo.png")).convert("RGBA")
im = np.array(src).astype(np.float32); H, W = im.shape[:2]
rgb = im[..., :3]; R, G, A = im[..., 0], im[..., 1], im[..., 3]
YY = np.arange(H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
red = (R > 50) & (R > 1.7 * G) & (A > 200)
lab, n = ndi.label(red)
sizes = ndi.sum(red, lab, range(1, n + 1)); objs = ndi.find_objects(lab)

disc_id = int(np.argmax(sizes)) + 1
cand = sorted((objs[i][1].start, i + 1) for i in range(n)
              if sizes[i] > 9000 and (objs[i][1].stop - objs[i][1].start) < 300
              and not (1075 < objs[i][1].start < 1540) and i + 1 != disc_id)
names = ["C", "h", "a", "n", "n2", "e", "l", "P", "o", "r", "k"]
assert len(cand) == 11, len(cand)
ids = {k: c[1] for k, c in zip(names, cand)}
D = ndi.binary_fill_holes(lab == disc_id)                  # fond rouge du médaillon (cochon compris)
lmask = {k: lab == ids[k] for k in names}
ldist = {k: ndi.distance_transform_edt(~lmask[k]).astype(np.float32) for k in names}
d_any_letter = np.min(np.stack(list(ldist.values())), 0)

def save(name, rgba_f):
    arr = np.clip(rgba_f, 0, 255).astype(np.uint8); img = Image.fromarray(arr, "RGBA")
    bb = img.getbbox(); img.crop(bb).save(f"{OUT}/{name}.png"); return bb

placements = {}

# --- profil du contour doré des lettres ---------------------------------------------------------------------------
GOLD_W, EDGE = 8.0, 12.4                                    # or d'origine jusqu'à 8 px, bord extérieur à 12,4 px
srt = np.sort(np.stack(list(ldist.values())), 0); free = (srt[1] - srt[0] > 30) & (A > 240) & ~red
rows = np.arange(0, H, 8)
def prof(lo, hi, amin, half):
    out = []
    for y0 in rows:
        m = free & (srt[0] >= lo) & (srt[0] <= hi) & (A > amin) & (YY >= y0 - half) & (YY < y0 + half + 8)
        out.append(rgb[m].mean(0) if m.sum() > 20 else [np.nan] * 3)
    out = np.array(out); ok = ~np.isnan(out[:, 0])
    return np.stack([np.interp(rows, rows[ok], out[ok, c]) for c in range(3)], 1)
gold_y, rim_y = prof(3, 6, 240, 12), prof(9, 11, 230, 16)
gold_at = np.stack([np.interp(YY, rows, gold_y[:, c]) for c in range(3)], -1)
rim_at = np.stack([np.interp(YY, rows, rim_y[:, c]) for c in range(3)], -1)

for k in names:
    dL = ldist[k]
    near_other = np.zeros((H, W), bool)
    for m in names:
        if m != k: near_other |= ldist[m] <= 1.5
    near_other |= D
    orig_ok = (dL <= GOLD_W) & ~near_other & (A > 200)
    t = np.clip((dL - GOLD_W) / 1.2, 0, 1)[..., None]       # or (dégradé vertical d'origine) puis liseré brun
    syn = gold_at * (1 - t) + rim_at * t
    syn_a = np.clip((EDGE - dL) / 1.3, 0, 1)
    col = np.where((orig_ok | lmask[k])[..., None], rgb, syn)
    alp = np.where(lmask[k] | orig_ok, A, syn_a * 255)
    alp = np.where(dL <= EDGE + 1, alp, 0)
    bb = save("lettre_" + k, np.dstack([col, alp])); placements["lettre_" + k] = (bb[0], bb[1])

# --- médaillon ---------------------------------------------------------------------------------------------------
dD = ndi.distance_transform_edt(~D)
ring_zone = (dD > 0) & (dD <= 34) & (A > 0) & (d_any_letter > EDGE + 0.5)
rl, rn = ndi.label(ring_zone); rs = ndi.sum(ring_zone, rl, range(1, rn + 1))
ring = rl == (int(np.argmax(rs)) + 1)
ring = ndi.binary_closing(ring, iterations=2) & (A > 0) & (d_any_letter > EDGE + 0.5)

core = (G > 100) & ndi.binary_erosion(D, iterations=3)
clab, cn = ndi.label(core, structure=np.ones((3, 3)))
csz = ndi.sum(core, clab, range(1, cn + 1)); cobj = ndi.find_objects(clab)
info = []
for c in [i + 1 for i in range(cn) if csz[i] > 150]:
    sl = cobj[c - 1]; yy, xx = np.nonzero(clab == c)
    info.append(dict(id=c, area=len(yy), cy=yy.mean(), cx=xx.mean(), bw=sl[1].stop - sl[1].start, bh=sl[0].stop - sl[0].start))
outline = max(info, key=lambda d: d["bw"] * d["bh"]); rest = [d for d in info if d is not outline]
snout = max([d for d in rest if d["cy"] > outline["cy"]], key=lambda d: d["area"]); rest = [d for d in rest if d is not snout]
eyes = sorted([d for d in rest if 0.6 < d["bw"] / d["bh"] < 1.6 and d["area"] < 0.3 * snout["area"]
               and d["cy"] > outline["cy"] - 0.3 * outline["bh"]], key=lambda d: d["cx"])
assert len(eyes) == 2, eyes
crown = [d for d in rest if d not in eyes]
parts = {"cochon_contour": [outline["id"]], "couronne": [d["id"] for d in crown], "cochon_groin": [snout["id"]],
         "cochon_oeil_g": [eyes[0]["id"]], "cochon_oeil_d": [eyes[1]["id"]]}
majmask = np.isin(clab, sum(parts.values(), []))
_, (iy, ix) = ndi.distance_transform_edt(~majmask, return_indices=True)
plab = np.where(core, clab[iy, ix], 0)

SH = 7                                                      # ombre portée autour de l'or (px)
head = ndi.binary_fill_holes(clab == outline["id"])         # silhouette de la tête (oreilles comprises)
head_in = head & ~ndi.binary_dilation(clab == outline["id"], iterations=1)
known = D & ~ndi.binary_dilation(core, iterations=SH + 3) & ndi.binary_erosion(D, iterations=1)

def fill(known_m, sig=(96, 48, 24, 12, 6, 3)):
    Bk = np.where(known_m[..., None], rgb, 0).astype(np.float32); kf = known_m.astype(np.float32); est = None
    for s_ in sig:
        num = cv2.GaussianBlur(Bk, (0, 0), s_); den = cv2.GaussianBlur(kf, (0, 0), s_)
        cur = num / np.maximum(den[..., None], 1e-6); w = np.clip(den / 0.35, 0, 1)[..., None]
        est = cur if est is None else cur * w + est * (1 - w)
    return np.where(known_m[..., None], rgb, est)

head_zone = ndi.binary_dilation(head, iterations=SH + 4)
Bg_disc = fill(known & ~head_zone)                          # disque sans cochon : dégradé de l'extérieur prolongé
Bg_face = fill(known & head_in)                             # visage : son propre éclairage
Bg = np.where(head[..., None], Bg_face, Bg_disc)

# matte de l'or + ombre : P = a.F + (1-a).(1-s).Bg   (F = or le plus proche, ombre noire d'opacité s)
_, (fy, fx) = ndi.distance_transform_edt(~core, return_indices=True)
F = rgb[fy, fx]
a_g = np.clip((rgb[..., 1] - Bg[..., 1]) / np.maximum(F[..., 1] - Bg[..., 1], 1), 0, 1); a_g = np.where(core, 1.0, a_g)
X = (rgb - a_g[..., None] * F) / np.maximum(1 - a_g[..., None], 1e-3)
s = np.clip(1 - X[..., 0] / np.maximum(Bg[..., 0], 1), 0, 1)
dcore = ndi.distance_transform_edt(~core)
zone = D & (dcore <= SH)
a_g = np.where(zone, a_g, 0); s = np.where(zone & ~core, s, 0) * np.clip((SH + 1 - dcore) / 2, 0, 1)
alpha = a_g + (1 - a_g) * s
col = np.where(alpha[..., None] > 1e-4, a_g[..., None] * F / np.maximum(alpha[..., None], 1e-4), 0)
col = np.where(core[..., None], rgb, col)
piece_of = plab[fy, fx]

med = {}
for name, cid in parts.items():
    m = zone & np.isin(piece_of, cid); a = np.where(m, alpha, 0); c = col.copy()
    if name in ("cochon_groin", "couronne"):                # narines, trous de la couronne : rouge d'origine
        solid = a > 0.5
        if name == "couronne": solid = ndi.binary_closing(solid, structure=np.ones((3, 3)), iterations=4) & D
        holes = ndi.binary_fill_holes(solid) & ~(a > 0.5)
        c = np.where(holes[..., None], rgb, c); a = np.where(holes, 1.0, a)
    med[name] = np.dstack([c, a * 255])

def over(dst, s_):
    sa = s_[..., 3:4] / 255; da = dst[..., 3:4] / 255; oa = sa + da * (1 - sa)
    oc = (s_[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    return np.dstack([oc, oa * 255])

inside = ndi.binary_dilation(head_in, iterations=3) & head
tete = over(np.dstack([Bg_face, inside * 255.0]), med["cochon_contour"])
med["cochon_tete"] = tete
comp = tete.copy()
for k in ["cochon_oeil_g", "cochon_oeil_d", "cochon_groin", "couronne"]: comp = over(comp, med[k])
med["cochon_complet"] = comp
ext = ndi.binary_dilation(D, iterations=12)
_, (ey, ex) = ndi.distance_transform_edt(~D, return_indices=True)
med["pastille_fond"] = np.dstack([np.where(D[..., None], Bg_disc, Bg_disc[ey, ex]), ext * 255.0])
med["pastille_anneau"] = np.dstack([rgb, np.where(ring & ~D, A, 0)])
for k, arr in med.items():
    bb = save(k, arr); placements[k] = (bb[0], bb[1])

# --- positions dans logo_canal.png (même construction que make_canal_logo.py) --------------------------------------
x_int = {k: (objs[ids[k] - 1][1].start, objs[ids[k] - 1][1].stop - 1) for k in names}
x = x_int["C"][0]; gap = 10; letter_dx = []
for k in ["C", "a", "n", "a", "l"]:
    letter_dx.append((k, int(x - x_int[k][0]))); x += (x_int[k][1] - x_int[k][0]) + gap
dx_l = int((x - gap) - x_int["l"][1])
layout = []
for i, (k, dx) in enumerate(letter_dx):
    px, py = placements["lettre_" + k]; layout.append({"calque": f"lettre_{k}", "fichier": f"lettre_{k}.png", "x": px + dx, "y": py, "role": f"Canal, lettre {i + 1}"})
for k in ["pastille_fond", "pastille_anneau", "cochon_tete", "cochon_oeil_g", "cochon_oeil_d", "cochon_groin", "couronne", "cochon_contour", "cochon_complet"]:
    px, py = placements[k]; layout.append({"calque": k, "fichier": f"{k}.png", "x": px + dx_l, "y": py, "role": "médaillon"})
for i, k in enumerate(["P", "o", "r", "k"]):
    px, py = placements["lettre_" + k]; layout.append({"calque": f"lettre_{k}", "fichier": f"lettre_{k}.png", "x": px + dx_l, "y": py, "role": f"Pork, lettre {i + 1}"})
# même origine que logo_canal.png : recalage par corrélation sur l'image de référence
ref = np.array(Image.open(_os.path.join(HAB, "logo_canal.png")).convert("RGBA"))[..., 3].astype(np.float32)
big = Image.new("RGBA", (W + 400, H + 200), (0, 0, 0, 0))
for l in layout:
    if l["calque"] in ("cochon_complet", "cochon_contour"): continue
    big.alpha_composite(Image.open(f"{OUT}/{l['fichier']}"), (l["x"] + 200, l["y"] + 100))
ba = np.array(big)[..., 3].astype(np.float32)
r = cv2.matchTemplate(ba, ref, cv2.TM_CCORR_NORMED); _, mv, _, (ox, oy) = cv2.minMaxLoc(r)
for l in layout: l["x"] += 200 - ox; l["y"] += 100 - oy
json.dump({"toile": [int(ref.shape[1]), int(ref.shape[0])], "reference": "logo_canal.png (mêmes coordonnées)",
           "ordre_de_dessin": "pastille_fond, pastille_anneau, cochon_tete, yeux, groin, couronne, puis les lettres",
           "note": "cochon_complet = tête + yeux + groin + couronne d'un bloc (à la place des 5 calques du cochon). "
                   "cochon_contour = contour seul, visage transparent. Lettres h, n2, e : celles de « Channel », en bonus.",
           "calques": layout}, open(f"{OUT}/layout.json", "w"), ensure_ascii=False, indent=1)
print("ok, recalage", round(mv, 4))
