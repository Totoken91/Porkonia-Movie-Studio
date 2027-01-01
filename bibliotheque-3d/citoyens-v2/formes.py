"""Sculpture par champs de distance : on additionne des volumes, on creuse, on fond, puis on sort un maillage lisse.
Mètres, z en haut, le visage regarde vers -y. P : tableau (n, 3)."""
import numpy as np, bpy
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
F = np.float32
def V(*a): return np.array(a, F)
def ell(P, c, r, R=None):
    q = P - V(*c)
    if R is not None: q = q @ R
    r = V(*r); a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1); return a * (a - 1) / np.maximum(b, 1e-6)
def boule(P, c, r): return np.linalg.norm(P - V(*c), axis=1) - r
def os_(P, a, b, ra, rb):
    a, b = V(*a), V(*b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
def le_long(P, a, b): a, b = V(*a), V(*b); d = b - a; return ((P - a) @ d) / np.linalg.norm(d)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], F)
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Bruit:
    """Bruit lisse périodique, assez doux pour déplacer une surface."""
    def __init__(s, graine=0, n=32): g = np.random.default_rng(graine); a = gaussian_filter(g.standard_normal((n,) * 3), .8, mode='wrap'); s.a = (a / a.std()).astype(F); s.n = n
    def __call__(s, P, f):
        q = P * f; i = np.floor(q).astype(np.int32); u = q - i; u = u * u * (3 - 2 * u); r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): r = r + s.a[(i[:, 0] + dx) % s.n, (i[:, 1] + dy) % s.n, (i[:, 2] + dz) % s.n] * (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
        return r
class Nappe:
    """Une feuille épaisse (oreille, revers) donnée par des points et une épaisseur."""
    def __init__(s, pts, ep, uv=None): s.t = cKDTree(pts); s.e = np.broadcast_to(np.asarray(ep, F), (len(pts),)); s.uv = uv
    def __call__(s, P, portee=.12):
        d, i = s.t.query(P, distance_upper_bound=portee, workers=-1); ok = np.isfinite(d); r = np.full(len(P), portee, F); r[ok] = d[ok] - s.e[i[ok]]; return r
    def lieu(s, P): d, i = s.t.query(P, workers=-1); return d - s.e[i], s.uv[i]
def _par_blocs(f, P, n=400000): return np.concatenate([np.asarray(f(P[i:i + n]), F) for i in range(0, len(P), n)])
def mailler(f, lo, hi, h, lissage=1):
    """Surface f = 0 dans la boîte lo..hi au pas h. Le calcul fin ne se fait que près de la surface."""
    K = 4; lo = np.array(lo, F); N = np.ceil((np.array(hi) - lo) / (h * K)).astype(int); g = [lo[i] + (np.arange(N[i]) + .5) * h * K - h * .5 for i in range(3)]
    C = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3).astype(F); d = _par_blocs(f, C).reshape(N); act = np.argwhere(np.abs(d) < h * K * 1.9)
    vol = np.repeat(np.repeat(np.repeat(d, K, 0), K, 1), K, 2); o = np.stack(np.meshgrid(*[np.arange(K)] * 3, indexing='ij'), -1).reshape(-1, 3); I = (act[:, None] * K + o).reshape(-1, 3); vol[I[:, 0], I[:, 1], I[:, 2]] = _par_blocs(f, lo + I.astype(F) * h)
    v, t, _, _ = marching_cubes(vol, 0); v = lo + v.astype(F) * h
    for _ in range(2):      # chaque point est recollé sur la vraie surface
        G = gradient(f, v, h * .5); v = v - G * _par_blocs(f, v)[:, None].clip(-h, h)
    N = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); return v, (t if (N * gradient(f, v[t[:, 0]], h * .5)).sum() > 0 else t[:, ::-1])      # faces tournées vers l'extérieur
def alleger(v, t, cible, f=None):
    """Réduit le maillage à « cible » triangles en gardant les détails, puis recolle les points sur la surface."""
    import fast_simplification as fs
    if len(t) > cible:
        v, t = fs.simplify(np.asarray(v, F), np.asarray(t, np.int32), target_reduction=1 - cible / len(t), agg=4); v = v.astype(F); u, i = np.unique(t, return_inverse=True); v, t = v[u], i.reshape(-1, 3)
        if f is not None: v = v - gradient(f, v, .0012) * _par_blocs(f, v)[:, None].clip(-.0015, .0015)
    return v, t
def gradient(f, P, e=.002):
    G = np.stack([_par_blocs(f, P + V(*(e * (i == k) for i in range(3)))) - _par_blocs(f, P - V(*(e * (i == k) for i in range(3)))) for k in range(3)], 1); return G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9)
def coller(f, P, hauteur=0, n=12):
    P = np.array(P, F)
    for _ in range(n): P = P - gradient(f, P) * (_par_blocs(f, P) - hauteur)[:, None]
    return P
def objet(nom, v, t, mat, attr={}):
    m = bpy.data.meshes.new(nom); m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, F).ravel()); m.loops.add(t.size); m.loops.foreach_set('vertex_index', t.ravel().astype(np.int32)); m.polygons.add(len(t)); m.polygons.foreach_set('loop_start', np.arange(0, t.size, t.shape[1], dtype=np.int32)); m.update(calc_edges=True); m.shade_smooth()
    for k, a in attr.items():
        a = np.asarray(a, F)
        if a.ndim == 1: m.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a)
        elif k.startswith('c_'): m.attributes.new(k, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[a, np.ones(len(a), F)].ravel())
        else: m.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel())
    if 'repos' not in attr: m.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(v, F).ravel())
    m.materials.append(mat); o = bpy.data.objects.new(nom, m); bpy.context.scene.collection.objects.link(o); return o
def poils(nom, Q, r0, r1, mat, col=None):
    """Q : (brins, points, 3). Rayon r0 à la racine, r1 au bout."""
    n, k = Q.shape[:2]; h = bpy.data.hair_curves.new(nom); h.add_curves([k] * n); h.position_data.foreach_set('vector', Q.astype(F).ravel()); r = np.broadcast_to(np.linspace(0, 1, k)[None], (n, k)); r = np.asarray(r0).reshape(-1, 1) * (1 - r) + np.asarray(r1).reshape(-1, 1) * r
    a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r.astype(F).ravel())
    if col is not None: h.attributes.new('c_poil', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', np.c_[col, np.ones(n)].astype(F).ravel())
    h.materials.append(mat); o = bpy.data.objects.new(nom, h); bpy.context.scene.collection.objects.link(o); return o
def semer(v, t, n, poids=None, graine=0):
    """n points au hasard sur le maillage, avec leur normale."""
    g = np.random.default_rng(graine); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); w = A.copy()
    if poids is not None: w = w * poids((a + b + c) / 3)
    i = g.choice(len(t), n, p=w / w.sum()); u, x = g.random(n), g.random(n); s = np.sqrt(u); return ((1 - s)[:, None] * a[i] + (s * (1 - x))[:, None] * b[i] + (s * x)[:, None] * c[i]).astype(F), (N[i] / np.maximum(A[i], 1e-12)[:, None]).astype(F)
def fil(nom, lignes, r, mat, ferme=False):
    """Des tubes ronds le long de lignes de points : coutures, lunettes, laçages."""
    c = bpy.data.curves.new(nom, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True
    for L in lignes: s = c.splines.new('POLY'); s.points.add(len(L) - 1); s.points.foreach_set('co', np.c_[np.asarray(L, F), np.ones(len(L), F)].ravel()); s.use_cyclic_u = ferme; s.use_smooth = True
    c.materials.append(mat); o = bpy.data.objects.new(nom, c); bpy.context.scene.collection.objects.link(o); return o
def reechant(L, pas):
    L = np.asarray(L, F); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = max(2, int(d[-1] / pas) + 1); s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, L[:, i]) for i in range(3)], 1)
def points(L, f, long=.007, vide=.004, haut=.0008):
    """Une couture : la ligne est posée sur la surface f puis coupée en points de fil."""
    q = coller(f, reechant(L, .0012), haut, 5); n = int((long + vide) / .0012); k = max(3, int(long / .0012)); S = []
    for i in range(0, len(q) - k, n): s = q[i:i + k + 1].copy(); s[[0, -1]] -= gradient(f, s[[0, -1]]) * .0016; S.append(s)
    return S
