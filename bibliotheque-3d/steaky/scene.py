"""Steaky au comptoir : l'assiette émaillée, la balance, la chope et l'arrière-cuisine de son portrait.   from scene import monter"""
import sys, os, math, numpy as np, bpy
from mathutils import Vector
import steaky as K
from steaky import Mat, objet, lisse
F = np.float32
def lathe(p, n=192): p = np.asarray(p, float); a = np.arange(n) / n * 2 * np.pi; V = np.stack([p[:, :1] * np.cos(a), p[:, :1] * np.sin(a), np.repeat(p[:, 1:], n, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; return V, np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)
def arrondi(p, r, k=6):
    """Adoucit les angles d'un profil."""
    p = [np.asarray(q, float) for q in p]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(r, lu * .48, lv * .48); A, B = b + u / lu * d, b + v / lv * d; o += [(1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * B for t in np.linspace(0, 1, k)]
    return np.array(o + [p[-1]])
def tube(P, r, n=20, m=12): s = np.linspace(0, len(P) - 1, (len(P) - 1) * m + 1); c = K._spl(P, s); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [.31, .87, .39]); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(T, u); a = np.arange(n) / n * 6.28318; R = np.interp(s, range(len(P)), np.broadcast_to(r, len(P))); V = (c[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(c) - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; return V, np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k], -1).reshape(-1, 4)
def boite(a, b, r=.004, seg=4, mat=None, nom='boite', rot=0, ou=(0, 0, 0)):
    a, b = np.array(a, float), np.array(b, float); V = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = objet(nom, V, Q, [mat]); o.location = ou; o.rotation_euler.z = rot
    if r: m = o.modifiers.new('b', 'BEVEL'); m.width = r; m.segments = seg; m.limit_method = 'NONE'
    return o
def uni(nom, c, rug=.5, metal=0., usure=None, ech=60., relief=.0004):
    """Matière simple, avec une usure colorée dans le bruit."""
    m = Mat(nom, ''); p = m.n('TexCoord', 3); a = m.n('TexNoise', 0, Vector=p, Scale=ech, Detail=8., Roughness=.65); C = (*c, 1.)
    if usure: t = m.n('MapRange', 0, Value=a, _1=usure[1], _2=usure[1] + .06); C = m.mix(t, C, (*usure[0], 1.)); m.lie(m.mixf(t, metal, 0.), m.b.inputs['Metallic']); m.lie(m.mixf(t, rug, .85), m.b.inputs['Roughness'])
    else: m.regler(Metallic=metal, Roughness=m.math('ADD', rug - .1, m.math('MULTIPLY', a, .2)))
    return m.regler(Base_Color=m.mix(m.math('MULTIPLY', a, .5), C, (.02, .015, .01, 1), 'MIX') if not metal else C, Normal=m.n('Bump', Strength=.6, Distance=relief, Height=a))
def assiette(D):
    m = Mat('email', D); u = m.uv('plan'); R = m.sep(m.img('assiette_reglages', u, True)); H = m.img('assiette_relief', u, True); m.regler(Base_Color=m.img('assiette_couleur', u), Roughness=R[1], Normal=m.relief(H, 1.), Coat_Weight=m.math('MULTIPLY', m.math('SUBTRACT', 1., R[0]), .6), Coat_Roughness=.06, Subsurface_Weight=.05, Subsurface_Scale=.002)
    p = arrondi([(1e-4, .0040), (.128, .0040), (.150, .0090), (.186, .0185), (.1965, .0212), (.2005, .0212), (.2016, .0190), (.2002, .0168), (.1960, .0172), (.186, .0150), (.150, .0050), (.128, .0002), (1e-4, .0002)], .004, 8); q = [p[0]]
    for a, b in zip(p, p[1:]): k = max(1, int(np.linalg.norm(b - a) / .0025)); q += [a + (b - a) * t for t in np.linspace(0, 1, k + 1)[1:]]
    V, Q = lathe(q, 360); r = np.hypot(V[:, 0], V[:, 1]); th = np.arctan2(V[:, 1], V[:, 0]); V[:, 2] += .0009 * np.sin(th * 2 + .7) * (r / .2) ** 3 + .0005 * np.sin(th * 5) * (r / .2) ** 6; return objet('assiette', V, Q, [m.m], {'plan': V[:, :2] / .44 + .5})
def jus(D):
    """Le petit jus rosé qui perle sous la pièce."""
    n = 260; g = np.linspace(-1, 1, n); X, Y = np.meshgrid(g * .165, g * .115); b = K.Bruit3(41); P = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1).astype(F); f = (1 - np.hypot(X / .118, (Y + .004) / .062) + .34 * b(P, .030).reshape(n, n) + .10 * b(P + 1, .010).reshape(n, n)); z = .0039 + .0013 * np.sqrt(np.clip(f / .16, 0, 1)); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); Q = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4); Q = Q[(f.ravel()[Q] > 0).any(1)]
    m = Mat('jus', D); b = K.Mat; g = m.n('BsdfGlossy', Roughness=.04); t = m.n('BsdfTransparent', Color=(.86, .25, .17, 1)); m.lie(m.n('MixShader', _0=m.n('Fresnel', IOR=1.34), _1=t, _2=g), m.sortie.inputs[0]); V = np.stack([X.ravel(), Y.ravel() + .01, z.ravel()], 1); return objet('jus', V, Q, [m.m])
def comptoir(D):
    m = Mat('comptoir', D); u = m.uv('plan'); R = m.sep(m.img('bois_reglages', u, True, 'REPEAT')); m.regler(Base_Color=m.mix(1., m.img('bois_couleur', u, ext='REPEAT'), (.92, .80, .70, 1), 'MULTIPLY'), Roughness=R[1], Normal=m.relief(m.img('bois_relief', u, True, 'REPEAT'), 1.), Coat_Weight=.18, Coat_Roughness=.22); V = np.array([(-1.1, -.62, 0), (1.1, -.62, 0), (1.1, .50, 0), (-1.1, .50, 0), (-1.1, .50, -.06), (1.1, .50, -.06), (-1.1, -.62, -.06), (1.1, -.62, -.06)]); c, s = math.cos(.10), math.sin(.10); U = np.stack([V[:, 0] * c - V[:, 1] * s, V[:, 0] * s + V[:, 1] * c + V[:, 2]], 1) / 1.6 + .37; return objet('comptoir', V, [(0, 1, 2, 3), (3, 2, 5, 4), (6, 7, 1, 0)], [m.m], {'plan': U})
def verre(nom, coul=(1, 1, 1), rug=0., ior=1.5): m = Mat(nom, ''); g = m.n('BsdfGlass', Color=(*coul, 1), Roughness=rug, IOR=ior); t = m.n('BsdfTransparent', Color=(*[c * .9 for c in coul], 1)); lp = m.N.new('ShaderNodeLightPath'); m.lie(m.n('MixShader', _0=lp.outputs['Is Shadow Ray'], _1=g, _2=t), m.sortie.inputs[0]); return m.m
def liquide(c): m = Mat('biere', ''); m.lie(m.n('MixShader', _0=m.n('Fresnel', IOR=1.12), _1=m.n('BsdfTransparent', Color=(*c, 1)), _2=m.n('BsdfGlossy', Roughness=.02)), m.sortie.inputs[0]); return m.m
def chope(ou, lacet=0.):
    """Chope en verre à facettes, bière blonde et mousse."""
    col = []; R = .041; H = .125; V, Q = lathe(arrondi([(1e-4, .010), (.030, .010), (R - .006, .016), (R - .004, H), (R - .0005, H + .001), (R + .001, H - .003), (R + .0015, .030), (R + .004, .012), (R + .003, .001), (.030, .0), (1e-4, .003)], .003), 180); th = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); f = (r > R - .001) & (V[:, 2] < .088) & (V[:, 2] > .006); k = 10; a = (th % (6.28318 / k)) - 3.14159 / k; g = np.where(f, np.cos(3.14159 / k) / np.cos(a) * 1.035, 1.) ; w = np.where(f, lisse(.088, .080, V[:, 2]), 0); V[:, :2] *= (1 + (g - 1) * w)[:, None]; mv = verre('verre', (.97, .99, .98)); col.append(objet('chope', V, Q, [mv]))
    V, Q = tube([(R - .001, 0, .104), (R + .022, 0, .110), (R + .036, 0, .090), (R + .036, 0, .055), (R + .024, 0, .028), (R, 0, .024)], [.0085, .0065, .006, .006, .0065, .009]); col.append(objet('anse', V, Q, [mv])); V, Q = lathe(arrondi([(1e-4, .0102), (.0298, .0102), (R - .0062, .0162), (R - .0045, .090), (1e-4, .090)], .002), 128); col.append(objet('biere', V, Q, [liquide((.97, .66, .17))]))
    V, Q = lathe(arrondi([(1e-4, .0895), (R - .0046, .0895), (R - .0043, .114), (R - .010, .1175), (1e-4, .119)], .004), 160); b = K.Bruit3(5); V = V + (V * [1, 1, 0]) / (np.hypot(V[:, 0], V[:, 1])[:, None] + 1e-5) * 0; V[:, 2] += .0012 * b(V.astype(F), .008) * (V[:, 2] > .1); m = Mat('mousse', ''); p = m.n('TexCoord', 3); v = m.n('TexVoronoi', 0, Vector=p, Scale=620.); m.regler(Base_Color=(.93, .88, .76, 1), Roughness=.5, Subsurface_Weight=.8, Subsurface_Scale=.004, Normal=m.n('Bump', Strength=.7, Distance=.0006, Height=v)); col.append(objet('mousse', V, Q, [m.m])); r = np.random.default_rng(4); B = []
    for o in col: o.location = ou; o.rotation_euler.z = lacet
    return col
def cadran(D):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    n = 1400; im = Image.new('RGB', (n, n), (222, 210, 178)); d = ImageDraw.Draw(im); c = n / 2; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 96) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') else ImageFont.load_default(96)
    for i in range(100): a = i / 100 * 6.28318; l = 95 if i % 20 == 0 else 62 if i % 10 == 0 else 34; d.line([c + 610 * math.sin(a), c - 610 * math.cos(a), c + (610 - l) * math.sin(a), c - (610 - l) * math.cos(a)], fill=(38, 32, 28), width=9 if i % 10 == 0 else 4)
    for i in range(5): a = i / 5 * 6.28318; d.text((c + 440 * math.sin(a), c - 440 * math.cos(a)), str(i), font=f, fill=(38, 32, 28), anchor='mm')
    f2 = f.font_variant(size=46) if hasattr(f, 'font_variant') else f; d.text((c, c + 210), '5 kg', font=f2, fill=(38, 32, 28), anchor='mm'); d.text((c, c - 220), 'PORKONIA', font=f2, fill=(120, 30, 26), anchor='mm'); r = np.random.default_rng(7); A = np.asarray(im, F) * (1 - .10 * np.asarray(Image.fromarray((r.random((24, 24)) * 255).astype(np.uint8)).resize((n, n), 3), F)[..., None] / 255); y, x = np.mgrid[0:n, 0:n]; q = np.hypot(x - c, y - c) / c; A = A * (1 - .35 * lisse(.72, .98, q))[..., None] + np.array((120, 74, 36)) * (.35 * lisse(.72, .98, q))[..., None]; Image.fromarray(A.clip(0, 255).astype(np.uint8)).save(D + '/cadran_couleur.png')
def balance(D, ou, lacet):
    cadran(D); em = uni('tole', (.46, .47, .44), .38, .0, ((.16, .06, .022), .60), 38., .0006); fer = uni('fer', (.42, .40, .37), .38, 1., ((.17, .065, .025), .55), 55., .0005); L = []
    b = boite((-.085, -.065, .012), (.085, .065, .055), .012, 5, em, 'socle'); L.append(b); V = np.array([(-.066, -.052, .05), (.066, -.052, .05), (.066, .052, .05), (-.066, .052, .05), (-.052, -.040, .222), (.052, -.040, .222), (.052, .040, .222), (-.052, .040, .222)]); o = objet('corps_balance', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], [em]); m = o.modifiers.new('b', 'BEVEL'); m.width = .012; m.segments = 5; L.append(o)
    for x in (-.068, .068):
        for y in (-.05, .05): V, Q = lathe(arrondi([(1e-4, .014), (.010, .014), (.012, .002), (.009, 0), (1e-4, 0)], .002), 32); o = objet('pied', V + [x, y, 0], Q, [fer]); L.append(o)
    V, Q = lathe(arrondi([(1e-4, 0), (.074, 0), (.0745, .012), (.080, .014), (.082, .004), (.080, -.02), (1e-4, -.02)], .002), 128); T = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]); L.append(objet('lunette', V @ T.T + [0, -.058, .142], Q, [fer])); m = Mat('cadran', D); m.regler(Base_Color=m.img('cadran_couleur', m.uv('c')), Roughness=.55); V, Q = lathe([(1e-4, .0008), (.0738, .0008)], 96); L.append(objet('cadran', V @ T.T + [0, -.058, .142], Q, [m.m], {'c': V[:, :2] / .148 + .5}))
    a = 1.05; u = np.array([math.sin(a), 0, math.cos(a)]); w = np.array([u[2], 0, -u[0]]); c = np.array([0, -.0635, .142]); V = np.array([c - u * .016 - w * .003, c - u * .016 + w * .003, c + u * .052 + w * .0014, c + u * .064, c + u * .052 - w * .0014]); L.append(objet('aiguille', np.vstack([V, V + [0, -.001, 0]]), [(5, 6, 7, 9)], [uni('noir', (.012, .011, .012), .4)])); L[-1].data.from_pydata if 0 else None; V, Q = lathe(arrondi([(1e-4, .008), (.006, .007), (.008, 0)], .002), 40); L.append(objet('axe', V @ T.T + [0, -.0585, .142], Q, [fer])); L.append(objet('vitre', lathe([(1e-4, .0108), (.0745, .0098)], 96)[0] @ T.T + [0, -.058, .142], lathe([(1e-4, 0), (.07, 0)], 96)[1], [verre('vitre', (1, 1, 1))]))
    V, Q = lathe(arrondi([(1e-4, .222), (.022, .222), (.020, .232), (.008, .238), (.008, .262), (.030, .268), (1e-4, .270)], .003), 64); L.append(objet('tige', V, Q, [fer])); V, Q = lathe(arrondi([(1e-4, .270), (.080, .271), (.115, .284), (.128, .306), (.1325, .3065), (.1315, .302), (.118, .280), (.082, .2675), (1e-4, .2665)], .004), 160); L.append(objet('plateau', V, Q, [fer]))
    for o in L: o.location = Vector(ou); o.rotation_euler.z = lacet
    return L
def cuisine():
    """L'arrière-plan, fait pour être flou : mur chaulé, étagères, marmites, louches, vapeur chaude."""
    r = np.random.default_rng(12); mur = uni('mur', (.40, .37, .31), .8, 0., ((.16, .12, .08), .60), 5., .004); boite((-3, 2.35, -1), (3, 2.5, 2.4), 0, 1, mur, 'mur'); b = uni('bois_sombre', (.085, .042, .020), .5, 0., None, 14.); fer = uni('casserole', (.50, .49, .47), .30, 1., ((.10, .06, .04), .62), 16.); cui = uni('cuivre', (.75, .32, .16), .28, 1., None, 12.); em = [uni('pot%d' % i, c, .35) for i, c in enumerate([(.36, .05, .03), (.62, .52, .36), (.05, .10, .09), (.44, .20, .05)])]
    for z, x0, x1 in ((.62, -1.75, -.42), (.95, -1.75, -.42), (.02, -1.8, 1.8)): boite((x0, 1.95 if z > .1 else 1.45, z - .035), (x1, 2.36, z), .004, 2, b, 'planche')
    def pot(x, y, z, R, H, m, manche=False): V, Q = lathe(arrondi([(1e-4, 0), (R * .94, 0), (R, .02), (R, H), (R * 1.03, H + .004), (R * .97, H + .004), (R * .1, H + R * .16), (R * .09, H + R * .3), (1e-4, H + R * .32)], .008), 64); objet('pot', V + [x, y, z], Q, [m]); [objet('anse', *(lambda q: (q[0] + [x, y, z], q[1]))(tube([(s * R, 0, H * .78), (s * (R + .035), 0, H * .84), (s * (R + .035), 0, H * .66), (s * R, 0, H * .62)], .006, 10, 6)), [m]) for s in (-1, 1)] if R > .08 else 0
    for x in np.arange(-1.65, -.45, .125): pot(x + r.normal(0, .01), 2.14, .62, r.uniform(.035, .052), r.uniform(.09, .2), em[r.integers(4)])
    for x in np.arange(-1.62, -.5, .17): pot(x, 2.14, .95, r.uniform(.045, .07), r.uniform(.08, .17), [fer, cui, em[1], em[3]][r.integers(4)])
    pot(-1.02, 1.72, .02, .17, .24, fer); pot(-.30, 1.80, .02, .20, .33, cui); pot(.42, 1.75, .02, .15, .20, fer); pot(.98, 1.8, .02, .18, .30, fer); pot(1.42, 1.7, .02, .12, .2, cui); boite((.0, 2.30, 1.09), (1.35, 2.33, 1.12), .004, 2, fer, 'barre')
    for i, x in enumerate(np.linspace(.08, 1.28, 7)): V, Q = lathe(arrondi([(1e-4, -.05), (.035, -.04), (.055, 0), (.052, 0), (.033, -.035), (1e-4, -.045)], .006), 40); L = .26 + .07 * (i % 3); m = [fer, cui][i % 2]; objet('louche', V @ np.array([[1, 0, 0], [0, .3, -.95], [0, .95, .3]]).T + [x, 2.27, 1.08 - L], Q, [m]); objet('manche', *tube([(x, 2.27, 1.10), (x, 2.28, 1.08 - L * .5), (x, 2.27, 1.08 - L)], .007, 10, 6), [m])
def lampe(p, e, t, c=(1, 1, 1), vers=(0, 0, .12), t2=None): l = bpy.data.lights.new('lampe', 'AREA'); l.energy = e; l.size = t; l.color = c; l.shape = 'DISK' if not t2 else 'RECTANGLE'; l.size_y = t2 or t; o = bpy.data.objects.new('lampe', l); o.location = p; o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def viser(cam, p, q, f, ouv=8., net=None): cam.location = p; cam.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c = cam.data; c.lens = f; c.dof.use_dof = ouv > 0; c.dof.aperture_fstop = max(ouv, .1); c.dof.focus_distance = (Vector(net or q) - Vector(p)).length
def rendu(W, H, N):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = N; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.max_bounces = 10; c.transmission_bounces = 10; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 6.; c.caustics_reflective = c.caustics_refractive = False; s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.use_persistent_data = True; s.render.fps = 25
    w = bpy.data.worlds.new('monde'); s.world = w; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.10, .085, .07, 1); b.inputs[1].default_value = .5; cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_start = .004; return s, cam
def poser_steaky(blend):
    with bpy.data.libraries.load(blend) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    r = next(o for o in b.objects if o.type == 'ARMATURE'); r.location = (0, .040, .0042); return r
def monter(blend, D, W=1200, H=900, N=64, decor=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); s, cam = rendu(W, H, N); r = poser_steaky(blend); assiette(D); jus(D)
    if decor:
        comptoir(D); balance(D, (.305, .30, 0), -.32); chope((.335, .045, 0), -.35); cuisine()
        lampe((-.34, -.95, .62), 11, .10, (1., .96, .90)); lampe((.05, -.62, .98), 1.8, .05, (1., .93, .84), (0, -.08, .08)); lampe((-1.2, .5, 1.0), 14, .7, (1., .70, .42)); lampe((1.0, .9, 1.1), 7, .5, (.72, .84, 1.)); lampe((-.5, 1.2, 1.9), 15, .5, (1., .68, .38), (-.4, 2.3, .5)); lampe((.8, 1.2, 1.9), 13, .5, (1., .72, .45), (.8, 2.3, .4))
    else:
        m = uni('fond', (.30, .30, .31), .6); a = np.linspace(0, np.pi / 2, 40); rond = [(1.4 + 1.2 * np.sin(t), 1.2 - 1.2 * np.cos(t)) for t in a]; V, Q = lathe([(1e-4, 0), *rond, (2.6, 5.)], 256); objet('fond', V, Q, [m])
        lampe((-.55, -.95, .95), 12, .35, (1., .96, .91)); lampe((1.0, -.3, .6), 5, .5, (.80, .90, 1.)); lampe((.3, .85, .9), 10, .4)
    return s, cam, r
