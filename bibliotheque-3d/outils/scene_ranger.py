"""Range une scène pour la page : scn/<nom>/{scene.json, lumiere.npz, vue.json} -> page-unique/scenes/<nom>.json.   python scene_ranger.py <nom>"""
import base64, json, sys, zlib, numpy as np
W = '/tmp/loupe/scn/'; nom = sys.argv[1]; D = W + nom + '/'; S = json.load(open(D + 'scene.json')); V = json.load(open(D + 'vue.json')); Z = np.load(D + 'lumiere.npz'); b = lambda a: base64.b64encode(zlib.compress(a.tobytes(), 9)).decode()
L = Z['L'].astype(np.float32); nz, ny, nx = L.shape[:3]; 
if V.pop('doux', 0):      # une sonde collée sous une ampoule ne doit pas éclairer tout son carré : pas plus de deux fois ses voisines
    a = np.pad(L, [(0, 0), (1, 1), (1, 1), (0, 0), (0, 0)], 'edge'); v = (a[:, :-2, 1:-1] + a[:, 2:, 1:-1] + a[:, 1:-1, :-2] + a[:, 1:-1, 2:]) / 4; lu = lambda q: q.max((-1, -2), keepdims=True); L = L * np.minimum(1, (1.6 * lu(v) + .02) / np.maximum(lu(L), 1e-6))
for d in range(3):      # un léger flou entre voisines : le grain du calcul ne se voit plus
    a = np.pad(L, [(1, 1) if i == d else (0, 0) for i in range(5)], 'edge'); r_ = 'boucle' in V and d > 0; w_ = [slice(None)] * 5; r_ and [a.__setitem__(tuple(slice(i, i + 1) if j == d else slice(None) for j in range(5)), L[tuple(slice(k_, k_ + 1) if j == d else slice(None) for j in range(5))]) for i, k_ in ((0, L.shape[d] - 2), (a.shape[d] - 1, 1))]; k = [slice(None)] * 5; u = lambda i: a[tuple(slice(i, a.shape[d] - 2 + i) if j == d else slice(None) for j in range(5))]; L = .25 * u(0) + .5 * u(1) + .25 * u(2)
mx = float(np.percentile(L, V.pop('plafond', 99.9))); q = np.round(np.sqrt(np.clip(L / mx, 0, 1)) * 255).astype(np.uint8); q = np.moveaxis(q, 3, 0)      # [direction, z, y, x, rgb]

def rgbe(p): m = np.maximum(p.max(-1), 1e-9); e = np.ceil(np.log2(m * 1.0001)); r = np.concatenate([np.clip(p / (2. ** e)[..., None] * 256, 0, 255), np.clip(e + 128, 0, 255)[..., None]], -1).astype(np.uint8)[::-1]; return np.roll(r, -r.shape[1] // 4, 1).copy()      # Blender regarde +y au centre de l'image, three.js +x
p = np.nan_to_num(Z['pano'][0].astype(np.float32)); mo = float((p @ [.3, .59, .11] * np.sin((np.arange(p.shape[0]) + .5) / p.shape[0] * np.pi)[:, None]).mean() / (2 / np.pi)); p = np.minimum(p, V.pop('eclat', 60)); r = rgbe(p)
J = dict(**V, pieces=S['pieces'], inst=S['inst'], sondes=dict(n=[nx, ny, nz], boite=[float(x) for x in Z['boite']], max=mx, lum=b(q)), pano=dict(n=[p.shape[1], p.shape[0]], moyenne=mo, rgbe=b(r)))
if V.get('lueur'): J['feux'] = [[round(v, 2) for v in f] for f in S.get('feux', [])]
if 'ciel' in Z: q = np.nan_to_num(Z['ciel'].astype(np.float32)); J['ciel'] = dict(n=[q.shape[1], q.shape[0]], rgbe=b(rgbe(q)))
if 'marche' in Z: J['marche'] = dict(n=Z['mdim'].tolist(), boite=Z['mbox'].tolist(), bits=b(Z['marche']))
if 'vol' in Z: J['plein'] = dict(n=Z['vdim'].tolist(), boite=Z['vbox'].tolist(), bits=b(Z['vol']))
import os; os.makedirs('/tmp/loupe/page-unique/scenes', exist_ok=True); f = f'/tmp/loupe/page-unique/scenes/{nom}.json'; json.dump(J, open(f, 'w')); print(nom, 'max', round(mx, 2), 'reflets', round(mo, 3), round(os.path.getsize(f) / 1e6, 2), 'Mo')
