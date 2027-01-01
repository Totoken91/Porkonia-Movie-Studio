"""Une salle du Guichet Zéro montée avec les pièces de la bibliothèque.   python salle_zero.py <dossier des .glb> <sortie> [large|pres]"""
import bpy, sys, math, os
from mathutils import Vector, Matrix
D, S_, VUE = sys.argv[1].rstrip('/'), sys.argv[2], (sys.argv[3:] or ['large'])[0]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = {}
def pose(n, x=0, y=0, z=0, r=0):
    if n not in C:
        av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/{n}.glb'); C[n] = [o for o in bpy.data.objects if o not in av and o.type == 'MESH']; [setattr(o, 'parent', None) for o in []]
        for o in C[n]: o['m0'] = [v for l in o.matrix_world for v in l]; o.hide_render = True
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    for o in C[n]: q = bpy.data.objects.new(o.name, o.data); m = o['m0']; q.matrix_world = M @ Matrix([m[i:i + 4] for i in range(0, 16, 4)]); sc.collection.objects.link(q)
X = [-9, -5, -1, 3]; Y = [-6, -2, 2, 6, 10]
for i, x in enumerate(X):
    for j, y in enumerate(Y):
        k = (i * 3 + j * 2) % 5; pose('faux-plafond-vide-neon' if (i + j) % 2 == 1 else ('faux-plafond-taches' if k in (1, 2) else 'faux-plafond'), x, y, 2.5)
        if (i + j) % 2 == 1: pose('neon-eteint' if k == 4 else 'neon-allume', x, y - 2 + 2.5 * 2 / 3, 2.4985)
        for a in (-1, 1):
            for b in (-1, 1): pose(('moquette', 'moquette-humide', 'moquette-trempee', 'moquette-humide')[(i * 7 + j * 5 + a * 2 + b) % 4], x + a, y + b, 0, 90 * ((i + j + a) % 4))
pose('guichet-zero', 0, 1.0); pose('cloison-groins-humide', 2.5, 1.0); pose('cloison-groins-bout', -1.6, 1.4, 0, -90); pose('cloison-groins', -1.6, 2.9, 0, 90); pose('cloison-groins', 0, 2.7); pose('cloison-groins', 2, 2.7)      # le guichet et sa réserve
pose('machine-a-jetons', -.36, .96, .9605 + .042); pose('pile-de-jetons', .12, .93, 1.0025)
for x, y, r in ((-4.5, 3.5, 0), (-6.5, 6, 90), (-3, 8, 0), (-8.5, 1.5, 90), (-8, 9.5, 0)): pose('cloison-groins', x, y, 0, r); d = Vector((1.5, 0, 0)); d.rotate(Matrix.Rotation(math.radians(r), 3, 'Z')); pose('cloison-groins-bout', x + d.x, y + d.y, 0, r)
pose('pilier-groins', -3.4, 5.4); pose('pilier-groins', -5.6, -.6); pose('cloison-groins-passage', -7.5, 11.5)
for k in range(5): pose('cloison-groins' if k % 2 else 'cloison-groins-humide', 4.9, -4 + 2 * k, 0, 90); pose('cloison-groins', -9 + 2 * k, 11.9)
for k in range(3): pose('cloison-groins', 1 + 2 * k, 11.9)
for k in range(3): pose('cloison-groins', 4.9, 6 + 2 * k, 0, 90)
for k in range(8): pose('cloison-groins' if k % 3 else 'cloison-groins-humide', -10 + 2 * k, -7.9); k < 8 and pose('cloison-groins' if k % 4 else 'cloison-groins-humide', -10.9, -7 + 2 * k, 0, 90)      # et la pièce est fermée : on peut s'y promener
for k in (8, 9): pose('cloison-groins', -10.9, -7 + 2 * k, 0, 90)
pose('cloison-groins', 4.9, -6, 0, 90); pose('cloison-groins', 4.9, -7, 0, 90)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .52, .22, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .22
for o in list(sc.objects):
    if o.type == 'MESH':
        for m in o.data.materials:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value > 1: n.inputs['Emission Strength'].default_value = 20; n.inputs['Emission Color'].is_linked or setattr(n.inputs['Emission Color'], 'default_value', (1, .98, .62, 1))
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.clip_start = .02
a, b, l = {'large': ((-3.9, -3.3, 1.5), (-1.0, 1.6, 1.22), 27), 'pres': ((.17, .22, 1.34), (-.17, 1.0, 1.15), 25)}[VUE]; cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); c.lens = l
f = bpy.data.lights.new('flash', 'AREA'); f.size = .1; f.energy = {'large': 22, 'pres': 1.8}[VUE]; f.color = (1, .96, .85); q = bpy.data.objects.new('flash', f); q.location = Vector(a) + Vector((.1, 0, .14)); q.rotation_euler = cam.rotation_euler; sc.collection.objects.link(q)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1280, 960; r.resolution_percentage = int(os.environ.get('PC', 100)); y = sc.cycles; y.samples = int(os.environ.get('ECH', 48)); y.use_denoising = True; y.max_bounces = 7; y.texture_limit_render = '2048'; r.use_simplify = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', 1.1)); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; r.filepath = S_; bpy.ops.render.render(write_still=True)
