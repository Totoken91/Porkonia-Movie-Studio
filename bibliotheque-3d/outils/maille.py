"""Du champ de distance au maillage prêt pour Blender : marching cubes, allègement, dépliage UV, textures peintes point par point par le moteur.
Le dossier de travail (copie de moteur-3d, où compiler.sh a mis pont.so) est donné par la variable PONT."""
import ctypes, os, numpy as np
from scipy.ndimage import distance_transform_edt as edt

F, I = np.float32, np.int32
_ici = os.getcwd(); os.chdir(os.environ['PONT']); C = ctypes.CDLL('./pont.so'); assert C.pont_init() == 0; os.chdir(_ici)
C.pont_t.argtypes = [ctypes.c_float]; C.pont_projeter.argtypes = [ctypes.c_int] + [ctypes.c_void_p] * 3 + [ctypes.c_float, ctypes.c_int, ctypes.c_float]
C.pont_anim.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_float, ctypes.c_void_p, ctypes.c_void_p]
C.pont_chope.argtypes = [ctypes.c_int] + [ctypes.c_float] * 4; C.pont_scene.argtypes = [ctypes.c_float, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
OS = ['racine', 'bassin', 'buste', 'tete', 'oreille.L', 'oreille.R', 'queue'] + [o + c for c in ('.L', '.R') for o in ('bras', 'avant_bras', 'main', 'cuisse', 'tibia', 'pied')]
PARENT = [-1, 0, 1, 2, 3, 3, 1, 2, 7, 8, 1, 10, 11, 2, 13, 14, 1, 16, 17]


def evaluer(p):
    p = np.ascontiguousarray(p, F); d = np.empty(len(p), F); m = np.empty(len(p), I); C.pont_eval(len(p), ptr(p), ptr(d), ptr(m)); return d, m
def projeter(p, e=0.0015, it=6, maxd=0.02):
    p = np.array(p, F, order='C'); n = np.empty_like(p); m = np.empty(len(p), I); C.pont_projeter(len(p), ptr(p), ptr(n), ptr(m), e, it, maxd); return p, n, m
def matiere(p, n):
    o = np.empty((len(p), 9), F); C.pont_matiere(len(p), ptr(np.ascontiguousarray(p, F)), ptr(np.ascontiguousarray(n, F)), ptr(o)); return o
def os_():
    o = np.empty((19, 4, 3), F); C.pont_os(ptr(o)); return o
def poids(p):
    w = np.empty((len(p), 19), F); C.pont_poids(len(p), ptr(np.ascontiguousarray(p, F)), ptr(w)); return w
def anim(a, var, t):
    o = np.empty((19, 4, 3), F); v = np.empty(3, F); C.pont_anim(a, var, t, ptr(o), ptr(v)); return o, v


def surface(lo, hi, h, garder=None):
    """Marching cubes, en ne calculant finement que près de la surface. garder(m) : masque des matières à conserver."""
    from skimage.measure import marching_cubes
    lo, hi = np.array(lo, float), np.array(hi, float); K = 4
    n = (np.ceil((hi - lo) / h / K).astype(int) + 1); N = n * K + 1
    g = np.stack(np.meshgrid(*[lo[k] + np.arange(n[k] + 1) * h * K for k in range(3)], indexing='ij'), -1)
    d0 = evaluer(g.reshape(-1, 3))[0].reshape(g.shape[:3])
    mini = np.min([np.abs(d0[a:d0.shape[0] - 1 + a, b:d0.shape[1] - 1 + b, c:d0.shape[2] - 1 + c]) for a in (0, 1) for b in (0, 1) for c in (0, 1)], 0)
    act = np.argwhere(mini < h * K * 1.75)
    V = np.repeat(np.repeat(np.repeat(d0, K, 0), K, 1), K, 2)[:N[0], :N[1], :N[2]].copy()
    r = np.stack(np.meshgrid(*[np.arange(K + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for i in range(0, len(act), 20000):
        ix = (act[i:i + 20000, None] * K + r[None]).reshape(-1, 3); V[ix[:, 0], ix[:, 1], ix[:, 2]] = evaluer(lo + ix * h)[0]
    if V.min() > 0 or V.max() < 0: raise ValueError('rien dans la boîte')
    v, f, _, _ = marching_cubes(V, 0.0, gradient_direction='descent'); v = (v * h + lo).astype(F)
    if garder is not None:
        m = evaluer(v[f].mean(1))[1]; f = f[garder(m)]; u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3)
    return v, f


def composantes(v, f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k, lab = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), False); return k, lab[f[:, 0]]


def alleger(v, f, cible, e, proj=True):
    import fast_simplification
    if len(f) > cible: v, f = fast_simplification.simplify(v.astype(F), f.astype(I), target_count=cible, agg=4)
    k, lab = composantes(v, f); c = np.bincount(lab, minlength=k); f = f[c[lab] >= 8]      # les miettes
    u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3)
    if proj: v = projeter(v, e, 6, 4 * e)[0]
    a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); return v, f[a > 1e-12]


def deplier(v, f, res):
    import xatlas
    at = xatlas.Atlas(); at.add_mesh(v.astype(F), f.astype(np.uint32)); co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.5
    po = xatlas.PackOptions(); po.resolution = res; po.padding = 4; po.bilinear = True; at.generate(co, po)
    vm, fi, uv = at[0]
    if at.atlas_count > 1: raise ValueError('plusieurs atlas')
    s = max(at.width, at.height); uv = uv * [at.width / s, at.height / s]; return v[vm], fi.astype(I), uv.astype(F)


def trame(f, uv, res):
    tri = np.empty(res * res, I); bar = np.zeros((res * res, 2), F); u = np.ascontiguousarray(uv[f], F); C.pont_trame(len(f), ptr(u), res, ptr(tri), ptr(bar)); return tri, bar
def etaler(img, plein):
    ix = edt(~plein, return_distances=False, return_indices=True); return img[ix[0], ix[1]]
def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x < 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)


def peindre(v, f, uv, res, e, T):
    """T : tangentes (nf, 3 coins, xyz + signe), normales des coins ; sort couleur, matière (peau, rugosité, métal), relief, lumière."""
    tri, bar = trame(f, uv, res); ok = tri >= 0; t = tri[ok]; b = np.c_[1 - bar[ok].sum(1), bar[ok]].astype(F)[:, :, None]
    p, n, m = projeter((v[f[t]] * b).sum(1), e, 6, 4 * e); o = matiere(p, n); plein = ok.reshape(res, res)
    tan, nor = T; N = (nor[t] * b).sum(1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; Ta = (tan[t, :, :3] * b).sum(1); Ta /= np.linalg.norm(Ta, axis=1)[:, None] + 1e-9; B = np.cross(N, Ta) * tan[t, 0, 3:4]
    n = np.where((n * N).sum(1)[:, None] < 0.05, N, n); nt = np.stack([(n * Ta).sum(1), (n * B).sum(1), (n * N).sum(1)], 1); nt /= np.linalg.norm(nt, axis=1)[:, None] + 1e-9
    def im(x, vide):
        a = np.empty((res, res, x.shape[1]), np.uint8); a[:] = vide; a[plein] = np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8); return etaler(a, plein)[::-1]
    out = dict(couleur=im(srgb(o[:, :3]), 128), matiere=im(o[:, [5, 3, 4]], 128), relief=im(nt * 0.5 + 0.5, 128), rempli=float(plein.mean()))
    if o[:, 6:].max() > 0.02: s = max(1.0, float(np.percentile(o[:, 6:].max(1), 99.9))); out['lumiere'] = im(srgb(o[:, 6:] / s), 0); out['force'] = s
    return out
