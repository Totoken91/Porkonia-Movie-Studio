"""Les pièces de la vieille taverne pour la bibliothèque, une par une, à la finition « loupe ».
OUTILS=<bibliotheque-3d/outils> python pieces.py dossier nom...      (BROUILLON=1 : textures de 2048)
Les formes viennent de coin.py et de kit.py ; la cuisson et le rangement, de loupe.py (bibliothèque)."""
import ast, math, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.environ['OUTILS']]
import bpy
import numpy as np
import atelier as A, loupe as Q
import kit
from kit import *

IM = ICI + '/img/'
BR = bool(os.environ.get('BROUILLON'))
LISTE = {}


def piece(nom, cat, quoi, **reg):
    def d(f): LISTE[nom] = (f, cat, quoi, reg); return f
    return d


# ------------------------------------------------------------------ ce qui est repris du coin : les matières et les fonctions
_coin = ast.parse(open(ICI + '/coin.py').read())
VOULU = {'plateau', 'banc', 'chaise', 'fut', 'cadre', 'tresse', 'cone', 'buche'}
def atelier_neuf(graine, finesse=1.0):
    """Un fichier Blender vide, avec les matières et les fonctions du coin."""
    A.neuf(graine); kit._n[0] = graine * 100; kit.FINESSE = finesse
    e = dict(vars(kit), S=bpy.context.scene, R=np.random.default_rng(graine), IM=IM, fin=1.0, PAS=.0045)
    corps = [n for n in _coin.body if (isinstance(n, ast.FunctionDef) and n.name in VOULU)
             or (isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and getattr(n.value.func, 'id', '').startswith('mat_') and n.targets[0].id != 'FLAMME' and n.targets[0].id.isupper())]
    exec(compile(ast.Module(corps, []), 'coin.py', 'exec'), e)
    return e


FAM = {'bois': 'rondin poutre plancher table bûche douves écorce carton', 'pierre': 'pierre', 'metal': 'fer fonte cuivre laiton étain zinc', 'papier': 'affiche carte image dos', 'tissu': 'ficelle dentelle balai',
       'plante': 'houblon fanes paille', 'lisse': 'cire grès mousse bière potée soupe ail oignon noir'}
def famille_de(n):
    n = n.lower()
    return next((f for f, m in FAM.items() if any(n.startswith(x) or ' ' + x in n for x in m.split())), 'lisse')


def ranger_dans_atelier(rng):
    """Tout ce qui est posé dans la scène devient une pièce de l'atelier : repère du monde, attributs attendus par la cuisson."""
    bpy.context.view_layer.update()
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    bas = min((o.matrix_world @ v.co).z for o in obs for v in o.data.vertices)
    if -.02 < bas < -.0005 and not any(o.name.startswith(('pierre', 'dalle', 'moellon')) for o in obs): # un pied tordu qui s'enfonce : on repose l'objet au sol
        for o in obs:
            if o.parent is None: o.location.z -= bas
        bpy.context.view_layer.update()
    W = {o.name: o.matrix_world.copy() for o in obs}
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
        me = o.data; o.parent = None; me.transform(W[o.name]); o.matrix_world = Matrix(); n = len(me.vertices)
        if W[o.name].determinant() < 0: me.flip_normals()
        if 'repere' not in me.attributes:
            r = np.empty(n * 3, np.float32)
            if 'rep' in me.attributes: me.attributes['rep'].data.foreach_get('vector', r)
            else: me.vertices.foreach_get('co', r)
            me.attributes.new('repere', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', r)
        if 'alea' not in me.attributes: me.attributes.new('alea', 'FLOAT', 'POINT').data.foreach_set('value', np.full(n, rng.random(), np.float32))
        for u in me.uv_layers: u.name = 'image'
        m = me.materials[0]
        if 'famille' not in m:
            f = famille_de(m.name); Q.famille(m, f, .8 if f == 'lisse' else 1.0, .35 if m.name == 'cire' else None)
            for t in [x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and not x.inputs[0].is_linked]:
                u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'image'; m.node_tree.links.new(u.outputs[0], t.inputs[0])
        A.PIECES.append(o)
    for o in [o for o in bpy.context.scene.objects if o.type == 'EMPTY']: bpy.data.objects.remove(o)
    print('   pièces', len(A.PIECES), 'triangles', sum(2 * len(o.data.polygons) for o in A.PIECES), flush=True)
from mathutils import Matrix


def points(o, f):
    """Reprend les points d'un objet, dans le repère de la scène."""
    bpy.context.view_layer.update(); me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
    me.vertices.foreach_set('co', np.asarray(f(v.reshape(-1, 3).astype(float)), np.float32).ravel()); me.update(); return o


def uv_image(o, f):
    """Un dépliage « image » : f(points) rend (n, 2)."""
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); i = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', i)
    me.uv_layers.new(name='image').data.foreach_set('uv', np.asarray(f(v.reshape(-1, 3)), np.float32)[i].ravel()); return o


def clou(p, rot=(0, 0, 0), mat=None, r=.007):
    return tourne('clou', [(0, .0030), (r * .55, .0026), (r * .9, .0012), (r, -.001)], 18, mat, pos=p, rot=rot, lisser=3, f=lambda v, a: v * [1, 1, 1] + .0006 * fbm(v + np.array(p), 260, 3, 2)[:, None])


# ------------------------------------------------------------------ les matières en plus
def cernes(m, ronds, z0, taches=()):
    """Des ronds de chope dans le bois (x, y, rayon), sur le dessus : l'auréole est plus sombre, à moitié effacée, un peu collante."""
    T = m.node_tree; K = Noeuds(T); b = T.nodes['Principled BSDF']; s = K.N.new('ShaderNodeSeparateXYZ'); o = K.objet(); K.L.new(o, s.inputs[0]); x, y, z = s.outputs
    n = K.bruit(o, 30, 4, .6); fin = K.bruit(o, 160, 3, .6); f = None
    for cx, cy, r in ronds:
        d = K.m('SQRT', K.m('ADD', K.m('POWER', K.m('SUBTRACT', x, cx), 2), K.m('POWER', K.m('SUBTRACT', y, cy), 2)))
        d = K.m('ADD', d, K.m('MULTIPLY', K.m('SUBTRACT', fin, .5), .004)); e = K.m('ABSOLUTE', K.m('SUBTRACT', d, r))
        e = K.m('MAXIMUM', K.rampe(K.m('MULTIPLY', e, 100), (.14, .95), (.52, 0)), K.m('MULTIPLY', K.m('LESS_THAN', d, r), .14)); f = e if f is None else K.m('MAXIMUM', f, e)
    f = K.m('MULTIPLY', f, K.m('MULTIPLY', K.rampe(n, (.36, .15), (.56, 1)), K.m('GREATER_THAN', z, z0)))
    c = b.inputs['Base Color'].links[0].from_socket; K.L.new(K.mel(K.m('MULTIPLY', f, .72), c, lin('#1b0d05')), b.inputs['Base Color'])
    r = b.inputs['Roughness'].links[0].from_socket; K.L.new(K.m('SUBTRACT', r, K.m('MULTIPLY', f, .16)), b.inputs['Roughness']); return m


def decalque(m, im, encre, force=.85):
    """Une marque (image à fond transparent, dépliage « image ») prise dans la matière."""
    T = m.node_tree; K = Noeuds(T); b = T.nodes['Principled BSDF']; u = K.N.new('ShaderNodeUVMap'); u.uv_map = 'image'; t = K.N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(im, check_existing=True); t.extension = 'CLIP'
    K.L.new(u.outputs[0], t.inputs[0]); f = K.m('MULTIPLY', t.outputs[1], K.m('MULTIPLY', K.rampe(K.bruit(K.objet(), 70, 4, .65), (.30, .60), (.48, 1)), force))
    c = b.inputs['Base Color'].links[0].from_socket; K.L.new(K.mel(f, c, encre if encre is not None else t.outputs[0]), b.inputs['Base Color']); return m


def grains(m):
    """Les grains bruns du grès au sel, de tailles mêlées, et la peau d'orange de l'émail."""
    T = m.node_tree; K = Noeuds(T); b = T.nodes['Principled BSDF']; o = K.objet(); f = K.m('MAXIMUM', K.rampe(K.bruit(o, 260, 3, .55, .4), (.62, 0), (.68, .75)), K.m('MULTIPLY', K.rampe(K.bruit(o, 620, 2, .5), (.60, 0), (.68, 1)), .6)); c = b.inputs['Base Color'].links[0].from_socket
    K.L.new(K.mel(f, c, lin('#6d5a42')), b.inputs['Base Color']); K.L.new(K.relief(K.m('ADD', K.bruit(o, 420, 2), K.m('MULTIPLY', f, -.8)), .00028), b.inputs['Normal']); return m


def decor_grès(e, nom, dessin, encre, H):
    """Le décor des chopes : peint dans une grande image déroulée (tour x hauteur), pour rester net de tout près."""
    from PIL import Image
    f = f'/tmp/{nom}.png'; W, N = 3600, 1640; a, z = np.meshgrid((np.arange(W) + .5) / W * TAU, (1 - (np.arange(N) + .5) / N) * H); v = np.stack([.0632 * np.cos(a), .0632 * np.sin(a), z], -1); k = dessin(v.reshape(-1, 3), a.ravel())[0].reshape(N, W); m = fbm(v, 28, 4) * .5 + .3 * fbm(v, 150, 5, 3); k = np.clip(k * (.86 + .35 * m), 0, 1)
    Image.fromarray(np.dstack([np.full((N, W, 3), 255, np.uint8), (k * 255).astype(np.uint8)])).save(f); g = e['GRES'].copy(); g.name = 'grès peint'; decalque(g, f, encre, 1.0); next(n for n in g.node_tree.nodes if n.type == 'TEX_IMAGE').extension = 'REPEAT'; return g


def lumineuse(nom, im, force, alpha=True):
    """Une matière qui éclaire, laissée telle quelle : l'image donne la couleur et la découpe."""
    m, T, b = kit._arbre(nom); u = T.nodes.new('ShaderNodeUVMap'); u.uv_map = 'image'; t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(im, check_existing=True); t.extension = 'EXTEND'; T.links.new(u.outputs[0], t.inputs[0])
    if force: b.inputs['Base Color'].default_value = (0, 0, 0, 1); T.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = force
    else: T.links.new(t.outputs[0], b.inputs['Base Color'])
    if alpha: T.links.new(t.outputs[1], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = .9; m['vif'] = 1; m['famille'] = 'lisse'; return m


def flamme(p, e=1.0):
    """La flamme d'une bougie, bleue au pied, blanche au cœur."""
    m = Q.lueur_degradee('flamme', [(0, (.05, .10, .5)), (.10, (.5, .22, .10)), (.24, (1, .52, .14)), (.55, (1, .74, .30)), (.85, (1, .52, .12)), (1, (1, .30, .04))], 14); h = .052 * e
    o = tourne('flamme', [(0, 0), (.0042, .003), (.0068, .012), (.0060, .022), (.0034, .034), (.0013, .045), (0, .052)], 24, m, f=lambda v, a: v + np.c_[.0016 * np.sin(v[:, 2] * 90), 0 * a, 0 * a], doux=True)
    uv_image(o, lambda v: np.c_[np.full(len(v), .5), v[:, 2] / .052]); o.location = p; o.scale = (e,) * 3; return o


# ------------------------------------------------------------------ bruits qui se raccordent d'un module à l'autre
LM = 2.0      # largeur d'un module
def cyl(U, V, g=0.0, ku=1.0, kv=1.0):
    """Le module enroulé sur un tuyau : un bruit lu là se raccorde tout seul à x = ±1."""
    a = (U / LM + .5) * TAU; r = LM / TAU
    return p3(r * ku * np.cos(a) + g * 3.1, V * kv + g, r * ku * np.sin(a) - g * 1.7)


def fbmT(X, Y, f, g, o=4):
    """Pour les sols : le même, qui se raccorde aussi en y."""
    w = lisse(Y, -1, 1); a, b = fbm(cyl(X, Y, g), f, g, o), fbm(cyl(X, Y - LM, g), f, g, o)
    return ((1 - w) * a + w * b) / np.sqrt(w ** 2 + (1 - w) ** 2)      # à y = +1 il vaut ce qu'il valait à y = -1


def moellonsT(X, Z, g, rang=(.10, .22), large=(.13, .42), gauchi=.028, haut=2.6):
    """Les lits de pierres de kit.moellons, refermés sur eux-mêmes en x."""
    R = np.random.default_rng(g); P = cyl(X, Z, g)
    x = X + gauchi * fbm(P, 2.3, g, 3) + .008 * bruit(P, 19, g + 1); z = Z + gauchi * fbm(P, 2.1, g + 5, 3) + .007 * bruit(P, 21, g + 6)
    lits = [-.3]
    while lits[-1] < haut + .3: lits.append(lits[-1] + R.uniform(*rang))
    lits = np.array(lits); i = np.searchsorted(lits, z) - 1; dj = np.empty_like(x); num = np.empty(x.shape, int); u = np.empty_like(x); w = np.empty_like(x); c = 0
    for k in range(len(lits) - 1):
        h = lits[k + 1] - lits[k]; l = []
        while sum(l) < LM - large[0]: l.append(R.uniform(*large) * (.7 + h / rang[1] * .5))
        l = np.array(l) * LM / sum(l); J = np.r_[0, np.cumsum(l)]; J[-1] = LM + 1e-9; dec = R.uniform(0, LM); deux = (R.uniform(size=len(l)) < .22) & (h > .13); co = .5 + R.uniform(-.12, .12, len(l)); m = i == k
        if m.any():
            a, b = (x[m] - dec) % LM, z[m]; j = np.clip(np.searchsorted(J, a, 'right') - 1, 0, len(l) - 1); lj = l[j]; zz = b - lits[k]; bas = np.where(deux[j] & (zz > co[j] * h), co[j] * h, 0); ht = np.where(deux[j], np.where(bas > 0, h - co[j] * h, co[j] * h), h)
            ux, uz = a - J[j] - lj / 2, zz - bas - ht / 2; r = .035; qx, qz = np.abs(ux) - lj / 2 + r, np.abs(uz) - ht / 2 + r
            dj[m] = r - np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) - np.minimum(np.maximum(qx, qz), 0); num[m] = c + j * 2 + (bas > 0); u[m], w[m] = ux / lj * 2, uz / ht * 2
        c += 2 * len(l)
    return dj, num, u, w


def dallesT(X, Y, g, taille=.44, gauchi=.03, enY=True, haut=2.6, bruit_=None):
    """Dalles (Voronoï détendu) qui se raccordent en x, et en y si on le demande."""
    from scipy.spatial import cKDTree
    R = np.random.default_rng(g); B_ = bruit_ or (lambda f, k: fbm(cyl(X, Y, g), f, k, 3)); x, y = X + gauchi * B_(2, g), Y + gauchi * B_(2, g + 4); H = LM if enY else haut + .8; y0 = -LM / 2 if enY else -.4
    n = max(3, int(LM * H / taille ** 2)); S = np.c_[R.uniform(-1, 1, n), R.uniform(y0, y0 + H, n)]; T = np.c_[R.uniform(-1, 1, 30000), R.uniform(y0, y0 + H, 30000)]
    copies = [(a, b) for a in (-LM, 0, LM) for b in ((-H, 0, H) if enY else (0,))]; tout = lambda S: np.concatenate([S + c for c in copies])
    for _ in range(4):
        i = cKDTree(tout(S)).query(T)[1]; d = T - tout(S)[i]; i = i % n; k = np.maximum(np.bincount(i, minlength=n), 1); S = S + .7 * np.c_[np.bincount(i, d[:, 0], n) / k, np.bincount(i, d[:, 1], n) / k]
    S = tout(S); q = np.c_[x.ravel(), y.ravel()]; _, i = cKDTree(S).query(q, 5, workers=-1); a = S[i[:, 0]]; d = np.full(len(q), 9.0)
    for j in range(1, 5): b = S[i[:, j]]; e = b - a; d = np.minimum(d, -((q - (a + b) / 2) * e).sum(1) / np.linalg.norm(e, axis=1))
    return d.reshape(X.shape), (i[:, 0] % n).reshape(X.shape), (q - a).reshape(*X.shape, 2)


def ourlet(v, q, nx, ny, attrs, recul):
    """Donne une épaisseur à une nappe : ses quatre bords repartent en arrière de « recul » (vecteur)."""
    i = np.arange(nx * ny).reshape(ny, nx); b = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]; n = len(v); m = len(b)
    e = 2; V = [v]; Q_ = [q]; At = {k: [a] for k, a in attrs.items()}; prec = b
    for k in range(e + 1):      # le premier rang double le bord, pour garder l'arête vive
        p = v[b].copy(); ax = np.argmax(np.abs(recul)); p[:, ax] = p[:, ax] * (1 - k / e) + recul[ax] * k / e; V.append(p); cur = n + k * m + np.arange(m)
        for c, a in attrs.items(): At[c].append(a[b] * (1 - .35 * k / e if c == 'coul' else 1))
        if k: a_, c_ = prec, cur; Q_.append(np.stack([a_, np.roll(a_, -1), np.roll(c_, -1), c_], -1))
        prec = cur
    V = np.concatenate(V); Q_ = np.concatenate(Q_); return V, Q_, {c: np.concatenate(a) for c, a in At.items()}


def murT(nom, g, couvre, suie, mat, lattis=None, trou=None, haut=2.6, pas=.0045, bas_sale=1.0, recul=.02):
    """Le mur de coin.py en module de 2 m qui se raccorde : pierres, joints, enduit qui tombe, clayonnage, coulures, crasse. Façade vers -y."""
    us, vs = np.linspace(-1, 1, int(2 / pas) + 1), np.linspace(0, haut, int(haut / pas) + 1); U, V = np.meshgrid(us, vs); P = cyl(U, V, g); R = np.random.default_rng(g + 500)
    dj, num, a, b = moellonsT(U, V, g, haut=haut); n = num.max() + 1; f2, f9, f30, f80 = fbm(P, 2.2, g + 1), fbm(P, 9, g + 2), fbm(P, 34, g + 3, 3), fbm(P, 80, g + 23, 2)
    ht = R.uniform(.020, .062, n)[num]; ec = lisse(fbm(P, 13, g + 31), .35, .6) * lisse(dj, .05, .0)
    nu = lisse(dj, -.003, .026) ** .75 * ht + (a * R.normal(0, .009, n)[num] + b * R.normal(0, .009, n)[num]) * lisse(dj, 0, .03) + .007 * f9 + .003 * f30 + .0010 * f80 - .010 * ec
    creux = lisse(dj, .020, -.004); joint = .010 + .007 * f9 + .003 * f30 + .0012 * f80 - .012 * lisse(f2, .2, .8); h = np.maximum(nu, joint)
    tons = np.array([lin(c) for c in ('#8d7e63', '#a08d6c', '#756b5a', '#a38a62', '#6a6257', '#8f7a5c')]); col = tons[R.integers(0, len(tons), n)][num] * R.uniform(.72, 1.18, n)[num][..., None] * (1 + .35 * f9 + .22 * f30 + .15 * f80 + .35 * ec)[..., None] * (1 - .72 * creux)[..., None]
    if lattis is not None:
        L = lattis(U, V); i = np.floor(V / .042); ph = V / .042 - i; w = .022 * np.sqrt(np.clip(1 - ((ph - .5) / .36) ** 2, 0, 1)) + .004 * bruit(p3(U * 2, i, 1), 1, g) + .002 * bruit(p3(U * 6, V * 90, 1), 1, g + 4) + .007 * np.sin(U * 21 + i * math.pi)
        boue = lisse(fbm(P, 5, g + 11), .05, .35); hl = np.maximum(w, .004 + .018 * boue + .004 * f30)
        cl = np.where((w > .004 + .018 * boue)[..., None], lin('#7a5634') * (1 + .5 * bruit(p3(U * 5, V * 160, 2), 1, g))[..., None] * (.25 + .75 * lisse(w, .0, .015))[..., None], lin('#6f5638') * (1 + .4 * f30)[..., None]); h = np.where(L, hl, h); col = np.where(L[..., None], cl, col)
    c = couvre(U, V) + .34 * fbm(P, 1.5, g + 7) + .10 * fbm(P, 7, g + 8) + .03 * f30; F = lambda t, l, k, gg: np.exp(-(dallesT(U, V, gg, t, .10, False, haut)[0] / l) ** 2) * lisse(fbm(P, 1.1, k, 2), .0, .3)
    fi = F(.7, .0062, g + 8, g + 9) * .8; fi2 = F(.28, .0050, g + 18, g + 10) * .55 * lisse(c, .5, .1); he = .058 + .017 * fbm(P, 1.3, g + 12, 3) + .004 * fbm(P, 6, g + 13) + .0014 * f30 + .0005 * f80; e = lisse(c, 0, .025)
    h = h + (np.maximum(he, h + .005) - h) * e - (.011 * fi + .007 * fi2) * e; jus = lisse(fbm(cyl(U, V, g, 5, .7), 1.2, g + 14), .05, .65)
    en = lin('#b3a283') * (1 + .20 * f2 + .16 * f9 + .08 * f30 + .07 * f80)[..., None] * (1 - .50 * jus)[..., None] * (1 - .75 * np.maximum(fi, .8 * fi2))[..., None] * (1 - .35 * lisse(fbm(P, 3.1, g + 15), .15, .6))[..., None]; en = np.where((np.exp(-((c - .02) / .035) ** 2) > .35)[..., None], en * 1.18, en)
    col = col * (1 - e)[..., None] + en * e[..., None]; x = np.maximum(np.exp(-((V - 1.02 - .1 * f2) / .20) ** 2) * .38, lisse(V + .18 * f2, .42, .02) * .6) * bas_sale; col = col * (1 - x[..., None] * np.array([.75, .85, 1.0]))
    s = np.clip(suie(U, V) * (1 + .55 * f2 + .25 * f9), 0, .97)[..., None]; col = col * (1 - s) + lin('#0b0705') * s; v = p3(U, -h, V).reshape(-1, 3); q = quads(*U.shape); at = dict(coul=np.clip(col, 0, 1).reshape(-1, 3), rug=np.clip(.86 - .25 * s[..., 0], .3, 1).ravel())
    v, q, at = ourlet(v, q, len(us), len(vs), at, np.array([0, recul, 0]))
    if trou is not None: t = trou(v[:, 0], v[:, 2]); q = q[~t[q].all(1)]
    return maillage(nom, v, q, mat, at)


# ================================================================== les meubles
@piece('table-taverne', 'taverne', 'table de taverne en vieilles planches grasses, tréteaux chevillés, ronds de chope et coups de couteau')
def _(e):
    H = .625; e['fin'] = .8; cernes(e['TABLE'], [(-.42, .13, .052), (-.36, .17, .052), (.10, -.20, .050), (.44, .05, .055), (.50, -.17, .050), (-.10, .22, .046), (-.55, -.16, .052)], H - .03)
    e['plateau'](1.41, .70, H, (0, 0, 0), 0, 3, e['TABLE'], 400); chevilles(e, [(s * .465, y, H - .002) for s in (-1, 1) for y in (-.275, -.19, -.045, .05, .185, .28)])
@piece('petite-table', 'taverne', 'petite table pour une seule personne, celle du Cochon Pensif')
def _(e):
    H = .60; e['fin'] = .7; cernes(e['TABLE'], [(.12, .08, .046), (.08, .10, .046), (-.17, -.12, .042)], H - .03); e['plateau'](.62, .56, H, (0, 0, 0), 0, 3, e['TABLE'], 430, .045, .125); chevilles(e, [(s * .185, y, H - .002) for s in (-1, 1) for y in (-.2, -.13, .02, .15, .21)])
def chevilles(e, P):
    for x, y, z in P: tourne('cheville', [(0, .0035), (.007, .003), (.0095, .0005), (.010, -.004)], 20, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]] + x * 9, teinte=np.full(len(v), .62), cer=np.hypot(v[:, 0], v[:, 1]), bout=np.ones(len(v))), (x, y, z), f=lambda v, a: v + .0008 * fbm(v + x * 5, 130, 3)[:, None])
@piece('banc', 'taverne', "banc de taverne, assise creusée par l'usage, pieds écartés")
def _(e): e['fin'] = .62; e['banc'](1.24, (0, 0, 0), 0, 420); chevilles(e, [(a * .45, b * .072, .3655) for a in (-1, 1) for b in (-1, 1)])
@piece('chaise-paillee', 'taverne', 'chaise de campagne à assise de paille tressée')
def _(e):
    T = e['TABLE']; att = lambda v: dict(teinte=np.full(len(v), .85), alea=np.full(len(v), .3))
    def baton(P, r, n=26, k=14, g=0):
        C = courbe(P, k) if len(P) > 2 else np.linspace(*P, 26); t = np.linspace(0, 1, len(C)); q = np.random.default_rng(g); rr = np.broadcast_to(r, (len(C),)) * (1 + .06 * np.sin(t * 9 + g) + .10 * np.exp(-((t - .5) / .10) ** 2)); o = cordon('bâton', C, rr, T, n, att); d = q.uniform(-20, 20, 3)
        return points(o, lambda v: v + .0016 * np.stack([fbm(v + d, [30, 30, 7], g + i, 3) for i in range(3)], -1))
    for a in (-1, 1):
        baton([(a * .165, -.155, 0), (a * .164, -.152, .17), (a * .158, -.15, .365)], .0175, g=a + 2); baton([(a * .155, .175, 0), (a * .150, .15, .34), (a * .158, .172, .56), (a * .166, .215, .80)], .0175, g=a + 5); tourne('pomme', [(0, -.02), (.017, -.018), (.0195, .0), (.012, .010), (.019, .022), (.014, .036), (0, .040)], 28, T, lambda v, a: dict(rep=v[:, [2, 0, 1]] + 3, teinte=np.full(len(v), .8)), (a * .166, .216, .805), doux=True)
        for z in (.12, .235): baton([(a * .162, -.153, z), (a * .152, .155, z + .012)], .0105, 18, g=7 + a)
    for y, z in ((-.153, .095), (-.153, .205), (.158, .16)): baton([(-.163, y, z), (.163, y, z)], .0105, 18, g=int(z * 100))
    for i, z in enumerate((.49, .60, .725)):
        def cintre(v): v = v.copy(); v[:, 1] += .020 * (1 - (v[:, 0] / .16) ** 2); v[:, 2] *= 1 + .25 * np.cos(v[:, 0] / .16 * 1.4) * (i == 2); return v
        bois('barrette', .315, .015, .060, (0, .157 + (z - .34) * .125, z), (-7, 0, 0), T, .006, .0045, .006, .002, 1, 0, 0, .002, eclats=.8, forme=cintre, teinte=.95)
    # la paille : des torons tournés en carré, plongeant vers la croix du milieu
    # chaque toron est un vrai cordon : un relief sculpté d'un seul tenant se dépliait en milliers de miettes
    m = e['PIERRE'].copy(); m.name = 'paille'; no = 17; R = np.random.default_rng(6)
    for i in range(no + 3):
        bord = max(0, i - no + 1); k = min((i + .5) / no, 1 - .5 / no + .012); zz = .364 - .028 * (1 - k ** 2.4) - .0085 * bord
        for c in range(4):
            u = np.linspace(-1, 1, max(9, int(60 * k))); g = R.uniform(0, 9); px, py = (u * k * .187, np.full(len(u), (1 if c < 2 else -1) * k * .178)); px, py = (px, py) if c % 2 else (np.full(len(u), (1 if c < 2 else -1) * k * .187), u * k * .178)
            C = p3(px, py, zz + .0007 * np.sin(u * 5 + g) - .0025 * np.abs(u) ** 12); lo = u * k * .18; ton = 1 + .22 * R.normal()
            o = cordon('toron', C, .0061 * (1 + .05 * np.sin(u * 9 + g)), m, 14)
            v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); l = v[:, 0] if c % 2 else v[:, 1]; t = v[:, 1] if c % 2 else v[:, 0]; t0 = (1 if c < 2 else -1) * k * (.178 if c % 2 else .187); w = np.arctan2(v[:, 2] - zz, t - t0); tors = np.sin(l * 330 + w * 2 + g)
            points(o, lambda v, tors=tors: v + .00055 * tors[:, None] * np.stack([0 * w if c % 2 else np.cos(w), np.cos(w) if c % 2 else 0 * w, np.sin(w)], -1))
            cc = lin('#cfa45e') * np.clip(ton, .6, 1.3) * (.78 + .22 * tors + .18 * fbm(v, 55, 6, 2))[:, None] * (1 - .45 * np.exp(-((v[:, 0] / .11) ** 2 + ((v[:, 1] + .02) / .10) ** 2)) * lisse(fbm(v * [1, 1, 0], 11, 8), -.4, .5))[:, None]
            a = o.data.attributes.new('coul', 'FLOAT_VECTOR', 'POINT') if 'coul' not in o.data.attributes else o.data.attributes['coul']; a.data.foreach_set('vector', np.clip(cc, 0, 1).astype(np.float32).ravel()); (o.data.attributes.new('rug', 'FLOAT', 'POINT') if 'rug' not in o.data.attributes else o.data.attributes['rug']).data.foreach_set('value', np.full(len(v), .72, np.float32))


# ================================================================== la vaisselle
def chope(e, p=(0, 0, 0), lac=0, g=0, bleu='#2f4a78', coul='#b9ae9a', h=.175, biere=False, ech=1.3, brune=False):
    """La chope de grès gris à décor bleu de cobalt des photos de Porkopédia : traces de tour, grains du sel, décor peint en relief, ébréchure."""
    n = 360; pr = [(0, .007), (.046, .007), (.049, .004), (.052, 0), (.058, 0), (.0625, .006), (.0615, .014), (.0585, .019), (.0605, .032), (.0632, .062), (.0632, .100), (.0600, .128), (.0572, h - .026), (.0560, h - .014), (.0585, h - .009), (.0588, h - .004), (.0565, h), (.0530, h - .001), (.0512, h - .008), (.0520, .10), (.0530, .03), (.047, .017), (0, .016)]
    def dessin(v, a):
        z = v[:, 2]; dedans = np.hypot(v[:, 0], v[:, 1]) < .0545; f = 0; tr = lambda d, l: lisse(d, l * 1.15, l * .80)
        if brune: f = np.maximum(tr(np.abs(z - .052 - .0035 * np.sin(a * 12)), .0022), tr(np.abs(z - .118 + .0035 * np.sin(a * 12)), .0022)); f = np.maximum(f, tr(np.abs(((z - .06) / .050) % .25 - .125) + .06 * np.abs(((a * 12 / TAU) % 1) - .5), .030) * (z > .062) * (z < .110))
        else:
            f = np.maximum(tr(np.abs(z - .080 - np.sin(a * 5) * .020), .0021), tr(np.abs(z - .080 - np.sin(a * 5 + 1.1) * .020), .0010))
            for k in range(5):
                u = ((a - (k + .5) * TAU / 5 + math.pi) % TAU - math.pi) * .0632; zz = z - .084; d, t = np.hypot(u, zz), np.arctan2(zz, u); pe = .0165 + .0045 * np.cos(t * 7); fl = tr(np.maximum(d - pe, 0) + .001, .0022) * (1 - .75 * tr(np.abs((t * 7 / TAU + .5) % 1 - .5) * d, .0011) * (d > .006)) * (1 - tr(np.abs(d - .0062), .0011)); f = np.maximum(f, fl)
                for s in (-1, 1): uu, zv = u - s * .0245, zz + .016 * s; f = np.maximum(f, tr(np.maximum(np.hypot(uu * .7 + zv * s * .3, zv * .5 - uu * s * .35) - .0042, 0) + .0004, .0012))
            for z0, l in ((.0265, .0013), (.0295, .0006), (.1345, .0014), (.1375, .0006)): f = np.maximum(f, tr(np.abs(z - z0), l))
        return np.clip(f, 0, 1) * ~dedans, dedans
    ab = lambda v, a: np.exp(-(((a - 2.1 + math.pi) % TAU - math.pi) * .058 / .009) ** 2 - ((v[:, 2] - h) / .005) ** 2)
    def forme(v, a):
        N = np.c_[np.cos(a), np.sin(a), 0 * a]; f, d = dessin(v, a); z = v[:, 2]; q = .00016 * np.sin(z * 1150 + a * .5 + 2 * fbm(p3(z * 30, 0, g), 1, g)) * lisse(z, .02, .05) + .0006 * fbm(v + g, 22, g) + .00022 * fbm(v + g, 260, g + 1, 2) + .0005 * f; q = np.where(d, -q, q); v = v + N * q[:, None]; v[:, 2] -= .0045 * ab(v, a) * (1 + .5 * fbm(v + g, 180, 4)); v[:, 0] *= 1.006; return v
    def att(v, a):
        f, d = dessin(v, a); z = v[:, 2]; m = fbm(v + g, 28, g); s = fbm(v + g, 330, g, 2); c = lin(coul) * (1 + .20 * m + .16 * fbm(v + g, 140, g, 2))[:, None]; jus = lisse(fbm(np.c_[np.cos(a) * 9, np.sin(a) * 9, z * 12] + g, 1, g + 3), .1, .7); c = c * (1 - .18 * jus)[:, None]
        c = c * (1 - .55 * lisse(z, .010, 0))[:, None]; b = lisse(ab(v, a), .30, .45)[:, None]; c = c * (1 - b) + lin('#cbb898') * b
        if d.any(): c = np.where(d[:, None], c * (1 - .55 * lisse(z, .14, .03))[:, None], c)
        return dict(coul=np.clip(c, 0, 1))
    if 'grains' not in e: e['grains'] = grains(e['GRES'])
    o = [tourne('grès', pr, n, decor_grès(e, f'decor_{g}', dessin, lin(bleu), .2), att, lisser=16, f=forme, doux=False)]; me = o[0].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); i = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', i)
    u = ((i % n) / n).reshape(-1, 4); u = np.where((np.ptp(u, 1) > .5)[:, None] & (u < .5), u + 1, u); w = v[i, 2] / .2; w = np.where(np.hypot(v[i, 0], v[i, 1]) < .0548, .001, w); me.uv_layers.new(name='image').data.foreach_set('uv', np.c_[u.ravel(), w].astype(np.float32).ravel()); C = courbe([(.054, 0, .146), (.082, 0, .1525), (.104, 0, .128), (.103, 0, .080), (.080, 0, .046), (.055, 0, .037)], 26); t = np.linspace(0, 1, len(C)); r = .0098 + .0045 * np.exp(-(t / .08) ** 2) + .004 * np.exp(-((1 - t) / .08) ** 2)
    an = cordon('anse', C, r, e['GRES'], 40); v0 = np.empty(len(an.data.vertices) * 3, np.float32); an.data.vertices.foreach_get('co', v0); v0 = v0.reshape(-1, 3).astype(float); aa = np.tile(np.arange(40) / 40 * TAU, len(v0) // 40); T_ = np.repeat(np.r_[C[:1], C, C[-1:]], 40, 0); v0 = T_ + (v0 - T_) * np.c_[np.ones(len(aa)), np.full(len(aa), 1.25), np.ones(len(aa))] * (1 - .13 * np.exp(-((np.sin(aa * 1.5)) / .35) ** 2))[:, None] + .0005 * fbm(v0 + g, 60, g + 5)[:, None]; an.data.vertices.foreach_set('co', v0.astype(np.float32).ravel())
    c = lin(coul) * (1 + .22 * fbm(v0 + g, 40, g))[:, None]; k = lisse(np.abs(np.repeat(np.r_[0, t, 1], 40) * 12 % 1 - .5), .15, .09)[:, None] * (.8 * (not brune)) * (v0[:, :1] > .075); c = c * (1 - k) + lin(bleu) * k; an.data.attributes.new('coul', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.clip(c, 0, 1).astype(np.float32).ravel()); o.append(an)
    if biere:
        N = 150; mo = mat_points('mousse', .75); pf = [(.054, .150), (.0545, .163), (.0535, h + .003), (.049, h + .012), (.038, h + .018), (.02, h + .021), (0, h + .022)]
        def fm(v, a): b = np.clip(fbm(v, 55, 3, 3), -.3, 1); return v + np.c_[np.cos(a), np.sin(a), 1.6 * lisse(v[:, 2], h, h + .012)] * (.0035 * b - .0014 * lisse(fbm(v, 230, 5, 2), .25, .5))[:, None] * (v[:, 2:] > h - .004)
        o.append(tourne('mousse', pf[::-1], N, mo, lambda v, a: dict(coul=np.clip(lin('#e6d6b4') * (1 + .16 * fbm(v, 55, 3, 3) - .35 * lisse(fbm(v, 230, 5, 2), .25, .5))[:, None], 0, 1)), lisser=14, f=fm))
        for a0, l in ((.6, .05), (3.6, .085), (5.0, .03)):      # la mousse qui coule le long du grès
            z = np.linspace(h + .003, h - l, 40); u = np.linspace(0, 1, 40); R_ = np.interp(z, [p_[1] for p_ in pr[7:16]], [p_[0] for p_ in pr[7:16]]) + .0012; w = .0055 * (1 - .35 * np.sin(u * 3)) * np.sqrt(np.clip(1.02 - u ** 6, 0, 1)); c_ = cordon('coulure', np.c_[R_ * np.cos(a0 + .06 * np.sin(u * 5)), R_ * np.sin(a0 + .06 * np.sin(u * 5)), z], w, mo, 18); q_ = c_.data; vv = np.empty(len(q_.vertices) * 3, np.float32); q_.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3); vv += .0008 * fbm(vv, 140, 4, 2)[:, None]; q_.vertices.foreach_set('co', vv.ravel()); q_.attributes.new('coul', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.tile(lin('#e2d2ae'), len(vv)).astype(np.float32))
    r = bpy.data.objects.new('chope', None); bpy.context.scene.collection.objects.link(r); r.location = p; r.scale = (ech,) * 3; r.rotation_euler = (0, 0, math.radians(lac))
    for q in o: q.parent = r
@piece('chope-gres', 'taverne', 'chope de grès gris au sel, décor bleu de cobalt, bord ébréché (vide)', res=4096)
def _(e): chope(e, g=1, lac=-35)
@piece('chope-gres-pleine', 'taverne', 'chope de grès à décor bleu, pleine, la mousse qui déborde', res=4096)
def _(e): chope(e, g=2, lac=-35, biere=True)
@piece('chope-gres-brune', 'taverne', 'chope de grès brun, frise tracée au noir (vide)', res=4096)
def _(e): chope(e, g=3, lac=-35, coul='#93704a', bleu='#2a170c', brune=True)
def marteler(o, n, g, prof=.0005): return points(o, lambda v: v + np.stack([bruit(v, 95, g + i) for i in range(3)], -1) * prof + np.stack([fbm(v, 12, g + 5 + i) for i in range(3)], -1) * prof * 2.4)
@piece('assiette-etain', 'taverne', "assiette d'étain cabossée, bord mouluré")
def _(e):
    r = .12; o = tourne('assiette', [(0, .003), (r * .55, .003), (r * .60, .0), (r * .64, .001), (r * .70, .010), (r * .96, .0195), (r, .020), (r * 1.012, .0225), (r * 1.0, .0252), (r * .97, .0245), (r * .955, .0228), (r * .93, .0232), (r * .72, .0142), (r * .63, .0065), (0, .0055)], 220, e['ETAIN'], lisser=12); marteler(o, 0, 3, .0007)
@piece('bol-de-soupe', 'taverne', "bol de terre vernissée, soupe épaisse, cuillère d'étain")
def _(e):
    r = .10; m = mat_points('grès verni', .22); c1, c2 = lin('#7a4526'), lin('#2a140b')
    def f(v, a): return v + np.c_[np.cos(a), np.sin(a), 0 * a] * (.0009 * np.sin(v[:, 2] * 700) + .0010 * fbm(v, 26, 3))[:, None]
    def at(v, a): z = v[:, 2]; g_ = lisse(z + .012 * fbm(np.c_[np.cos(a) * 3, np.sin(a) * 3, z * 0], 1, 5), .034, .038)[:, None]; c = (lin('#a5663c') * (1 - g_) + c1 * g_) * (1 + .3 * fbm(v, 30, 5) + .15 * fbm(v, 220, 6, 2))[:, None]; b = lisse(z, .058, .066)[:, None]; return dict(coul=np.clip(c * (1 - .7 * b) + c2 * .7 * b, 0, 1))
    tourne('bol', [(0, .005), (r * .46, .004), (r * .50, 0), (r * .56, .0), (r * .58, .010), (r * .82, .028), (r * .97, .050), (r, .064), (r * .99, .0675), (r * .955, .067), (r * .93, .05), (r * .75, .028), (0, .014)], 240, m, at, f=f, lisser=12)
    N = 260; x, y = np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, N)); k = np.maximum(1, np.hypot(x, y)); x, y = x / k * r * .945, y / k * r * .945; P = p3(x, y, 0); R = np.random.default_rng(4); z = .054 + .0012 * fbm(P, 40, 2) + .003 * lisse(np.hypot(x, y) / r, .86, .945); c = lin('#8a4a16') * (1 + .25 * fbm(P, 50, 3) + .2 * fbm(P, 220, 4, 2))[..., None]
    for i in range(34):      # légumes, lard, yeux de gras
        a, q = R.uniform(0, TAU), R.uniform(0, .80) ** .6 * r * .86; s = R.uniform(.004, .009); t = R.uniform(0, 3); u, w = (x - q * math.cos(a)), (y - q * math.sin(a)); u, w = u * math.cos(t) + w * math.sin(t), w * math.cos(t) - u * math.sin(t); d = (np.abs(u / s) ** 3 + np.abs(w / s / .7) ** 3) ** (1 / 3) + .15 * fbm(P, 150, i); z = np.maximum(z, .054 - .002 + .0062 * np.sqrt(np.clip(1.1 - d ** 2, 0, 1))); b = lisse(d, 1.0, .88)[..., None]; c = c * (1 - b) + lin(('#c8622a', '#b98a4a', '#6f7a35', '#a4543f')[i % 4]) * (1 + .3 * fbm(P, 120, i))[..., None] * b
    maillage('soupe', p3(x, y, z).reshape(-1, 3), quads(N, N), mat_points('soupe', .16), dict(coul=np.clip(c, 0, 1).reshape(-1, 3))); C = courbe([(.02, .012, .058), (.045, .024, .068), (.085, .045, .085), (.135, .070, .100), (.158, .083, .102)], 18); t = np.linspace(0, 1, len(C)); o = cordon('cuillère', C, .0030 + .0022 * lisse(t, .75, 1), e['ETAIN'], 20); marteler(o, 0, 5, .0003)
@piece('bougies-fondues', 'taverne', 'trois bougies qui se sont fondues ensemble, allumées', res=4096, sombre=True)
def _(e):
    for x, y, h, r, g in ((-.012, .0, .105, .022, 1), (.044, .012, .062, .024, 2), (.010, .046, .158, .018, 3)): bougie(e, (x, y, .003), h, r, g)
    # flaque en rayons : son bord suit la cire au lieu de tomber sur un quadrillage
    N, K = 420, 60; a = np.arange(N) / N * TAU; c = np.array([.012, .020])
    def champ(x, y): P = p3(x, y, 3); return np.minimum.reduce([np.hypot(x + .012, y) / .058, np.hypot(x - .044, y - .012) / .060, np.hypot(x - .010, y - .046) / .056]) + .20 * fbm(P, 22, 4), P
    r = np.linspace(.03, .13, 400); d = np.stack([champ(c[0] + np.cos(a) * q, c[1] + np.sin(a) * q)[0] for q in r]); R = r[np.argmax(d > 1, 0)]; R = np.stack([np.roll(R, k) for k in range(-3, 4)]).mean(0)
    t = 1 - (1 - np.linspace(.02, 1, K)) ** 1.6; x, y = c[0] + t[:, None] * R * np.cos(a), c[1] + t[:, None] * R * np.sin(a); d, P = champ(x, y); b = 1 - t[:, None] ** 6
    z = b * (.0035 + .008 * np.sqrt(np.clip(1 - d, 0, 1)) + .0012 * fbm(P, 60, 5) + .0025 * np.abs(fbm(P, 34, 8))); maillage('cire fondue', p3(x, y, z).reshape(-1, 3), quads(K, N, True), e['CIRE'])
@piece('bougie', 'taverne', 'bougie de suif allumée, coulures épaisses, sa flaque de cire', res=2048, sombre=True)
def _(e): bougie(e, (0, 0, .003), .14, .019, 7); flaque_cire(e, .045)
def flaque_cire(e, r): n = 160; tourne('cire fondue', [(0, .009), (r * .5, .008), (r * .85, .004), (r, 0)], n, e['CIRE'], f=lambda v, a: v * np.c_[(1 + .30 * fbm(np.c_[np.cos(a), np.sin(a), 0 * a], 1.3, 3, 2))[:, None].repeat(2, 1), 1 + .3 * fbm(v, 40, 5)], lisser=14)
def bougie(e, p, h, r, g):
    R = np.random.default_rng(g); K = 9; c = R.uniform(0, TAU, K); l = R.uniform(.25, .98, K); w = R.uniform(.12, .24, K)
    def f(v, a):
        k = np.zeros(len(v)); z = v[:, 2] / h
        for x, y, s in zip(c, l, w): d = np.abs((a - x + .12 * np.sin(z * 7 + x) + math.pi) % TAU - math.pi); s = s * (1 + .9 * np.exp(-((z - 1 + y) / .05) ** 2)); k = np.maximum(k, np.exp(-(d / s) ** 2) * lisse(z, 1 - y - .05, 1 - y + .02) * (.7 + .7 * np.exp(-((z - 1 + y) / .06) ** 2)))
        s = np.hypot(v[:, 0], v[:, 1]) > r * .72; v = v.copy(); v[:, :2] *= (1 + s * (.32 * k + .06 * fbm(v + g, 40, g) + .02 * fbm(v + g, 170, g + 1)))[:, None]; v[:, 2] += lisse(z, .70, .97) * (.010 * fbm(np.c_[np.cos(a), np.sin(a), 0 * a], 1.5, g) + .002 * fbm(v, 90, g)); return v
    tourne('bougie', [(0, 0), (r, 0), (r, h * .97), (r * .88, h), (r * .62, h - .006), (r * .35, h - .011), (0, h - .012)], 130, e['CIRE'], f=f, pos=p, lisser=22); cordon('mèche', courbe([(p[0], p[1], p[2] + h - .014), (p[0] + .001, p[1], p[2] + h), (p[0] + .003, p[1], p[2] + h + .009)], 8), .0015, e['NOIR'], 10); flamme((p[0] + .0015, p[1], p[2] + h + .003))
@piece('cartes-et-mise', 'taverne', 'partie de cartes abandonnée : neuf cartes, sept pièces de mise')
def _(e):
    R = np.random.default_rng(3); im = [images_cartes(k) for k in range(4)]
    for i in range(9):
        a, b = R.uniform(-.095, .095), R.uniform(-.065, .065); t = R.uniform(0, 360); m = mat_image(f'carte {i % 4}', im[i % 4] if i % 3 else im[3], .55); W, H = .058, .090; n = 26; k = .004 + .004 * R.uniform(); o = feuille('carte', W, H, m, (a, b, .0012 + i * .0016), (-90, 0, t), n, lambda x, z: k * .5 * (x / .03) ** 2 * (1 + .3 * z / .045) + .0008 * fbm(p3(x, z, i), 20, i)); points(o, lambda v, i=i: v + [0, 0, .0006 + i * .0014 - v[:, 2].min()])
    for i in range(7): x, y = .12 + R.uniform(-.035, .035), -.03 + R.uniform(-.055, .055); o = tourne('pièce', [(0, .0020), (.0095, .0020), (.0102, .0026), (.0118, .0026), (.0124, .0018), (.0124, .0004), (.0118, 0), (0, 0)], 72, e['LAITON'] if i % 2 else e['CUIVRE'], pos=(x, y, .0004 + .0027 * (i % 3)), rot=(R.normal(0, 2), R.normal(0, 2), 0), lisser=5, f=lambda v, a, i=i: v + [0, 0, 1] * (.0006 * lisse(bruit(v + i, 420, i), .0, .3) * (np.hypot(v[:, 0], v[:, 1]) < .009) * (v[:, 2] > .001))[:, None])
def images_cartes(k):
    """Le dos, et trois figures de Porkonia : la Chope, le Jambon et la Couronne."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    f = f'/tmp/carte_{k}.png'; W, H = 580, 900; c = '#7a2a20'; n = '#2a1a12'; im = Image.new('RGB', (W, H), '#d9c9a2' if k < 3 else c); d = ImageDraw.Draw(im); P = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', t)
    if k == 3:
        d.rectangle((28, 28, W - 28, H - 28), outline='#d9c9a2', width=8)
        for i in range(-20, 30): d.line((i * 44, 40, i * 44 + 820, 860), fill='#a9583f', width=5); d.line((i * 44, 860, i * 44 + 820, 40), fill='#a9583f', width=5)
        d.rectangle((0, 0, W, 27), fill=c); d.rectangle((0, H - 27, W, H), fill=c); d.rectangle((0, 0, 27, H), fill=c); d.rectangle((W - 27, 0, W, H), fill=c); d.rectangle((28, 28, W - 28, H - 28), outline='#d9c9a2', width=8)
    else:
        d.rectangle((30, 30, W - 30, H - 30), outline=n, width=5); X, Y = W / 2, H / 2
        if k == 0: d.rounded_rectangle((X - 110, Y - 130, X + 90, Y + 160), 20, fill='#c08a35', outline=n, width=9); d.arc((X + 12, Y - 80, X + 162, Y + 100), -90, 90, fill=n, width=24); [d.ellipse((X - 140 + i * 40, Y - 190 + i % 2 * 16, X - 60 + i * 40, Y - 100 + i % 2 * 16), fill='#efe4c6', outline=n, width=6) for i in range(6)]
        if k == 1: d.ellipse((X - 130, Y - 160, X + 130, Y + 120), fill='#a8412c', outline=n, width=9); d.ellipse((X - 60, Y - 95, X + 70, Y + 35), fill='#e2b99a', outline=n, width=6); d.rectangle((X - 20, Y + 110, X + 20, Y + 210), fill='#e9ddc0', outline=n, width=7); d.ellipse((X - 48, Y + 185, X + 6, Y + 240), fill='#e9ddc0', outline=n, width=7); d.ellipse((X - 6, Y + 185, X + 48, Y + 240), fill='#e9ddc0', outline=n, width=7)
        if k == 2: d.polygon([(X - 170, Y + 120), (X - 190, Y - 110), (X - 85, Y), (X, Y - 170), (X + 85, Y), (X + 190, Y - 110), (X + 170, Y + 120)], fill='#c39a3a', outline=n, width=9); d.rectangle((X - 170, Y + 100, X + 170, Y + 160), fill=c, outline=n, width=8)
        for t in (0, 1): d.text((56, 44), ('10', 'V', 'R')[k], font=P(96), fill=c if k else n); im = im.rotate(180); d = ImageDraw.Draw(im)
    a = np.asarray(im, float) / 255; y, x = np.mgrid[:H, :W]; g = fbm(p3(x / 580, y / 580, k), 4, k, 5); b = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)); a = a * (1 - .22 * lisse(g, -.1, .7) - .45 * np.exp(-b / 14) * (.6 + .5 * g))[..., None] * [1, .95, .84]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f); return f


# ================================================================== ce qui pend, ce qui traîne
@piece('chaudron-cremaillere', 'taverne', 'chaudron de fonte plein de potée, pendu à sa chaîne (accroche en haut)')
def _(e):
    F = e['FER']; Z = 1.05; m = mat_metal('fonte du chaudron', lin('#3a3633'), .12, .55, sale=.7)
    for i in range(12):
        a = np.linspace(0, TAU, 33); z = Z - .032 - i * .050; q = np.stack([.0155 * np.cos(a), 0 * a, .031 * np.sin(a)], -1); q = q[:, [1, 0, 2]] if i % 2 else q; cordon('maillon', q + [0, 0, z], .0046, F, 14, bouts=False)
    cordon('crochet', courbe([(0, 0, .448), (0, 0, .425), (.004, 0, .405), (0, 0, .392), (-.012, 0, .398), (-.014, 0, .412)], 10), .0052, F, 16); cordon('anse', courbe([(-.176, 0, .238), (-.160, 0, .315), (-.09, 0, .378), (0, 0, .398), (.09, 0, .378), (.160, 0, .315), (.176, 0, .238)], 16), .0065, F, 18)
    for s in (-1, 1): cordon('oreille', [(s * (.176 + .014 * math.cos(a)), 0, .238 + .016 * math.sin(a)) for a in np.linspace(0, TAU, 25)], .0055, m, 14, bouts=False)
    for a in (.5, 2.6, 4.7): tourne('pied', [(0, 0), (.011, 0), (.012, .01), (.016, .05), (.02, .07)], 28, m, pos=(.10 * math.cos(a), .10 * math.sin(a), 0), rot=(0, 0, 0), lisser=6)
    o = tourne('chaudron', [(0, .042), (.06, .044), (.125, .066), (.168, .115), (.180, .165), (.170, .215), (.158, .238), (.160, .243), (.178, .252), (.180, .260), (.170, .262), (.150, .246), (.158, .21), (.168, .165), (.155, .12), (.11, .08), (0, .06)], 260, m, lisser=14, f=lambda v, a: v + np.c_[np.cos(a), np.sin(a), 0 * a] * (.0016 * np.exp(-((v[:, 2] - .165) / .0035) ** 2) + .0014 * fbm(v, 30, 2, 5))[:, None])
    N = 260; x, y = np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, N)); k = np.maximum(1, np.hypot(x, y)); x, y = x / k * .155, y / k * .155; P = p3(x, y, 0); R = np.random.default_rng(6); z = .220 + .003 * fbm(P, 24, 2); c = lin('#7a3c12') * (1 + .3 * fbm(P, 40, 3) + .2 * fbm(P, 200, 4, 2))[..., None]
    for i in range(60):
        a, q = R.uniform(0, TAU), R.uniform() ** .55 * .145; s = R.uniform(.007, .021); d = np.hypot(x - q * math.cos(a), (y - q * math.sin(a)) * R.uniform(.8, 1.6)) / s + .2 * fbm(P, 70, i); z = np.maximum(z, .214 + s * .75 * np.sqrt(np.clip(1.15 - d ** 2, 0, 1))); b = lisse(d, 1.04, .92)[..., None]; c = c * (1 - b) + lin(('#c06a2a', '#c9a45e', '#7d8a3a', '#a2503c', '#d8c79a')[i % 5]) * (1 + .3 * fbm(P, 90, i))[..., None] * b
    maillage('potée', p3(x, y, z).reshape(-1, 3), quads(N, N), mat_points('potée', .22), dict(coul=np.clip(c, 0, 1).reshape(-1, 3)))
@piece('poele-cuivre', 'taverne', 'poêle de cuivre patinée à queue de fer, pendue à son clou (dos au mur)')
def _(e):
    r = .11; C = e['CUIVRE']; z0 = -.33; o = tourne('poêle', [(0, .0025), (r * .78, .0015), (r * .85, .003), (r * .97, .036), (r * 1.0, .0395), (r * .985, .0405), (r * .945, .037), (r * .82, .0065), (0, .0055)], 260, C, lisser=16, pos=(0, -.012, z0), rot=(90, 0, 0)); points(o, lambda v: v + [0, 1, 0] * (.0005 * bruit(v, 70, 3) + .0012 * fbm(v, 13, 4))[:, None])
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-6); b.to_mesh(o.data); b.free() # le centre : 260 points confondus y laissaient un rond d'usure
    q = bois('queue', .235, .020, .006, (0, -.026, -.125), (0, 90, 0), e['FER'], .004, .003, .0025, .0008, 0, 0, 0, .0008, eclats=.2, forme=lambda v: v * np.c_[np.ones(len(v)), 1 - .28 * np.cos(v[:, 0] * 13), np.ones(len(v))]); points(q, lambda v: v + [0, 1, 0] * (.012 * lisse(v[:, 2], -.13, -.02) - .006 * lisse(v[:, 2], -.17, -.24))[:, None]); cordon('anneau', [(.0125 * math.cos(a), -.014, .0 + .0145 * math.sin(a)) for a in np.linspace(0, TAU, 33)], .0032, e['FER'], 14, bouts=False)
    for z in (-.205, -.222): tourne('rivet', [(0, .0030), (.004, .0025), (.006, 0)], 18, C, pos=(0, -.030, z), rot=(90, 0, 0))
    clou((0, -.022, .010), (90, 0, 0), e['FER'], .008); cordon('tige du clou', [(0, -.022, .010), (0, .004, .010)], .003, e['FER'], 12)
def tete_ail(v, w, g): k = 1 + .085 * np.abs(np.cos(w * 4 + g)) ** .6 * np.exp(-((v[:, 2] + .004) / .026) ** 2) * 1.6 - .06; return v * np.c_[k, k, np.ones(len(v))]
def tresse(e, n, r, g, ail):
    R = np.random.default_rng(g); L_ = .09 + n * .036; fa = mat_points('fanes', .85)
    for b in range(3):      # une vraie tresse à trois brins
        t = np.linspace(0, 1, 160); ph = t * n * 1.6 + b * TAU / 3; C = np.c_[.011 * np.sin(ph), .006 * np.sin(2 * ph), -t * L_]; o = cordon('fane', C, .0085 * (1 - .25 * t), fa, 20); q = o.data; v = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = bruit(p3(np.tile(np.arange(20), len(v) // 20) * .9, v[:, 2] * 12, b), 1, g); v += np.c_[f, f, 0 * f] * .0012; q.vertices.foreach_set('co', v.ravel()); q.attributes.new('coul', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.clip(lin('#a08a58') * (1 + .35 * f + .2 * fbm(v, 90, g))[:, None], 0, 1).astype(np.float32).ravel())
    cordon('ficelle', [(.020 * math.cos(a), .016 * math.sin(a), -.012 - .0009 * a) for a in np.linspace(0, TAU * 5, 120)], .0016, e['CORDE'], 10); cordon('boucle', courbe([(-.006, 0, -.016), (-.014, 0, .012), (0, 0, .030), (.014, 0, .012), (.006, 0, -.016)], 12), .0019, e['CORDE'], 10)
    ma = mat_points('ail' if ail else 'oignon', .5 if ail else .3)
    for i in range(n):
        a = i * 2.4 + R.uniform(-.3, .3); k = r * R.uniform(.82, 1.12); gg = g * 50 + i
        def at(v, w, gg=gg, k=k):
            z = v[:, 2] / k; li = bruit(p3(np.cos(w) * 7, np.sin(w) * 7, z * .4), 1, gg) + .6 * bruit(p3(np.cos(w) * 22, np.sin(w) * 22, z * .5), 1, gg + 1); m = fbm(v + gg, 40, gg)
            c = lin('#ddd2bd') * (1 + .10 * li + .12 * m)[:, None] if ail else (lin('#b0692c') * (1 + .28 * li + .25 * m)[:, None]); vi = (lisse(li + .5 * m, .0, .9) * (.75 if ail else .5))[:, None]; c = c * (1 - vi) + lin('#8d6277' if ail else '#5d2411') * vi; b = lisse(z, .75, 1.2)[:, None]; c = c * (1 - .7 * b) + lin('#9a8355') * .7 * b; ra = lisse(z, -.70, -.82)[:, None]; return dict(coul=np.clip(c * (1 - ra) + lin('#6b553a') * ra, 0, 1))
        fo = (lambda v, w, gg=gg: tete_ail(v, w, gg) + .0006 * fbm(v + gg, 120, gg, 2)[:, None]) if ail else (lambda v, w, gg=gg: v * (1 + .035 * fbm(v + gg, 22, gg) + .010 * bruit(p3(np.cos(w) * 9, np.sin(w) * 9, v[:, 2] * 3), 1, gg))[:, None])
        tourne('tête', [(0, -k * .82), (k * .30, -k * .84), (k * .7, -k * .68), (k, -k * .1), (k * .74, k * .52), (k * .24, k * .95), (k * .13, k * 1.4), (k * .12, k * 1.9), (0, k * 1.92)], 84, ma, at, f=fo, pos=(math.cos(a) * r * 1.02, math.sin(a) * r * .95, -.075 - i * .036), rot=(math.degrees(-math.sin(a) * .45) * -1 + R.uniform(-12, 12), math.degrees(-math.cos(a) * .45) + R.uniform(-12, 12), 0), doux=True)
        for j in range(9): t = R.uniform(0, TAU); q = k * .16; b0 = np.array([math.cos(a) * r * 1.02 + q * math.cos(t), math.sin(a) * r * .95 + q * math.sin(t), -.075 - i * .036 - k * .80]); cordon('racine', courbe([b0, b0 + [.004 * math.cos(t), .004 * math.sin(t), -.005], b0 + [.008 * math.cos(t + 1), .008 * math.sin(t + 1), -.009]], 4), .0005, fa, 5, dict(coul=np.tile(lin('#8d7650'), (0, 1))) if False else None)
@piece('tresse-ail', 'taverne', "tresse d'ail violet, treize têtes (accroche en haut)")
def _(e): tresse(e, 13, .032, 1, True)
@piece('tresse-oignons', 'taverne', "tresse d'oignons dorés, dix têtes (accroche en haut)")
def _(e): tresse(e, 10, .042, 2, False)
@piece('guirlande-houblon', 'taverne', 'guirlande de houblon sec, 1,20 m, à courir le long d’une poutre (accroche en haut)')
def _(e):
    R = np.random.default_rng(8); H = mat_points('houblon', .85); x = np.linspace(-.6, .6, 120); tige = lambda x: p3(x, .008 * np.sin(x * 14), -.045 * np.abs(np.cos(x * math.pi / 1.2 * 2)) ** 2 * .0 - .055 * (1 - (np.abs(((x + .6) / .4) % 1 - .5) * 2) ** 2)); T = tige(x)
    for b in range(2): cordon('tige', T + np.c_[0 * x, .005 * np.sin(x * 60 + b * math.pi), .005 * np.cos(x * 60 + b * math.pi)], .0028, H, 10, lambda v: dict(coul=np.clip(lin('#6a5a34') * (1 + .5 * fbm(v, 90, 3))[:, None], 0, 1)))
    for i in range(150):      # chaque cône : des bractées en écailles
        p = tige(np.array(R.uniform(-.59, .59))) + [0, R.normal(0, .017), R.normal(-.008, .018)]; k = R.uniform(.75, 1.3); g = i; to = lin(('#8a9048', '#a09a55', '#73803c', '#a88f4e')[i % 4])
        def fo(v, w): z = (v[:, 2] / .043 + .5) * 7.5; et = np.floor(z); fr = z - et; pe = np.abs(np.sin(w * 2.5 + et * .63)); v = v.copy(); v[:, :2] *= (1 + .55 * (1 - fr) ** 1.0 * pe ** .7 - .18)[:, None]; v[:, 2] -= .0022 * pe * (1 - fr); return v
        def at(v, w): z = (v[:, 2] / .043 + .5) * 7.5; et = np.floor(z); fr = z - et; pe = np.abs(np.sin(w * 2.5 + et * .63)); return dict(coul=np.clip(to * (.45 + .75 * pe * (1 - .4 * fr) + .2 * fbm(v + g, 150, g, 2))[:, None], 0, 1))
        o = tourne('cône', [(0, -.0215), (.006, -.0195), (.012, -.012), (.0145, -.003), (.0125, .008), (.007, .017), (.002, .0212), (0, .0215)], 20, H, at, f=fo, pos=p, rot=tuple(R.uniform(-55, 55, 2)) + (R.uniform(0, 360),), lisser=5); o.scale = (k,) * 3
        q = tige(np.array(p[0] + R.uniform(-.006, .006))); cordon('pédoncule', courbe([q, (q + p) / 2 + [0, 0, .004], p + [0, 0, .004]], 5), .0011, H, 6, lambda v: dict(coul=np.clip(lin('#6a5a34') * (1 + .4 * fbm(v, 90, 3))[:, None], 0, 1)))
    for i in range(46):      # des feuilles sèches, recroquevillées
        n = 13; u, w = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n)); l = R.uniform(.025, .045); la = np.sin(w * math.pi) ** .7 * (1 + .35 * np.cos(w * 18)) * .42; g = 400 + i; V = p3(u * la * l, w * l, l * (.30 * u ** 2 * R.uniform(-1, 1) + .35 * w ** 2 * R.uniform(-1, 1) + .06 * fbm(p3(u, w, i), 3, g))); o = maillage('feuille', V.reshape(-1, 3), quads(n, n), H, dict(coul=np.clip(lin(('#7f7a3c', '#8d6f38', '#5f6a33')[i % 3]) * (1 + .35 * fbm(p3(u, w, i), 6, g) - .3 * np.exp(-(u / .08) ** 2))[..., None], 0, 1).reshape(-1, 3))); o.location = tige(np.array(R.uniform(-.58, .58))) + [0, R.normal(0, .012), 0]; o.rotation_euler = R.uniform(0, 6.3, 3)
    for s in (-1, 1): cordon('lien', [(s * .6 + .012 * math.cos(a), .012 * math.sin(a), -.004 + .001 * a) for a in np.linspace(0, TAU * 3, 60)], .0016, e['CORDE'], 8)
@piece('tas-de-bois', 'taverne', 'tas de bûches, moitié rondins sous écorce, moitié quartiers fendus', finesse=.7)
def _(e):
    R = e['R']; f = e['fin'] = .95
    for b in range(4):
        for a in range(5 - b % 2 - (b == 3) * 2):
            r = R.uniform(.060, .076); x = (a - (4 - b % 2 - (b == 3) * 2) / 2) * .152 + R.normal(0, .007); z = .072 + b * .128
            if (a * 3 + b * 5) % 7 < 3: rondin(e, (x, R.normal(0, .022), z), .46, r, 90 + R.normal(0, 3), a + 10 * b)
            else: bois('bois fendu', .46, r * 1.85, r * 1.65, (x, R.normal(0, .022), z), (R.uniform(-32, 32), 0, 90 + R.normal(0, 3)), e['BUCHE'], .009, .007, .010, .006, 5, 0, .12, .011)
def rondin(e, p, L, r, lac, g, mat=None):
    """Un rondin : l'écorce crevassée en long, le bois clair aux deux bouts."""
    n, m = 150, int(L / .0045); a = np.arange(n) / n * TAU; x = np.linspace(-L / 2, L / 2, m); X, T = np.meshgrid(x, a, indexing='ij'); P = np.stack([X * 6, np.cos(T) * 4.2, np.sin(T) * 4.2], -1) + g * 7; cv = np.abs(fbm(P, 1.4, g, 3)); f30 = fbm(P, 9, g + 1, 3); pel = lisse(fbm(P, .42, g + 2, 2), .40, .52); rr = r * (1 + .05 * np.sin(X * 11 + g) + .05 * np.cos(2 * T + g)) + (.0065 * lisse(cv, .02, .22) + .0012 * f30) * (1 - pel) - .003 * pel
    C = p3(X, rr * np.cos(T), rr * np.sin(T)); c = lin('#3d2f22') * (.35 + .9 * lisse(cv, .02, .3) + .35 * f30)[..., None]; li = lisse(fbm(P, 1.1, g + 7, 3), .30, .55)[..., None] * .55; c = c * (1 - li) + lin('#7d8168') * li; c = c * (1 - pel)[..., None] + lin('#8d6238') * (1 + .3 * f30)[..., None] * pel[..., None]
    M = mat or e.setdefault('EC2', mat_points('écorce vive', .92)); o = maillage('rondin', C.reshape(-1, 3), quads(m, n, True)[:, ::-1], M, dict(coul=np.clip(c, 0, 1).reshape(-1, 3), rep=np.stack([X + g, T * r, 0 * X], -1).reshape(-1, 3)), p, (0, 0, lac))
    for s in (-1, 1):
        k = np.linspace(1, 0, 46); b = C[0 if s < 0 else -1]; V = np.concatenate([b * [1, q, q] + [s * (.0015 * fbm(b * q * 30 + g, 1, g) - .002 * np.exp(-((((a * 5 / TAU) + .1 * g) % 1 - .5) / .02) ** 2) * (q > .15)).mean() * 0, 0, 0] for q in k]); d = np.hypot(V[:, 1], V[:, 2]); aa = np.arctan2(V[:, 2], V[:, 1]); rf = np.random.default_rng(g * 2 + (s > 0)); fe = np.maximum.reduce([np.exp(-(((aa - t0 + .25 * np.sin(d * 42 + t0) + math.pi) % TAU - math.pi) * d / w0) ** 2) * lisse(d, r * l0, r * (l0 + .25)) for t0, w0, l0 in zip(rf.uniform(0, TAU, 5), rf.uniform(.0006, .0017, 5), (0, .05, .3, .45, .55))]) * (d < r * .97); V[:, 0] += s * (.0012 * fbm(V * 70, 1, g) - .007 * fe); N = len(V); q = quads(len(k), n, True); q = q if s < 0 else q[:, ::-1]
        maillage('bout', V, q, e['BUCHE'], dict(rep=V + g, cer=d, bout=np.ones(N), teinte=np.full(N, 1.05), noir=fe * .9), p, (0, 0, lac))
@piece('balai-de-brindilles', 'taverne', 'balai de brindilles liées à la corde, manche de travers')
def _(e):
    R = np.random.default_rng(5); C = courbe([(.0, 0, .22), (.012, .004, .55), (-.006, .002, .95), (.008, 0, 1.32)], 40); t = np.linspace(0, 1, len(C)); o = cordon('manche', C, .0135 * (1 + .10 * np.sin(t * 23) ** 6), e['DOUVE'], 28, lambda v: dict(teinte=np.full(len(v), .85))); points(o, lambda v: v + .0014 * np.stack([fbm(v, [40, 40, 6], i, 3) for i in range(3)], -1)); B_ = mat_points('balai', .9)
    for i in range(330):
        a = R.uniform(0, TAU); r = R.uniform() ** .5; l = R.uniform(.0, .035); q = R.normal(0, .010, 3); P = courbe([(.026 * r * math.cos(a), .022 * r * math.sin(a), .36), (.030 * r * math.cos(a), .024 * r * math.sin(a), .29), (.075 * r * math.cos(a) + q[0], .050 * r * math.sin(a) + q[1], .14), (.125 * r * math.cos(a) + 2 * q[0], .075 * r * math.sin(a) + 2 * q[2], l)], 7); c = lin(('#8d6a3e', '#a5824f', '#6b4c2c', '#94714a')[i % 4]) * R.uniform(.7, 1.2); cordon('brindille', P, np.linspace(.0024, .0009, len(P)), B_, 6, lambda v, c=c: dict(coul=np.clip(c * (1 + .3 * fbm(v, 130, 3))[:, None], 0, 1)))
    for z0 in (.325, .275): cordon('lien', [((.034 + .0006 * math.sin(a * 3)) * math.cos(a), .028 * math.sin(a), z0 + .0034 * a / TAU * 1.0) for a in np.linspace(0, TAU * 5, 170)], .0021, e['CORDE'], 10)
@piece('seau-de-zinc', 'taverne', 'seau de zinc cabossé, un fond de bière')
def _(e):
    m = mat_metal('zinc', lin('#7d8084'), .25, .45); f = lambda v, a: v + np.c_[np.cos(a), np.sin(a), 0 * a] * (.0022 * fbm(v, 9, 3) + .0014 * sum(np.exp(-((v[:, 2] - z) / .003) ** 2) for z in (.045, .125)) - .008 * np.exp(-(((a - 1) / .3) ** 2 + ((v[:, 2] - .10) / .03) ** 2)))[:, None]
    tourne('seau', [(0, .006), (.082, .006), (.085, 0), (.089, .001), (.090, .012), (.118, .166), (.1205, .169), (.1215, .173), (.1195, .177), (.1165, .176), (.1155, .168), (.0875, .014), (0, .012)], 220, m, lisser=14, f=f); cordon('anse', courbe([(-.121, 0, .158), (-.128, .02, .20), (-.085, .075, .262), (0, .10, .285), (.085, .075, .262), (.128, .02, .20), (.121, 0, .158)], 14), .0035, m, 14)
    for s in (-1, 1): bois('oreille', .034, .026, .004, (s * .1195, 0, .158), (0, 80 * s, 0), m, .003, .003, .0015, .0004, 0, 0, 0, .0004); [tourne('rivet', [(0, .0024), (.003, .002), (.0045, 0)], 16, m, pos=(s * .1225, y, .150), rot=(0, 80 * s, 0)) for y in (-.008, .008)]
    N = 120; x, y = np.meshgrid(np.linspace(-1, 1, N), np.linspace(-1, 1, N)); k = np.maximum(1, np.hypot(x, y)); x, y = x / k * .0955, y / k * .0955; P = p3(x, y); b = lisse(fbm(P, 45, 3) + 1.6 * lisse(np.hypot(x, y), .07, .095), .55, .8); maillage('bière', p3(x, y, .058 + .0012 * b * (1 + fbm(P, 200, 4, 2))).reshape(-1, 3), quads(N, N), mat_points('bière du seau', .08), dict(coul=(lin('#5a2c08') * (1 - b)[..., None] + lin('#d8c49a') * b[..., None]).reshape(-1, 3)))
@piece('tisonnier-et-pelle', 'taverne', 'tisonnier et pelle à cendres en fer forgé, contre un mur (dos au mur)')
def _(e):
    F = e['FERR']; n = 22; t = lambda P, k=14: courbe(P, k)
    def torse(P, r, tours): C = t(P); o = cordon('tige', C, r, F, n); points(o, lambda v: v); return o
    torse([(-.10, -.20, .01), (-.09, -.16, .25), (-.075, -.085, .62), (-.06, -.022, .95)], .0075, 5); cordon('crochet', t([(-.093, -.17, .20), (-.088, -.20, .185), (-.095, -.225, .15), (-.105, -.225, .11)]), np.linspace(.006, .003, 43), F, 16); cordon('boucle', t([(-.06, -.022, .95), (-.040, -.020, .99), (-.060, -.018, 1.03), (-.082, -.018, .99), (-.063, -.020, .955)]), .006, F, 18)
    torse([(.10, -.155, .19), (.085, -.10, .5), (.07, -.022, .92)], .0075, 5); cordon('boucle', t([(.07, -.022, .92), (.090, -.020, .96), (.070, -.018, 1.0), (.048, -.018, .96), (.067, -.020, .925)]), .006, F, 18)
    N, M = 70, 90; u, w = np.meshgrid(np.linspace(-1, 1, N), np.linspace(0, 1, M)); l = .062 * (.86 + .14 * lisse(w, .0, .3)); b = np.abs(u) ** 6 * .022 + lisse(w, .88, 1) * .020; X, Y, Z = .112 + u * l, -.205 - b * .9 + w * .045 + .0015 * fbm(p3(u, w), 3, 2), .004 + w * .20 - b * .15; o = maillage('pelle', p3(X, Y, Z).reshape(-1, 3), quads(M, N), F); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .0028; figer(o)
    for z in (.165, .185): tourne('rivet', [(0, .003), (.004, .0025), (.006, 0)], 16, F, pos=(.112, -.180, z), rot=(80, 0, 0))
def figer(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; return o


# ================================================================== aux murs
def papier(e, im, W, H, corne, g, clous):
    m = mat_image('affiche ' + os.path.basename(im), im, .9); K = Noeuds(m.node_tree); b = m.node_tree.nodes['Principled BSDF']; K.L.new(K.relief(K.bruit(K.objet(), 60, 5, .6), .0012), b.inputs['Normal']); o = feuille('affiche', W, H, m, (0, -.006, 0), n=110, f=lambda x, z: .0035 * fbm(p3(x, z), 7, g) + .0012 * fbm(p3(x, z), 26, g + 1) + .002 * np.exp(-(z / .004) ** 2) + .0016 * np.exp(-(x / .003) ** 2) + corne * lisse(x / W + z / H, .62, 1.0) ** 1.6 + .5 * corne * lisse(-x / W - z / H, .75, 1.0) ** 1.5); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .0006; s.offset = 1; figer(o)
    for x, z in clous: clou((x, -.0085, z), (90, 0, 0), e['FER'], .006)
@piece('affiche-mille-chopes', 'taverne', 'affiche « Nuit des Mille Chopes », papier piqué, un coin qui rebique (dos au mur)', res=4096)
def _(e): papier(e, IM + 'affiche.jpg', .40, .57, .055, 1, ((-.18, .265), (-.18, -.262), (.176, -.255)))
def cadre_(e, im, W, H, e_=.034):
    m = mat_image('image ' + os.path.basename(im), im, .5); feuille('image', W + .01, H + .01, m, (0, -.012, 0), n=30, f=lambda x, z: .001 * fbm(p3(x, z), 6, 2))
    for c in (-1, 1):
        for L_, p, r in ((W + 2 * e_, (0, -.017, c * (H + e_) / 2), (0, 0, 0)), (H + 2 * e_, (c * (W + e_) / 2, -.017, 0), (0, 90, 0))):
            sg = c * (1 if L_ == W + 2 * e_ else 1)
            def moul(v, L_=L_, sg=sg, hor=(r[1] == 0)):      # moulure, et coupe d'onglet aux deux bouts
                v = v.copy(); z = v[:, 2] / e_; v[:, 1] -= .0045 * np.exp(-((z * sg - .25) / .13) ** 2) * (v[:, 1] < 0) - .003 * np.exp(-((z * sg + .1) / .08) ** 2) * (v[:, 1] < 0); l = L_ / 2 - (e_ / 2 - v[:, 2] * sg * (1 if hor else 1)); v[:, 0] = np.clip(v[:, 0], -l, l); return v
            bois('baguette', L_, .026, e_, p, r, e['POUTRE'], .004, .0026, .004, 0, 1, 0, 0, .0008, eclats=.7, forme=moul)
@piece('cadre-carte', 'taverne', 'vieille carte de Porkonia sous cadre de bois (dos au mur)', res=4096)
def _(e): cadre_(e, IM + 'carte-g.jpg', .56, .358)
@piece('cadre-brassefort', 'taverne', 'gravure de la forteresse de Brassefort sous cadre de bois (dos au mur)', res=4096)
def _(e): cadre_(e, IM + 'brassefort-g.jpg', .36, .24)
@piece('rideau-dentelle', 'taverne', 'paire de rideaux de dentelle jaunie sur leur tringle de laiton (dos au mur)')
def _(e):
    m = lumineuse('dentelle', IM + 'dentelle.png', 0); L_ = e['LAITON']; cordon('tringle', np.linspace((-.47, -.035, 0), (.47, -.035, 0), 60), .0055, L_, 20)
    for c in (-1, 1): tourne('pommeau', [(0, -.004), (.008, -.002), (.007, .006), (.013, .014), (.014, .022), (.008, .031), (0, .033)], 40, L_, pos=(c * .47, -.035, 0), rot=(0, c * 90, 0), doux=True); cordon('patte', courbe([(c * .43, .0, -.012), (c * .43, -.022, -.012), (c * .43, -.035, -.007)], 8), .004, L_, 14); tourne('platine', [(0, .003), (.012, .0028), (.014, 0)], 32, L_, pos=(c * .43, 0, -.012), rot=(90, 0, 0)); feuille('rideau', .44, .47, m, (c * .222, -.035, -.243), n=120, f=lambda x, z, c=c: .017 * np.sin(x * 72 + c + z * 2) * (1 - z * .9) + .006 * np.sin(x * 29 + c)); [cordon('anneau', [(c * .222 - .20 + i * .05, -.035 + .0095 * math.cos(a), .0095 * math.sin(a)) for a in np.linspace(0, TAU, 25)], .0013, L_, 8, bouts=False) for i in range(9)]
@piece('toile-araignee', 'taverne', "toile d'araignée d'angle, à glisser dans un coin de poutre (accroche en haut à gauche)")
def _(e):
    """De vrais fils, pas une image : ils tiennent au gros plan."""
    R = np.random.default_rng(12); m = mat_simple('fil', lin('#b9ab97'), .6, varie=.3); s = .46; K = 11; A_ = np.linspace(0, math.pi / 2, K) + np.r_[0, R.normal(0, .035, K - 2), 0]; L_ = R.uniform(.68, 1.0, K) * s; f = lambda x, z: p3(x, -.05 * np.cos(x * 5) * np.sin(-z * 5) - .002, z)
    for a, l in zip(A_, L_): t = np.linspace(0, l, 24); cordon('rayon', f(t * math.cos(a), -t * math.sin(a)), .00055, m, 6)
    for k in range(4, 34):
        q = (k / 34) ** 1.15
        for i in range(K - 1):
            if R.uniform() < .12 + .3 * (k > 26): continue
            a, b = (np.array([math.cos(A_[j]), -math.sin(A_[j])]) * L_[j] * q for j in (i, i + 1)); t = np.linspace(0, 1, 9)[:, None]; p = ((1 - t) * a + t * b) * (1 - R.uniform(.05, .12) * np.sin(math.pi * t)); cordon('fil', f(p[:, 0], p[:, 1]), .00042, m, 5)
    for i in range(26): a = R.uniform(.1, 1.4); q = R.uniform(.12, .5) * s; x, z = q * math.cos(a), -q * math.sin(a); p = f(np.array(x), np.array(z)); l = R.uniform(.02, .09); cordon('poussière', courbe([p, p + [R.normal(0, .006), R.normal(0, .006), -l * .5], p + [R.normal(0, .01), R.normal(0, .01), -l]], 8), np.linspace(.0009, .0004, 17), m, 6)
@piece('fut-perpetuel', 'taverne', 'le Fût Perpétuel couché sur ses chantiers : cochon couronné au fer, robinet, étiquette', res=4096, finesse=.7)
def _(e):
    R = e['R']; r, L_ = .395, .74; e['BIEN'] = 1; e['fut']((0, 0, .60), r, L_, 9); fo = next(o for o in bpy.context.scene.objects if o.name.startswith('fond')); m = e['DOUVE'].copy(); m.name = 'douves marquées'; decalque(m, IM + 'marque.png', lin('#0c0603'), 1.0); fo.data.materials[0] = m; uv_image(fo, lambda v: np.c_[v[:, 0] / .42 + .5, (v[:, 1] - .045) / .42 + .5])
    for y in (-.21, .24): bois('chantier', .84, .12, .20, (0, y, .10), (0, 0, R.normal(0, 2)), e['POUTRE'], .008, .007, .02, .008, 6, 0, 0, .01)
    for c in (-1, 1):
        for y in (-.21, .24): bois('cale', .16, .13, .11, (c * .27, y, .245), (0, c * 32, 0), e['POUTRE'], .007, .006, .012, .006, 1)
    f = lambda v, a: v + .0008 * fbm(v, 60, 3)[:, None]; tourne('robinet', [(0, 0), (.026, 0), (.028, .02), (.020, .03), (.018, .10), (.024, .11), (.024, .135), (.014, .145), (0, .147)], 90, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]] + 4, teinte=np.full(len(v), .8)), (.02, -.352, .33), (97, 0, 0), lisser=8, f=f); tourne('clé du robinet', [(0, 0), (.012, 0), (.012, .05), (.026, .06), (.026, .085), (0, .09)], 80, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]] + 7, teinte=np.full(len(v), .7)), (.02, -.452, .33), lisser=8, f=f)
    m = mat_image('carton', IM + 'carton.jpg', .9); feuille('carton', .17, .113, m, (.22, -.400, .44), (0, 6, -8), 40, lambda x, z: .012 * np.sin(x * 14)); cordon('ficelle', courbe([(.05, -.43, .355), (.10, -.425, .43), (.158, -.405, .478)], 12), .0018, e['CORDE'], 10)


# ================================================================== la charpente
@piece('poutre', 'decor', 'vieille poutre de plafond tordue, équarrie à la hache, fendue (4 m)', finesse=.7)
def _(e): bois('poutre', 4.0, .215, .222, (0, 0, -.105), (0, 0, 0), e['POUTRE'], .0080, .0055, .024, .0072, 15, .010, .045, .012, sale=.08, teinte=1.35, graine=77, eclats=.8)
@piece('poteau', 'decor', 'poteau de vieux bois taillé à la hache sur son dé de pierre, collier de fer et crochet (2,50 m)', finesse=.7)
def _(e): poteau(e)
@piece('poteau-mille-chopes', 'decor', 'le même poteau, avec les comptes à la craie de la Nuit des Mille Chopes', res=4096, finesse=.7)
def _(e): poteau(e, True)
def poteau(e, craie=False):
    m = e['POUTRE']; o = bois('poteau', 2.34, .205, .205, (0, 0, 1.33), (0, -90, 0), m, .0070, .0052, .030, .0075, 13, .022, .07, .012, teinte=1.25, graine=78)
    if craie: m2 = m.copy(); m2.name = 'vieille poutre à la craie'; decalque(m2, IM + 'craie.png', None, 1.0); o.data.materials[0] = m2; points(o, lambda v: v); uv_image(o, lambda v: np.where((v[:, 1:2] < 0) & (np.abs(v[:, 0:1]) < .085), np.c_[(v[:, 0] + .075) / .15, (v[:, 2] - 1.0) / .32], -5))
    bloc('dé de pierre', .335, .335, .185, (0, 0, .0925), (0, 0, 2), e['PIERRE'], lin('#8a7a62') * .9, .03, .0052, .011); points(bpy.context.scene.objects['dé de pierre'], lambda v: np.c_[v[:, :2], np.maximum(v[:, 2], 0)])
    F = e['FER']; k = .112
    a = np.linspace(0, TAU, 400, endpoint=False); T_ = np.array([(np.sign(math.cos(x)) * abs(math.cos(x)) ** .28, np.sign(math.sin(x)) * abs(math.sin(x)) ** .28) for x in a]); pr = [(0, -.022), (.0035, -.024), (.0060, -.0215), (.0065, -.012), (.0060, 0), (.0065, .012), (.0060, .0215), (.0035, .024), (0, .022)]; V = np.concatenate([np.c_[T_ * (k + d), np.full(400, 1.62 + z)] for d, z in pr]); V += .0007 * np.stack([fbm(V, 45, i, 3) for i in range(3)], -1); maillage('collier', V, quads(len(pr), 400, True), F); cordon('crochet', courbe([(0, -.10, 1.625), (0, -.150, 1.622), (0, -.178, 1.638), (0, -.180, 1.668), (0, -.168, 1.688)], 14), np.linspace(.0085, .0045, 57), F, 18); [clou((s * .07, -.1185, 1.62), (90, 0, 0), F, .008) for s in (-1, 1)]
@piece('aisselier', 'decor', "l'équerre de vieux bois courbe entre un mur et une poutre", finesse=.7)
def _(e):
    def arc(v): v = v.copy(); v[:, 2] += .075 * (1 - (v[:, 0] / .42) ** 2) - .045; return v
    o = bois('aisselier', .90, .125, .135, (.235, 0, -.275), (0, -49, 0), e['POUTRE'], .0055, .0042, .020, .0065, 6, 0, .04, .008, forme=arc, teinte=1.3, graine=31); points(o, lambda v: np.c_[np.clip(v[:, 0], -.008, .52), v[:, 1], np.clip(v[:, 2], -.60, .008)]); [tourne('cheville', [(0, .010), (.010, .009), (.0125, .004), (.013, -.01)], 26, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]], teinte=np.full(len(v), .7), bout=np.ones(len(v)), cer=np.hypot(v[:, 0], v[:, 1])), (x, -.066, z), (90, 0, 0), lisser=5) for x, z in ((.075, -.46), (.40, -.085))]
@piece('plafond-solives', 'decor', 'plafond bas : solives équarries sous planches enfumées (module de 2 m x 2 m, dessus à z = 0)', finesse=.5)
def _(e):
    R = e['R']; y = -1.0; ws = R.uniform(.16, .27, 9); ws = ws / ws.sum() * 2
    for w in ws: bois('plafond', 2.0, w - R.uniform(.004, .010), .028, (0, y + w / 2, -.016 - R.uniform(0, .004)), (R.normal(0, .5), 0, 0), e['POUTRE'], .010, .0075, .005, 0, 4, .003, 0, .003, sale=.10, teinte=1.75); y += w
    for x in (-.8, -.4, 0, .4, .8): bois('solive', 2.0, .115 + R.uniform(-.012, .015), .13, (x + R.normal(0, .008), 0, -.095), (0, 0, 90), e['POUTRE'], .0085, .0062, .018, .0055, 6, .006, .06, .010, sale=.08, teinte=1.45)
@piece('plancher', 'decor', 'vieux plancher de larges lames clouées, usé au passage (module de 2 m x 2 m) ; retourné, il sert de plafond', finesse=.55)
def _(e):
    R = e['R']; ws = R.uniform(.17, .23, 10); ws = ws / ws.sum() * 2; y = -1.0
    for i, w in enumerate(ws):
        cp = [0, .38, -.45, .12, -.2][i % 5]; bouts = [(-1, cp), (cp, 1)] if i % 5 not in (0,) else [(-1, 1)]
        for a, b in bouts:
            bois('lame', b - a - .003, w - R.uniform(.004, .010), .034, ((a + b) / 2, y + w / 2, -.0165 + R.uniform(-.003, .002)), (R.normal(0, .5), 0, 0), e['SOL'], .0085, .0060, .007, 0, 4, R.uniform(-.002, .003), .008, .0035, .010, teinte=R.uniform(.78, 1.2)); [clou((x + R.normal(0, .004), y + w / 2 + s * w * .28, .0005), mat=e['FER']) for x in ([a + .035, b - .035] + ([(a + b) / 2] if b - a > .9 else [])) for s in (-1, 1)]
        y += w
@piece('estrade', 'decor', 'estrade basse de planches clouées, une rustine de tôle (2,40 m x 1,20 m)', finesse=.55)
def _(e):
    R = e['R']; Z = .185
    for i in range(6):
        w = .2; y = -.6 + (i + .5) * w; bois('estrade', 2.40, w - R.uniform(.006, .012), .042, (R.normal(0, .008), y + .02, Z - .022 + R.uniform(-.003, .003)), (R.normal(0, .8), 0, 0), e['SOL'], .0085, .0062, .010, 0, 5, R.uniform(-.003, .004), .015, .003, .011, teinte=R.uniform(.8, 1.2))
        for x in (-1.1, 0, 1.1): [clou((x + R.normal(0, .008), y + .02 + q, Z + .0005), mat=e['FER']) for q in (-.055, .055)]
    bois('nez', 2.44, .09, .150, (0, -.585, .078), (0, 0, 0), e['SOL'], .0080, .0062, .018, .004, 7, 0, .02, .006, .006, teinte=.85); bois('dos', 2.30, .05, .140, (0, .575, .073), (0, 0, 0), e['SOL'], .0085, .0065, .015, .003, 5, 0, .02, .006, teinte=.8); [bois('bout', 1.12, .08, .150, (s * 1.16, .04, .078), (0, 0, 90), e['SOL'], .0085, .0065, .015, .003, 4, 0, .02, .006, teinte=.8) for s in (-1, 1)]
    o = feuille('tôle', .25, .18, e['FERR'], (.55, -.18, Z + .0045), (-90, 0, 8), 70, lambda x, z: .002 + .0012 * np.sin(x * 40) * np.sin(z * 33) + .001 * fbm(p3(x, z), 30, 3)); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .0014; figer(o)
    for a in (-.11, -.037, .037, .11): [clou((.55 + a, -.18 + c + a * .14, Z + .0065), mat=e['FER'], r=.005) for c in (-.078, .078)]


# ================================================================== les murs et les sols
rien = lambda u, v: 0 * u
@piece('mur-moellons', 'decor', "pan de mur en moellons, l'enduit de chaux qui tombe par plaques (module de 2 m x 2,60 m)")
def _(e): murT('mur', 3, lambda u, v: .10 + .30 * lisse(v, 1.3, 2.3) - .9 * lisse(v, .75, .45), lambda u, v: .30 * lisse(v, 1.9, 2.6), e['PIERRE'])
@piece('mur-alcove', 'decor', 'le même mur de moellons, percé d’une alcôve voûtée à claveaux (module de 2 m x 2,60 m, 0,90 m de profondeur derrière le mur) ; le Fût Perpétuel y loge', sombre=True)
def _(e):
    P = e['PIERRE']; AL, AN = .46, 1.0; pas = .0085; dedans = lambda x, z, m: (np.abs(x) < AL + m) & (z < AN + np.sqrt(np.clip((AL + m) ** 2 - x ** 2, 0, None)))
    murT('mur', 3, lambda u, v: .10 + .30 * lisse(v, 1.3, 2.3) - .9 * lisse(v, .75, .45) - .6 * np.exp(-(u / .75) ** 2) * lisse(v, 2.0, 1.5), lambda u, v: .30 * lisse(v, 1.9, 2.6), P, trou=lambda x, z: dedans(x, z, .06), pas=.0062)
    # le berceau et le fond : le même appareil, enroulé
    la = np.r_[0, AN, AN + math.pi * AL, 2 * AN + math.pi * AL]; u, v = np.meshgrid(np.arange(0, la[3], pas), np.arange(-.01, .90, pas)); dj, num, a, b = moellons(v, u, 31, (.12, .24), (.16, .42)); n = num.max() + 1; R = np.random.default_rng(31); Q_ = p3(u, v, 31); f9, f30 = fbm(Q_, 9, 2), fbm(Q_, 34, 3, 3); tons = np.array([lin(c) for c in ('#8d7e63', '#a08d6c', '#756b5a', '#a38a62', '#6a6257')])
    def peau(dj, num, n, f9, f30, R, k=.6): h = np.maximum(lisse(dj, -.003, .024) ** .75 * R.uniform(.02, .05, n)[num] * k + .006 * f9 * k + .002 * f30, .006 + .004 * f9); c = tons[R.integers(0, 5, n)][num] * R.uniform(.7, 1.15, n)[num][..., None] * (1 + .35 * f9 + .25 * f30)[..., None] * (1 - .7 * lisse(dj, .018, -.004))[..., None]; return h, c
    h, c = peau(dj, num, n, f9, f30, R); an = np.clip((u - AN) / AL, 0, math.pi); g, d = u < AN, u > la[2]; x = np.where(g, -AL, np.where(d, AL, -AL * np.cos(an))) * 1.03; z = np.where(g, u, np.where(d, la[3] - u, AN + AL * np.sin(an))); N = np.stack([np.where(g, 1., np.where(d, -1., np.cos(an))), 0 * an, np.where(g | d, 0., -np.sin(an))], -1); s = np.clip(.30 + .35 * lisse(v, .2, .9) + .2 * f9, 0, .9)[..., None]; c = c * (1 - s) + lin('#0b0705') * s; V = p3(x, v, z) + N * h[..., None]; q = quads(*u.shape); maillage('berceau', V.reshape(-1, 3), q, P, dict(coul=np.clip(c, 0, 1).reshape(-1, 3), rug=np.full(u.size, .85)))
    u, v = np.meshgrid(np.arange(-.56, .56, pas), np.arange(0, 1.56, pas)); dj, num, a, b = moellons(u, v, 32); n = num.max() + 1; Q_ = p3(u, v, 32); h, c = peau(dj, num, n, fbm(Q_, 9, 2), fbm(Q_, 34, 3, 3), R, 1.0); c = c * .55 + lin('#0b0705') * .4; maillage('fond', p3(u, .90 - h, v).reshape(-1, 3), quads(*u.shape), P, dict(coul=np.clip(c, 0, 1).reshape(-1, 3), rug=np.full(u.size, .85)))
    bl = lin('#a3906c'); x, y = np.meshgrid(np.arange(-.5, .5, .008), np.arange(-.06, .92, .008)); dl, nu, _ = dalles(x, y, 5, .36, .04); fb = fbm(p3(x, y, 1), 9, 2); maillage('sol', p3(x, y, .012 * lisse(dl, 0, .02) + .003 * fb - .004).reshape(-1, 3), quads(*x.shape), P, dict(coul=np.clip(lin('#5f5445') * (1 + .4 * fb)[..., None] * (1 - .7 * lisse(dl, .012, 0))[..., None], 0, 1).reshape(-1, 3), rug=np.full(x.size, .8)))
    for i in range(9):
        a = math.pi * (i + .5) / 9; l = R.uniform(.22, .27) if i != 4 else .31; k = (AL - .02 + l / 2) if i != 4 else AL + .14
        def coin_(v, l=l): v = v.copy(); v[:, 2] *= 1 + v[:, 0] / l * .30; return v
        bloc('claveau', l, .30, math.pi * AL / 9 * 1.17, (k * math.cos(a), .055, AN + k * math.sin(a)), (0, -math.degrees(a), 0), P, bl, .018, .0072, .008, .10, forme=coin_)
    for s in (-1, 1):
        z = 0
        for j in range(5): l, hh = (.30, .20)[j % 2], AN / 5; o = bloc('piédroit', l, .30, hh * .985, (s * (AL + l / 2 - .015), .055, z + hh / 2), (R.normal(0, .5), R.normal(0, .5), R.normal(0, 1)), P, bl, .018, .0072, .008, .06); points(o, lambda v: np.c_[v[:, :2], np.maximum(v[:, 2], 0)]); z += hh
@piece('mur-colombage', 'decor', 'pan de mur : vieux colombage tordu, torchis crevé jusqu’au clayonnage, soubassement de pierre (module de 2 m x 2,60 m)', finesse=.5)
def _(e):
    PO = e['POUTRE']; murT('mur', 13, lambda u, v: .52 - 1.55 * np.exp(-(((u - .02) / .27) ** 2 + ((v - 1.72) / .27) ** 2)) - .85 * np.exp(-(((u + .30) / .10) ** 2 + ((v - 1.12) / .13) ** 2)) - 1.6 * lisse(v, .72, .58), lambda u, v: .35 * lisse(v, 1.9, 2.6), e['PIERRE'], lattis=lambda u, v: (np.abs(u - .02) < .46) & (v > .66) & (v < 2.5), pas=.0052)
    k = dict(mat=PO, pas=.0085, tour=.0065)
    for i, x in enumerate((-.5, .54)): bois('colombe', 1.86, .13, .15, (x, -.030, 1.60), (0, -90 + (1.2, -.9)[i], 0), arrondi=.024, herminette=.007, fentes=8, fleche=.018, vrille=.06, onde=.010, sale=.1, graine=41 + i, **k)
    bois('sablière', 2.0, .14, .150, (0, -.036, .64), (0, 0, 0), arrondi=.026, herminette=.007, fentes=8, fleche=.004, vrille=0, onde=.007, sale=.15, graine=44, **k); bois('chapeau', 2.0, .13, .140, (0, -.030, 2.53), (0, 0, 0), arrondi=.022, herminette=.007, fentes=7, fleche=0, vrille=0, onde=.006, sale=.3, graine=45, **k)
    o = bois('écharpe', 1.72, .10, .125, (-.765, -.034, 1.50), (0, -75.5, 0), arrondi=.02, herminette=.006, fentes=3, fleche=.012, vrille=.04, onde=.006, eclats=.3, graine=46, **k); points(o, lambda v: np.c_[np.maximum(v[:, 0], -.998), v[:, 1:]])
    for x, z in ((-.5, .64), (.54, .64), (-.5, 2.53), (.54, 2.53)): [tourne('cheville', [(0, .012), (.010, .011), (.0125, .005), (.013, -.012)], 24, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]], teinte=np.full(len(v), .7), bout=np.ones(len(v)), cer=np.hypot(v[:, 0], v[:, 1])), (x + s * .03, -.104, z + s * .02), (90, 0, 0), lisser=5) for s in (-1, 1)]
def dallage(e, biere):
    pas = .0045; t = np.linspace(-1, 1, int(2 / pas) + 1); x, y = np.meshgrid(t, t); g = 6; F = lambda f, k, o=4: fbmT(x, y, f, k, o); dj, num, dx = dallesT(x, y, g, .46, .045, True, bruit_=lambda f, k: F(f, k, 3)); n = num.max() + 1; R = np.random.default_rng(g); f2, f9, f30, f80 = F(1.6, 1), F(9, 2), F(36, 3, 3), F(90, 4, 2)
    h = R.uniform(-.008, .008, n)[num] + (dx * R.normal(0, .020, (n, 2))[num]).sum(-1) + .006 * f2 + .0035 * f9 + .0014 * f30 + .0005 * f80 - .005 * lisse(F(5.5, 8, 3), .25, .4) * R.integers(0, 2, n)[num] - .006 * lisse(dj, .03, .16); ec = lisse(F(12, 12, 3), .30, .55) * lisse(dj, .05, .004)
    bord = lisse(dj, .001, .020); fe = np.exp(-(dallesT(x, y, 15, .8, .09, True, bruit_=lambda f, k: F(f, k, 3))[0] / .0025) ** 2) * (R.uniform(size=n) < .4)[num]; h = np.maximum(-.016 + .004 * f9 + .003 * f30, h * bord + (1 - bord) * -.022 - .009 * ec) - .006 * fe * bord
    tons = np.array([lin(c) for c in ('#5a4f43', '#6b5d4c', '#4d463f', '#75654f', '#5f5a52', '#504338')]); us = lisse(f2, -.3, .5); col = tons[R.integers(0, 6, n)][num] * R.uniform(.8, 1.25, n)[num][..., None] * (1 + .35 * f9 + .2 * f30 + .15 * f80 + .35 * us + .3 * ec)[..., None]; j = lisse(dj, .014, .002)[..., None]; col = col * (1 - j) + lin('#1b130c') * (1 + .5 * f30)[..., None] * j; col *= (1 - .8 * fe)[..., None]; tch = lisse(F(2.6, 30, 4), .22, .42)[..., None] * .45; col *= 1 - tch; rug = .58 - .20 * us * (1 - j[..., 0]) + .30 * j[..., 0] + .12 * f9 - .1 * tch[..., 0]
    for i in range(16): cx, cy, r = R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(.012, .05); m = lisse(np.hypot(x - cx, y - cy) + .012 * f9, r, r * .8); col *= (1 - .40 * m)[..., None]; rug = rug - .2 * m
    if biere:
        for cx, cy, r, niv, c, k in ((.05, -.05, .50, .0015, '#5a2c08', 50), (-.55, .55, .20, .001, '#5a2c08', 51)):
            d = np.hypot((x - cx) / r, (y - cy) / (r * .62)) + .55 * F(3.2, k) + .12 * f9; m = lisse(d, .82, .74) * lisse(niv - h, -.001, .0015); h = h * (1 - m) + niv * m; col = col * (1 - .62 * m[..., None]) + lin(c) * .30 * m[..., None]; rug = rug * (1 - m) + .035 * m; ha = np.exp(-((d - .80) / .05) ** 2) * .5; col = col * (1 - ha)[..., None]
            mo = lisse(F(30, k + 5, 3) + .75 * np.exp(-((d - .68) / .07) ** 2), .62, .95) * m * lisse(F(4, k + 9, 2), -.1, .3); h = h + .0016 * mo; col = col * (1 - .7 * mo)[..., None] + lin('#cdb98f') * .7 * mo[..., None]; rug = rug + .5 * mo
    v, q, at = ourlet(p3(x, y, h).reshape(-1, 3), quads(*x.shape), len(t), len(t), dict(coul=np.clip(col, 0, 1).reshape(-1, 3), rug=np.clip(rug, .03, 1).ravel()), np.array([0, 0, -.05])); maillage('dallage', v, q, e['PIERRE'], at)
@piece('dalles-taverne', 'decor', 'sol de grandes dalles usées, joints de terre (module de 2 m x 2 m, se raccorde sur les quatre côtés)')
def _(e): dallage(e, False)
@piece('dalles-biere', 'decor', 'les mêmes dalles, avec la bière renversée (se raccorde aux dalles-taverne)')
def _(e): dallage(e, True)


# ================================================================== la cheminée et la fenêtre
def image_feu():
    """Une langue de feu peinte point par point, fond transparent."""
    from PIL import Image
    f = '/tmp/langues.png'
    if os.path.exists(f): return f
    W, H = 512, 768; L_ = []
    for k in range(4):
        y, x = np.mgrid[:H, :W]; u, v = (x + .5) / W * 2 - 1, 1 - (y + .5) / H; P = p3(u * 1.0, v * 2.0, k * 9); d = (fbm(P + [0, 0, 1], 1.5, 3, 3) * .62 + fbm(P, 4.5, 5, 3) * .20) * v ** .8; I = 0
        for c, h, l in ((-.40, .55, .20), (-.12, .92, .30), (.22, .78, .26), (.48, .45, .17), (.02, .60, .40)): t = v / h; I = np.maximum(I, 1 - np.abs(u + d - c * (1 - .3 * v)) / np.maximum(l * np.sqrt(np.clip(t * 5, 0, 1)) * np.clip(1 - t, 0, 1) ** .62, 1e-4))
        I = np.clip(I, 0, 1) * lisse(1 - np.abs(u), 0, .12); q = lisse(I, 0, .9); C = np.stack([np.interp(q, [0, .3, .7, 1], [a, b, c, d_]) for a, b, c, d_ in ((.75, 1, 1, 1), (.10, .33, .60, .82), (.01, .03, .12, .38))], -1); A_ = lisse(I, .0, .42) * (.55 + .45 * lisse(v, 0, .10)); L_.append(np.dstack([np.where(C <= .0031308, C * 12.92, 1.055 * np.maximum(C, 1e-9) ** (1 / 2.4) - .055), A_]))
    Image.fromarray((np.concatenate(L_, 1) * 255 + .5).astype(np.uint8)).save(f); return f
def image_braise():
    from PIL import Image
    f = '/tmp/braise.png'
    if not os.path.exists(f): N = 512; y, x = np.mgrid[:N, :N] / N; P = p3(x, y, 0); a = np.abs(fbm(P, 7, 3, 4)); b = fbm(P, 26, 5, 3); k = lisse(a, .20, .0) * lisse(b, -.6, .4) + .20 * lisse(b, .25, .7); C = np.stack([k * 1.1, .24 * k ** 1.7, .015 * k ** 2], -1) + .004; Image.fromarray((np.clip(C, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f)
    return f
@piece('cheminee', 'decor', 'grande cheminée de taverne : jambages de pierre, manteau tordu, hotte de brique enfumée jusqu’au plafond (2,60 m), le feu dedans', finesse=.5, sombre=True)
def _(e):
    P, PO, R = e['PIERRE'], e['POUTRE'], np.random.default_rng(9); su = lin('#8a7a62'); pas = .0072
    for c in (-1, 1):
        z = 0
        for j, hh in enumerate((.25, .21, .24, .21)): o = bloc('jambage', .30 + R.uniform(-.015, .02), .60, hh * .985, (c * .79, -.31 + R.uniform(-.012, .012), z + hh / 2), (0, 0, R.normal(0, .8)), P, su, .024, .0088, .011, .22 + .08 * j); points(o, lambda v: np.c_[v[:, 0], np.minimum(v[:, 1], 0), np.maximum(v[:, 2], 0)]); z += hh
        o = bloc('sommier', .28, .50, .36, (c * .79, -.255, .905 + .18), (0, 0, 0), P, su * .7, .02, .012, .008, .6); points(o, lambda v: np.c_[v[:, 0], np.minimum(v[:, 1], 0), v[:, 2]])
        bloc('corbeau', .26, .22, .13, (c * .79, -.66, .90), (0, 0, R.normal(0, 2)), P, su, .035, .0075, .010, .35)
    bois('manteau', 1.98, .30, .26, (0, -.66, 1.085), (0, -.6, .4), PO, .0085, .0068, .028, .006, 9, -.018, .04, .012, sale=.25, teinte=.95, graine=501); bois('tablette', 1.96, .31, .036, (0, -.665, 1.236), (0, -.6, .4), PO, .0085, .0068, .008, .003, 5, 0, 0, .004, .005, graine=502)
    bois('arrière-linteau', 1.40, .24, .18, (0, -.40, 1.045), (0, 0, 0), PO, .014, .012, .02, .005, 3, 0, 0, .008, sale=.75)
    for x, l, h in ((-.62, .66, .10), (.03, .61, .108), (.655, .61, .098)): o = bloc('pierre du foyer', l, .30, h, (x, -.72, h / 2), (R.normal(0, .5), R.normal(0, .5), R.normal(0, 1)), P, su * .8, .026, .0078, .009, .30); points(o, lambda v: np.c_[v[:, :2], np.maximum(v[:, 2], 0)])
    # la hotte : des briques sous l'enduit
    W0, D0 = .90, .60; us, vs = np.linspace(0, 1, 400), np.arange(1.25, 2.601, .0068); u, v = np.meshgrid(us, vs); t = (v - 1.25) / 1.35; w, d = W0 - .22 * t, D0 - .14 * t; L_ = 2 * d + 2 * w; s = u * L_
    def pt(s): x = np.where(s < d, -w, np.where(s > d + 2 * w, w, s - d - w)); y = np.where(s < d, -s, np.where(s > d + 2 * w, -(L_ - s), -d)); return np.stack([x, y], -1)
    q = sum(pt(np.clip(s + k, 0, L_)) for k in np.linspace(-.06, .06, 13)) / 13; a = sum(pt(np.clip(s + k + .01, 0, L_)) - pt(np.clip(s + k - .01, 0, L_)) for k in np.linspace(-.06, .06, 13)); n = np.stack([a[..., 1], -a[..., 0]], -1); n = n / (np.linalg.norm(n, axis=-1)[..., None] + 1e-9); n = n * np.sign((n * (q - [0, -.2])).sum(-1))[..., None]; g = 41; C = p3(s, v, 41); dj, num, _, _ = moellons(s, v, g, (.062, .068), (.19, .23), .006); k = num.max() + 1; f2, f9, f30 = fbm(C, 2.2, 1), fbm(C, 9, 2), fbm(C, 34, 3, 3)
    h = np.maximum(lisse(dj, -.003, .010) ** .75 * R.uniform(.010, .028, k)[num] + .0025 * f9 + .001 * f30, .004 + .003 * f9); co = np.array([lin(c) for c in ('#7d452e', '#8a5236', '#6b3a28', '#94603f')])[R.integers(0, 4, k)][num] * R.uniform(.7, 1.2, k)[num][..., None] * (1 + .35 * f9 + .25 * f30)[..., None]; jo = lisse(dj, .010, .002)[..., None]; co = co * (1 - jo) + lin('#7d6f58') * (1 + .4 * f30)[..., None] * jo * .75; fa = lambda a0, z0, ra, rz: np.exp(-(((u - a0) / ra) ** 2 + ((v - z0) / rz) ** 2))
    c = .50 - 1.30 * fa(.37, 1.95, .075, .24) - 1.1 * fa(.70, 1.52, .06, .16) - .9 * fa(.10, 2.2, .06, .2) + .30 * fbm(C, 1.5, 7) + .10 * fbm(C, 7, 8) + .03 * f30; fi = fissures(s, v, 9, .7, .0072) * .8; m = lisse(c, 0, .03); he = .034 + .012 * fbm(C, 1.3, 12, 3) + .004 * fbm(C, 6, 13) + .0014 * f30; h = h + (np.maximum(he, h + .004) - h) * m - .010 * fi * m; en = lin('#b3a283') * (1 + .20 * f2 + .16 * f9 + .10 * f30)[..., None] * (1 - .75 * fi)[..., None] * (1 - .35 * lisse(fbm(C, 3.1, 15), .15, .6))[..., None]; en = np.where((np.exp(-((c - .02) / .035) ** 2) > .35)[..., None], en * 1.18, en); co = co * (1 - m)[..., None] + en * m[..., None]
    s_ = np.clip((.80 * np.exp(-((u - .5) / .19) ** 2) * lisse(v, 2.5, 1.3) + .4 * lisse(v, 1.9, 2.6)) * (1 + .55 * f2 + .25 * f9), 0, .96)[..., None]; co = co * (1 - s_) + lin('#0b0705') * s_; V = p3(q[..., 0], q[..., 1], v) + np.concatenate([n, .12 + 0 * n[..., :1]], -1) * h[..., None]; V[..., 1] = np.minimum(V[..., 1], 0); V[..., 2] = np.minimum(V[..., 2], 2.6); maillage('hotte', V.reshape(-1, 3), quads(*u.shape), P, dict(coul=np.clip(co, 0, 1).reshape(-1, 3), rug=np.clip(.86 - .25 * s_[..., 0], .3, 1).ravel()))
    # le contrecœur et la gorge, noirs de suie
    x, z = np.meshgrid(np.arange(-.67, .67, .010), np.arange(0, 1.5, .010)); dj, num, _, _ = moellons(x, z, 12, (.062, .068), (.19, .23), .006); fb = fbm(p3(x, z, 2), 12, 3); so = .55 + .4 * lisse(z, .2, .9); maillage('contrecœur', p3(x, -.02 - .010 * lisse(dj, 0, .012) - .004 * fb, z).reshape(-1, 3), quads(*x.shape), P, dict(coul=np.clip(lin('#7d452e') * (1 + .4 * fb)[..., None] * (1 - so)[..., None] + lin('#0d0806') * so[..., None], 0, 1).reshape(-1, 3), rug=np.full(x.size, .9)))
    x, y = np.meshgrid(np.arange(-.68, .68, .0085), np.arange(-.60, -.01, .0085)); Q_ = p3(x, y, 1); h = .085 + .05 * np.exp(-((x / .34) ** 2 + ((y + .30) / .16) ** 2)) + .012 * fbm(Q_, 6, 2) + .007 * fbm(Q_, 26, 3); gr = lin('#8c8378') * (1 + .5 * fbm(Q_, 12, 4))[..., None] * (1 - .85 * lisse(fbm(Q_, 9, 6), .1, .5))[..., None]; maillage('cendres', p3(x, y, h).reshape(-1, 3), quads(*x.shape), P, dict(coul=np.clip(gr, 0, 1).reshape(-1, 3), rug=np.full(x.size, .95)))
    BR_ = lumineuse('braise', image_braise(), 3, False)
    def tison(L_, W, H, p, rot, r=.010): o = bloc('tison', L_, W, H, p, rot, BR_, r=r, pas=.006, rude=.005); d = R.uniform(0, 1, 2); return uv_image(o, lambda v: np.c_[v[:, 0] * 3.1 + v[:, 1] * .6, v[:, 2] * 3.1 + v[:, 1] * 2.2] + d)
    for i in range(52): a, r = R.uniform(0, TAU), R.uniform() ** .6; tison(R.uniform(.03, .075), R.uniform(.022, .045), R.uniform(.018, .04), (.31 * r * math.cos(a), -.31 + .15 * r * math.sin(a), .142 + .02 * R.uniform()), tuple(R.uniform(0, 180, 3)))
    B_ = lambda p, L_, r, rot, f=5: bois('bûche', L_, 2 * r, 1.8 * r, p, rot, e['CHARBON'], .008, .0068, r * .8, .004, f, .01, .2, .013); B_((-.02, -.19, .245), .80, .066, (0, 3, 4)); B_((.04, -.36, .235), .72, .060, (0, -4, -7)); B_((0, -.28, .345), .62, .056, (0, 9, 16)); tison(.40, .08, .075, (-.10, -.30, .235), (0, 0, 50), .03); tison(.34, .07, .07, (.15, -.28, .285), (0, 24, -40), .03)
    F_ = mat_metal('fonte des chenets', lin('#35312e'), .08, .55, sale=.7)
    for c in (-1, 1): x = c * .36; cordon('chenet', courbe([(x, -.06, .19), (x, -.45, .19), (x, -.56, .20), (x, -.575, .41)], 14), .0125, F_, 18); tourne('pomme', [(0, -.012), (.018, -.008), (.012, .02), (.032, .045), (.036, .065), (.022, .092), (0, .10)], 56, e['LAITON'], pos=(x, -.575, .415), doux=True); cordon('pied', courbe([(x - .09, -.59, .095), (x - .05, -.585, .15), (x, -.575, .19), (x + .05, -.585, .15), (x + .09, -.59, .095)], 10), .011, F_, 16)
    pl = feuille('plaque', .66, .50, F_, (0, -.055, .47), n=150, f=lambda x, z: .016 + .010 * lisse(np.maximum(np.abs(x) / .33, np.abs(z) / .25), .86, .90)); relief_marque(pl, .40)
    feu = lumineuse('feu', image_feu(), 1.8)      # des nappes de feu croisées et tordues
    for i, (x, y, W, H, la) in enumerate(((-.02, -.20, .62, .74, 4), (.05, -.30, .56, .62, -9), (-.14, -.27, .40, .56, 62), (.16, -.25, .40, .50, -58), (.0, -.38, .50, .40, 6))):
        c_, s2 = math.cos(math.radians(la)), math.sin(math.radians(la)); n = 24; a, b = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(0, 1, n)); y_ = .05 * np.sin(b * 4 + i) * b + .05 * np.sin(a * 5 + i * 2); V = p3(x + (a * W) * c_ - y_ * s2, y + (a * W) * s2 + y_ * c_, .175 + b * H); o = maillage('feu', V.reshape(-1, 3), quads(n, n), feu); k = i % 4; ab = np.c_[(a.ravel() + .5 + k) / 4, b.ravel()]; ii = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', ii); o.data.uv_layers.new(name='image').data.foreach_set('uv', ab[ii].astype(np.float32).ravel())
    for x in (-.55, .55): clou((x, -.815, 1.10), (90, 0, 0), e['FER'], .010)
def relief_marque(o, L_):
    """Le cochon couronné en relief sur la plaque de fonte."""
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(IM + 'marque.png').getchannel('A').resize((300, 300), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)), float) / 255; me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); i, j = ((.5 - v[:, 2] / L_) * 299).astype(int), ((v[:, 0] / L_ + .5) * 299).astype(int); ok = (i >= 0) & (i < 300) & (j >= 0) & (j < 300); v[ok, 1] -= .009 * a[i[ok], j[ok]]; me.vertices.foreach_set('co', v.ravel()); me.update()
@piece('fenetre', 'decor', 'petite fenêtre de taverne : bois taillé à la main, douze carreaux de verre soufflé, deux culs-de-bouteille (1,00 x 1,20 m)', finesse=.7)
def _(e):
    S_ = e['SOL']; W, H = 1.0, 1.2; ve = A.verre('verre-souffle', (.86, .93, .80), .07); k = dict(mat=S_, pas=.0065, tour=.0048)
    for z, h in ((.035, .075), (H - .035, .075)): bois('dormant', W, .125, h, (0, -.006, z), (0, 0, 0), arrondi=.010, herminette=.004, fentes=4, onde=.003, teinte=.75, **k)
    for s in (-1, 1): bois('dormant', H - .13, .120, .070, (s * (W / 2 - .037), -.006, H / 2), (0, 90, 0), arrondi=.010, herminette=.004, fentes=4, onde=.003, teinte=.75, **k)
    bois('meneau', H - .13, .095, .058, (0, -.012, H / 2), (0, 90, 0), arrondi=.010, herminette=.003, fentes=3, onde=.003, teinte=.72, **k); o = bois('appui', W + .10, .19, .045, (0, -.040, -.008), (0, 0, 0), arrondi=.014, herminette=.003, fentes=5, onde=.004, creux=.006, teinte=.85, **k); k = dict(mat=S_, pas=.0065, tour=.0040)
    for s in (-1, 1):
        cx = s * .2475; w, h = .425, H - .155
        for z in (.10, H - .10): bois('battant', w, .046, .050, (cx, -.012, z), (0, 0, 0), arrondi=.006, fentes=0, onde=.0015, teinte=.85, **k)
        for u in (-1, 1): bois('battant', h - .055, .044, .046, (cx + u * (w / 2 - .023), -.012, H / 2), (0, 90, 0), arrondi=.006, fentes=0, onde=.0015, teinte=.85, **k)
        for z in (H / 2 - .16, H / 2 + .16): bois('petit bois', w - .08, .026, .020, (cx, -.012, z), (0, 0, 0), arrondi=.004, fentes=1, onde=.001, teinte=.8, **k)
        bois('petit bois', h - .09, .024, .020, (cx, -.013, H / 2), (0, 90, 0), arrondi=.004, fentes=1, onde=.001, teinte=.8, **k); n = 60
        for i in (-1, 1):
            for j in (-1, 0, 1):
                cul = (s, i, j) in ((-1, -1, -1), (1, 1, 0)); ww, hh = .175, .305; f = lambda x, z, q=(s * 3 + i * 5 + j * 7): (.0036 * fbm(p3(x, z, q), 9, 3) + .0013 * fbm(p3(x, z, q), 34, 4) + (.013 * np.exp(-(np.hypot(x, z) / .016) ** 2) + .0032 * np.cos(np.hypot(x, z) * 260) * np.exp(-np.hypot(x, z) / .05) if cul else 0)); o = feuille('verre', ww, hh, ve, (cx + i * .0935, -.012, H / 2 + j * .318), n=n, f=f); q = o.modifiers.new('e', 'SOLIDIFY'); q.thickness = .0035; figer(o)
        for z in (.23, H - .23): bois('penture', .11, .006, .024, (s * .415, -.038, z), (0, 0, 0), e['FER'], .004, .003, .002, .0006, 0, 0, 0, .0006); [clou((s * .415 + a, -.0415, z), (90, 0, 0), e['FER'], .005) for a in (-.038, 0, .038)]; cordon('gond', [(s * .468, -.044, z - .03), (s * .468, -.044, z + .03)], .008, e['FER'], 20)
    tourne('poignée', [(0, 0), (.012, .001), (.007, .008), (.012, .020), (.0145, .028), (.009, .037), (0, .038)], 44, e['LAITON'], pos=(.075, -.034, H / 2), rot=(90, 0, 0), doux=True); bois('loquet', .13, .010, .020, (.0, -.066, H / 2 + .055), (0, 4, 0), e['FER'], .004, .003, .003, .0008, 0, 0, 0, .0008); clou((-.045, -.072, H / 2 + .058), (90, 0, 0), e['FER'], .007)


# ================================================================== le reste de la salle
def planche_(e, nom, L, W, H, p, rot=(0, 0, 0), m='SOL', **k):
    """Une planche ou un montant ordinaire, avec des réglages d'ensemble."""
    q = dict(pas=e.get('gros', 1) * .0080, tour=e.get('gros', 1) * .0060, arrondi=.010, herminette=0, fentes=4, onde=.004, eclats=.8); q.update(k)
    if rot[1] == -90 and abs(rot[0]) < 45: W, H = H, W      # debout : la largeur donnée va de gauche à droite
    return bois(nom, L, W, H, p, rot, e[m], **q)
@piece('comptoir-de-douves', 'taverne', 'comptoir de taverne monté dans de vieilles douves de tonneau cerclées de fer, plateau épais marqué par les chopes, rondin pour les pieds (2,40 m)', finesse=.55, res=4096)
def _(e):
    R = e['R']; H = .80; e['gros'] = 1.3; m = e['TABLE'].copy(); m.name = 'table du comptoir'; cernes(m, [(R.uniform(-1.1, 1.1), R.uniform(-.27, .16), .044) for _ in range(9)], H - .03); e['COMPT'] = m
    for i, w in enumerate((.36, .31)): planche_(e, 'plateau', 2.42 + R.uniform(-.012, .012), w - .005, .072, (0, -.155 + i * .335, H - .037), (R.normal(0, .3), 0, 0), 'COMPT', pas=.0090, tour=.0068, arrondi=.017, onde=.008, fentes=9, creux=.008, vrille=.008, eclats=1.2, teinte=1.2)
    # la façade : des douves debout, bombées, prises entre deux cercles de fer
    x = -1.13; k = 0
    while x < 1.12:
        w = min(R.uniform(.085, .125), 1.135 - x)
        if w < .05: break
        g = R.uniform(-.004, .005); planche_(e, 'douve', .69, w - R.uniform(.003, .007), .030, (x + w / 2, -.262 + g, .372), (R.normal(0, .6), -90, 0), 'DOUVE', arrondi=.008, fentes=3, onde=.0035, sale=.08, teinte=R.uniform(.95, 1.4), forme=lambda v: v + np.c_[0 * v[:, 0], -.020 * (1 - (v[:, 0] / .345) ** 2), 0 * v[:, 0]]); x += w; k += 1
    for z, d in ((.17, .0), (.58, .0)):
        X = np.linspace(-1.145, 1.145, 460); bo = .0165 + .020 * (1 - ((z - .372) / .345) ** 2); pr = [(-.0225, .000), (-.0215, .0035), (-.017, .0050), (0, .0056), (.017, .0050), (.0215, .0035), (.0225, .000)]; V = np.concatenate([p3(X, -.262 - bo - .003 - y, z + a) for a, y in pr]); V += np.stack([fbm(V, 9, i, 3) for i in range(3)], -1) * [0, .0016, .0030] + np.stack([fbm(V, 60, i + 4, 3) for i in range(3)], -1) * .0005; maillage('cercle', V, quads(len(pr), 460)[:, ::-1], e['FER'])
        [clou((q, -.262 - bo - .0082, z + R.normal(0, .003)), (90, 0, 0), e['FERR'], .0085) for q in np.linspace(-1.10, 1.10, 12)]
    for a in (-1, 1):
        planche_(e, 'montant', .74, .11, .10, (a * 1.150, -.250, .368), (0, -90, 0), 'POUTRE', herminette=.005, fentes=6, onde=.007, arrondi=.014)
        planche_(e, 'montant', .74, .09, .09, (a * 1.150, .245, .368), (0, -90, 0), 'POUTRE', herminette=.005, fentes=5, onde=.007, arrondi=.014)
        for i in range(4): planche_(e, 'joue', .41, .172, .024, (a * 1.150, -.002, .09 + i * .178), (90, 0, 90), 'SOL', arrondi=.006, fentes=2, teinte=R.uniform(.9, 1.15))
    planche_(e, 'plinthe', 2.34, .10, .065, (0, -.262, .033), m='POUTRE', herminette=.005, fentes=8, onde=.006, arrondi=.012); planche_(e, 'sablière', 2.34, .085, .050, (0, -.250, .700), m='POUTRE', herminette=.004, fentes=6, onde=.004)
    # derrière : deux tablettes pour les chopes
    for z in (.10, .42): [planche_(e, 'tablette', 2.22, .205, .026, (0, -.09 + i * .21, z), fentes=5, onde=.004, arrondi=.006, teinte=R.uniform(.9, 1.15)) for i in range(2)]
    planche_(e, 'montant', .62, .30, .034, (0, .06, .395), (90, -90, 90), 'SOL', arrondi=.006, teinte=1)
    planche_(e, 'fond de façade', 2.24, .62, .012, (0, -.222, .37), (90, 0, 0), 'SOL', arrondi=.003, fentes=0, onde=.001, teinte=.8)      # derrière les douves, pour ne pas voir le jour
    # le rondin où l'on pose les pieds, usé au milieu
    rondin(e, (0, -.405, .135), 2.20, .036, 0, 3)
    for q in (-.92, 0, .92): cordon('patte', courbe([(q, -.285, .235), (q, -.330, .205), (q, -.360, .120), (q, -.405, .086), (q, -.452, .115), (q, -.456, .160)], 12), .0085, e['FER'], 16); clou((q, -.303, .236), (90, 0, 0), e['FER'], .012)
@piece('vaisselier', 'taverne', 'vaisselier de taverne tout de travers : buffet à deux portes, trois étages pour les chopes (1,90 x 2,10 m, dos au mur)', finesse=.55, res=4096)
def _(e):
    R = e['R']; W = 1.90; S = 'SOL'; e['gros'] = 1.3
    for a in (-1, 1): planche_(e, 'montant', .66, .085, .045, (a * .875, -.400, .39), (0, -90, 0), 'POUTRE', fentes=3, onde=.004)
    for a in (-1, 1):
        planche_(e, 'jouée', 1.42, .26, .042, (a * (W / 2 - .03), -.145, 1.38), (90, -90, 90), 'POUTRE', fentes=6, onde=.006, herminette=.003, fleche=.006); planche_(e, 'jouée', .74, .40, .045, (a * (W / 2 - .03), -.215, .37), (90, -90, 90), 'POUTRE', fentes=4, onde=.005, herminette=.003)
    x = -W / 2 + .03
    while x < W / 2 - .05: w = min(R.uniform(.15, .23), W / 2 - .03 - x); planche_(e, 'fond', 2.02, w - .005, .018, (x + w / 2, -.016, 1.04), (0, -90, 0), S, pas=.010, arrondi=.005, fentes=3, onde=.003, sale=.10, teinte=R.uniform(.85, 1.15)); x += w
    for i, w in enumerate((.225, .225)): planche_(e, 'dessus', W + .06, w - .004, .046, (0, -.115 - i * .225, .762), (0, .15, 0), 'TABLE', fentes=7, onde=.006, creux=.005, arrondi=.012, eclats=1.1)
    for i, z in enumerate((1.13, 1.50, 1.85)):
        planche_(e, 'étage', W - .10, .235, .034, (0, -.150, z), (0, (.5, -.7, .35)[i], 0), S, fentes=7, onde=.006, fleche=(.010, .014, .006)[i], arrondi=.008, teinte=R.uniform(1.0, 1.25)); planche_(e, 'rebord', W - .09, .016, .034, (0, -.272, z + .020), (0, (.5, -.7, .35)[i], 0), S, fentes=3, onde=.003, fleche=(.010, .014, .006)[i], arrondi=.005, teinte=1.05)
    planche_(e, 'corniche', W + .10, .33, .050, (0, -.165, 2.085), (0, .4, 0), 'POUTRE', fentes=8, onde=.007, herminette=.004, arrondi=.014); planche_(e, 'bandeau', W + .02, .034, .105, (0, -.285, 2.015), (0, .4, 0), 'POUTRE', fentes=6, onde=.005, herminette=.003)
    planche_(e, 'socle', W, .05, .10, (0, -.395, .055), m='POUTRE', fentes=6, onde=.005, herminette=.003); planche_(e, 'traverse', W - .1, .045, .055, (0, -.400, .705), m='POUTRE', fentes=5, onde=.004); planche_(e, 'milieu', .60, .085, .045, (0, -.400, .39), (0, -90, 0), 'POUTRE', fentes=3, onde=.004)
    for a in (-1, 1):
        cx = a * .4425; l = .77
        for i in range(4): planche_(e, 'porte', .56, l / 4 - .005, .024, (cx + (i - 1.5) * l / 4, -.402, .390), (0, -90, a * .4), S, fentes=2, onde=.003, arrondi=.006, teinte=R.uniform(.95, 1.25))
        for z in (.21, .57): planche_(e, 'barre', l - .05, .022, .060, (cx, -.425, z), (0, a * .5, 0), S, fentes=3, onde=.003, arrondi=.007, teinte=1); [clou((cx + q, -.4375, z + R.normal(0, .004)), (90, 0, 0), e['FER'], .006) for q in (-.29, -.10, .10, .29)]
        tourne('bouton', [(0, 0), (.010, .001), (.008, .012), (.017, .022), (.019, .031), (.012, .040), (0, .041)], 40, e['DOUVE'], lambda v, a: dict(rep=v[:, [2, 0, 1]], teinte=np.full(len(v), .7)), (a * .105, -.412, .40), (90, 0, 0), doux=True)
@piece('porte-taverne', 'decor', 'lourde porte de taverne : planches cloutées, pentures de fer forgé, judas grillé, anneau, seuil de pierre creusé (1,20 x 2,20 m, dos au mur)', finesse=.6, res=4096)
def _(e):
    R = e['R']; F = e['FER']; H = 2.02; w = .94; y0 = -.055; e['gros'] = 1.25
    maillage('noir derrière', p3(np.array([-.46, .46, .46, -.46]), y0 + .040, np.array([.10, .10, 2.09, 2.09])), np.array([[0, 1, 2, 3]]), e['NOIR'])
    for a in (-1, 1): planche_(e, 'huisserie', 2.10, .15, .125, (a * .54, -.062, 1.09), (0, -90, 0), 'POUTRE', herminette=.007, fentes=9, onde=.009, arrondi=.016, fleche=a * .006)
    o = planche_(e, 'linteau', 1.36, .17, .165, (0, -.075, 2.175), (0, .8, 0), 'POUTRE', herminette=.008, fentes=8, onde=.010, arrondi=.018, fleche=-.012)
    bloc('pierre de seuil', 1.16, .34, .095, (0, -.11, .045), (0, 0, 0), e['PIERRE'], lin('#857560'), .022, .0062, .008, forme=lambda v: v - [0, 0, 1] * (.020 * lisse(v[:, 2], 0, .04) * np.exp(-(v[:, 0] / .30) ** 2))[:, None])
    x = -w / 2; L = []; ws = R.uniform(.9, 1.15, 5); ws = ws / ws.sum() * w
    for i, l in enumerate(ws):
        cx = x + l / 2; L.append(cx); q = dict(fentes=6, onde=.004, arrondi=.008, herminette=.002, teinte=R.uniform(.9, 1.2), sale=.08)
        if i == 2: planche_(e, 'vantail', 1.38, l - .005, .050, (cx, y0, .095 + .69), (0, -90, 0), 'SOL', **q); planche_(e, 'vantail', .30, l - .005, .050, (cx, y0, 1.95), (0, -90, 0), 'SOL', **q)
        else: planche_(e, 'vantail', H - .02, l - .005, .050, (cx, y0, .095 + H / 2 - .01), (0, -90, 0), 'SOL', **q)
        x += l
    c = L[2]; l = ws[2]        # le judas
    for z in (1.482, 1.795): planche_(e, 'cadre', l + .085, .030, .040, (c, y0 - .036, z), (0, 0, 0), 'POUTRE', fentes=2, onde=.002, arrondi=.006)
    for a in (-1, 1): planche_(e, 'cadre', .29, .030, .036, (c + a * (l / 2 + .022), y0 - .036, 1.638), (0, -90, 0), 'POUTRE', fentes=1, onde=.002, arrondi=.006)
    for a in (-.055, 0, .055): cordon('barreau', courbe([(c + a, y0 - .012, 1.45), (c + a + R.normal(0, .003), y0 - .014, 1.62), (c + a, y0 - .012, 1.82)], 14), .0068, F, 14)
    maillage('noir du judas', p3(np.array([c - .12, c + .12, c + .12, c - .12]), y0 + .030, np.array([1.44, 1.44, 1.84, 1.84])), np.array([[0, 1, 2, 3]]), e['NOIR'])
    # les pentures : une lame de fer martelée qui s'affine et finit en feuille
    for z, g in ((.40, 1), (1.34, 2)):
        N, M = 200, 17; u, t = np.meshgrid(np.linspace(0, 1, N), np.linspace(-1, 1, M), indexing='ij'); la = .034 * (1 - .45 * u) * (1 - lisse(u, .86, .88)) + lisse(u, .85, .87) * .036 * np.sqrt(np.clip(1 - ((u - .93) / .07) ** 2, 0, 1)) + .0015; X = -w / 2 - .015 + u * .80; Z = z + t * la + .004 * fbm(p3(u, 0, g), 3, g); Y = y0 - .0285 - .0060 * (1 - np.abs(t) ** 6) - .0012 * fbm(p3(X, Z, g), 40, g); maillage('penture', p3(X, Y, Z).reshape(-1, 3), quads(N, M)[:, ::-1], F); [clou((-w / 2 + q, y0 - .0345, z + .004 * float(fbm(np.array([[(q + .015) / .8, 0, g]]), 3, g)[0])), (90, 0, 0), F, .0105) for q in (.05, .20, .35, .50, .62, .728)]
        cordon('gond', [(-w / 2 - .028, y0 - .036, z - .055), (-w / 2 - .028, y0 - .036, z + .055)], .0145, F, 24)
    for cx in L:
        for z in (.20, .62, .92, 1.16, 1.86, 1.99):
            if cx == c and z in (1.86,): continue
            clou((cx + R.normal(0, .004), y0 - .0255, z + R.normal(0, .005)), (90, 0, 0), F, .0095)
    # l'anneau et la serrure
    tourne('rosace', [(0, .012), (.012, .012), (.018, .008), (.040, .006), (.046, .002), (.047, 0)], 70, F, pos=(.355, y0 - .026, 1.02), rot=(90, 0, 0), lisser=6, f=lambda v, a: v * np.c_[1 + .06 * np.cos(a * 8), 1 + .06 * np.cos(a * 8), np.ones(len(a))]); cordon('anneau', [(.355 + .058 * math.sin(a), y0 - .046 - .010 * (1 - math.cos(a)) / 2, 1.018 - .058 + .058 * math.cos(a)) for a in np.linspace(0, TAU, 49)], .0072, F, 18, bouts=False); cordon('tenon', [(.355, y0 - .030, 1.020), (.355, y0 - .054, 1.020)], .010, F, 18)
    planche_(e, 'serrure', .085, .012, .135, (.372, y0 - .030, .835), m='FER', pas=.004, tour=.003, arrondi=.004, fentes=0, onde=.001, eclats=0); tourne('trou', [(0, 0), (.009, 0)], 30, e['NOIR'], pos=(.372, y0 - .0380, .850), rot=(90, 0, 0)); feuille('trou', .008, .034, e['NOIR'], (.372, y0 - .0380, .829), n=3); [clou((.372 + a, y0 - .0365, .835 + b), (90, 0, 0), F, .006) for a in (-.032, .032) for b in (-.056, .056)]
@piece('lustre-roue', 'taverne', 'lustre fait d’une roue de charrette, huit bougies qui coulent, trois chaînes (1,10 m de large, accroche en haut)', res=4096, sombre=True)
def _(e):
    R = e['R']; Z = -.62; r0, r1 = .455, .525; n = 560; F = e['FER']
    pr = [(r0 + .005, -.034), (r1 - .006, -.036), (r1, -.030), (r1, .030), (r1 - .006, .036), (r0 + .006, .034), (r0, .028), (r0, -.028), (r0 + .005, -.034)]
    def jante(v, a): rr = np.hypot(v[:, 0], v[:, 1]); j = np.abs((a * 6 / TAU) % 1 - .5); d = .0035 * fbm(v, 5, 2) + .0012 * fbm(np.c_[a * 2, rr * 60, v[:, 2] * 60], 1, 4) - .006 * np.exp(-((.5 - j) * TAU / 6 * .49 / .0022) ** 2); s = np.sign(rr - .49)[:, None]; return v + np.c_[np.cos(a), np.sin(a), 0 * a] * d[:, None] * s + np.c_[0 * a, 0 * a, np.sign(v[:, 2]) * d]
    tourne('jante', pr, n, e['POUTRE'], lambda v, a: dict(rep=np.c_[a * .49, np.hypot(v[:, 0], v[:, 1]), v[:, 2]], teinte=.75 + .35 * ((np.floor(a * 6 / TAU) * .37) % 1), alea=(np.floor(a * 6 / TAU) * .37) % 1), (0, 0, Z), lisser=5, f=jante)
    tourne('bandage', [(r1 - .001, -.031), (r1 + .006, -.031), (r1 + .0075, -.028), (r1 + .0075, .028), (r1 + .006, .031), (r1 - .001, .031)], 420, F, pos=(0, 0, Z), lisser=5, f=lambda v, a: v * (1 + .0035 * fbm(v, 14, 5, 3))[:, None] * [1, 1, 1])
    tourne('moyeu', [(0, -.105), (.040, -.105), (.052, -.098), (.056, -.060), (.082, -.045), (.088, -.020), (.088, .020), (.082, .045), (.056, .060), (.052, .098), (.040, .105), (0, .105)], 110, e['POUTRE'], lambda v, a: dict(rep=np.c_[v[:, 2], v[:, 0], v[:, 1]] + 3, teinte=np.full(len(v), .85), cer=np.hypot(v[:, 0], v[:, 1]), bout=(np.abs(v[:, 2]) > .1).astype(float)), (0, 0, Z), lisser=6, f=lambda v, a: v + .0022 * np.stack([fbm(v, 22, i, 3) for i in range(3)], -1))
    for z in (-.066, .066): tourne('frette', [(.054, -.008), (.0600, -.008), (.0610, 0), (.0600, .008), (.054, .008)], 90, F, pos=(0, 0, Z + z), lisser=3)
    for i in range(8):
        a = (i + .5) / 8 * 360; q = math.radians(a); L = r0 - .076; planche_(e, 'rais', L + .02, .046, .040, ((.080 + L / 2) * math.cos(q), (.080 + L / 2) * math.sin(q), Z), (0, 0, a), 'POUTRE', pas=.0060, tour=.0045, arrondi=.013, fentes=2, onde=.004, teinte=R.uniform(.7, 1.05), forme=lambda v: v * np.c_[np.ones(len(v)), 1 - .28 * np.sin(v[:, 0] / L * math.pi + math.pi / 2) ** 2, 1 - .2 * np.sin(v[:, 0] / L * math.pi + math.pi / 2) ** 2])
        a = i / 8 * TAU + R.normal(0, .03); p = (.49 * math.cos(a), .49 * math.sin(a), Z + .034); tourne('coupelle', [(0, .003), (.030, .003), (.040, .009), (.0415, .009), (.033, .000), (0, 0)], 70, F, pos=p, lisser=5, f=lambda v, w: v + .0008 * fbm(v + i, 50, i, 3)[:, None]); bougie(e, (p[0], p[1], p[2] + .003), (.085, .12, .065, .105, .13, .075, .11, .09)[i], (.0175, .0165, .019)[i % 3], 20 + i)
        for k in range(3):       # la cire a coulé le long de la jante
            if R.uniform() < .55: w = a + R.uniform(-.07, .07); d = r1 + .0085; l = R.uniform(.03, .10); cordon('coulure de cire', courbe([((d - .03) * math.cos(w), (d - .03) * math.sin(w), Z + .0375), ((d - .004) * math.cos(w), (d - .004) * math.sin(w), Z + .0365), (d * math.cos(w), d * math.sin(w), Z + .022), (d * math.cos(w), d * math.sin(w), Z + .03 - l)], 10), np.r_[np.full(20, .0040), np.linspace(.0034, .0056, 11)], e['CIRE'], 14)
    for i in range(3):       # les chaînes
        a = (i + .25) / 3 * TAU; A_ = np.array([.49 * math.cos(a), .49 * math.sin(a), Z + .050]); B_ = np.array([.018 * math.cos(a), .018 * math.sin(a), -.060]); D = B_ - A_; l = np.linalg.norm(D); D /= l; h = np.cross(D, [0, 0, 1.]); h /= np.linalg.norm(h); k = np.cross(h, D); nb = int(l / .038)
        t = np.linspace(0, TAU, 25)
        for j in range(nb + 1): c = A_ + D * l * j / nb; z_ = h if j % 2 else k; cordon('maillon', c + np.outer(np.sin(t) * .0265, D) + np.outer(np.cos(t) * .0125, z_), .0036, F, 10, bouts=False)
        cordon('piton', courbe([tuple(A_ + [0, 0, -.02]), tuple(A_ + [0, 0, .004]), tuple(A_ + [.010 * math.cos(a), .010 * math.sin(a), .014]), tuple(A_ + [0, 0, .026]), tuple(A_ + [-.010 * math.cos(a), -.010 * math.sin(a), .014]), tuple(A_ + [0, 0, .004])], 8), .0042, F, 12)
    cordon('anneau', [(.030 * math.cos(a), 0, -.034 + .030 * math.sin(a)) for a in np.linspace(0, TAU, 41)], .0058, F, 16, bouts=False)
@piece('tabouret-rondin', 'taverne', 'tabouret taillé dans une tranche de rondin, écorce comprise, trois pieds de branche', finesse=.7)
def _(e):
    H = .40; r = .168; n = 300; g = 5; R = e['R']
    def tronc(v, a): P = np.c_[np.cos(a) * 3, np.sin(a) * 3, v[:, 2] * 14] + g; k = np.hypot(v[:, 0], v[:, 1]) / r; b = lisse(k, .90, .99); cv = np.abs(fbm(P, 1.6, 3, 3)); d = .010 * np.cos(2 * a + 1) + .006 * np.cos(3 * a) + b * .007 * lisse(cv, .02, .25); v = v * np.c_[1 + d / r, 1 + d / r, np.ones(len(a))]; v[:, 2] += (v[:, 2] > .06) * (.0016 * fbm(v, 30, 2) - .010 * np.exp(-(k / .6) ** 2)); fe = np.exp(-(((a - 2.2 + .15 * np.sin(k * 9) + math.pi) % TAU - math.pi) * k * r / .0024) ** 2) * lisse(k, .15, .5) * lisse(v[:, 2], .0, .05); v[:, 2] -= .016 * fe; return v
    at = lambda v, a: dict(rep=v + 9, cer=np.hypot(v[:, 0], v[:, 1]), bout=np.ones(len(v)), teinte=np.full(len(v), .95), noir=np.exp(-(((a - 2.2 + .15 * np.sin(np.hypot(v[:, 0], v[:, 1]) / r * 9) + math.pi) % TAU - math.pi) * np.hypot(v[:, 0], v[:, 1]) / .0024) ** 2) * lisse(np.hypot(v[:, 0], v[:, 1]), .03, .08) * .9)
    tourne('assise de bûche', [(0, 0), (r * .93, 0), (r * .955, .004), (r * .955, .064), (r * .935, .0705), (0, .0715)], n, e['BUCHE'], at, (0, 0, H - .072), lisser=16, f=tronc)
    t = np.linspace(.002, .066, 26); A_, T_ = np.meshgrid(np.arange(n) / n * TAU, t); v = p3(np.cos(A_) * r, np.sin(A_) * r, T_).reshape(-1, 3); a = A_.ravel(); P = np.c_[np.cos(a) * 3, np.sin(a) * 3, v[:, 2] * 14] + g; cv = np.abs(fbm(P, 1.6, 3, 3)); d = .010 * np.cos(2 * a + 1) + .006 * np.cos(3 * a) + .009 * lisse(cv, .02, .25) - .010 * (np.abs(v[:, 2] / .034 - 1) ** 6) + .0015 * fbm(P, 9, 4, 3); v[:, :2] *= (1 + d / r)[:, None]; c = lin('#3d2f22') * (.35 + 1.0 * lisse(cv, .02, .3) + .3 * fbm(P, 9, 6, 3))[:, None]; li = (lisse(fbm(P, 1.1, 8, 3), .25, .5) * .5)[:, None]; c = c * (1 - li) + lin('#7d8168') * li; maillage('écorce', v + [0, 0, H - .072], quads(26, n, True), mat_points('écorce vive', .92), dict(coul=np.clip(c, 0, 1)))
    for i in range(3):
        a = i / 3 * TAU + .5; q = R.normal(0, .010, 3); C = courbe([(.185 * math.cos(a), .185 * math.sin(a), 0), (.150 * math.cos(a) + q[0], .150 * math.sin(a) + q[1], .13), (.112 * math.cos(a) - q[1], .112 * math.sin(a) + q[2], .25), (.085 * math.cos(a), .085 * math.sin(a), H - .055)], 26); u = np.linspace(0, 1, len(C)); o = cordon('pied', C, (.0185 + .006 * u) * (1 + .13 * np.exp(-((u - .3 - .15 * i) / .035) ** 2)), e['DOUVE'], 34, lambda v: dict(teinte=np.full(len(v), .72))); points(o, lambda v: v + .0022 * np.stack([fbm(v, [34, 34, 9], i * 3 + j, 3) for j in range(3)], -1))


# ================================================================== la fabrication
def ecorcher_prudent():
    """Au fond d'un foyer ou d'une alcôve, la lumière arrive à peine : le tri des faces cachées y mangeait des bûches entières."""
    import inspect
    if getattr(Q, 'prudent', 0): return
    Q.prudent = 1; exec(inspect.getsource(Q.ecorcher).replace('> .02', '> .0012').replace('samples = 6', 'samples = 40'), vars(Q))
def fabriquer(dos, nom):
    f, cat, quoi, reg = LISTE[nom]; t = time.time(); print('==', nom, flush=True); reg = dict(reg); e = atelier_neuf(sorted(LISTE).index(nom) + 3, reg.pop('finesse', 1.0)); f(e); ranger_dans_atelier(np.random.default_rng(5))
    if reg.pop('sombre', False): ecorcher_prudent() # vaut pour tout le processus : cuire.sh en lance un par pièce
    res = reg.pop('res', None)
    import envers, decoller
    envers.redresser(); print('   décollés :', decoller.pieces([o for o in A.PIECES if o.type == 'MESH']), flush=True)
    if os.environ.get('APERCU'): bpy.ops.wm.save_as_mainfile(filepath=f'{dos}/{nom}.blend'); return
    Q.ranger(dos, nom, cat, quoi, 2048 if BR else res, ech=1 if BR else 4, **reg); print('   total', nom, round(time.time() - t), 's', flush=True)
if __name__ == '__main__':
    noms = sys.argv[2:] or list(LISTE)
    for n in noms:
        try: fabriquer(sys.argv[1], n)
        except Exception as x: import traceback; traceback.print_exc(); print('RATÉ', n, repr(x), flush=True)
