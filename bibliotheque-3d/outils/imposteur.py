"""De très loin, un mur n'a pas besoin de ses briques : une photo de face collée sur une boîte suffit.   python imposteur.py <dossier des .glb> <sortie> nom[:face|dessus|pan] ...
Photographie chaque pièce plate (couleur et ombres des creux, sans éclairage), range les photos dans une seule planche, et écrit une boîte de 10 triangles par pièce dans <sortie>/loin.glb."""
import bpy, sys, os, json, math, glob, numpy as np
from mathutils import Matrix, Vector
src, sortie = sys.argv[1:3]; N = [(a.split(':') + ['face'])[:2] for a in sys.argv[3:]]; PX = int(os.environ.get('PX', 384)); COTE = 4096; par = COTE // PX; os.makedirs(sortie, exist_ok=True)
C = {f['nom']: f['fichier'] for f in map(lambda p: json.load(open(p)), glob.glob(src + '/fiches/*.json'))}; A = np.zeros((COTE, COTE, 4), np.float32); E = np.zeros((COTE, COTE, 3), np.float32); G = []
def plat(m):      # plus de lumière : la matière montre sa couleur, assombrie dans les creux
    T = m.node_tree; b = next((n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    o = next(n for n in T.nodes if n.type == 'OUTPUT_MATERIAL'); e = T.nodes.new('ShaderNodeEmission'); q = b.inputs['Base Color']; k = T.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = .55; ao = T.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .35; ao.samples = 4; T.links.new(ao.outputs['Color'], k.inputs[7]); nom = m.name.split('|')[-1].lower()
    if b.inputs['Transmission Weight'].default_value > .4: v = T.nodes.new('ShaderNodeBsdfTransparent'); v.inputs[0].default_value = (.6, .65, .7, 1); T.links.new(v.outputs[0], o.inputs[0]); return
    elif q.is_linked: T.links.new(q.links[0].from_socket, k.inputs[6])
    else: k.inputs[6].default_value = q.default_value
    T.links.new(k.outputs[2], e.inputs[0]); T.links.new(e.outputs[0], o.inputs[0]); m['e'] = 1
def lueur(m):     # la seconde photo : ce qui brille tout seul
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); e = next((n for n in m.node_tree.nodes if n.type == 'EMISSION'), None)
    if not b or not e: return
    c, f = b.inputs['Emission Color'], min(b.inputs['Emission Strength'].default_value, 1.0); [m.node_tree.links.remove(l) for l in list(e.inputs[0].links)]; e.inputs[0].default_value = (*c.default_value[:3], 1) if not c.is_linked else (0, 0, 0, 1); e.inputs[1].default_value = f
    if c.is_linked: m.node_tree.links.new(c.links[0].from_socket, e.inputs[0])
for k, (n, mode) in enumerate(N):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f'{src}/{C[n]}'); bpy.context.view_layer.update(); O = [o for o in s.objects if o.type == 'MESH']
    P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in O]); a, b = P.min(0), P.max(0); x0, x1 = (-2, 2) if n != 'mur-de-soutenement' else (a[0], b[0]); [plat(m) for m in bpy.data.materials if m.node_tree]
    if mode == 'face': z0, z1 = max(a[2], 0) if b[2] > 2 else a[2], b[2]; z1 = 3.5 if abs(z1 - 3.5) < .25 else z1; q = P[(P[:, 2] > z0) & (P[:, 2] < z1)]; d = float(np.median(q[q[:, 1] < a[1] + .5, 1])) if len(q) else a[1]; d = min(max(a[1], -.03), 0.) if a[1] < -.03 else a[1]; coins = [(x0, d, z0), (x1, d, z0), (x1, d, z1), (x0, d, z1)]; rot, ce, w, h = (math.pi / 2, 0, 0), ((x0 + x1) / 2, a[1] - 5, (z0 + z1) / 2), x1 - x0, z1 - z0; fond = min(b[1], .5)
    else: y0, y1 = (a[1], b[1]) if mode == 'pan' else (-2, 2); zb = lambda y: float(np.percentile(P[np.abs(P[:, 1] - y) < .25, 2], 85)); za, zc = (zb(y0 + .2), zb(y1 - .2)) if mode == 'pan' else [float(np.percentile(P[:, 2], 90))] * 2; coins = [(x0, y0, za), (x1, y0, za), (x1, y1, zc), (x0, y1, zc)]; rot, ce, w, h = (0, 0, 0), ((x0 + x1) / 2, (y0 + y1) / 2, b[2] + 5), x1 - x0, y1 - y0
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = w; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location, o.rotation_euler = ce, rot; s.camera = o; r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 12; s.cycles.use_denoising = False; M = PX - 8; r.resolution_x = r.resolution_y = M
    c.sensor_fit = 'HORIZONTAL'; r.film_transparent = True; s.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.filepath = '/tmp/imp.exr'; r.pixel_aspect_x, r.pixel_aspect_y = (1, h / w) if h >= w else (w / h, 1)
    def photo(): bpy.ops.render.render(write_still=True); im = bpy.data.images.load('/tmp/imp.exr'); im.colorspace_settings.name = 'Non-Color'; t = np.empty(M * M * im.channels, np.float32); im.pixels.foreach_get(t); bpy.data.images.remove(im); return t.reshape(M, M, -1)
    t = photo(); [lueur(m) for m in bpy.data.materials if m.node_tree]; l = photo()[..., :3]; al = t[..., 3:4]; co = np.where(al > .01, t[..., :3] / np.maximum(al, .01), 0); moy = co[al[..., 0] > .5].mean(0) if (al > .5).any() else np.array([.02] * 3); co = co * al + (1 - al) * moy * .25; i, j = k % par, k // par
    A[j * PX:(j + 1) * PX, i * PX:(i + 1) * PX, :3] = np.pad(co, ((4, 4), (4, 4), (0, 0)), 'edge'); E[j * PX:(j + 1) * PX, i * PX:(i + 1) * PX] = np.pad(l, ((4, 4), (4, 4), (0, 0)), 'edge'); u0, v0, du = (i * PX + 4.5) / COTE, (j * PX + 4.5) / COTE, (M - 1) / COTE; G.append((n, coins, mode, (u0, v0, du), fond if mode == 'face' else .2)); print('VU', n, mode, np.round(coins[0] + coins[2], 2), 'vide', round(float((al < .5).mean()), 2), flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; srgb = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055)
def image(nom, a): im = bpy.data.images.new(nom, COTE, COTE, alpha=False); t = np.ones((COTE, COTE, 4), np.float32); t[..., :3] = np.clip(srgb(np.clip(a[..., :3], 0, 1)), 0, 1); im.pixels.foreach_set(t.ravel()); im.filepath_raw = f'{sortie}/{nom}.png'; im.file_format = 'PNG'; im.save(); return im
m = bpy.data.materials.new('lointain'); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .82
for im, e in ((image('planche', A), 'Base Color'), (image('lueurs', E), 'Emission Color')): t = T.nodes.new('ShaderNodeTexImage'); t.image = im; T.links.new(t.outputs[0], b.inputs[e])
b.inputs['Emission Strength'].default_value = 1.0
for n, c, mode, (u0, v0, du), ep in G:
    dz = Vector((0, ep - c[0][1], 0)) if mode == 'face' else Vector((0, 0, -ep)); V = [Vector(p) for p in c] + [Vector(p) + dz for p in c]; F = [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]; U = [[(0, 0), (1, 0), (1, 1), (0, 1)], [(.98, 0), (1, 0), (1, 1), (.98, 1)], [(0, 0), (.02, 0), (.02, 1), (0, 1)], [(0, .98), (1, .98), (1, 1), (0, 1)], [(0, 0), (1, 0), (1, .02), (0, .02)]]
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([(u0 + x * du, v0 + y * du) for f in U for x, y in f], np.float32).ravel()); me.materials.append(m); o = bpy.data.objects.new('loin_' + n, me); s.collection.objects.link(o)
bpy.ops.export_scene.gltf(filepath=f'{sortie}/loin.glb', export_format='GLB', export_image_format='WEBP', export_image_quality=88); print('FAIT', len(G), os.path.getsize(f'{sortie}/loin.glb') // 1000, 'ko')
