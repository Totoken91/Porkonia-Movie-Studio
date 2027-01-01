"""La lumière d'une scène, calculée par Cycles et rangée dans une grille de sondes : à chaque point, ce qui arrive des six directions. Et le reflet (panorama), et la carte des endroits où l'on peut marcher.
python scene_sondes.py <nom> [échantillons]   réglages dans scn/<nom>/lumiere.json : boite [x0,y0,z0,x1,y1,z1], pas [x,y,z], neon, monde, oeil [[x,y,z]], lampes (facteur), marche [x0,y0,x1,y1] ou rien
-> scn/<nom>/lumiere.npz"""
import bpy, json, sys, os, math, time, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
W = '/tmp/loupe/scn/'; nom = sys.argv[1]; spp = int((sys.argv[2:] or [64])[0]); D = W + nom + '/'; S = json.load(open(D + 'scene.json')); G = json.load(open(D + 'lumiere.json')); t0 = time.time()
def dit(*a): print('  ', round(time.time() - t0), 's', *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=D + 'reste.blend'); sc = bpy.context.scene
if 'reste' in S['pieces']: [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type in ('MESH', 'CURVE') or o.instance_type == 'COLLECTION']
for o in [o for o in sc.objects if o.type == 'LIGHT' and G.get('lampes', 1) == 0]: bpy.data.objects.remove(o)
if G.get('lampesDuPlan'):      # les lampes de scene.json remplacent celles du fichier Blender
    for o in [o for o in sc.objects if o.type == 'LIGHT' and o.data.type != 'SUN']: bpy.data.objects.remove(o)
    for l in S['lampes']:
        d = bpy.data.lights.new('l', l['t']); d.energy = l['w']; d.color = l['c']; d.shadow_soft_size = max(.05, l['r']); o = bpy.data.objects.new('l', d); o.matrix_world = Matrix(l['m']); sc.collection.objects.link(o)
        if l['t'] == 'AREA': d.shape = 'RECTANGLE'; d.size, d.size_y = l['s']
for l in bpy.data.lights: l.energy *= G.get('lampes', 1)
avant = set(bpy.data.objects); [bpy.ops.import_scene.gltf(filepath=D + f) for f in sorted(os.listdir(D)) if f.startswith('paquet') and f.endswith('-brut.glb')]; neufs = [o for o in bpy.data.objects if o not in avant]; bpy.context.view_layer.update(); modele = {}
for r in [o for o in neufs if o.name.startswith('piece:')]: modele[r.name[6:]] = [(o.data, o.matrix_world.copy()) for o in r.children_recursive if o.type == 'MESH']
if len(S['inst']) > 1000 or G.get('loin'):      # une grande scène : la lumière se contente des versions lointaines
    for r in [o for o in neufs if o.name.startswith('loin:')]: modele[r.name[5:]] = [(o.data, o.matrix_world.copy()) for o in r.children_recursive if o.type == 'MESH']
for o in neufs: bpy.data.objects.remove(o)
BO = G.get('boucle')      # une scène qui se répète : ses huit voisines l'éclairent aussi
if BO:
    S['inst'] = [[*i[:4], i[4] + a * BO[2], *i[5:8], i[8] + b * BO[3], *i[9:]] for a in (-1, 0, 1) for b in (-1, 0, 1) for i in S['inst']]
    for o in [o for o in sc.objects if o.type == 'LIGHT']:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if a or b: q = o.copy(); sc.collection.objects.link(q); q.location.x += a * BO[2]; q.location.y += b * BO[3]
Vt, Ft, n0 = [], [], 0; C = {}; vert = set(G.get('sansArret', [])); dur = []      # sansArret : arbres et campagne, qu'on ne compte pas comme de la matière pleine
for i in S['inst']:
    p = S['pieces'][i[0]]; M = Matrix([i[1:5], i[5:9], i[9:13], (0, 0, 0, 1)])
    for d, m in modele.get(p, ()):
        o = bpy.data.objects.new(p, d); sc.collection.objects.link(o); o.matrix_world = M @ m; verre = all(q and (q.name.split('|')[-1].startswith(('vitr', 'verre')) ) for q in d.materials)
        if verre: o.hide_render = True; continue
        if d.name not in C: v = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', v); d.calc_loop_triangles(); f = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get('vertices', f); C[d.name] = v.reshape(-1, 3), f.reshape(-1, 3)
        v, f = C[d.name]; A = np.array(o.matrix_world); Vt.append(v @ A[:3, :3].T + A[:3, 3]); f = f[:, ::-1] if np.linalg.det(A[:3, :3]) < 0 else f; Ft.append(f + n0); n0 += len(v); dur.append(p.split('#')[0] not in vert)
for o in list(sc.objects):
    if o.type == 'MESH' and o not in neufs and o.name not in modele and not any(o.data.name == d.name for l in modele.values() for d, _ in l) and not any(m and m.name.startswith('fumee') for m in o.data.materials): d = o.data; v = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', v); d.calc_loop_triangles(); f = np.empty(len(d.loop_triangles) * 3, np.int32); d.loop_triangles.foreach_get('vertices', f); A = np.array(o.matrix_world); Vt.append(v.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]); Ft.append(f.reshape(-1, 3) + n0); n0 += len(d.vertices)
    if o.type == 'MESH' and any(m and m.name.startswith('fumee') for m in o.data.materials): o.hide_render = True
durs = [f for f, k in zip(Ft, dur + [True] * len(Ft)) if k]; V, F = np.concatenate(Vt), np.concatenate(Ft); Fb = np.concatenate(durs) if durs else F; dit(len(F), 'triangles')
for m in bpy.data.materials:
    b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b and b.inputs['Emission Strength'].default_value > 1 and 'neon' in m.name: b.inputs['Emission Strength'].default_value = G.get('neon', b.inputs['Emission Strength'].default_value)
    if b and G.get('couleurNeon') and 'neon' in m.name.split('|')[-1] and not b.inputs['Emission Color'].is_linked: b.inputs['Emission Color'].default_value = (*G['couleurNeon'], 1)
if 'monde' in G: sc.world.node_tree.nodes['Background'].inputs[1].default_value = G['monde']
# --- les sondes : six petits triangles par point, invisibles pour la lumière
x0, y0, z0, x1, y1, z1 = G['boite']; px, py, pz = G['pas']; nx, ny, nz = [max(2, round((b - a) / p) + 1) for a, b, p in ((x0, x1, px), (y0, y1, py), (z0, z1, pz))]; X, Y, Z = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), np.linspace(z0, z1, nz); P = np.stack(np.meshgrid(Z, Y, X, indexing='ij')[::-1], -1).reshape(-1, 3); dit('grille', nx, ny, nz, len(P))
ax = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; e = 2e-3; T = []
for n in ax: n = np.array(n, float); u = np.roll(np.abs(n), 1); v = np.cross(n, u); T.append(np.array([u, -.5 * u + .87 * v, -.5 * u - .87 * v]) * e + n * e)
bu, bi = np.unique(Fb, return_inverse=True); dit('matière pleine :', len(Fb), 'triangles'); bvh = BVHTree.FromPolygons(V[bu].tolist(), bi.reshape(-1, 3).tolist()) if len(Fb) < 6e6 else None; ok = np.ones(len(P), bool)
if bvh:
    for i, p in enumerate(P):
        q = Vector(p); dedans = 0
        for n in ax:
            h = bvh.ray_cast(q, Vector(n) + Vector((.013, .007, .017)))
            if h[0] is not None and h[1].dot(Vector(n)) > 0: dedans += 1
        ok[i] = dedans < 3
    dit('sondes dans la matière :', int((~ok).sum()))
I = np.flatnonzero(ok); v = (P[I][:, None, None] + np.array(T)[None]).reshape(-1, 3); me = bpy.data.meshes.new('sondes'); k = len(v) // 3; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', np.arange(k * 3, dtype=np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k, dtype=np.int32) * 3); me.update(); me.validate()
me.color_attributes.new('lum', 'FLOAT_COLOR', 'CORNER'); m = bpy.data.materials.new('sonde'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1); me.materials.append(m); so = bpy.data.objects.new('sondes', me); sc.collection.objects.link(so)
for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(so, 'visible_' + a, False)
r = sc.render; r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = spp; y.use_denoising = False; y.max_bounces = 6; y.diffuse_bounces = 5; y.sample_clamp_indirect = 8; y.use_adaptive_sampling = False; y.texture_limit_render = '512'; r.use_simplify = True; y.caustics_reflective = y.caustics_refractive = False; r.bake.target = 'VERTEX_COLORS'; r.bake.use_pass_direct = r.bake.use_pass_indirect = True; r.bake.use_pass_color = False; r.bake.margin = 0
# le panorama des reflets d'abord (sans les sondes)
so.hide_render = True; c = bpy.data.cameras.new('pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; co = bpy.data.objects.new('pano', c); sc.collection.objects.link(co); sc.camera = co; r.resolution_x, r.resolution_y, r.resolution_percentage = 512, 256, 100; r.use_border = False; sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; PA = []
for q in G['oeil']: co.location = q; co.rotation_euler = (math.pi / 2, 0, 0); r.filepath = '/tmp/pano.exr'; y.use_denoising = True; bpy.ops.render.render(write_still=True); im = bpy.data.images.load('/tmp/pano.exr'); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); PA.append(a.reshape(h, w, -1)[::-1, :, :3].copy()); bpy.data.images.remove(im)
CI = {}
if G.get('ciel'):      # le ciel seul, pour le fond
    vus = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]; [setattr(o, 'hide_render', True) for o in vus]; r.resolution_x, r.resolution_y = G['ciel'], G['ciel'] // 2; co.location = G['oeil'][0]; bpy.ops.render.render(write_still=True); im = bpy.data.images.load('/tmp/pano.exr'); w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); CI = dict(ciel=a.reshape(h, w, -1)[::-1, :, :3].astype(np.float16)); [setattr(o, 'hide_render', False) for o in vus]
dit('reflets'); y.use_denoising = False; so.hide_render = False; bpy.ops.object.select_all(action='DESELECT'); so.select_set(True); bpy.context.view_layer.objects.active = so; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); a = np.empty(len(me.loops) * 4, np.float32); me.color_attributes['lum'].data.foreach_get('color', a); a = a.reshape(len(I), 6, 3, 4)[..., :3].mean(2); L = np.zeros((len(P), 6, 3), np.float32); L[I] = a; L = L.reshape(nz, ny, nx, 6, 3); ok = ok.reshape(nz, ny, nx); dit('sondes, moyenne', a.mean((0, 1)))
# les sondes noyées dans la matière prennent la valeur de leurs voisines
ok |= False; plein = ok.copy()
while not plein.all():
    s, n = np.zeros_like(L), np.zeros(plein.shape, np.float32)
    for d in range(3):
        for k in (-1, 1): z = [slice(None)] * 3; q = [slice(None)] * 3; z[d] = slice(1, None) if k > 0 else slice(None, -1); q[d] = slice(None, -1) if k > 0 else slice(1, None); z, q = tuple(z), tuple(q); s[z] += L[q] * plein[q][..., None, None]; n[z] += plein[q]
    f = ~plein & (n > 0)
    if not f.any(): break
    L[f] = s[f] / n[f][:, None, None]; plein |= f
# --- où marcher : tout ce qui dépasse entre le genou et la tête arrête
M = {}
if G.get('marche'):
    a0, b0, a1, b1 = G['marche']; c_ = .05; h, w = round((b1 - b0) / c_), round((a1 - a0) / c_); B = np.zeros((h, w), bool); t = V[F]; zz = t[..., 2]; zs = G.get('zsol', 0); t = t[(zz.max(1) > zs + .35) & (t[..., 0].max(1) > a0) & (t[..., 0].min(1) < a1) & (t[..., 1].max(1) > b0) & (t[..., 1].min(1) < b1) & (zz.min(1) < zs + 1.75)]; l = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1)); N = np.clip(np.ceil(l / c_ * 1.5), 1, 400).astype(int)
    for n in np.unique(N): q = t[N == n]; u, v_ = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); s = u + v_ <= 1.0001; u, v_ = u[s][:, None], v_[s][:, None]; [B.__setitem__(((lambda j, i: (j % h, i % w) if BO else (np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)))(np.floor((p[:, 1] - b0) / c_).astype(int), np.floor((p[:, 0] - a0) / c_).astype(int))), True) for k in range(0, len(q), 20000) for p in [(q[k:k + 20000, None, 0] * (1 - u - v_) + q[k:k + 20000, None, 1] * u + q[k:k + 20000, None, 2] * v_).reshape(-1, 3)] for p in [p[(p[:, 2] > zs + .35) & (p[:, 2] < zs + 1.75)]]]
    if not BO: B[[0, -1]] = B[:, [0, -1]] = True
    r_ = int(G.get('rayon', .22) / c_); E = B.copy()
    for i in range(-r_, r_ + 1):
        for j in range(-r_, r_ + 1):
            if i * i + j * j <= r_ * r_: E |= np.roll(np.roll(B, i, 0), j, 1)
    M = dict(marche=np.packbits(E, 1, 'little'), mdim=np.array([w, h]), mbox=np.array([a0, b0, c_])); dit('marche', w, h, 'libre', round(100 * (1 - E.mean())), '%')
if G.get('vol'):      # en vol : les cases pleines, pour ne pas traverser les murs
    a, c_ = np.array(G['vol'][:3], float), G.get('caseVol', .5); n_ = np.ceil((np.array(G['vol'][3:]) - a) / c_).astype(int); B = np.zeros(n_[::-1], bool); t = V[F]; t = t[((t.max(1) > a) & (t.min(1) < a + n_ * c_)).all(1)]; l = np.maximum(np.linalg.norm(t[:, 1] - t[:, 0], axis=1), np.linalg.norm(t[:, 2] - t[:, 0], axis=1)); N = np.clip(np.ceil(l / c_ * 1.5), 1, 250).astype(int)
    for n in np.unique(N):
        q = t[N == n]; u, v_ = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, n + 1)); s = u + v_ <= 1.0001; u, v_ = u[s][:, None], v_[s][:, None]
        for k in range(0, len(q), 20000): p = (q[k:k + 20000, None, 0] * (1 - u - v_) + q[k:k + 20000, None, 1] * u + q[k:k + 20000, None, 2] * v_).reshape(-1, 3); i = ((p - a) / c_).astype(int); i = i[((p >= a) & (i < n_)).all(1)]; B[i[:, 2], i[:, 1], i[:, 0]] = True
    M = dict(vol=np.packbits(B, 2, 'little'), vdim=n_, vbox=np.array([*a, c_])); dit('vol', n_, 'plein', round(100 * B.mean(), 1), '%')
np.savez_compressed(D + 'lumiere.npz', L=L.astype(np.float16), pano=np.array(PA, np.float16), boite=np.array([x0, y0, z0, x1, y1, z1]), **M, **CI); dit('fini')
