"""Enlève le grain flou qui clignote d'une image à l'autre : chaque image est moyennée avec ses voisines, recalées sur le mouvement
(flux optique), sauf là où elles ne se ressemblent pas. Méthode reprise du trailer du Pombardeur 3000 (temps.py).
usage : lisser.py <dossier d'images> <dossier lissé> [voisines de chaque côté = 2]      (pip install opencv-python-headless)"""
import glob, os, shutil, sys
import cv2, numpy as np
D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(0)
gris = lambda y: (cv2.cvtColor(np.clip(y, 0, 1), cv2.COLOR_BGR2GRAY) * 255).astype(np.uint8)
def flou(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def recaler(b, f, mode=cv2.INTER_CUBIC): h, w = f.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); return cv2.remap(b, xx + f[..., 0], yy + f[..., 1], mode, borderMode=cv2.BORDER_REPLICATE)
def lisse(L, i, sig=.045):
    c = L[i]; gc = gris(c); s = c.copy(); W = np.ones(c.shape[:2] + (1,), np.float32); fc = flou(c, 2.)
    for j, b in enumerate(L):
        if j == i: continue
        gb = gris(b); f = D.calc(gc, gb, None); q = recaler(b, f); retour = recaler(D.calc(gb, gc, None), f, cv2.INTER_LINEAR)
        k = np.exp(-(np.abs(flou(q, 2.) - fc).max(2) / sig) ** 2) * np.exp(-((f + retour) ** 2).sum(2) / 2.25); k = flou(k.astype(np.float32), 1.)[..., None]; s += q * k; W += k
    return s / W
def scintille(L):
    """Ce qui clignote dans l'image du milieu, en niveaux sur 255."""
    a, b, c = L; g = gris(b); r = b - .5 * (recaler(a, D.calc(g, gris(a), None)) + recaler(c, D.calc(g, gris(c), None))); return float(np.abs(flou(r, 2.)).mean() * 255)
if __name__ == '__main__':
    src, dst = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 2; os.makedirs(dst, exist_ok=True); P = sorted(glob.glob(src + '/[0-9]*.jpg'))
    if os.path.exists(src + '/fond.png'): shutil.copy(src + '/fond.png', dst)
    lire = lambda p: cv2.imread(p).astype(np.float32) / 255; I = {}; av, ap, S = [], [], []
    for i, p in enumerate(P):
        v = range(max(0, i - n), min(len(P), i + n + 1)); I = {k: I[k] if k in I else lire(P[k]) for k in range(max(0, i - n - 1), v[-1] + 1)}; r = lisse([I[k] for k in v], i - v[0]); cv2.imwrite(f'{dst}/{os.path.basename(p)}', (np.clip(r, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
        S = (S + [r])[-3:]
        if len(S) == 3 and i % 6 == 0: av.append(scintille([I[i - 2], I[i - 1], I[i]])); ap.append(scintille(S))
    print('scintillement moyen %.2f -> %.2f' % (np.mean(av), np.mean(ap)))
