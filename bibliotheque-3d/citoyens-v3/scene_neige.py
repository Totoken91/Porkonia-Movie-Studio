"""Le décor de danse : Douzi City la nuit, sous la neige. La place devant le Bal des Neiges, les lettres de la ville au-dessus, les réverbères, les enceintes.
monter(largeur, hauteur, échantillons) rend la scène et la caméra ; flocons(t) place la neige qui tombe à l'instant t (secondes).
BIB : le dossier bibliotheque-3d où lire les objets (ceux de la finition « loupe »)."""
import os, sys, math, numpy as np, bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.environ.get('BIB', os.path.dirname(ICI)); sys.path.insert(0, BIB)
ETAT = {}
def lampe(p, w, c, typ='AREA', vers=(0, 0, 1), taille=1., cone=None):
    l = bpy.data.lights.new('l', typ); l.energy = w; l.color = c; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    if typ == 'AREA': l.size = taille
    else: l.shadow_soft_size = taille
    if cone: l.spot_size = math.radians(cone); l.spot_blend = .6
    return o
def mat(nom, coul, rug=.6, metal=0., emi=0., sss=0.):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*coul, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal; b.inputs['Emission Color'].default_value = (*coul, 1); b.inputs['Emission Strength'].default_value = emi; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.05, .06, .08); return m
def maillage(nom, v, f, m):
    q = bpy.data.meshes.new(nom); q.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); q.materials.append(m); q.polygons.foreach_set('use_smooth', [True] * len(q.polygons)); o = bpy.data.objects.new(nom, q); bpy.context.scene.collection.objects.link(o); return o
def sol():
    """La neige : tassée là où l'on danse, en congères autour, avec un grain qui brille."""
    xs = np.r_[np.linspace(-24, -5, 60), np.linspace(-4.9, 4.9, 150), np.linspace(5, 24, 60)]; ys = np.r_[np.linspace(-9, -3.6, 40), np.linspace(-3.5, 3, 110), np.linspace(3.1, 14, 60)]; X, Y = np.meshgrid(xs, ys); g = np.random.default_rng(2); r = np.hypot(X / 1.45, (Y - .2)); loin = np.clip((r - 2.5) / 2.2, 0, 1); loin = loin * loin * (3 - 2 * loin); Z = np.zeros_like(X)
    for k in range(26): f = g.uniform(.25, 1.6); a = g.uniform(0, 6.28); Z += np.sin((X * np.cos(a) + Y * np.sin(a)) * f + g.uniform(0, 6.28)) / f * .030
    Z = (Z + .10) * loin + .0035 * (np.sin(X * 9 + 2 * np.sin(Y * 5)) * np.sin(Y * 8 + 2 * np.sin(X * 4))) * (1 - loin) - .004; H, W = X.shape; i, j = np.meshgrid(np.arange(H - 1), np.arange(W - 1), indexing='ij'); q = np.stack([i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j], -1).reshape(-1, 4)
    m = mat('neige', (.80, .85, .95), .55); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); n1, n2 = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 9; n1.inputs['Detail'].default_value = 5; n2.inputs['Scale'].default_value = 90; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .25; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45; bp.inputs['Distance'].default_value = .03
    for n in (n1, n2): L.new(tc.outputs['Object'], n.inputs['Vector'])
    L.new(n2.outputs[0], a.inputs[0]); L.new(n1.outputs[0], a.inputs[2]); L.new(a.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 60; L.new(tc.outputs['Object'], v.inputs['Vector']); s = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], s.inputs[0]); c = N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .975; L.new(s.outputs[0], c.inputs[0]); d = N.new('ShaderNodeMath'); d.operation = 'LESS_THAN'; d.inputs[1].default_value = .22; L.new(v.outputs['Distance'], d.inputs[0]); e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; L.new(c.outputs[0], e.inputs[0]); L.new(d.outputs[0], e.inputs[1]); e2 = N.new('ShaderNodeMath'); e2.operation = 'MULTIPLY'; e2.inputs[1].default_value = .9; L.new(e.outputs[0], e2.inputs[0]); L.new(e2.outputs[0], b.inputs['Emission Strength'])
    return maillage('sol', np.stack([X, Y, Z], -1).reshape(-1, 3), q, m)
def neige_qui_tombe(n=1500):
    """Des petits flocons ronds, un seul maillage : on déplace les points à chaque image."""
    g = np.random.default_rng(8); p = np.c_[g.uniform(-7, 7, n), g.uniform(-3.6, 8, n), g.uniform(0, 6, n)]; v = g.uniform(.55, 1.0, n); ph = g.uniform(0, 6.28, (n, 2)); r = g.uniform(.006, .015, n); oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); fa = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); F_ = (fa[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3); o = maillage('flocons', (p[:, None] + oc[None] * r[:, None, None]).reshape(-1, 3), F_, mat('flocon', (.92, .95, 1.), .8, emi=.55)); ETAT['flocons'] = (o, p, v, ph, r, oc)
def flocons(t):
    o, p, v, ph, r, oc = ETAT['flocons']; q = p.copy(); q[:, 2] = (p[:, 2] - v * t) % 6.; q[:, 0] += .16 * np.sin(t * 1.3 + ph[:, 0]) + .10 * t % .5 * 0; q[:, 1] += .12 * np.sin(t * 1.1 + ph[:, 1]); o.data.vertices.foreach_set('co', (q[:, None] + oc[None] * r[:, None, None]).astype(np.float32).ravel()); o.data.update()
def monter(W=768, H=576, N=12, nu=False):
    if not nu: import charger as CH
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = N; s.cycles.use_denoising = True; s.cycles.use_light_tree = False; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .05; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.glossy_bounces = 2; s.cycles.transmission_bounces = 2; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.texture_limit_render = '1024'
    s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.use_persistent_data = True; s.render.image_settings.compression = 15
    w = bpy.data.worlds.new('nuit'); s.world = w; w.use_nodes = True; Nn, L = w.node_tree.nodes, w.node_tree.links; b = Nn['Background']; tc = Nn.new('ShaderNodeTexCoord'); sp = Nn.new('ShaderNodeSeparateXYZ'); r = Nn.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[2], r.inputs[0]); L.new(r.outputs[0], b.inputs[0]); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.20, .13, .30, 1); e[1].position = .55; e[1].color = (.012, .020, .070, 1); b.inputs[1].default_value = .45
    neige_qui_tombe(4 if nu else 1500)
    if nu: maillage('sol', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], mat('sol', (.7, .75, .85)))
    else:
        sol(); CH.poser('bal-des-neiges', (4.9, 28.0, 0))
        CH.poser('lettres-douzi-city', (0, 5.2, 2.28), ech=.062); bois = mat('poteau', (.05, .035, .04), .5)
        for x in (-3.35, 3.35): bpy.ops.mesh.primitive_cylinder_add(radius=.055, depth=2.4, location=(x, 5.2, 1.1)); bpy.context.object.data.materials.append(bois)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 5.2, 2.25)); bpy.context.object.scale = (6.9, .16, .07); bpy.context.object.data.materials.append(bois)
        for k in (-1, 1):
            CH.poser('reverbere-neige', (k * 3.55, 2.6, 0), lacet=0 if k < 0 else 180); CH.poser('reverbere-neige', (k * 5.4, 7.0, 0), lacet=0 if k < 0 else 180); CH.poser('enceinte-bal', (k * 4.5, 3.9, 0), lacet=k * 14, ech=.8)
            lampe((k * 3.4, 2.5, 3.9), 90, (1, .72, .42), 'POINT', taille=.12); lampe((k * 5.2, 6.8, 3.9), 90, (1, .72, .42), 'POINT', taille=.12)
        CH.poser('bonhomme-de-neige', (-2.75, 4.2, 0), lacet=14, ech=.62)
    # la lumière de scène : une grande face douce, deux contres de couleur, la façade éclairée d'en bas
    lampe((-1.8, -5.6, 4.2), 170, (1, .93, .86), vers=(0, 0, .9), taille=2.4); lampe((3.6, -4.6, 2.6), 45, (.75, .84, 1), vers=(0, 0, .9), taille=2.0); lampe((-4.6, 3.6, 3.6), 560, (1, .22, .62), 'SPOT', vers=(0, .2, .8), taille=.25, cone=60); lampe((4.6, 3.6, 3.6), 560, (.16, .55, 1), 'SPOT', vers=(0, .2, .8), taille=.25, cone=60); lampe((0, 6.2, .8), 170, (1, .55, .35), vers=(0, 11, 5), taille=4.); lampe((0, 2.6, 1.6), 60, (1, .80, .45), vers=(0, 5.2, 2.7), taille=2.5)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.dof.use_dof = True; c.dof.aperture_fstop = 5.6; return s, o
def viser(cam, p, q, f, flou=None):
    p, q = Vector(p), Vector(q); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = flou or (q - p).length
