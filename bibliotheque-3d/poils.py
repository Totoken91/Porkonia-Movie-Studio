"""Les poils, cheveux et fourrures des citoyens, refaits au chargement à partir de quelques mèches guides : les fichiers restent légers.
N'utilise que numpy et bpy. Appelé par charger.py."""
import bpy, json, numpy as np
F = np.float32
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def courbes(nom, Q, r0, r1, mat, col):
    n, k = Q.shape[:2]; h = bpy.data.hair_curves.new(nom); h.add_curves([k] * n); h.position_data.foreach_set('vector', Q.astype(F).ravel()); f = np.linspace(0, 1, k)[None]; r = (r0 * (1 - f) + r1 * f) * np.ones((n, 1)); a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r.astype(F).ravel()); h.materials.append(mat); o = bpy.data.objects.new(nom, h); o.visible_shadow = r0 > 6e-5; col.objects.link(o); return o
def lire(o, *att):
    m = o.data; v = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', t); R = [v, t.reshape(-1, 3)]
    for a in att:
        w = np.ones(len(v), F)
        if a in m.attributes: m.attributes[a].data.foreach_get('value', w)
        R.append(w)
    return R
def semer(v, t, n, w, g):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); p = A * w[t].mean(1)
    if p.sum() <= 0: return np.zeros((0, 3), F), np.zeros((0, 3), F), np.zeros(0, int)
    i = g.choice(len(t), n, p=p / p.sum()); s, x = np.sqrt(g.random(n)), g.random(n); return ((1 - s)[:, None] * a[i] + (s * (1 - x))[:, None] * b[i] + (s * x)[:, None] * c[i]).astype(F), (N[i] / np.maximum(A[i], 1e-12)[:, None]).astype(F), t[i, 0]
def duvet(o, p, mat, col, dens):
    """Poils courts couchés vers l'arrière et le bas, ou fourrure en désordre (frise)."""
    v, t, w = lire(o, p.get('poids', 'duvet')); g = np.random.default_rng(p.get('graine', 0)); n = max(8, int(p['n'] * dens)); P, N, _ = semer(v, t, n, w, g)
    if not len(P): return []
    k = p.get('pts', 4); fr = p.get('frise', 0); co = p.get('couche', .75); d = np.array(p.get('vers', (0, .55, -.8)), F); dr = d - N * (N @ d)[:, None] + g.normal(0, .35, P.shape); D = N * (1 - co) + dr * co; D /= np.linalg.norm(D, axis=1, keepdims=True); l = p['long'] * g.uniform(.5, 1.25, n)[:, None]; Q = np.zeros((n, k, 3), F); Q[:, 0] = P - N * .001; q = P.copy()
    for i in range(1, k): D = D + (g.normal(0, fr, P.shape) if fr else -N * .06); D /= np.linalg.norm(D, axis=1, keepdims=True); q = q + D * l / (k - 1); Q[:, i] = q
    return [courbes(p['nom'], Q, p['r'], p['r'] * (.15 if not fr else .5), mat, col)]
def meches(p, tete, mat, col, dens):
    """Des brins groupés autour de mèches guides. libre : le paquet a sa propre épaisseur ; sinon les racines sont semées sur le crâne."""
    G = np.array(p['guides'], F).reshape(-1, p['pas'], 3); g = np.random.default_rng(p.get('graine', 3)); n = max(8, int(p['n'] * dens)); m, k = G.shape[:2]; K = p.get('pts', 14); f = np.linspace(0, 1, K)[None, :, None]
    if p.get('libre'): i = g.integers(0, m, n); off = g.normal(0, 1, (n, 3)); off *= (g.random(n) ** .5 / np.linalg.norm(off, axis=1))[:, None] * p['libre']
    else:
        v, t, w = lire(tete, 'racine'); R, _, _ = semer(v, t, n, w, g); i = np.concatenate([((R[a:a + 4000, None] - G[None, :, 0]) ** 2).sum(-1).argmin(1) for a in range(0, n, 4000)]); off = R - G[i, 0]
    x = f * g.uniform(p.get('court', .82), 1, n)[:, None, None] * (k - 1); a = np.clip(x.astype(int), 0, k - 2)[..., 0]; b = x - a[..., None]; E = np.take_along_axis(G[i], a[..., None], 1) * (1 - b) + np.take_along_axis(G[i], a[..., None] + 1, 1) * b; pr = p.get('profil'); s = np.interp(f, np.linspace(0, 1, len(pr)), pr) if pr else 1 - p['serre'] * lisse(.05, .95, f); E = E + off[:, None] * s + g.normal(0, 1, (n, 1, 3)) * p.get('fou', .0014) * f
    if p.get('frise'): ph = g.uniform(0, 6.28, (n, 1)); T = p.get('tours', 3.) * 6.28; E = E + p['frise'] * lisse(0, .3, f) * np.stack([np.sin(f[..., 0] * T + ph), np.cos(f[..., 0] * T + ph), np.sin(f[..., 0] * T * .7 + ph * 2)], -1)
    return [courbes(p['nom'], E, p['r'], p['r'] * .35, mat, col)]
def habiller(objs, col, dens=1., duvets=True):
    """Fait pousser les poils décrits dans la propriété « poils » du squelette ; chaque paquet suit son os."""
    arm = next((o for o in objs if o.type == 'ARMATURE' and 'poils' in o), None)
    if not arm: return []
    N = {o.name.split('.')[0]: o for o in objs}; neuf = []
    for o in objs:
        if o.type == 'MESH' and 'repos' not in o.data.attributes: v = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', v); o.data.attributes.new('repos', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v)
    for p in json.loads(arm['poils']):
        mat = next(s.material for o in objs if o.name.split('.')[0].endswith('_poils') for s in o.material_slots if s.material.name.split('.')[0] == p['mat'])
        if p['type'] == 'duvet' and not duvets and p['r'] < 6e-5: continue
        r = meches(p, N.get(p.get('sur')), mat, col, dens) if p['type'] == 'meches' else duvet(N[p['sur']], p, mat, col, dens)
        for o in r: b = arm.data.bones[p['os']]; o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = p['os']; from mathutils import Matrix; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); neuf.append(o)
    return neuf
