"""La Halle repliée, d'après la photo de Porkopédia.   python salle_repliee.py <dossier des .glb | proc> <sortie.png> [ref|couloir|couvert|scene]
proc : les pièces sortent directement de repliee.py, sans cuisson. Trame : piliers tous les 8 m en x et 6 m en y.
scene : une seule maille de 24 m sur 24, celle que La loupe répète sans fin."""
import bpy, sys, math, os, random
from mathutils import Vector, Matrix
D, S_, VUE = sys.argv[1].rstrip('/'), sys.argv[2], (sys.argv[3:] or ['ref'])[0]; PROC = D == 'proc'; C = {}; E = os.environ.get
if PROC: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import studio, charger, serie as Z, atelier as A, numpy as np; LI = Z.liste(); A.neuf(7)
else: bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; NB = [0]
def prend(n):
    if PROC: A.PIECES.clear(); A.R = np.random.default_rng(7); Z.FIN = Z.REGLAGES.get(n, {}).get('fin', 1.0); LI[n][0](); return list(A.PIECES)
    av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/{n}.glb'); return [o for o in bpy.data.objects if o not in av and o.type == 'MESH']
def pose(n, x=0, y=0, z=0, r=0, e=(1, 1, 1), rx=0):
    if n not in C:
        l = prend(n); bpy.context.view_layer.update(); M0 = bpy.data.collections.new(n); C[n] = M0
        for o in l: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; [c.objects.unlink(o) for c in list(o.users_collection)]; M0.objects.link(o)
    q = bpy.data.objects.new(n, None); q.instance_type = 'COLLECTION'; q.instance_collection = C[n]; q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Diagonal((*e, 1)); sc.collection.objects.link(q); NB[0] += 1; return q
# relevé : scene_tirer.py remplace pose() ici
RX, RY, Y0, HC, ZP, YP = 8, 6, 5.6, 2.40, 2.865, 1.20; PX = -3.22 if VUE == 'ref' else -4; PROF = int(E('PROF', 10)); rg = random.Random(3)
fx = lambda i: (PX if i == 0 else PX - RX + .2 if i == -1 else 4 + RX * (i - 1))      # file de piliers i : la photo serre un peu la première
def travee(i, j):      # la maille entre les files i et i+1, dont la rangée de piliers est à Y0 + 6 j
    a, b = fx(i), fx(i + 1); xm, k, y = (a + b) / 2, (b - a) / RX, Y0 + RY * j
    pose('halle-repliee-pilier', a, y, 0, 180 * ((i + j) % 2)); pose('halle-repliee-poteau', a, y, HC); pose('halle-repliee-entrait', xm, y, HC - .005, 180 * (j % 2), (k, 1, 1)); pose('halle-repliee-entrait', xm, y, 3.205, 180 * ((i + j) % 2), (k, .9, .95))
    pose('halle-repliee-entrait', a, y + RY / 2, HC + .225, 90, (.74, .95, 1)); pose('halle-repliee-panne', xm, y + YP, ZP, 0, (k, 1, 1)); pose('halle-repliee-toit', xm, y + YP, ZP + .285, 0, (k, 1, 1))
def neon(x, y, al=True, e=1.0):
    pose('fluo-etanche-allume' if al else 'fluo-etanche-eteint', x, y, HC - .105)
    if al:
        for s, w, z in ((0, 1, -.125), (math.pi, float(E('HAUT', 1.7)), -.22)): l = bpy.data.lights.new('n', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 1.42, (1.6 if s else .10); l.energy = NEON * e * w; l.color = (1, .96, .83); o = bpy.data.objects.new('n', l); o.location = (x, y - (1.0 if s else 0), HC + z); o.rotation_euler = (s, 0, 0); o.visible_camera = False; sc.collection.objects.link(o)
def place(x, y, r=0, ch=None, e=1, chaise=-.66, dx=0, tour=0, mis=True, ey=1, ec=1):
    pose('table-nappee', x, y, 0, r + (180 if rg.random() < .5 and ch is None else 0), (e, ey, 1)); mis and pose('couvert-dresse', x + dx, y - .06, .7488, r, (ec,) * 3); c = Vector((0, chaise, 0)); c.rotate(Matrix.Rotation(math.radians(r), 3, 'Z')); pose('chaise-de-cantine', x + c.x + dx, y + c.y, 0, r + tour)
NEON = float(E('NEON', 48)); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; c = cam.data; c.clip_start = .05; c.sensor_width = 36
def tirage(x, y): b = HC + .24; pose('fut-de-poutre', x - 2.42, y + .10, b); pose('vanne-de-fut', x - 2.18, y - .09, b, 0, (1.35,) * 3); pose('conduite-de-biere', x - 1.14, y - .06, b + .005, 0, (.806, 1.2, 1.2)); pose('bec-de-tirage', x + .02, y - .115, b + .03, 0, (1.35,) * 3)
def cellule(ox=0, oy=0):      # 24 m sur 24 : trois mailles sur quatre, soixante-six tables ; se raccorde à elle-même de tous les côtés
    global Y0
    y0 = Y0; Y0 = y0 + oy; rg.seed(11); n = 0
    for i in range(3):
        for j in range(4):
            a = -12 + 8 * i + ox; x, y, k = a + 4, Y0 + RY * j, 180 * ((i + j) % 2); pose('halle-repliee-pilier', a, y, 0, k); pose('halle-repliee-poteau', a, y, HC); pose('halle-repliee-entrait', x, y, HC - .005, 180 * (j % 2)); pose('halle-repliee-entrait', x, y, 3.205, k, (1, .9, .95)); pose('halle-repliee-entrait', a, y + RY / 2, HC + .225, 90 + k, (.74, .95, 1)); pose('halle-repliee-panne', x, y + YP, ZP); pose('halle-repliee-toit', x, y + YP, ZP + .285)
            neon(x, y - .1, (i, j) not in ((2, 2), (2, 3), (0, 3), (1, 1)))      # ici et là l'éclairage s'arrête, les tables continuent
    for a in range(6):
        for b in range(6): pose('tomettes-cirees' if (a + b) % 2 else 'tomettes-cirees-2', -10 + 4 * a + ox, Y0 - 1 + 4 * b, 0, 90 * ((a * 3 + b) % 4))
    for k in range(12):
        x = -12 + 2 * k + ox
        for y in ([3 + 6 * b for b in range(4)] if k % 4 == 0 else [-1 + 4 * b for b in range(6)]): n += 1; st = (k, round(y)) == (7, 7); place(x, Y0 + y, 0, None, 1, -.66, 0, 17 if n % 3 == 0 else 0, not st); st and (pose('assiette-ebrechee', x - .05, Y0 + y - .1, .7488), pose('verre-renverse', x + .27, Y0 + y + .12, .7488, 35))      # la chaise de travers revient toutes les trois tables
    tirage(ox, Y0); Y0 = y0; return n
n = 0
if VUE == 'ref':
    for j in range(-2, PROF):
        for i in range(-4, 4):
            if abs(i + .5) > 2 and j < 1: continue
            travee(i, j); y = Y0 + RY * j - .10
            if i == 0: j in (0, 1, 3, 5, 7, 9) and neon(-.20 + .12 * (j > 0), y)
            elif (i * 2 + j) % 3: neon((fx(i) + fx(i + 1)) / 2, y)
    for a in range(-8, 9):
        for b in range(-2, int(PROF * 1.5) + 1): (abs(a) < 4 or b > 0) and pose('tomettes-cirees' if (a + b) % 2 else 'tomettes-cirees-2', a * 4 - 2, b * 4, 0, 90 * ((a * 3 + b) % 4))
    place(-.47, 4.24, 0, 1, 1.15, -1.06, .05, ey=1.32, ec=1.16)      # la table du premier plan, telle que cadrée
    place(-.02, 9.02, 0, 1, 1, -1.0); place(-2.42, 10.35, 0, 1, 1.06, -.80); place(-4.55, 9.75, 0, 1, 1, -.85); place(2.15, 9.9, 0, 1, 1, -.8); place(-5.15, 4.75, 0, 1, 1, -.8)
    for col in range(-14, 15):
        x = 2 * col
        for y in ([13.2 + 4.2 * k for k in range(int(PROF * 1.4))] if col % 4 != 2 else [Y0 + 3 + RY * k for k in range(1, PROF)]):
            if abs(x) > 6 + y * .62 or y < 12: continue
            n += 1; place(x + (PX + 4 if x == -4 else 0), y, 0, None, 1, -.66, 0, 17 if (round(y / 2) + col) % 6 == 0 else rg.uniform(-2, 2))
    tirage(0, Y0)
else: n = sum(cellule(24 * a, 24 * b) for a in ((0,) if VUE == 'scene' else (-1, 0, 1)) for b in ((0,) if VUE == 'scene' else (-1, 0, 1) if VUE == 'couvert' else (-1, 0, 1, 2)))
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; g = W.node_tree.nodes['Background']; g.inputs[0].default_value = (1, .9, .7, 1); g.inputs[1].default_value = float(E('FOND', .15))
lp = W.node_tree.nodes.new('ShaderNodeLightPath'); mx = W.node_tree.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; W.node_tree.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); mx.inputs[1].default_value = -g.inputs[1].default_value; mx.inputs[2].default_value = g.inputs[1].default_value; W.node_tree.links.new(mx.outputs[0], g.inputs[1])
if VUE == 'ref': cam.location = (0, 0, 1.47); cam.rotation_euler = (math.radians(90 - .90), 0, math.radians(13.2)); c.lens = 36 * 1777 / 1448; FL = float(E('FLASH', 780))
elif VUE == 'couloir': cam.location = (1.05, .6, 1.45); cam.rotation_euler = (math.radians(89), 0, math.radians(3)); c.lens = 27; FL = 0
else: cam.location = (.25, 3.9 + 1.55, 1.18); cam.rotation_euler = (math.radians(66), 0, math.radians(12)); c.lens = 42; FL = 12 if VUE == 'couvert' else 0
f = bpy.data.lights.new('flash', 'AREA'); f.size = .6 if VUE == 'ref' else .07; f.energy = FL; f.color = (1, .94, .83); q = bpy.data.objects.new('flash', f); q.location = Vector(cam.location) + Vector((.05, 0, .11)) + (Vector((.05, -2.6, .12)) if VUE == 'ref' else Vector()); q.rotation_euler = cam.rotation_euler; q.visible_camera = False; sc.collection.objects.link(q)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1448, 1086; r.resolution_percentage = int(E('PC', 100)); y = sc.cycles; y.device = 'CPU'; y.samples = int(E('ECH', 48)); y.use_denoising = True; y.max_bounces = 14; y.diffuse_bounces = 4; y.transmission_bounces = 12; y.texture_limit_render = '2048'; y.sample_clamp_indirect = 4; y.use_light_tree = True; r.threads_mode = 'AUTO'
sc.view_settings.view_transform = E('VUEC', 'AgX'); sc.view_settings.look = E('LOOK', 'AgX - Base Contrast'); sc.view_settings.exposure = float(E('EXPO', .15)); r.filepath = S_; r.image_settings.file_format = 'PNG'
if E('MAT'):
    for m in bpy.data.materials:
        for n_ in (m.node_tree.nodes if m.use_nodes else []):
            if n_.type == 'BSDF_PRINCIPLED' and n_.inputs['Emission Strength'].default_value > 1: n_.inputs['Emission Strength'].default_value = float(E('MAT'))
print(NB[0], 'poses', n, 'tables', flush=True); bpy.ops.render.render(write_still=True)
