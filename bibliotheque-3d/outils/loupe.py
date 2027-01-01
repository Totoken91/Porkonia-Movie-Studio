"""La finition « loupe » : des modèles qui tiennent en très gros plan.
Trois couches : 1. sculpter() use et adoucit la vraie géométrie ; 2. cuire() peint couleur, relief, rugosité, métal et ombre des creux en 4096 ;
3. une texture de détail par famille de matière (fibres, pores, trame, rayures), répétée sur un second dépliage en mètres, prend le relais quand on colle le nez dessus.
    python loupe.py details ../details      refait les textures de détail"""
import sys, os, math, json, time, numpy as np
TAU = 2 * math.pi
# famille : (taille du carreau en mètres, force du relief, force sur la couleur, force sur la rugosité)
FAMILLES = {'bois': (.040, .55, .55, .30), 'metal': (.045, .30, .18, .45), 'peau': (.050, .35, .16, .25), 'tissu': (.022, .90, .55, .20), 'pierre': (.070, .80, .50, .25), 'croute': (.030, .75, .45, .25), 'lisse': (.050, .12, .10, .22), 'papier': (.030, .45, .20, .15), 'plante': (.018, .55, .35, .25), 'poil': (.030, .85, .60, .20)}


# ---------------------------------------------------------------- les textures de détail (elles se répètent sans couture)
def _fft(n, kx, ky, g, bas=0.0):
    r = np.random.default_rng(g); f = np.fft.rfft2(r.normal(size=(n, n))); x = np.fft.rfftfreq(n, 1 / n)[None]; y = np.fft.fftfreq(n, 1 / n)[:, None]; q = (x / kx) ** 2 + (y / ky) ** 2; f *= np.exp(-q) * (q > bas); a = np.fft.irfft2(f, (n, n)); return a / a.std()
def _cellules(n, k, g):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(g); i = np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2); p = ((i + r.uniform(.05, .95, i.shape)) / k) % 1; y, x = np.mgrid[:n, :n]; q = np.stack([x, y], -1).reshape(-1, 2) / n; d, _ = cKDTree(p, boxsize=1).query(q, 2); return d[:, 0].reshape(n, n) * k, d[:, 1].reshape(n, n) * k
_s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def details(dos, n=1024):
    """Rouge et vert : la pente du relief ; bleu : le creux (0,5 neutre), qui assombrit et dépolit."""
    from PIL import Image
    H = {}
    fib = _fft(n, 5, 150, 1); fin = _fft(n, 14, 380, 2); pore = _s(_fft(n, 9, 95, 3), 1.5, 2.3); H['bois'] = .45 * fib + .30 * fin - 2.6 * pore, 1.0
    r = np.random.default_rng(4); ray = np.zeros((n, n))
    for _ in range(420):
        x, y, a, l = r.uniform(0, n), r.uniform(0, n), r.uniform(0, math.pi), r.uniform(20, 420); t = np.arange(0, l, .5); w = r.uniform(.3, 1) * np.sin(np.pi * t / l); a = a + t * r.normal(0, 4e-4); np.minimum.at(ray, ((y + np.cumsum(np.sin(a)) * .5).astype(int) % n, (x + np.cumsum(np.cos(a)) * .5).astype(int) % n), -w)
    from scipy.ndimage import gaussian_filter as G
    H['metal'] = 3.2 * G(ray, .8, mode='wrap') + .28 * _fft(n, 160, 160, 5) - 1.6 * _s(_fft(n, 60, 60, 6), 2.6, 3.4), .8
    a, b = _cellules(n, 46, 7); a2, _ = _cellules(n, 21, 8); H['peau'] = 1.7 * _s(b - a, 0, .45) - 2.4 * (1 - _s(a2, .05, .24)) + .22 * _fft(n, 90, 90, 9), 1.0
    y, x = np.mgrid[:n, :n] / n; k = 32; jx, jy = .10 * _fft(n, 3, 40, 10), .10 * _fft(n, 40, 3, 11); u, v = x * k + jy * .5, y * k + jx * .5; ch = np.abs(np.sin(np.pi * u)) ** .6; tr = np.abs(np.sin(np.pi * v)) ** .6; dessus = ((np.floor(u) + np.floor(v)) % 2) > .5; ond = np.where(dessus, ch * (.45 + .55 * np.abs(np.sin(np.pi * v))), tr * (.45 + .55 * np.abs(np.sin(np.pi * u)))); H['tissu'] = 3.4 * ond + .30 * np.where(dessus, _fft(n, 260, 40, 12), _fft(n, 40, 260, 13)), 1.4
    H['pierre'] = .8 * _fft(n, 26, 26, 14) + .55 * _fft(n, 130, 130, 15) - 2.2 * _s(_fft(n, 40, 40, 16), 1.5, 2.5), 1.6
    a, b = _cellules(n, 26, 17); H['croute'] = .9 * _fft(n, 18, 18, 18) + .5 * _fft(n, 110, 110, 19) - 1.8 * (1 - _s(a, .10, .34)), 1.4
    H['lisse'] = .30 * _fft(n, 70, 70, 20) + 1.1 * G(ray, .9, mode='wrap') - 1.0 * _s(_fft(n, 80, 80, 21), 2.6, 3.3), .6
    H['papier'] = .7 * _fft(n, 60, 60, 22) + .8 * _fft(n, 9, 150, 23) * .6 + .5 * _fft(n, 220, 220, 24), .9
    H['poil'] = 1.0 * _fft(n, 3, 110, 27) + .5 * _fft(n, 5, 330, 28), 1.0
    a, b = _cellules(n, 30, 25); H['plante'] = 2.0 * _s(b - a, 0, .35) + .3 * _fft(n, 150, 150, 26), 1.0
    os.makedirs(dos, exist_ok=True)
    for k, (h, p) in H.items():
        h = h - h.mean(); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * p; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * p; z = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); a = np.stack([-gx * z * .5 + .5, gy * z * .5 + .5, np.clip(.5 + h / h.std() * .14, 0, 1)], -1); Image.fromarray((a * 255 + .5).astype(np.uint8)).save(f'{dos}/{k}.jpg', quality=90, subsampling=0)
if __name__ == '__main__' and sys.argv[1] == 'details': details(sys.argv[2]); sys.exit()


# ---------------------------------------------------------------- la géométrie
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import atelier as A, blend as L, maille as M
def tableau(me):
    me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); return v.reshape(-1, 3).astype(float), f.reshape(-1, 3)
def _attr(me, n, k): a = np.empty(len(me.vertices) * k, np.float32); me.attributes[n].data.foreach_get('vector' if k == 3 else 'value', a); return a.reshape(-1, k).astype(float)
def normales(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v)
    for i in range(3): np.add.at(o, f[:, i], n)
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-15)
def voisins(n, f):
    from scipy.sparse import coo_matrix
    e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; W = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); W.data[:] = 1; return W.multiply(1 / np.asarray(W.sum(1)).clip(1)).tocsr()
def transferer(v0, f0, X, v):
    """Les attributs X des points v0 lus à l'endroit le plus proche de v."""
    b = BVHTree.FromPolygons(v0.tolist(), f0.tolist()); q = [b.find_nearest(p) for p in v.tolist()]; i = np.array([x[2] for x in q]); p = np.array([x[0][:] for x in q]); t = v0[f0[i]]; a, c, d = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], p - t[:, 0]; aa, ac, cc, da, dc = (a * a).sum(1), (a * c).sum(1), (c * c).sum(1), (d * a).sum(1), (d * c).sum(1); D = (aa * cc - ac * ac).clip(1e-20); u = ((cc * da - ac * dc) / D).clip(0, 1); w = ((aa * dc - ac * da) / D).clip(0, 1); return X[f0[i, 0]] * (1 - u - w)[:, None] + X[f0[i, 1]] * u[:, None] + X[f0[i, 2]] * w[:, None]
def sculpter(o, vox=.0015, tris=20000, lis=3, use=.0015, grain=45.0, f=None, graine=1):
    """La pièce est reprise comme une sculpture : arêtes fondues, éclats là où ça cogne, puis f(points, normales, repere) déplace la surface (mètres)."""
    import fast_simplification
    v0, f0 = tableau(o.data); X = np.c_[_attr(o.data, 'repere', 3), _attr(o.data, 'alea', 1)]; mat = o.data.materials[0]
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.adaptivity = 0; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); v, t = tableau(me); bpy.data.meshes.remove(me); W = voisins(len(v), t)
    for _ in range(lis): v = v + .6 * (W @ v - v); v = v - .55 * (W @ v - v)      # lisse sans fondre
    n = normales(v, t)
    if use:
        s = v
        for _ in range(14): s = W @ s
        c = np.clip(((v - s) * n).sum(1) / (vox * 1.2), 0, 1); k = A._bruit(v, grain * 2.2, graine) * .6 + A._bruit(v, grain * 7, graine + 1) * .4; e = c * (.25 + 1.6 * np.clip(k - .55, 0, 1)); v = v - n * (e * use)[:, None]
        for _ in range(2): v = v + .5 * (W @ v - v)
    if f is not None: v = v + n * np.asarray(f(v, n, transferer(v0, f0, X, v)[:, :3]))[:, None]
    if len(t) > tris: v, t = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int32), target_count=int(tris), agg=5); v = v.astype(float)
    X = transferer(v0, f0, X, v); me = bpy.data.meshes.new(o.name); me.from_pydata(v.tolist(), [], t.tolist()); me.update(); a = me.attributes.new('repere', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', X[:, :3].astype(np.float32).ravel()); a = me.attributes.new('alea', 'FLOAT', 'POINT'); a.data.foreach_set('value', X[:, 3].astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(mat); o.data = me; return o


# ---------------------------------------------------------------- la cuisson
def famille(m, f, force=1.0, sss=None):
    """La famille de détail d'une matière : bois, metal, peau, tissu, pierre, croute, lisse, papier, plante."""
    m['famille'] = f; m['force_detail'] = force
    if sss is not None: m['sss'] = sss
    return m
def second_depliage(me):
    """Le dépliage « detail » : chaque face vue selon son axe dominant dans le repère de la pièce, en mètres ; u suit le fil."""
    r = _attr(me, 'repere', 3); f = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', f); q = r[f].reshape(-1, 3, 3); n = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); ax = n.argmax(1); uv = np.where(ax[:, None, None] == 0, q[:, :, [1, 2]], np.where(ax[:, None, None] == 1, q[:, :, [0, 2]], q[:, :, [0, 1]])); uv = uv - np.floor(uv.mean((1), keepdims=True) / 4) * 4; me.uv_layers.new(name='detail').data.foreach_set('uv', uv.reshape(-1, 2).astype(np.float32).ravel())
def _sortie_occlusion():
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    return g
def longues(me, F, garde):
    """Une longue face peut être visible au milieu et cachée à tous ses coins (barre entre deux boules, ardoise sous son cadre) : on la sonde avant de l'enlever."""
    from mathutils.bvhtree import BVHTree
    V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); T = V[F]; l = np.max([np.linalg.norm(T[:, i] - T[:, i - 1], axis=1) for i in range(3)], 0); diag = np.linalg.norm(np.ptp(V, axis=0)); C = np.nonzero(~garde & (l > diag * .006))[0]
    if not len(C): return garde
    b = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); g = np.random.default_rng(1); D = g.normal(size=(18, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; n = np.cross(T[C, 1] - T[C, 0], T[C, 2] - T[C, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; W = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (4, 4, 1), (1, 4, 4), (4, 1, 4)], float); W /= W.sum(1)[:, None]; garde = garde.copy()
    for i, k in enumerate(C):
        for w in W:
            p = w @ T[k] + n[i] * diag * 1e-5
            if any(b.ray_cast(p, (d if d @ n[i] > 0 else -d) + n[i] * .3, diag)[0] is None for d in D): garde[k] = True; break
    print('   longues faces gardées :', int(garde[C].sum()), 'sur', len(C), flush=True); return garde
def ecorcher(o, autres):
    """Enlève les faces que la lumière n'atteint jamais (dedans d'un tonneau, dessous d'un assemblage) : la texture sert à ce qui se voit."""
    s = bpy.context.scene; me = o.data; m = bpy.data.materials.new('ao'); m.use_nodes = True; vieux = list(me.materials); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', np.zeros(len(mi), np.int32)); T = m.node_tree; T.nodes.clear(); a = T.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 16; a.inputs['Distance'].default_value = 50; e = T.nodes.new('ShaderNodeEmission'); T.links.new(a.outputs['AO'], e.inputs[0]); T.links.new(e.outputs[0], T.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    c = me.color_attributes.new('vu', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = c; s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.cycles.use_denoising = False; [setattr(x, 'hide_render', True) for x in autres]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; s.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='EMIT'); s.render.bake.target = 'IMAGE_TEXTURES'; n = len(me.loops); q = np.empty(n * 4, np.float32); me.color_attributes['vu'].data.foreach_get('color', q); vu = q[::4] > .02; me.color_attributes.remove(me.color_attributes['vu'])
    f = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', f); pt = np.zeros(len(me.vertices), bool); pt[f[vu]] = True; F = f.reshape(-1, 3)
    for _ in range(2): g = pt[F].any(1); pt[F[g]] = True
    me.materials.clear(); [me.materials.append(x) for x in vieux]; me.polygons.foreach_set('material_index', mi); bpy.data.materials.remove(m); garde = longues(me, F, pt[F].any(1)); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~garde)[0]], context='FACES'); bm.to_mesh(me); bm.free(); print('   caché :', int((~garde).sum()), 'sur', len(garde), flush=True)
def masques(mats, passe, r, uv):
    """Creux et arêtes (des lancers de rayons, très chers) sont cuits une seule fois à demi-taille ; les matières les lisent ensuite dans une image."""
    t0 = time.time(); L_ = {}
    for m in mats:
        T = m.node_tree; L_[m.name] = [n.outputs['AO'] for n in T.nodes if n.type == 'AMBIENT_OCCLUSION'] + [n.outputs['Value'] for n in T.nodes if n.type == 'VECT_MATH' and n.operation == 'DOT_PRODUCT' and any(l.from_node.type == 'BEVEL' for i in n.inputs for l in i.links)]
    k = max([len(x) for x in L_.values()] + [0]); ims = []; nm = {id(m.node_tree): m.name for m in mats}
    for d in range(0, k, 3):
        def br(tr, b, em, tmp):
            c = tr.nodes.new('ShaderNodeCombineColor'); tmp.append((tr, c)); [tr.links.new(s, c.inputs[i]) for i, s in enumerate(next(L_[m.name] for m in mats if m.node_tree == tr)[d:d + 3])]; tr.links.new(c.outputs[0], em.inputs[0])
        a = passe('masque', br, 'EMIT', 3, r); im = bpy.data.images.new(f'masque{d}', r, r, alpha=False, float_buffer=True, is_data=True); q = np.ones((r, r, 4), np.float32); q[..., :3] = a[::-1]; im.pixels.foreach_set(q.ravel()); im.update(); im.pack(); ims.append(im)
    for m in mats:
        T = m.node_tree
        for d in range(0, len(L_[m.name]), 3):
            u = T.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; t = T.nodes.new('ShaderNodeTexImage'); t.image = ims[d // 3]; T.links.new(u.outputs[0], t.inputs[0]); s = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(t.outputs[0], s.inputs[0])
            for i, so in enumerate(L_[m.name][d:d + 3]):
                for l in list(so.links): T.links.new(s.outputs[i], l.to_socket)
        for n in [n for n in T.nodes if n.type in ('AMBIENT_OCCLUSION', 'BEVEL')]: T.nodes.remove(n)
    print('   masques :', k, 'en', round(time.time() - t0), 's', flush=True)
def cuire(nom, res=4096, ech=4, dao=None):
    import xatlas
    s = bpy.context.scene; vifs, mats = {}, []
    for o in A.PIECES:
        if o.data.materials[0].get('vif'): vifs.setdefault(o.data.materials[0].name, []).append(o)
        else: mats.append(o)
    def joindre(l, n):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]
        if len(l) > 1: bpy.ops.object.join()
        l[0].name = l[0].data.name = n; return l[0]
    out = [joindre(l, f'{nom}_{k}') for k, l in vifs.items()]
    if not mats: return out      # une pièce toute en verre : rien à cuire
    o = joindre(mats, nom); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ecorcher(o, out); aire = sum(p.area for p in me.polygons); res = res or (2048 if aire < .085 else 4096); dao = dao or min(.12, max(.02, .14 * max(o.dimensions))); n = len(me.polygons); v, _ = tableau(me); f = np.empty(n * 3, np.int32); me.loops.foreach_get('vertex_index', f)
    at = xatlas.Atlas(); at.add_mesh((v * 1000).astype(np.float32), f.reshape(-1, 3).astype(np.uint32)); c = xatlas.ChartOptions(); c.max_iterations = 1; c.normal_deviation_weight = 1.0; c.max_cost = 4.0; po = xatlas.PackOptions(); po.resolution = res; po.padding = 6; po.bilinear = True; po.bruteForce = False; at.generate(c, po); _, fi, uv = at[0]; t = max(at.width, at.height)
    if len(fi) != n: raise ValueError('dépliage')
    w_ = uv[fi]; a_, b_ = w_[:, 1] - w_[:, 0], w_[:, 2] - w_[:, 0]; nul = (np.abs(a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]) < 1e-9).sum(); print('   faces sans dépliage :', nul, flush=True)      # xatlas jette les faces de moins de 1e-7 : on lui parle en millimètres
    lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', (uv * [at.width / t, at.height / t])[fi.ravel()].astype(np.float32).ravel()); second_depliage(me); lay = me.uv_layers['UVMap']; me.uv_layers.active = lay; lay.active_render = True; print('  ', nom, n, 'triangles,', c.max_cost and len(set(at[0][0])), 'points, un point de texture =', round(1000 * math.sqrt(aire / .62) / res, 3), 'mm', flush=True)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.render.bake.margin = 10; s.render.bake.margin_type = 'EXTEND'; s.render.bake.use_clear = True; [setattr(x, 'hide_render', True) for x in out]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; uniq = list({x.name: x for x in me.materials}.values())
    bs = lambda tr: next(x for x in tr.nodes if x.type == 'BSDF_PRINCIPLED'); so = lambda tr: next(x for x in tr.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]
    def passe(k, br, typ, e, r):
        im = bpy.data.images.new(k, r, r, alpha=False, float_buffer=True, is_data=True); tmp = []
        for m in uniq:
            tr = m.node_tree; q = tr.nodes.new('ShaderNodeTexImage'); q.image = im; tr.nodes.active = q; tmp.append((tr, q))
            if br: em = tr.nodes.new('ShaderNodeEmission'); tmp.append((tr, em)); br(tr, bs(tr), em, tmp); tr.links.new(em.outputs[0], so(tr))
        s.cycles.samples = e; bpy.ops.object.bake(type=typ); a = np.empty(r * r * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
        for tr, q in tmp: tr.nodes.remove(q)
        for m in uniq: m.node_tree.links.new(bs(m.node_tree).outputs[0], so(m.node_tree))
        return a.reshape(r, r, 4)[::-1, :, :3]
    def source(tr, b, i, vers):
        if b.inputs[i].is_linked: tr.links.new(b.inputs[i].links[0].from_socket, vers)
        else: x = b.inputs[i].default_value; vers.default_value = x if vers.type == 'RGBA' or not hasattr(x, '__len__') else x[0]
    def coul(tr, b, em, tmp): source(tr, b, 'Base Color', em.inputs[0])
    def mat(tr, b, em, tmp):
        c = tr.nodes.new('ShaderNodeCombineColor'); ao = tr.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = dao; tmp += [(tr, c), (tr, ao)]; tr.links.new(ao.outputs['AO'], c.inputs[0]); source(tr, b, 'Roughness', c.inputs[1]); source(tr, b, 'Metallic', c.inputs[2]); tr.links.new(c.outputs[0], em.inputs[0])
    ech = ech or (1 if res >= 4096 else 3)      # 0 : au choix de l'atelier. Un seul rayon par point suffit en 4096, les masques étant déjà des images lisses
    masques(uniq, passe, res // 2, lay.name); o8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); t0 = time.time(); re = passe('relief', None, 'NORMAL', ech, res); from scipy.ndimage import distance_transform_edt as edt; from PIL import Image
    trous = ~((re.max(-1) > .02) & ((re[..., 2] > .30) | (re.min(-1) > .05))); ix = edt(trous, return_distances=False, return_indices=True); bouche = lambda a, ix: a[ix[0], ix[1]]      # les îlots plus fins qu'un point de texture restaient noirs
    T = {'relief': o8(bouche(re, ix)), 'couleur': o8(bouche(M.srgb(passe('couleur', coul, 'EMIT', ech, res)), ix))}; mq = passe('matiere', mat, 'EMIT', max(3, ech + 1), res // 2); ix = edt(mq[..., 1] < .004, return_distances=False, return_indices=True); T['matiere'] = o8(bouche(mq, ix))
    print('   cuisson', round(time.time() - t0), 's', flush=True); return finir(o, out, nom, T, res)
def matiere_loupe(nom, I, fam, force, sss=0.0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    def tex(i): t = N.new('ShaderNodeTexImage'); t.image = i; return t
    K.new(tex(I['couleur']).outputs[0], b.inputs['Base Color']); q = N.new('ShaderNodeSeparateColor'); K.new(tex(I['matiere']).outputs[0], q.inputs[0]); K.new(q.outputs[1], b.inputs['Roughness']); K.new(q.outputs[2], b.inputs['Metallic']); g = N.new('ShaderNodeGroup'); g.node_tree = _sortie_occlusion(); K.new(q.outputs[0], g.inputs[0]); k = N.new('ShaderNodeNormalMap'); K.new(tex(I['relief']).outputs[0], k.inputs['Color']); K.new(k.outputs[0], b.inputs['Normal'])
    m['detail'] = fam; m['force'] = float(force)
    if sss: m['peau'] = float(sss)
    return m
def finir(o, out, nom, T, res):
    me = o.data; I = {k: L.image(f'{nom}_{k}', a, k == 'couleur', 90) for k, a in T.items()}; fams = [(m.get('famille', 'lisse'), round(float(m.get('force_detail', 1.0)), 2), round(float(m.get('sss', 0.0)), 2)) for m in me.materials]; u = sorted(set(fams)); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); mi = np.array([u.index(x) for x in fams])[mi]
    for l in list(me.uv_layers):
        if l.name not in ('UVMap', 'detail'): me.uv_layers.remove(l)
    me.materials.clear(); [me.materials.append(matiere_loupe(f'{nom}_{a}_{i}', I, a, b, c)) for i, (a, b, c) in enumerate(u)]; me.polygons.foreach_set('material_index', mi); [setattr(x, 'hide_render', False) for x in out]; out.insert(0, o)
    for x in out:
        for a in ('repere', 'alea'):
            if a in x.data.attributes: x.data.attributes.remove(x.data.attributes[a])
    if len(out) > 1: e = bpy.data.objects.new(nom, None); out[0].name = nom + '_corps'; e.name = nom; L.lier(e); [setattr(x, 'parent', e) for x in out]
    A.PIECES.clear(); return out
def ranger(dos, nom, cat, quoi, res=4096, **k):
    ob = cuire(nom, res, **k); v = np.concatenate([np.array([o.matrix_world @ Vector(c) for c in o.bound_box]) for o in ob]); nt = sum(len(p.vertices) - 2 for o in ob for p in o.data.polygons); p = f'{dos}/{cat}/{nom}.glb'; ko = L.exporter(p, False, False); os.makedirs(dos + '/fiches', exist_ok=True)
    json.dump(dict(nom=nom, categorie=cat, fichier=f'{cat}/{nom}.glb', quoi=quoi, triangles=nt, dimensions=[round(float(x), 3) for x in np.ptp(v, 0)], octets=ko, actions=[], source='atelier', finition='loupe'), open(f'{dos}/fiches/{nom}.json', 'w'), ensure_ascii=False); print('FAIT', nom, nt, np.ptp(v, 0).round(2), round(ko / 1e6, 2), flush=True)


# ---------------------------------------------------------------- les matières, revues pour le gros plan
BOIS2 = {'chene': ((.050, .019, .0065), (.185, .080, .026), (.330, .165, .062)), 'fonce': ((.014, .0062, .0030), (.046, .020, .0085), (.100, .046, .020)), 'clair': ((.20, .098, .038), (.42, .245, .110), (.60, .395, .210)), 'cageot': ((.26, .150, .066), (.52, .345, .175), (.68, .500, .290))}
@A.une
def bois(t='chene', cire=.35, sale=1.0, cernes=(), brulures=(), encre=None, usure=1.0):
    """cernes : (x, y, rayon) des ronds de verre dans le repère de la pièce, sur le dessus. encre : (image, force) posée sur l'UV « image »."""
    m = A.N('bois2_' + t); a, b, c = BOIS2[t]; al = m.alea(); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); gros = m.math('ADD', m.math('MULTIPLY', m.bruit(m.rep((.8, 5, 5)), 1, 2, .5), 1.7), m.math('MULTIPLY', m.bruit(m.rep((2.2, 22, 22)), 1, 3, .55), .5))
    y = m.math('ADD', s.outputs[1], m.math('MULTIPLY_ADD', al, .11, .03)); z = m.math('ADD', s.outputs[2], m.math('MULTIPLY_ADD', al, -.07, .06)); r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', y, y), m.math('MULTIPLY', z, z))); q = m.math('FRACT', m.math('MULTIPLY_ADD', gros, 3.0, m.math('MULTIPLY', r, 150.0))); cerne = m.math('MULTIPLY', m.seuil(q, 0, .80), m.math('SUBTRACT', 1.0, m.seuil(q, .90, 1.0)))
    fib = m.bruit(m.rep((6, 420, 420)), 1, 3, .7); fin = m.bruit(m.rep((22, 1500, 1500)), 1, 2, .6); pz = m.math('SUBTRACT', 1.0, m.math('MULTIPLY', cerne, .8)); pore = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((38, 900, 900)), 1, 1, .5), .60, .67), m.math('MULTIPLY_ADD', pz, .7, .3)); tache = m.bruit(m.rep((5, 12, 12)), 1, 6, .62); maille_ = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((55, 26, 330)), 1, 2, .5), .62, .70), .35)
    noeud = m.n('ShaderNodeTexVoronoi', {'Vector': m.rep((2.1, 6.5, 6.5)), 'Scale': 1.0}, feature='F1').outputs['Distance']; noeud = m.math('SUBTRACT', 1.0, m.seuil(noeud, .02, .11))
    k = m.math('ADD', m.math('MULTIPLY', cerne, .40), m.math('ADD', m.math('MULTIPLY', fib, .42), m.math('ADD', m.math('MULTIPLY', fin, .22), m.math('MULTIPLY_ADD', tache, .45, m.math('MULTIPLY_ADD', al, .24, -.34))))); col = m.rampe(k, [(.14, a), (.46, b), (.84, c)]); col = m.mix(maille_, col, c); col = m.mix(m.math('MULTIPLY', pore, .70), col, tuple(x * .38 for x in a)); col = m.mix(m.math('MULTIPLY', noeud, .8), col, tuple(x * .55 for x in a))
    fente = m.math('MULTIPLY', m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', m.bruit(m.rep((3.0, 60, 60)), 1, 2, .5), .5)), .004, .0), m.seuil(m.bruit(m.rep((7, 11, 11)), 1, 1, .5), .58, .66)); col = m.mix(m.math('MULTIPLY', fente, .92), col, (.010, .005, .003))
    ray = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((900, 38, 60)), 1, 1, .5), .685, .72), m.seuil(tache, .42, .60)); col = m.mix(m.math('MULTIPLY', ray, .45), col, tuple(min(1, x * 1.25) for x in c))
    ar = m.math('MULTIPLY', m.arete(.0045), m.seuil(m.math('ADD', tache, m.math('MULTIPLY', fib, .4)), .52, .82)); col = m.mix(m.math('MULTIPLY', ar, .70 * usure), col, tuple(min(1, x * 1.45 + .03) for x in c)); cr = m.creux(.022); cr2 = m.creux(.006); g = m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .60), m.math('MULTIPLY', cr2, .35)), sale, clamp=True); col = m.mix(g, col, tuple(x * .22 for x in a))
    rug = m.math('ADD', m.math('MULTIPLY_ADD', fin, .30, .50 - .22 * cire), m.math('ADD', m.math('MULTIPLY', g, .22), m.math('MULTIPLY', m.seuil(tache, .45, .70), .14)))
    for x, yy, ra in cernes:
        d = m.math('SQRT', m.math('ADD', m.math('POWER', m.math('SUBTRACT', s.outputs[0], x), 2), m.math('POWER', m.math('SUBTRACT', s.outputs[1], yy), 2))); e = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('ADD', d, m.math('MULTIPLY', m.math('SUBTRACT', tache, .5), .0022)), ra)); e = m.math('MULTIPLY', m.math('MULTIPLY', m.seuil(e, .0021, .0010), m.seuil(m.bruit(p, 34, 3, .5), .34, .52)), .62); col = m.mix(e, col, tuple(x * .55 for x in a)); rug = m.math('SUBTRACT', rug, m.math('MULTIPLY', e, .16))
    if encre: u = m.n('ShaderNodeUVMap', uv_map='image').outputs[0]; i = m.n('ShaderNodeTexImage', {0: u}); i.image = bpy.data.images.load(encre[0], check_existing=True); i.extension = 'EXTEND'; e = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, i.outputs[0]), m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.math('MULTIPLY', pore, .7)), m.math('MULTIPLY_ADD', m.seuil(fib, .36, .60), .5 * encre[1], .5 * encre[1]))); col = m.mix(e, col, encre[2] if len(encre) > 2 else (.018, .010, .007))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', cerne, .22), m.math('ADD', m.math('MULTIPLY', fib, .55), m.math('MULTIPLY', fin, .30))), m.math('ADD', m.math('MULTIPLY', pore, .9), m.math('ADD', m.math('MULTIPLY', fente, 2.6), m.math('MULTIPLY', ray, .5)))); return famille(m.fin(col, rug, 0.0, m.relief(h, .0006, .85)), 'bois')
@A.une
def metal(t='laiton', martele=0.0, rouille=0.0, brosse=0.0, vert=0.0, raie=1.0):
    m = A.N('metal2_' + t); a, b, ru = A.METAL[t]; p = m.rep(); z = m.bruit(p, 16, 8, .66); f = m.bruit(p, 210, 4, .62); ray = m.math('ADD', m.seuil(m.bruit(m.rep((9, 700, 260)), 1, 2, .5), .60, .70), m.seuil(m.bruit(m.rep((620, 11, 340)), 1, 2, .5), .64, .73), clamp=True); cr = m.creux(.012); cr2 = m.creux(.004); ar = m.arete(.0022)
    if raie < 1: ray = m.math('ADD', m.math('MULTIPLY', ray, raie), m.math('MULTIPLY', m.bruit(m.rep((5, 900, 900)), 1, 2, .6), .55 * (1 - raie)))      # inox brossé dans le sens de la pièce
    pat = m.math('ADD', m.seuil(z, .46, .74), m.math('ADD', m.math('MULTIPLY', cr, .9), m.math('MULTIPLY', cr2, .5)), clamp=True); pat = m.math('MULTIPLY', pat, m.math('MULTIPLY_ADD', ar, -.9, 1.0)); col = m.mix(m.math('MULTIPLY', pat, .85), a, b); col = m.mix(m.math('MULTIPLY', ar, .65), col, tuple(min(1, x * 1.35 + .05) for x in a)); me = m.math('MULTIPLY_ADD', pat, -.22, 1.0); col = m.mix(m.math('MULTIPLY', ray, .22), col, tuple(min(1, x * 1.2 + .03) for x in a)); rug = m.math('ADD', m.math('MULTIPLY_ADD', f, .20, ru - .08), m.math('ADD', m.math('MULTIPLY', pat, .30), m.math('MULTIPLY', ray, .10)))
    if vert: q = m.math('MULTIPLY', m.math('MULTIPLY', m.math('ADD', cr, cr2, clamp=True), m.seuil(m.bruit(p, 60, 5, .6), .46, .60)), vert); col = m.mix(q, col, (.10, .30, .22)); me = m.math('MULTIPLY', me, m.math('MULTIPLY_ADD', q, -.9, 1.0)); rug = m.math('ADD', rug, m.math('MULTIPLY', q, .35))
    if rouille: g = m.bruit(p, 26, 9, .72); q = m.math('MULTIPLY', m.math('ADD', m.seuil(g, .50, .62), m.math('MULTIPLY', cr2, .5), clamp=True), rouille); col = m.mix(q, col, m.rampe(f, [(.3, (.10, .026, .010)), (.5, (.22, .070, .020)), (.7, (.40, .155, .045))])); me = m.math('MULTIPLY', me, m.math('MULTIPLY_ADD', q, -.95, 1.0)); rug = m.math('ADD', rug, m.math('MULTIPLY', q, .40)); h = m.math('ADD', m.math('MULTIPLY', f, .35), m.math('MULTIPLY', q, m.math('MULTIPLY', f, 1.3)))
    else: h = m.math('MULTIPLY', f, .22)
    h = m.math('SUBTRACT', h, m.math('MULTIPLY', ray, .30))
    if martele: h = m.math('ADD', h, m.math('MULTIPLY', m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 95.0}, feature='SMOOTH_F1').outputs['Distance'], martele * 3.0))
    return famille(m.fin(col, rug, me, m.relief(h, .0008 if t == 'fer' else .0004, .8)), 'metal')
def lueur_degradee(nom, pts, force):
    """Une lumière propre en dégradé (flamme, braise) : couleurs du bas vers le haut, lues sur l'UV « image »."""
    from PIL import Image
    if nom in A._M: return A._M[nom]
    y = np.linspace(1, 0, 256); a = np.stack([np.interp(y, [p for p, _ in pts], [c[i] for _, c in pts]) for i in range(3)], -1); p = os.path.join(L.TMP, nom + '.png'); Image.fromarray((M.srgb(np.repeat(a[:, None], 8, 1)) * 255 + .5).astype(np.uint8)).save(p); m = L.matiere(nom, (0, 0, 0), .6, emi=(1, 1, 1), force=force); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.extension = 'EXTEND'; m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); m['vif'] = 1; A._M[nom] = m; return m
def matiere(nom, c, c2, rug=.5, fam='lisse', grain=120.0, rel=.0005, sss=0.0, var=.14, force=1.0, creux=.55, tache=.0, extra=None, met=0.0):
    """Matière à deux tons : taches larges, grain fin, creux assombris. extra(m, col, rug, h) ajoute ce qu'on veut."""
    if nom in A._M: return A._M[nom]
    m = A.N(nom); p = m.rep(); z = m.bruit(p, grain * .16, 7, .62); f = m.bruit(p, grain, 5, .65); cr = m.creux(.018); cr2 = m.creux(.005); col = m.mix(m.seuil(m.math('ADD', z, m.math('MULTIPLY', m.math('SUBTRACT', f, .5), .5)), .34, .68), c, c2); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .6), m.math('MULTIPLY', cr2, .5)), max(creux, 0), clamp=True), col, tuple(x * .32 for x in c2)); r = m.math('MULTIPLY_ADD', f, var, rug - var / 2); h = m.math('MULTIPLY_ADD', f, .6, z)
    if extra: col, r, h = extra(m, col, r, h)
    A._M[nom] = famille(m.fin(col, r, met, m.relief(h, rel * 2.0, .85)), fam, force, sss); return A._M[nom]
