"""Bande démo du rendu Canal Pork digicam (17 déc. 2026) : un montage complet qui utilise TOUT l'habillage, dans l'ordre.
Il sert de modèle (comme moteur-3d/clip/clip_post.py pour le rendu VHS). Matière : le clip « Casa déraille » (images 4:3
et musique de Kenny, pas dans le dépôt : chemins IMAGES et MUSIQUE ci-dessous).

  intro Y2K (5,6 s)
  écran titre « CASA DÉRAILLE » sur l'image floutée → refrain sur le toit, en plein jour :
     l'appareil démarre l'enregistrement (● REC, cadre d'autofocus qui se verrouille avec son bip-bip),
     titrage (en Frutiger Aero depuis le 18 déc. 2026), noms incrustés, logo de la chaîne avec son reflet,
     les six transitions (déclic photo au premier temps du refrain, swoosh, zoom numérique jusqu'aux pavés,
     bulle, étoile) et un plan en zoom numérique (barre de zoom orange)
  interlude écran de veille (6 s, le logo touche le coin)
  « Au café » : photos au flash feuilletées dans l'appareil (mode lecture, histogramme), titrage, nom incrusté
  le bus de nuit (15 i/s, grain, smear des phares), « il reste cinq minutes » (REC, pile qui clignote, bips),
  le saut et le gadin (photo au flash, image figée)
  fin : dernière photo, BATTERIE ÉPUISÉE, la musique bégaie, l'écran s'éteint.

    python3 exemple_demo.py demo.mp4            (≈ 55 s, 1440 x 1080, 50 i/s, environ 4 min de calcul)
"""
import sys, os, wave, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import porko_digicam as PD, digicam_ui as UI, digicam_sfx as S
import y2k_titles as T, y2k_logo as LG, y2k_intro as YI, y2k_transitions as TR, y2k_fin as FIN, y2k_interlude as IL

IMAGES = "/home/claude/casa/src/Casa-deraille/Images"
MUSIQUE = "/home/claude/casa/music.wav"
W, H, FPS, SR = 1440, 1080, 50, 48000
W0, H0 = 768, 576
DATE = "'04 12 17"

# ------------------------------------------------------------------------------------------- le montage (temps musique)
# (temps, image, réglages de cadre : c centre, z zoom début, z2 zoom fin, snap zoom éclair, tilt, pan, freeze, flash)
PART1 = [(49.060, 12, dict(c=(.75, .75), z=1.9, z2=2.05)), (51.323, 9, dict(c=(.5, .3), z=1.6, z2=1.7)),
         (52.002, 6, dict(c=(.55, .45), z=1.15, z2=1.2)), (52.690, 6, dict(c=(.6, .42), z=1.45, z2=1.5, tilt=3)),
         (53.209, 6, dict(c=(.62, .38), z=1.85, z2=1.95, tilt=-4)), (53.888, 10, dict(c=(.5, .5), z=1.06, z2=1.12)),
         (55.300, 14, dict(c=(.5, .45), z=1.15, z2=1.3)), (55.953, 15, dict(c=(.55, .4), z=1.3, z2=1.4, tilt=-3)),
         (57.150, 13, dict(c=(.4, .5), z=1.2, z2=1.4, snap=1)), (57.839, 16, dict(c=(.55, .45), z=1.3, z2=1.4)),
         (58.520, 18, dict(c=(.5, .5), z=1.05, z2=1.1)), (59.220, 17, dict(c=(.45, .45), z=1.2, z2=1.35)),
         (60.233, 19, dict(c=(.45, .6), z=1.2, z2=1.3, pan=(.15, 0))), (61.610, 20, dict(c=(.5, .5), z=1.06, z2=1.15)),
         (62.288, 35, dict(c=(.5, .5), z=1.2, z2=1.3)), (62.987, 10, dict(c=(.2, .42), z=1.25, z2=1.28, dz=(1.4, 3.4))),
         (64.460, 15, dict(c=(.55, .4), z=1.6, z2=1.7, tilt=4)), (65.212, 14, dict(c=(.5, .4), z=1.6, z2=1.75, tilt=-3)),
         (66.409, 6, dict(c=(.55, .45), z=1.15, z2=1.4)), (67.786, 16, dict(c=(.4, .4), z=1.6, z2=1.65)),
         (68.464, 13, dict(c=(.4, .45), z=1.3, z2=1.45)), (69.153, 18, dict(c=(.88, .42), z=1.9, z2=2.0)),
         (70.530, 56, dict(c=(.5, .45), z=1.2, z2=1.35)), (71.218, 17, dict(c=(.45, .45), z=1.5, z2=1.6))]
END1 = 72.000
PART2 = [(82.004, 25, dict(photo=125, c=(.5, .5), z=1.0)), (83.390, 26, dict(photo=126, c=(.5, .5), z=1.0)),
         (85.900, 27, dict(photo=127, c=(.5, .5), z=1.0)), (87.661, 31, dict(c=(.6, .5), z=1.1, z2=1.25)),
         (88.878, 32, dict(c=(.4, .5), z=1.12, z2=1.3)), (90.245, 34, dict(c=(.5, .5), z=1.1, z2=1.2, pan=(.05, 0))),
         (91.622, 29, dict(c=(.5, .5), z=1.12, z2=1.2)), (93.158, 28, dict(c=(.3, .45), z=1.12, z2=1.3)),
         (94.535, 33, dict(c=(.5, .5), z=1.15, z2=1.25)), (95.742, 21, dict(c=(.72, .38), z=1.4, z2=1.55, snap=1)),
         (96.780, 21, dict(c=(.74, .34), z=1.75, z2=1.85, tilt=6)), (97.289, 22, dict(c=(.5, .5), z=1.12, z2=1.16, freeze=1, photo_flash=1)),
         (98.656, 22, dict(c=(.32, .28), z=1.8, z2=1.85))]
END2 = 99.0                                                       # l'image se fige ici (G) : la batterie lâche
TRANS = {53.888: ("declic", 0.35, 0.06), 60.233: ("swoosh", 0.45, 0.22), 62.987: ("zoom_num", 0.55, 0.28),
         66.409: ("bulle", 0.55, 0.27), 69.153: ("etoile", 0.60, 0.30), 83.390: ("lecture", 0.40, 0.20), 85.900: ("lecture", 0.40, 0.20)}
SECT = [(49.0, .30), (51.2, .6), (53.9, .95), (72.0, .5), (82.0, 0.0), (87.6, .32), (95.7, .55), (97.25, 0.0), (98.6, .35)]

# ------------------------------------------------------------------------------------------- le temps de la vidéo
INTRO = YI.DUR
V1 = INTRO; V1E = V1 + (END1 - PART1[0][0])                      # partie 1
VI = V1E; VIE = VI + IL.DUR                                       # interlude
V2 = VIE; G = V2 + (END2 - PART2[0][0])                           # partie 2 jusqu'au gel
TOTAL = G + FIN.END
def m2v(m, part): return (V1 + m - PART1[0][0]) if part == 1 else (V2 + m - PART2[0][0])

# ------------------------------------------------------------------------------------------- le son de la musique
def load_music():
    raw = subprocess.check_output(f"ffmpeg -v error -i {MUSIQUE} -f f32le -ac 2 -ar {SR} -", shell=True)
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def kicks(mus):
    """attaques de grosse caisse (pour les petits coups de caméra en rythme)."""
    m = mus.mean(1); hop, n = 480, 4096; fr = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n)
    sp = np.abs(np.fft.rfft(fr, axis=1)); f = np.fft.rfftfreq(n, 1 / SR)
    low = np.log1p(sp[:, f < 140].sum(1)); fl = np.maximum(0, np.diff(low, prepend=low[0])); fl /= np.percentile(fl, 99.5) + 1e-9
    pk = [i for i in range(3, len(fl) - 3) if fl[i] == fl[i - 3:i + 4].max() and fl[i] > 0.35]
    out = []; last = -1
    for i in pk:
        if i - last > 12: out.append((i * hop / SR + n / 2 / SR, min(fl[i], 1.2))); last = i
    return np.array(out)

# ------------------------------------------------------------------------------------------- la caméra à la main
IM = {}
def img(n):
    if n not in IM: IM[n] = cv2.imread(f"{IMAGES}/{n:03d}.jpg")[..., ::-1].copy()
    return IM[n]
def inten(m):
    v = SECT[0][1]
    for a, x in SECT:
        if m >= a: v = x
    return v
def kick(m, K):
    i = np.searchsorted(K[:, 0], m) - 1
    if i < 0: return 0.0
    return max(K[j, 1] * np.exp(-(m - K[j, 0]) / 0.085) for j in (i, max(i - 1, 0)))

def frame_shot(sh, i, m, K):
    t0, n, o = sh[i]; t1 = sh[i + 1][0] if i + 1 < len(sh) else t0 + 3
    lt, dur = m - t0, t1 - t0; u = min(max(lt / dur, 0), 1); src = img(n); h_, w_ = src.shape[:2]
    if "photo" in o:                                                                  # une photo : cadre fixe, au flash
        return cv2.resize(PD.flash_photo(src, 0.85), (W0, H0), interpolation=cv2.INTER_AREA), o, lt
    z = o.get("z", 1.12) + (o.get("z2", 1.18) - o.get("z", 1.12)) * u
    if o.get("snap"): z *= 0.70 + 0.30 * (1 - (1 - min(lt / 0.24, 1)) ** 3)
    cx, cy = o.get("c", (.5, .5)); px, py = o.get("pan", (0, 0)); cx += px * u; cy += py * u
    I = 0.0 if o.get("freeze") else inten(m)
    ph = np.random.default_rng(i * 31 + n).uniform(0, 6.3, 6)
    nx = np.sin(2 * np.pi * 0.8 * m + ph[0]) + 0.55 * np.sin(2 * np.pi * 2.1 * m + ph[1]) + 0.3 * np.sin(2 * np.pi * 5.3 * m + ph[2])
    ny = np.sin(2 * np.pi * 0.7 * m + ph[3]) + 0.55 * np.sin(2 * np.pi * 1.9 * m + ph[4]) + 0.3 * np.sin(2 * np.pi * 4.7 * m + ph[5])
    k = kick(m, K) * I; z *= 1 + 0.05 * k; amp = 1.5 + 13 * I
    dx, dy = nx * amp, ny * amp * 0.8 + 7 * k
    rot = o.get("tilt", 0) + (0.3 + 2.2 * I) * np.sin(2 * np.pi * 0.5 * m + ph[2]); z = max(z, 1.06)
    hw = 0.5 / z; cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hw), 1 - hw)
    s = W0 / w_ * z; a = np.deg2rad(rot); ca, sa = np.cos(a) * s, np.sin(a) * s; X, Y = cx * w_, cy * h_
    M = np.float32([[ca, -sa, W0 / 2 + dx - (ca * X - sa * Y)], [sa, ca, H0 / 2 + dy - (sa * X + ca * Y)]])
    return cv2.warpAffine(src, M, (W0, H0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), o, lt

CAMS = {}
def shoot(sh, part, i, m, K):
    """le plan i au temps musique m, passé dans l'appareil (une instance Porko Digicam par plan : sa coupe, son expo, son AF)."""
    fr, o, lt = frame_shot(sh, i, m, K)
    key = (part, i)
    for old in [k_ for k_ in CAMS if k_[0] != part or k_[1] < i - 2]: del CAMS[old]       # les appareils des plans finis
    if key not in CAMS:
        n = sh[i][1]
        pre = "flash" if ("photo" in o or o.get("photo_flash")) else PD.auto_preset(img(n))
        CAMS[key] = PD.Digicam(pre, out_wh=(W, H), seed=i + 100 * part)
        CAMS[key].cut(ae=0.0 if "photo" in o else 0.22, af=0.0 if "photo" in o else 1.0)
    dz = 1.0
    if "dz" in o: a, b = o["dz"]; t0 = sh[i][0]; t1 = sh[i + 1][0]; dz = a + (b - a) * min(max(lt / (t1 - t0), 0), 1)
    if o.get("photo_flash"): fr = PD.flash_photo(fr, 0.9 * np.exp(-max(lt, 0) / 0.5) + 0.25)
    return CAMS[key](fr, m, dz=dz, date=DATE), o, lt, dz

def program_frame(sh, part, m, K):
    times = [x[0] for x in sh]; i = int(np.searchsorted(times, m, side="right") - 1); i = max(i, 0)
    out, o, lt, dz = shoot(sh, part, i, m, K)
    for c, (kind, d, pre) in TRANS.items():                                           # une transition en cours ?
        if c - pre <= m < c - pre + d:
            j = times.index(min(times, key=lambda x: abs(x - c)))
            if j == i: A, _, _, _ = shoot(sh, part, j - 1, m, K); B = out
            else: A = out; B, _, _, _ = shoot(sh, part, j, m, K)
            out = getattr(TR, kind)(A, B, (m - (c - pre)) / d)
    return out, i, o, lt, dz

# ------------------------------------------------------------------------------------------- l'écran de l'appareil
def lcd_layer(out, part, sh, i, m, lt, dz):
    lcd = UI.LCD(W, H).begin(); on = False
    if part == 1:
        r0 = 53.888
        if r0 + 0.25 <= m < 56.6:
            lcd.rec(m - r0); lcd.battery(3); lcd.icons(30); lcd.af(m - r0 - 0.25); on = True
        if sh[i][2].get("dz"):
            lcd.rec(m - r0); lcd.battery(3); lcd.zoom(dz); on = True
    else:
        o = sh[i][2]
        if "photo" in o:
            lcd.playback(o["photo"], 127, out if m > 82.3 else None, info=None if m < 84.0 else "1/30   F2.8   ISO400  FLASH"); on = True
        r0 = 87.661
        if r0 <= m < 89.6: lcd.rec(m - r0); lcd.battery(2); lcd.icons(15); lcd.af(m - r0); on = True
        if 93.158 <= m < 95.742:
            lcd.rec(m - r0, remaining=300 + int(93.158 - r0)); lcd.battery(1, blink=True, t=m); on = True
    return lcd.compose(out) if on else out

# ------------------------------------------------------------------------------------------- les habillages de la chaîne
def channel(out, v):
    if V1 <= v < V1 + 3.6: T.card(out, v, V1, V1 + 3.6, "CASA DÉRAILLE", "Le clip  ·  2004", bg=out.copy())
    T.title(out, v, V1 + 5.7, V1 + 9.0, "En direct du toit", "CASABLANCA")
    T.name_tag(out, v, m2v(64.46, 1) + 0.02, m2v(65.212, 1) - 0.04, "Guitare", "SOFIANE", int(0.06 * W), int(0.70 * H))
    T.name_tag(out, v, m2v(70.53, 1) + 0.05, m2v(71.95, 1), "Batterie", "FREAKY KENNY", int(0.06 * W), int(0.70 * H))
    T.title(out, v, V2 + 0.15, V2 + 2.45, "Le soir même", "AU CAFÉ")
    T.name_tag(out, v, m2v(83.39, 2) + 0.9, m2v(85.9, 2) - 0.1, "Casque intégral", "SOFIANE", int(0.06 * W), int(0.70 * H))
    if V1 + 3.4 <= v < V1E: LG.bug(out, v, t_in=V1 + 3.4)
    if V2 <= v < G + FIN.FREEZE + FIN.MSG: LG.bug(out, v, t_in=V2 + 0.1)
    return out

# ------------------------------------------------------------------------------------------- la bande-son
def soundtrack(mus):
    def rms_w(x, w=int(0.4 * SR)):
        m = x if x.ndim == 1 else x.mean(1); n = len(m) // w; return np.sqrt((m[:n * w].reshape(n, w) ** 2).mean(1))
    lvl = np.median(rms_w(mus[int(49 * SR):int(100 * SR)]))
    out = np.zeros((int(TOTAL * SR) + SR, 2))
    def put(v, y, gdb=0.0):
        y = np.asarray(y, np.float64); y = y[:, None] * np.ones((1, 2)) if y.ndim == 1 else y
        i = int(v * SR); m_ = min(len(y), len(out) - i); out[i:i + m_] += y[:m_] * 10 ** (gdb / 20)
    jin = YI.build_audio(); put(0, jin * lvl / rms_w(jin).max())
    a = mus[int(PART1[0][0] * SR):int(END1 * SR)].copy(); f = int(0.06 * SR); a[:f] *= np.linspace(0, 1, f)[:, None]; a[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
    put(V1, a)
    _, _, ia = IL.build(320, 240); put(VI, ia * lvl / rms_w(ia).max())
    b = FIN.end_audio(mus[int(PART2[0][0] * SR):int((END2 + 2) * SR)], SR, G - V2); f = int(0.03 * SR); b[:f] *= np.linspace(0, 1, f)[:, None]
    put(V2, b)
    sfx = [(m2v(53.888, 1) - 0.06, S.shutter(), -4), (m2v(53.888, 1) + 0.30, S.rec_beep(), -10), (m2v(53.888, 1) + 0.70, S.af_beep(), -8),
           (m2v(60.233, 1) - 0.25, S.whoosh(0.45, 300, 8000, 0.5), -10), (m2v(62.987, 1) - 0.28, S.zoom_motor(0.55), -8),
           (m2v(62.987, 1) + 0.3, S.zoom_motor(1.1), -12), (m2v(66.409, 1) - 0.27, S.bloop(), -6), (m2v(66.409, 1) - 0.2, S.sparkle(5, 2), -10),
           (m2v(69.153, 1) - 0.3, S.sparkle(7, 5), -8), (m2v(83.39, 2) - 0.2, S.rec_beep(), -16), (m2v(85.9, 2) - 0.2, S.rec_beep(), -16),
           (m2v(87.661, 2) + 0.02, S.rec_beep(), -10), (m2v(87.661, 2) + 0.45, S.af_beep(), -8), (m2v(93.158, 2) + 0.2, S.battery_beeps(3), -10),
           (m2v(97.289, 2), S.shutter(), -6),
           (V1 + 0.15, S.boom(0.45), -12), (V1 + 0.80, S.shine(0.12), -8),
           (V1 + 5.7 + 0.25, S.sparkle(4, 8), -12), (V1 + 5.7 + 0.30, S.whoosh(0.4, 600, 9000, 0.35), -14), (V1 + 5.7 + 0.85, S.shine(0.10), -12),
           (V2 + 0.15 + 0.25, S.sparkle(4, 9), -12), (V2 + 0.15 + 0.30, S.whoosh(0.4, 600, 9000, 0.35), -14)]
    for v, y, g in sfx: put(v, y, g)
    out = out[:int(TOTAL * SR)]
    return np.clip(out / max(np.abs(out).max(), 1e-6) * 0.92, -1, 1)

# ------------------------------------------------------------------------------------------- le rendu
def write_sound(wav):
    mus = load_music(); au = soundtrack(mus)
    with wave.open(wav, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())

def render(path, t_a=0.0, t_b=None):
    """rend la vidéo de t_a à t_b. Vidéo entière : image + son. Un morceau (pour calculer en parallèle) : image seule,
    à assembler ensuite sans réencodage, avec le son de write_sound()."""
    mus = load_music(); K = kicks(mus)
    t_b = TOTAL if t_b is None else t_b; whole = t_a == 0 and t_b >= TOTAL
    if whole: wav = os.path.splitext(path)[0] + "_son.wav"; write_sound(wav); aud = f"-i {wav} -map 0:v -map 1:a -c:a aac -b:a 256k -shortest"
    else: aud = "-an"
    enc = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - {aud} "
                           f"-c:v libx264 -preset veryfast -b:v 9000k -maxrate 12000k -bufsize 18000k -pix_fmt yuv420p -movflags +faststart {path}",
                           shell=True, stdin=subprocess.PIPE)
    _, intro_frame, _ = YI.build_intro(W, H, FPS); _, inter_frame, _ = IL.build(W, H)
    last = None; fins = None
    for fi in range(int(round(t_a * FPS)), int(round(t_b * FPS))):
        v = fi / FPS
        if v < V1: out = intro_frame(v)
        elif v < V1E:
            m = PART1[0][0] + (v - V1); out, i, o, lt, dz = program_frame(PART1, 1, m, K)
            out = lcd_layer(out, 1, PART1, i, m, lt, dz); out = channel(out, v)
        elif v < VIE: out = inter_frame(v - VI)
        elif v < G:
            m = PART2[0][0] + (v - V2); out, i, o, lt, dz = program_frame(PART2, 2, m, K); last = out.copy()
            out = lcd_layer(out, 2, PART2, i, m, lt, dz); out = channel(out, v)
        else:
            if fins is None:
                if last is None: last, *_ = program_frame(PART2, 2, END2 - 0.02, K)
                fins = FIN.fin_frames(last, W, H, FPS)
            out = fins[min(int(round((v - G) * FPS)), len(fins) - 1)]
            if v < G + FIN.FREEZE + FIN.MSG: out = channel(out.copy(), v)
        enc.stdin.write(np.ascontiguousarray(out).tobytes())
        if fi % 250 == 0: print(f"{v:6.1f} s / {TOTAL:.1f}", flush=True)
    enc.stdin.close(); enc.wait(); print("DONE", path, round(TOTAL, 2), "s")

if __name__ == "__main__":
    if sys.argv[1] == "--son": write_sound(sys.argv[2]); sys.exit()
    a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0; b = float(sys.argv[3]) if len(sys.argv) > 3 else None
    render(sys.argv[1], a, b)
