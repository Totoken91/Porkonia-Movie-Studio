"""Ce qu'on voit derrière l'usine de Couennefort : le bourg serré autour de son église, les prés, les labours, les rangs d'arbres et les collines boisées.
Exécuté par couennefort_plan.py. Tout est placé en pixels de l'image d'origine (1448 de large) : sol(px, py) rend le point du terrain qu'on y voit."""
from PIL import Image, ImageDraw
# ---------------------------------------------------------------- le relief : la hauteur du sol à chaque distance, d'après la ligne où on le voit dans la photo
_y = np.array([60, 90, 130, 180, 240, 300, 420, 560, 750, 1000, 1400, 1900, 2600, 3500, 4600, 6000.]); _z = np.array([-2, -4, -6.5, -8, -9, -9, -8, -7.5, -7, -6, -7, -6, 1, 11, 21, 23.])
def bruit(x, y, g_): r_ = np.random.default_rng(g_); return sum(np.sin(x * r_.normal(0, 1) + y * r_.normal(0, 1) + r_.uniform(0, 6)) for _ in range(9)) / 3
def relief(x, y): y = np.asarray(y, float); return np.interp(np.log(y), np.log(_y), _z) + .5 * bruit(x / 60, y / 60, 1) + 2.2 * bruit(x / 330, y / 500, 1) * np.clip((y - 900) / 900, 0, 1) + 20 * bruit(x / 1300, y / 1100, 2) * np.clip((y - 2400) / 1800, 0, 1)
def zsol(x, y): return float(relief(np.array([x]), np.array([y]))[0])
_t = np.geomspace(75, 5900, 700)
def sol(px, py):
    """Le point (x, y, z) du terrain vu au pixel (px, py) de l'image d'origine."""
    q = np.array([W(px, py, float(y)) for y in _t]); d = q[:, 1] - relief(q[:, 0], _t); k = np.nonzero(d < 0)[0]
    if not len(k): return None
    i = max(1, k[0]); u = d[i - 1] / (d[i - 1] - d[i] + 1e-9); y = _t[i - 1] + (_t[i] - _t[i - 1]) * u; x = W(px, py, float(y))[0]; return x, float(y), zsol(x, y)
def pixel(x, y, z): cp, sp = math.cos(PENTE), math.sin(PENTE); f = y * cp - (z - HC) * sp; v = y * sp + (z - HC) * cp; return 724 + FO * x / f, 543 - FO * v / f
# ---------------------------------------------------------------- les parcelles, peintes telles qu'on les voit : une carte de 6 points par pixel d'origine
X0, X1, Y0, Y1, S_ = 640, 1560, 262, 700, 6; ca = Image.new('RGB', ((X1 - X0) * S_, (Y1 - Y0) * S_)); de = ImageDraw.Draw(ca)
def lin(c): return tuple(int(255 * (12.92 * v if v < .0031 else 1.055 * v ** (1 / 2.4) - .055)) for v in c)
def parcelle(c, *p): de.polygon([((x - X0) * S_, (y - Y0) * S_) for x, y in p], fill=lin(c))
SOUS, PRE, PRE2, BLE, LABOUR, VIEUX = (.045, .065, .024), (.090, .122, .048), (.145, .185, .085), (.250, .185, .105), (.165, .115, .070), (.190, .195, .095)
de.rectangle((0, 0, *ca.size), fill=lin(PRE))
for k in range(150):      # les parcelles qu'aucun repère de la photo ne fixe : des lanières au hasard, au loin
    x, y = g.uniform(X0, X1), 276 + 60 * g.random() ** 1.3; l, h = g.uniform(30, 120), g.uniform(1.0, 3.5) * (1 + (y - 276) / 22); e = g.uniform(-3, 3); parcelle(g.choice((SOUS, PRE, PRE2, BLE, VIEUX, SOUS, PRE)), (x, y), (x + l, y + e * .3), (x + l * 1.1, y + h + e * .3), (x + g.uniform(-10, 10), y + h))
parcelle(SOUS, (640, 283), (1560, 279), (1560, 296), (640, 297)); parcelle(BLE, (1255, 295), (1310, 294), (1312, 298), (1250, 299)); parcelle(SOUS, (1285, 299), (1560, 300), (1560, 323), (1300, 325)); parcelle(PRE, (1085, 303), (1290, 299), (1295, 316), (1215, 327), (1080, 326)); parcelle(BLE, (1070, 300), (1122, 300), (1118, 307), (1070, 308)); parcelle(PRE2, (1200, 317), (1292, 315), (1290, 334), (1238, 336)); parcelle(BLE, (1080, 326), (1205, 325), (1205, 336), (1080, 338))
parcelle(VIEUX, (1340, 326), (1560, 318), (1560, 340), (1300, 337)); parcelle(BLE, (1235, 337), (1560, 341), (1560, 357), (1235, 355)); parcelle(LABOUR, (1235, 356), (1560, 358), (1560, 383), (1240, 379)); parcelle(PRE, (1235, 380), (1560, 384), (1560, 393), (1235, 390)); parcelle(PRE2, (1235, 391), (1560, 393), (1560, 425), (1235, 420)); parcelle(SOUS, (1000, 336), (1235, 336), (1240, 420), (1560, 424), (1560, 700), (1000, 700))
parcelle((.120, .215, .050), (1362, 528), (1450, 505), (1560, 520), (1560, 585), (1440, 575), (1375, 572)); parcelle(PRE, (1255, 430), (1345, 440), (1340, 475), (1260, 470)); parcelle((.21, .20, .185), (1402, 506), (1560, 496), (1560, 519), (1410, 519)); parcelle((.21, .20, .185), (1262, 522), (1402, 506), (1410, 516), (1262, 537)); parcelle((.21, .20, .185), (1100, 412), (1212, 414), (1212, 419), (1100, 417))
ca.save('/tmp/parcelles.png'); im_ = bpy.data.images.load('/tmp/parcelles.png'); im_.pack()
ys = np.concatenate([np.linspace(88, 600, 90), np.geomspace(606, 5900, 170)]); n = 220; V = []; F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ys) - 1) for j in range(n - 1)]
for y in ys: x = np.linspace(-.12, .66, n) * y; V += list(zip(x, np.full(n, y), relief(x, np.full(n, y))))
m = matiere('campagne', (.05, .09, .03), .95); t = m.node_tree; N, L = t.nodes, t.links; o = maille('campagne', V, F, m, True); u = o.data.uv_layers.new(name='carte'); q = np.array([pixel(*v) for v in V]); q = np.c_[(q[:, 0] - X0) / (X1 - X0), 1 - (q[:, 1] - Y0) / (Y1 - Y0)]; idx = np.zeros(len(o.data.loops), int); o.data.loops.foreach_get('vertex_index', idx); u.data.foreach_set('uv', q[idx].astype(np.float32).ravel())
def noeud(k, **a):
    x = N.new(k)
    for c_, v in a.items(): setattr(x, c_, v)
    return x
tx = noeud('ShaderNodeTexImage', image=im_, extension='EXTEND'); ge = noeud('ShaderNodeNewGeometry'); a = tx.outputs[0]
for ech, lo, hi, sx in ((.022, .72, 1.30, 1), (.35, .70, 1.28, 1), (2.6, .62, 1.35, 1), (.55, .84, 1.16, 9)):      # taches d'humidité, touffes, brins, et le passage du tracteur
    mp = noeud('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .3 if sx > 1 else 0); mp.inputs['Scale'].default_value = (ech * sx, ech / sx, ech); L.new(ge.outputs['Position'], mp.inputs[0]); b_ = noeud('ShaderNodeTexNoise'); b_.inputs['Scale'].default_value = 1; b_.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], b_.inputs['Vector']); r_ = noeud('ShaderNodeMapRange'); r_.inputs[1].default_value = .32; r_.inputs[2].default_value = .68; r_.inputs[3].default_value = lo; r_.inputs[4].default_value = hi; L.new(b_.outputs[0], r_.inputs[0]); v_ = noeud('ShaderNodeVectorMath', operation='SCALE'); L.new(a, v_.inputs[0]); L.new(r_.outputs[0], v_.inputs['Scale']); a = v_.outputs[0]
L.new(a, N['Principled BSDF'].inputs['Base Color'])
# ---------------------------------------------------------------- les arbres
FEU = ('chene', 'tilleul-rond', 'chene', 'arbre-roux')
def arbre(px, py, hpx=None, h=None, nom=None):
    """Un arbre dont le pied se voit en (px, py) ; sa hauteur en pixels de la photo, ou en mètres."""
    p = sol(px, py)
    if not p: return
    if hpx: h = hpx * p[1] / FO
    nom = nom or ('chene' if g.random() < .60 else 'tilleul-rond' if g.random() < .85 else 'arbre-roux'); H = {'chene': 13, 'tilleul-rond': 10, 'arbre-roux': 8, 'peuplier': 18, 'sapin': 12, 'buisson': 1.8, 'haie': 1.9}[nom]; s = h / H; P(nom, (p[0], p[1], p[2] - .1 * s), lacet=g.uniform(0, 360), ech=(s * g.uniform(.9, 1.15), s * g.uniform(.9, 1.15), s * g.uniform(.9, 1.08)))
def masse(n, h, *poly, noms=None):
    """Une masse d'arbres : n pieds tirés au hasard dans un polygone de l'image, du fond vers l'avant."""
    xs, ys_ = zip(*poly); im1 = Image.new('1', (1600, 1100)); ImageDraw.Draw(im1).polygon([tuple(q) for q in poly], fill=1); k = 0
    while k < n:
        x, y = g.uniform(min(xs), max(xs)), g.uniform(min(ys_), max(ys_))
        if im1.getpixel((int(x), int(y))): arbre(x, y, h=h * g.uniform(.75, 1.25), nom=noms and g.choice(noms)); k += 1
# les bois des collines, puis les bosquets
masse(1300, 17, (1010, 279), (1560, 277), (1560, 294), (1010, 294)); masse(700, 13, (1290, 299), (1560, 300), (1560, 321), (1310, 323)); masse(110, 10, (1085, 306), (1215, 301), (1215, 304), (1085, 312)); masse(60, 9, (1100, 324), (1215, 318), (1215, 321), (1100, 328)); masse(120, 9, (640, 280), (1010, 279), (1010, 330), (640, 330))
masse(130, 15, (1085, 346), (1205, 344), (1238, 352), (1240, 392), (1085, 372)); masse(30, 4.5, (1240, 336), (1560, 338), (1560, 340), (1240, 338), noms=('buisson', 'tilleul-rond')); masse(30, 3, (1240, 354), (1560, 357), (1560, 359), (1240, 356), noms=('buisson',)); masse(70, 2.4, (1240, 379), (1560, 383), (1560, 385), (1240, 381), noms=('buisson',))
for x, y, h in ((1268, 377, 25), (1313, 379, 30), (1284, 356, 17), (1252, 355, 17), (1304, 353, 16), (1327, 357, 14), (1292, 375, 9), (1244, 378, 27), (1377, 377, 25), (1398, 377, 24), (1379, 356, 18), (1396, 356, 17), (1414, 357, 18), (1436, 382, 24), (1418, 376, 12), (1430, 357, 15), (1347, 361, 9), (1462, 380, 26), (1480, 358, 18), (1500, 383, 25)): arbre(x, y, h, nom=g.choice(('chene', 'tilleul-rond')))
masse(75, 8, (1262, 424), (1330, 430), (1350, 445), (1460, 446), (1560, 450), (1560, 474), (1440, 466), (1330, 456), (1262, 436)); masse(16, 7, (1090, 432), (1160, 428), (1165, 445), (1090, 448)); masse(12, 7, (1322, 455), (1362, 452), (1358, 472), (1325, 470)); masse(20, 9, (1160, 420), (1205, 422), (1200, 432), (1160, 430))
masse(15, 8.5, (1300, 545), (1375, 548), (1385, 575), (1325, 582), (1296, 562)); masse(5, 7, (1258, 520), (1268, 520), (1268, 548), (1258, 548)); masse(26, 1.9, (1258, 505), (1400, 520), (1398, 528), (1258, 520), noms=('buisson',)); masse(16, 2.2, (1378, 520), (1455, 505), (1455, 509), (1378, 526), noms=('buisson',))
for x, y, h, n_ in ((1275, 552, 64, 'sapin'), (1268, 546, 40, 'sapin'), (1417, 526, 50, 'tilleul-rond'), (1444, 560, 50, 'chene'), (1296, 505, 16, 'arbre-roux'), (1350, 500, 14, 'arbre-roux'), (1428, 452, 34, 'peuplier'), (1438, 451, 38, 'peuplier'), (1447, 450, 33, 'peuplier'), (1392, 560, 14, 'arbre-roux')): arbre(x, y, h, nom=n_)
# ---------------------------------------------------------------- le bourg, serré autour de l'église
def maison(nom, px, py, lacet, ech=1, dz=0): p = sol(px, py); P(nom, (p[0], p[1], p[2] - .15 + dz), lacet=lacet, ech=ech); return p
B_, A_, Fm, Ba, Gr = 'maison-tuiles-blanche', 'maison-tuiles-bleue', 'fermette', 'maison-basse', 'grange'
maison('eglise-bourg', 1221, 453, -64, 1.02)
for q in ((B_, 1120, 410, -12, 1), (A_, 1146, 411, -10, .98), (Fm, 1175, 412, -6, .95), (Ba, 1106, 425, 20, 1), (Fm, 1190, 440, 12, 1), (A_, 1160, 440, -30, 1),      # la rue du haut
          (B_, 1318, 452, 28, 1.02), (Ba, 1345, 446, -35, 1),
          (A_, 1262, 496, -38, .95), (Ba, 1284, 490, 24, .95), (Fm, 1300, 512, -28, .92), (A_, 1326, 497, 42, .92), (B_, 1352, 514, 38, .95), (Ba, 1330, 525, -18, .9),      # autour de la place
          (Gr, 1400, 516, 52, 1.12), (B_, 1378, 480, -30, 1), (A_, 1440, 478, 30, 1), (Fm, 1462, 500, 40, 1),
          (B_, 1268, 578, 62, .92), (Fm, 1300, 604, -24, .95), (Gr, 1428, 612, 24, 1.05), (A_, 1470, 640, 70, 1), (Ba, 1392, 603, 30, .9)): maison(*q)
def ligne(nom, a, b, pas=4.0, ech=1):      # murets, haies, clôtures : des modules de 4 m bout à bout, d'un pixel à l'autre
    a, b = sol(*a), sol(*b); d = np.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / pas)); la = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for i in range(n): u = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; P(nom, (x, y, zsol(x, y) - .06), lacet=la, ech=(d / n / 4, 1, ech))
for a, b in (((1362, 530), (1405, 520)), ((1262, 524), (1312, 517)), ((1245, 462), (1290, 470)), ((1330, 545), (1368, 535)), ((1290, 470), (1322, 463))): ligne('muret-moellons', a, b)
for a, b in (((1375, 574), (1440, 578)), ((1440, 528), (1475, 540)), ((1256, 482), (1285, 480)), ((1095, 419), (1150, 420)), ((1345, 478), (1362, 484))): ligne('haie', a, b)
for a, b in (((1240, 391), (1470, 394)), ((1256, 421), (1330, 416))): ligne('cloture-pre', a, b)
for x, y in ((1402, 522), (1352, 531), (1300, 526), (1266, 536), (1448, 512)): p = sol(x, y); P('poteau-electrique', (p[0], p[1], p[2]), lacet=20)
for k in range(11): p = sol(g.uniform(1262, 1445), g.uniform(397, 413)); P('balle-de-foin', p, lacet=g.uniform(0, 180))
