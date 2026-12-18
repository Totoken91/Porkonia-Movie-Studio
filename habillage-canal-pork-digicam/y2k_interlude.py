"""Interlude de pause pub du rendu Canal Pork digicam : l'ÉCRAN DE VEILLE (le pendant des interludes en papiers découpés du VHS).
Comme le logo des lecteurs DVD des années 2000 qui se promène sur l'écran noir : le logo Canal Pork 2004 (le cochon chrome
dans sa bulle entre « Canal » et « Pork ») glisse en diagonale, rebondit sur les bords en changeant de couleur à chaque
rebond (avec un petit « pong » de clochette)... et finit par toucher PILE LE COIN : éclair, gerbe d'éclats, accord de la
chaîne, le logo passe par toutes les couleurs. Puis la bande numérique se défait en pavés et c'est la pub.
Jamais de texte (règle de Kenny pour les interludes : « Publicité », c'est implicite).

    python3 y2k_interlude.py sortie.mp4 [--apercu]      # 6,0 s, 1440 x 1080, 50 i/s ; le son brut sort aussi dans sortie_raw.wav
    DUR, frame, audio = build(W, H)                      # pour l'insérer dans un montage
"""
import sys, os, wave, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import y2k_titles as T, y2k_logo_plat as YL, digicam_sfx as S
import porko_digicam as PD

DUR, TC = 6.0, 4.2                       # durée, instant où le logo touche le coin
TINTS = [(1.0, 1.0, 1.0), (0.45, 1.0, 1.0), (1.0, 0.45, 0.95), (0.55, 1.0, 0.45), (1.0, 0.82, 0.35), (0.55, 0.65, 1.0)]

def build(W=1440, H=1080):
    sc = 0.55
    I = YL.Logo(int(W * sc), int(H * sc))
    l, t, r, b = YL.logo_box(I); lw, lh = r - l, b - t; ox, oy = I.cx - l, I.cy - t          # centre du logo dans sa boîte
    Lx, Ly = W - lw, H - lh
    X0, Y0 = 0.22 * Lx, 0.55 * Ly
    vx, vy = (3 * Lx - X0) / TC, (3 * Ly - Y0) / TC                                            # dépliés : coin bas-droit pile à TC
    def tri(X, L): X = X % (2 * L); return X if X <= L else 2 * L - X
    bx = [n * Lx for n in (1, 2)]; by = [n * Ly for n in (1, 2)]
    bounces = sorted([(v - X0) / vx for v in bx] + [(v - Y0) / vy for v in by])
    rng = np.random.default_rng(9)
    stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0, 6)) for _ in range(40)]
    rng2 = rng.uniform(0, 1, (22, 3))

    def frame(tt):
        out = np.zeros((H, W, 3), np.uint8)
        for (x, y, ph) in stars:                                                               # quelques points qui scintillent au fond
            v = int(70 * max(0.0, np.sin(tt * 1.5 + ph)) ** 6)
            if v > 4: out[int(y), int(x)] = (v, v, v)
        tc = min(tt, TC)
        x = tri(X0 + vx * tc, Lx); y = tri(Y0 + vy * tc, Ly)
        nb = sum(1 for bt in bounces if bt <= tt)
        if tt >= TC: tint = TINTS[int((tt - TC) * 10) % len(TINTS)]
        else: tint = TINTS[nb % len(TINTS)]
        pulse = 1.0 + (0.10 * np.exp(-(tt - TC) / 0.25) * np.cos((tt - TC) * 30) if tt > TC else 0.0)
        reg = np.zeros((int(lh * 1.3) + 4, int(lw * 1.3) + 4, 3), np.uint8); ry0 = int((reg.shape[0] - lh) / 2); rx0 = int((reg.shape[1] - lw) / 2)
        YL.logo_on(I, reg, rx0 + ox, ry0 + oy, tt * 1.6, 1.0, glint=(tt - TC - 0.2) / 0.6 if tt > TC else None)
        reg = (reg.astype(np.float32) * np.array(tint, np.float32)).clip(0, 255).astype(np.uint8)
        if abs(pulse - 1) > 0.005:
            reg = cv2.resize(reg, None, fx=pulse, fy=pulse)
        cx, cy = x + lw / 2, y + lh / 2
        x0, y0 = int(cx - reg.shape[1] / 2), int(cy - reg.shape[0] / 2)
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + reg.shape[1], W), min(y0 + reg.shape[0], H)
        out[ya:yb, xa:xb] = np.maximum(out[ya:yb, xa:xb], reg[ya - y0:yb - y0, xa - x0:xb - x0])
        k = W / 1440
        if tt > TC:                                                                            # le coin ! éclair et gerbe d'éclats
            u = tt - TC
            if u < 0.25: out = np.clip(out.astype(np.float32) + 255 * 0.7 * (1 - u / 0.25) ** 2, 0, 255).astype(np.uint8)
            for i in range(22):
                a = np.pi + rng2[i, 0] * (np.pi / 2); r = 60 * k + (300 + 500 * rng2[i, 1]) * k * (1 - np.exp(-u / 0.35))
                T.put_sparkle(out, W - 40 * k + np.cos(a) * r, H - 30 * k + np.sin(a) * r, (18 + 26 * rng2[i, 2]) * k * np.exp(-u / 0.9), np.exp(-u / 0.9), warm=i % 2 == 0)
            for i, (fx, fy, ph) in enumerate(((0.3, 0.3, 0), (0.7, 0.25, 1.3), (0.5, 0.6, 2.2), (0.18, 0.7, 3.1), (0.85, 0.62, 4.0))):
                tw = max(0.0, np.sin(u * 6 + ph)) ** 3
                T.put_sparkle(out, W * fx, H * fy, 18 * k * tw, tw, warm=i % 2 == 1)
        if tt > DUR - 0.40:                                                                    # la bande numérique se défait en pavés
            u = (tt - (DUR - 0.40)) / 0.40; b = int(1 + 60 * u ** 2 * k)
            small = cv2.resize(out, (max(W // b, 1), max(H // b, 1)), interpolation=cv2.INTER_AREA)
            out = (cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST) * (1 - u)).astype(np.uint8)
        return out

    m = S.Mix(DUR)
    for i, bt in enumerate(bounces):
        if bt < TC - 0.05: m.add(bt, S.reverb(S.fm_note([392.0, 440.0, 493.88, 523.25][i % 4], 0.6, 0.22, ratio=3.5, index=1.4, bell=True), 0.9, 0.3), -3)
    m.add(0.0, S.pad([196.0, 246.94, 293.66], TC, 0.12, attack=0.8, release=0.4, bright=1800), -6)
    m.add(TC - 0.30, S.whoosh(0.32, 600, 9000, 0.3, seed=4), -10)
    m.add(TC, S.boom(0.55), -3)
    for i, f in enumerate((130.81, 196.0, 246.94, 293.66, 329.63)): m.add(TC + i * 0.012, S.fm_note(f, 1.8, 0.22), -1)
    m.add(TC, S.fm_note(65.41, 1.8, 0.32, ratio=1, index=0.6), -1)
    m.add(TC, S.sparkle(9, seed=3, amp=0.11, base=1567.98), -2)
    m.add(TC + 0.35, S.ting(1567.98, 0.18), -5); m.add(TC + 0.43, S.ting(2093.0, 0.16), -5)
    m.add(DUR - 0.45, S.whoosh(0.40, 6000, 300, 0.25, seed=8), -12)
    au = m.render(0.85); i0 = int((DUR - 0.3) * S.SR); au[i0:] *= np.linspace(1, 0, len(au) - i0)
    return DUR, frame, au

if __name__ == "__main__":
    out = sys.argv[1]; W, H, FPS = 1440, 1080, 50
    D, frame, au = build(W, H); raw = os.path.splitext(out)[0] + "_raw.wav"
    with wave.open(raw, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.SR); w.writeframes((np.stack([au, au], 1) * 32767).astype(np.int16).tobytes())
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i {raw} -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart {out}", shell=True, stdin=subprocess.PIPE)
    for i in range(int(D * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("ok", out)
