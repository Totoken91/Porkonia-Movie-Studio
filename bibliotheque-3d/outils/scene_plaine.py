"""La campagne tout autour de Couennefort : la photo d'origine ne montre qu'un coin de paysage ; en vol, on voit de tous les côtés. Exécuté par scene_reste.py."""
import numpy as np, math, bpy, json
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, zoom
g = np.random.default_rng(11); CX, CY = 10., 45.
from terrain import bruit, relief, relief_ville, loin_de_la_ville; VILLE = __import__('sys').argv[1] == 'ville'
def coin(x, y): return (y > 88) & (x > -.12 * y) & (x < .66 * y)      # ce que couennefort_campagne.py a déjà dessiné
NA, NR = 384, 110; A = np.linspace(0, 2 * math.pi, NA + 1); R = np.geomspace(28, 6200, NR); R0 = np.log(28); R1 = np.log(6200); a, r = np.meshgrid(A, R); X, Y = CX + r * np.cos(a), CY + r * np.sin(a); Z = relief(X, Y); Z = np.where(coin(X, Y), Z - 1.2 - r * .004, Z); pr = np.clip((r - 62) / 40, 0, 1); Z = Z * pr + (-.25) * (1 - pr); Z = np.where((pr < 1) & coin(X, Y), np.minimum(Z, relief(X, Y) - 1.2), Z)
if VILLE: Z = np.where(coin(X, Y) & (loin_de_la_ville(X, Y) > 0), np.minimum(relief_ville(X, Y), relief(X, Y)) - 1.2 - r * .004, relief_ville(X, Y))
V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = [(i * (NA + 1) + j, i * (NA + 1) + j + 1, (i + 1) * (NA + 1) + j + 1, (i + 1) * (NA + 1) + j) for i in range(NR - 1) for j in range(NA)]
d = bpy.data.meshes.new('plaine'); d.from_pydata(V.tolist(), [], F); u = d.uv_layers.new(name='carte'); idx = np.zeros(len(d.loops), int); d.loops.foreach_get('vertex_index', idx); UV = np.stack([a / (2 * math.pi), (np.log(r) - R0) / (R1 - R0)], -1).reshape(-1, 2); u.data.foreach_set('uv', UV[idx].astype(np.float32).ravel()); d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
# --- la carte, en cercles : fine près de l'usine, large au loin
TW, TH = 4096, 2048; ta, tr = np.meshgrid((np.arange(TW) + .5) / TW * 2 * math.pi, np.exp(R0 + (np.arange(TH) + .5) / TH * (R1 - R0))); x, y = CX + tr * np.cos(ta), CY + tr * np.sin(ta)
C = np.array([(.045, .065, .024), (.090, .122, .048), (.145, .185, .085), (.250, .185, .105), (.165, .115, .070), (.190, .195, .095), (.090, .122, .048), (.120, .190, .055)])
ce = []; 
for q in range(4): n = (160, 260, 420, 500)[q]; lo, hi = ((60, 500), (500, 1400), (1400, 3200), (3200, 7000))[q]; w, h = np.sqrt(g.uniform(lo ** 2, hi ** 2, n)), g.uniform(0, 2 * math.pi, n); ce += list(zip(CX + w * np.cos(h), CY + w * np.sin(h)))
ce = np.array(ce); k = cKDTree(ce * [1, 1.9]); tx = x + 18 * bruit(x / 160, y / 160, 4); d2, i2 = k.query(np.stack([tx, y * 1.9], -1).reshape(-1, 2), 2, workers=-1); d2 = d2.reshape(TH, TW, 2); i2 = i2[:, 0].reshape(TH, TW); t = g.integers(0, len(C), len(ce)); t[np.hypot(*(ce - [CX, CY]).T) < 260] = g.choice([1, 2, 7, 5], (np.hypot(*(ce - [CX, CY]).T) < 260).sum()); col = C[t][i2]; an = g.uniform(0, math.pi, len(ce))[i2]
s = x * np.cos(an) + y * np.sin(an); col = col * (1 + .10 * np.sin(s * 2 * math.pi / 3.2) * (tr < 420) + .08 * np.sin(s * 2 * math.pi / 21) * (tr < 2500))[..., None]
b = sum(gaussian_filter(g.normal(size=(TH, TW)), q, mode='wrap') * q * f for q, f in ((1, .28), (4, .28), (16, .26), (60, .22))); col = col * np.clip(1 + .55 * b, .5, 1.6)[..., None]; bord = np.clip(1 - (d2[..., 1] - d2[..., 0]) / (4 + tr * .004), 0, 1); col = col * (1 - .6 * bord)[..., None]
cour = np.clip((74 - tr) / 14 + 1.2 * b, 0, 1)[..., None] if not VILLE else np.clip((9 - loin_de_la_ville(x, y)) / 9 + 1.1 * b, 0, 1)[..., None] * (x > -158)[..., None] * (y > -94)[..., None]; col = col * (1 - cour) + np.array([.085, .080, .072]) * np.clip(1 + .5 * b, .5, 1.5)[..., None] * cour      # le terre-plein de l'usine
if VILLE: lr = np.log(tr); col = col * np.where(cour > .5, 1, np.stack([np.interp(lr, np.log([200, 500, 1100, 2200, 4200]), v) for v in ((.74, .85, 1.02, .58, .36), (.82, .9, .96, .70, .48), (.70, .85, 1.02, .6, .4))], -1))      # accordé au coin de campagne déjà dessiné
se = np.clip(col, 0, 1); se = np.where(se < .0031308, se * 12.92, 1.055 * se ** (1 / 2.4) - .055); im = bpy.data.images.new('carte-plaine', TW, TH); im.pixels.foreach_set(np.concatenate([se, np.ones((TH, TW, 1))], -1).astype(np.float32).ravel()); im.pack()
m = bpy.data.materials.new('plaine'); m.use_nodes = True; T = m.node_tree; i = T.nodes.new('ShaderNodeTexImage'); i.image = im; T.links.new(i.outputs[0], T.nodes['Principled BSDF'].inputs['Base Color']); T.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; d.materials.append(m); o = bpy.data.objects.new('plaine', d); sc.collection.objects.link(o)
# --- des haies d'arbres au bord des parcelles, des bosquets, des bois au loin
def tirer(n, lo, hi, p=.5): w = (lo ** p + g.random(n) * (hi ** p - lo ** p)) ** (1 / p); h = g.uniform(0, 2 * math.pi, n); return np.stack([CX + w * np.cos(h), CY + w * np.sin(h)], -1)
L = []; c = tirer(60000, 130, 2600, .6); q, _ = k.query(np.stack([c[:, 0] + 18 * bruit(c[:, 0] / 160, c[:, 1] / 160, 4), c[:, 1] * 1.9], -1), 2); c = c[(q[:, 1] - q[:, 0]) < 3.5][:900]; L += [(*p, g.uniform(.45, 1.05)) for p in c]
for bx, by in tirer(26, 220, 2200, .7): rr = g.uniform(14, 55); L += [(bx + rr * g.normal() * 1.5, by + rr * g.normal() * .7, g.uniform(.7, 1.2)) for _ in range(int(rr * .8))]
for bx, by in tirer(34, 2300, 5200, 1): rr = g.uniform(90, 260); L += [(bx + rr * g.normal() * 1.6, by + rr * g.normal() * .6, g.uniform(1.0, 1.7)) for _ in range(34)]
L = [l for l in L if not (VILLE and loin_de_la_ville(l[0], l[1]) < 30) and not coin(l[0] + 12, l[1]) and not coin(l[0] - 12, l[1]) and math.hypot(l[0] - CX, l[1] - CY) > 115]; S = json.load(open(D + 'scene.json')); S['inst'] = S['inst'][:S.get('avantPlaine', len(S['inst']))]; S['avantPlaine'] = len(S['inst']); N_ = {p: S['pieces'].index(p) for p in ('chene', 'tilleul-rond', 'arbre-roux')}
for x_, y_, e in L: w = g.uniform(0, 6.283); cw, sw = math.cos(w) * e, math.sin(w) * e; S['inst'].append([N_[g.choice(['chene', 'tilleul-rond', 'arbre-roux'], p=[.5, .35, .15])], cw, -sw, 0, round(x_, 2), sw, cw, 0, round(y_, 2), 0, 0, e, round(float((relief_ville if VILLE else relief)(np.array([x_]), np.array([y_]))[0]) - .15, 2)])
json.dump(S, open(D + 'scene.json', 'w')); print('plaine :', len(L), 'arbres')
