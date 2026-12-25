"""Cherche les surfaces ouvertes tournées vers l'intérieur : python envers.py noms…   (la cuisson les prendrait pour des faces cachées)"""
import sys, numpy as np, bpy, bmesh, atelier as A
from mathutils.bvhtree import BVHTree
def ouvertes():
    """Les pièces ouvertes, avec la part de rayons qui sortent devant et derrière."""
    V, F, base, P = [], [], 0, []
    for o in A.PIECES:
        m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); V.append(v); F.append(t + base); base += len(v)
        if np.linalg.det(M[:3, :3]) < 0: t = t[:, ::-1]
        e = np.sort(np.r_[t[:, :2], t[:, 1:], t[:, ::2]], 1); _, c = np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)
        if (c == 1).sum() > .002 * len(c) and len(t): P.append((o, v, t))
    V = np.concatenate(V); b = BVHTree.FromPolygons(V.tolist(), np.concatenate(F).tolist(), all_triangles=True); d = float(np.linalg.norm(np.ptp(V, axis=0))); g = np.random.default_rng(2); R = []
    for o, v, t in P:
        i = g.integers(0, len(t), min(90, len(t))); a, q, c = v[t[i, 0]], v[t[i, 1]], v[t[i, 2]]; n = np.cross(q - a, c - a); l = np.linalg.norm(n, axis=1); k = l > 1e-12; n = n[k] / l[k, None]; p = ((a + q + c) / 3)[k]; av = ar = 0
        for x, y in zip(p, n):
            for _ in range(3):
                r = g.normal(size=3); r /= np.linalg.norm(r); r = r if r @ y > 0 else -r; r = r + .3 * y; av += b.ray_cast(x + y * d * 1e-5, r, d * 2)[0] is None; ar += b.ray_cast(x - y * d * 1e-5, -r, d * 2)[0] is None
        N = max(1, 3 * len(p)); R.append((o, av / N, ar / N))
    return R
def redresser():
    """Retourne les surfaces ouvertes qui montrent leur dos."""
    for o, a, r in ouvertes():
        if r > .06 and r > a * 1.5: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); print('   retournée :', o.name, round(a, 2), round(r, 2), flush=True)
if __name__ == '__main__':
    import serie as Z; L = Z.liste()
    for n in sys.argv[1:]:
        try: Z.FIN = Z.REGLAGES.get(n, {}).get('fin', 1); A.neuf(7); L[n][0](); bpy.context.view_layer.update(); T = {}
        except Exception as x: print(n, 'RATÉ', x); continue
        for o, a, r in ouvertes():
            if r > .06 and r > a * 1.5: T.setdefault(o.name.split('.')[0], []).append((round(a, 2), round(r, 2)))
        print(n, {k: (len(v), v[0]) for k, v in T.items()}, flush=True)
