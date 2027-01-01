"""Les Quais superposés, d'après la photo de Porkopédia.   python salle_quais.py <dossier des .glb | proc> <sortie.png> [ref|gorge|face|scene]
La gorge va vers +y ; façade de gauche à x = -7,30 (sa rive à -5,70), façade de droite à x = 4,90, décalée de 1,60 m vers le haut. Une travée : 17,55 m ; un étage : 4,50 m.
scene : une seule travée d'un seul étage, des deux côtés, que La loupe répète dans les deux sens, et la passerelle, qui revient toutes les six travées et tous les six étages."""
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
XG, XD, TR, HE, LG, PT, DZ = -7.30, 4.90, 17.55, 4.50, 17.55 / 4, 17.55 / 6, 1.60; YG = 4.80; YD = YG + 13.4      # le pilier d'une travée est à s = 0
class Facade:
    def __init__(s, gauche, k=0, e=0): s.g, s.y0, s.z0 = gauche, (YG + TR * k if gauche else YD - TR * k), HE * e + (0 if gauche else DZ)
    def __call__(s, n, a, b=0, z=0, r=0, e=(1, 1, 1)): return pose(n, XG - b, s.y0 + a, s.z0 + z, 90 + r, e) if s.g else pose(n, XD + b, s.y0 - a, s.z0 + z, -90 + r, e)
C1, C2, C3 = .70 + LG / 2, .70 + LG * 1.5, [.70 + LG * 2 + PT * (i + .5) for i in range(3)]
def travee(f, garde=True, variante=0, veille=True):
    f('quai-mur-porte', C1); f('quai-porte', C1 + .30); f('quai-mur-baie', C2); f('quai-casiers', C2 - .36, .46, 0, 180 * (variante % 2)); f('quai-mur-porte-etroit', C3[0]); f('quai-porte-simple', C3[0]); f('quai-mur-baie-etroit', C3[1]); f('quai-casiers-hauts', C3[1] + .42, .50); f('quai-mur-porte-etroit', C3[2]); f('quai-porte-simple', C3[2])
    f('quai-veilleuse', C1 + .30, 0, 2.86); f('quai-veilleuse', C3[0], 0, 2.86); f('quai-veilleuse' if veille else 'quai-veilleuse-eteinte', C3[2], 0, 2.86)
    for i in range(4):
        a = LG * (i + .5); f('quai-dalle' if i % 2 else 'quai-dalle-2', a); f('quai-conduits', .70 + a, 0, 3.20); f('quai-butoir', .70 + a - .55, -1.605, -.27); f('quai-tuyau-biere', 2.70 + 14.65 / 4 * (i + .5), -.58, 3.60, 0, (14.65 / 15.08, 1, 1)); f('quai-suspente', 4.2 + 3.8 * i, -.58, 4.15)
        garde and f('quai-garde-corps', .35 + a)
    f('quai-tuyau-coude', 1.75, -.58, 3.60); f('quai-tuyau-montant', 17.90, -.58, 3.60); f('quai-console', 0); f('quai-descente', 9.72); f('quai-chaine', C2 - 2.02 + .02, 0, 0); f('quai-plaque-blanche', C3[0] + .98, 0, 1.55)
def garde_ouvert(f, c=13.515):      # le garde-corps d'un quai que la passerelle traverse, au milieu de c
    for a in (.35 + LG / 2, .35 + LG * 1.5): f('quai-garde-corps', a)
    f('quai-garde-corps-court', 9.125 + 1.3025); f('quai-garde-corps-court', 17.90 - 1.3025); f('quai-garde-corps-retour', c + 1.18); pose('quai-garde-corps-retour', XG + .0, 0, 0) if False else None; f('quai-garde-corps-retour', c - 1.18, 0, 0, 0, (-1, 1, 1))
def passerelle(y, z=0):
    for i in range(3): x = -5.70 + 3 * (i + .5); pose('quai-passerelle', x, y, z, 180 * (i % 2)); [pose('quai-rampe', x, y + s, z + .98, 180 * (s > 0)) for s in (-1, 1)]
if VUE in ('ref', 'gorge', 'face'):
    KM, EM = int(E('KM', 11)), int(E('EM', 13))
    for e in range(-EM, EM + 1):
        for k in range(-1, KM): abs(e) <= 3 + 2 * max(k, 0) and travee(Facade(1, k, e), (k, e) not in ((-1, 0), (0, 0)) if VUE == 'ref' else (k, e) != (0, 0), k + e)
        for k in range(-KM, 1): abs(e) <= 3 - 2 * k and travee(Facade(0, k, e), True, k + e)
if VUE == 'ref':
    f = Facade(1); [f('quai-garde-corps', -.88 + LG * (i + .5)) for i in range(-3, 5)]
    a = math.radians(-15); cx, cy = -.47, .89; pose('quai-rampe', cx, cy, .90, -15); pose('quai-passerelle', cx + math.sin(a) * 1.0, cy - math.cos(a) * 1.0, -.08, -15); pose('quai-passerelle', cx + math.sin(a) + 3 * math.cos(a), cy - math.cos(a) + 3 * math.sin(a), -.08, -15); pose('quai-rampe', cx + 3 * math.cos(a), cy + 3 * math.sin(a), .90, -15)
elif VUE == 'scene': travee(Facade(1), True, 0, False); travee(Facade(0), True, 1, False)
elif VUE == 'loin': travee(Facade(0), os.environ.get('GARDE') == '1', 0, False)
else: garde_ouvert(Facade(1)); passerelle(YG + 13.515)
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; g = W.node_tree.nodes['Background']; g.inputs[0].default_value = (1.0, .95, .82, 1); g.inputs[1].default_value = float(E('FOND', .055))
if VUE not in ('scene', 'loin'): v = W.node_tree.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value = (0, 0, 0, 1); v.inputs[1].default_value = float(E('NOIR', .012)); em = W.node_tree.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.92, 1, .76, 1); em.inputs[1].default_value = float(E('NOIR', .012)) * float(E('BRUME', .0045)); ad = W.node_tree.nodes.new('ShaderNodeAddShader'); W.node_tree.links.new(v.outputs[0], ad.inputs[0]); W.node_tree.links.new(em.outputs[0], ad.inputs[1]); W.node_tree.links.new(ad.outputs[0], W.node_tree.nodes['World Output'].inputs['Volume'])
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; c = cam.data; c.clip_start = .05; c.clip_end = 500; c.sensor_width = 36
if VUE == 'ref': cam.location = (0, 0, 1.63); cam.rotation_euler = (math.radians(90 - 6.1), 0, math.radians(23.5)); c.lens = 36 * 1300 / 1448; FL = float(E('FLASH', 48))
elif VUE == 'face': cam.location = (-5.9, YG + 13.5, 1.65); cam.rotation_euler = (math.radians(86), 0, math.radians(-72)); c.lens = 22; FL = 60
elif VUE == 'loin': c.type = 'ORTHO'; c.ortho_scale = TR; cam.location = (XD - 12, YD - TR / 2, DZ + HE / 2 - .35); cam.rotation_euler = (math.radians(90), 0, math.radians(-90)); FL = 0      # la façade à plat, pour sa version lointaine : quais_loin.py
else: cam.location = (-.2, YG + 4.6, 5.9); cam.rotation_euler = (math.radians(58), 0, math.radians(8)); c.lens = 20; FL = 120
if FL: f = bpy.data.lights.new('flash', 'AREA'); f.size = .05; f.energy = FL; f.color = (1, .95, .86); q = bpy.data.objects.new('flash', f); q.location = Vector(cam.location) + Vector((.06, .0, .13)); q.rotation_euler = cam.rotation_euler; q.visible_camera = False; sc.collection.objects.link(q)
if VUE == 'ref': f = bpy.data.lights.new('appoint', 'AREA'); f.size = 5; f.energy = float(E('FILL', 8500)); f.color = (1, .985, .95); q = bpy.data.objects.new('appoint', f); q.location = (-.5, -16, 4); q.rotation_euler = (math.radians(88), 0, math.radians(4)); q.visible_camera = False; sc.collection.objects.link(q)
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1448, 1086; r.resolution_percentage = int(E('PC', 100)); y = sc.cycles; y.device = 'CPU'; y.samples = int(E('ECH', 48)); y.use_denoising = True; y.max_bounces = 8; y.diffuse_bounces = 3; y.transmission_bounces = 8; y.volume_bounces = 0; y.texture_limit_render = '2048'; y.sample_clamp_indirect = 4; y.use_light_tree = True
sc.view_settings.view_transform = E('VUEC', 'Standard'); sc.view_settings.look = E('LOOK', 'None'); sc.view_settings.exposure = float(E('EXPO', 1.2)); r.filepath = S_; r.image_settings.file_format = 'PNG'
for m in bpy.data.materials:
    for n_ in (m.node_tree.nodes if m.use_nodes else []):
        if n_.type == 'BSDF_PRINCIPLED' and n_.inputs['Emission Strength'].default_value > 1:      # l'œil voit un tube orange, le mur reçoit toute sa lumière
            T = m.node_tree; lp = T.nodes.new('ShaderNodeLightPath'); mx = T.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; ma = T.nodes.new('ShaderNodeMath'); ma.operation = 'MAXIMUM'; T.links.new(lp.outputs['Is Camera Ray'], ma.inputs[0]); T.links.new(lp.outputs['Is Transmission Ray'], ma.inputs[1]); T.links.new(ma.outputs[0], mx.inputs[0]); ne = float(E('NEON', 22)); mx.inputs[1].default_value = float(E('VU', 1.1)) - ne; mx.inputs[2].default_value = ne; T.links.new(mx.outputs[0], n_.inputs['Emission Strength']); n_.inputs['Emission Color'].default_value = (1, .42, .06, 1)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.materials and all(m and m.name.split('|')[-1].startswith(('vitr', 'verre')) for m in o.data.materials): o.visible_shadow = o.visible_diffuse = o.visible_camera = False
print(NB[0], 'poses', flush=True); bpy.ops.render.render(write_still=True)
