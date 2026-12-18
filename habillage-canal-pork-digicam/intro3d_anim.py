"""L'animation de l'intro 3D « Canal Pork 2004 » : une ligne par image (50 i/s) dans params_2004.txt, lue par
moteur-3d/p3d/intro2004.c. Colonnes : t, caméra (x y z), cible (x y z), focale, angle du plateau, phase des pattes, trot (0-1),
lumière principale, position et intensité du trait de lumière qui balaie, hauteur des 9 lettres (C a n a l P o r k ;
< -1,9 : pas encore sorties), studio (0-1), néon de l'anneau, position et force de l'impulsion qui fait le tour du néon.
Les temps forts sont ceux du jingle (y2k_intro.py) : dans le noir jusqu'à l'accord (1,85 s), les lettres par paires
(2,10 → 2,90), le logo verrouillé (2,95), le clin d'œil (4,25), le flash (5,15).
    camera(t) -> (position, cible, focale) : aussi utilisé par y2k_intro.py pour placer les éclats sur l'image."""
import numpy as np

FPS, DUR = 50, 5.6
KEY_ON, PAIRS, HIT, WINK, FLASH = 1.85, [2.10, 2.30, 2.50, 2.70, 2.90], 2.95, 4.25, 5.15
WS, GAP, YAW, CH, PS = 1.18, 1.70, 0.16, 0.28, 0.95                     # mêmes valeurs que intro2004.c (lettres, podium, cochon)
CR, RZ, RR, RT = 1.40, 7.0, 4.25, 0.21                                 # rayon du podium ; l'anneau : distance, rayon, épaisseur
X_FIN = -0.37                                                         # le logo est plus long à gauche (Canal) : on recentre
R_FIN, H_FIN, TY_FIN = 11.7, 0.40, 0.72                               # cadre final : caméra basse, l'horizon passe au pied des lettres

def _cl(x): return min(max(x, 0.0), 1.0)
def smoother(x): x = _cl(x); return x * x * x * (x * (x * 6 - 15) + 10)
def eout(x, p=3): return 1 - (1 - _cl(x)) ** p
def back(x, s=1.7): x = _cl(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, u): return a + (b - a) * u

def camera(t):
    """caméra en coordonnées cylindriques autour du cochon : angle (0 = de face), distance, hauteur ; cible ; focale."""
    if t < KEY_ON:                                                    # dans le noir : tout près, on tourne lentement autour du cochon
        u = _cl((t - 0.40) / (KEY_ON - 0.40))
        th, r, h, ty, tx, f = lerp(0.62, 0.24, u), lerp(3.0, 2.55, u), lerp(0.62, 0.48, u), 1.0, 0.0, lerp(1.85, 2.0, u)
    elif t < HIT:                                                     # l'accord : on recule et on monte, les lettres sortent
        u = eout((t - KEY_ON) / (HIT - KEY_ON), 3); us = smoother((t - KEY_ON) / (HIT - KEY_ON))
        th, r, h = lerp(0.24, 0.0, us), lerp(2.55, R_FIN, u), lerp(0.48, H_FIN, us)
        ty, tx, f = lerp(1.0, TY_FIN, us), lerp(0.0, X_FIN, us), lerp(2.0, 2.3, us)
    else:                                                             # le logo : lente avancée
        u = smoother((t - HIT) / (DUR - HIT)) * 0.7 + 0.3 * (t - HIT) / (DUR - HIT)
        th, r, h, ty, tx, f = lerp(0.0, -0.03, u), lerp(R_FIN, R_FIN - 0.6, u), H_FIN, TY_FIN, X_FIN, 2.3
    cam = np.array([tx + r * np.sin(th), h, -r * np.cos(th)]); tgt = np.array([tx, ty, 0.0])
    return cam, tgt, f

def turntable():
    """angle du plateau à chaque image : tourne vite dans le noir, ralentit après l'accord, s'arrête FACE à la caméra pour le
    clin d'œil (pi modulo 2 pi), repart doucement. Trot : 1 quand il tourne, 0 à l'arrêt."""
    t = np.arange(int(round(DUR * FPS))) / FPS
    w = np.where(t < KEY_ON, 5.0, 0.9 + 4.1 * np.exp(-(t - KEY_ON) / 0.30))
    stop0, stop1 = 3.55, 4.05
    w = np.where((t >= stop0) & (t < stop1), w * (1 - (t - stop0) / (stop1 - stop0)) ** 2, w)
    w = np.where((t >= stop1) & (t < 4.70), 0.0, w)
    w = np.where(t >= 4.70, 0.8 * np.minimum((t - 4.70) / 0.4, 1), w)
    ang = np.cumsum(w) / FPS
    i = int(round(stop1 * FPS)); ang += (np.pi + 0.55 - ang[i]) % (2 * np.pi)         # de trois quarts, vers la caméra, pendant l'arrêt
    return ang, np.clip(w / 0.9, 0, 1)

ORDER = [4, 3, 2, 1, 0, 0, 1, 2, 3]                                   # C a n a l | P o r k : la paire de chaque lettre (l+P d'abord)
def letters(t):
    ys = []
    for i in range(9):
        land = PAIRS[ORDER[i]]; u = (t - (land - 0.24)) / 0.30
        ys.append(-2.0 if u <= 0 else -1.45 * WS * (1 - back(u)))
    return ys

def lights(t):
    """lumière principale, studio, néon (qui s'allume en grésillant), trait qui balaie, impulsion du néon."""
    if t < KEY_ON - 0.02: key, env = 0.04, 0.07
    else:
        s = t - (KEY_ON - 0.02); key = 1.0 + 0.35 * np.exp(-s / 0.12); env = 1.0 + 0.40 * np.exp(-s / 0.15)
    neon = 0.0
    if t >= KEY_ON:
        s = t - KEY_ON; flick = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1]          # un néon qui s'allume : il grésille, puis tient
        neon = 1.0 if s > 0.22 else 0.15 + 0.85 * flick[min(int(s / 0.02), 10)]
    if 0.40 < t < KEY_ON:                                             # dans le noir : un trait de lumière fait l'aller-retour, le chrome brille
        u = (t - 0.40) / (KEY_ON - 0.40); sweep, swi = -1.3 * np.cos(2 * np.pi * u), 0.6 * np.sin(np.pi * u) ** 0.4
    elif HIT < t < HIT + 0.95:                                        # le logo se verrouille : le reflet passe sur les lettres
        u = (t - HIT) / 0.95; sweep, swi = lerp(-1.6, 1.6, smoother(u)), np.sin(np.pi * u)
    else: sweep, swi = 0.0, 0.0
    chase, pulse = 0.0, 0.0
    if HIT - 0.05 < t < HIT + 0.85:                                   # une impulsion fait le tour du néon
        u = (t - (HIT - 0.05)) / 0.9; chase = 2 * np.pi * smoother(u); pulse = 4.0 * np.sin(np.pi * u) ** 0.7
    return key, env, neon, sweep, swi, chase, pulse

def write(path="params_2004.txt"):
    ang, amp = turntable(); n = len(ang)
    with open(path, "w") as f:
        for k in range(n):
            t = k / FPS; cam, tgt, foc = camera(t)
            key, env, neon, sweep, swi, chase, pulse = lights(t)
            vals = [t, *cam, *tgt, foc, ang[k], t * 7.0, amp[k], key, sweep, swi, *letters(t), env, neon, chase, pulse]
            f.write(" ".join(f"{v:.5f}" for v in vals) + "\n")
    return n

def project(P, t, W, H):
    """position à l'écran (x, y en pixels, distance) du point 3D P vu par la caméra à l'instant t (même modèle que p3d)."""
    cam, tgt, foc = camera(t)
    fw = tgt - cam; fw /= np.linalg.norm(fw); rt = np.cross([0, 1, 0], fw); rt /= np.linalg.norm(rt); up = np.cross(fw, rt)
    d = np.asarray(P, float) - cam; z = d @ fw
    return (1 + (d @ rt) / z * foc * H / W) / 2 * W, (1 - (d @ up) / z * foc) / 2 * H, z

if __name__ == "__main__":
    import sys; print(write(sys.argv[1] if len(sys.argv) > 1 else "params_2004.txt"), "images")
