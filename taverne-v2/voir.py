"""Aperçu d'une pièce (.blend de travail ou .glb fini) : python voir.py fichier sortie.jpg [lacet,hauteur,zoom,cx,cy,cz ...]   (cx,cy,cz en fractions de la boîte)"""
import sys, os, math, bpy, numpy as np
from mathutils import Vector
from PIL import Image
f, out = sys.argv[1:3]; W = int(os.environ.get('LARG', 560)); vues = sys.argv[3:] or ['28,16,1,.5,.5,.5']
if f.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=f)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
S = bpy.context.scene; bpy.context.view_layer.update(); P = np.array([o.matrix_world @ Vector(c) for o in S.objects if o.type == 'MESH' for c in o.bound_box]); a, b = P.min(0), P.max(0); t = float(np.linalg.norm(b - a))
print(os.path.basename(f), 'x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % (a[0], b[0], a[1], b[1], a[2], b[2]), sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in S.objects if o.type == 'MESH'), 'tri', flush=True)
def lampe(d, w, s, c): l = bpy.data.lights.new('l', 'AREA'); l.energy = w * t * t; l.size = s * t; l.color = c; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); m = Vector((a + b) / 2); o.location = m + Vector(d) * t; o.rotation_euler = (m - o.location).to_track_quat('-Z', 'Y').to_euler()
lampe((-1.3, -1.0, 1.2), 55, .5, (1, .90, .78)); lampe((1.4, -.8, .3), 14, .8, (.75, .85, 1)); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .20, .22, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
S.render.engine = 'CYCLES'; S.cycles.samples = int(os.environ.get('SPP', 16)); S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = W; S.view_settings.view_transform = 'AgX'; k = bpy.data.cameras.new('c'); k.lens = 60; k.clip_start = .002; c = bpy.data.objects.new('c', k); S.collection.objects.link(c); S.camera = c; I = []
for v in vues:
    la, el, z, *q = map(float, v.split(',')); q = (q + [.5] * 3)[:3]; m = Vector(a + (b - a) * np.array(q)); la, el = math.radians(la), math.radians(el); c.location = m + Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el))) * t * 1.75 / z; c.rotation_euler = (m - c.location).to_track_quat('-Z', 'Y').to_euler(); p = f'/tmp/v_{os.getpid()}.png'; S.render.filepath = p; bpy.ops.render.render(write_still=True); I.append(Image.open(p).convert('RGB'))
J = Image.new('RGB', (W * len(I), W)); [J.paste(i, (k * W, 0)) for k, i in enumerate(I)]; J.save(out, quality=90)
