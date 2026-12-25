"""Gros plans d'une main et de ce qu'elle tient, sous six angles. python gros_plan.py fichier.blend nom module_de_jeu R|L sortie.jpg [instant] [cadre en m]"""
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import bpy, bouge, importlib; from mathutils import Vector; from PIL import Image
f, nom, jeu, cote, sortie = sys.argv[1:6]; t0 = float(sys.argv[6]) if len(sys.argv) > 6 else .5; H = float(sys.argv[7]) if len(sys.argv) > 7 else .55
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = bouge.charger(f); J = getattr(importlib.import_module(jeu), nom); A.poser(A.jouer([J(t0 - .8 + i * .08) for i in range(11)], .08)[-1]); bpy.context.view_layer.update()
b = A.a.pose.bones['main.' + cote]; c = A.a.matrix_world @ (b.head + (b.tail - b.head) * 1.3); W = 440
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.render.resolution_x = s.render.resolution_y = W; s.view_settings.view_transform = 'AgX'; s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FILS', 2))
w = bpy.data.worlds.new('w'); s.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .49, .5, 1); L = bpy.data.lights.new('l', 'AREA'); L.energy = 45; L.size = 1; l = bpy.data.objects.new('l', L); s.collection.objects.link(l); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = H; I = []
for a, e in ((0, 5), (45, 10), (-45, 10), (90, 5), (-90, 5), (180, 10)):
    a, e = np.radians(a), np.radians(e); d = Vector((np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))); cam.location = c + d * 3; cam.data.clip_start = 2.55 if abs(abs(a) - np.pi) < .1 or abs(abs(a) - np.pi / 2) < .1 else .1; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); l.location = c + d * 1.4 + Vector((-.6, 0, .9)); l.rotation_euler = (l.location - c).to_track_quat('Z', 'Y').to_euler(); s.render.filepath = f'/tmp/_gp_{nom}{cote}.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(s.render.filepath).convert('RGB'))
S = Image.new('RGB', (W * 3, W * 2)); [S.paste(x, (i % 3 * W, i // 3 * W)) for i, x in enumerate(I)]; S.save(sortie, quality=92)
