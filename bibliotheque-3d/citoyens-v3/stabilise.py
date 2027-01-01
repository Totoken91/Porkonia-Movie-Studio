"""Enlève le grain flou qui clignote : chaque image est moyennée avec ses voisines, recalées sur elle par le mouvement mesuré. COUPES=57,78,106 python stabilise.py images sortie [n° de départ] [un sur N]     COUPES : numéro de la première image de chaque plan après le premier
Une voisine ne compte que là où, une fois recalée, elle montre la même chose : les gestes ne bavent pas."""
import sys, os, glob, cv2, numpy as np
D, O = sys.argv[1:3]; K0, KN = (int(x) for x in (sys.argv[3:5] or (0, 1))); R = 6; os.makedirs(O, exist_ok=True); cv2.setNumThreads(1)
Q = sorted(glob.glob(D + '/[0-9]*.png')); I = [cv2.imread(q) for q in Q]; G = [cv2.cvtColor(cv2.GaussianBlur(i, (0, 0), 1), cv2.COLOR_BGR2GRAY) for i in I]
coupe = [0] + [int(x) for x in os.environ.get('COUPES', '').split(',') if x] + [len(I)]
f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = G[0].shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
for i in range(K0, len(I), KN):
    a = max(c for c in coupe if c <= i); b = min(c for c in coupe if c > i); c = I[i].astype(np.float32); cf = cv2.GaussianBlur(c, (0, 0), 1.6); vif = np.max([cv2.GaussianBlur(cv2.absdiff(I[i], I[k]).max(2).astype(np.float32), (0, 0), 4) for k in (max(a, i - 1), min(b - 1, i + 1))], 0); garde = np.exp(-(vif / 20) ** 4)      # ce qui file vite reste tel quel
    S, P = c.copy(), np.ones((h, w, 1), np.float32)
    for j in range(max(a, i - R), min(b, i + R + 1)):
        if j == i: continue
        v = cv2.GaussianBlur(f.calc(G[i], G[j], None), (0, 0), 7); n = cv2.remap(I[j], X + v[..., 0], Y + v[..., 1], cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 0, 255)).astype(np.float32)
        e = np.abs(cv2.GaussianBlur(n, (0, 0), 1.6) - cf).max(2) / (8 + .10 * cf.max(2)); p = (np.exp(-e * e) * garde)[..., None]; S += n * p; P += p
    cv2.imwrite(f'{O}/{i:04d}.png', np.clip(S / P + .5, 0, 255).astype(np.uint8))
