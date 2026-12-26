"""Steaky, le steak de porc vivant : sculpture, matières et squelette.   python steaky.py dossier_peintures sortie.blend     (FIN=2 : ébauche rapide)
Les peintures viennent de peindre.py. Taille réelle : environ 27 cm de large et 29 cm de haut, posé en z = 0, la face vers -y.
Os : racine, corps, tete (la moitié haute), oeil_g/d (regard), paup_haut_g/d et paup_bas_g/d (tourner sur x), langue_0 à langue_9."""
import sys, os, math, numpy as np, bpy
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from forme import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
FIN = float(os.environ.get('FIN', 1)); F = np.float32; lisse = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); BLOCS = 1 << 20
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
_t = math.radians(PENCHE); PENTE = np.array([[1, 0, 0], [0, math.cos(_t), math.sin(_t)], [0, -math.sin(_t), math.cos(_t)]])      # la face bascule vers l'arrière
DECAL = np.array([0, .006, .0075]); monde = lambda p: np.asarray(p, float) @ PENTE.T + DECAL
Y_OEIL = -.0035; OEIL = [np.array([a, Y_OEIL, b]) for a, b in YEUX]; JEU = .0018
class Bruit3:
    def __init__(s, g, n=48): s.t = np.random.default_rng(g).standard_normal((n, n, n)).astype(F); s.n = n
    def __call__(s, P, pas): q = P / F(pas); i = np.floor(q); q -= i; return map_coordinates(s.t, (i + q * q * (3 - 2 * q)).T, order=1, mode='grid-wrap')
def fente(x, z, k):
    """Distance (m) au bord de la fente de l'œil k : négative dedans, en amande, un peu tombante vers l'extérieur."""
    a, b = YEUX[k]; s = (-1, 1)[k]; t = math.radians(7.) * s; u, v = (x - a) * math.cos(t) - (z - b) * math.sin(t), (x - a) * math.sin(t) + (z - b) * math.cos(t); q = 1.75; return ((np.abs(u / .0232) ** q + np.abs(v / np.where(v > 0, .0182, .0174)) ** q) ** (1 / q) - 1) * .0185, v, u
def corps(D):
    Q = np.load(D + '/chair_forme.npz'); q = Q['dist'].shape[0]; b3 = Bruit3(3)
    def champ(nom, P): return map_coordinates(Q[nom], [(COTE - P[:, 2]) / COTE * q - .5, (P[:, 0] - X0) / COTE * q - .5], order=1, mode='nearest')
    def f(P):
        x, y, z = P.T; d = champ('dist', P); hors = np.maximum(np.abs(x) - .149, 0) + np.maximum(np.maximum(z - .299, .001 - z), 0); d = d - hors; g = champ('gras', P); dedans = lisse(.004, .016, d)
        # la face : muscles bombés, chair un peu en retrait du gras, front, joues et lèvre
        h = (champ('bombe', P) * .0008 - .0030) * (1 - g) * dedans + .0075 * np.sqrt(np.clip(d / .11, 0, 1)); bx, bz, ba, bb = BOUCHE
        for k in (0, 1):
            w, v, u = fente(x, z, k); s_ = lisse(-.004, .008, v); i_ = lisse(.004, -.006, v); w = w + .0007 * b3(P + 3, .012)
            h = h + (.0052 * np.exp(-((w - .0030) / .0042) ** 2) + s_ * (.0062 * np.exp(-((w - .0115) / .0055) ** 2) - .0022 * np.exp(-((w - .0066) / .0011) ** 2)) + i_ * (.0030 * np.exp(-((w - .0085) / .0045) ** 2) - .0011 * np.exp(-((w - .0062) / .0012) ** 2) - .0009 * np.exp(-((w - .0135) / .0016) ** 2)))
        arc = bz + bb * np.sqrt(np.clip(1 - ((x - bx) / (ba * 1.12)) ** 2, 0, 1)); h = h + .0060 * np.exp(-((z - arc - .007) / .0110) ** 2) * lisse(1.25, .85, np.abs(x - bx) / ba) - .0016 * np.exp(-((z - arc - .028) / .010) ** 2) * lisse(1.2, .7, np.abs(x - bx) / ba); h = h + .006 * np.exp(-(((np.abs(x - bx) - ba - .010) / .013) ** 2 + ((z - bz) / .022) ** 2))
        av = lisse(.030, .004, y); bosse = .0016 * b3(P, .026) + .0007 * b3(P + 1, .010) + .00010 * b3(P + 2, .0035); r = .0125; a = -d + r + .0050 * (2 * np.clip(y / EPAIS, 0, 1) - .75) ** 2; c = np.maximum(-y - h * av, y - EPAIS) + r; o = np.hypot(np.maximum(a, 0), np.maximum(c, 0)) + np.minimum(np.maximum(a, c), 0) - r + bosse * (.35 + .65 * lisse(.0, .02, y))
        o = smax(o, -(np.sqrt(((x - bx) / ba) ** 2 + ((y + .004) / .058) ** 2 + ((z - bz) / bb) ** 2) - 1) * bb * .9, .006)
        for k, e in enumerate(OEIL):
            v = P - e; r = np.linalg.norm(v, axis=1); o = smin(o, np.maximum(r - (R_OEIL + .0058), v[:, 1] - .01), .0075); o = smax(o, -(r - R_OEIL - JEU), .0012); o = smax(o, -np.maximum(fente(x, z, k)[0], v[:, 1] + .002), .0022)
        return o
    h = .00078 * FIN; lo, hi = np.array([-.15, -.045, -.012]), np.array([.152, .092, .312]); n = np.ceil((hi - lo) / h).astype(int); K = 6; nc = n // K + 2; gc = [lo[i] + (np.arange(nc[i]) * K + (K - 1) / 2) * h for i in range(3)]; C = np.stack(np.meshgrid(*gc, indexing='ij'), -1).reshape(-1, 3).astype(F)
    bl = lambda P: np.concatenate([f(P[i:i + BLOCS]) for i in range(0, len(P), BLOCS)]).astype(F); d = bl(C).reshape(nc); vol = d.repeat(K, 0).repeat(K, 1).repeat(K, 2); act = np.argwhere(np.abs(d) < h * K * 1.6); o = np.stack(np.meshgrid(*[np.arange(K)] * 3, indexing='ij'), -1).reshape(-1, 3); I = (act[:, None] * K + o).reshape(-1, 3); vol[I[:, 0], I[:, 1], I[:, 2]] = bl(lo.astype(F) + I.astype(F) * F(h)); v, t, _, _ = marching_cubes(vol, 0); v = lo + v * h
    lab = _morceau(len(v), t); t = t[lab[t[:, 0]]]; u, t = np.unique(t, return_inverse=True); v = v[u]; t = t.reshape(-1, 3)
    N = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); c = v[t].mean(1); t = t if (N * (c - [0, .037, .15])).sum() > 0 else t[:, ::-1]; return v, t
def _morceau(n, t):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    _, l = cc(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n))); return l == np.bincount(l).argmax()
# --- la langue ---
AXE = np.array([(.004, .070, .124), (.004, .042, .1315), (.005, .012, .1325), (.007, -.018, .1205), (.010, -.046, .099), (.013, -.072, .074), (.017, -.097, .0515), (.021, -.122, .0350), (.025, -.147, .0255), (.028, -.168, .0212), (.030, -.186, .0205)]); DEMI_L = [.050, .0595, .0635, .064, .067, .068, .067, .064, .058, .049, .036]; DEMI_H = [.024, .0255, .027, .0275, .0275, .027, .026, .0245, .0225, .019, .014]
def _spl(P, s):
    P = np.asarray(P, float); P = P[:, None] if P.ndim == 1 else P; q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); i = np.minimum(s.astype(int), len(P) - 2); t = (s - i)[:, None]; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
def langue():
    nu, nv = int(620 / FIN), int(420 / FIN); s = np.linspace(0, len(AXE) - 1, 2000); c = _spl(AXE, s); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; bout = .052; u = np.r_[np.linspace(0, L[-1] - bout, nu - nu // 5, endpoint=False), L[-1] - bout + bout * np.sin(np.linspace(0, np.pi / 2, nu // 5))]; su = np.interp(u, L, s); c = _spl(AXE, su); T = np.gradient(_spl(AXE, su + .01) - _spl(AXE, su - .01), axis=0) * 0 + (_spl(AXE, su + .01) - _spl(AXE, su - .01)); T /= np.linalg.norm(T, axis=1, keepdims=True); w = _spl(DEMI_L, su)[:, 0]; h = _spl(DEMI_H, su)[:, 0]
    k = np.sqrt(np.clip(1 - ((u - (L[-1] - bout)) / bout).clip(0) ** 2, 0, 1)); w, h = w * k ** 1.05, h * (.25 * k + .75 * k ** .6); X = np.array([1, 0, 0]) - T * T[:, :1]; X /= np.linalg.norm(X, axis=1, keepdims=True); H = np.cross(X, T); H = H * np.sign(H[:, 2:3] + H[:, 1:2] * -.3); a = np.linspace(-np.pi, np.pi, nv, endpoint=False)      # a = 0 : le milieu du dessus
    ca, sa = np.cos(a), np.sin(a); lx = np.sign(sa) * np.abs(sa) ** .95; hz = np.where(ca > 0, np.abs(ca) ** .94, -np.abs(ca) ** .62 * .82); b3 = Bruit3(8); r = lx[None] * w[:, None]; t = u[:, None] / L[-1]; mil = lisse(.04, .2, t) * lisse(.98, .72, t); haut = lisse(-.1, .5, ca)[None]
    z = hz[None] * h[:, None] + haut * mil * (-.0021 * np.exp(-((r + .0012 * np.sin(u[:, None] * 47)) / .0085) ** 2) + .0019 * np.exp(-((np.abs(r) - .028) / .017) ** 2)) + .0010 * mil * np.abs(lx[None]) ** 3 * lisse(-.75, .05, ca)
    V = c[:, None] + X[:, None] * r[..., None] + H[:, None] * z[..., None]; N = X[:, None] * (r / np.maximum(w[:, None], 1e-4) ** 1)[..., None] + H[:, None] * np.clip(z / np.maximum(h[:, None], 1e-4) / .5, -1, 1)[..., None] * .6; q = V.reshape(-1, 3).astype(F); g = (.0019 * b3(q, .026) + .0008 * b3(q + 1, .010)).reshape(nu, nv) * lisse(0, .03, L[-1] - u)[:, None]; V = V + N * g[..., None]
    m0 = nv // 2; dv = np.linalg.norm(np.diff(np.concatenate([V, V[:, :1]], 1), axis=1), axis=2); arc = np.concatenate([np.zeros((nu, 1)), np.cumsum(dv, 1)], 1); arc = .5 + (arc - arc[:, m0:m0 + 1]) / .36; long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, m0], axis=0), axis=1))]; print('langue déroulée', (long[-1] / .36).round(3)); V = V.reshape(-1, 3); i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv), indexing='ij'); j2 = (j + 1) % nv; Q = np.stack([i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j], -1).reshape(-1, 4); UV = np.stack([np.stack([long[ii] / .36, arc[ii, jj]], -1) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], 2).reshape(-1, 4, 2); return V, Q[:, ::-1], UV[:, ::-1], np.repeat(u, nv), (c, u, L[-1])
# --- petites pièces ---
def tourner(profil, n=160):
    """Un profil (rayon, avancée) tourné autour de l'axe -y : yeux et cornée."""
    p = np.asarray(profil, float); a = np.arange(n) / n * 2 * np.pi; V = np.stack([p[:, :1] * np.cos(a), np.repeat(-p[:, 1:], n, 1), p[:, :1] * np.sin(a)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; return V, np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)
R_IRIS = .66 * R_OEIL
def paupiere(haut):
    """Un quartier de sphère autour de l'axe x ; os à 0 : œil fermé."""
    n, m = 60, 110; e = np.linspace(0, 1, n); b = np.linspace(-1.50, 1.50, m); A = np.radians(-14 + 100 * e) if haut else np.radians(-14.5 - 80 * e); V = []
    for k, r in ((0, R_OEIL + .00045), (1, R_OEIL + JEU - .0002)):
        o = 0 if k == 0 else 1; bord = .0009 * np.exp(-(e / .06) ** 2) * o; E, B = np.meshgrid(A, b, indexing='ij'); rr = r - (.0012 * o) * np.exp(-(e / .035) ** 2)[:, None] + bord[:, None] * .2 + o * .00010 * np.sin(E * 38 + 2.6 * np.sin(B * 2.3) + 1.1 * np.sin(B * 7.1 + E * 5)) * lisse(.05, .2, e)[:, None]; V.append(np.stack([rr * np.sin(B), -rr * np.cos(B) * np.cos(E), rr * np.cos(B) * np.sin(E)], -1).reshape(-1, 3))
    g = lambda i, j, k: k * n * m + i * m + j; Q = []
    for i in range(n - 1):
        for j in range(m - 1): Q += [(g(i, j, 1), g(i, j + 1, 1), g(i + 1, j + 1, 1), g(i + 1, j, 1)), (g(i, j, 0), g(i + 1, j, 0), g(i + 1, j + 1, 0), g(i, j + 1, 0))]
    for j in range(m - 1): Q.append((g(0, j, 0), g(0, j + 1, 0), g(0, j + 1, 1), g(0, j, 1)))
    Q = np.array(Q); return np.vstack(V), Q if haut else Q[:, ::-1]
# --- matières ---
class Mat:
    def __init__(s, nom, D): s.m = bpy.data.materials.new(nom); s.D = D; s.T = s.m.node_tree; s.N = s.T.nodes; s.L = s.T.links; s.b = next(n for n in s.N if n.type == 'BSDF_PRINCIPLED'); s.sortie = next(n for n in s.N if n.type == 'OUTPUT_MATERIAL')
    def n(s, t, _o=0, **k):
        x = s.N.new('ShaderNode' + t); P = k.pop('p', {}); [setattr(x, a, b) for a, b in P.items()]
        for a, b in k.items(): s.lie(b, x.inputs[int(a[1:]) if a[0] == '_' else a.replace('_', ' ')])
        return x.outputs[_o]
    def lie(s, v, q):
        if hasattr(v, 'is_output'): s.L.new(v, q)
        else: q.default_value = v
    def img(s, nom, uv, brut=False, ext='EXTEND'):
        i = s.N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(f'{s.D}/{nom}.png'), check_existing=True); i.extension = ext; i.interpolation = 'Cubic' if 'relief' in nom else 'Linear'; s.L.new(uv, i.inputs[0])
        if brut: i.image.colorspace_settings.name = 'Non-Color'
        return i.outputs[0]
    def uv(s, nom): return s.n('UVMap', p={'uv_map': nom})
    def attr(s, nom): return s.n('Attribute', 2, p={'attribute_name': nom})
    def math(s, op, a, b=0., c=0.): return s.n('Math', _0=a, _1=b, _2=c, p={'operation': op})
    def mix(s, t, a, b, op='MIX'): return s.n('Mix', 2, _0=t, _6=a, _7=b, p={'data_type': 'RGBA', 'blend_type': op})
    def mixf(s, t, a, b): return s.n('Mix', 0, _0=t, _2=a, _3=b)
    def sep(s, c): x = s.N.new('ShaderNodeSeparateColor'); s.L.new(c, x.inputs[0]); return x.outputs
    def relief(s, h, f=1., nrm=None, mm=.004):      # l'image va de -2 à +2 mm
        k = dict(Strength=1., Distance=mm * f, Height=h)
        if nrm: k['Normal'] = nrm
        return s.n('Bump', **k)
    def regler(s, **k): [s.lie(v, s.b.inputs[a.replace('_', ' ')]) for a, v in k.items()]; return s.m
def perles(m, nrm, force=.00012, ech=900.):
    """Le film humide : une surface à part, finement irrégulière, qui casse les reflets."""
    c = m.n('TexCoord', 3); a = m.n('TexNoise', 0, Vector=c, Scale=ech, Detail=3.); b = m.n('TexNoise', 0, Vector=c, Scale=ech * .22, Detail=2.); return m.n('Bump', Strength=1., Distance=force, Height=m.math('ADD', a, m.math('MULTIPLY', b, 2.2)), Normal=nrm)
def mat_chair(D):
    m = Mat('chair', D); f, t = m.uv('face'), m.uv('tour'); av, ar = m.attr('avant'), m.attr('arriere'); C = m.mix(ar, m.mix(av, m.img('bordure_couleur', t, ext='REPEAT'), m.img('chair_couleur', f)), m.img('dos_couleur', f)); H = m.mixf(ar, m.mixf(av, m.img('bordure_relief', t, True, 'REPEAT'), m.img('chair_relief', f, True)), m.img('dos_relief', f, True)); R = m.sep(m.mix(ar, m.mix(av, m.img('bordure_reglages', t, True, 'REPEAT'), m.img('chair_reglages', f, True)), m.img('dos_reglages', f, True)))
    n = m.relief(H, 1.); gras = R[0]; cr = m.attr('gorge'); C = m.mix(cr, C, (.055, .004, .008, 1))
    return m.regler(Base_Color=C, Roughness=m.math('ADD', R[1], .16), Normal=n, Subsurface_Weight=m.mixf(gras, .55, .75), Subsurface_Radius=m.mix(gras, (1., .16, .09, 1), (1., .55, .36, 1)), Subsurface_Scale=m.mixf(gras, .0032, .0052), Specular_IOR_Level=.30, Coat_Weight=m.mixf(gras, .70, .30), Coat_Roughness=m.mixf(gras, .06, .22), Coat_IOR=1.36, Coat_Normal=perles(m, m.relief(H, .30), .000028))
def mat_paupiere(D):
    m = Mat('paupiere', D); f = m.uv('face'); C = m.mix(.55, m.img('chair_couleur', f), (.16, .014, .022, 1)); C = m.mix(m.attr('lisere'), C, (.42, .10, .10, 1)); H = m.img('chair_relief', f, True); return m.regler(Base_Color=C, Roughness=.3, Normal=m.relief(H, .8), Subsurface_Weight=.5, Subsurface_Radius=(1., .2, .12), Subsurface_Scale=.002, Coat_Weight=.9, Coat_Roughness=.07, Coat_Normal=perles(m, m.relief(H, .5), .00004))
def mat_langue(D):
    m = Mat('langue', D); f = m.uv('langue'); R = m.sep(m.img('langue_reglages', f, True, 'REPEAT')); H = m.img('langue_relief', f, True, 'REPEAT'); return m.regler(Base_Color=m.img('langue_couleur', f, ext='REPEAT'), Roughness=R[1], Normal=m.relief(H, 1.), Subsurface_Weight=.85, Subsurface_Radius=(1., .30, .20), Subsurface_Scale=.0050, Coat_Weight=R[0], Coat_Roughness=.045, Coat_IOR=1.55, Coat_Normal=perles(m, m.relief(H, .24), .000018, 420.))
def mats_oeil(D):
    b = Mat('blanc', D); f = b.uv('oeil'); b.regler(Base_Color=b.img('blanc_couleur', f), Roughness=.35, Subsurface_Weight=.5, Subsurface_Radius=(1., .6, .5), Subsurface_Scale=.0018); i = Mat('iris', D); f = i.uv('iris'); i.regler(Base_Color=i.img('iris_couleur', f), Roughness=.6, Specular_IOR_Level=.0, Normal=i.relief(i.img('iris_relief', f, True), .35))
    c = Mat('cornee', D); g = c.n('BsdfGlass', Color=(1, 1, 1, 1), Roughness=0., IOR=1.376); t = c.n('BsdfTransparent'); lp = c.N.new('ShaderNodeLightPath'); k = c.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']); c.lie(c.n('MixShader', _0=k, _1=g, _2=t), c.sortie.inputs[0]); l = Mat('larme', D); g = l.n('BsdfGlossy', Roughness=.03); t = l.n('BsdfTransparent'); fr = l.n('Fresnel', IOR=1.376); l.lie(l.n('MixShader', _0=fr, _1=t, _2=g), l.sortie.inputs[0]); return b.m, i.m, c.m, l.m
# --- assemblage ---
def objet(nom, V, Q, mats, uvs={}, attrs={}, poids=None, choix=None):
    V, Q = np.asarray(V, F), np.asarray(Q, np.int32); me = bpy.data.meshes.new(nom); k = Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(len(Q), dtype=np.int32) * k)
    for a, u in uvs.items(): me.uv_layers.new(name=a).data.foreach_set('uv', np.asarray(u if np.ndim(u) == 3 else u[Q], F).ravel())
    for a, u in attrs.items(): me.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(u, F))
    me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); [me.materials.append(m) for m in mats]
    if choix is not None: me.polygons.foreach_set('material_index', np.asarray(choix, np.int32))
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    for n, w in (poids or {}).items():
        g = o.vertex_groups.new(name=n)
        if np.isscalar(w): g.add(range(len(V)), 1., 'REPLACE'); continue
        q = np.round(np.clip(w, 0, 1) * 60).astype(int)
        for i in range(1, 61):
            s = np.nonzero(q == i)[0]
            if len(s): g.add(s.tolist(), i / 60, 'REPLACE')
    return o
def construire(D):
    P = []; mc, mp, ml = mat_chair(D), mat_paupiere(D), mat_langue(D); mo = mats_oeil(D); face = lambda v: np.stack([(v[:, 0] - X0) / COTE, v[:, 2] / COTE], 1)
    v, t = corps(D); n = np.zeros_like(v); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, k], fn) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    c = boucle(CONTOUR, 60); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1))]; _, i = cKDTree(c).query(v[:, [0, 2]]); tour = np.stack([L[i] / L[-1], 1 - np.clip((v[:, 1] + .02) / .11, 0, 1)], 1); T = tour[t]; T[..., 0] += (T[..., 0].max(1, keepdims=True) - T[..., 0] > .5); d2 = np.linalg.norm(v[:, [0, 2]] - c[i], axis=1)
    bx, bz, ba, bb = BOUCHE; dd = np.sqrt(((v[:, 0] - bx) / ba) ** 2 + ((v[:, 2] - bz) / bb) ** 2); av = lisse(.0125, .003, v[:, 1] - .004 * lisse(.004, .010, d2)); av = np.maximum(av, lisse(1.25, 1.1, dd) * (v[:, 1] < .06)); av = np.maximum(av, np.max([np.linalg.norm(v - e, axis=1) < .032 for e in OEIL], 0)); hb = lisse(.10, .19, v[:, 2])
    P.append(objet('steaky_chair', monde(v), t, [mc], {'face': face(v), 'tour': T}, {'avant': av, 'arriere': lisse(EPAIS - .013, EPAIS - .004, v[:, 1]) * (1 - av), 'gorge': lisse(.002, .030, v[:, 1]) * lisse(1.12, 1., dd) * (v[:, 1] < .065)}, {'corps': 1 - hb, 'tete': hb}))
    V, Q, UV, u, (ax, au, LL) = langue(); nb = 10; pos = np.linspace(.012, LL - .012, nb + 1); W = {}
    for k in range(nb): a, b = pos[k], pos[k + 1]; m_ = .017; W[f'langue_{k}'] = (lisse(a - m_, a + m_, u) if k else 1.) * np.ones_like(u) * (1 - lisse(b - m_, b + m_, u) if k < nb - 1 else 1.)
    s = sum(W.values()); W = {k: w / s for k, w in W.items()}; P.append(objet('steaky_langue', V, Q, [ml], {'langue': UV}, {}, W)); os_l = np.stack([np.interp(pos, au, ax[:, k]) for k in range(3)], 1)
    a = np.linspace(np.pi, 0, 90); ri = R_IRIS; av_ = math.sqrt(R_OEIL ** 2 - ri ** 2); b = [(R_OEIL * math.sin(x), R_OEIL * math.cos(x)) for x in np.linspace(np.pi, math.asin(ri / R_OEIL), 80)]; iris = [(ri * (1 - k), av_ - .0011 - .0009 * k) for k in np.linspace(0, .999, 40)]; ext = [(R_OEIL * 1.004 * math.sin(x), R_OEIL * 1.004 * math.cos(x)) for x in np.linspace(np.pi * .62, 0.002, 150)]; lim = ri * 1.10; ext = [(r, y + (.0033 * (1 - (r / lim) ** 2) ** 1.6 if r < lim and y > 0 else 0)) for r, y in ext]
    for e, c_ in zip(OEIL, 'gd'):
        V, Q = tourner(b); P.append(objet('blanc_' + c_, V @ PENTE.T + monde(e), Q, [mo[0]], {'oeil': np.stack([V[:, 0], V[:, 2]], 1) / R_OEIL * .5 + .5}, {}, {'oeil_' + c_: 1.})); V, Q = tourner([(ri * 1.003, av_ + .0001)] + iris); P.append(objet('iris_' + c_, V @ PENTE.T + monde(e), Q, [mo[1]], {'iris': np.stack([V[:, 0], V[:, 2]], 1) / ri * .5 + .5}, {}, {'oeil_' + c_: 1.}))
        V, Q = tourner(ext); q = np.hypot(V[Q][..., 0].mean(1), V[Q][..., 2].mean(1)); P.append(objet('cornee_' + c_, V @ PENTE.T + monde(e), Q, [mo[2], mo[3]], {}, {}, {'oeil_' + c_: 1.}, ((q > lim) | (V[Q][..., 1].mean(1) > 0)).astype(int)))
        for h, nm in ((True, 'paup_haut_'), (False, 'paup_bas_')): V, Q = paupiere(h); el = np.degrees(np.arctan2(V[:, 2], -V[:, 1])); P.append(objet(nm + c_, V @ PENTE.T + monde(e), Q, [mp], {'face': face(V + e)}, {'lisere': np.exp(-((el + 14.3) / 3.2) ** 2)}, {nm + c_: 1.}))
    A = bpy.data.armatures.new('steaky'); r = bpy.data.objects.new('steaky', A); bpy.context.scene.collection.objects.link(r); bpy.context.view_layer.objects.active = r; bpy.ops.object.mode_set(mode='EDIT'); O = {}
    def os_(n, t, b, p=None, roule=None):
        e = A.edit_bones.new(n); e.head, e.tail = t, b; e.parent = O.get(p); O[n] = e
        if roule is not None: e.align_roll(roule)
    os_('racine', (0, .03, 0), (0, .03, .03)); os_('corps', monde((0, .037, .0)), monde((0, .037, .11)), 'racine', (0, -1, 0)); os_('tete', monde((0, .037, .13)), monde((0, .037, .27)), 'corps', (0, -1, 0))
    for e, c_ in zip(OEIL, 'gd'):
        for n_ in ('oeil_', 'paup_haut_', 'paup_bas_'): os_(n_ + c_, monde(e), monde(e + [0, -.03, 0]), 'tete', PENTE @ [0, 0, 1])
    for k in range(nb): os_(f'langue_{k}', os_l[k], os_l[k + 1], f'langue_{k - 1}' if k else 'corps', (0, -.3, 1))
    bpy.ops.object.mode_set(mode='OBJECT'); [setattr(b_, 'rotation_mode', 'XYZ') for b_ in r.pose.bones]
    for o in P: o.parent = r; o.modifiers.new('os', 'ARMATURE').object = r
    r['mode_emploi'] = 'paupieres : rotation x (haut ouvert = OUVERT_H, bas ouvert = OUVERT_B, 0 = ferme) ; oeil : x et z ; langue_k : x plie, z tourne'; regard(r); return r
OUVERT_H, OUVERT_B = 60., -40.
def regard(r, ouvert=(1., 1.), vers=(0., 0.), bas=1.):
    """ouvert : 1 grand ouvert, 0 fermé, pour l'œil gauche et le droit ; vers : degrés vers la droite et vers le haut."""
    for c, o in zip('gd', ouvert): p = r.pose.bones; p['paup_haut_' + c].rotation_euler.x = math.radians(OUVERT_H * o + .35 * vers[1] * o); p['paup_bas_' + c].rotation_euler.x = math.radians(OUVERT_B * o * bas); p['oeil_' + c].rotation_euler = (math.radians(vers[1]), 0, math.radians(vers[0]))
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); construire(sys.argv[1]); print('triangles', sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]), compress=True)
