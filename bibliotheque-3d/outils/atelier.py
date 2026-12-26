"""L'atelier : des formes, des matières calculées et la cuisson en textures, pour fabriquer un nouvel objet de la bibliothèque entièrement en code.
Repère Blender (z en haut, face vers -y), mètres. Chaque pièce porte deux attributs lus par les matières : « repere » (ses coordonnées à elle, le fil du bois le long de x) et « alea » (un tirage par pièce)."""
import bpy, bmesh, math, os, json, numpy as np
from mathutils import Vector, Matrix
import blend as L
TAU = 2 * math.pi; R = np.random.default_rng(7)
PIECES = []; TEXTE = (4, 1)      # finesse des lettres : courbes, biseaux


# ---------------------------------------------------------------- les pièces
def _objet(nom, me, mat, repere=None, angle=35, alea=None):
    n = len(me.vertices)
    if repere is None: repere = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', repere); repere = repere.reshape(-1, 3)
    al = R.random() if alea is None else alea; a = me.attributes.new('repere', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (np.asarray(repere, np.float32) + np.float32([al * 37, al * 11 % 3, al * 23 % 5]) * (alea is None)).ravel()); a = me.attributes.new('alea', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, al, np.float32))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(angle)); me.materials.append(mat); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); PIECES.append(o); return o
def place(o, pos=(0, 0, 0), rot=(0, 0, 0), ech=1):
    o.data.transform(Matrix.Translation(pos) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((*(ech if hasattr(ech, '__len__') else (ech,) * 3), 1))); return o
def _bruit(p, k, g):      # un bruit doux, sans bibliothèque : quelques sinusoïdes tirées au hasard
    r = np.random.default_rng(abs(int(g))); s = 0
    for i in range(7): w = r.normal(0, k, 3); s = s + np.sin(p @ w + r.uniform(0, TAU)) / 7 ** 0.5
    return s
def maille(nom, v, f, mat, **k):
    me = bpy.data.meshes.new(nom); me.from_pydata([tuple(x) for x in np.asarray(v, float)], [], [tuple(int(i) for i in q) for q in f]); me.update(); return _objet(nom, me, mat, **k)
def planche(nom, dim, mat, pos=(0, 0, 0), rot=(0, 0, 0), ar=0.004, jeu=0.0012, courbe=None, coupes=None, seg=2):
    """Une pièce de bois ou de métal équarrie : arêtes adoucies, légères irrégularités de main. Le fil suit la plus grande dimension donnée en premier : dim = (long, large, épais)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * dim[0], v.co.y * dim[1], v.co.z * dim[2]))) for v in bm.verts]
    n = coupes if coupes is not None else max(1, min(24, int(dim[0] / 0.09)))
    if n > 1:
        for i in range(1, n): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=((i / n - 0.5) * dim[0], 0, 0), plane_no=(1, 0, 0))
    e = [x for x in bm.edges if x.calc_face_angle(0) > 0.5]; bmesh.ops.bevel(bm, geom=e, offset=min(ar, min(dim) * 0.45), segments=seg, profile=0.6, affect='EDGES'); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    p = np.array([v.co[:] for v in me.vertices], float); rep = p.copy(); g = int(R.integers(1 << 30))
    if jeu: p[:, 1] += jeu * _bruit(rep * [1, 0.2, 0.2], 9, g); p[:, 2] += jeu * _bruit(rep * [1, 0.6, 0.2], 9, g + 1)
    if courbe: p = courbe(p)
    me.vertices.foreach_set('co', p.astype(np.float32).ravel()); me.update(); return place(_objet(nom, me, mat, rep), pos, rot)
def profil(pts, n=6):
    """Un profil de tour : points (rayon, hauteur) ; un troisième élément 'v' marque une arête vive, sinon la courbe est lisse."""
    P = [np.array(p[:2], float) for p in pts]; vif = [len(p) > 2 for p in pts]; o = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; d = b - a; ta = d if i == 0 or vif[i] else (P[i + 1] - P[i - 1]) / 2; tb = d if i + 2 >= len(P) or vif[i + 1] else (P[i + 2] - P[i]) / 2
        for t in np.linspace(0, 1, n, endpoint=False): o.append((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * ta + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * tb)
    return np.array(o + [P[-1]])
def tour(nom, pts, mat, pos=(0, 0, 0), rot=(0, 0, 0), n=40, lis=6, deforme=None, fil=True, angle=40, alea=None):
    """Une pièce tournée autour de z. fil : le fil du bois suit l'axe."""
    q = profil(pts, lis); q[:, 0] = q[:, 0].clip(0); a = np.arange(n) * TAU / n; v = np.stack([np.outer(q[:, 0], np.cos(a)), np.outer(q[:, 0], np.sin(a)), np.repeat(q[:, 1:2], n, 1)], -1).reshape(-1, 3); m = len(q); f = []
    for i in range(m - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    bm = bmesh.new(); rl = bm.verts.layers.float_vector.new('r0'); vs = [bm.verts.new(x) for x in (deforme(v) if deforme else v)]
    for x, y in zip(vs, v): x[rl] = Vector((y[2], y[0], y[1]) if fil else y)
    [bm.faces.new([vs[k] for k in x]) for x in f]
    for i, bas in ((0, True), (m - 1, False)):
        if q[i, 0] > 1e-5: b = [vs[i * n + j] for j in range(n)]; bm.faces.new(b[::-1] if bas else b)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); rl = bm.verts.layers.float_vector['r0']; rep = np.array([x[rl][:] for x in bm.verts]); bm.verts.layers.float_vector.remove(rl); me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free(); return place(_objet(nom, me, mat, rep, angle, alea), pos, rot)
def courbe(pts, n=60, ferme=False):
    P = np.array(pts, float); k = len(P); t = np.linspace(0, k if ferme else k - 1, n, endpoint=not ferme); o = []
    for x in t:
        i = min(int(x), k - 1 if ferme else k - 2); u = x - i; g = (lambda j: P[j % k]) if ferme else (lambda j: P[min(max(j, 0), k - 1)]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
def tube(nom, pts, r, mat, n=12, ferme=False, section=None, angle=50, bouts=True, tors=0.0):
    """Un tube le long d'une suite de points. r : rayon, ou un rayon par point. section : contour (k, 2) au lieu du cercle, en rayons."""
    P = np.array(pts, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if ferme else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    N = np.cross(T[0], [0, 0, 1.0]); N = N if np.linalg.norm(N) > 0.05 else np.cross(T[0], [0, 1.0, 0]); N /= np.linalg.norm(N); Ns = []
    for t in T: N = N - t * (N @ t); N /= np.linalg.norm(N); Ns.append(N)
    Ns = np.array(Ns); Bs = np.cross(T, Ns); a = np.arange(n) * TAU / n; S = np.stack([np.cos(a), np.sin(a)], 1) if section is None else np.asarray(section, float); n = len(S)
    if ferme:      # le repère revient tourné : on répartit l'écart
        w = Ns[0] - T[0] * (Ns[0] @ T[-1]); e = math.atan2(w @ Bs[-1], w @ Ns[-1]); tw = np.linspace(0, e, m)
    else: tw = np.linspace(0, tors, m)
    ct, st = np.cos(tw)[:, None], np.sin(tw)[:, None]; x = S[None, :, 0] * ct - S[None, :, 1] * st; y = S[None, :, 0] * st + S[None, :, 1] * ct; v = (P[:, None] + (x[..., None] * Ns[:, None] + y[..., None] * Bs[:, None]) * r[:, None, None]).reshape(-1, 3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    rep = np.stack([np.repeat(s, n), (x * r[:, None]).ravel(), (y * r[:, None]).ravel()], 1); f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m if ferme else m - 1) for j in range(n)]
    if not ferme and bouts: f += [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    return maille(nom, v, f, mat, repere=rep, angle=angle)
def corde(nom, pts, r, mat, brins=3, pas=None, n=8):
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pas = pas or r * 7; k = max(8, int(s[-1] / pas * 10)); u = np.linspace(0, s[-1], k); Q = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.cross(T, [0.31, 0.2, 0.93]); N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N)
    for b in range(brins): a = u / pas * TAU + b * TAU / brins; tube(f'{nom}{b}', Q + (np.cos(a)[:, None] * N + np.sin(a)[:, None] * B) * r * 0.52, r * 0.55, mat, n)
def sphere(nom, r, mat, pos=(0, 0, 0), rot=(0, 0, 0), n=20, deforme=None, fil=False):
    r = r if hasattr(r, '__len__') else (r, r, r); th = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 1); return tour(nom, [(math.cos(t), math.sin(t)) for t in th], mat, pos, rot, n, 1, lambda v: (deforme(v * r) if deforme else v * r), fil, 80)
def forme(nom, sdf, lo, hi, h, mat, cible=6000, angle=60):
    """Une forme libre, donnée par sa fonction de distance (tableau de points -> distances)."""
    from skimage.measure import marching_cubes; import fast_simplification
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = sdf(g.reshape(-1, 3)).reshape(g.shape[:3]); v, f, _, _ = marching_cubes(d, 0.0, gradient_direction='ascent'); v = v * h + lo
    if len(f) > cible: v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=cible, agg=4)
    e = h * 0.4      # les points reviennent sur la vraie surface
    for _ in range(3): d = sdf(v); G = np.stack([sdf(v + np.eye(3)[i] * e) - sdf(v - np.eye(3)[i] * e) for i in range(3)], 1) / (2 * e); v = v - np.clip(d, -h, h)[:, None] * G / (G * G).sum(1).clip(0.2)[:, None]
    o = maille(nom, v, f, mat, angle=angle, alea=0.5); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
def ellipse(p, c, r): q = (p - np.array(c)) / r; k = np.linalg.norm(q, axis=1); return (k - 1) * min(r)
def capsule(p, a, b, r, r2=None): a, b = np.array(a, float), np.array(b, float); h = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - h[:, None] * (b - a), axis=1) - (r if r2 is None else r + (r2 - r) * h)
def contour(nom, pts, e, mat, pos=(0, 0, 0), rot=(0, 0, 0), ar=0.0, trous=(), seg=2, angle=30, fil='x'):
    """Une silhouette (x, z) découpée dans une plaque d'épaisseur e, face vers -y. fil : le sens du bois, 'x' ou 'z'."""
    c = bpy.data.curves.new(nom, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(e / 2 - ar, 1e-5); c.bevel_depth = ar; c.bevel_resolution = seg
    for q in (pts, *trous): s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.use_cyclic_u = True; [setattr(s.points[i], 'co', (x[0], x[1], 0, 1)) for i, x in enumerate(q)]
    o = bpy.data.objects.new('_', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); [me.uv_layers.remove(x) for x in list(me.uv_layers)]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); me.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); c_ = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c_); c_ = c_.reshape(-1, 3); return place(_objet(nom, me, mat, c_ if fil == 'x' else c_[:, [2, 0, 1]], angle), pos, rot)
def texte(nom, t, h, e, mat, pos=(0, 0, 0), rot=(0, 0, 0), ar=0.0, police='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', arc=None):
    c = bpy.data.curves.new(nom, 'FONT'); c.body = t; c.font = bpy.data.fonts.load(police, check_existing=True); c.size = h * 1.44; c.align_x = 'CENTER'; c.extrude = max(e / 2 - ar, 1e-5); c.bevel_depth = ar; c.resolution_u, c.bevel_resolution = TEXTE
    o = bpy.data.objects.new('_', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.materials.clear(); [me.uv_layers.remove(x) for x in list(me.uv_layers)]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free(); me.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    if arc:
        for v in me.vertices: a = v.co.x / arc; q = arc + v.co.z; v.co.x, v.co.z = math.sin(a) * q, math.cos(a) * q - arc
    return place(_objet(nom, me, mat, angle=30), pos, rot)
def image_plane(nom, w, h, mat, pos=(0, 0, 0), rot=(0, 0, 0)):
    o = maille(nom, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], mat); u = o.data.uv_layers.new(name='image'); u.data.foreach_set('uv', np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]).ravel()); return place(o, pos, rot)


# ---------------------------------------------------------------- les matières
class N:
    """Petit constructeur de matières (repris de l'habillage 3000)."""
    def __init__(s, nom): s.m = bpy.data.materials.new(nom); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n('ShaderNodeOutputMaterial')
    def n(s, typ, ins={}, **kw):
        x = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in ins.items(): s.set(x.inputs[k], v)
        return x
    def set(s, i, v):
        if hasattr(v, 'is_output'): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if i.type == 'RGBA' and len(v) == 3 else v
    def math(s, op, a, b=0.0, c=None, clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b)
        if c is not None: s.set(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'): x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def rampe(s, f, pts):
        x = s.n('ShaderNodeValToRGB'); e = x.color_ramp
        while len(e.elements) < len(pts): e.elements.new(.5)
        for q, (p, c) in zip(e.elements, pts): q.position = p; q.color = (*c, 1)
        s.set(x.inputs[0], f); return x.outputs[0]
    def seuil(s, f, a, b): x = s.n('ShaderNodeMapRange', {0: f, 1: a, 2: b, 3: 0.0, 4: 1.0}, interpolation_type='SMOOTHSTEP'); return x.outputs[0]
    def rep(s, ech=(1, 1, 1)): a = s.n('ShaderNodeAttribute', attribute_name='repere'); return s.n('ShaderNodeVectorMath', {0: a.outputs['Vector'], 1: ech}, operation='MULTIPLY').outputs[0]
    def alea(s): return s.n('ShaderNodeAttribute', attribute_name='alea').outputs['Fac']
    def bruit(s, v, e=1.0, d=4.0, r=0.55, dist=0.0): return s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': e, 'Detail': d, 'Roughness': r, 'Distortion': dist}).outputs[0]
    def arete(s, r=0.004):      # 1 sur les arêtes usées
        b = s.n('ShaderNodeBevel', {'Radius': r}, samples=4).outputs[0]; g = s.n('ShaderNodeNewGeometry').outputs['Normal']; d = s.n('ShaderNodeVectorMath', {0: b, 1: g}, operation='DOT_PRODUCT').outputs['Value']; return s.seuil(d, 0.985, 0.80)
    def creux(s, d=0.03): return s.math('SUBTRACT', 1.0, s.seuil(s.n('ShaderNodeAmbientOcclusion', {'Distance': d}, samples=5).outputs['AO'], 0.15, 0.95))      # 1 dans les recoins
    def relief(s, h, d, f=1.0, n=None):
        b = s.n('ShaderNodeBump', {'Height': h, 'Distance': d, 'Strength': f})
        if n is not None: s.set(b.inputs['Normal'], n)
        return b.outputs[0]
    def fin(s, coul, rug=0.5, metal=0.0, normale=None, emi=None, force=1.0, sss=0.0):
        k = {'Base Color': coul, 'Roughness': rug, 'Metallic': metal}
        if normale is not None: k['Normal'] = normale
        if emi is not None: k['Emission Color'] = emi; k['Emission Strength'] = force
        b = s.n('ShaderNodeBsdfPrincipled', k); s.t.links.new(b.outputs[0], s.out.inputs[0]); s.m['sss'] = sss; return s.m
_M = {}
def une(f):      # une matière n'est construite qu'une fois par fichier
    def g(*a, **k):
        c = (f.__name__, a, tuple(sorted(k.items())))
        if c not in _M: _M[c] = f(*a, **k)
        return _M[c]
    return g
BOIS = {'chene': ((.090, .042, .016), (.235, .125, .052), (.36, .205, .095)), 'fonce': ((.020, .0095, .0045), (.060, .028, .012), (.115, .057, .026)), 'clair': ((.25, .135, .058), (.47, .29, .145), (.62, .415, .235)), 'rouge': ((.055, .012, .006), (.155, .038, .017), (.25, .075, .034)), 'olivier': ((.075, .035, .012), (.30, .165, .065), (.47, .29, .13))}
@une
def bois(t='chene', usure=1.0, cire=0.0):
    m = N('bois_' + t); a, b, c = BOIS[t]; al = m.alea(); gros = m.math('ADD', m.math('MULTIPLY', m.bruit(m.rep((0.7, 5, 5)), 1.0, 2, 0.5), 1.7), m.math('MULTIPLY', m.bruit(m.rep((1.3, 17, 17)), 1.0, 2, 0.5), 0.55)); s = m.n('ShaderNodeSeparateXYZ', {0: m.rep()}); y = m.math('ADD', s.outputs[1], m.math('MULTIPLY_ADD', al, 0.12, 0.02)); z = m.math('ADD', s.outputs[2], m.math('MULTIPLY_ADD', al, -0.07, 0.05))
    r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', y, y), m.math('MULTIPLY', z, z))); cerne = m.math('FRACT', m.math('MULTIPLY_ADD', gros, 2.8, m.math('MULTIPLY', r, 78.0))); cerne = m.math('MULTIPLY', m.seuil(cerne, 0.0, 0.72), m.math('SUBTRACT', 1.0, m.seuil(cerne, 0.80, 1.0)))
    fib = m.bruit(m.rep((5, 330, 330)), 1.0, 3, 0.65); pore = m.seuil(m.bruit(m.rep((14, 620, 620)), 1.0, 1, 0.5), 0.60, 0.72); tache = m.bruit(m.rep((3, 9, 9)), 1.0, 5, 0.6)
    noeud = m.n('ShaderNodeTexVoronoi', {'Vector': m.rep((1.7, 5.2, 5.2)), 'Scale': 1.0}, feature='F1').outputs['Distance']; noeud = m.math('SUBTRACT', 1.0, m.seuil(noeud, 0.03, 0.13))
    k = m.math('ADD', m.math('MULTIPLY', cerne, 0.30), m.math('ADD', m.math('MULTIPLY', fib, 0.55), m.math('MULTIPLY_ADD', tache, 0.35, m.math('MULTIPLY_ADD', al, 0.26, -0.24)))); col = m.rampe(k, [(0.16, a), (0.5, b), (0.86, c)]); col = m.mix(m.math('MULTIPLY', pore, 0.55), col, tuple(x * 0.5 for x in a)); col = m.mix(m.math('MULTIPLY', noeud, 0.8), col, tuple(x * 0.6 for x in a))
    ar = m.math('MULTIPLY', m.arete(0.005), m.seuil(tache, 0.30, 0.62)); col = m.mix(m.math('MULTIPLY', ar, 0.55 * usure), col, tuple(min(1, x * 1.35 + 0.02) for x in c)); cr = m.creux(0.035); col = m.mix(m.math('MULTIPLY', cr, 0.72), col, tuple(x * 0.35 for x in a))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', cerne, 0.16), m.math('MULTIPLY', fib, 0.7)), m.math('MULTIPLY', pore, 0.8)); rug = m.math('ADD', m.math('MULTIPLY_ADD', fib, 0.22, 0.42 - 0.22 * cire), m.math('MULTIPLY', cr, 0.25)); return m.fin(col, rug, 0.0, m.relief(h, 0.0011, 0.85))
METAL = {'laiton': ((.86, .56, .20), (.20, .105, .035), .17), 'cuivre': ((.87, .40, .21), (.17, .06, .03), .20), 'fer': ((.115, .112, .115), (.020, .017, .016), .46), 'etain': ((.52, .51, .49), (.10, .097, .09), .33), 'acier': ((.62, .63, .65), (.20, .20, .21), .20), 'or': ((1.0, .70, .27), (.35, .17, .045), .16)}
@une
def metal(t='laiton', martele=0.0, rouille=0.0, rel=None):
    m = N('metal_' + t); a, b, ru = METAL[t]; p = m.rep(); z = m.bruit(p, 14, 6, 0.65); f = m.bruit(p, 130, 3, 0.6); cr = m.creux(0.02); ar = m.arete(0.003); pat = m.math('ADD', m.seuil(z, 0.50, 0.78), m.math('MULTIPLY', cr, 1.25), clamp=True); pat = m.math('MULTIPLY', pat, m.math('MULTIPLY_ADD', ar, -0.85, 1.0)); col = m.mix(m.math('MULTIPLY', pat, 0.82), a, b); col = m.mix(m.math('MULTIPLY', ar, 0.5), col, tuple(min(1, x * 1.25 + 0.04) for x in a)); me = m.math('MULTIPLY_ADD', pat, -0.25, 1.0)
    rug = m.math('ADD', m.math('MULTIPLY_ADD', f, 0.16, ru - 0.07), m.math('MULTIPLY', pat, 0.30))
    if rouille: q = m.math('MULTIPLY', m.seuil(m.bruit(p, 22, 8, 0.7), 0.50, 0.66), rouille); col = m.mix(q, col, m.mix(f, (.16, .045, .014), (.30, .105, .030))); me = m.math('MULTIPLY', me, m.math('MULTIPLY_ADD', q, -0.9, 1.0)); rug = m.math('ADD', rug, m.math('MULTIPLY', q, 0.35))
    h = m.math('MULTIPLY', f, 0.25)
    if martele: h = m.math('ADD', h, m.math('MULTIPLY', m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 62.0}, feature='SMOOTH_F1').outputs['Distance'], martele * 2.2))
    return m.fin(col, rug, me, m.relief(h, rel or {'or': 0.0002, 'laiton': 0.0005, 'fer': 0.0016}.get(t, 0.0006), 0.7))
@une
def uni(nom, c, rug=0.5, var=0.12, grain=60.0, rel=0.0006, sss=0.0, c2=None, usure=None):
    """Matière simple mais vivante : cire, céramique, pierre, pâte, cuir... c2 : couleur des taches ; usure : couleur mise à nu sur les arêtes."""
    m = N(nom); p = m.rep(); z = m.bruit(p, grain * 0.22, 5, 0.6); f = m.bruit(p, grain, 4, 0.65); cr = m.creux(0.03); col = m.mix(m.seuil(z, 0.36, 0.68), c, c2 or tuple(x * (1 - var * 2.4) for x in c)); col = m.mix(m.math('MULTIPLY', cr, 0.55), col, tuple(x * 0.30 for x in (c2 or c)))
    if usure: col = m.mix(m.math('MULTIPLY', m.arete(0.004), m.seuil(z, 0.38, 0.58)), col, usure)
    return m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, var, rug - var * 0.5), m.math('MULTIPLY', cr, 0.15)), 0.0, m.relief(m.math('MULTIPLY_ADD', f, 0.6, z), rel * 2.2, 0.8), sss=sss)
@une
def pierre(c=(.36, .325, .28), c2=(.20, .175, .15)):
    m = N('pierre'); p = m.rep(); al = m.alea(); z = m.bruit(p, 7, 8, 0.65); f = m.bruit(p, 60, 6, 0.72); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 26.0}, feature='F1').outputs['Distance']; col = m.mix(m.seuil(z, 0.33, 0.68), c, c2); col = m.mix(m.math('MULTIPLY', al, 0.42), col, (.44, .33, .235)); col = m.mix(m.math('MULTIPLY', m.seuil(f, 0.56, 0.70), 0.5), col, tuple(x * 0.4 for x in c2)); col = m.mix(m.math('MULTIPLY', m.arete(0.012), 0.45), col, tuple(min(1, x * 1.4) for x in c)); col = m.mix(m.math('MULTIPLY', m.creux(0.05), 0.75), col, (.035, .028, .023)); h = m.math('ADD', m.math('MULTIPLY', z, 1.0), m.math('ADD', m.math('MULTIPLY', f, 0.55), m.math('MULTIPLY', v, 0.25))); return m.fin(col, m.math('MULTIPLY_ADD', f, 0.2, 0.68), 0.0, m.relief(h, 0.010, 0.8))
@une
def peinte(nom, chemin, rug=0.5, metal=0.0, rel=0.0, grain=0.0, vieux=0.0):
    """Une image dessinée en code (étiquette, enseigne, cadran), posée sur l'UV « image »."""
    m = N(nom); u = m.n('ShaderNodeUVMap', uv_map='image').outputs[0]; i = m.n('ShaderNodeTexImage', {0: u}); i.image = bpy.data.images.load(chemin, check_existing=True); i.extension = 'EXTEND'; c = i.outputs[0]; z = m.bruit(m.rep(), 26, 6, 0.65)
    if vieux: c = m.mix(m.math('MULTIPLY', m.seuil(z, 0.46, 0.74), vieux), c, (.20, .125, .060), 'MULTIPLY')
    return m.fin(c, m.math('MULTIPLY_ADD', z, 0.2, rug - 0.1), metal, m.relief(z, 0.0008, 0.5 if grain else 0.15))
def verre(nom='verre', c=(.97, .985, .975), rug=0.02, ior=1.5): m = L.matiere(nom, c, rug, 0, 1.0, ior); m['vif'] = 1; return m
def lueur(nom, c, f): m = L.matiere(nom, (0, 0, 0), 0.5, emi=c, force=f); m['vif'] = 1; return m


# ---------------------------------------------------------------- la cuisson : toutes les matières calculées deviennent un seul jeu de textures
def cuire(nom, res=2048, ech=12, pose=True):
    """Assemble les pièces, les déplie, peint couleur + rugosité + métal + relief dans des textures ; le verre et les lumières gardent leur matière à part. Rend les objets finis."""
    import xatlas
    s = bpy.context.scene; bpy.ops.object.select_all(action='DESELECT'); vifs, mats = {}, []
    for o in PIECES:
        if o.data.materials[0].get('vif'): vifs.setdefault(o.data.materials[0].name, []).append(o)
        else: mats.append(o)
    def joindre(l, n):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]
        if len(l) > 1: bpy.ops.object.join()
        l[0].name = l[0].data.name = n; return l[0]
    out = [joindre(l, f'{nom}_{k}') for k, l in vifs.items()]
    if mats:
        o = joindre(mats, nom); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); n = len(me.polygons); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.empty(n * 3, np.int32); me.loops.foreach_get('vertex_index', f)
        at = xatlas.Atlas(); at.add_mesh(v.reshape(-1, 3), f.reshape(-1, 3).astype(np.uint32)); c = xatlas.ChartOptions(); c.max_iterations = 1; c.normal_deviation_weight = 1.2; po = xatlas.PackOptions(); po.resolution = res; po.padding = 5; po.bilinear = True; po.bruteForce = False; at.generate(c, po); _, fi, uv = at[0]; t = max(at.width, at.height)
        if len(fi) != n: raise ValueError('dépliage')
        lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', (uv * [at.width / t, at.height / t])[fi.ravel()].astype(np.float32).ravel()); me.uv_layers.active = lay; lay.active_render = True
        s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.render.bake.margin = 8; s.render.bake.margin_type = 'EXTEND'; s.render.bake.use_clear = True; [setattr(x, 'hide_render', True) for x in out]
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; T = {}
        def passe(k, brancher, typ, e):
            im = bpy.data.images.new(k, res, res, alpha=False, float_buffer=True, is_data=True); tmp = []
            for m in {x.name: x for x in me.materials}.values():
                tr = m.node_tree; b = next(x for x in tr.nodes if x.type == 'BSDF_PRINCIPLED'); q = tr.nodes.new('ShaderNodeTexImage'); q.image = im; tr.nodes.active = q; tmp.append((tr, q))
                if brancher:
                    em = tr.nodes.new('ShaderNodeEmission'); tmp.append((tr, em)); brancher(tr, b, em, tmp); so = next(x for x in tr.nodes if x.type == 'OUTPUT_MATERIAL'); tr.links.new(em.outputs[0], so.inputs[0])
            s.cycles.samples = e; bpy.ops.object.bake(type=typ); a = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
            for tr, q in tmp: tr.nodes.remove(q)
            for m in {x.name: x for x in me.materials}.values(): tr = m.node_tree; tr.links.new(next(x for x in tr.nodes if x.type == 'BSDF_PRINCIPLED').outputs[0], next(x for x in tr.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
            return a.reshape(res, res, 4)[::-1, :, :3]
        def source(tr, b, i, vers):
            if b.inputs[i].is_linked: tr.links.new(b.inputs[i].links[0].from_socket, vers)
            else: x = b.inputs[i].default_value; vers.default_value = x if vers.type == 'RGBA' or not hasattr(x, '__len__') else x[0]
        def coul(tr, b, em, tmp): source(tr, b, 'Base Color', em.inputs[0])
        def mat(tr, b, em, tmp): c = tr.nodes.new('ShaderNodeCombineColor'); tmp.append((tr, c)); c.inputs[0].default_value = b.id_data and next(m for m in bpy.data.materials if m.node_tree == tr).get('sss', 0.0); source(tr, b, 'Roughness', c.inputs[1]); source(tr, b, 'Metallic', c.inputs[2]); tr.links.new(c.outputs[0], em.inputs[0])
        import maille as M; oct_ = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
        T['couleur'] = oct_(M.srgb(passe('couleur', coul, 'EMIT', ech))); T['matiere'] = oct_(passe('matiere', mat, 'EMIT', ech)); T['relief'] = oct_(passe('relief', None, 'NORMAL', ech))
        for l in list(me.uv_layers):
            if l.name != 'UVMap': me.uv_layers.remove(l)
        for a in ('repere', 'alea'): me.attributes.remove(me.attributes[a])
        me.materials.clear(); me.materials.append(L.matiere_tex(nom, T, res)); me.polygons.foreach_set('material_index', np.zeros(n, np.int32)); [setattr(x, 'hide_render', False) for x in out]; out.insert(0, o)
    for o in out:
        for a in ('repere', 'alea'):
            if a in o.data.attributes: o.data.attributes.remove(o.data.attributes[a])
    if len(out) > 1:
        e = bpy.data.objects.new(nom, None); out[0].name = nom + '_corps'; e.name = nom; L.lier(e); [setattr(o, 'parent', e) for o in out]
    PIECES.clear(); return out
def neuf(graine=7):
    global R
    L.vider(); PIECES.clear(); _M.clear(); R = np.random.default_rng(graine)
def ranger(dos, nom, cat, quoi, res=2048, ech=12, **k):
    ob = cuire(nom, res, ech); v = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in ob]); nt = sum(len(o.data.polygons) if o is ob[0] else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ob); p = f'{dos}/{cat}/{nom}.glb'; ko = L.exporter(p, False, False); os.makedirs(dos + '/fiches', exist_ok=True)
    json.dump(dict(nom=nom, categorie=cat, fichier=f'{cat}/{nom}.glb', quoi=quoi, triangles=nt, dimensions=[round(float(x), 3) for x in np.ptp(v, 0)], octets=ko, actions=[], source='atelier', **k), open(f'{dos}/fiches/{nom}.json', 'w'), ensure_ascii=False); print('FAIT', nom, nt, np.ptp(v, 0).round(2), round(ko / 1e6, 2), flush=True)
def adopter(objs):
    """Fait entrer dans l'atelier des objets d'une scène Blender déjà écrite (habillage 3000, médaille) : maillages figés, une pièce par matière. Lumières et verres gardent une matière simple."""
    dg = bpy.context.evaluated_depsgraph_get(); lots = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); W = o.matrix_world.copy(); lots.append((o.name, me, W))
    for nom, me, W in lots:
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); ms = list(me.materials) or [None]; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
        for k in np.unique(mi):
            q = me.copy()
            if len(np.unique(mi)) > 1: bm = bmesh.new(); bm.from_mesh(q); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES'); bm.to_mesh(q); bm.free(); q.polygons.foreach_set('material_index', np.zeros(len(q.polygons), np.int32))
            m = ms[min(k, len(ms) - 1)]; q.materials.clear(); q.transform(W)
            if W.determinant() < 0: q.flip_normals()
            if m is None: continue
            b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None); e = next((x for x in m.node_tree.nodes if x.type == 'EMISSION'), None)
            if b is None: m2 = _M.setdefault(m.name, None) or lueur(m.name + '_vif', tuple(e.inputs[0].default_value)[:3] if e else (0, 0, 0), min(e.inputs[1].default_value, 12) if e else 0); _M[m.name] = m2
            elif b.inputs['Transmission Weight'].default_value > .5: m2 = _M.get(m.name) or verre(m.name + '_vif', tuple(b.inputs['Base Color'].default_value)[:3], b.inputs['Roughness'].default_value, b.inputs['IOR'].default_value); _M[m.name] = m2
            else:
                m2 = m
                for t in [x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and not x.inputs[0].is_linked]: u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'image'; m.node_tree.links.new(u.outputs[0], t.inputs[0])      # sinon l'image suivrait le nouveau dépliage
            if 'repere' in q.attributes: q.attributes.remove(q.attributes['repere'])
            n = len(q.vertices); q.attributes.new('repere', 'FLOAT_VECTOR', 'POINT'); a = q.attributes.new('alea', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.full(n, R.random(), np.float32)); q.materials.append(m2); o = bpy.data.objects.new(nom + str(k), q); bpy.context.scene.collection.objects.link(o); PIECES.append(o)
            for u in q.uv_layers: u.name = 'image'
            if len(q.uv_layers) > 1: raise ValueError('deux dépliages')
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
def alleger_pieces(cible):
    """Ramène l'ensemble des pièces à environ cible triangles, les grosses d'abord."""
    t = {o: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PIECES}; tot = sum(t.values())
    if tot <= cible: return
    lo, hi = 0, max(t.values())
    for _ in range(30): mi = (lo + hi) / 2; lo, hi = (mi, hi) if sum(min(x, mi) for x in t.values()) < cible else (lo, mi)
    for o, x in t.items():
        if x > lo: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = max(lo / x, .004); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
