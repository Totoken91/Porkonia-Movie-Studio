"""Couennefort vue du toit d'en face, montée avec les pièces de la bibliothèque :  python couennefort_vue.py image.png [largeur] [échantillons]
CAM=x,y,z,tx,ty,tz,focale : un autre point de vue.   BOITES=1 : volumes seuls, pour placer vite.   REF=1448 : le repère de l'image d'origine (fiche Couennefort de la Porkopédia)."""
import sys, os, math, random, time, json, glob, bpy, numpy as np, resource
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.environ.get('BIB') or os.path.join(ICI, '..'); sys.path[1:1] = [BIB, ICI]; import charger as C
sortie, larg, spp = (sys.argv[1:] + ['960', '24'][len(sys.argv) - 2:])[:3]; larg = int(larg); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = random.Random(5); R = np.random.default_rng(5); pi = math.pi
def dit(*a): print('   ', round(time.time() - t0), 's', *a, flush=True)
# pièces pas encore rangées dans la bibliothèque (atelier seulement)
if os.environ.get('NEUF'):
    for p in glob.glob(os.environ['NEUF'] + '/fiches/*.json'): f = json.load(open(p)); f['fichier'] = os.environ['NEUF'] + '/' + f['fichier']; C.catalogue().setdefault(f['nom'], f); f['nom'] in os.environ.get('FRAIS', '').split() and C.catalogue().update({f['nom']: f})
# ---------------------------------------------------------------- la caméra, et le passage d'un point de l'image d'origine au monde
HC = 28.0; FO = 1390.0; PENTE = math.radians(10.9)
def W(px, py, y):
    """Le point (x, z) de la scène qui tombe au pixel (px, py) de l'image d'origine, à la distance y."""
    u, v = (px - 724) / FO, (543 - py) / FO; d = Vector((u, math.cos(PENTE) + v * math.sin(PENTE), -math.sin(PENTE) + v * math.cos(PENTE))); k = y / d.y; return d.x * k, HC + d.z * k
# ---------------------------------------------------------------- poser
BO = bool(os.environ.get('BOITES')); _cube = {}; manque = set(); DIMS = json.load(open(os.environ['DIMS'])) if os.environ.get('DIMS') else {}
def boite(nom, pos, d, lacet):
    if nom not in _cube: m = bpy.data.meshes.new(nom); a, b, c = [x / 2 for x in d]; m.from_pydata([(x, y, z + c) for x in (-a, a) for y in (-b, b) for z in (-c, c)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); _cube[nom] = m
    o = bpy.data.objects.new(nom, _cube[nom]); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (0, 0, math.radians(lacet)); return o
# ce qui se voit à plus de 150 m : la part de triangles gardée, avec des textures de 512 points
LOIN = {**{n: .40 for n in ('chene', 'tilleul-rond', 'arbre-roux', 'peuplier', 'sapin', 'haie', 'buisson')}, **{n: .16 for n in ('maison-tuiles-blanche', 'maison-tuiles-bleue', 'fermette', 'maison-basse', 'grange', 'muret-moellons', 'balle-de-foin')}, 'eglise-bourg': .25}
def alleger(nom):
    """À la première lecture d'une pièce : textures réduites, et triangles aussi si elle reste au loin."""
    px = 512 if nom in LOIN else 2048; vu = set()
    for o in C._lire(nom)[0]:
        if o.type != 'MESH': continue
        for m in o.data.materials:
            for n in m.node_tree.nodes if m and m.node_tree else ():
                im = n.type == 'TEX_IMAGE' and n.image
                if im and im.name not in vu and max(im.size) > px and '/details/' not in im.filepath: vu.add(im.name); k = px / max(im.size); im.scale(int(im.size[0] * k), int(im.size[1] * k)); im.pack(); im.buffers_free()
        if nom in LOIN and len(o.data.polygons) > 3000:
            c = bpy.data.objects.new('x', o.data); sc.collection.objects.link(c); q = c.modifiers.new('d', 'DECIMATE'); q.ratio = LOIN[nom]; h = bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); a = o.data; o.data = h; bpy.data.objects.remove(c); bpy.data.meshes.remove(a)
def P(nom, pos, lacet=0, ech=1, **k):
    f = C.catalogue().get(nom)
    if f and not BO and nom not in C._lus: alleger(nom)
    if BO or not f:
        if not f: manque.add(nom)
        o = boite(nom, pos, f['dimensions'] if f else DIMS.get(nom, (1, 1, 1)), lacet); o.scale = (ech,) * 3 if not isinstance(ech, tuple) else ech; return o
    o = C.poser(nom, pos, lacet=lacet, ech=1, **k); o.scale = (ech,) * 3 if not isinstance(ech, tuple) else ech; return o
def Pm(nom, pos, X, Z, ech=(1, 1, 1)):      # orientée par ses axes x et z
    X, Z = Vector(X).normalized(), Vector(Z).normalized(); Y = Z.cross(X).normalized(); Z = X.cross(Y); o = P(nom, (0, 0, 0)); o.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix((X, Y, Z)).transposed().to_4x4() @ Matrix.Diagonal((*ech, 1)); return o
COUDE = {'calorifuge': .62, 'inox': .30, 'laiton': .20, 'rouille': .42}
def tuyau(fam, *pts, ech=1.0):
    """Une conduite d'un point à l'autre, coudes compris (angles droits)."""
    r = COUDE[fam] * ech; p = [Vector(q) for q in pts]; d = [(b - a).normalized() for a, b in zip(p, p[1:])]
    for i, (a, b) in enumerate(zip(p, p[1:])):
        u = a + d[i] * (r if i else 0); v = b - d[i] * (r if i < len(d) - 1 else 0); l = (v - u).length; n = max(1, round(l / (3 * ech))) if l > 1.8 * ech else 0; h = (0, 0, 1) if abs(d[i].z) < .5 else (0, -1, 0)
        if n: [Pm(f'tuyau-{fam}-long', u + d[i] * (l / n * j), d[i], h, (l / n / 3, ech, ech)) for j in range(n)]
        elif l > .02: Pm(f'tuyau-{fam}-court', u, d[i], h, (l, ech, ech))
        if i < len(d) - 1: Pm(f'tuyau-{fam}-coude', v, d[i], d[i + 1], (ech,) * 3)
def lampe(p, w, c=(1, .50, .16), r=.18): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p
SODIUM = (1, .40, .075)
def feu(p, w, c=SODIUM, r=.14):
    """Une lampe dont on voit l'ampoule : la lumière, et un globe éblouissant."""
    x, y, z = p; y -= .75; z -= .22; lampe((x, y - r * 1.8, z), w, c); m = bpy.data.materials.get(f'ampoule {c}') or bpy.data.materials.new(f'ampoule {c}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .42 + c[2] * .9, .06 + c[2] * 1.6, 1); b.inputs['Emission Strength'].default_value = 11
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 1.3, location=(x, y, z)); o = bpy.context.object; o.data.materials.append(m); o.visible_shadow = False; o['feu'] = min(1.2, max(.45, w / 900)); o['blanc'] = float(c[2] > .2)
def nappe(p, dim, w, c=(1, .62, .26), rot=(0, 0, 0)): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = dim; l.energy = w; l.color = c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = rot
class Repere:      # un coin de bâtiment : x le long de la façade, y vers l'intérieur
    def __init__(s, x, y, z=0, lacet=0): s.o = Vector((x, y, z)); s.l = lacet; a = math.radians(lacet); s.c, s.s = math.cos(a), math.sin(a)
    def __call__(s, x, y=0, z=0): return s.o + Vector((x * s.c - y * s.s, x * s.s + y * s.c, z))
    def pose(s, nom, x, y=0, z=0, lacet=0, ech=1, **k): return P(nom, s(x, y, z), lacet=s.l + lacet, ech=ech, **k)
PLEINS = ['facade-pleine', 'facade-pleine-2', 'facade-pleine']
SIG = {'.': None, 'p': 'facade-pleine', 'q': 'facade-pleine-2', 'f': 'facade-fenetre', 'F': 'facade-fenetre-allumee', 'd': 'facade-deux-fenetres', 'v': 'facade-verriere', 'L': 'facade-loggia', 'D': 'facade-porte', 'e': 'enduit-plein', 'x': 'enduit-descente', 'b': 'enduit-fenetre-bleue', 'w': 'enduit-fenetre', 'n': 'enduit-baie'}
def mur(r, rangs, z0=0, ex=1.0, ez=1.0, y=0):
    """rangs : du haut vers le bas, une lettre par module (voir SIG)."""
    for i, l in enumerate(reversed(rangs.split())):
        for j, s in enumerate(l):
            if SIG[s]: r.pose(SIG[s], (j + .5) * 4 * ex, y, z0 + i * 3.5 * ez, ech=(ex, 1, ez))
def bloc(x, y, z0, face, cote=None, lacet=0, ex=1.0, ez=1.0, gauche=None, toit=True, prof=None):
    """Un bâtiment : façade avant, côté droit, côté gauche, terrasse et couronnement."""
    r = Repere(x, y, 0, lacet); mur(r, face, z0, ex, ez); n = len(face.split()[0]); h = z0 + len(face.split()) * 3.5 * ez; l = n * 4 * ex; m = prof or (len((cote or gauche or 'pp').split()[0]))
    if cote: a = r(l); mur(Repere(a.x, a.y, 0, lacet + 90), cote, z0, 1, ez)
    if gauche: a = r(0, m * 4); mur(Repere(a.x, a.y, 0, lacet - 90), gauche, z0, 1, ez)
    if toit:
        for i in range(n):
            for j in range(m): r.pose('toit-plat', (i + .5) * 4 * ex, (j + .5) * 4, h - .02, lacet=90 * ((i + j) % 4) if ex == 1 else 0, ech=(ex, 1, 1))
            r.pose('corniche-beton', (i + .5) * 4 * ex, 0, h, ech=(ex, 1, .8))
        for j in range(m): r.pose('corniche-beton', l, (j + .5) * 4, h, lacet=90, ech=(1, 1, .8)); r.pose('corniche-beton', 0, (j + .5) * 4, h, lacet=-90, ech=(1, 1, .8))
    return r, h
def garde(r, a, b, y, z):      # une passerelle le long d'un mur
    n = max(1, round(abs(b - a) / 2)); [r.pose('passerelle', a + (b - a) * (i + .5) / n, y, z, ech=((b - a) / n / 2, 1, 1)) for i in range(n)]
O_ = Repere(0, 0)
exec(open(os.path.join(ICI, 'couennefort_plan.py'), encoding='utf-8').read())
# ---------------------------------------------------------------- le rendu
c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.lens = 36 * FO / 1448; c.clip_end = 9000; c.clip_start = .05; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, 0, HC); o.rotation_euler = (pi / 2 - PENTE, 0, 0); sc.camera = o; k = os.environ.get('CAM')
if k: x, y, z, a, b, d, f = map(float, k.split(',')); o.location = (x, y, z); o.rotation_euler = (Vector((a, b, d)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); c.lens = f
for im in list(bpy.data.images):
    if im.type == 'IMAGE' and max(im.size) > 2048: k = 2048 / max(im.size); im.scale(int(im.size[0] * k), int(im.size[1] * k)); im.pack(); im.buffers_free()
# le béton de Couennefort est plus crème que celui des modules, et sali par grandes taches qui passent d'un module à l'autre
def creme(m, c, var=.30):
    t = m.node_tree; N, L = t.nodes, t.links; b = next((x for x in N if x.type == 'BSDF_PRINCIPLED'), None); q = b and b.inputs['Base Color']
    if not q or not q.is_linked: return
    s = q.links[0].from_socket; ge = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, .35, .085); L.new(ge.outputs['Position'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .34; r.inputs[2].default_value = .66; r.inputs[3].default_value = 1 - var * 1.3; r.inputs[4].default_value = 1 + var * .7; L.new(n.outputs[0], r.inputs[0]); v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = c; L.new(r.outputs[0], v.inputs['Scale']); x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; L.new(s, x.inputs[0]); L.new(v.outputs[0], x.inputs[1]); L.new(x.outputs[0], q)
for objs, c in TEINTES:      # des copies de matières, teintées
    vu = {}
    for o in {q for x in objs for q in (x, *x.children_recursive) if q.type == 'MESH' and not q.name.startswith('toit-de-tole')}:
        for k, s in enumerate(o.material_slots):
            q = s.material
            if not q: continue
            if q.name not in vu: vu[q.name] = n = q.copy(); n.name = 'teinte ' + q.name; n['beton_fait'] = 1; creme(n, c, .30)
            s.link = 'OBJECT'; s.material = vu[q.name]
for m in list(bpy.data.materials):
    if m.get('beton_fait') or not m.node_tree: continue
    if m.name.startswith(('facade-', 'corniche', 'bandeau')) and '_pierre_' in m.name: creme(m, (1.70, 1.60, 1.33), .42); m['beton_fait'] = 1
    if m.name.startswith('enduit-') and '_pierre_' in m.name: creme(m, (1.02, 1.0, .87), .38); m['beton_fait'] = 1
bpy.context.view_layer.update()
if os.environ.get('GARDE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['GARDE'], compress=False)
dit('montée :', len(bpy.data.objects), 'objets,', sum(len(m.polygons) for m in bpy.data.meshes) // 1000, 'k faces, mémoire', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'Mo'); manque and print('   manquent :', *sorted(manque))
r = sc.render; r.engine = 'CYCLES'; r.use_simplify = True; y = sc.cycles; y.texture_limit_render = '2048'; y.samples = int(spp); y.use_denoising = True; y.denoising_prefilter = 'FAST'; y.debug_use_spatial_splits = False; y.max_bounces = 5; y.sample_clamp_indirect = 4; y.volume_bounces = 0; y.volume_step_rate = 4; r.resolution_x = larg; r.resolution_y = larg * 3 // 4; r.resolution_percentage = 100
if os.environ.get('BORD'): r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = map(float, os.environ['BORD'].split(','))      # un morceau de l'image seulement
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', .66)); r.filepath = os.path.abspath(sortie); r.image_settings.file_format = 'JPEG' if sortie.endswith('jpg') else 'PNG'; bpy.ops.render.render(write_still=True); dit('rendu')
# l'air du soir : une deuxième passe, sans lumière, mesure la distance ; le lointain bleuit d'autant
from bpy_extras.object_utils import world_to_camera_view
FEUX = [(*world_to_camera_view(sc, sc.camera, o.location), o['feu'], o['blanc']) for o in bpy.data.objects if 'feu' in o]
for im in list(bpy.data.images): bpy.data.images.remove(im)      # la place qu'elles tenaient
nb = bpy.data.materials.new('distance'); nb.use_nodes = True; t = nb.node_tree; t.nodes.clear(); cd = t.nodes.new('ShaderNodeCameraData'); mt = t.nodes.new('ShaderNodeMapRange'); mt.inputs[2].default_value = 6000; em = t.nodes.new('ShaderNodeEmission'); ou = t.nodes.new('ShaderNodeOutputMaterial'); po = t.nodes.new('ShaderNodeMath'); po.operation = 'POWER'; po.inputs[1].default_value = .5
t.links.new(cd.outputs['View Distance'], mt.inputs[0]); t.links.new(mt.outputs[0], po.inputs[0]); t.links.new(po.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], ou.inputs[0])
for q in bpy.data.objects:
    if q.type == 'LIGHT' or q.type == 'MESH' and any(m and m.name.startswith('fumee') for m in q.data.materials): q.hide_render = True
f = r.filepath; sc.view_layers[0].material_override = nb; [sc.world.node_tree.links.remove(q) for q in list(sc.world.node_tree.nodes['Background'].inputs[1].links)]; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; y.samples = 8; y.use_denoising = False; y.max_bounces = 0; sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; r.filepath = '/tmp/distance.png'; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); r.filepath = f; dit('distance')
# le halo des lampes, comme dans un vrai objectif : ce qui dépasse déborde un peu sur le reste
from PIL import Image, ImageFilter
f = r.filepath; im = Image.open(f).convert('RGB'); a = np.asarray(im, np.float32) / 255
z = Image.open('/tmp/distance.png'); z = np.asarray(z, np.float32); z = z[..., 0] if z.ndim > 2 else z; z = (z / (65535 if z.max() > 255 else 255)) ** 2 * 6000; k = (1 - np.exp(-np.maximum(z - 90, 0) / float(os.environ.get('BRUME', 2600)))) * .86; a = a * (1 - k[..., None]) + np.array([.46, .52, .62], np.float32) * k[..., None]
x0, y1 = (r.border_min_x, r.border_max_y) if r.use_border else (0, 1); hp = larg * 3 // 4; Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype(np.float32); G = np.zeros_like(a)      # l'éclat de chaque ampoule, si rien ne la cache
for u, w_, d, force, blanc in FEUX:
    i, j = u * larg - x0 * larg, (y1 - w_) * hp; ii, jj = int(i), int(j)
    if not (0 <= ii < a.shape[1] and 0 <= jj < a.shape[0]) or z[jj, ii] < d - 1.2: continue
    q = (X - i) ** 2 + (Y - j) ** 2
    for s, f_, c_ in ((.0026, 1.0, (1, .95, .74)), (.0065, .75, (1, .66, .20)), (.018, .34, (1, .47, .09)), (.055, .16, (1, .42, .08))): G += (np.exp(-q / (larg * s) ** 2) * f_ * force)[..., None] * np.array([c_[k] + (1 - c_[k]) * blanc * .55 for k in range(3)], np.float32)
a = 1 - (1 - a) * np.clip(1 - G, 0, 1)
h = np.clip(a[..., :1] - .86, 0, 1) * 9 * np.clip((a[..., :1] - a[..., 2:] - .22) * 4, 0, 1) * np.array([1, .52, .14], np.float32); e = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)); k = sum(np.asarray(e.filter(ImageFilter.GaussianBlur(larg * s)), np.float32) / 255 * p for s, p in ((.003, .30), (.010, .30), (.028, .25))); Image.fromarray((np.clip(1 - (1 - a) * (1 - np.clip(k, 0, 1)), 0, 1) * 255).astype(np.uint8)).save(f, quality=93); dit('halo')
