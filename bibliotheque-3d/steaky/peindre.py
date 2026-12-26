"""La peinture de Steaky, entièrement calculée : chair, gras, langue, yeux, assiette, bois.   python peindre.py dossier [taille] [quoi,quoi]
Chaque matière sort en couleur (sRGB), relief (16 bits) et réglages (rouge : gras ou rouille, vert : rugosité, bleu : profondeur)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as flou, distance_transform_edt as edt, map_coordinates as lire, zoom
from scipy.spatial import cKDTree
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq
from forme import *
OUT = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; QUOI = sys.argv[3].split(',') if len(sys.argv) > 3 else ['chair', 'langue', 'grain', 'yeux', 'assiette', 'bois']; F = np.float32
lisse = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def bruit(graine, t0, t1, L, pente=1., etire=1., angle=0., n=None, m=None):
    """Bruit continu dont les détails vont de t0 à t1 (mètres) sur un carré de côté L ; étiré le long de angle. Moyenne 0, écart 1."""
    n = n or N; m = m or n; r = np.random.default_rng(graine); f = rfft2(r.standard_normal((n, m), F), workers=4); fy = fftfreq(n, L / n)[:, None].astype(F); fx = rfftfreq(m, L / n)[None].astype(F); c, s = np.cos(angle), np.sin(angle); k = np.hypot((fx * c + fy * s) * etire, -fx * s + fy * c)
    g = np.exp(-(k * t0) ** 2) * (1 - np.exp(-(k * t1) ** 2)) / np.maximum(k, 1e-3) ** pente; o = irfft2(f * g, (n, m), workers=4); return ((o - o.mean()) / o.std()).astype(F)
def cellules(graine, pas, X, Y, etire=1., angle=0., marge=.02):
    """Voronoï : distance au bord des cellules (en mètres), un hasard par cellule."""
    c, s = np.cos(angle), np.sin(angle); U, V = (X * c + Y * s) / etire, -X * s + Y * c; a, b, d, e = U.min() - marge, U.max() + marge, V.min() - marge, V.max() + marge; r = np.random.default_rng(graine); g = np.stack(np.meshgrid(np.arange(a, b, pas), np.arange(d, e, pas)), -1).reshape(-1, 2); g = g + r.uniform(-.46, .46, g.shape) * pas
    t = cKDTree(g.astype(F)); D, i = t.query(np.stack([U.ravel(), V.ravel()], 1), k=2, workers=4); return ((D[:, 1] - D[:, 0]) * .5).reshape(X.shape).astype(F), r.random(len(g)).astype(F)[i[:, 0]].reshape(X.shape)
def boutons(graine, pas, X, Y, etire=1., ray=.62, L=None):
    """De petits dômes ronds de tailles inégales ; avec L, le motif se répète."""
    U = X / etire; r = np.random.default_rng(graine); b = 0 if L else pas * 3; a, c, d, e = U.min() - b, U.max() + b, Y.min() - b, Y.max() + b
    if L: a = d = 0; c, e = L / etire, L; m, k = round(c / pas), round(e / pas); g = np.stack(np.meshgrid(np.arange(m) * c / m, np.arange(k) * e / k), -1).reshape(-1, 2)
    else: g = np.stack(np.meshgrid(np.arange(a, c, pas), np.arange(d, e, pas)), -1).reshape(-1, 2)
    g = g + r.uniform(-.40, .40, g.shape) * pas; h = r.random(len(g)); n = len(g)
    if L: g = np.concatenate([g + [i * c, j * e] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    D, i = cKDTree(g.astype(F)).query(np.stack([U.ravel(), Y.ravel()], 1), workers=4); q = h[i % n]; return np.sqrt(np.clip(1 - (D / (pas * ray * (.72 + .4 * q))) ** 2, 0, 1)).reshape(X.shape).astype(F), q.reshape(X.shape).astype(F)
def mel(a, b, t): return a + (np.asarray(b, F) - a) * t[..., None]
def fond(c): return np.broadcast_to(np.asarray(c, F), (N, N, 3)).copy()
def sauver(nom, c=None, h=None, r=None):
    os.makedirs(OUT, exist_ok=True)
    if c is not None: Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(f'{OUT}/{nom}_couleur.png', compress_level=2)
    if r is not None: Image.fromarray((np.clip(np.stack(r, -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{nom}_reglages.png', compress_level=2)
    if h is not None:      # en millimètres, de -2 à +2
        Image.fromarray(np.clip((h / 4 + .5) * 65535, 0, 65535).astype(np.uint16)).save(f'{OUT}/{nom}_relief.png', compress_level=2)
    print(nom, flush=True)
def arbre(D, r, p, a, w, long, S, prof=0, frein=1.):
    """Une veine de gras qui avance, s'amincit et bifurque. D : dessin, S : pixels par mètre."""
    p = np.array(p, float); n = int(long / .0012); a0 = a
    for i in range(n):
        q = p + .0012 * np.array([np.cos(a), np.sin(a)]); l = w * (1 - .75 * i / n) * r.uniform(.65, 1.3); d = max(1, l * S)
        D.line([(p[0] - X0) * S, (COTE - p[1]) * S, (q[0] - X0) * S, (COTE - q[1]) * S], fill=255, width=int(round(d))); R = d / 2; D.ellipse([(q[0] - X0) * S - R, (COTE - q[1]) * S - R, (q[0] - X0) * S + R, (COTE - q[1]) * S + R], fill=255)
        p = q; a += r.normal(0, .17) + .06 * (a0 - a)
        if prof < 4 and r.random() < .085 * frein: arbre(D, r, p, a + r.choice([-1, 1]) * r.uniform(.6, 1.35), l * r.uniform(.45, .8), long * r.uniform(.25, .6), S, prof + 1, frein)
def chair(nom='chair', g=0):
    S = N / COTE; x = X0 + (np.arange(N, dtype=F) + .5) / S; z = COTE - (np.arange(N, dtype=F) + .5) / S; X, Z = np.meshgrid(x, z)
    im = Image.new('L', (N, N)); ImageDraw.Draw(im).polygon([tuple(q) for q in np.stack([(boucle(CONTOUR)[:, 0] - X0) * S, (COTE - boucle(CONTOUR)[:, 1]) * S], 1)], fill=255); m = np.asarray(im) > 127; dist = ((edt(m) - edt(~m)) / S).astype(F)
    n1 = bruit(g + 1, .006, .05, COTE, 1.3); n2 = bruit(g + 2, .0015, .012, COTE, 1.2); n3 = bruit(g + 3, .0003, .003, COTE, 1.); n4 = bruit(g + 4, .006, .05, COTE, 1.3); wx, wz = X + .0048 * n1 + .00028 * n2, Z + .0048 * n4 + .00028 * np.roll(n2, 700, 1)
    # la bordure de gras : plus large à gauche et en bas, dentelée vers la chair
    lob, _ = cellules(g + 5, .030, X + .0040 * n1 + .0003 * n2, Z + .0040 * n4); large = .0052 + .0052 * lisse(.02, -.10, X) * lisse(.30, .20, Z) + .0036 * lisse(.05, .0, Z) + .0016 * n1 + .0070 * lisse(.0050, .0, lob) ** 1.5 * lisse(.026, .008, dist) + .00016 * n2 + .00004 * n3
    gras = lisse(.00035, -.00035, dist - large)
    # les muscles, séparés par des cloisons plus ou moins grasses
    M = np.array([(-.034, .250), (.036, .252), (.0, .196), (-.088, .150), (-.080, .085), (.088, .150), (.084, .086), (-.040, .046), (.040, .042), (.0, .12)], F); poids = np.array([.0, .0, .004, 0, 0, 0, 0, 0, 0, .012], F)
    d = np.stack([np.hypot(wx - a, (wz - b) * 1.1) - p for (a, b), p in zip(M, poids)], 0); o = np.argsort(d, 0)[:2]; q = np.take_along_axis(d, o, 0); cl = (q[1] - q[0]) * .5; qui = o[0]; del d, o, q
    pres = lisse(-.35, 1.0, bruit(g + 6, .008, .06, COTE, 1.) + 1.1 * lisse(.060, .012, dist) - .35); cloison = lisse(.00030, -.00030, cl - (.00115 * pres * (1 + .35 * n2) - .00040)); creux = np.exp(-(cl / .0016) ** 2)
    # les veines : d'abord les grandes, relevées sur le portrait, puis le persillé
    K = 2 if N <= 4096 else 1; A, B = Image.new('L', (N * K, N * K)), Image.new('L', (N * K, N * K)); DA, DB = ImageDraw.Draw(A), ImageDraw.Draw(B); r = np.random.default_rng(g + 11); SK = S * K
    if g == 0:
        for p, a, w, l in [((-.098, .197), -.62, .0052, .062), ((-.094, .190), -1.25, .0030, .046), ((-.080, .186), -.95, .0036, .050), ((.099, .195), 3.05, .0036, .040), ((.100, .188), -1.95, .0028, .042), ((-.022, .291), -1.15, .0028, .018), ((-.060, .262), -1.9, .0028, .022), ((-.074, .030), 1.35, .0030, .030), ((-.056, .022), 1.2, .0026, .022), ((.060, .025), 1.9, .0026, .024), ((.006, .289), -1.7, .0022, .014), ((.012, .238), -1.7, .0014, .020)]: arbre(DA, r, p, a, w, l, SK)
    if g == 0:      # le tendon clair qui borde chaque œil, à gauche
        for (a, b), k in zip(YEUX, (1., .8)):
            for q in np.linspace(108, 200, 150): R = (.00045 + .0019 * k * np.sin(np.pi * (q - 108) / 92) ** .7 * (1 + .25 * np.sin(q * .21))) * SK; q = np.radians(q); x_, y_ = a + .0312 * np.cos(q) - X0, COTE - b - .0300 * np.sin(q); DA.ellipse([x_ * SK - R, y_ * SK - R, x_ * SK + R, y_ * SK + R], fill=235)
    c = boucle(CONTOUR); c = c[r.permutation(len(c))[:30]]
    for p in c: v = np.array([.0, .14]) - p; p = p + v / np.linalg.norm(v) * .008; arbre(DA, r, p, np.arctan2(v[1], v[0]) + r.normal(0, .5), r.uniform(.0005, .0017), r.uniform(.008, .030), SK, 1)
    for _ in range(520): p = r.uniform((-.13, .01), (.13, .285)); arbre(DB, r, p, r.uniform(0, 6.28), r.uniform(.00018, .00062), r.uniform(.003, .017), SK, 1, 1.5)
    red = lambda I: np.asarray(I.resize((N, N), Image.BOX), F) / 255; vA, vB = red(A), red(B); del A, B
    bord = lisse(.16, .80, flou(vA, .00034 * S) + .10 * n3 + .07 * n2); fin = lisse(.22, .75, flou(vB, .00010 * S) + .16 * n3) * lisse(-1.2, .8, bruit(g + 7, .006, .04, COTE, 1.))
    # les faisceaux de fibres, chacun orienté par son muscle
    ang = np.array([.4, 2.6, .1, 1.9, 1.75, 1.2, 1.4, .5, 2.4, .1]); et = np.array([1.6, 1.5, 2.2, 3.6, 3.2, 2.6, 3.0, 2.2, 2.0, 2.4]); fb = np.zeros((N, N), F); al = np.zeros((N, N), F); fb2 = np.zeros((N, N), F); fil = np.zeros((N, N), F); fx, fz = X + .0006 * n2 + .00016 * n3, Z + .0006 * np.roll(n2, 900, 0) + .00016 * np.roll(n3, 500, 0)
    for k in range(len(M)):
        w = (qui == k) & (dist > .001)
        if not w.any(): continue
        a, b = cellules(g + 20 + k, .0017, fx[w][None], fz[w][None], et[k], ang[k]); fb[w], al[w] = a[0], b[0]; a, _ = cellules(g + 40 + k, .00052, fx[w][None], fz[w][None], et[k] * 1.3, ang[k]); fb2[w] = a[0]; fil[w] = bruit(g + 60 + k, .00012, .0012, COTE, .6, 9., -ang[k])[w]
    trame = lisse(.00020, .00002, fb) * lisse(-1.4, .6, n2 + .5 * n1)      # le fin réseau clair entre les faisceaux
    gr = np.maximum.reduce([gras, cloison * .95, bord]); fin = fin * (1 - gr)
    # couleur de la chair
    s = bruit(g + 8, .004, .045, COTE, 1.4); t = bruit(g + 9, .0012, .010, COTE, 1.2); C = fond((132, 28, 35)); C = mel(C, (78, 14, 24), lisse(-.2, 1.9, s) * .62); C = mel(C, (160, 48, 50), lisse(.2, 1.9, -s) * .65); C = mel(C, (92, 12, 22), lisse(.1, 2.0, t) * .40); C = mel(C, (168, 66, 64), lisse(.4, 2.2, -t) * .35); C = mel(C, (72, 16, 30), lisse(.6, 2.0, bruit(g + 12, .010, .08, COTE, 1.3) + .4 * t) * .45)
    C *= (1 + .30 * (al - .5) + .12 * fil + .05 * n3)[..., None]; C = mel(C, (190, 98, 88), trame * .34); C = mel(C, (92, 8, 16), lisse(.00028, .00050, fb2) * .22)
    yeux = np.max([np.exp(-((np.hypot(X - a, (Z - b) * .95) - .023) / .010) ** 2) for a, b in YEUX], 0) if g == 0 else 0 * X; bx, bz, ba, bb = BOUCHE; bouche = np.exp(-(np.maximum(np.hypot((X - bx) / ba, (Z - bz) / bb) - 1, 0) * bb / .012) ** 2) if g == 0 else 0 * X
    C = mel(C, (84, 10, 20), np.clip(yeux * .50 * (1 + .3 * t) + bouche * .38, 0, .8)); C = mel(C, (70, 6, 14), creux * (1 - cloison) * .45); C = mel(C, (120, 16, 26), np.exp(-((dist - large) / .0022) ** 2) * (1 - gras) * .45)
    eclats = lisse(1.1, 2.6, bruit(g + 13, .00022, .0016, COTE, 1.0) + .6 * n1) * (1 - gr); C = mel(C, (205, 140, 124), np.maximum(fin * .60, eclats * .42)); G = fond((236, 205, 188)); u = bruit(g + 10, .003, .03, COTE, 1.2); G = mel(G, (240, 186, 168), lisse(.0, 1.8, u) * .7); G = mel(G, (242, 220, 196), lisse(.2, 1.8, -u) * .8); G = mel(G, (214, 130, 118), np.exp(-(np.maximum(dist, 0) - large) ** 2 / .0011 ** 2) * .5); G = G * np.array((.96, .92, .89), F); G *= (1 + .022 * n3 + .018 * n2)[..., None]; G = mel(G, (214, 128, 116), (np.maximum(cloison, bord) * (1 - gras)) * (.46 + .24 * n2 + .16 * t).clip(0, .92)); G = mel(G, (196, 96, 92), lisse(.8, .1, flou(gr, .0011 * S)) * .55)
    C = mel(C, 0, gr * 0) * (1 - gr[..., None]) + G * gr[..., None]
    # relief (mm) : faisceaux bombés, fil de la chair, gras un peu en saillie, cloisons en creux
    H = .12 * np.sqrt(np.clip(fb / .0008, 0, 1)) + .05 * np.sqrt(np.clip(fb2 / .00026, 0, 1)) + .055 * fil + .020 * t + .012 * n2 + .02 * n3 - .18 * creux * (1 - cloison); HG = .34 + .10 * n2 + .035 * n3 + .12 * u; H = H * (1 - gr) + HG * gr; H += .10 * flou(fin, .0002 * S); rug = .30 + .07 * t + .05 * n2 - .06 * yeux; rug = rug * (1 - gr) + (.40 + .05 * n2) * gr
    sauver(nom, C, H, (gr + fin * .5, rug + .10, np.clip(yeux + bouche, 0, 1)))
    # la forme générale de la face, pour la sculpture (mm) : muscles bombés, cloisons creusées
    q = 512; pt = lambda a: zoom(flou(a, N / q * .6), q / N, order=1); np.savez_compressed(f'{OUT}/{nom}_forme.npz', dist=pt(dist), bombe=pt(2.6 * (1 - np.exp(-cl / .009)) + .22 * s), gras=pt(gras), large=pt(large))
def bordure():
    """Le gras du tour : 88 cm de long, qui se referme sur lui-même, 11 cm de large (la face en haut)."""
    n, m, L = N // 4, N * 2, .11; Y, X = np.mgrid[0:n, 0:m].astype(F) * (L / n); b = lambda g, a, c, p=1., e=1., t=0.: bruit(g, a, c, L, p, e, t, n, m); n1 = b(401, .008, .06, 1.3); n2 = b(402, .0012, .012, 1.1); n3 = b(403, .0002, .002, .8); st = b(404, .0005, .006, .8, 7.); fl = b(405, .002, .03, 1.2, 9.)
    C = np.broadcast_to(np.array((233, 203, 182), F), (n, m, 3)).copy(); C = mel(C, (240, 222, 198), lisse(.0, 1.8, n1) * .7); C = mel(C, (228, 164, 146), lisse(.1, 1.8, -n1 + .3 * n2) * .75); C = mel(C, (222, 178, 128), lisse(.5, 2., b(406, .01, .08, 1.3)) * .5); C = mel(C, (196, 96, 88), lisse(1.05, 1.7, fl + .25 * n2) * .60)
    im = Image.new('L', (m, n)); D = ImageDraw.Draw(im); R = np.random.default_rng(407); S = n / L
    def v(p, a, w, l, k=0):
        for i in range(int(l / .0008)):
            q = p + .0008 * np.array([np.cos(a), np.sin(a)]); D.line([*(p * S), *(q * S)], fill=230, width=max(1, int(w * S))); p = q; a += R.normal(0, .22); w *= .985
            if k < 3 and R.random() < .05: v(p, a + R.choice([-1, 1]) * R.uniform(.4, 1.), w * .7, l * .5, k + 1)
    for _ in range(70): v(R.uniform((0, 0), (.88, .11)), R.uniform(0, 6.28), R.uniform(.0002, .0006), R.uniform(.01, .04))
    va = flou(np.asarray(im, F) / 255, 1.6); C = mel(C, (176, 70, 72), va * .42); pli = np.exp(-(b(408, .003, .04, 1.2, 3., 1.2) / .07) ** 2) * lisse(-.4, 1., n1); C = mel(C, (206, 140, 122), pli * .5); C = C * np.array((.96, .92, .89), F); C *= (1 + .02 * n2 + .02 * n3 + .025 * st)[..., None]; sauver('bordure', C, .30 * n2 + .05 * n3 + .11 * st - .55 * pli + .12 * va, (np.ones_like(n1), .42 + .06 * n2 + .05 * n1, pli))
def langue():
    """u : de la gorge à la pointe (36 cm), v : le tour (26 cm), le milieu du dessus au centre."""
    L = .36; S = N / L; X = (np.arange(N, dtype=F) + .5) / S; X, Y = np.meshgrid(X, X); v = np.abs(Y / L - .5) * 2; u = X / L; n1 = bruit(101, .006, .06, L, 1.3); n2 = bruit(102, .0012, .010, L, 1.2); n3 = bruit(103, .0002, .002, L, .8); n4 = bruit(108, .010, .08, L, 1.2); haut = lisse(.50, .36, v + .025 * n1 + .010 * n2); r = np.random.default_rng(106)
    # papilles : un velours serré, plus haut au milieu, et des boutons rouges vers la pointe et les bords
    a, b = boutons(104, .00078, X + .00030 * n2 + .00006 * n3, Y + .00030 * np.roll(n2, 500, 0), 1.25); pap2, b2 = boutons(105, .00040, X + .00005 * n3, Y, 1.1); bout = lisse(.90, .80, u); a = 1 - (1 - a) * bout; pap = a * (.45 + .55 * b * bout)
    n = 1900; P = np.stack([r.beta(2.4, 1.25, n) * L * .8, L / 2 + np.sign(r.normal(size=n)) * np.abs(r.normal(.15, .10, n)).clip(0, .34) * L * .8], 1); t = cKDTree(P.astype(F)); D, i = t.query(np.stack([X.ravel(), Y.ravel()], 1), workers=4); D = D.reshape(N, N).astype(F); R = r.uniform(.00036, .00078, n).astype(F)[i].reshape(N, N); fong = np.sqrt(np.clip(1 - (D / R) ** 2, 0, 1)) * lisse(.62, .50, v); cerne = np.exp(-((D - R * 1.15) / .00016) ** 2) * lisse(.62, .50, v)
    sillon = np.exp(-((Y - L / 2 + .0022 * n1 + .0004 * n2) / .0018) ** 2) * lisse(.06, .2, u) * lisse(.72, .5, u) * lisse(-1.8, .6, n4); rides = bruit(107, .0009, .006, L, .9, 5., 1.45); fente_ = bruit(109, .0020, .014, L, 1., 2.6, .9); fiss = np.exp(-(fente_ / .06) ** 2) * lisse(.2, 1.4, n1) * haut
    # couleur : rose mat, enduit blanchâtre au milieu, bords et pointe plus rouges, dessous violacé et veiné
    pte = lisse(.52, .80, u); C = fond((190, 94, 102)); C = mel(C, (166, 66, 78), lisse(.1, 2., n1) * .45); C = mel(C, (202, 118, 118), lisse(.0, 2., -n1) * .5); C = mel(C, (184, 72, 82), np.clip(lisse(.20, .46, v) * .7 + pte * .45, 0, .8)); C = mel(C, (126, 42, 56), lisse(.24, .0, u) * .7)
    end = haut * lisse(.36, .06, v + .05 * n2) * lisse(.80, .42, u) * lisse(-1.1, 1.3, n4 + .5 * n2) ; C = mel(C, (216, 172, 162), end * (.10 + .44 * pap * lisse(-1.5, 1., n2)))
    C = mel(C, (134, 46, 58), haut * (1 - a) * .40); C = mel(C, (204, 128, 122), haut * pap * pap2 * .16); C = mel(C, (186, 44, 52), fong * .72); C = mel(C, (134, 40, 50), cerne * .3); C = mel(C, (128, 40, 52), np.clip(sillon + fiss * .7, 0, 1) * .5)
    des = lisse(.52, .62, v); im = Image.new('L', (N, N)); Dr = ImageDraw.Draw(im); C = mel(C, (166, 74, 88), des * .7)
    def veine(p, a, w, l, k=0):
        for j in range(int(l / .0012)):
            q = p + .0012 * np.array([np.cos(a), np.sin(a)]); Dr.line([*(p * S), *(q * S)], fill=230, width=max(1, int(w * S))); p = q; a += r.normal(0, .16); w *= .99
            if k < 3 and r.random() < .09: veine(p, a + r.choice([-1, 1]) * r.uniform(.3, .9), w * .6, l * .45, k + 1)
    for y0 in (.115, .165, .835, .885): veine(np.array([.02, y0 * L]), r.normal(0, .06), .0030, .24)
    for _ in range(90): y0 = r.uniform(.06, .30); veine(np.array([r.uniform(.0, .28), (y0 if r.random() < .5 else 1 - y0) * L]), r.normal(0, .8), .0007, .035, 1)
    ve = flou(np.asarray(im, F) / 255, .0005 * S); C = mel(C, (92, 44, 82), ve * lisse(.38, .60, v) * .62); C *= (1 + .035 * n2 + .04 * n3 + .10 * (b - .5) * haut)[..., None]
    C *= np.array((.93, .76, .84), F)
    # salive : un film qui s'amasse par plaques et dans le sillon, quelques gouttes et des bulles
    fl = bruit(110, .004, .030, L, 1.2); film = np.clip(.66 + .34 * lisse(-.8, 1., fl + .25 * n2) + .45 * sillon + .25 * lisse(.25, .55, v) + .15 * pte, 0, 1); n = 420; Q = np.stack([r.uniform(.06, .78, n) * L, L / 2 + r.normal(0, .13, n) * L], 1); Q[:200, 1] = L / 2 + r.normal(0, .010, 200) * L; D, i = cKDTree(Q.astype(F)).query(np.stack([X.ravel(), Y.ravel()], 1), workers=4); D = D.reshape(N, N).astype(F); R = np.r_[r.uniform(.00022, .0006, 200), r.uniform(.0003, .0012, n - 200)].astype(F)[i].reshape(N, N); gout = np.sqrt(np.clip(1 - (D / R) ** 2, 0, 1)); film = np.maximum(film, lisse(0, .2, gout))
    H = haut * (.17 * pap + .05 * pap2) * bout + .17 * fong + .06 * n2 + .012 * n3 + .10 * n1 + .05 * rides * (1 - .8 * haut) - .30 * sillon - .16 * fiss + .20 * ve * des; H = H * (1 - .8 * lisse(0, .3, gout)) + R * 1000 * .42 * gout; rug = .52 + .06 * n2 - .10 * lisse(.0, 1.4, fl) - .12 * des; sauver('langue', C, H, (film, rug, np.clip(sillon + fiss, 0, 1)))
def grain():
    """Deux petits motifs qui se répètent, pour la vue de très près : les papilles et la coupe des fibres (2 cm de côté). Rouge et vert : pente, bleu : couleur."""
    n = 1024; L = .02
    for nom, pas, et, fin in (('papilles', .00062, 1.2, .00027), ('fibres', .00095, 1.6, .00024)):
        X = (np.arange(n, dtype=F) + .5) / n * L; X, Y = np.meshgrid(X, X); w, w2 = (.00012 * bruit(k, .0006, .004, L, 1., n=n) for k in (1, 2)); H = 0; col = 0
        for p, k in ((pas, 1.), (fin, .45)): f, h = boutons(int(p * 1e6), p, X + w, Y + w2, et, .66, L); H = H + k * f * (.4 + .6 * h) * p; col = col + k * f * (.7 + .3 * h)
        H = H * .5 + .000008 * bruit(3, .00006, .0006, L, .8, n=n) ; g = L / n; dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * g); dy = (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * g); col = (col - col.mean()) / col.std() * .16 + .5; Image.fromarray((np.clip(np.stack([-dx * .5 + .5, -dy * .5 + .5, col], -1), 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/grain_{nom}.png'); print('grain', nom, 'pente', np.abs(dx).mean().round(2))
def yeux():
    n = 2048; global N; N0, N = N, n; y, x = np.mgrid[0:n, 0:n].astype(F); x, y = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1; r = np.hypot(x, y); th = np.arctan2(y, x)
    def polaire(g, nb, long, e=1.):      # bruit en fibres : fin autour, long vers le centre
        R = np.random.default_rng(g); k = R.standard_normal((nb, 40)).astype(F); k = flou(k, (.7, long), mode='wrap'); k /= k.std(); return lire(k, [(th / 6.28318 % 1) * nb + e * np.sin(r * 9 + R.uniform(0, 6)) , r * 38], order=1, mode='wrap')
    f = polaire(1, 260, 5.) * .5 + polaire(2, 520, 4.) * .35 + polaire(3, 110, 7., 2.) * .5; f = f / f.std(); c = r + .012 * polaire(4, 60, 9.); C = fond((40, 88, 142)); C = mel(C, (116, 168, 204), lisse(.1, 1.7, f) * .8); C = mel(C, (12, 36, 78), lisse(.0, 1.7, -f) * .85); C = mel(C, (150, 196, 224), lisse(.50, .36, c) * lisse(-1.4, 1.2, f) * .62); C = mel(C, (96, 118, 120), np.exp(-((c - .37) / .035) ** 2) * .55); C = mel(C, (10, 26, 62), lisse(.78, .99, c) * .92)
    cr = np.random.default_rng(5); P = np.stack([cr.uniform(0, 6.283, 46), cr.uniform(.42, .74, 46)], 1)
    for a, b in P: d = np.hypot(((th - a + np.pi) % 6.28318 - np.pi) * b / .030, (r - b) / .060); C = mel(C, (18, 48, 92), np.exp(-d ** 3) * .5)
    C = mel(C, (2, 2, 4), lisse(.345, .325, r + .004 * f)); H = (.25 * f - 1.1 * np.exp(-((c - .37) / .05) ** 2)) * lisse(.34, .40, r); sauver('iris', C, H)
    # le blanc de l'œil : vu de face, le centre au milieu ; les petits vaisseaux partent du bord
    im = Image.new('L', (n * 2, n * 2)); D = ImageDraw.Draw(im); R = np.random.default_rng(9)
    def vaisseau(p, a, w, l, k=0):
        for i in range(int(l)):
            q = p + 9 * np.array([np.cos(a), np.sin(a)]); D.line([*p, *q], fill=int(150 + 100 * (w > 3)), width=max(1, int(w))); p = q; a += R.normal(0, .28); w *= .992
            if k < 3 and R.random() < .045: vaisseau(p, a + R.choice([-1, 1]) * R.uniform(.4, .9), w * .7, l * .45, k + 1)
    for i in range(60): a = R.uniform(0, 6.283); q = np.array([np.cos(a), np.sin(a)]); vaisseau(n + q * n * R.uniform(.86, 1.), a + np.pi + R.normal(0, .35), R.uniform(2.5, 7.5), R.uniform(25, 85))
    v = flou(np.asarray(im.resize((n, n), Image.BOX), F) / 255, .8); n1 = bruit(12, .02, .3, 2., 1.2); B = fond((238, 232, 226)); B = mel(B, (232, 190, 180), lisse(.62, 1.05, r + .05 * n1) * .75); B = mel(B, (226, 220, 206), lisse(0, 1.8, n1) * .5); B = mel(B, (176, 28, 34), np.clip(v * 1.2, 0, 1) * lisse(.42, .80, r) * .8); B = mel(B, (120, 140, 160), lisse(.69, .63, r) * .5); sauver('blanc', B, -.05 * v + .02 * n1); N = N0
def assiette():
    """Tôle émaillée vue de dessus, 44 cm de côté : éclats jusqu'au métal, rouille, rayures, vieux jus."""
    L = .44; S = N / L; X = ((np.arange(N, dtype=F) + .5) / S - L / 2); X, Y = np.meshgrid(X, X); r = np.hypot(X, Y); th = np.arctan2(Y, X); n1 = bruit(201, .006, .06, L, 1.3); n2 = bruit(202, .001, .012, L, 1.1); n3 = bruit(203, .0002, .002, L, .8); bord = np.exp(-((r - .1985) / .0052) ** 2)
    e = bruit(204, .006, .045, L, 1.2) + .28 * n2 + 2.0 * bord - 2.75 + .5 * bruit(205, .03, .2, L, 1.) * bord; ecl = lisse(.0, .10, e); aur = lisse(-.75, .05, e); tache = lisse(1.0, 2.6, bruit(206, .0012, .009, L, 1.) + .55 * n1) * lisse(-.4, 1.2, bruit(207, .02, .12, L, 1.)); jus = lisse(.5, 1.9, bruit(208, .006, .05, L, 1.4)) * lisse(.17, .05, r)
    C = fond((226, 220, 206)); C = mel(C, (208, 198, 178), lisse(-.2, 1.8, n1) * .7); C = mel(C, (176, 118, 62), np.clip(aur * .75 + tache * .75, 0, .92)); C = mel(C, (168, 104, 70), jus * .34); M = fond((66, 48, 42)); M = mel(M, (134, 66, 30), lisse(-.6, 1.2, n2 + .5 * n3) * .85); M = mel(M, (36, 32, 34), lisse(.3, 1.5, -n1) * .6); C = C * (1 - ecl[..., None]) + M * ecl[..., None]
    im = Image.new('L', (N, N)); D = ImageDraw.Draw(im); R = np.random.default_rng(210)
    for _ in range(420): p = R.normal(0, .075, 2); a = R.uniform(0, 6.28); l = R.exponential(.022); q = p + l * np.array([np.cos(a), np.sin(a)]); D.line([*((p + L / 2) * S), *((q + L / 2) * S)], fill=int(R.uniform(60, 220)), width=int(R.integers(1, 3)))
    ray = flou(np.asarray(im, F) / 255, .7); C = mel(C, (150, 138, 122), ray * .35); C *= (1 + .012 * n3)[..., None]; sauver('assiette', C, .02 * n1 + .012 * n2 - .42 * ecl + .12 * ecl * n2 + .05 * tache - .03 * ray, (np.clip(ecl + .6 * tache, 0, 1), .16 + .5 * ecl + .25 * tache + .10 * ray + .03 * n2 + .12 * aur, jus))
def bois():
    """Un vieux comptoir : 1,60 m de côté, six planches."""
    L = 1.6; S = N / L; X = (np.arange(N, dtype=F) + .5) / S; X, Y = np.meshgrid(X, X); R = np.random.default_rng(301); lp = L / 7; k = np.floor(Y / lp).astype(int); y = Y - k * lp; C = np.zeros((N, N, 3), F); H = np.zeros((N, N), F); n2 = bruit(302, .002, .02, L, 1.); n1 = bruit(303, .02, .25, L, 1.2); W = np.zeros((N, N), F)
    f = bruit(304, .0006, .006, L, .6, 26.); f2 = bruit(305, .0006, .02, L, .9, 45.)
    for j in range(7):
        w = k == j; d = np.zeros(w.sum(), F); xx, yy = X[w], y[w]
        for _ in range(R.integers(1, 4)): a, b, s = R.uniform(0, L), R.uniform(.03, lp - .03), R.uniform(.010, .022); q = np.hypot((xx - a) / 2.2, yy - b); d += s * 1.6 * np.exp(-(q / (s * 1.7)) ** 2) * np.sign(yy - b + 1e-6); W[w] = np.maximum(W[w], np.exp(-(q / (s * .55)) ** 4))
        c = np.sin((yy + d + .010 * n1[w] + R.uniform(0, 1)) * R.uniform(520, 760) + 3 * f2[w]); t = .5 + .5 * c; b = np.array([128, 84, 48], F) * R.uniform(.82, 1.12); C[w] = b * (1 - .30 * t[:, None]) ; H[w] = .10 * (1 - t) + .02 * R.normal()
    C = mel(C, (52, 28, 14), W * .8); C *= (1 + .10 * f + .10 * f2 + .06 * n2)[..., None]; pores = lisse(1.1, 2.2, f); C = mel(C, (44, 26, 14), pores * .6); joint = lisse(.0016, .0004, np.minimum(y, lp - y) + .0004 * n2); C = mel(C, (18, 11, 7), joint); us = lisse(.2, 1.8, n1 + .3 * n2); C = mel(C, (166, 122, 78), us * .28); C = mel(C, (60, 36, 20), lisse(.4, 1.8, -n1) * .45)
    im = Image.new('L', (N, N)); D = ImageDraw.Draw(im)
    for _ in range(900): p = R.uniform(0, L, 2); a = R.normal(0, .9); l = R.exponential(.05); q = p + l * np.array([np.cos(a), np.sin(a)]); D.line([*(p * S), *(q * S)], fill=int(R.uniform(50, 230)), width=int(R.integers(1, 3)))
    ray = flou(np.asarray(im, F) / 255, .7); C = mel(C, (182, 142, 98), ray * .22); H += .06 * n2 - .16 * pores - 1.4 * joint + .05 * f - .10 * ray; sauver('bois', C, H, (joint, .42 + .10 * us - .12 * lisse(.2, 1.6, -n1) + .06 * n2 + .1 * pores, us))
if __name__ == '__main__':
    for q in QUOI: {'chair': chair, 'bordure': bordure, 'dos': lambda: chair('dos', 500), 'langue': langue, 'grain': grain, 'yeux': yeux, 'assiette': assiette, 'bois': bois}[q]()
