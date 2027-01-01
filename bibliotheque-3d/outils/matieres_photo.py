"""Moquette et auréoles du Guichet Zéro tirées de la photo de la Porkopédia : python matieres_photo.py photo.png
Redresse le sol et le plafond (caméra de guichet-zero/cam.py), retire l'éclairage, puis étend la matière par morceaux cousus.
Écrit dans matieres-photo/ : moquette-usure (8 m, se raccorde), moquette-fibre (1 m, se raccorde, autour du gris moyen),
aureoles (8 m, se raccorde, à multiplier : blanc = plafond propre)."""
import os, sys; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI + '/guichet-zero')
import numpy as np, cv2; from cam import F, R, C, H
I = cv2.imread(sys.argv[1]).astype(np.float32) / 255; I = np.where(I <= .04045, I / 12.92, ((I + .055) / 1.055) ** 2.4)[..., ::-1].astype(np.float32); S = ICI + '/../matieres-photo/'
MOQUETTE = np.array([.150, .088, .030])      # couleur moyenne, celle de la scène
def proj(P): q = (P - C) @ R.T; return F * q[..., 0] / q[..., 2] + 724, F * q[..., 1] / q[..., 2] + 543
def redresse(x0, x1, y0, y1, z, ppm): X, Y = np.meshgrid(np.arange(x0, x1, 1 / ppm), np.arange(y1, y0, -1 / ppm)); u, v = proj(np.stack([X, Y, 0 * X + z], -1)); return np.maximum(cv2.remap(I, u.astype(np.float32), v.astype(np.float32), cv2.INTER_CUBIC), 1e-4)
def flou(a, m, s): k = lambda x: cv2.GaussianBlur(x, (0, 0), s); w = k(m.astype(np.float32)); return k(a * m[..., None].astype(np.float32)) / np.maximum(w, 1e-4)[..., None]
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def ecrit(n, a): cv2.imwrite(S + n, np.round(np.clip(a, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 94])
rg = np.random.default_rng(4)

def coudre(src, m, N, p, r, essais=500, tol=1.12):
    """Une image N x N qui se raccorde, faite de morceaux de src (p de côté, r de recouvrement) cousus là où ils se ressemblent."""
    T = [(np.rot90(s, k).copy(), np.rot90(q, k).copy()) for s, q in ((src, m), (src[:, ::-1], m[:, ::-1])) for k in range(4)]; L = []
    for s, q in T: i = cv2.integral(q.astype(np.uint8)); ok = i[p:, p:] - i[:-p, p:] - i[p:, :-p] + i[:-p, :-p] == p * p; L.append(np.argwhere(ok))
    O = np.zeros((N, N, 3), np.float32); W = np.zeros((N, N), np.float32); pas = p - r; n = int(np.ceil(N / pas)); G = [round(i * N / n) for i in range(n)]; usage = np.zeros(src.shape[:2], np.float32)
    bord = np.minimum(np.minimum(*np.meshgrid(np.arange(p), np.arange(p))), (p - 1 - np.maximum(*np.meshgrid(np.arange(p), np.arange(p)))))
    for y in G:
        for x in G:
            jy, jx = np.ix_((np.arange(p) + y) % N, (np.arange(p) + x) % N); A = O[jy, jx]; w = W[jy, jx] > 0; best = []
            for _ in range(essais):
                k = rg.integers(8); 
                if not len(L[k]): continue
                a, b = L[k][rg.integers(len(L[k]))]; B = T[k][0][a:a + p, b:b + p]; e = float((((B - A) ** 2).sum(-1)[::3, ::3] * w[::3, ::3]).sum() / max(1, w[::3, ::3].sum())); best.append((e, k, a, b))
            best.sort(); c = [q for q in best if q[0] <= best[0][0] * tol + 1e-9]; _, k, a, b = c[rg.integers(len(c))] if w.any() else best[rg.integers(len(best))]; B = T[k][0][a:a + p, b:b + p]
            # couture : chaque point garde l'image dont il est le plus au cœur, décalé par leur ressemblance, puis fondu court
            e = cv2.GaussianBlur(((B - A) ** 2).sum(-1), (0, 0), 3); e /= e.mean() + 1e-9; neuf = np.where(w, bord - r / 2 + (rg.random() - .5) * 2, 9e3) - 0 * e; f = np.clip(neuf / (r * .22) * .5 + .5, 0, 1); f = (f * f * (3 - 2 * f)).astype(np.float32); O[jy, jx] = A * (1 - f[..., None]) + B * f[..., None]; W[jy, jx] = 1
    return O

# --- la moquette, usure : taches, passages, poils couchés
P = 120; a = redresse(-8, -1, 2.4, 9, 0, P); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.array([(330, 40), (488, 260), (512, 322), (742, 322), (765, 410), (818, 630), (812, 655), (640, 738), (530, 645), (410, 530), (245, 375), (225, 320), (150, 215), (75, 110), (110, 60)])], 1); m = cv2.erode(m, np.ones((9, 9), np.uint8)) > 0
n = a / flou(a, m, P * .85); n = flou(n, m, 1.7); n = 1 + (n - 1) * 1.3; n_usure, m_usure = n, m; PRINC = __name__ == '__main__'
if PRINC: U = coudre(n, m, 1024, 104, 44); U /= U.mean((0, 1)); ecrit('moquette-usure.webp', srgb(U * MOQUETTE))
# --- la moquette, fibre : ce qui est plus fin que 2 cm. Le grain est refait avec le spectre de la photo, pris dans son sens le plus net, prolongé vers le fin
P = 1024; a = redresse(-2.75, -2.05, 3.35, 4.05, 0, P); n = (a / flou(a, np.ones(a.shape[:2]), 14)).mean(-1); k = len(n); w = np.hanning(k); A = np.abs(np.fft.fft2((n - n.mean()) * w[:, None] * w)) ; f = np.hypot(*np.meshgrid(np.fft.fftfreq(k, 1 / P), np.fft.fftfreq(k, 1 / P)))
B = np.arange(8, 512, 8); sp = np.array([np.percentile(A[(f >= b) & (f < b + 8)], 85) for b in B]); j = B > 130; sp[j] = np.maximum(sp[j], sp[~j][-1] * (B[j] / 130.) ** -.55)      # au-delà, la photo est floue
N = 1024; g = np.hypot(*np.meshgrid(np.fft.fftfreq(N, 1 / P), np.fft.fftfreq(N, 1 / P))); sp = sp * np.clip((B - 10) / 170., .07, 1); h = np.fft.ifft2(np.fft.fft2(rg.normal(size=(N, N))) * np.interp(g, B + 4, sp, left=0, right=0)).real; h /= h.std(); h = np.tanh(h * .55 + .12) / .5; h -= h.mean()      # des touffes claires, des creux étroits
dx, dy = [(np.roll(h, -1, q) - np.roll(h, 1, q)) * .5 for q in (1, 0)]; e = dx.std() * 3.2
if PRINC: ecrit('moquette-fibre.webp', np.stack([.5 - dx / e * .5, .5 + dy / e * .5, .5 + h * .17], -1))      # rouge, vert : la pente ; bleu : le clair et le sombre
# --- les auréoles du plafond
P = 256; a = redresse(-2.50, -1.10, 3.40, 4.93, H, P); hh, ww = a.shape[:2]; Y, X = np.mgrid[:hh, :ww].astype(np.float32); px = lambda x, y: (int(x * P / 400), int(y * P / 400))
def extrait(poly, k=0):      # le rapport au plafond propre tout autour
    q = np.zeros((hh, ww), np.uint8); cv2.fillPoly(q, [np.array([px(*t) for t in poly])], 1); x0, y0, w, h = cv2.boundingRect(q); j = 14; x0, y0 = max(0, x0 - j), max(0, y0 - j); s = np.s_[y0:y0 + h + 2 * j, x0:x0 + w + 2 * j]; A, Q = a[s], q[s]; g = cv2.erode(1 - Q, np.ones((3, 3))) * (cv2.dilate(Q, np.ones((2 * j - 3,) * 2)) > 0) > 0
    u, v = np.meshgrid(np.linspace(-1, 1, A.shape[1]), np.linspace(-1, 1, A.shape[0])); B = np.stack([u * 0 + 1, u, v], -1); fond = np.stack([B @ np.linalg.lstsq(B[g], np.log(A[..., c][g]), rcond=None)[0] for c in range(3)], -1); r = np.log(A) - fond; r = cv2.GaussianBlur(r.astype(np.float32), (0, 0), .7); d = cv2.GaussianBlur(Q.astype(np.float32), (0, 0), 4); d = np.clip(d * 2 - .9, 0, 1); return np.minimum(r, 0) * d[..., None]
T = [extrait([(40, 340), (95, 300), (165, 288), (228, 292), (236, 360), (180, 385), (172, 480), (110, 486), (62, 420)]), extrait([(278, 300), (320, 284), (425, 284), (422, 345), (405, 415), (330, 415), (284, 360)]), extrait([(258, 460), (318, 460), (318, 530), (258, 530)]), extrait([(206, 372), (244, 372), (244, 412), (206, 412)]), extrait([(250, 150), (335, 90), (350, 30), (470, 30), (482, 120), (440, 205), (378, 255), (290, 215)])]
def semer(N, ppm, groupes, rg):
    L = np.zeros((N, N, 3), np.float32); k = ppm / P
    def pose(r, x, y, e, an, mi, force):
        h, w = r.shape[:2]; d = int(np.hypot(h, w) * e * k) + 6; M = cv2.getRotationMatrix2D((w / 2, h / 2), an, e * k); M[:, 2] += [d / 2 - w / 2, d / 2 - h / 2]; b = cv2.warpAffine(r[:, ::-1] if mi else r, M, (d, d), flags=cv2.INTER_CUBIC)
        gx, gy = [cv2.GaussianBlur(rg.normal(size=(d, d)).astype(np.float32), (0, 0), .05 * ppm) for _ in 'xy']; gy, gx = gy / gy.std() * .011 * ppm, gx / gx.std() * .011 * ppm; q = np.mgrid[:d, :d].astype(np.float32); b = cv2.remap(b, q[1] + gx, q[0] + gy, cv2.INTER_CUBIC)      # un peu déformée : jamais deux fois la même
        jy, jx = np.ix_((np.arange(d) + int(y * ppm)) % N, (np.arange(d) + int(x * ppm)) % N); L[jy, jx] = np.minimum(L[jy, jx], b * force)
    for x, y, n in groupes:
        for i in range(n): t = T[[0, 1, 0, 1, 2, 3, 4][rg.integers(7)]]; an, di = rg.random() * 6.28, (0 if i == 0 else .12 + rg.random() * .38); pose(t, x + np.cos(an) * di, y + np.sin(an) * di * .8, .7 + rg.random() * .9, rg.random() * 360, rg.random() < .5, .75 + rg.random() * .7)
    return np.exp(L)
if PRINC:
    r2 = np.random.default_rng(11); G = [(r2.random() * 8, r2.random() * 8, int(r2.integers(2, 7))) for _ in range(15)]; Z = semer(2048, 256, G, r2); ecrit('aureoles.webp', Z ** (1 / 2.2)); np.savez_compressed('/tmp/taches.npz', *T)
