"""La travée des Quais vue de très loin : une façade peinte sur quelques plans.   python quais_loin.py <dossier des .glb> -> quais-loin.glb
Repère de la façade : s le long du quai, le vide vers -y, le sol à z = 0. La couleur vient d'une vue à plat de la vraie travée (sans lumière)."""
import sys, os, bpy, numpy as np
D, B = sys.argv[1], '/tmp/quais-loin'; TR, HE = 17.55, 4.5; L, H = 2048, 525
src = open('salle_quais.py', encoding='utf-8').read().split("print(NB[0], 'poses'")[0]; src = src.replace("(sys.argv[3:] or ['ref'])[0]", "'loin'")
def couleur(garde):
    os.environ['GARDE'] = str(garde); sys.argv = ['salle_quais.py', D, '/tmp/x.png']; G = {'__file__': os.path.abspath('salle_quais.py')}; exec(compile(src, 'salle', 'exec'), G); sc = bpy.context.scene
    for m in bpy.data.materials:      # chaque matière ne montre plus que sa couleur
        for n in (m.node_tree.nodes if m.use_nodes else []):
            if n.type == 'BSDF_PRINCIPLED':
                T = m.node_tree; c, e, f = n.inputs['Base Color'], n.inputs['Emission Color'], n.inputs['Emission Strength']; [T.links.remove(l) for x in (e, f, n.inputs['Metallic']) for l in list(x.links)]; f.default_value = 1
                if c.links: T.links.new(c.links[0].from_socket, e); T.links.remove(c.links[0])
                else: e.default_value = c.default_value
                c.default_value = (0, 0, 0, 1); n.inputs['Metallic'].default_value = 0; n.inputs['Specular IOR Level'].default_value = 0
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = L, H, 100; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Raw'; sc.view_settings.exposure = 0
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.filepath = B + '.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(B + '.exr'); im.colorspace_settings.name = 'Non-Color'; x = np.empty(L * H * im.channels, np.float32); im.pixels.foreach_get(x); return x.reshape(H, L, -1)[::-1, :, :3].copy()
a, b = couleur(0), couleur(1); d = np.abs(a - b).sum(2) > .01; fer = b[d].mean(0); print('fer', fer, 'mur', a.mean((0, 1)))
bpy.ops.wm.read_factory_settings(use_empty=True); im = bpy.data.images.new('quais-loin', L, H); s = np.clip(a, 0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); q = np.ones((H, L, 4), np.float32); q[..., :3] = s[::-1]; im.pixels.foreach_set(q.ravel()); im.filepath_raw = B + '.png'; im.file_format = 'PNG'; im.save()
def mat(n, c=None, e=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85
    if c is not None: p.inputs['Base Color'].default_value = (*c, 1)
    else: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.links.new(t.outputs[0], p.inputs['Base Color'])
    if e: p.inputs['Emission Color'].default_value = (*e, 1); p.inputs['Emission Strength'].default_value = 14
    return m
M = [mat('facade'), mat('fer', fer), mat('neon orange', (0, 0, 0), (1, .4, .045))]; V, F, U, K = [], [], [], []; Z0 = -.35 - .0; uv = lambda s_, z: (s_ / TR, (z + .35) / HE)
def plan(P, T, k=0): i = len(V); V.extend(P); F.append(range(i, i + 4)); U.extend(T); K.append(k)
def face(s0, s1, z0, z1, y, k=0): plan([(s0, y, z0), (s1, y, z0), (s1, y, z1), (s0, y, z1)], [uv(s0, z0), uv(s1, z0), uv(s1, z1), uv(s0, z1)], k)
face(0, TR, 0, HE - .35, 0); face(0, TR, -.35, 0, -1.6)
for z, t in ((0, 1), (-.35, 0)):
    P = [(0, -1.6, z), (TR, -1.6, z), (TR, 0, z), (0, 0, z)]; T = [uv(0, -.26), uv(TR, -.26), uv(TR, -.06), uv(0, -.06)]; plan(P if t else P[::-1], T if t else T[::-1])
for p, w, e in ((0, .35, .30), (1.77 + .70 + TR / 4, .40, .12)):      # le pilier et le pilastre
    s0, s1 = p - w, p + w; face(max(0, s0), s1, 0, HE - .35, -e)
    for s_, g in ((s0, 1), (s1, 0)): Q = [(s_, 0, 0), (s_, -e, 0), (s_, -e, HE - .35), (s_, 0, HE - .35)]; T = [uv(max(0, p), 0), uv(p + .1, 0), uv(p + .1, HE - .36), uv(max(0, p), HE - .36)]; plan(Q if g else Q[::-1], T if g else T[::-1])
for z in (1.04, .70, .38): face(0, TR, z - .03, z + .03, -1.55, 1); plan([(0, -1.57, z + .03), (TR, -1.57, z + .03), (TR, -1.52, z + .03), (0, -1.52, z + .03)], [(0, 0)] * 4, 1)
for i in range(12): s_ = TR / 12 * (i + .5); face(s_ - .03, s_ + .03, 0, 1.04, -1.545, 1)
face(0, TR, 3.52, 3.70, -.60)
for s_ in (.70 + TR / 8 + .30, .70 + TR / 2 + TR / 12): face(s_ - .52, s_ + .52, 3.15, 3.24, -.13, 2)
me = bpy.data.meshes.new('quais-loin'); me.from_pydata(V, [], [list(f) for f in F]); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(U, np.float32).ravel()); [me.materials.append(m) for m in M]; me.polygons.foreach_set('material_index', K); me.update(); o = bpy.data.objects.new('quais-loin', me); bpy.context.scene.collection.objects.link(o); bpy.ops.export_scene.gltf(filepath='/home/user/w/scn/quais-superposes/quais-loin.glb', export_format='GLB'); print('quais-loin', len(F), 'faces')
