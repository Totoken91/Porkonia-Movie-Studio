"""Sépare les faces superposées d'un modèle fini, qui scintillent dans un navigateur et sortent noires dans Cycles.
python decoller.py modèle.glb …     Le fichier est corrigé sur place, sans refaire la cuisson.

De deux surfaces dans le même plan, la plus petite avance d'un cheveu, ou recule si c'est la même matière (0,012 % de la taille du modèle : 1,3 mm pour une maison)."""
import sys, os, json, struct, bpy, numpy as np
from collections import defaultdict
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from mathutils.bvhtree import BVHTree
from mathutils import Vector, Quaternion
SEUIL, ECART, POINTS = 6e-5, 1.2e-4, 120000

def lire(p):
    b = bytearray(open(p, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; return b, json.loads(b[20:20 + n]), 20 + n + 8
def tableau(b, g, bin_, i, forme):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]; assert 'byteStride' not in v or v['byteStride'] == 12
    return np.frombuffer(b, t, a['count'] * forme, bin_ + v.get('byteOffset', 0) + a.get('byteOffset', 0))
def reperes(g):      # la matrice de chaque nœud
    M = {}
    def va(i, P):
        n = g['nodes'][i]; m = np.eye(4)
        if 'matrix' in n: m = np.array(n['matrix']).reshape(4, 4).T
        else: x, y, z, w = n.get('rotation', (0, 0, 0, 1)); m[:3, :3] = np.array(Quaternion((w, x, y, z)).to_matrix()) * np.array(n.get('scale', (1, 1, 1))); m[:3, 3] = n.get('translation', (0, 0, 0))
        M[i] = P @ m; [va(c, M[i]) for c in n.get('children', [])]
    [va(i, np.eye(4)) for i in g['scenes'][g.get('scene', 0)]['nodes']]; return M

def ecarts(V, F, G):
    """Le déplacement de chaque sommet, et le nombre de pans déplacés. V en mètres, F les triangles, G leur matière."""
    T = np.ptp(V, axis=0).max(); eps, pas = SEUIL * T, max(ECART * T, 2e-5)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ar = np.linalg.norm(n, axis=1); n /= ar[:, None] + 1e-30; bon = ar > 1e-14
    _, W = np.unique(np.round(V / (T * 1e-6)).astype(np.int64), axis=0, return_inverse=True); W = W.ravel(); w = W[F]      # sommets recousus
    # les arêtes partagées par deux faces exactement relient les morceaux ; celles que deux pièces ont en commun par hasard en ont quatre
    e = np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]); fe = np.tile(np.arange(len(F)), 3); e = np.sort(e, 1); cle = e[:, 0] * (W.max() + 1) + e[:, 1]; o = np.argsort(cle, kind='stable'); c = cle[o]; deb = np.flatnonzero(np.r_[True, c[1:] != c[:-1]]); nb = np.diff(np.r_[deb, len(c)]); deb = deb[nb == 2]; A, B = fe[o[deb]], fe[o[deb + 1]]
    N = len(F); plat = (n[A] * n[B]).sum(1) > .995; lien = lambda a, z: connected_components(coo_matrix((np.ones(len(a)), (a, z)), shape=(N, N)), directed=False)[1]
    piece, pan = lien(A, B), lien(A[plat], B[plat]); aire = np.bincount(pan, ar)
    arbre = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); r = np.random.default_rng(3); k = np.concatenate([r.choice(N, POINTS, p=ar / ar.sum()), r.choice(np.flatnonzero(bon), POINTS // 3)]); s = r.random((len(k), 2)); x = s.sum(1) > 1; s[x] = 1 - s[x]
    P = V[F[k, 0]] + (V[F[k, 1]] - V[F[k, 0]]) * s[:, :1] + (V[F[k, 2]] - V[F[k, 0]]) * s[:, 1:]; duel = defaultdict(int)
    for a, q in zip(k, P):
        for loc, _, z, dist in arbre.find_nearest_range(Vector(q), eps):
            if pan[z] == pan[a] or not bon[z] or abs(n[z] @ n[a]) < .97: continue
            t = q - (q - V[F[z, 0]]) @ n[z] * n[z]      # le point, ramené dans le plan de l'autre face, doit tomber franchement dedans
            if all(np.cross(n[z], V[F[z, (i + 1) % 3]] - V[F[z, i]]) @ (t - V[F[z, i]]) > eps * .3 * np.linalg.norm(V[F[z, (i + 1) % 3]] - V[F[z, i]]) for i in range(3)): duel[tuple(sorted((pan[a], pan[z]), key=lambda h: (aire[h], h)))] += 1
    # du plus grand au plus petit : dans la même matière le petit pan se glisse sous le grand, sinon il passe devant
    mat, sens, voisins, rang = {}, {}, defaultdict(set), defaultdict(int)
    for f in np.flatnonzero(np.isin(pan, list({h for c in duel for h in c}))): mat[pan[f]] = G[f]; sens.setdefault(pan[f], n[f])
    for a, z in duel: voisins[a].add(z)
    for a in sorted(voisins, key=lambda h: (-aire[h], -h)):
        autres = [(rang.get(z, 0) * (1 if sens[a] @ sens[z] > 0 else -1), sens[a] @ sens[z] > 0 and mat[a] == mat[z]) for z in voisins[a]]; bas = any(m for _, m in autres)
        rang[a] = next(k for k in sorted(range(-60, 61), key=lambda k: (abs(k), k > 0 if bas else k < 0)) if all(abs(k - v) >= 1 for v, _ in autres))
    if not rang: return None, 0
    # chaque sommet avance le long de la normale de son pan ; les faces voisines de la même pièce suivent, sans fente
    bouge = {}
    som = defaultdict(lambda: np.zeros(3)); touche = np.flatnonzero(np.isin(pan, list(rang)))
    for f in touche:
        for j in w[f]: som[(piece[f], j, pan[f])] += n[f] * ar[f]
    for (c, j, h), q in sorted(som.items(), key=lambda t: -abs(rang[t[0][2]])):
        l = np.linalg.norm(q)
        if l < 1e-20: continue
        q = q / l; u = bouge.setdefault((c, j), np.zeros(3)); u += (pas * rang[h] - u @ q) * q
    D = np.zeros_like(V); pieces = {c for c, _ in bouge}
    for f in np.flatnonzero(np.isin(piece, list(pieces))):
        for i in F[f]:
            u = bouge.get((piece[f], W[i]))
            if u is not None: D[i] = u
    D *= np.minimum(1, pas * 6 / (np.linalg.norm(D, axis=1) + 1e-20))[:, None]
    return D, len(rang)
def pieces(objets, tours=4):
    """Avant la cuisson : les mêmes écarts, sur les pièces de l'atelier, repris tant qu'un déplacement en crée d'autres."""
    t = []
    while len(t) < tours and (not t or t[-1]): t.append(_pieces(objets))
    return t
def _pieces(objets):
    V, F, G, d, noms = [], [], [], 0, {}; bpy.context.view_layer.update()
    for o in objets: me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); m = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]); F.append(f.reshape(-1, 3) + d); d += len(me.vertices); G.append(np.full(len(f) // 3, noms.setdefault(me.materials[0].name, len(noms))))
    D, n = ecarts(np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(G)); d = 0
    for o, v in zip(objets, V):
        if n: m = np.linalg.inv(np.array(o.matrix_world)[:3, :3]); q = np.empty(len(v) * 3, np.float32); o.data.vertices.foreach_get('co', q); q += (D[d:d + len(v)] @ m.T).ravel().astype(np.float32); o.data.vertices.foreach_set('co', q); o.data.update()
        d += len(v)
    return n
def decoller(p, dire=True):
    b, g, bin_ = lire(p); blocs, V, F, G, d = [], [], [], [], 0
    for i, m in reperes(g).items():
        if 'mesh' not in g['nodes'][i] or 'skin' in g['nodes'][i]: continue
        for q in g['meshes'][g['nodes'][i]['mesh']]['primitives']:
            k = q['attributes']['POSITION']; v = tableau(b, g, bin_, k, 3).reshape(-1, 3); f = tableau(b, g, bin_, q['indices'], 1).reshape(-1, 3).astype(int); blocs.append((k, d, len(v), m)); V.append(v @ m[:3, :3].T + m[:3, 3]); F.append(f + d); G.append(np.full(len(f), q.get('material', -1))); d += len(v)
    D, n = ecarts(np.concatenate(V).astype(float), np.concatenate(F), np.concatenate(G))
    if not n: return 0
    for k_, d0, m_, m in blocs:
        v = tableau(b, g, bin_, k_, 3).reshape(-1, 3); v += (D[d0:d0 + m_] @ np.linalg.inv(m[:3, :3]).T).astype(np.float32); g['accessors'][k_]['min'], g['accessors'][k_]['max'] = v.min(0).tolist(), v.max(0).tolist()
    corps = bytes(b[bin_ - 8:]); t = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4)
    with open(p + '.tmp', 'wb') as o: o.write(b'glTF' + struct.pack('<III', 2, 20 + len(t) + len(corps), len(t)) + b'JSON' + t + corps)
    os.replace(p + '.tmp', p); return n
if __name__ == '__main__':
    for p in sys.argv[1:]: print(os.path.basename(p)[:-4], decoller(p), 'pans déplacés', flush=True)
