"""Contrôle qualité d'un personnage avant de le montrer : un tour complet, la tête sous tous les angles, et la chasse aux pièces qui flottent.
python controle.py fichier.blend nom module_de_jeu sortie.jpg [instant] [module_de_fabrication pour ASSISES]"""
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import bpy, bouge, importlib; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from PIL import Image
f, nom, jeu, sortie = sys.argv[1:5]; t0 = float(sys.argv[5]) if len(sys.argv) > 5 else .5
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = bouge.charger(f); J = getattr(importlib.import_module(jeu), nom); A.poser(A.jouer([J(t0 - .8 + i * .08) for i in range(11)], .08)[-1]); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); M = {}
for o in A.a.children_recursive:
    if o.type == 'MESH': e = o.evaluated_get(dg); m = e.to_mesh(); M[o.name] = ([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons])
T = {n: BVHTree.FromPolygons(v, p) for n, (v, p) in M.items() if p}
def ecart(n, m):
    """Distance de chaque point de n à la surface de m ; 0 quand il est dedans."""
    d = []
    for v in M[n][0][::max(1, len(M[n][0]) // 1500)]: c, nn, _, l = T[m].find_nearest(v); d.append(0. if (v - c) @ nn < 0 else l)
    return np.array(d)
for n in T:      # une pièce doit toucher au moins une autre pièce (ou la contenir)
    dm = min((min(ecart(n, m).min(), ecart(m, n).min()) for m in T if m != n), default=9)
    if dm > .002 and 'eclat' not in n: print(f'  FLOTTE {nom}/{n} : {dm * 1000:.0f} mm')
ass = getattr(importlib.import_module(sys.argv[6]), 'ASSISES', {}).get(nom, []) if len(sys.argv) > 6 else []
for n, m in ass:
    v = np.array([tuple(x) for x in M[n][0][::max(1, len(M[n][0]) // 1500)]]); c = v.mean(0); th = np.arctan2(v[:, 0] - c[0], v[:, 1] - c[1]); d = ecart(n, m)[:len(v)]; sec = [d[np.abs((th - a + np.pi) % (2 * np.pi) - np.pi) < .4].min(initial=9) for a in np.arange(8) * np.pi / 4]; print(f'  assise {n} sur {m} : pire écart {max(sec) * 1000:.0f} mm' + ('  MAUVAIS' if max(sec) > .012 else ''))
V_ = np.array([tuple(x) for v, _ in M.values() for x in v]); lo, hi = V_.min(0), V_.max(0); print(f'  {nom} : {hi[2] - lo[2]:.2f} m de haut, point le plus bas {lo[2] * 1000:.0f} mm')
tt = np.array([tuple(x) for n, (v, _) in M.items() if n.split('.')[0] == 'tete' for x in v]); ct = Vector(((tt.min(0) + tt.max(0)) / 2).tolist()); ht = hi[2] - tt[:, 2].min()
W = 380; s.render.engine = 'CYCLES'; s.cycles.samples = 10; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FILS', 2)); s.render.resolution_x, s.render.resolution_y = W, W * 5 // 4; s.view_settings.view_transform = 'AgX'; s.render.use_persistent_data = True
w = bpy.data.worlds.new('w'); s.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .44, .46, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
bpy.ops.mesh.primitive_plane_add(size=30); L = bpy.data.lights.new('l', 'AREA'); L.energy = 170; L.size = 1.4; l = bpy.data.objects.new('l', L); s.collection.objects.link(l); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
I = []; c = Vector(((lo + hi) / 2).tolist()); H = max(hi[2] - lo[2], (hi[:2] - lo[:2]).max() * 1.25) * 1.1; HT = max(ht, tt[:, 0].ptp() if hasattr(tt[:, 0], 'ptp') else np.ptp(tt[:, 0])) * 1.25
for q, h, lace, haut in [(c, H, a, 8) for a in (0, 40, 90, 180, -90)] + [(Vector((ct[0], ct[1], (tt[:, 2].min() + hi[2]) / 2)), HT, a, e) for a, e in ((0, 4), (55, 4), (180, 10), (-90, 4), (20, 65))]:
    a, e = np.radians(lace), np.radians(haut); d = Vector((np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))); cam.location = q + d * 5; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = h; l.location = q + Vector((np.sin(a - .7) * 2.6, -np.cos(a - .7) * 2.6, 2.2)); l.rotation_euler = (l.location - q).to_track_quat('Z', 'Y').to_euler(); s.render.filepath = f'/tmp/_qc_{nom}.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(s.render.filepath).convert('RGB'))
S = Image.new('RGB', (W * 5, W * 5 // 4 * 2)); [S.paste(x, (i % 5 * W, i // 5 * (W * 5 // 4))) for i, x in enumerate(I)]; S.save(sortie, quality=92)
