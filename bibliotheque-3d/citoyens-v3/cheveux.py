"""Les cheveux longs en mouvement : traversent-ils le corps ou le sol ? python cheveux.py fichier.blend jeu [durée] [pas]
Pour chaque instant : la plus grande profondeur des cheveux dans le corps (et du corps dans les cheveux), et leur point le plus bas."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, bouge, joue3; from mathutils import Vector; from mathutils.bvhtree import BVHTree
f, jeu = sys.argv[1:3]; dur, pas = (float(x) for x in (sys.argv[3:] + ['7', '.1'][len(sys.argv) - 3:])[:2]); bpy.ops.wm.read_factory_settings(use_empty=True); A = bouge.charger(f); J = getattr(joue3, jeu); n0 = 25; dt = 1 / 25; N = int(dur / dt)
B = A.jouer([J(max(i, 0) * dt) for i in range(-n0, N)], dt)[n0:]
ob = {o.name: o for o in A.a.children_recursive if o.type == 'MESH'}; corps = [n for n in ob if n.split('.')[0].rstrip('RL') in ('blouse', 'gilet', 'pantalon', 'manche', 'avbras', 'main', 'semelle', 'sab')]
def mesh(n, dg): e = ob[n].evaluated_get(dg); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', v); m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'i'); m.loop_triangles.foreach_get('vertices', t); v = v.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); e.to_mesh_clear(); return v, t.reshape(-1, 3)
def dedans(p, T):
    """Dedans si un rayon coupe la surface un nombre impair de fois, pour deux directions sur trois."""
    k = 0
    for d in (Vector((.31, .22, .92)), Vector((-.85, .40, .34)), Vector((.15, -.93, -.33))):
        q = p.copy(); c = 0
        while c < 40:
            h = T.ray_cast(q, d)[0]
            if h is None: break
            c += 1; q = h + d * 1e-5
        k += c % 2
    return k > 1
def prof(v, T):
    d = 0.
    for p in v:
        p = Vector(p.tolist()); c, n, _, l = T.find_nearest(p, .3)
        if c is not None and l > max(d, .008) and (p - c) @ n < 0 and dedans(p, T): d = l
    return d
bilan = {}; bas = 9
for i in range(0, N, max(1, round(pas / dt))):
    A.poser(B[i]); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hv, ht = mesh('chevelure', dg); TH = BVHTree.FromPolygons(hv.tolist(), ht.tolist()); z = hv[:, 2].min(); bas = min(bas, z); L = []
    for n in corps:
        v, t = mesh(n, dg); lo, hi = v.min(0) - .01, v.max(0) + .01; h = hv[((hv > lo) & (hv < hi)).all(1)][::4]; d = max(prof(h, BVHTree.FromPolygons(v.tolist(), t.tolist())) if len(h) else 0, prof(v[::12], TH))
        if d > .008: L.append(f'{n} {d * 1000:.0f}'); bilan[n] = max(bilan.get(n, (0, 0)), (d, i * dt))
    print(f'{i * dt:.1f}s bas {z * 100:.0f} cm', ' '.join(L), flush=True)
print('BILAN bas', round(bas * 100), 'cm ;', {n: (round(d * 1000), round(t, 1)) for n, (d, t) in bilan.items()})
