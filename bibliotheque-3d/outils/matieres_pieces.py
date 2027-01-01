"""Pose la moquette et les auréoles de la photo sur les pièces déjà cuites : python matieres_pieces.py photo.png dossier (un sous-dossier par pièce, fait par matieres_glb.mjs sortir)"""
import sys, json, numpy as np, cv2; from matieres_photo import *
D = sys.argv[2]; lis = lambda p, n: cv2.imread(f'{D}/{p}/{n}.png')[..., ::-1].astype(np.float32) / 255; lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def ecris(p, n, a): cv2.imwrite(f'{D}/{p}/{n}-neuf.png', np.round(np.clip(a, 0, 1)[..., ::-1] * 255).astype(np.uint8))
def sommets(p, i): return np.fromfile(f'{D}/{p}/p{i}.bin', np.float32).reshape(-1, 5)
def affine(q): A = np.c_[q[:, 0], q[:, 2], np.ones(len(q))]; X, r = np.linalg.lstsq(A, q[:, 3:5], rcond=None)[:2]; return X.T, float(np.abs(A @ X - q[:, 3:5]).max())      # (x, z) -> uv
def champ(a, xy, pas):      # lit une image qui se raccorde
    return cv2.remap(np.pad(a, ((2, 2), (2, 2), (0, 0)), 'wrap') if a.ndim == 3 else np.pad(a, 2, 'wrap'), ((xy[0] / pas % 1) * a.shape[1] + 1.5).astype(np.float32), ((xy[1] / pas % 1) * a.shape[0] + 1.5).astype(np.float32), cv2.INTER_CUBIC)
def panneau(M, q, n):      # les points de texture couverts, et où ils tombent sur la pièce
    u0, v0 = q[:, 3:5].min(0) * n; u1, v1 = q[:, 3:5].max(0) * n; s = np.s_[max(0, int(v0) - 2):min(n, int(v1) + 3), max(0, int(u0) - 2):min(n, int(u1) + 3)]; V, U = np.mgrid[s]; i = np.linalg.inv(M[:, :2]); t = np.stack([(U + .5) / n - M[0, 2], (V + .5) / n - M[1, 2]]); return s, np.tensordot(i, t, 1)
fib = cv2.imread(S + 'moquette-fibre.webp')[..., ::-1].astype(np.float32) / 255; U2 = coudre(n_usure, m_usure, 256, 104, 44, 1500); U2 /= U2.mean((0, 1)); U2 = 1 + (U2 - 1) * .8
for p, eau in (('moquette', 0), ('moquette-humide', .6), ('moquette-trempee', 1)):
    q = max((sommets(p, i) for i in range(2)), key=len); M, e = affine(q); print(p, 'écart', e)
    def au(xy): bd = np.clip(np.hypot(*xy) / .98, 0, 1.2) ** 4; g = champ(cv2.GaussianBlur(np.tile(U2, (3, 3, 1)), (0, 0), 1.6)[256:512, 256:512, 1], xy, 2.); return eau * np.clip((1.03 + .03 * eau - g - bd * .22) / .17, 0, 1) * np.clip((1 - np.abs(xy).max(0)) / .06, 0, 1)
    c = lis(p, 'c'); s, xy = panneau(M, q, c.shape[0]); f = champ(fib, xy, 1.)[..., 2:] + .5 * champ(fib, np.stack([xy[1], -xy[0]]), 1 / 3)[..., 2:] - .25; w = au(xy)[..., None]; k = champ(U2, xy, 2.) * MOQUETTE * (1 + (f - .5) * 1.9) * (1 - .46 * w); c[s] = srgb(k); ecris(p, 'c', c)
    a = lis(p, 'n'); s, xy = panneau(M, q, a.shape[0]); g = (champ(fib, xy, 1.)[..., :2] - .5) * 1.8; g = np.stack([g[..., 0], -g[..., 1]], -1); J = M[:, :2] / np.linalg.norm(M[:, :2], axis=1)[:, None]; t = g @ J.T; z = np.dstack([t[..., 0], -t[..., 1], np.ones(t.shape[:2])]); z /= np.linalg.norm(z, axis=-1, keepdims=True); a[s] = z * .5 + .5; ecris(p, 'n', a)
    a = lis(p, 'r'); s, xy = panneau(M, q, a.shape[0]); a[s][..., 1] = 1 - .14 * au(xy); ecris(p, 'r', a)
p = 'faux-plafond-taches'; N_ = json.load(open(f'{D}/{p}/p.json')); q = sommets(p, next(i for i, x in enumerate(N_) if x.endswith('pierre_1'))); c = lis(p, 'c'); n = c.shape[0]; L = lin(c); ti = np.floor((q[:, 0] + 2) / (4 / 3)).astype(int); tj = np.floor((2 - q[:, 2]) / (2 / 3)).astype(int); K = {}
for i in range(3):
    for j in range(6): g = q[(ti == i) & (tj == j)]; K[i, j] = (*affine(g), g)
print(p, 'écart', max(v[1] for v in K.values())); r3 = np.random.default_rng(5); Z = semer(2048, 512, [(1.25, 1.35, 5), (2.55, 1.9, 4), (2.0, 2.75, 3), (3.1, 2.9, 2), (.7, 2.5, 2)], r3); propre = {}
for (i, j), (M, e, g) in K.items():
    s, xy = panneau(M, g, n)
    if 0 < j < 5:
        o = ((i + j) % 3, 0 if (((i + j) % 3) + 0) % 3 else 5); o = (1 + (i + j) % 2, 0); Mo = K[o][0]; x = xy[0] + (o[0] - i) * 4 / 3; z = xy[1] - (o[1] - j) * 2 / 3; u = Mo @ np.stack([x, z, 0 * x + 1]).reshape(3, -1); b = cv2.remap(L.astype(np.float32) if (i, j) not in propre else L, (u[0].reshape(x.shape) * n - .5).astype(np.float32), (u[1].reshape(x.shape) * n - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    else: b = L[s]
    c[s] = srgb(np.maximum(b, 0) * champ(Z, xy + 2, 4.) ** 1.5)
ecris(p, 'c', c)
