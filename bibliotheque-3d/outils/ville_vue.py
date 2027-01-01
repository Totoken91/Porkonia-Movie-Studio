"""Une image de Couennefort entière, à partir du plan de ville.py et du paquet de pièces allégées (scene_paquet.mjs, version -brut).
python ville_vue.py plan.json paquet-brut.glb image.jpg x,y,z,tx,ty,tz,focale [largeur] [échantillons]
RESTE=reste.glb : la campagne.   MASSE=1 : chaque pièce devient une boîte (DIMS : dimensions des pièces).   PRES=60 : en deçà, la version proche.   HEURE=soir|jour|nuit   FORMAT=16/9"""
import bpy, sys, os, json, math, time, numpy as np, resource
from mathutils import Matrix, Vector
plan, paquet, sortie, cam = sys.argv[1:5]; larg, spp = int((sys.argv[5:] or [1280])[0]), int((sys.argv[6:] or [48])[0]); E = os.environ; t0 = time.time(); S = json.load(open(plan)); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def dit(*a): print('   ', round(time.time() - t0), 's', *a, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'Mo', flush=True)
cx, cy, cz, tx, ty, tz, fo = map(float, cam.split(',')); O = Vector((cx, cy, cz)); MASSE = E.get('MASSE'); PRES = float(E.get('PRES', 45)); D = json.load(open(E['DIMS'])) if E.get('DIMS') else {}; HEURE = E.get('HEURE', 'soir')
def lire(f):
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in avant]
# --- les pièces : une collection proche et une lointaine chacune
P = {}
if not MASSE:
    N = [o for f in paquet.split(',') for o in lire(f)]; bpy.context.view_layer.update()
    for o in N:
        if o.type != 'MESH': continue
        r = o
        while r.parent and not r.name.startswith(('piece:', 'loin:')): r = r.parent
        g, n = r.name.split(':', 1); n = n.split('.')[0]; P.setdefault((g, n), []).append((o.data, o.matrix_world.copy()))
    for o in N: bpy.data.objects.remove(o)
    dit('paquet', len(P))
def teinter(m):      # la couleur de l'objet multiplie celle de la matière
    T = m.node_tree; b = next((n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b or m.get('teinte'): return
    m['teinte'] = 1; q = b.inputs['Base Color']; i = T.nodes.new('ShaderNodeObjectInfo'); x = T.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.clamp_result = False
    if q.is_linked: T.links.new(q.links[0].from_socket, x.inputs[6])
    else: x.inputs[6].default_value = q.default_value
    T.links.new(i.outputs['Color'], x.inputs[7]); T.links.new(x.outputs[2], q)
    e = b.inputs['Emission Strength']
    if b.inputs['Emission Color'].is_linked or max(b.inputs['Emission Color'].default_value[:3]) > 0: e.default_value = min(e.default_value, float(E.get('LUEUR', 1.6))) if b.inputs['Emission Color'].is_linked else min(e.default_value, 9)
for m in bpy.data.materials: m.node_tree and teinter(m)
def cube(n):
    d = D.get(n, {'dim': (1, 1, 1), 'bas': (-.5, -.5, 0)}); a = d['bas']; b = [u + v for u, v in zip(a, d['dim'])]; m = bpy.data.meshes.new(n); m.from_pydata([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return m
if MASSE:
    import hashlib; C_ = {'brique': (.25, .09, .06), 'crepi': (.5, .43, .32), 'facade': (.33, .32, .29), 'toit-plat': (.12, .12, .11), 'toit-tuiles': (.3, .12, .07), 'toit-zinc': (.25, .27, .29), 'houblon': (.12, .20, .04), 'bac-houblon': (.14, .2, .05), 'chene': (.05, .09, .02), 'tilleul': (.06, .1, .02), 'haie': (.05, .09, .02), 'cuve': (.5, .5, .5), 'citerne': (.3, .12, .05), 'grande': (.5, .5, .48), 'sol': (.12, .115, .10), 'mur-de': (.2, .18, .15), 'coursive': (.12, .13, .14), 'escalier': (.1, .1, .1), 'corde': (.6, .6, .6)}
    for n in S['pieces']: m = bpy.data.materials.new(n); m.use_nodes = True; c = next((v for k, v in C_.items() if n.startswith(k)), (.2, .2, .2)); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); q = cube(n); q.materials.append(m); P[('piece', n)] = [(q, Matrix())]
L_ = sc.collection; n = 0; I = np.array([i[1:13] for i in S['inst']]); pos = I[:, [3, 7, 11]]; dist = np.linalg.norm(pos - np.array(O), axis=1); v = np.array([tx - cx, ty - cy, tz - cz]); v /= np.linalg.norm(v); dev = (pos - np.array(O)) @ v
CAMP = {'chene', 'tilleul-rond', 'arbre-roux', 'buisson', 'sapin', 'peuplier', 'haie', 'reste'}
for i, d, k in zip(S['inst'], dist, dev):
    nom = S['pieces'][i[0]]
    if k < -45 and nom not in ('reste',): continue      # derrière l'appareil, rien à montrer
    l = P.get(('piece', nom) if d < PRES or ('loin', nom) not in P else ('loin', nom))
    if not l: continue
    M = Matrix((i[1:5], i[5:9], i[9:13], (0, 0, 0, 1)))
    for me, w in l:
        o = bpy.data.objects.new(nom, me); o.matrix_world = M @ w; o.color = (*i[13], 1) if len(i) > 13 and i[13] else (1, 1, 1, 1); L_.objects.link(o); n += 1
dit(n, 'objets')
if E.get('RESTE'): [None for o in lire(E['RESTE'])]; dit('campagne')
LU = sorted(S['lampes'], key=lambda l: math.dist((l['m'][0][3], l['m'][1][3], l['m'][2][3]), O)); kl = {'soir': 1.0, 'nuit': 1.3, 'jour': .25}[HEURE]
if not MASSE or E.get('LAMPES'):
    for l in LU[:int(E.get('NL', 400))]:
        d = bpy.data.lights.new('l', l['t']); d.energy = l['w'] * kl; d.color = l['c']; d.shadow_soft_size = max(.05, l['r']); o = bpy.data.objects.new('l', d); o.matrix_world = Matrix(l['m']); L_.objects.link(o)
        if l['t'] == 'AREA': d.shape = 'RECTANGLE'; d.size, d.size_y = l['s']
# --- le ciel
w = bpy.data.worlds.new('ciel'); sc.world = w; w.use_nodes = True; T = w.node_tree; T.nodes.clear(); ou = T.nodes.new('ShaderNodeOutputWorld'); co = T.nodes.new('ShaderNodeTexCoord'); se = T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(co.outputs['Generated'], se.inputs[0]); ra = T.nodes.new('ShaderNodeValToRGB'); mr = T.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .9; T.links.new(se.outputs[2], mr.inputs[0]); T.links.new(mr.outputs[0], ra.inputs[0])
CI = {'soir': [(0, (.40, .385, .40)), (.10, (.43, .40, .41)), (.32, (.27, .31, .39)), (1, (.12, .165, .25))], 'jour': [(0, (.62, .66, .70)), (.15, (.66, .69, .72)), (.5, (.52, .58, .66)), (1, (.38, .47, .60))], 'nuit': [(0, (.035, .04, .06)), (.2, (.03, .037, .06)), (1, (.010, .015, .03))]}[HEURE]; e_ = ra.color_ramp.elements; e_[0].position, e_[0].color = CI[0][0], (*CI[0][1], 1); e_[1].position, e_[1].color = CI[-1][0], (*CI[-1][1], 1)
for p, c in CI[1:-1]: q = e_.new(p); q.color = (*c, 1)
mp = T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 6); T.links.new(co.outputs['Generated'], mp.inputs[0]); no = T.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .56; T.links.new(mp.outputs[0], no.inputs['Vector']); m2 = T.nodes.new('ShaderNodeMapRange'); [m2.inputs.__getitem__(j).__setattr__('default_value', x) for j, x in ((1, .36), (2, .66), (3, .70), (4, 1.22))]; T.links.new(no.outputs[0], m2.inputs[0]); mu = T.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; T.links.new(ra.outputs[0], mu.inputs[0]); T.links.new(m2.outputs[0], mu.inputs['Scale']); bg = T.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = float(E.get('CIEL', .75 if HEURE == 'jour' else 1)); T.links.new(mu.outputs[0], bg.inputs[0]); T.links.new(bg.outputs[0], ou.inputs[0])
if HEURE != 'nuit': s = bpy.data.lights.new('s', 'SUN'); s.angle = math.radians(9 if HEURE == 'soir' else 3); s.energy = {'soir': .55, 'jour': 4.2}[HEURE]; s.color = {'soir': (1, .72, .50), 'jour': (1, .93, .82)}[HEURE]; o = bpy.data.objects.new('s', s); az = math.radians(float(E.get('SOLEIL', 235))); el = math.radians(16 if HEURE == 'soir' else 42); o.rotation_euler = Vector((-math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler(); L_.objects.link(o)
c = bpy.data.cameras.new('c'); c.lens = fo; c.clip_end = 9000; c.clip_start = .05; o = bpy.data.objects.new('c', c); L_.objects.link(o); o.location = O; o.rotation_euler = (Vector((tx, ty, tz)) - O).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
r = sc.render; r.engine = 'CYCLES'; y = sc.cycles; y.samples = spp; y.use_denoising = True; y.max_bounces = 5; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 4; y.use_light_tree = True; a, b = map(float, E.get('FORMAT', '4/3').split('/')); r.resolution_x = larg; r.resolution_y = int(larg * b / a); r.use_persistent_data = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(E.get('EXPO', .7)); 
# la brume : chaque matière s'efface vers la couleur de l'air, d'après la distance à l'appareil
air = {'soir': (.36, .355, .385), 'jour': (.58, .63, .69), 'nuit': (.03, .036, .055)}[HEURE]; BR = float(E.get('BRUME', 1500))
for m in bpy.data.materials:
    if not m.node_tree: continue
    T = m.node_tree; ou = next((n for n in T.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if not ou or not ou.inputs[0].is_linked: continue
    c_ = T.nodes.new('ShaderNodeCameraData'); q = T.nodes.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = -BR; T.links.new(c_.outputs['View Distance'], q.inputs[0]); x = T.nodes.new('ShaderNodeMath'); x.operation = 'EXPONENT'; T.links.new(q.outputs[0], x.inputs[0]); u = T.nodes.new('ShaderNodeMath'); u.operation = 'SUBTRACT'; u.inputs[0].default_value = 1; T.links.new(x.outputs[0], u.inputs[1]); lp = T.nodes.new('ShaderNodeLightPath'); k_ = T.nodes.new('ShaderNodeMath'); k_.operation = 'MULTIPLY'; T.links.new(u.outputs[0], k_.inputs[0]); T.links.new(lp.outputs['Is Camera Ray'], k_.inputs[1]); em = T.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*air, 1); mx = T.nodes.new('ShaderNodeMixShader'); T.links.new(k_.outputs[0], mx.inputs[0]); T.links.new(ou.inputs[0].links[0].from_socket, mx.inputs[1]); T.links.new(em.outputs[0], mx.inputs[2]); T.links.new(mx.outputs[0], ou.inputs[0])
r.image_settings.file_format = 'JPEG' if sortie.endswith('jpg') else 'PNG'; r.image_settings.quality = 92; r.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True); dit('rendu')
