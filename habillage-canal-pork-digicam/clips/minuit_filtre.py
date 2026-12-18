"""« Minuit filtré » (DJ Fat Bass), clip façon « Alive 2007 » : DJ Fat Bass aux platines dans la pyramide de LED,
entouré des deux robots casqués, filmé par le public au compact numérique. Rendu Canal Pork DIGICAM (18 déc. 2026).
Construit sur le modèle clips/casa_deraille.py (même machinerie : intro de la chaîne, appareils, écran LCD, logo, fin) ;
ce qui change : le montage sur la grille du morceau (125 BPM, une coupe par 1, 2 ou 4 temps selon l'énergie), les
stroboscopes des montées, la coupure de courant de minuit (la date passe au lendemain), les photos feuilletées dans
l'appareil pendant le break, et le titre en LED (style « electro » de y2k_aero.titre_musique).

Matière (pas dans le dépôt) : le dossier FATBASS (variable d'environnement, par défaut ./fatbass) avec
    Images/NN-Alive-2007-Fat-Bass.jpg   les 51 images 4:3, dans l'ordre de l'histoire
    music.wav                           la musique ; rythme.npz : python3 analyse_rythme.py music.wav rythme.npz
Commandes : les mêmes que casa_deraille.py (son, rendu, images).
"""
import sys, os, wave, subprocess, numpy as np, cv2
DIGI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, DIGI)
CASA = os.environ.get("FATBASS", os.path.abspath("fatbass"))
import porko_digicam as PD, digicam_ui as UI, digicam_sfx as SFX
import rushes as RUS
import y2k_titles as T, y2k_logo as LG, y2k_intro as YI, y2k_transitions as TR, y2k_fin as FIN, y2k_aero as AE
import concert_audio as CA, vivant as VIV
cv2.setNumThreads(1)

IMAGES = os.path.join(CASA, "Images")
MUSIQUE = os.path.join(CASA, "music.wav")
W, H, FPS, SR = 1440, 1080, 50, 48000
W0, H0 = 768, 576                                         # le cadre de travail (avant l'appareil)
INTRO = YI.DUR                                            # l'intro de la chaîne
G_M = 164.83                                              # la dernière photo (temps musique) : la pile lâche sur la fin du morceau
G = INTRO + G_M; TOTAL = G + FIN.END
def m2v(m): return INTRO + m

# ------------------------------------------------------------------------------------------- le rythme (v2)
AF = np.load(os.path.join(CASA, "rythme.npz"))
KT, KS, OT, OS = AF["kick_t"], AF["kick_s"], AF["on_t"], AF["on_s"]
def kick(t):
    i = np.searchsorted(KT, t) - 1
    if i < 0: return 0.0
    return max(min(KS[j], 1.2) * np.exp(-(t - KT[j]) / 0.085) for j in (i, max(i - 1, 0)))
def snap(t, win=0.09):
    m = np.abs(OT - t) < win
    if not m.any(): return t
    c = OT[m]; s = OS[m] - np.abs(c - t) * 4
    return float(c[np.argmax(s)])

# ------------------------------------------------------------------------------------------- la grille du morceau
BPM, B0 = 125.0, 15.07                                     # le premier temps où la grosse caisse entre
def Bt(n): return B0 + n * 60.0 / BPM                      # le temps n (négatif dans l'intro)
MINUIT = 123.35                                            # la coupure : le son tombe, la pyramide s'éteint, la date passe au lendemain
REPRISE = 130.0                                            # la basse revient seule
# parties (temps musique, énergie 0-1 : secousses de la caméra et coups sur la grosse caisse)
SECT = [(0, .12), (Bt(0), .70), (Bt(56), .25), (Bt(64), .85), (Bt(96), .20), (Bt(128), .85), (Bt(160), .25), (Bt(192), .90),
        (Bt(224), .50), (MINUIT, 0.0), (REPRISE, .45), (Bt(256), 1.0), (Bt(288), .35)]

E = []
def S(t, n, **k): E.append([t, n, k])
def seq(n0, images, beats, **k):
    """une suite de plans sur la grille : chacun dure `beats` temps (un nombre ou une liste)."""
    n = n0; bl = beats if isinstance(beats, (list, tuple)) else [beats] * len(images)
    for j, (im, b) in enumerate(zip(images, bl)):
        z = 1.10 + 0.05 * (j % 3); S(Bt(n), im, c=(.5, .47), z=z, z2=z + 0.12, tilt=(-3, 2, 0, 3, -2)[j % 5], **k); n += b
    return n

# L'intro filtrée : on arrive dans la salle, la pyramide dans le noir, le public, l'escalier, les coulisses
S(0.00, 1, c=(.5, .45), z=1.05, z2=1.30)
S(Bt(-24), 23, c=(.5, .45), z=1.10, z2=1.25, pan=(.03, 0))
S(Bt(-16), 3, c=(.5, .45), z=1.10, z2=1.28, pan=(-.04, 0))
S(Bt(-8), 30, c=(.55, .45), z=1.15, z2=1.35)
S(Bt(-4), 44, c=(.5, .5), z=1.25, z2=1.65)                                  # le casque argent, le mur de LED dedans
# La grosse caisse entre : la pyramide s'allume
S(Bt(0), 2, c=(.5, .5), z=1.08, z2=1.22, flash=1)
n = seq(4, [7, 5, 4, 6, 8, 9, 12, 13, 10, 11, 14, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 32, 33, 43], 2)
# Break : les casques en gros plan, ça monte
S(Bt(56), 44, c=(.45, .45), z=1.4, z2=1.9)
S(Bt(60), 29, c=(.6, .4), z=1.3, z2=1.6)
S(Bt(62), 25, c=(.4, .45), z=1.3, z2=1.4)
S(Bt(63), 39, c=(.5, .5), z=1.2, z2=1.3)
# Le drop : la salle crame de blanc
S(Bt(64), 15, c=(.5, .5), z=1.08, z2=1.25, flash=1)
seq(66, [31, 32, 35, 38, 39, 40, 41, 42, 43, 45, 46, 47, 48, 4, 8], 2)
# Le creux : il s'essuie le front, la pyramide bleue de loin, un fan zoome dessus
S(Bt(96), 34, c=(.5, .45), z=1.10, z2=1.30)
S(Bt(102), 36, c=(.5, .42), z=1.08, z2=1.12)                                 # zoom numérique sur la pyramide
S(Bt(110), 37, c=(.5, .5), z=1.10, z2=1.25, pan=(.04, 0))
S(Bt(114), 38, c=(.5, .45), z=1.15, z2=1.30)
S(Bt(118), 10, c=(.5, .45), z=1.10, z2=1.30, tilt=-3)
S(Bt(122), 18, c=(.5, .5), z=1.20, z2=1.40)
S(Bt(126), 29, c=(.55, .4), z=1.4, z2=1.6)
# Deuxième drop : les bras en l'air
S(Bt(128), 39, c=(.5, .5), z=1.08, z2=1.22, flash=1)
seq(130, [41, 47, 42, 45, 48, 26, 13, 6, 12, 16, 28, 25, 43, 33, 17], 2)
# Le break filtré : le public filme, on feuillette les photos dans l'appareil
S(Bt(160), 22, c=(.5, .5), z=1.10, z2=1.25)
S(Bt(164), 4, c=(.5, .5), z=1.0, z2=1.0, photo=1)
S(Bt(168), 8, c=(.5, .5), z=1.0, z2=1.0, photo=1)
S(Bt(172), 27, c=(.5, .5), z=1.0, z2=1.0, photo=1)
S(Bt(176), 47, c=(.5, .5), z=1.0, z2=1.0, photo=1)
S(Bt(180), 21, c=(.5, .5), z=1.10, z2=1.25)
S(Bt(184), 49, c=(.5, .5), z=1.10, z2=1.25)
S(Bt(188), 46, c=(.5, .45), z=1.15, z2=1.35)
# Troisième drop : il salue la foule
S(Bt(192), 48, c=(.5, .45), z=1.08, z2=1.22, flash=1)
n = seq(194, [40, 41, 32, 33, 47, 28, 24, 17, 5, 11, 19, 20, 7, 14, 2], 2)
S(Bt(224), 31, c=(.5, .5), z=1.10, z2=1.25)
# MINUIT : coupure de courant
S(MINUIT, 1, c=(.5, .45), z=1.10, z2=1.15, power=1)
S(126.20, 15, c=(.5, .5), z=1.15, z2=1.25, flash=1)                          # un coup de lumière dans le noir
S(127.15, 40, c=(.5, .5), z=1.10, z2=1.20, dim=0.35)
# La basse revient : ça accélère jusqu'au drop final
S(REPRISE, 35, c=(.5, .5), z=1.10, z2=1.30, dim=0.6)
seq(240, [37, 36, 19, 26, 20, 10, 18, 42, 14, 39], [4, 2, 2, 1, 1, 1, 1, 1, 1, 2])
# Le drop final : tout crame, une coupe par temps
S(Bt(256), 15, c=(.5, .5), z=1.08, z2=1.20, flash=1)
seq(258, [13, 47, 41, 39, 45, 42, 48, 12, 27, 28, 8, 6, 16, 43, 32, 2, 31, 24, 25, 9, 33, 46, 4, 17, 11, 14, 19, 20, 7, 5], 1)
# La fin : les photos du public, il s'en va la serviette autour du cou, la salle se rallume
S(Bt(288), 49, c=(.5, .5), z=1.10, z2=1.25)
S(Bt(292), 46, c=(.5, .45), z=1.10, z2=1.25)
S(Bt(296), 50, c=(.55, .45), z=1.08, z2=1.30, pan=(.03, 0))
S(Bt(304), 51, c=(.5, .5), z=1.08, z2=1.25)

OV = {}                                                                     # recadrages après contrôle plan par plan
for i, o in OV.items():
    if "n" in o: E[i][1] = o.pop("n")
    E[i][2].update(o)
E.sort(key=lambda e: e[0])

CUTS = np.array([e[0] for e in E])
def inten(t):
    v = SECT[0][1]
    for a, x in SECT:
        if t >= a: v = x
    return v
def shot_at(m): return max(int(np.searchsorted(CUTS, m, side="right") - 1), 0)
def cut_near(m0): return int(np.argmin(np.abs(CUTS - m0)))
def shot_end(i): return CUTS[i + 1] if i + 1 < len(CUTS) else G_M + 4

# ------------------------------------------------------------------------------------------- les réglages du digicam
PRE = {n: "soir" for n in range(1, 52)}
PRE.update({1: "nuit", 23: "nuit", 3: "nuit", 30: "nuit", 35: "nuit", 36: "nuit", 37: "nuit", 40: "nuit", 51: "soir", 15: "flash"})
def date_at(t): return "'07 06 14" if t < MINUIT else "'07 06 15"            # minuit passe pendant la coupure
DATE = {}
PHOTO = {i: (E[i][1], 112 + k) for k, i in enumerate(j for j, e in enumerate(E) if e[2].get("photo"))}
PZOOM = -1; GADIN = -1
COUNT = [-1, -1, -1, -1]; ZDISP = [1.0, 1.8, 2.8, 4.6]
DZ_SHOT = cut_near(Bt(102))
POWER = [i for i, e in enumerate(E) if e[2].get("power")]
REW, SLOW = [], []
TRANS = {cut_near(Bt(96)): ("zoom_num", 0.55, 0.28), cut_near(Bt(160)): ("declic", 0.35, 0.06), cut_near(Bt(164)): ("lecture", 0.40, 0.20),
         cut_near(Bt(168)): ("lecture", 0.40, 0.20), cut_near(Bt(172)): ("lecture", 0.40, 0.20), cut_near(Bt(176)): ("lecture", 0.40, 0.20),
         cut_near(Bt(180)): ("lecture", 0.40, 0.20), cut_near(Bt(288)): ("swoosh", 0.45, 0.22)}
GLITCH = [(MINUIT + 0.02, 0.16, 0.7), (Bt(256) - 0.10, 0.22, 1.0)]
REC = [(0.30, 3.20, dict(batt=3)), (Bt(160) + 0.10, Bt(160) + 1.90, dict(batt=2)), (Bt(288) + 0.10, Bt(288) + 1.80, dict(batt=1))]
LOWBAT = (Bt(296), Bt(304))                                                   # la pile clignote quand il s'en va
FULL = (-10.0, -10.0)
# les stroboscopes des montées : (début, fin, pas en temps)
STROBE = [(Bt(62), Bt(64), 0.5), (Bt(188), Bt(192), 0.5), (Bt(252), Bt(256), 0.25), (Bt(0) - 0.01, Bt(0) + 0.20, 1.0), (Bt(64) - 0.01, Bt(64) + 0.20, 1.0),
          (Bt(128) - 0.01, Bt(128) + 0.20, 1.0), (Bt(192) - 0.01, Bt(192) + 0.20, 1.0), (Bt(256) - 0.01, Bt(256) + 0.20, 1.0)]
# un seul titrage : le titre de la musique au début, en LED (temps musique)
CRED = (0.70, 8.40, [("Minuit", "r"), ("filtré", "r")], "DJ Fat Bass", "")
TITLE_STYLE = "electro"
LOGO_IN = 9.0

# ------------------------------------------------------------------------------------------- les images
IM, FL = {}, {}
RU = RUS.Rushes(os.path.join(CASA, "Videos"), nom=lambda n: f"{n:02d}-Alive-2007-Fat-Bass.mp4")    # les plans animés (Kling), s'il y en a
def rush_t(i, lt):
    """où on en est dans la séquence animée : chaque reprise d'une même image repart plus loin dans sa vidéo."""
    n = E[i][1]; k = sum(1 for j in range(i) if E[j][1] == n)
    return lt + 1.7 * k
def img(n):
    if n not in IM: IM[n] = cv2.imread(f"{IMAGES}/{n:02d}-Alive-2007-Fat-Bass.jpg")[..., ::-1].copy()
    return IM[n]
def flash_img(n):
    if n not in FL: FL[n] = cv2.resize(PD.flash_photo(img(n), 0.85), (W0, H0), interpolation=cv2.INTER_AREA)
    return FL[n]

# les images prennent vie (vivant.py) : écrans de LED qui jouent, fumée, faisceaux, public qui saute, DJ qui hoche la tête
PROCHE = {4, 6, 8, 9, 12, 13, 16, 17, 24, 25, 27, 28, 29, 33, 34, 38, 43, 44, 47}
CALME = {1, 3, 23, 30, 50, 51}
VIVS = {}
def vivant(n, t):
    if n not in VIVS:
        if len(VIVS) > 6: VIVS.pop(next(iter(VIVS)))
        VIVS[n] = VIV.Vivant(img(n), "proche" if n in PROCHE else "calme" if n in CALME else "large", seed=n)
    beat = (t - B0) * BPM / 60.0
    e = inten(t) if n not in CALME else 0.0
    return VIV.Vivant.__call__(VIVS[n], t, beat, min(kick(t), 1.0), e) if n not in CALME else img(n)

def ease_out(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in(x): x = min(max(x, 0.0), 1.0); return x ** 3

def frame_cam(i, t, n=None, extra_dx=0.0):
    """le plan i au temps t (musique), cadré à la main : zoom, secousses, à-coups sur la grosse caisse (comme la v2)."""
    t0, n0, o = E[i]; t1 = shot_end(i); n = n0 if n is None else n
    lt, dur = t - t0, t1 - t0; u = min(max(lt / dur, 0), 1)
    src = RU.frame(n, rush_t(i, t - t0)) if RU.has(n) else vivant(n, t); sh_, sw_ = src.shape[:2]
    z = o.get("z", 1.12) + (o.get("z2", 1.18) - o.get("z", 1.12)) * u
    if o.get("snap"): z *= 0.70 + 0.30 * ease_out(lt / 0.24)
    cx, cy = o.get("c", (.5, .5)); px, py = o.get("pan", (0, 0)); cx += px * u; cy += py * u
    I = 0.0 if o.get("freeze") else inten(t)
    if o.get("slow"): I = 0.15
    ph = np.random.default_rng(i * 31 + 7).uniform(0, 6.3, 6)
    tt = t * (0.45 if o.get("slow") else 1.0)
    nx = np.sin(2 * np.pi * 0.8 * tt + ph[0]) + 0.55 * np.sin(2 * np.pi * 2.1 * tt + ph[1]) + 0.3 * np.sin(2 * np.pi * 5.3 * tt + ph[2])
    ny = np.sin(2 * np.pi * 0.7 * tt + ph[3]) + 0.55 * np.sin(2 * np.pi * 1.9 * tt + ph[4]) + 0.3 * np.sin(2 * np.pi * 4.7 * tt + ph[5])
    amp = 1.5 + 13 * I; k = kick(t) * I; z *= 1 + 0.05 * k
    dx = nx * amp + extra_dx; dy = ny * amp * 0.8 + 7 * k
    rot = o.get("tilt", 0) + (0.3 + 2.2 * I) * np.sin(2 * np.pi * 0.5 * tt + ph[2])
    z = max(z, 1.06)
    hw = 0.5 / z; cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hw), 1 - hw)
    s = W0 / sw_ * z; a = np.deg2rad(rot); ca, sa = np.cos(a) * s, np.sin(a) * s; X, Y = cx * sw_, cy * sh_
    M = np.float32([[ca, -sa, W0 / 2 + dx - (ca * X - sa * Y)], [sa, ca, H0 / 2 + dy - (sa * X + ca * Y)]])
    return cv2.warpAffine(src, M, (W0, H0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), lt

def photo_frame(i, t):
    """une photo du café, telle qu'on la feuillette dans l'appareil (et le zoom de lecture sur le casque)."""
    n, _ = PHOTO[i]; fr = flash_img(n); lt = t - E[i][0]
    if i == PZOOM:                                                                   # loupe de lecture : x1 → x2,5 en deux crans
        z = 1 + 0.6 * ease_out(lt / 0.12) + 0.9 * ease_out((lt - 0.30) / 0.12); cx, cy = .47, .26
        hw = 0.5 / z; cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hw), 1 - hw)
        M = np.float32([[z, 0, W0 / 2 - z * cx * W0], [0, z, H0 / 2 - z * cy * H0]])
        fr = cv2.warpAffine(fr, M, (W0, H0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return fr, lt

# ------------------------------------------------------------------------------------------- l'appareil, plan par plan
CAMS = {}
def camera(i, kind="std"):
    key = (i, kind)
    if key not in CAMS:
        for old in [k_ for k_ in CAMS if k_[0] < i - 2 or k_[0] > i + 2]: del CAMS[old]       # les appareils des plans finis
        n = E[i][1]
        if i in PHOTO: pre, over, ae, af = "flash", {}, 0.0, 0.0
        elif i in POWER: pre, over, ae, af = "nuit", {}, 0.22, 1.0
        elif i in REW: pre, over, ae, af = "soir", dict(q=30, fps=25), 0.0, 0.0
        elif i in SLOW: pre, over, ae, af = "soir", dict(q=40), 0.05, 0.0
        elif i == GADIN: pre, over, ae, af = "flash", {}, 0.0, 0.3
        else: pre, over, ae, af = PRE.get(n, PD.auto_preset(img(n))), {}, 0.22, 1.0
        c = PD.Digicam(pre, out_wh=(W, H), seed=i * 7 + 11, **over); c.cut(ae=ae, af=af); CAMS[key] = c
    return CAMS[key]

def shoot(i, t, extra_dx=0.0):
    """le plan i au temps t, passé dans son appareil (image 1440 x 1080)."""
    o = E[i][2]; n = E[i][1]
    if i in PHOTO:
        fr, lt = photo_frame(i, t); return camera(i)(fr, t, date=date_at(t))
    if i in REW:                                                                     # retour arrière : la vidéo défile à l'envers par saccades
        lt = t - E[i][0]; k = int(lt / 0.08); alt = 22 if k % 2 == 0 else 21
        fr, _ = frame_cam(i, t, n=alt, extra_dx=float(np.random.default_rng(k).normal(0, 18)))
        return camera(i)(fr, t, date="'04 12 17")
    fr, lt = frame_cam(i, t, extra_dx=extra_dx)
    if extra_dx != 0.0:                                                              # filé : un vrai flou de bougé, image par image
        kk = int(5 + 150 * abs(extra_dx) / (W0 * 0.9)) | 1; fr = cv2.blur(fr, (kk, 1))
    expo, dz = 1.0, 1.0
    if o.get("flash") and lt < 0.10: expo = 1 + 1.4 * (1 - lt / 0.10)               # l'expo crame un instant sur le coup
    if i in POWER:                                                                   # le disjoncteur saute : étincelle, puis le noir
        expo = 3.5 if lt < 0.06 else 0.12 + 0.05 * np.sin(lt * 9)
    if i == GADIN:
        fr = PD.flash_photo(fr, 0.9 * np.exp(-max(lt, 0) / 0.5) + 0.25)
    if i in COUNT[3:]: dz = 1.0 + (ZDISP[3] / 3.0 - 1) * ease_out(lt / 0.15)       # « quatre ! » : on passe en zoom numérique
    if i == DZ_SHOT: dz = 1.0 + 1.6 * ease_out(lt / 0.9)
    expo *= o.get("dim", 1.0)
    return camera(i)(fr, t, dz=dz, date=date_at(t), expo_mul=expo, hold=extra_dx == 0.0)

# ------------------------------------------------------------------------------------------- la carte mémoire qui vrille
def corrupt(img_, s, rng, prev=None):
    """une vidéo Motion-JPEG abîmée : une tranche qui glisse, des blocs de mauvaise couleur ou restés de l'image d'avant,
    une ligne qui coule vers le bas."""
    out = img_.copy(); B = 32; nr, nc = H // B, W // B
    r0 = int(rng.integers(0, nr))
    if rng.random() < 0.85 * s: out[r0 * B:] = np.roll(out[r0 * B:], int(rng.integers(1, nc)) * B, axis=1)
    for _ in range(int(rng.integers(2, 6 + 28 * s))):
        r, c = int(rng.integers(0, nr)), int(rng.integers(0, nc)); hh, ww = int(rng.integers(1, 4)), int(rng.integers(1, 10))
        blk = out[r * B:(r + hh) * B, c * B:(c + ww) * B]
        if blk.size == 0: continue
        u = rng.random()
        if u < 0.35: blk[:] = np.clip(blk.reshape(-1, 3).mean(0) * rng.uniform(0.6, 1.35, 3) + rng.uniform(-25, 25), 0, 255).astype(np.uint8)
        elif u < 0.80 and prev is not None: blk[:] = prev[r * B:r * B + blk.shape[0], c * B:c * B + blk.shape[1]]
        else: blk[:] = np.clip(blk.astype(np.int16) + np.array([0, int(rng.integers(20, 70)), 0]) * rng.choice([-1, 1]), 0, 255).astype(np.uint8)   # vert / magenta
    if rng.random() < 0.55 * s:
        r1 = int(rng.integers(r0, nr)); k = int(rng.integers(1, 6)); out[r1 * B:(r1 + k) * B] = out[min(r1 * B, H - 1)][None]
    return out

# ------------------------------------------------------------------------------------------- l'image du programme
WHIP = 0.08
def program(t, prev, rng):
    i = shot_at(t); o = E[i][2]
    extra = 0.0
    if i + 1 < len(E) and E[i + 1][2].get("whip") and CUTS[i + 1] - t < WHIP:        # filé vers le plan suivant
        sg = -1 if E[i + 1][2]["whip"] == "l" else 1; p = ease_in(1 - (CUTS[i + 1] - t) / WHIP); extra = sg * W0 * 0.9 * p
    elif o.get("whip") and t - CUTS[i] < WHIP:
        sg = -1 if o["whip"] == "l" else 1; p = 1 - ease_out((t - CUTS[i]) / WHIP); extra = -sg * W0 * 0.9 * p
    out = shoot(i, t, extra)
    for j, (kind, d, pre) in TRANS.items():                                          # une transition en cours ?
        c = CUTS[j]
        if c - pre <= t < c - pre + d:
            A = shoot(j - 1, t) if i == j else out; B = out if i == j else shoot(j, t)
            out = getattr(TR, kind)(A, B, (t - (c - pre)) / d)
    for g0, gd, gs in GLITCH:                                                         # la vidéo qui vrille
        if g0 <= t < g0 + gd:
            s = gs * (1.0 if gd < 0.5 else 0.45 + 0.55 * abs(np.sin((t - g0) * 7)))
            if gd > 1.0 and prev is not None and rng.random() < 0.35: out = prev.copy()
            out = corrupt(out, s, rng, prev)
    for a, b, st in STROBE:                                                           # les stroboscopes
        if a <= t < b:
            ph = ((t - a) / (st * 60.0 / BPM)) % 1.0
            if ph < 0.28: w = 0.80 * (1 - ph / 0.28); out = cv2.addWeighted(out, 1 - w, np.full_like(out, 255), w, 0)
    return out, i

# ------------------------------------------------------------------------------------------- l'écran de l'appareil
def movie_ui(lcd, mode, speed, pos):
    """lecture d'une vidéo dans l'appareil : ◀◀ / ▶ / ❚❚, numéro du fichier, vitesse, barre de lecture."""
    if mode == "rew":
        for x in (14, 27): lcd.shape("polygon", [(x + 12, 12), (x + 12, 26), (x, 19)])
    elif mode == "play": lcd.shape("polygon", [(14, 12), (14, 26), (26, 19)])
    else:
        lcd.rect(14, 12, 18, 26, fill=True); lcd.rect(23, 12, 27, 26, fill=True)
    lcd.text(46, 11, "100-0042"); lcd.text(132, 11, "MOV", UI.YELLOW, lcd.fs)
    if speed: lcd.text(14, 31, speed, UI.ORANGE)
    x0, x1, y = 70, 410, 336
    lcd.rect(x0, y - 2, x1, y + 2); p = int(x0 + (x1 - x0) * pos); lcd.rect(p - 2, y - 7, p + 2, y + 7, fill=True)
    s = int(pos * 14); lcd.text(14, y - 8, f"0:{s:02d}", UI.WHITE, lcd.fs); lcd.text(x1 + 8, y - 8, "0:14", UI.WHITE, lcd.fs)

def lcd_layer(out, t, i):
    lcd = UI.LCD(W, H).begin(); on = False
    for a, b, p in REC:                                                               # un enregistrement démarre
        if a <= t < b:
            lcd.rec(t - a, remaining=600 - int(a / 3)); lcd.battery(p["batt"], blink=p["batt"] <= 1, t=t)
            lcd.icons(p.get("fps", 30)); lcd.af(t - a); on = True
    if COUNT[0] <= i <= COUNT[3] and t >= CUTS[COUNT[0]]:                             # « un, deux, trois, quatre ! » : la barre de zoom
        k = COUNT.index(i); lt = t - CUTS[i]
        z = ZDISP[k - 1] + (ZDISP[k] - ZDISP[k - 1]) * ease_out(lt / 0.15) if k > 0 else ZDISP[0]
        lcd.zoom(z); on = True
    if i == DZ_SHOT: lcd.zoom(3.0 * (1.0 + 1.6 * ease_out((t - CUTS[i]) / 0.9))); on = True
    if i in POWER and t - CUTS[i] > 0.06:                                             # dans le noir, l'autofocus cherche sans trouver
        a = REC[1][0]; lcd.rec(t - a, remaining=600 - int(a / 3)); lcd.battery(3); lcd.af(t - CUTS[i], locked_at=99); on = True
    if i in PHOTO:                                                                    # le café, en mode lecture
        n, num = PHOTO[i]; fr = flash_img(n)
        lcd.playback(num, 127, fr, info="1/30   F2.8   ISO400   FLASH" if t > CUTS[i] + 0.3 else None); on = True
        if i == PZOOM and t - CUTS[i] > 0.02:
            z = 1 + 0.6 * ease_out((t - CUTS[i]) / 0.12) + 0.9 * ease_out((t - CUTS[i] - 0.30) / 0.12)
            lcd.text(240, 11, f"x{z:.1f}", UI.ORANGE, anchor="ma"); lcd.rect(398, 270, 466, 320)
            cx_, cy_ = 398 + 68 * 0.47, 270 + 50 * 0.26                                      # la mini-carte : où on est dans la photo
            lcd.rect(int(cx_ - 34 / z), int(max(cy_ - 25 / z, 270)), int(cx_ + 34 / z), int(cy_ + 25 / z), UI.ORANGE)
    if LOWBAT[0] <= t < LOWBAT[1]:                                                    # il reste cinq minutes, la pile clignote
        a = REC[2][0]; lcd.rec(t - a, remaining=300 + int(LOWBAT[0] - a)); lcd.battery(1, blink=True, t=t); on = True
    if FULL[0] <= t < FULL[1]:
        lcd.message("MÉMOIRE PLEINE", t=t - FULL[0]); on = True
    if i in REW:
        u = (t - CUTS[i]) / (shot_end(i) - CUTS[i]); movie_ui(lcd, "rew", "x8", 0.86 - 0.62 * u); on = True
    if i in SLOW:
        k = SLOW.index(i); u = (t - CUTS[i]) / (shot_end(i) - CUTS[i])
        paused = k == len(SLOW) - 1 and u > 0.45
        movie_ui(lcd, "pause" if paused else "play", None if paused else "x1/4", 0.24 + 0.10 * k + (0.06 * min(u, 0.45) if paused else 0.08 * u)); on = True
    return lcd.compose(out) if on else out

# ------------------------------------------------------------------------------------------- l'habillage de la chaîne
def channel(out, t, bg=None):
    v = m2v(t); a, b, tit, art, men = CRED
    if a <= t <= b: AE.titre_musique(out, v, m2v(a), m2v(b), tit, art, men, style=TITLE_STYLE)   # le titre de la musique, en grand, une fois
    if t >= LOGO_IN: LG.bug(out, v, t_in=m2v(LOGO_IN))
    return out

# ------------------------------------------------------------------------------------------- la bande-son
def load_music():
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", MUSIQUE, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def soundtrack():
    mus = load_music()
    # le son du concert : la sono dans la salle, la foule, l'appareil qui filme (Kenny : « qu'on ait l'impression que c'est un concert live »)
    mus = CA.concert(mus, SR, inten, drops=[Bt(0), Bt(64), Bt(128), Bt(192), Bt(256)],
                     montees=[(Bt(56), Bt(64)), (Bt(176), Bt(192)), (REPRISE, Bt(256))], coupures=[(MINUIT, REPRISE)], tempo=BPM, b0=B0)
    def rms_w(x, w=int(0.4 * SR)):
        m = x if x.ndim == 1 else x.mean(1); n = len(m) // w; return np.sqrt((m[:n * w].reshape(n, w) ** 2).mean(1))
    lvl = np.median(rms_w(mus[int(16 * SR):int(160 * SR)]))
    mix = np.zeros((int((INTRO + len(mus) / SR) * SR) + SR, 2))
    def put(v, y, gdb=0.0):
        y = np.asarray(y, np.float64); y = y[:, None] * np.ones((1, 2)) if y.ndim == 1 else y
        i = int(v * SR); m_ = min(len(y), len(mix) - i); mix[i:i + m_] += y[:m_] * 10 ** (gdb / 20)
    jin = YI.build_audio(); put(0, jin * lvl / rms_w(jin).max())                     # le jingle au niveau de la musique
    put(INTRO, mus)
    a = CRED[0]                                                                       # le titre en LED : le filtre qui s'ouvre
    fx = [(a + 0.10, SFX.whoosh(1.2, 200, 9000, 0.35), -18), (a + 1.10, SFX.shine(0.10), -14)]
    for a, b, p in REC: fx += [(a - 0.08, SFX.rec_beep(), -10), (a + 0.45, SFX.af_beep(), -8)]
    for j, (kind, d, pre) in TRANS.items():
        c = CUTS[j] - pre
        fx += {"declic": [(c, SFX.shutter(), -4)], "lecture": [(c, SFX.af_beep(), -12)], "swoosh": [(c - 0.03, SFX.whoosh(0.45, 300, 8000, 0.5), -10)],
               "zoom_num": [(c, SFX.zoom_motor(0.55), -8)]}[kind]
    fx += [(LOWBAT[0] + 0.20, SFX.battery_beeps(3), -10), (CUTS[DZ_SHOT] + 0.02, SFX.zoom_motor(0.9), -12), (MINUIT + 0.01, SFX.power_off(), -6)]
    for m, y, g in fx:
        if m < G_M - 0.1: put(m2v(m), y, g)
    out = FIN.end_audio(mix, SR, G)                                                   # la dernière photo, la pile qui lâche, le CD qui saute
    return np.clip(out / max(np.abs(out).max(), 1e-6) * 0.92, -1, 1)

def write_sound(wav):
    au = soundtrack()
    with wave.open(wav, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())
    print("son", wav, round(len(au) / SR, 2), "s")

# ------------------------------------------------------------------------------------------- le rendu
def frame_at(v, state):
    """une image de la vidéo (v en secondes de vidéo). state garde l'image précédente, la dernière photo, la fin."""
    if v < INTRO:
        if "intro" not in state: state["intro"] = YI.build_intro(W, H, FPS)[1]
        return state["intro"](v)
    if v < G:
        t = v - INTRO
        out, i = program(t, state.get("prev"), state["rng"]); state["prev"] = out; state["last"] = out
        out = channel(lcd_layer(out, t, i).copy(), t)
        if t < 0.40:                                                                  # l'émission sort du blanc du flash de l'intro
            w = 0.55 * (1 - t / 0.40) ** 2; out = cv2.addWeighted(out, 1 - w, np.full_like(out, 255), w, 0)
        return out
    if "fins" not in state:
        last = state.get("last")
        if last is None or state.get("last_t", 0) < G - INTRO - 0.5: last, _ = program(G_M - 0.001, None, state["rng"])
        state["fins"] = FIN.fin_frames(last, W, H, FPS)
    out = state["fins"][min(int(round((v - G) * FPS)), len(state["fins"]) - 1)]
    if v < G + FIN.FREEZE + FIN.MSG: out = channel(out.copy(), v - INTRO)
    return out

def render(path, va, vb):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-an", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "9000k", "-maxrate", "12000k", "-bufsize", "18000k",
                            "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    state = {"rng": np.random.default_rng(int(va * 100) + 5)}
    f0, f1 = int(round(va * FPS)), int(round(min(vb, TOTAL) * FPS))
    for fi in range(f0, f1):
        v = fi / FPS; out = frame_at(v, state); state["last_t"] = v - INTRO
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        if fi % 500 == 0: print(f"{v:7.2f} / {TOTAL:.2f}", flush=True)
    enc.stdin.close(); enc.wait(); print("DONE", path, f0, f1)

def stills(prefix, ts):
    for t in ts:
        state = {"rng": np.random.default_rng(7)}
        v = m2v(t) if t >= 0 else -t                                                  # un temps négatif = un temps de vidéo
        if INTRO <= v < G:                                                            # on « chauffe » l'appareil du plan sur 0,3 s
            for k in range(15, 0, -1): frame_at(max(v - k / FPS, INTRO), state)
        cv2.imwrite(f"{prefix}_{t:07.2f}.jpg", frame_at(v, state)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])

if __name__ == "__main__":
    if sys.argv[1] == "son": write_sound(sys.argv[2])
    elif sys.argv[1] == "rendu": render(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    elif sys.argv[1] == "images": stills(sys.argv[2], [float(x) for x in sys.argv[3:]])
    elif sys.argv[1] == "info":
        print("total", round(TOTAL, 2), "plans", len(E), "G", round(G, 2))
        for k, v_ in [("COUNT", COUNT), ("POWER", POWER), ("REW", REW), ("SLOW", SLOW), ("GADIN", GADIN), ("PZOOM", PZOOM), ("DZ", DZ_SHOT)]: print(k, v_)
        for j, tr in TRANS.items(): print("trans", j, round(CUTS[j], 2), E[j][1], tr[0])
        for i, (n, num) in PHOTO.items(): print("photo", i, round(CUTS[i], 2), E[i][1], n)
