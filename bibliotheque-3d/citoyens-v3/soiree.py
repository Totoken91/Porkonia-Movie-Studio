"""« Le discours », petite scène à la taverne avec les neutres en fond, animée toutes les deux images (12,5 poses par seconde).
BIB=<dossier de bib_taverne.py> python soiree.py dossier_des_blend dossier_images [n° de départ] [un sur N] [largeur] [échantillons]     SEULES=30,85 : ces images-là seulement ; CONTROLE=1 : cherche les personnages qui se traversent, CONTROLE=decor : ceux qui traversent un mur ou un meuble"""
import sys, os
D, OUT, K0, KN, W, N = (sys.argv[1:] + ['0', '1', '960', '14'][len(sys.argv) - 3:])[:6]; K0, KN = int(K0), int(KN); ICI = os.path.dirname(os.path.abspath(__file__))
import bpy; sys.path.insert(0, ICI); import bouge, joue_soiree as J
from mathutils import Vector
dt = .08; NT = round(J.DUREE / dt) + 1; pre = 12
if os.environ.get('CONTROLE'): bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
if os.environ.get('CONTROLE') != '1': sys.path.insert(0, os.environ.get('BIB') or ICI + '/..'); import charger, decor_soiree; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; decor_soiree.monter(charger); cam = decor_soiree.reglages(s, int(W), int(N)); DECOR = [o for o in s.objects if o.type == 'MESH']
ACT = {n: bouge.charger(f'{D}/{n}.blend') for n in J.ACTEURS}
def place(p, k): return dict(p, ou=tuple(v / k for v in p['ou']))      # les neutres ont chacun leur taille : l'échelle du squelette rétrécirait aussi leur place
POSES = {n: A.jouer([place(J.ACTEURS[n](max(k, 0) * dt), A.a.scale[0]) for k in range(-pre, NT)], dt)[pre:] for n, A in ACT.items()}
if os.environ.get('CONTROLE'):
    import numpy as np; from mathutils.bvhtree import BVHTree
    trouve = {}; hors = lambda n, T: (n == 'serveur_objets' and not (5.2 < T < 7.7 or T > 11.0)) or (n == 'passant' and T > 4.7)
    def points(objets, dg):
        V, F, b = [], [], 0
        for o in objets:
            if o.type != 'MESH': continue
            m = o.evaluated_get(dg).data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); m.calc_loop_triangles(); f = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', f); F.append(f.reshape(-1, 3) + b); b += len(m.vertices)
        return np.concatenate(V), np.concatenate(F)
    def arbre(p, lo, hi): V, F = p; ok = ((V > lo - .01) & (V < hi + .01)).all(1); F = F[ok[F].any(1)]; u, r = np.unique(F, return_inverse=True); return BVHTree.FromPolygons(V[u].tolist(), r.reshape(-1, 3).tolist()) if len(F) else None      # seulement ce qui est dans la zone commune
    decor = os.environ['CONTROLE'] == 'decor'
    if decor: bpy.context.view_layer.update(); D_ = [(o.name, *points([o], bpy.context.evaluated_depsgraph_get())) for o in DECOR if 'dalles' not in o.name]; D_ = [(n, (v, f), v.min(0), v.max(0)) for n, v, f in D_]
    for k in range(0, NT, 6 if decor else 3):
        T = k * dt; L = [n for n in ACT if not hors(n, T)]
        for n in L: ACT[n].poser(POSES[n][k])
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = {n: points(ACT[n].a.children_recursive, dg) for n in L}; B = {n: (v.min(0), v.max(0)) for n, (v, _) in G.items()}
        for n, g, l, h in D_ if decor else ():
            for a in L:
                lo, hi = np.maximum(B[a][0], l), np.minimum(B[a][1], h)
                if (lo < hi).all():
                    p, q = arbre(G[a], lo, hi), arbre(g, lo, hi); r = len(p.overlap(q)) if p and q else 0
                    if r: trouve.setdefault((n, a), []).append((round(T, 2), r))
        for a in range(0 if decor else len(L)):
            for b in range(a):
                lo, hi = np.maximum(B[L[a]][0], B[L[b]][0]), np.minimum(B[L[a]][1], B[L[b]][1])
                if (lo < hi).all():
                    p, q = arbre(G[L[a]], lo, hi), arbre(G[L[b]], lo, hi); r = len(p.overlap(q)) if p and q else 0
                    if r: trouve.setdefault((L[b], L[a]), []).append((round(T, 2), r))
    print('SE TRAVERSENT', *([f'{k} {v}' for k, v in trouve.items()] or ['rien']), sep='\n'); sys.exit()
s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.render.use_persistent_data = True; s.render.image_settings.compression = 15; cam.data.dof.aperture_fstop = 7; s.render.threads_mode = 'FIXED'; s.render.threads = max(1, 4 // KN)
os.makedirs(OUT, exist_ok=True); num = 0; S_ = os.environ.get('SEULES', '').split(',')
for t0, d, absents, c in J.PLANS:
    for n, A in ACT.items():
        for o in A.a.children_recursive: o.hide_render = n in absents
    for i in range(round(d / dt)):
        q = f'{OUT}/{num:04d}.png'; num += 1
        if (num - 1) % KN != K0 or os.path.exists(q) or (S_ != [''] and str(num - 1) not in S_): continue
        for n, A in ACT.items():
            if n not in absents: A.poser(POSES[n][round(t0 / dt) + i])
        p, v, f = c(i * dt); p, v = Vector(p), Vector(v); cam.location = p; cam.rotation_euler = (v - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (v - p).length - .15; s.cycles.seed = num; s.render.filepath = os.path.abspath(q); bpy.ops.render.render(write_still=True)
print('images', num)
