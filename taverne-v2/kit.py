"""Atelier de la vieille taverne : bruits, maillages denses et matières calculées.

Le relief est dans la géométrie (fentes, coups d'herminette, pierres, éclats), pas seulement peint :
c'est lui qui accroche la lumière rasante du feu. Mètres, z en haut."""
import math
import bpy
import numpy as np
from scipy.spatial import cKDTree

TAU = 2 * math.pi


def lin(h, k=1.0):
    """'#rrggbb' en couleur linéaire."""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * k


def lisse(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ bruits
def _hach(i, j, k, g):
    h = (i.astype(np.uint32) * np.uint32(374761393) + j.astype(np.uint32) * np.uint32(668265263)
         + k.astype(np.uint32) * np.uint32(2246822519) + np.uint32((g * 3266489917) & 0xffffffff))
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h = (h ^ (h >> np.uint32(16))) * np.uint32(2654435761)
    return ((h ^ (h >> np.uint32(15))) & np.uint32(0xffffff)).astype(np.float32) / 0xffffff


def bruit(p, f=1.0, g=0):
    """Bruit de valeur dans [-1, 1]. p : (..., 3) ; f : fréquence, ou une par axe."""
    p = np.asarray(p, float) * f
    i = np.floor(p).astype(np.int64)
    t = p - i
    t = (t * t * t * (t * (t * 6 - 15) + 10)).astype(np.float32)
    x, y, z = i[..., 0], i[..., 1], i[..., 2]
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = ((t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1])
                     * (t[..., 2] if c else 1 - t[..., 2]))
                r = r + w * _hach(x + a, y + b, z + c, g)
    return r * 2 - 1


def fbm(p, f=1.0, g=0, o=4, gain=.5):
    s, a, n = 0, 1.0, 0
    for k in range(o):
        s = s + a * bruit(p, np.asarray(f) * 2.03 ** k, g + 17 * k)
        n += a
        a *= gain
    return s / n * 1.5


def p3(x, y, z=0.0):
    return np.stack(np.broadcast_arrays(np.asarray(x, float), y, z), -1)


# ------------------------------------------------------------------ maillages
def maillage(nom, v, q, mat=None, attrs=None, pos=(0, 0, 0), rot=(0, 0, 0), plat=False, col=None):
    """v (n,3), q (m,4) ou (m,3). attrs : {nom: tableau (n,) ou (n,3)}."""
    v = np.asarray(v, np.float32)
    q = np.asarray(q, np.int32)
    k = q.shape[1]
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(v))
    me.vertices.foreach_set('co', v.ravel())
    me.loops.add(q.size)
    me.loops.foreach_set('vertex_index', q.ravel())
    me.polygons.add(len(q))
    me.polygons.foreach_set('loop_start', np.arange(0, q.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    if not plat:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    for n, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        x = me.attributes.new(n, 'FLOAT_VECTOR' if a.ndim == 2 else 'FLOAT', 'POINT')
        x.data.foreach_set('vector' if a.ndim == 2 else 'value', a.ravel())
    if mat:
        me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = pos
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def quads(h, w, tour=False):
    """Les faces d'une grille de h lignes et w colonnes ; tour : les colonnes se referment."""
    i = np.arange(h * w).reshape(h, w)
    if tour:
        i = np.concatenate([i, i[:, :1]], 1)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)


def normales(v, q):
    n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3 if q.shape[1] == 4 else 1]] - v[q[:, 1]])
    o = np.zeros_like(v)
    for i in range(q.shape[1]):
        for a in range(3):
            o[:, a] += np.bincount(q[:, i], n[:, a], len(v))
    return o / (np.linalg.norm(o, axis=1)[:, None] + 1e-12)


def prisme(L, W, H, r, pas=.01, tour=.008):
    """Barre d'axe x à section rectangulaire arrondie, bouts fermés. Rend points, faces, x, s (tour), normales, bout, coin."""
    r = min(r, W / 2 - 1e-4, H / 2 - 1e-4)
    P, Q, C = [], [], []
    for cx, cy, a0, dx, dy, l in ((W / 2 - r, H / 2 - r, 0, -1, 0, W - 2 * r), (-W / 2 + r, H / 2 - r, 90, 0, -1, H - 2 * r),
                                  (-W / 2 + r, -H / 2 + r, 180, 1, 0, W - 2 * r), (W / 2 - r, -H / 2 + r, 270, 0, 1, H - 2 * r)):
        na = max(2, int(r * math.pi / 2 / tour) + 1)
        for a in np.linspace(a0, a0 + 90, na + 1):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            P.append((cx + r * c, cy + r * s)); Q.append((c, s)); C.append(1)
        nl = max(1, int(l / tour))
        for t in range(1, nl):
            c, s = math.cos(math.radians(a0 + 90)), math.sin(math.radians(a0 + 90))
            P.append((cx + r * c + dx * l * t / nl, cy + r * s + dy * l * t / nl)); Q.append((c, s)); C.append(0)
    P, Q, C = np.array(P), np.array(Q), np.array(C, float)
    d = np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1)
    s = np.r_[0, np.cumsum(d)[:-1]]
    n = max(2, int(L / pas))
    e = min(r, L / 4) * .6
    nb = max(3, int(min(W, H) / 2 / (tour * 1.6)))
    ks = np.linspace(1, 0, nb + 1)[1:]
    cadre = lambda k: 1 - (1 - k)
    lignes = [(-L / 2, cadre(k) * .985, 1) for k in ks[::-1]] + [(-L / 2, .985, .6), (-L / 2 + e * .4, .996, 0)]
    lignes += [(x, 1, 0) for x in np.linspace(-L / 2 + e, L / 2 - e, n)]
    lignes += [(L / 2 - e * .4, .996, 0), (L / 2, .985, .6)] + [(L / 2, cadre(k) * .985, 1) for k in ks]
    X, K, B = (np.array(c, float) for c in zip(*lignes))
    m = len(P)
    v = np.stack([np.repeat(X, m), np.outer(K, P[:, 0]).ravel(), np.outer(K, P[:, 1]).ravel()], -1)
    nr = np.stack([np.repeat(np.sign(X) * (B > .8), m), np.outer(B < .8, Q[:, 0]).ravel(), np.outer(B < .8, Q[:, 1]).ravel()], -1)
    q = quads(len(X), m, True)[:, ::-1]
    return v, q, v[:, 0].copy(), np.tile(s, len(X)), nr, np.repeat(B, m), np.tile(C, len(X)), s[-1] + d[-1]


_n = [0]


def bois(nom, L, W, H, pos, rot=(0, 0, 0), mat=None, pas=.012, tour=.009, arrondi=.012, herminette=0.0, fentes=0, fleche=0.0,
         vrille=0.0, onde=.005, creux=0.0, sale=0.0, teinte=1.0, eclats=.5, graine=None, forme=None, col=None):
    """Une pièce de bois. herminette : profondeur des coups (m) ; creux : usure en cuvette du dessus ; fentes : leur nombre."""
    _n[0] += 1
    g = graine if graine is not None else _n[0]
    R = np.random.default_rng(g)
    v, q, x, s, n, bout, coin, per = prisme(L, W, H, arrondi, pas, tour)
    rep = v.copy()
    dec = R.uniform(-50, 50, 3)
    y, z = v[:, 1], v[:, 2]
    flanc = bout < .5
    d = onde * fbm(p3(x, y * 3, z * 3) + dec, 1.7, g) + onde * .5 * fbm(p3(x, y * 4, z * 4) + dec, 7, g + 3, 3)
    noir = np.zeros(len(v))
    if herminette:
        k = max(4, int(L * per / (.13 * .06)))
        S = np.c_[R.uniform(-L / 2, L / 2, k) / .13, R.uniform(0, per, k) / .06]
        S = np.r_[S, S + [0, per / .06], S - [0, per / .06]]
        dd, i = cKDTree(S).query(np.c_[x / .13, s / .06])
        d += herminette * (np.minimum(dd ** 2, 1.2) - .5) * R.uniform(.4, 1.5, len(S))[i]
    for _ in range(fentes):
        x0, l, s0 = R.uniform(-L / 2, L / 2), R.uniform(.12, .5) * min(L, 3), R.uniform(0, per)
        w, pr = R.uniform(.0028, .0060), R.uniform(.008, .026)
        c = s0 + .012 * bruit(p3(x, g, s0), 5, g) + .004 * bruit(p3(x, g, s0), 24, g) + R.uniform(-.03, .03) * (x - x0)
        ds = np.abs((s - c + per / 2) % per - per / 2)
        f = np.sqrt(np.clip(1 - ((x - x0) / l) ** 2, 0, 1)) * np.exp(-(ds / w) ** 2) * flanc
        d -= f * min(pr, min(W, H) * .3)
        noir = np.maximum(noir, f)
    # arêtes cognées : l'arrondi mange plus ou moins loin
    e = coin * np.clip(fbm(p3(x, y * 2, z * 2) + dec, 3.2, g + 9) - .05, 0, 1) * eclats
    d -= e * min(.022, min(W, H) * .16)
    v = v + n * np.where(flanc, d, .003 * fbm(p3(x, y, z) + dec, 40, g + 5))[:, None]
    if creux:
        v[:, 2] -= creux * lisse(z, 0, H / 2) * np.clip(.35 + fbm(p3(x, y, 0) + dec, 1.5, g + 8, 2), 0, 1.2) * (1 - .6 * (2 * y / W) ** 2)
    if forme is not None:
        v = forme(v)
    a = vrille * v[:, 0] / L
    v[:, 1], v[:, 2] = v[:, 1] * np.cos(a) - v[:, 2] * np.sin(a), v[:, 1] * np.sin(a) + v[:, 2] * np.cos(a)
    if fleche:
        v[:, 2] -= fleche * (1 - (2 * v[:, 0] / L) ** 2)
        v[:, 1] += fleche * .6 * bruit(p3(v[:, 0], g, 0), .7, g)
    return maillage(nom, v, q, mat, dict(rep=rep + dec, alea=np.full(len(v), R.uniform(0, 1)), noir=np.clip(noir, 0, 1),
                    usure=np.clip(e * 2.0 + coin * .25, 0, 1), sale=np.full(len(v), sale), cer=np.hypot(rep[:, 1] - W * R.uniform(-.2, .2), rep[:, 2] - H * R.uniform(-.2, .2)), teinte=np.full(len(v), teinte * R.uniform(.85, 1.15)),
                    bout=bout), pos, rot, col=col)


def bloc(nom, L, W, H, pos, rot=(0, 0, 0), mat=None, couleur=None, r=.022, pas=.009, rude=.010, suie=0.0, rug=.85, graine=None, forme=None):
    """Une pierre taillée à la main : bosses, éclats aux arêtes, coups de ciseau."""
    _n[0] += 1
    g = graine if graine is not None else _n[0]
    R = np.random.default_rng(g)
    v, q, x, s, n, bout, coin, per = prisme(L, W, H, r, pas, pas)
    dec = R.uniform(-50, 50, 3)
    p = v + dec
    N = normales(v, q)
    ecl = np.clip(fbm(p, 9, g + 2) - .15, 0, 1) * np.maximum(coin, (np.abs(x) > L / 2 - .03))
    d = rude * fbm(p, 5, g) + rude * .45 * fbm(p, 22, g + 1, 3) - .022 * ecl - .012 * lisse(fbm(p, 14, g + 6), .55, .8)
    v = v + N * d[:, None]
    if forme is not None:
        v = forme(v)
    c = (couleur if couleur is not None else lin('#8d8068')) * R.uniform(.78, 1.15)
    c = c * (1 + .28 * fbm(p, 7, g + 4))[:, None] * (1 + .9 * ecl)[:, None]
    f = np.clip(suie * (.75 + .6 * fbm(p, 4, g + 5)), 0, 1)[:, None]
    c = c * (1 - f) + lin('#120d0a') * f
    return maillage(nom, v, q, mat, dict(coul=c, rug=np.full(len(v), rug)), pos, rot)


def tourne(nom, profil, n=48, mat=None, attrs=None, pos=(0, 0, 0), rot=(0, 0, 0), f=None, lisser=4, doux=False):
    """Pièce tournée autour de z. profil : [(rayon, z)…] ; f(points, angle) déforme."""
    P = np.array(profil, float)
    if doux:
        P = courbe(np.c_[P, 0 * P[:, 0]], 6)[:, :2]; P[:, 0] = np.maximum(P[:, 0], 0); lisser = 1
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.unique(np.r_[t, np.linspace(0, t[-1], len(P) * lisser)])
    r, z = np.interp(u, t, P[:, 0]), np.interp(u, t, P[:, 1])
    a = np.arange(n) / n * TAU
    v = np.stack([np.outer(r, np.cos(a)).ravel(), np.outer(r, np.sin(a)).ravel(), np.repeat(z, n)], -1)
    if f is not None:
        v = f(v, np.tile(a, len(r)))
    at = attrs(v, np.tile(a, len(r))) if callable(attrs) else attrs
    return maillage(nom, v, quads(len(r), n, True), mat, at, pos, rot)


def cordon(nom, C, r, mat=None, n=10, attrs=None, pos=(0, 0, 0), rot=(0, 0, 0), bouts=True):
    """Tube le long des points C ; r : rayon, ou un par point."""
    C = np.array(C, float)
    r = np.broadcast_to(np.asarray(r, float), (len(C),)).copy()
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    if bouts:
        C = np.r_[C[:1], C, C[-1:]]; T = np.r_[T[:1], T, T[-1:]]; r = np.r_[0, r, 0]
    h = np.array([0, 0, 1.0]) if abs(T[0][2]) < .9 else np.array([1.0, 0, 0])
    V = []
    for c, t, k in zip(C, T, r):
        a = np.cross(t, h); a /= np.linalg.norm(a) + 1e-12
        h = np.cross(a, t)
        w = np.arange(n) / n * TAU
        V.append(c + k * (np.outer(np.cos(w), a) + np.outer(np.sin(w), h)))
    v = np.concatenate(V)
    q = quads(len(C), n, True)
    x = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))], n)
    w = np.tile(np.arange(n) / n * TAU, len(C)); k = np.repeat(np.maximum(r, r.max() * .6), n)      # le fil suit la tige, où qu'elle aille
    at = dict(rep=np.stack([x, k * np.cos(w), k * np.sin(w)], -1))
    at.update(attrs(v) if callable(attrs) else (attrs or {}))
    return maillage(nom, v, q, mat, at, pos, rot)


def courbe(P, n=24):
    """Points d'une courbe lisse qui passe par P (Catmull-Rom)."""
    P = np.array(P, float)
    P = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    o = []
    for i in range(1, len(P) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, c, d = P[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + [P[-2:-1]])


# ------------------------------------------------------------------ murs et sols en relief
def moellons(X, Z, g, rang=(.10, .22), large=(.13, .42), gauchi=.028):
    """Pierres posées en lits irréguliers. Rend la distance au joint, le numéro de pierre, et la position dans la pierre."""
    R = np.random.default_rng(g)
    P = p3(X, Z, g)
    x = X + gauchi * fbm(P, 2.3, g, 3) + .008 * bruit(P, 19, g + 1)
    z = Z + gauchi * fbm(P, 2.1, g + 5, 3) + .007 * bruit(P, 21, g + 6)
    z0, z1, x0, x1 = z.min() - .3, z.max() + .3, x.min() - .5, x.max() + .5
    lits = [z0]
    while lits[-1] < z1:
        lits.append(lits[-1] + R.uniform(*rang))
    lits = np.array(lits)
    i = np.searchsorted(lits, z) - 1
    dj = np.empty_like(x); num = np.empty(x.shape, int); u = np.empty_like(x); w = np.empty_like(x)
    c = 0
    for k in range(len(lits) - 1):
        m = i == k
        if not m.any():
            continue
        h = lits[k + 1] - lits[k]
        J = [x0 - R.uniform(0, .3)]
        while J[-1] < x1:
            J.append(J[-1] + R.uniform(*large) * (.7 + h / rang[1] * .5))
        J = np.array(J)
        a, b = x[m], z[m]
        j = np.searchsorted(J, a) - 1
        l = J[j + 1] - J[j]
        deux = (R.uniform(size=len(J)) < .22)[j] & (h > .13)            # deux petites pierres l'une sur l'autre
        co = np.full(len(J), .5) + R.uniform(-.12, .12, len(J))
        zz = b - lits[k]
        bas = np.where(deux & (zz > co[j] * h), co[j] * h, 0)
        ht = np.where(deux, np.where(bas > 0, h - co[j] * h, co[j] * h), h)
        ux, uz = a - J[j] - l / 2, zz - bas - ht / 2
        r = .035
        qx, qz = np.abs(ux) - l / 2 + r, np.abs(uz) - ht / 2 + r
        dj[m] = r - np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) - np.minimum(np.maximum(qx, qz), 0)
        num[m] = c + j * 2 + (bas > 0)
        u[m], w[m] = ux / l * 2, uz / ht * 2
        c += 2 * len(J)
    return dj, num, u, w


def dalles(X, Y, g, taille=.44, gauchi=.03):
    """Grandes dalles irrégulières (Voronoï détendu)."""
    R = np.random.default_rng(g)
    P = p3(X, Y, g)
    x, y = X + gauchi * fbm(P, 2, g, 3), Y + gauchi * fbm(P, 2, g + 4, 3)
    n = int((np.ptp(X) + 1) * (np.ptp(Y) + 1) / taille ** 2)
    S = np.c_[R.uniform(X.min() - .5, X.max() + .5, n), R.uniform(Y.min() - .5, Y.max() + .5, n)]
    T = np.c_[R.uniform(X.min() - .5, X.max() + .5, 40000), R.uniform(Y.min() - .5, Y.max() + .5, 40000)]
    for _ in range(3):
        i = cKDTree(S).query(T)[1]
        k = np.maximum(np.bincount(i, minlength=n), 1)
        S = .4 * S + .6 * np.c_[np.bincount(i, T[:, 0], n) / k, np.bincount(i, T[:, 1], n) / k]
    q = np.c_[x.ravel(), y.ravel()]
    _, i = cKDTree(S).query(q, 4, workers=-1)
    a = S[i[:, 0]]
    d = np.full(len(q), 9.0)
    for j in range(1, 4):
        b = S[i[:, j]]
        e = b - a
        d = np.minimum(d, -((q - (a + b) / 2) * e).sum(1) / np.linalg.norm(e, axis=1))
    return d.reshape(X.shape), i[:, 0].reshape(X.shape), (q - a).reshape(*X.shape, 2)


def fissures(X, Z, g, taille=.7, large=.0035):
    """Réseau de fissures : 1 au fond, 0 ailleurs."""
    d, _, _ = dalles(X, Z, g, taille, .10)
    vu = lisse(fbm(p3(X, Z, 3), 1.1, g + 8, 2), .0, .3)
    return np.exp(-(d / large) ** 2) * vu


# ------------------------------------------------------------------ matières
def _arbre(nom):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    T = m.node_tree
    return m, T, T.nodes['Principled BSDF']


class Noeuds:
    """Petit raccourci pour écrire un arbre de nœuds en quelques lignes."""
    def __init__(s, T):
        s.T, s.N, s.L = T, T.nodes, T.links

    def pose(s, q, v):
        if hasattr(v, 'is_output'):
            s.L.new(v, q)
        elif v is not None:
            q.default_value = v

    def attr(s, nom, vec=False):
        n = s.N.new('ShaderNodeAttribute'); n.attribute_name = nom
        return n.outputs['Vector' if vec else 'Fac']

    def coul(s, nom):
        n = s.N.new('ShaderNodeAttribute'); n.attribute_name = nom
        return n.outputs['Color']

    def objet(s):
        return s.N.new('ShaderNodeTexCoord').outputs['Object']

    def m(s, op, a, b=None, c=None):
        n = s.N.new('ShaderNodeMath'); n.operation = op
        for q, v in zip(n.inputs, (a, b, c)):
            s.pose(q, v)
        return n.outputs[0]

    def ech(s, v, k):
        n = s.N.new('ShaderNodeMapping'); s.L.new(v, n.inputs[0]); n.inputs['Scale'].default_value = k if hasattr(k, '__len__') else (k,) * 3
        return n.outputs[0]

    def bruit(s, v, f, det=4, rug=.55, tord=0.0):
        n = s.N.new('ShaderNodeTexNoise'); s.L.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = f
        n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rug; n.inputs['Distortion'].default_value = tord
        return n.outputs[0]

    def rampe(s, v, *arr):
        n = s.N.new('ShaderNodeValToRGB'); s.L.new(v, n.inputs[0]); e = n.color_ramp.elements
        while len(e) < len(arr):
            e.new(.5)
        for q, (p, c) in zip(e, arr):
            q.position = p; q.color = (*c, 1) if hasattr(c, '__len__') else (c, c, c, 1)
        return n.outputs[0]

    def mel(s, f, a, b, mode='MIX'):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        s.pose(n.inputs[0], f)
        for i, c in ((6, a), (7, b)):
            s.pose(n.inputs[i], c if hasattr(c, 'is_output') else ((*c, 1) if len(c) == 3 else c))
        return n.outputs[2]

    def gris(s, v):
        n = s.N.new('ShaderNodeCombineColor')
        for q in n.inputs[:3]:
            s.L.new(v, q)
        return n.outputs[0]

    def relief(s, h, dist, force=1.0, n0=None):
        n = s.N.new('ShaderNodeBump'); n.inputs['Distance'].default_value = dist; n.inputs['Strength'].default_value = force
        s.L.new(h, n.inputs['Height'])
        if n0 is not None:
            s.L.new(n0, n.inputs['Normal'])
        return n.outputs[0]


FINESSE = 1.0      # moins de 1 : grandes pièces, dont la texture ne peut pas rendre les pores (sinon ils font des pointillés)


def mat_bois(nom, sombre, clair, use, rug=.55, brillant=.0):
    """Vieux bois : fil, pores, nœuds, arêtes usées plus claires, crasse dans les creux, plaques lustrées par les mains."""
    m, T, b = _arbre(nom); K = Noeuds(T)
    r = K.attr('rep', True)
    fil = K.bruit(K.ech(r, (1.1, 26, 26)), 1, 5 if FINESSE == 1 else 3, .62, .35)
    fin = K.bruit(K.ech(r, (5 * FINESSE, 190 * FINESSE, 190 * FINESSE)), 1, 3 if FINESSE == 1 else 1, .6)
    tache = K.bruit(K.ech(r, (1.6, 4, 4)), 1, 4, .6)
    pores = K.bruit(K.ech(r, (9 * FINESSE, 340 * FINESSE ** 1.5, 340 * FINESSE ** 1.5)), 1, 2 if FINESSE == 1 else 0, .5)
    c = K.rampe(fil, (.30, sombre * .55), (.48, sombre), (.60, (sombre + clair) / 2), (.78, clair))
    c = K.mel(.55, c, K.rampe(fin, (.25, .45), (.7, 1.25)), 'MULTIPLY')
    c = K.mel(.7, c, K.rampe(tache, (.3, .5), (.68, 1.2)), 'MULTIPLY')
    # bois de bout : les cernes, et les fentes qui rayonnent
    ce = K.m('SINE', K.m('MULTIPLY_ADD', K.attr('cer'), 1500, K.m('MULTIPLY', tache, 9)))
    c = K.mel(K.attr('bout'), c, K.mel(K.rampe(ce, (.0, .25), (.9, .85)), sombre * .9, clair * 1.05))
    c = K.mel(1, c, K.gris(K.attr('teinte')), 'MULTIPLY')
    # arêtes et bosses usées
    g = K.N.new('ShaderNodeNewGeometry').outputs['Pointiness']
    ar = K.m('MULTIPLY', K.m('MAXIMUM', K.rampe(g, (.52, 0), (.60, 1)), K.attr('usure')), K.rampe(tache, (.35, .25), (.65, 1)))
    c = K.mel(K.m('MULTIPLY', ar, .62), c, use)
    cr = K.m('MAXIMUM', K.rampe(g, (.40, 1), (.485, 0)), K.attr('noir'))
    c = K.mel(K.m('MULTIPLY', cr, .9), c, lin('#0b0604'))
    c = K.mel(K.m('MULTIPLY', K.attr('sale'), K.rampe(tache, (.25, 1), (.75, .45))), c, lin('#0d0806'))
    K.L.new(c, b.inputs['Base Color'])
    ru = K.m('ADD', K.m('MULTIPLY_ADD', fin, .25, rug - .12), K.m('MULTIPLY', K.rampe(tache, (.45, 0), (.7, 1)), -brillant))
    K.L.new(ru, b.inputs['Roughness'])
    h = K.m('ADD', K.m('ADD', K.m('MULTIPLY', fil, 1.0), K.m('MULTIPLY', fin, .45)), K.m('MULTIPLY', K.rampe(pores, (.30, 0), (.42, 1)), .5))
    K.L.new(K.relief(h, .0032), b.inputs['Normal'])
    return m


def mat_mineral(nom, grain=.0022, sp=.4):
    """Pierre, enduit, terre : la couleur et la rugosité viennent des points ; le grain fin vient d'ici."""
    m, T, b = _arbre(nom); K = Noeuds(T)
    o = K.objet()
    a, f, p = K.bruit(o, 38, 5, .65), K.bruit(o, 210, 3, .6), K.bruit(o, 95, 2, .5)
    c = K.mel(.75, K.coul('coul'), K.rampe(a, (.28, .52), (.72, 1.42)), 'MULTIPLY')
    c = K.mel(.45, c, K.rampe(f, (.3, .5), (.7, 1.4)), 'MULTIPLY')
    c = K.mel(K.rampe(p, (.27, .75), (.34, 0)), c, lin('#1c140d'))
    K.L.new(c, b.inputs['Base Color'])
    K.L.new(K.m('ADD', K.attr('rug'), K.m('MULTIPLY_ADD', a, .3, -.15)), b.inputs['Roughness'])
    h = K.m('ADD', K.m('ADD', a, K.m('MULTIPLY', f, .35)), K.m('MULTIPLY', K.rampe(p, (.27, 0), (.36, 1)), .5))
    # les zones mouillées (rug basse) restent lisses
    n = K.N.new('ShaderNodeBump'); n.inputs['Distance'].default_value = grain
    K.L.new(h, n.inputs['Height']); K.L.new(K.rampe(K.attr('rug'), (.08, 0), (.4, 1)), n.inputs['Strength'])
    K.L.new(n.outputs[0], b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = sp
    return m


def mat_metal(nom, c, rouille=.0, rug=.4, vert=None, sale=.6):
    m, T, b = _arbre(nom); K = Noeuds(T); o = K.objet()
    a, f = K.bruit(o, 14, 5, .65), K.bruit(o, 130, 3, .6)
    x = K.mel(K.rampe(a, (.40, sale), (.62, 0)), c, c * .18)
    met, r = None, K.m('MULTIPLY_ADD', a, .5, rug - .2)
    if rouille:
        q = K.rampe(K.bruit(o, 24, 6, .7), (.62 - rouille * .4, 0), (.70 - rouille * .3, 1))
        x = K.mel(q, x, K.rampe(f, (.3, lin('#2a1208')), (.7, lin('#7a3a18'))))
        met = K.m('SUBTRACT', 1, q); r = K.m('MAXIMUM', r, K.m('MULTIPLY', q, .85))
    if vert is not None:
        x = K.mel(K.rampe(K.bruit(o, 19, 5, .7), (.55, 0), (.72, .8)), x, vert)
    K.L.new(x, b.inputs['Base Color']); K.pose(b.inputs['Metallic'], met if met is not None else 1.0); K.L.new(r, b.inputs['Roughness'])
    K.L.new(K.relief(K.m('ADD', K.bruit(o, 45, 3), K.m('MULTIPLY', f, .3)), .0012, .7), b.inputs['Normal'])
    return m


def mat_simple(nom, c, rug=.5, sss=0.0, bosses=0.0, freq=60, metal=0.0, varie=.35, verni=0.0):
    m, T, b = _arbre(nom); K = Noeuds(T); o = K.objet()
    a = K.bruit(o, freq, 4, .6)
    K.L.new(K.mel(varie, c, K.rampe(a, (.25, .3), (.75, 1.5)), 'MULTIPLY'), b.inputs['Base Color'])
    K.L.new(K.m('MULTIPLY_ADD', a, .3, rug - .15), b.inputs['Roughness']); b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .45, .2); b.inputs['Subsurface Scale'].default_value = .012
    if bosses:
        K.L.new(K.relief(a, bosses), b.inputs['Normal'])
    if verni:
        b.inputs['Coat Weight'].default_value = verni; b.inputs['Coat Roughness'].default_value = .12
    return m


def mat_points(nom, rug=.35, verni=0.0):
    """Couleur donnée par points (attribut coul), pour le grès peint, la croûte…"""
    m, T, b = _arbre(nom); K = Noeuds(T)
    K.L.new(K.coul('coul'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug
    if verni:
        b.inputs['Coat Weight'].default_value = verni; b.inputs['Coat Roughness'].default_value = .15
    K.L.new(K.relief(K.bruit(K.objet(), 160, 3), .0004), b.inputs['Normal'])
    return m


def mat_lueur(nom, c, f):
    m, T, b = _arbre(nom)
    T.nodes.remove(b); e = T.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f
    T.links.new(e.outputs[0], T.nodes['Material Output'].inputs[0])
    return m


def mat_image(nom, im, rug=.8, alpha=False, trans=0.0):
    m, T, b = _arbre(nom); t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(im, check_existing=True)
    T.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug
    if alpha:
        T.links.new(t.outputs[1], b.inputs['Alpha'])
    if trans:
        b.inputs['Transmission Weight'].default_value = trans
    return m


def feuille(nom, W, H, mat, pos, rot=(0, 0, 0), n=16, f=None):
    """Un rectangle (x, z) tourné vers -y, avec ses coordonnées d'image ; f(x, z) donne l'avancée."""
    x, z = np.meshgrid(np.linspace(-W / 2, W / 2, n), np.linspace(-H / 2, H / 2, n))
    y = f(x, z) if f is not None else 0 * x
    o = maillage(nom, p3(x, -y, z).reshape(-1, 3), quads(n, n), mat, None, pos, rot)
    u = o.data.uv_layers.new(name='UVMap'); i = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', i)
    u.data.foreach_set('uv', np.stack([x.ravel() / W + .5, z.ravel() / H + .5], -1)[i].astype(np.float32).ravel())
    return o
