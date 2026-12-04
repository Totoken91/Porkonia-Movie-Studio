"""Intro de chaîne Canal Pork « banc-titre fanfare » (validée par Kenny le 15 nov. 2026), 5,4 s, toute taille / cadence.
Remplace l'intro « version 1 · vraie télé ». Même interface : build_intro(W, H, FPS) -> (DUR, frame(t), audio mono 48 kHz brut).
Image : neige, la télé accroche la synchro, puis le logo se monte comme des papiers découpés filmés image par image
(12,5 poses/s, petite ombre, léger tremblé) : la pastille monte d'en bas et se pose sur l'accord, la tête descend
(1re clochette), les yeux arrivent par les côtés et le groin d'en bas (2e), la couronne tombe (3e) ; la caméra recule,
les lettres arrivent par paires depuis le centre (l+P, a+o, n+r, a+k, puis le C) ; le titre complet reste ~2 s, le
cochon cligne de l'œil, glitch de bande et noir. Calques : calques/ (dans ce dossier) (split_logo.py).
Son : le jingle d'origine (notes inchangées) sur la pastille et le cochon, puis la fanfare FM « ta-ta-ta-TAAA » qui monte
trois fois (do, mi, do aigu) avec la basse et une timbale grave, accord final cuivres + piano électrique, « ti-ling »
sur le clin d'œil, fondu pendant le glitch (pas de bande qui ralentit : refusé, « vioum »).
Refusés par Kenny (ne pas remettre) : flou de bouger, coups de caméra, écrasement des morceaux, souffles/bruitages,
wood-block et attaques sèches (« tchik »), harpe (« trop chargé »), bande qui ralentit à la fin.
"""
import os as _os
HAB = _os.environ.get("CANAL_PORK_DIR", _os.path.dirname(_os.path.abspath(__file__)))       # le dossier habillage-canal-pork (où qu'il soit)
import os, json, subprocess, numpy as np, cv2
from PIL import Image
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
CAL = _os.path.join(HAB, "calques")
SR = 48000
DUR = 5.4
JB = 0.50                                                   # le jingle démarre à 0,5 s
LAND = dict(pastille=0.88, tete=JB + 0.62, yeux=JB + 0.78, couronne=JB + 0.94)
LETTERS = [2.24, 2.40, 2.56, 2.72, 2.88]                    # paires de lettres posées, puis le C (titre complet)
BLINK, ZOOM = 3.92, (1.60, 2.04)


# ================================================================================================= son ==========
def _lowpass(x, fc, order=2): return sosfilt(butter(order, fc, fs=SR, output="sos"), x)
def _bandpass(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)

def _reverb(x, rng, secs=2.0, mix=0.4, damp=4000):
    L = int(secs * SR); ir = rng.normal(0, 1, L) * np.exp(-np.arange(L) / SR * 6.9 / secs)
    ir = _lowpass(ir, damp); ir /= np.sqrt(np.sum(ir ** 2))
    return x * (1 - mix) + fftconvolve(x, ir)[:len(x)] * mix * 2.2

def jingle(n, rng):
    """le jingle d'origine de la chaîne, inchangé (accord à 0,35 s, clochettes sol-si-ré à partir de 0,62 s)."""
    tt = np.arange(n) / SR
    def fmn(f, t0, dur, amp, ratio=1.0, index=2.2, bell=False):
        y = np.zeros(n); m = (tt >= t0) & (tt < t0 + dur); d = tt[m] - t0
        I = index * np.exp(-d * (2.5 if bell else 6))
        env = np.minimum(d / 0.004, 1) * np.exp(-d * (1.4 if bell else 2.2))
        y[m] = np.sin(2 * np.pi * f * d + I * np.sin(2 * np.pi * f * ratio * d)) * env * amp
        if not bell: y[m] += np.sin(2 * np.pi * f * 14 * d) * np.exp(-d * 40) * amp * 0.12
        return y
    j = np.zeros(n)
    for i, f in enumerate([130.81, 196.0, 246.94, 293.66, 329.63]): j += fmn(f, 0.35 + i * 0.012, 2.2, 0.22)
    j += fmn(65.41, 0.35, 2.2, 0.35, ratio=1, index=0.6)
    for i, f in enumerate([783.99, 987.77, 1174.66]): j += fmn(f, 0.62 + i * 0.16, 1.6, 0.10, ratio=3.5, index=1.6, bell=True)
    return _lowpass(_reverb(j, rng, 2.0, 0.4, 4000), 6500)

def _tail(y, ms=25):                                        # une note coupée net fait un clic : petit fondu de fin
    k = min(len(y), int(ms / 1000 * SR))
    if k > 1: y = y.copy(); y[-k:] *= np.linspace(1, 0, k) ** 2
    return y

def fm_note(f, dur, amp, ratio=1.0, index=2.2, bell=False):  # piano électrique FM / clochettes, comme le jingle
    d = np.arange(int(dur * SR)) / SR
    I = index * np.exp(-d * (2.5 if bell else 6)); env = np.minimum(d / 0.004, 1) * np.exp(-d * (1.4 if bell else 2.2))
    y = np.sin(2 * np.pi * f * d + I * np.sin(2 * np.pi * f * ratio * d)) * env * amp
    if not bell: y += np.sin(2 * np.pi * f * 14 * d) * np.exp(-d * 40) * amp * 0.12
    return _tail(y)

def fm_brass(f, dur, amp, attack=0.07, seed=0):             # cuivres FM façon DX7
    r = np.random.default_rng(seed); d = np.arange(int(dur * SR)) / SR; y = np.zeros(len(d))
    I = 1.2 + 2.6 * (1 - np.exp(-d / 0.035)) * np.exp(-d / 0.5) + 0.8 * (1 - np.exp(-d / 0.035))
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.3 * d) * np.clip((d - 0.25) / 0.3, 0, 1)
    for det in (-0.0018, 0.0018):
        ph = 2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR + r.uniform(0, 6); y += np.sin(ph + I * np.sin(ph))
    env = np.clip(d / attack, 0, 1) ** 0.7 * (0.8 + 0.2 * np.exp(-d / 0.3)) * np.exp(-d / 1.7)
    return _tail(_lowpass(y, 3000) * env * amp / 2, 30)

def fm_pad(freqs, env, index=0.9, detune=0.0035, seed=6):   # nappe FM (même famille que le jingle)
    r = np.random.default_rng(seed); n = len(env); d = np.arange(n) / SR; y = np.zeros(n); e = env / (env.max() + 1e-9)
    for f in freqs:
        for det in (-detune, detune):
            ff = f * (1 + det); ph = r.uniform(0, 6)
            y += np.sin(2 * np.pi * ff * d + ph + index * (0.4 + 0.6 * e) * np.sin(2 * np.pi * ff * d + ph * 0.5))
    y = _lowpass(y, 2800); ref = np.percentile(np.abs(y[int(0.05 * SR):]), 99.5)
    return np.clip(y / (ref + 1e-9), -1.5, 1.5) * env

def felt_drum(amp, f0=95, f1=58, seed=3):                   # timbale grave (pas d'attaque sèche)
    r = np.random.default_rng(seed); d = np.arange(int(0.6 * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-d / 0.05)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-d / 0.16) + _lowpass(r.normal(0, 1, len(d)), 400) * np.exp(-d / 0.02) * 0.4
    return y * amp

def build_audio():
    n = int(DUR * SR); tt = np.arange(n) / SR; T = LETTERS[4]; Z0 = ZOOM[0]
    mus, dry, wk = np.zeros(n), np.zeros(n), np.zeros(n)
    def put(buf, t, y):
        i = int(round(t * SR)); m = min(len(y), n - i)
        if m > 0: buf[i:i + m] += y[:m]
    ep = lambda f, a, d=1.4: fm_note(f, d, a)
    bell = lambda f, a, d=1.6: fm_note(f, d, a, ratio=3.5, index=1.6, bell=True)
    fbass = lambda f, a, d=1.0: fm_note(f, d, a, ratio=1, index=0.6)
    # 1) le jingle d'origine (avec son petit démarrage de bande), calé sur la pastille et le cochon
    jn = n - int(JB * SR); j = jingle(jn, np.random.default_rng(4)); tj = np.arange(jn) / SR
    sp = 1 - 0.05 * np.clip(1 - (tj - 0.35) / 0.2, 0, 1) * (tj > 0.3)
    dry[int(JB * SR):] = np.interp(np.clip(np.cumsum(sp) - sp[0], 0, jn - 2), np.arange(jn), j)
    # 2) la fanfare : nappe en tension sur sol pendant le recul et les lettres, « ta-ta-ta-TAAA » qui monte trois fois
    g = 0.15 + 0.85 * np.clip((tt - Z0) / (T - Z0), 0, 1) ** 1.5
    win = np.clip((tt - Z0) / 0.03, 0, 1) * np.clip((T + 0.03 - tt) / 0.03, 0, 1)
    mus += fm_pad([196.0, 246.94, 293.66, 392.0], g * win * 0.15 + 1e-9, seed=20)
    put(mus, Z0, fbass(98.0, 0.30)); put(mus, Z0, fbass(49.0, 0.2))
    for land, (pick, target) in zip([2.24, 2.56, T], [(392.0, 523.25), (523.25, 659.26), (783.99, 1046.5)]):
        for k in range(3): put(mus, land - 0.16 + k * 0.053, fm_brass(pick, 0.09, 0.16, attack=0.015, seed=k))
        if land < T:
            put(mus, land, fm_brass(target, 0.30, 0.20, seed=7)); put(mus, land, felt_drum(0.30, 105, 62)); put(mus, land, fbass(98.0, 0.28))
    # 3) le titre : cuivres + accord du jingle au piano électrique, basse grave, timbale, clochette en do, nappe tenue
    for k, f in enumerate([261.63, 329.63, 392.0, 523.25, 659.26]): put(mus, T, fm_brass(f, DUR - T, 0.12, seed=10 + k))
    put(mus, T, fm_brass(1046.5, DUR - T, 0.10, seed=20)); put(mus, T, felt_drum(0.45, 110, 58))
    for k, f in enumerate([130.81, 196.0, 246.94, 293.66, 329.63]): put(mus, T + k * 0.012, ep(f, 0.22, 2.4))
    for k, f in enumerate([261.63, 392.0, 493.88, 659.26]): put(mus, T + k * 0.012, ep(f, 0.12, 2.4))
    put(mus, T, fbass(65.41, 0.36, 2.4)); put(mus, T, fbass(32.70, 0.26, 2.4)); put(mus, T, bell(1046.5, 0.15, 1.4))
    hold = (tt >= T) * np.clip((tt - T) / 0.08, 0, 1) * (0.65 + 0.35 * np.exp(-np.maximum(tt - T, 0) / 0.9))
    mus += fm_pad([65.41, 130.81, 196.0, 261.63, 329.63, 493.88, 587.33], hold * 0.16, seed=8)
    # 4) clin d'œil : « ti-ling » (sol puis do aigus) ; la tenue s'efface un instant dessous
    put(wk, BLINK + 0.02, bell(1567.98, 0.45)); put(wk, BLINK + 0.10, bell(2093.0, 0.40))
    mus = _lowpass(_reverb(mus, np.random.default_rng(4), 2.0, 0.38, 4000), 6500)
    wk = _lowpass(_reverb(wk, np.random.default_rng(5), 1.0, 0.25, 6000), 7000)
    body = mus + dry; local = np.abs(body[int(3.40 * SR):int(3.88 * SR)]).max()
    wk = wk / (np.abs(wk).max() + 1e-9) * 0.55 * local
    duck = 1 - 0.55 * np.clip(np.minimum((tt - (BLINK - 0.10)) / 0.08, (BLINK + 0.45 - tt) / 0.25), 0, 1)
    mix = body * duck + wk; mix = mix / (np.abs(mix).max() + 1e-9) * 0.85
    # la télé : neige, puis bourdonnement de synchro pendant qu'elle accroche
    rng = np.random.default_rng(21); saw = (tt * 50) % 1 - 0.5
    mix += _bandpass(np.sign(saw) * 0.5 + saw, 250, 3500) * 0.22 * np.clip(1 - (tt - 0.30) / 0.16, 0, 1) * (tt >= 0.30) * 0.9
    mix += rng.normal(0, 1, n) * (0.16 * (tt < 0.30) + 0.04 * np.clip(1 - (tt - 0.30) / 0.3, 0, 1) * (tt >= 0.30)) * 0.9
    i0 = int((DUR - 0.38) * SR); u = np.arange(n - i0) / (n - i0); mix[i0:] *= 0.5 + 0.5 * np.cos(np.pi * u)   # fondu final
    return mix / np.abs(mix).max() * 0.9


# ================================================================================================ image ==========
def _cl(x): return min(max(x, 0.0), 1.0)
def _sine(x): x = _cl(x); return 0.5 - 0.5 * np.cos(np.pi * x)
def _sine_out(x): x = _cl(x); return np.sin(np.pi / 2 * x)
def _ein(x, p=2): return _cl(x) ** p
def _lerp(a, b, u): return a + (b - a) * u

class _Piece:
    def __init__(s, name, x, y, pre):
        im = Image.open(f"{CAL}/{name}.png").convert("RGBA")
        s.w0, s.h0 = im.size; s.cx, s.cy = x + s.w0 / 2, y + s.h0 / 2; s.pre = pre
        im = im.resize((max(1, round(s.w0 * pre)), max(1, round(s.h0 * pre))), Image.LANCZOS)
        a = np.array(im).astype(np.float32) / 255; a[..., :3] *= a[..., 3:4]
        s.pm = cv2.copyMakeBorder(a * 255, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0)

def build_intro(W, H, FPS):
    if not os.path.exists(f"{CAL}/layout.json"):           # les calques se fabriquent depuis logo.png / logo_canal.png
        subprocess.run(["python3", os.path.join(HERE, "split_logo.py")], check=True)
    L = json.load(open(f"{CAL}/layout.json")); CW, CH = L["toile"]
    # on dessine à la définition PAL (576 lignes pour le petit côté), puis on agrandit à W x H
    k = 576 / min(W, H); IW, IH = int(round(W * k)), int(round(H * k)); u = min(IW, IH) / 576
    pos = {}
    for l in L["calques"]: pos.setdefault(l["calque"], []).append((l["x"], l["y"]))
    S_FIN = 0.82 * IW / CW
    med = {n: _Piece(n, *pos[n][0], 0.8) for n in ["pastille_fond", "pastille_anneau", "cochon_tete", "cochon_oeil_g", "cochon_oeil_d", "cochon_groin", "couronne"]}
    canal = [_Piece(f"lettre_{c}", *pos[f"lettre_{c}"][i], 0.6) for c, i in [("C", 0), ("a", 0), ("n", 0), ("a", 1), ("l", 0)]]
    pork = [_Piece(f"lettre_{c}", *pos[f"lettre_{c}"][0], 0.6) for c in "Pork"]
    ORDER = {id(p): i for i, p in enumerate(list(med.values()) + canal + pork)}
    MCX, MCY, MD = med["pastille_anneau"].cx, med["pastille_anneau"].cy, med["pastille_anneau"].w0
    S_BIG = 0.60 * min(IW, IH) / MD
    def fin_xy(cx, cy): return IW / 2 + (cx - CW / 2) * S_FIN, IH / 2 + (cy - CH / 2) * S_FIN + 4 * u

    def draw(cv, p, X, Y, s, sy=1.0, shadow=False):
        kk = s / p.pre; A2 = np.array([[kk, 0], [0, kk * sy]], np.float32)
        h, w = p.pm.shape[:2]; t = np.array([X, Y], np.float32) - A2 @ np.array([w / 2, h / 2], np.float32)
        cor = (A2 @ np.array([[0, w, 0, w], [0, 0, h, h]], np.float32)).T + t
        x0, y0 = np.floor(cor.min(0)).astype(int); x1, y1 = np.ceil(cor.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, IW), min(y1, IH)
        if x1 <= x0 or y1 <= y0: return
        roi = cv2.warpAffine(p.pm, np.hstack([A2, (t - [x0, y0])[:, None]]), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=0)
        if shadow: roi[..., :3] = 0; roi[..., 3] *= 0.42
        cv[y0:y1, x0:x1] = roi + cv[y0:y1, x0:x1] * (1 - roi[..., 3:4] / 255)

    def scene(t):
        chord, b1, b2, b3 = LAND["pastille"] - 0.03, LAND["tete"], LAND["yeux"], LAND["couronne"]
        v = _sine((t - 1.60) / 0.44); gs = _lerp(S_BIG, S_FIN, v); fx, fy = fin_xy(MCX, MCY)
        gx, gy = _lerp(IW / 2, fx, v), _lerp(IH / 2, fy, v)
        out = []; off = (IH / 2 + 260 * u) / gs
        def mp(q, dx=0, dy=0, sy=1, mv=False): out.append((q, gx + (q.cx - MCX + dx) * gs, gy + (q.cy - MCY + dy) * gs, gs, sy, mv))
        def slide(t_land, dur): return _sine_out((t - (t_land - dur)) / dur)
        if t >= 0.30:
            kk = slide(chord, 0.55); mp(med["pastille_fond"], dy=(1 - kk) * off, mv=kk < 1); mp(med["pastille_anneau"], dy=(1 - kk) * off, mv=kk < 1)
        if t >= b1 - 0.26:
            kk = slide(b1, 0.26); mp(med["cochon_tete"], dy=-(1 - kk) * off, mv=kk < 1)
        blink = 1 - 0.9 * np.sin(np.pi * _cl((t - BLINK) / 0.16)) ** 2
        if t >= b2 - 0.26:
            kk = slide(b2, 0.26); side = (IW / 2 + 240 * u) / gs
            mp(med["cochon_oeil_g"], dx=-(1 - kk) * side, sy=blink, mv=kk < 1); mp(med["cochon_oeil_d"], dx=(1 - kk) * side, sy=blink, mv=kk < 1)
            mp(med["cochon_groin"], dy=(1 - kk) * off, mv=kk < 1)
        if t >= b3 - 0.30:
            kk = _ein((t - (b3 - 0.30)) / 0.30, 2); mp(med["couronne"], dy=-(1 - kk) * off, mv=kk < 1)
        order = [(canal[4], -1), (pork[0], 1), (canal[3], -1), (pork[1], 1), (canal[2], -1), (pork[2], 1), (canal[1], -1), (pork[3], 1), (canal[0], -1)]
        for i, (q, side) in enumerate(order):
            t_land = LETTERS[i // 2]; t0 = t_land - 0.34
            if t < t0: continue
            kk = _sine_out((t - t0) / 0.34); X, Y = fin_xy(q.cx, q.cy)
            out.append((q, _lerp(IW / 2 + side * (IW / 2 + 140 * u), X, kk), Y, S_FIN, 1, kk < 1))
        return out

    rng = np.random.default_rng(3); yy = np.arange(IH, dtype=np.float32); BGc = np.array([9, 7, 7], np.float32)
    def snow():
        s = (rng.random((IH, IW // 2 + 1)).repeat(2, 1)[:, :IW] * 255).astype(np.float32); return np.repeat(s[..., None], 3, 2)
    def hue(img, deg):
        m = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
        m[..., 0] = ((m[..., 0].astype(np.int16) + int(deg / 2)) % 180).astype(np.uint8)
        return cv2.cvtColor(m, cv2.COLOR_HSV2RGB).astype(np.float32)

    def frame(t):
        if t < 0.30: out = snow()
        else:
            ts = np.floor(t * 12.5) / 12.5; step = int(np.floor(t * 12.5))     # banc-titre : une pose toutes les 4 images à 50 Hz
            items = sorted(scene(ts), key=lambda it: ORDER[id(it[0])])
            wx, wy = np.random.default_rng(step).normal(0, 0.5 * u, 2)
            cv = np.zeros((IH, IW, 4), np.float32)
            for i, (p, X, Y, s, sy, mv) in enumerate(items):
                X, Y = X + wx, Y + wy
                if mv:
                    j = np.random.default_rng(step * 97 + ORDER[id(p)] * 7 + i).normal(0, 1, 2); X, Y = X + j[0] * 0.9 * u, Y + j[1] * 0.9 * u
                d = (7 if mv else 2.5) * u
                draw(cv, p, X + d, Y + d * 1.3, s, sy, shadow=True); draw(cv, p, X, Y, s, sy)
            out = cv[..., :3] + BGc * (1 - cv[..., 3:4] / 255)
            if t < 0.44:                                                       # la télé accroche la synchro
                v = (t - 0.30) / 0.14; e = (1 - v) ** 1.6; slope = 2.2 * e + 0.15; drift = t * 3100 * IW / 1440; BL = int(IW * 0.19)
                wide = np.concatenate([out, np.full((IH, BL, 3), 4, np.float32)], 1); Wt = IW + BL
                sh = ((slope * Wt * yy / IH + drift) % Wt).astype(np.int32)
                out = np.stack([np.roll(wide[i], sh[i], 0)[:IW] for i in range(IH)])
                out = hue(out, 140 * e * np.sin(t * 23)) * (0.55 + 0.45 * v) + snow() * 0.5 * e
            if t > DUR - 0.35:                                                 # glitch de bande, puis noir
                kk = (t - (DUR - 0.35)) / 0.35; s2 = rng.normal(0, 40 * kk * IW / 1440, IH).astype(np.int32)
                out = np.stack([np.roll(out[i], s2[i], 0) for i in range(IH)]) * (1 - kk)
        if (IW, IH) != (W, H): out = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)
        return out

    return DUR, frame, build_audio()
