"""Suite des témoins : lanterne, cagette de tomates, grec au porc, citoyen."""
from temoins import *
import temoins as T1, loupe as Q
from PIL import ImageFilter
_p = lambda p, k, g: A._bruit(np.asarray(p, float), k, g)


@asset('lanterne', 'taverne', 'lanterne de fer forgé martelé, vitres soufflées, bougie qui coule', dao=.05)
def _():
    fe = metal('fer', martele=.55, rouille=.45); la = metal('laiton', vert=.6); g = A.R; Q4 = (0, 0, PI / 4)
    carre = lambda k: (lambda v: v * (1 + k * (1 / np.maximum(np.abs(np.cos(np.arctan2(v[:, 1], v[:, 0]))), np.abs(np.sin(np.arctan2(v[:, 1], v[:, 0])))) - 1))[:, None] * [1, 1, 0] + v * [0, 0, 1])
    o = tour('base', [(0, 0), (.062, 0, 'v'), (.066, .002), (.067, .006), (.064, .009, 'v'), (.060, .010), (.055, .014), (.0545, .018), (.0585, .020, 'v'), (.0585, .0235), (.057, .0245, 'v'), (0, .0245)], fe, n=160, lis=5, deforme=carre(.92)); sculpter(o, .0010, 26000, use=.0010, grain=70, f=lambda v, n, r: .00045 * _p(v, 170, 1))
    for sx in (-1, 1):
        for sy in (-1, 1): o = tour('patte', [(0, -.012), (.0055, -.012), (.0085, -.008), (.0085, -.004), (.0058, .000), (.0070, .003)], fe, (sx * .056, sy * .056, 0), n=48, lis=5)
    for i in range(4):
        a = i * PI / 2 + PI / 4; x, y = math.cos(a) * .0775, math.sin(a) * .0775; z = np.linspace(.022, .196, 90); k = np.clip((z - .060) / .010, 0, 1) * np.clip((.158 - z) / .010, 0, 1); tw = np.cumsum(k) / k.sum() * TAU * 2.0; V, R_ = [], []      # montant carré, torsadé au milieu
        c = np.array([(math.cos(t) * (.0046 if j % 2 else .0060), math.sin(t) * (.0046 if j % 2 else .0060)) for j, t in enumerate(np.arange(16) * TAU / 16)]); c = np.array([(u * s, w * s) for (u, w), s in zip(c, [1, .98, .72, .98] * 4)])
        for zz, t in zip(z, tw): ct, st = math.cos(t + PI / 4 + a), math.sin(t + PI / 4 + a); V += [(x + u * ct - w * st, y + u * st + w * ct, zz) for u, w in c]; R_ += [(zz, j * .002, 0) for j in range(16)]
        o = maille('montant', V, [(q * 16 + j, q * 16 + (j + 1) % 16, (q + 1) * 16 + (j + 1) % 16, (q + 1) * 16 + j) for q in range(89) for j in range(16)], fe, repere=np.array(R_), angle=60)
        for zz in (.030, .188): sphere('noeud', (.0088, .0088, .0066), fe, (x, y, zz), n=36)
    o = tour('toit', [(.040, -.002), (.066, -.002, 'v'), (.0705, .000), (.0715, .004), (.0685, .0075, 'v'), (.058, .013), (.040, .026), (.028, .041), (.0215, .055), (.0205, .062, 'v'), (0, .062)], fe, (0, 0, .196), n=200, lis=8, deforme=carre(.95)); sculpter(o, .0010, 34000, use=.0010, grain=70, f=lambda v, n, r: .0005 * _p(v, 150, 3) - .0014 * np.exp(-((np.abs(np.abs(v[:, 0]) - np.abs(v[:, 1]))) / .0012) ** 2) * 0)
    tour('cheminee', [(.0175, 0), (.0175, .016, 'v'), (.0168, .016), (.0168, 0)], fe, (0, 0, .256), n=80, lis=3)
    for i in range(8): a = i * TAU / 8; o = planche('ouie', (.010, .0042, .0022), matiere('noir', (.012, .008, .006), (.008, .005, .004), .8), ar=.0008, jeu=0); place(o, (math.cos(a) * .0172, math.sin(a) * .0172, .2655), (0, PI / 2, a))
    o = tour('chapeau', [(0, 0), (.0275, 0, 'v'), (.0290, .0012), (.0285, .0035), (.021, .0085), (.011, .0125), (.0065, .0165), (.0062, .020), (.0088, .023), (.0088, .027), (.0055, .0305), (0, .0315)], fe, (0, 0, .271), n=120, lis=6)
    t = np.linspace(0, TAU, 90, endpoint=False); tube('anneau', np.stack([np.cos(t) * .0255, np.sin(t) * .006, .3255 + np.sin(t) * .0255], 1), .0034 + .0002 * np.sin(t * 9), fe, 28, True)
    vr = A.verre('verre-souffle', (.985, .965, .90), .03); d = .0560
    for i in range(4):
        b = i * PI / 2; n = 28; u, w = np.meshgrid(np.linspace(-.0495, .0495, n), np.linspace(.0245, .1935, n)); q = np.stack([u, 0 * u, w], -1).reshape(-1, 3); e = .00055 * _p(q, 38, i) + .00025 * _p(q, 120, i + 9); v = np.r_[q + np.c_[0 * e, -d - .0011 + e, 0 * e], q + np.c_[0 * e, -d + .0011 + e * .4, 0 * e]]; N2 = n * n; F_ = [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(n - 1) for k in range(n - 1)]; place(maille('vitre', v, F_ + [tuple(N2 + x for x in f[::-1]) for f in F_], vr, angle=80), rot=(0, 0, b))
        for s in (-1, 1): place(planche('cadre', (.170, .0052, .0052), fe, (s * .0500, -d, .109), (0, PI / 2, 0), .0008, .0002, seg=2), rot=(0, 0, b))
        for zz in (.0270, .1910): place(planche('cadre', (.105, .0052, .0052), fe, (0, -d, zz), (0, 0, 0), .0008, .0002, seg=2), rot=(0, 0, b))
        if i:
            k = np.linspace(0, 1, 60); ro = .0150 * (1 - .80 * k); th = k * 2.05 * PI
            for s in (-1, 1):
                for h_ in (-1, 1): spi = np.stack([s * (.0165 - ro * np.cos(th)), h_ * (.036 + ro * np.sin(th))], 1); tige = np.stack([np.full(14, s * .0015), h_ * np.linspace(0, .034, 14)], 1); q = np.r_[tige, spi]; place(tube('volute', np.c_[q[:, 0], np.full(len(q), -d - .0024), .109 + q[:, 1]], np.r_[np.full(14, .0020), np.linspace(.0020, .0013, 60)], fe, 16), rot=(0, 0, b)); sphere('bout', .0026, fe, n=20); o = A.PIECES[-1]; place(o, (q[-1, 0], -d - .0024, .109 + q[-1, 1])); place(o, rot=(0, 0, b))
            place(planche('collier', (.0085, .0062, .0060), fe, (0, -d - .0024, .109), ar=.0010, jeu=0), rot=(0, 0, b))
        else:      # la porte : loquet et deux charnières
            tour('bouton', [(.0022, 0), (.0022, .006), (.0052, .0075), (.0060, .0105), (.0040, .0135), (0, .0142)], la, (.0500, -d - .0024, .108), (PI / 2, 0, 0), n=56, lis=6); tube('loquet', courbe([(.0500, -d - .0045, .108), (.058, -d - .0050, .1085), (.0665, -d - .0010, .1070)], 24), .0018, la, 20)
            for zz in (.055, .165): tour('charniere', [(0, -.011), (.0034, -.011, 'v'), (.0034, -.004, 'v'), (.0030, -.0038), (.0030, -.0032, 'v'), (.0034, -.003), (.0034, .004, 'v'), (.0030, .0042), (.0030, .0048, 'v'), (.0034, .005), (.0034, .011, 'v'), (0, .011)], fe, (-.0540, -d - .0030, zz), n=36, lis=2)
    tour('coupelle', [(0, 0), (.024, 0), (.0310, .0025), (.0335, .0080), (.0342, .0086), (.0330, .0092), (.0300, .0045), (.0235, .0022), (0, .0020)], la, (0, 0, .0245), n=112, lis=6); H, r = .078, .0145
    ci = matiere('cire', (.84, .71, .47), (.76, .58, .33), .34, 'lisse', 60, .0004, sss=.9, creux=-1); g2 = [(g.uniform(0, TAU), g.uniform(.25, .95), g.uniform(.0022, .0036)) for _ in range(9)]
    def cire_(p):
        a = np.hypot(p[:, 0], p[:, 1]); d_ = np.maximum(a - r * (1 + .05 * _p(p, 60, 2)), np.abs(p[:, 2] - H / 2) - H / 2); d_ = -smin(-d_, ellipse(p, (.001, 0, H + .002), (.0098, .0098, .0085)), .003)
        for t_, l, q in g2: x, y = math.cos(t_), math.sin(t_); z1 = H * (1 - l); d_ = smin(d_, capsule(p, (x * r * .93, y * r * .93, H - .001), (x * r * 1.02, y * r * 1.02, z1), q * .75), .0035); d_ = smin(d_, ellipse(p, (x * r * 1.05, y * r * 1.05, z1), (q * 1.15, q * 1.15, q * 1.9)), .002)
        return smin(d_, ellipse(p, (0, 0, .0005), (.0235, .0225, .0045)), .006)
    place(forme('bougie', cire_, (-.026, -.026, -.005), (.026, .026, H + .004), .0008, ci, 34000), (0, 0, .0270)); z = .0270 + H - .0065; tube('meche', courbe([(.001, 0, z - .002), (.0012, 0, z + .006), (.0028, .0004, z + .0125), (.0050, .0004, z + .0145)], 30), np.linspace(.0010, .0007, 30), matiere('meche', (.030, .018, .014), (.012, .008, .007), .9, 'tissu'), 14)
    h = .040; sphere('flamme', 1, Q.lueur_degradee('flamme', [(0, (.03, .08, .55)), (.10, (.10, .10, .45)), (.20, (.75, .22, .03)), (.42, (1, .52, .10)), (.75, (1, .40, .05)), (1, (.85, .16, .012))], 2.6), (.0024, .0002, z + .008), n=64, deforme=lambda v: np.stack([v[:, 0] * h * .19 * (1 - .75 * ((v[:, 2] + 1) / 2) ** 1.4) + .0022 * ((v[:, 2] + 1) / 2) ** 2, v[:, 1] * h * .19 * (1 - .75 * ((v[:, 2] + 1) / 2) ** 1.4), (v[:, 2] + 1) * h * .5], 1)); sphere('coeur', 1, Q.lueur_degradee('coeur', [(0, (.9, .35, .06)), (.3, (1, .78, .38)), (.8, (1, .72, .28)), (1, (1, .5, .1))], 5), (.0024, .0002, z + .010), n=40, deforme=lambda v: v * [h * .085, h * .085, h * .27] + [0, 0, h * .27])
    for o in A.PIECES[-2:]: T1.uv_image(o, lambda v: np.stack([0 * v[:, 0] + .5, (v[:, 2] - v[:, 2].min()) / np.ptp(v[:, 2])], 1))


def cageot(texte1=None, l=.50, w=.36, h=.155):
    import arpagnon as AR
    b = bois('cageot', cire=0, sale=.55, usure=.4); im = T1.pochoir('cageot', texte1, 2048, 256) if texte1 else None; bt = bois('cageot', cire=0, sale=.55, usure=.4, encre=(im, .85, (.030, .065, .20))) if im else b; ac = metal('acier', rouille=.25); g = A.R; k = 0
    def lame(L_, H_, m, pos, rot, gr, ep=.0042):
        o = planche('lame', (L_, H_, ep), m, ar=.0006, jeu=0); w_ = g.normal(0, .0012, 2); sculpter(o, .0011, 4600, lis=1, use=.0010, grain=60, graine=gr, f=lambda v, n, r: .00016 * _p(v * [.06, 1.5, 1], 420, gr) + .00020 * _p(v * [.3, 1, 1], 60, gr + 1)); v, _ = Q.tableau(o.data); v[:, 2] += w_[0] * np.cos(v[:, 0] / L_ * TAU) + w_[1] * np.sin(v[:, 0] / L_ * 5) + (v[:, 0] > L_ / 2 - .012) * g.normal(0, .0006); o.data.vertices.foreach_set('co', v.astype(np.float32).ravel())
        if m is bt and im: T1.uv_image(o, lambda v: np.stack([.5 + v[:, 0] / L_, .5 + v[:, 1] / (L_ / 8)], 1))
        return place(o, pos, rot)
    def agrafe(p, rot): t = np.linspace(-1, 1, 24); o = tube('agrafe', np.stack([t * .0052, -.0011 * (1 - np.abs(t) ** 8), 0 * t], 1), .00055, ac, 10); return place(o, p, rot)
    for i in range(6): lame(l - .008, .046, b, (0, -w / 2 + .034 + i * (w - .068) / 5, .009), (0, 0, 0), 100 + i)
    for x in (-l / 2 + .03, 0, l / 2 - .03): lame(w - .01, .030, b, (x, 0, .0038), (0, 0, PI / 2), 120 + int(x * 50))
    for s in (-1, 1):
        for q in range(2):
            z = .040 + q * .064; lame(l, .054, bt if q and s < 0 else b, (0, s * (w / 2 - .003), z), (PI / 2, 0, 0) if s < 0 else (PI / 2, 0, PI), 10 * q + s + 30); lame(w - .012, .054, b, (s * (l / 2 - .006), 0, z), (PI / 2, 0, s * PI / 2), 10 * q + s + 60)
            for sx in (-1, 1):
                for dz in (-.013, .013): agrafe((sx * (l / 2 - .020 + g.normal(0, .002)), s * (w / 2 - .0002), z + dz), (0, g.uniform(-.5, .5), 0 if s < 0 else PI)); agrafe((s * (l / 2 - .0030), sx * (w / 2 - .022), z + dz), (0, g.uniform(-.5, .5), s * PI / 2))
        for u in (-1, 1): e = {(1, 1): PI, (-1, 1): -PI / 2, (-1, -1): 0, (1, -1): PI / 2}[(s, u)]; o = contour('coin', [(0, 0), (.030, 0), (0, .030)], h + .045, b, ar=.0008); o.data.transform(Matrix.Rotation(-PI / 2, 4, 'X')); q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); a_ = o.data.attributes['repere']; a_.data.foreach_set('vector', (q[:, [2, 0, 1]] + [s, u, .1]).astype(np.float32).ravel()); q[:, 1] *= np.sign(q[:, 1].sum()) or 1; o.data.vertices.foreach_set('co', q.astype(np.float32).ravel()); bm = Q.bmesh.new(); bm.from_mesh(o.data); Q.bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); sculpter(o, .0013, 6000, use=.0012, grain=60, graine=s + 3 * u); place(o, (s * (l / 2 - .0085), u * (w / 2 - .0055), (h + .045) / 2 + .001), (0, 0, e))
    return AR._tas
def _peau_tomate():
    m = N('tomate2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 22, 5, .6); f = m.bruit(p, 160, 4, .6); ep = m.math('ADD', m.math('MULTIPLY', s.outputs[2], 34.0), m.math('MULTIPLY_ADD', z, .9, -.95)); ep = m.math('MULTIPLY', m.seuil(ep, .10, .62), m.math('MULTIPLY_ADD', al, .75, .15)); col = m.mix(m.seuil(z, .32, .68), (.50, .018, .007), (.62, .040, .010)); col = m.mix(ep, col, (.62, .200, .030)); lent = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 330.0}, feature='F1').outputs['Distance']; lent = m.math('MULTIPLY', m.seuil(lent, .20, .10), .20); col = m.mix(lent, col, (.80, .32, .10)); cr = m.creux(.010); col = m.mix(m.math('MULTIPLY', cr, .5), col, (.10, .006, .004)); return famille(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .08, .12), m.math('MULTIPLY', cr, .2)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', f, .35), m.math('MULTIPLY', lent, .6)), .00022, .7), sss=.55), 'lisse', .8)
@asset('cagette-tomates', 'marche', 'cagette de tomates : peuplier agrafé, tampon du marché, tomates encore sur leur pédoncule', dao=.05)
def _():
    tas = cageot([('TOMATES · ARPAGNON', 128, 128, 0)]); m = _peau_tomate(); q = matiere('pedoncule', (.060, .150, .026), (.026, .075, .012), .62, 'plante', 170, .0006, creux=.4); sec = matiere('coupe', (.36, .27, .13), (.20, .13, .06), .85, 'bois', 300, .0006); g = A.R; fruits = []
    def f(p):
        t = tuple(g.uniform(-.75, .75, 2)) + (g.uniform(0, TAU),); r = g.uniform(.0310, .0360); al = float(g.random()); s0 = int(g.integers(9999)); k = g.integers(4, 7); ph = g.uniform(0, TAU); amp = g.uniform(.012, .045); pl = g.uniform(.80, .90)
        def d(v):
            u = v / r; a = np.arctan2(u[:, 1], u[:, 0]); h = np.hypot(u[:, 0], u[:, 1]); cote = 1 + amp * np.cos(a * k + ph) * h * np.clip(.35 + u[:, 2], 0, 1.2); w = v * cote[:, None] * [1, 1, pl]; w[:, 2] -= r * .20 * np.exp(-(h / .30) ** 2) * (u[:, 2] > 0); w[:, 2] += r * .035 * np.exp(-(h / .09) ** 2) * (u[:, 2] < 0); return w + (v / r) * (r * .010 * _p(u, 1.6, s0))[:, None]
        sphere('tomate', r, m, p, t, 60, d); o = A.PIECES[-1]; v, _ = Q.tableau(o.data); M_ = Matrix.Rotation(t[2], 3, 'Z') @ Matrix.Rotation(t[1], 3, 'Y') @ Matrix.Rotation(t[0], 3, 'X'); a = o.data.attributes['alea']; a.data.foreach_set('value', np.full(len(v), al, np.float32)); X = (v - np.array(p)) @ np.array(M_); o.data.attributes['repere'].data.foreach_set('vector', X.astype(np.float32).ravel()); z0 = r * pl * .80
        fruits.append((o, np.array(p), M_, r, z0))
    tas(44, .0345, f, l=.455, w=.315, z0=.028, zt=.150)
    # les pédoncules viennent après : chaque feuille est posée SUR la peau, et contourne les tomates voisines et les planches
    from mathutils.bvhtree import BVHTree
    arbre = lambda o: BVHTree.FromPolygons(*[x.tolist() for x in Q.tableau(o.data)]); peaux = [arbre(o) for o, *_ in fruits]; C_ = np.array([c for _, c, *_ in fruits]); planches = [(arbre(o), np.array([Vector(c)[:] for c in o.bound_box])) for o in A.PIECES if o.name.startswith(('lame', 'coin'))]
    def libre(P, i, marge, tours=14):
        """Pousse les points hors de tout ce qui est plein ; rend les points et ce qui dépasse encore."""
        P = P.copy(); pr = [peaux[i]] + [peaux[j] for j in range(len(fruits)) if j != i and np.linalg.norm(C_[j] - C_[i]) < .115] + [b for b, bb in planches if (P.max(0) > bb.min(0) - .004).all() and (P.min(0) < bb.max(0) + .004).all()]; reste = np.zeros(len(P))
        for t in range(tours):
            reste[:] = 0
            for b in pr:
                for k, x in enumerate(P):
                    q, n, _, d = b.find_nearest(x, .040)
                    if q is None: continue
                    e = marge - (d if (Vector(x) - q).dot(n) > 0 else -d)
                    if e > 0: P[k] = np.array(q) + np.array(n) * marge; reste[k] = max(reste[k], e)
            if reste.max() < 2e-4: break
        return P, reste
    pire = 0
    for i, (o, p, M_, r, z0) in enumerate(fruits):
        R3 = np.array(M_); W = lambda x: np.asarray(x, float) @ R3.T + p; nb = int(g.integers(5, 7)); da = g.uniform(0, TAU); haut = R3[:, 2]
        for j in range(nb):
            a0 = da + j * TAU / nb + g.normal(0, .12); lv = g.uniform(0, 1.0); n1 = 24; l_ = r * g.uniform(.72, .98); u = np.linspace(0, 1, n1)
            for essai in range(7):
                h = .0010 + u * l_; la = r * .125 * np.sin(np.pi * np.minimum(1, u * .86 + .14)) ** .7 * (1 - .35 * u) + .0002; tw = .45 * lv * u ** 2 * (1 if j % 2 else -1); c = np.array([-1, -.5, 0, .5, 1]); e = np.array([.25, .02, -.20, .02, .25]); ca, sa = math.cos(a0), math.sin(a0); x = ca * h[:, None] - sa * c * la[:, None] * np.cos(tw)[:, None]; y = sa * h[:, None] + ca * c * la[:, None] * np.cos(tw)[:, None]; X = np.stack([x, y], -1).reshape(-1, 2); leve = (.0007 + r * (.05 * u + .26 * lv * u ** 2.2))[:, None] + (e + .20) * la[:, None] + c * la[:, None] * np.sin(tw)[:, None]
                H = np.array([(lambda q: (Vector(q) - Vector(W([[0, 0, 0]])[0])).dot(Vector(haut)) if q is not None else 0)(peaux[i].ray_cast(Vector(W([[a, b_, r * 1.5]])[0]), Vector(-haut))[0]) for a, b_ in X]); V = W(np.c_[X, H + leve.ravel()]); V, reste = libre(V, i, .00085)
                if reste.max() < 3e-4: break
                l_ *= .80
            pire = max(pire, reste.max()); V = V.reshape(n1, 5, 3)
            for _ in range(2): V[1:-1] = .5 * V[1:-1] + .25 * (V[2:] + V[:-2])
            V, reste = libre(V.reshape(-1, 3), i, .00080, 5); G = V.reshape(n1, 5, 3); nn = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)).reshape(-1, 3); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; nn *= np.sign((nn @ haut).sum()) or 1; ep = .00050 * (1 - .5 * np.repeat(u, 5)); B_ = V - nn * ep[:, None]; F_ = [(i_ * 5 + c_, (i_ + 1) * 5 + c_, (i_ + 1) * 5 + c_ + 1, i_ * 5 + c_ + 1) for i_ in range(n1 - 1) for c_ in range(4)]; K = len(V)
            F2 = F_ + [tuple(K + x_ for x_ in y_[::-1]) for y_ in F_] + [(k_ * 5, K + k_ * 5, K + (k_ + 1) * 5, (k_ + 1) * 5) for k_ in range(n1 - 1)] + [((k_ + 1) * 5 + 4, K + (k_ + 1) * 5 + 4, K + k_ * 5 + 4, k_ * 5 + 4) for k_ in range(n1 - 1)] + [(0, 1, K + 1, K), (1, 2, K + 2, K + 1), (2, 3, K + 3, K + 2), (3, 4, K + 4, K + 3)] + [(K + 5 * n1 - 5 + c_, K + 5 * n1 - 4 + c_, 5 * n1 - 4 + c_, 5 * n1 - 5 + c_) for c_ in range(4)]
            o_ = maille('sepale', np.r_[V, B_], F2, q, repere=np.array([(i_ // 5 / 23 * l_, (i_ % 5 - 2) * .002, 0) for i_ in range(K)] * 2), angle=70); bm = Q.bmesh.new(); bm.from_mesh(o_.data); Q.bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o_.data); bm.free()
        l1 = g.uniform(.006, .016)
        for essai in range(8):
            c1, c2 = g.normal(0, .003, 2); P = courbe([(0, 0, z0 - .001), (0, 0, z0 + .003), (c1 * .5, c2 * .5, z0 + .003 + l1 * .5), (c1, c2, z0 + .003 + l1)], 26); S_ = W(P); _, reste = libre(S_[10:], i, .0024, 1)
            if reste.max() <= 0: break
            l1 *= .72
        tube('queue', S_, np.interp(np.linspace(0, 1, 26), [0, .15, .45, .55, .65, 1], [.0030, .0021, .0017, .0024, .0018, .0019]), q, 16); e = S_[-1]; tour('coupe', [(.0017, 0), (.0012, .0004), (0, .0005)], sec, tuple(e), n=16, lis=2)
    print('   feuilles : il reste au pire', round(pire * 1000, 2), 'mm dans une tomate', flush=True)


@asset('grec-au-porc', 'grec', 'le grec au porc dans son papier : pain grillé, porc à la broche, oignons rouges, salade, sauce blanche', dao=.03)
def _():
    g = A.R
    def extra(m, col, r, h):      # le pain : croûte dorée, cloques brunes, farine, marques du gril
        p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 38, 6, .6); f = m.bruit(p, 260, 4, .6); cl = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 70.0}, feature='SMOOTH_F1').outputs['Distance']; col = m.rampe(m.math('ADD', m.math('MULTIPLY', z, .8), m.math('MULTIPLY', m.math('SUBTRACT', .5, cl), .45)), [(.30, (.74, .50, .25)), (.48, (.60, .335, .120)), (.62, (.38, .165, .045)), (.78, (.12, .042, .014))]); far = m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', z, -.8), m.math('MULTIPLY', f, .6)), -.10, .02), .55); col = m.mix(far, col, (.86, .78, .64)); gr = m.math('FRACT', m.math('ADD', m.math('MULTIPLY', m.math('ADD', s.outputs[0], m.math('MULTIPLY', s.outputs[2], .55)), 46.0), m.math('MULTIPLY', z, .10))); gr = m.math('MULTIPLY', m.math('MULTIPLY', m.seuil(gr, .10, .20), m.seuil(gr, .42, .32)), m.seuil(f, .36, .56)); gr = m.math('MULTIPLY', gr, m.seuil(z, .66, .50)); col = m.mix(m.math('MULTIPLY', gr, .82), col, (.050, .018, .008)); return col, m.math('ADD', .66, m.math('MULTIPLY', far, .2)), m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', z, .7), m.math('MULTIPLY', f, .35)), m.math('MULTIPLY', gr, .5))
    pain = matiere('pain2', (.70, .46, .22), (.40, .18, .05), .7, 'croute', 120, .0011, sss=.12, extra=extra); mie = matiere('mie', (.80, .62, .38), (.66, .43, .20), .85, 'croute', 170, .0016, sss=.3)
    def d(p):
        ry = np.hypot(p[:, 0] / 1.13, p[:, 2]); q = np.abs(p[:, 1]) - .030 - .011 * np.clip(p[:, 2] / .07, -1, 1); lv = np.maximum(ry - .083, np.abs(q) - .0085); lv = np.hypot(np.maximum(lv + .005, 0), 0) - .005 + np.minimum(lv + .005, 0); c = np.maximum(np.hypot(p[:, 0] / 1.13, p[:, 2]) - .086, np.maximum(np.abs(p[:, 1]) - .040, p[:, 2] + .045)); k = np.maximum(smin(lv, c, .018), p[:, 2] - .050 - .003 * np.sin(p[:, 0] * 90)); return k - .0030 + .0016 * _p(p, 75, 5) + .0009 * _p(p, 210, 6) - .0022 * np.clip(_p(p, 130, 7) - .8, 0, 1)
    o = forme('pain', d, (-.122, -.072, -.102), (.122, .072, .078), .0019, pain, 64000); v = o.data; n = np.empty(len(v.polygons) * 3, np.float32); v.polygons.foreach_get('normal', n); n = n.reshape(-1, 3); c = np.empty(len(v.polygons) * 3, np.float32); v.polygons.foreach_get('center', c); c = c.reshape(-1, 3); inte = (np.sign(c[:, 1]) * n[:, 1] < -.25) | (n[:, 2] > .55); v.materials.append(mie); v.polygons.foreach_set('material_index', inte.astype(np.int32))
    def viande():
        m = N('porc2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); fi = m.bruit(m.rep((60, 520, 520)), 1, 4, .65); z = m.bruit(p, 55, 5, .6); f = m.bruit(p, 420, 3, .6); bo = m.seuil(m.math('ABSOLUTE', s.outputs[1]), .0050, .0092); k = m.math('ADD', m.math('MULTIPLY', z, .62), m.math('ADD', m.math('MULTIPLY', fi, .30), m.math('MULTIPLY_ADD', al, .22, m.math('MULTIPLY', bo, -.24)))); col = m.rampe(k, [(.24, (.050, .014, .006)), (.38, (.24, .070, .022)), (.52, (.50, .215, .095)), (.66, (.66, .385, .235)), (.80, (.80, .600, .440))]); gras = m.seuil(m.bruit(m.rep((40, 210, 210)), 1, 3, .5), .60, .68); col = m.mix(m.math('MULTIPLY', gras, .60), col, (.86, .70, .50)); epi = m.seuil(m.bruit(p, 620, 1, .5), .715, .74); col = m.mix(m.math('MULTIPLY', epi, .8), col, (.10, .045, .012)); cr = m.creux(.008); col = m.mix(m.math('MULTIPLY', cr, .55), col, (.10, .024, .008)); return famille(m.fin(col, m.math('MULTIPLY_ADD', f, .34, m.math('MULTIPLY_ADD', gras, -.10, .17)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', fi, .9), m.math('ADD', m.math('MULTIPLY', z, .5), m.math('MULTIPLY', epi, .3))), .0011, .9), sss=.4), 'peau', .5)
    mv = viande()
    def bande(nom, P, W_, larg, ep, mat, na=9, ond=0., gr=0):      # une lamelle : axe P, normales W_, bords déchirés
        P = np.asarray(P); n = len(P); Tg = np.gradient(P, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]; S = np.cross(Tg, W_); S /= np.linalg.norm(S, axis=1)[:, None]; H_ = np.cross(S, Tg); s = np.linspace(-1, 1, na); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, rp = [], []
        for face in (1, -1):
            for i in range(n):
                bo = np.array([1 + .22 * math.sin(L_[i] * 260 + gr) + .13 * math.sin(L_[i] * 700 + gr * 3), 1 + .22 * math.sin(L_[i] * 230 + gr * 2) + .13 * math.sin(L_[i] * 610 + gr)]) * math.sin(math.pi * (.10 + .80 * i / (n - 1))) ** .5
                for c in s: l_ = larg * c * bo[int(c > 0)]; e = ep * (1 - .75 * abs(c) ** 3) * (.55 + .45 * math.sin(math.pi * (.08 + .84 * i / (n - 1)))); hh = ond * math.sin(L_[i] * 330 + gr) * c * c * np.sign(c) + .0006 * math.sin(L_[i] * 480 + c * 4 + gr); V.append(P[i] + S[i] * l_ + H_[i] * (face * e + hh)); rp.append((L_[i], l_, face * ep))
        K = n * na; F1 = [(i * na + c, i * na + c + 1, (i + 1) * na + c + 1, (i + 1) * na + c) for i in range(n - 1) for c in range(na - 1)]; F_ = F1 + [tuple(K + x for x in f[::-1]) for f in F1] + [(i * na, (i + 1) * na, K + (i + 1) * na, K + i * na) for i in range(n - 1)] + [(K + i * na + na - 1, K + (i + 1) * na + na - 1, (i + 1) * na + na - 1, i * na + na - 1) for i in range(n - 1)] + [tuple(c for c in range(na))[::-1] + tuple(K + c for c in range(na)), tuple((n - 1) * na + c for c in range(na)) + tuple(K + (n - 1) * na + c for c in range(na))[::-1]]; o = maille(nom, V, F_, mat, repere=np.array(rp), angle=75); bm = Q.bmesh.new(); bm.from_mesh(o.data); Q.bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    for i in range(74):
        x = g.uniform(-.078, .078); y = g.uniform(-.021, .021); z0 = .026 + .036 * (1 - (x / .092) ** 2) * g.uniform(.35, 1.08) - .25 * abs(y); l = g.uniform(.026, .052); a = g.uniform(0, TAU); t = np.linspace(-1, 1, 26); cb = g.uniform(-.010, .012); P = np.stack([x + math.cos(a) * t * l / 2, y + math.sin(a) * t * l / 2 * .42, z0 + cb * (1 - t * t) + .0022 * np.sin(t * 5 + i)], 1); W_ = np.array([g.normal(0, .5), g.normal(0, .6), 1.0]); bande('lamelle', P, np.tile(W_ / np.linalg.norm(W_), (26, 1)), g.uniform(.0062, .0105), g.uniform(.0011, .0019), mv, 9, .0016, i)
    sa = matiere('salade2', (.235, .430, .050), (.105, .260, .022), .40, 'plante', 70, .0010, sss=.6, creux=.45); 
    for i in range(20):      # la salade : une feuille frisée, plissée au bord
        x = -.086 + .172 * ((i + .5) / 20) + g.normal(0, .003); s_ = 1 if i % 2 else -1; nu, nv = 110, 22; ph = g.uniform(0, 9); la = g.uniform(.024, .034); ha = g.uniform(.036, .050); V, rp = [], []
        for j in range(nv):
            u = j / (nv - 1)
            for k in range(nu): w = k / (nu - 1) * 2 - 1; fr = u ** 2.2; dy = fr * (.0058 * math.sin(w * 8 + ph) + .0036 * math.sin(w * 17 + ph * 2) + .0012 * math.sin(w * 33 + ph)); V.append((x + w * la * (.55 + .45 * u) + fr * .0026 * math.cos(w * 17 + ph * 2), s_ * (.0205 + .015 * u + dy * .9), .022 + u * ha * (1 - .25 * w * w) + fr * .0022 * math.sin(w * 11 + ph * 3))); rp.append((u * ha, w * la, 0))
        o = maille('salade', V, [(j * nu + k, j * nu + k + 1, (j + 1) * nu + k + 1, (j + 1) * nu + k) for j in range(nv - 1) for k in range(nu - 1)], sa, repere=np.array(rp), angle=80); q = o.modifiers.new('e', 'SOLIDIFY'); q.thickness = .0006; import arpagnon as AR; AR._cuit(o)
    def ex_oignon(m, col, r, h): p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); q = m.seuil(s.outputs[1], .0002, .0011); return m.mix(q, m.mix(m.seuil(m.bruit(m.rep((30, 300, 300)), 1, 3, .5), .4, .6), (.86, .74, .74), (.78, .60, .64)), (.30, .022, .085)), .16, h
    on = matiere('oignon2', (.85, .72, .72), (.75, .55, .60), .16, 'lisse', 90, .0002, sss=.8, creux=.3, extra=ex_oignon); sec = np.array([(.0011 * math.copysign(abs(math.cos(b)) ** .6, math.cos(b)), .0024 * math.copysign(abs(math.sin(b)) ** .7, math.sin(b))) for b in np.arange(16) * TAU / 16])
    for i in range(13): x, y = g.uniform(-.066, .066), g.uniform(-.016, .016); r = g.uniform(.010, .020); t_ = Matrix.Rotation(g.uniform(-.7, .7), 3, 'X') @ Matrix.Rotation(g.uniform(-.7, .7), 3, 'Y'); b0 = g.uniform(0, TAU); ar_ = g.uniform(2.4, 5.6); z1 = .066 - .030 * (x / .08) ** 2; b = np.linspace(b0, b0 + ar_, 54); tube('oignon', [Vector((x, y, z1)) + t_ @ Vector((math.cos(q) * r * (1 + .06 * math.sin(3 * q)), math.sin(q) * r * .82, .0012 * math.sin(2 * q))) for q in b], 1.0, on, section=sec, angle=60)
    to = _peau_tomate(); chair = matiere('chair', (.60, .070, .022), (.46, .030, .012), .14, 'lisse', 60, .0008, sss=.8, creux=.35); pep = matiere('pepin', (.78, .62, .26), (.62, .42, .13), .3, 'lisse')
    for x, y, a in ((-.052, -.014, .5), (-.006, .016, -.4), (.044, -.012, .35)):
        deb = len(A.PIECES); r = .0205; tour('rondelle', [(0, -.0017), (r * .955, -.0017, 'v'), (r, -.0009), (r, .0009), (r * .955, .0017, 'v'), (0, .0017)], chair, n=72, lis=3, fil=False)
        for j in range(5):
            b = j * TAU / 5 + a
            for e in (-1, 1): o = sphere('loge', (.0052, .0040, .0011), matiere('gelee', (.62, .16, .030), (.50, .10, .020), .05, 'lisse', sss=.9), (math.cos(b) * .0115, math.sin(b) * .0115, e * .0014), (0, 0, b), n=24); [sphere('pepin', (.0013, .0009, .0006), pep, (math.cos(b + db) * rr, math.sin(b + db) * rr, e * .0024), (0, 0, g.uniform(0, 6)), n=10) for db, rr in ((.18, .0105), (-.16, .0125), (.02, .0140))]
        for o in A.PIECES[deb:]: place(o, (x, y, .060), (a * 1.6, .35 * a, a))
    vs, fs, k = [], [], 0
    for o in A.PIECES: a, b = Q.tableau(o.data); vs.append(a); fs.append(b + k); k += len(a)
    bv = Q.BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(fs).tolist())
    def touche(x, an, r):      # le point le plus dehors dans la direction an (90 : le dessus), sur la tranche x
        dr = Vector((0, -math.cos(an), math.sin(an))); h = bv.ray_cast(Vector((x, 0, .035)) + dr * .3, -dr); return np.array(h[0]) + np.array(dr) * r if h[0] else np.array((x, 0, .035)) + np.array(dr) * .04
    from scipy.ndimage import maximum_filter1d as mx, gaussian_filter1d as gs
    def chemin(xs, an, r, w):      # la distance au coeur du sandwich : on garde le plus haut autour, puis on lisse ; la sauce ne s'enterre jamais
        ce = np.stack([xs, 0 * xs, 0 * xs + .035], 1); d_ = np.array([np.linalg.norm(touche(x, a, r) - c_) for x, a, c_ in zip(xs, an, ce)]); d_ = gs(mx(d_, w, mode='nearest'), w * .45, mode='nearest'); return ce + np.stack([0 * xs, -np.cos(an), np.sin(an)], 1) * d_[:, None]
    t = np.linspace(0, 1, 170); lig = chemin(-.072 + .144 * t, PI / 2 + .50 * np.sin(t * 5.2 * PI), .0010, 9); gou = []
    for x, a1, r in ((-.049, -.16, .0040), (-.012, .30, .0036), (.021, -.32, .0046), (.055, .10, .0034)): a = np.linspace(1.35, a1, 60); gou.append((chemin(x + .002 * np.sin(a * 3), a, .0006, 7), r))
    def sauce(p):
        d_ = np.full(len(p), 9.0)
        for k, (a, b) in enumerate(zip(lig[:-1:2], lig[2::2])): d_ = smin(d_, capsule(p, a, b, .0033 + .0007 * math.sin(k * .7)), .0022)
        for q, r in gou:
            for k, (a, b) in enumerate(zip(q[:-1:2], q[2::2])): d_ = smin(d_, capsule(p, a, b, r * (.86 - .20 * k / 30)), .0026)
            d_ = smin(d_, ellipse(p, q[-1] + [0, 0, -.0012], (r * 1.05, r * .85, r * 1.45)), .003)
        return d_ + .0003 * _p(p, 160, 4)
    herbe = lambda m, col, r, h: (m.mix(m.seuil(m.bruit(m.rep(), 520, 2, .5), .665, .69), col, (.10, .19, .035)), r, h)
    forme('sauce', sauce, (-.085, -.075, -.045), (.085, .045, .102), .00115, matiere('sauce2', (.88, .82, .68), (.82, .73, .56), .11, 'lisse', 45, .0003, sss=.8, creux=-1, extra=herbe), 60000)
    im = Image.new('RGB', (2048, 1024), (236, 230, 216)); dr = ImageDraw.Draw(im)
    for i in range(0, 2048, 128): dr.rectangle((i, 0, i + 63, 1023), fill=(196, 34, 38))
    for j in range(0, 1024, 128): q = Image.new('RGB', (2048, 64), (196, 34, 38)); im.paste(Image.blend(im.crop((0, j, 2048, j + 64)), q, .55), (0, j))
    ch = os.path.join(L.TMP, 'vichy.png'); im.save(ch, compress_level=1); pm = N('papier2'); u = pm.n('ShaderNodeUVMap', uv_map='image').outputs[0]; ti = pm.n('ShaderNodeTexImage', {0: u}); ti.image = bpy.data.images.load(ch); c = ti.outputs[0]; pr = pm.rep(); z = pm.bruit(pr, 30, 6, .6); f = pm.bruit(pr, 380, 3, .6); gras = pm.seuil(pm.math('ADD', pm.bruit(pr, 24, 4, .6), pm.math('MULTIPLY', pm.n('ShaderNodeSeparateXYZ', {0: pr}).outputs[2], 2.2)), .56, .66); c = pm.mix(pm.math('MULTIPLY', f, .22), c, (.60, .54, .46), 'MULTIPLY'); c = pm.mix(pm.math('MULTIPLY', gras, .48), c, (.78, .56, .30), 'MULTIPLY'); c = pm.mix(pm.math('MULTIPLY', pm.creux(.010), .5), c, (.20, .13, .09)); pap = famille(pm.fin(c, pm.math('MULTIPLY_ADD', gras, -.32, .70), 0, pm.relief(f, .0003, .6), sss=.25), 'papier')
    n, m_ = 420, 120; a = np.tile(np.arange(n) * TAU / n, m_); t = np.repeat(np.linspace(0, 1, m_), n); bord = 1 + .05 * np.sin(a * 5 + 1) + .035 * np.sin(a * 11); r = (.20 + .80 * np.minimum(1, t * 2.6) ** .5); fl = .020 * np.maximum(0, t - .55) ** 1.2 * 4; V = np.stack([np.cos(a) * (.113 * r + fl * bord), np.sin(a) * (.071 * r + fl * bord * .8), -.103 + t * .128 + .030 * t * np.sin(a * 2 + .6) + .012 * t * np.sin(a * 7)], 1)
    from scipy.spatial import cKDTree      # le papier froissé : des facettes et des arêtes, comme une vraie feuille
    nn = np.stack([np.cos(a), np.sin(a) * 1.6, 0 * a], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; s_ = np.stack([np.cos(a) * .080, np.sin(a) * .080, t * .125], 1)
    for nb, am, gr in ((70, .0050, 1), (330, .0021, 2)): rg = np.random.default_rng(gr); b = rg.uniform(0, TAU, nb); c_ = np.stack([np.cos(b) * .080, np.sin(b) * .080, rg.uniform(0, .125, nb)], 1); hh = rg.normal(0, 1, nb); q, ix = cKDTree(c_).query(s_, 3); w = 1 / (q + 1e-4) ** 3; V = V + nn * (am * (.3 + .7 * t) * ((w * hh[ix]).sum(1) / w.sum(1)))[:, None]
    F_ = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n)]; o = maille('papier', V, F_ + [tuple(range(n))[::-1]], pap, repere=np.stack([a * .08, 0 * a, t * .125], 1), angle=65, alea=.5); me = o.data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); i_, j_ = li % n, li // n; ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); i_ = i_.astype(float); q = i_[:4 * (m_ - 1) * n].reshape(-1, 4); q[(q.max(1) - q.min(1)) > n / 2] = np.where(q[(q.max(1) - q.min(1)) > n / 2] < n / 2, q[(q.max(1) - q.min(1)) > n / 2] + n, q[(q.max(1) - q.min(1)) > n / 2]); i_[:4 * (m_ - 1) * n] = q.ravel(); me.uv_layers.new(name='image').data.foreach_set('uv', np.stack([i_ / n * 3, j_ / m_ * 1.5], 1).astype(np.float32).ravel()); ti.extension = 'REPEAT'; q = o.modifiers.new('e', 'SOLIDIFY'); q.thickness = .0005; q.offset = 1; AR._cuit(o)
    for o in A.PIECES: place(o, (0, 0, .101))


def modele_doux(nom, lo, hi, h, cible, res):
    """Comme blend.modele, mais les arêtes coupées net par le moteur (narines, bouche, bords d'habits) sont légèrement fondues : plus de dents de scie."""
    import maille as M, fast_simplification; from scipy.ndimage import gaussian_filter; import skimage.measure as K; mc = K.marching_cubes; K.marching_cubes = lambda V, *a, **k: mc(gaussian_filter(V, 1.25), *a, **k)
    try: v, f = M.surface(lo, hi, h)
    finally: K.marching_cubes = mc
    e = h * .5
    def recaler(v, f):
        p, n, _ = M.projeter(v, e, 6, 4 * e); nm = Q.normales(v, f); d_ = np.linalg.norm(p - v, axis=1); k = np.clip(1.6 - d_ / (h * .30), 0, 1) * np.clip(((n * nm).sum(1) - .80) / .12, 0, 1); W = Q.voisins(len(v), f); k = np.minimum(k, W @ k); return v + (p - v) * k[:, None], W
    v = v.astype(float); v, W = recaler(v, f)
    for _ in range(3): v = v + .5 * (W @ v - v); v = v - .52 * (W @ v - v)
    v, f = M.alleger(v, f, cible, e, proj=False); v = v.astype(float); f = f[:, [0, 1, 2]]; nl = Q.normales(v, f); u, inv = np.unique(np.round(v, 6), axis=0, return_inverse=True); v2, f2, uv = M.deplier(v, f, res); from scipy.spatial import cKDTree; n = nl[cKDTree(v).query(v2)[1]]; me = L.maillage(nom, v2, f2, uv, n); me.validate(clean_customdata=False); ta = L.tangentes(me); mat = M.matiere; pr = M.projeter
    T = peindre_doux(v2, f2, uv, res, e, ta); me.materials.append(L.matiere_tex(nom, T, res)); o = L.lier(bpy.data.objects.new(nom, me)); return o, v2, f2, T
def fondre(P, o, k):
    """Près d'une arête fondue, la couleur du moteur saute d'un côté à l'autre : on y met la moyenne des points sûrs voisins."""
    from scipy.spatial import cKDTree
    am = np.nonzero(k < .97)[0]; su = np.nonzero(k >= .97)[0]
    if not len(am): return o
    su = su[np.random.default_rng(1).random(len(su)) < min(1, 3e6 / len(su))]; d, i = cKDTree(P[su]).query(P[am], 24, workers=-1); w = 1 / (d + 4e-4) ** 2; o = o.copy(); o[am] = (o[su[i]] * w[..., None]).sum(1) / w.sum(1)[:, None]; return o
def narines(P, o, nr):
    """Le bord des narines : la couleur passe de la peau au sombre sur deux millimètres, sans rayures."""
    from scipy.spatial import cKDTree
    if nr.sum() < 50: return o
    q = P[nr]; q = q[np.random.default_rng(2).permutation(len(q))[:3000]]; pr = np.nonzero((np.abs(P - q.mean(0)) < np.abs(q - q.mean(0)).max(0) + .02).all(1))[0]; d, _ = cKDTree(q).query(P[pr], distance_upper_bound=.02, workers=-1); pr = pr[np.isfinite(d)]; g = np.random.default_rng(3); su = pr[g.random(len(pr)) < min(1, 90000 / len(pr))]; d, i = cKDTree(P[su]).query(P[pr], 48, workers=-1); w = np.exp(-(d / .0016) ** 2) + 1e-6; r = o.copy(); r[pr] = (o[su[i]] * w[..., None]).sum(1) / w.sum(1)[:, None]; return r
def nets(v, f, uv, res, plein, P, n, o, N_, Ta, B, k, e):
    """Les limites de couleur (revers, bandes, joues) : lues en vingt points par point de texture, donc sans escalier, et un relief de couture le long des habits."""
    import maille as M; from scipy.ndimage import maximum_filter, minimum_filter
    q = v[f]; a3 = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum(); w = uv[f]; d1, d2 = w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]; a2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum(); tx = np.sqrt(a3 / a2) / res; g = np.zeros((res, res), np.float32); g[plein] = np.sqrt(np.clip(o[:, :3], 0, 1)).mean(1) + .3 * np.sqrt(np.clip(o[:, 0], 0, 1)); g[~plein] = np.nan
    v1 = np.where(np.isnan(g), -9, g); v2 = np.where(np.isnan(g), 9, g); R = .0024; m = max(1, int(np.ceil(R / tx))); bord = (maximum_filter(v1, 2 * m + 1) - minimum_filter(v2, 2 * m + 1))[plein] > .05; ix = np.nonzero(bord & (k > .97))[0]; print('   bords', len(ix), 'sur', len(P), 'texel %.2f mm' % (tx * 1000), flush=True)
    if not len(ix): return o, n
    an = np.arange(20) * 2.39996; ra = np.sqrt((np.arange(20) + .5) / 20); S = np.zeros((len(ix), 9), np.float32); G = np.zeros((len(ix), 3), np.float32); Z = 0
    for i in range(20):      # d'abord le dedans du point de texture, pour la couleur
        p = P[ix] + (Ta[ix] * np.cos(an[i]) + B[ix] * np.sin(an[i])) * ra[i] * tx * .85; p, nn, _ = M.projeter(p, e, 3, 5 * e); S += M.matiere(p, nn) / 20
    hab = o[ix, 5] < .5; h0 = np.sqrt(np.clip(S[:, :3], 0, 1)).mean(1)
    for i in range(20):      # puis plus large, pour la pente de la couture
        t = Ta[ix] * np.cos(an[i]) + B[ix] * np.sin(an[i]); p, nn, _ = M.projeter(P[ix] + t * ra[i] * R, e, 3, 5 * e); c = np.sqrt(np.clip(M.matiere(p, nn)[:, :3], 0, 1)).mean(1); G += t * np.tanh((c - h0) * 14)[:, None] * ra[i] / 10
    o = o.copy(); n = n.copy(); o[ix] = S; d = np.linalg.norm(G, axis=1); n[ix] += G * (hab * .55)[:, None]; c = np.clip(np.abs(d) * .9, 0, .55) * hab; o[ix, :3] *= (1 - c * .45)[:, None]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; return o, n
def _suivre(o, arm, w):
    import maille as M
    for i, nom in enumerate(M.OS):
        g = o.vertex_groups.new(name=nom); x = np.nonzero(w[:, i] > .01)[0]
        for j in x: g.add([int(j)], float(w[j, i]), 'REPLACE')
    o.parent = arm; md = o.modifiers.new('Squelette', 'ARMATURE'); md.object = arm
OR_ = np.array((1.0, .70, .24))
def boutons(nom, arm, v, f, fam, s):
    """Les pastilles dorées peintes du moteur deviennent de vrais boutons : un dôme, un jonc, une couronne de grains."""
    import maille as M; from scipy.ndimage import label; pas = .0012 * s; x, y = np.meshgrid(np.arange(-.2 * s, .2 * s, pas), np.arange(.2 * s, .75 * s, pas)); p = np.stack([x.ravel(), y.ravel(), np.full(x.size, .65 * s)], 1).astype(np.float32)
    for _ in range(3): p, n, _m = M.projeter(p, .001, 40, 2.)
    mt = M.matiere(p, n); l, nb = label(((mt[:, 5] < .5) & (np.abs(mt[:, :3] - OR_).max(1) < .06) & (p[:, 2] > 0)).reshape(x.shape)); l = l.ravel(); V_, F_, N0 = [], [], 0; lieux = []; rayons = []
    for i in range(1, nb + 1):
        q = p[l == i]; m = q.mean(0); ra = np.linalg.norm(q - m, axis=1).max()
        if len(q) < 40 or ra > .036 * s: continue
        a, b, _ = M.projeter(m[None], .0015, 6, .02); lieux.append((a[0], b[0])); rayons.append(ra)
    R_ = float(np.median(rayons)) * 1.10 if rayons else .0165 * s; nr = 72; pro = R_ / .0165 * np.array([(0, .0052), (.2, .0051), (.45, .0046), (.60, .0038), (.66, .0026), (.72, .0030), (.80, .0047), (.90, .0050), (.97, .0040), (1, .0022), (.985, 0), (.95, -.002)]) * [.0165, 1]; from scipy.interpolate import interp1d; u = np.linspace(0, 1, 40); pro = interp1d(np.linspace(0, 1, len(pro)), pro, axis=0, kind='quadratic')(u); th = np.linspace(0, TAU, nr, False); X = []
    for i, (r_, z) in enumerate(pro): gr = .00075 * s * np.exp(-((r_ / R_ - .53) / .055) ** 2) * (np.cos(th * 18) * .5 + .5); r_ = max(r_, 1e-5); X.append(np.stack([r_ * np.cos(th), r_ * np.sin(th), z + gr], 1))
    X = np.concatenate(X); I = np.arange(39 * nr).reshape(39, nr); J = np.roll(I, -1, 1); FF = np.concatenate([np.stack([I, I + nr, J + nr], -1).reshape(-1, 3), np.stack([I, J + nr, J], -1).reshape(-1, 3)])
    for p, n in lieux: a = np.cross((0, 1, 0), n); a /= np.linalg.norm(a); b = np.cross(n, a); V_.append(p + X[:, :1] * a + X[:, 1:2] * b + X[:, 2:3] * n - n * .0006 * s); F_.append(FF + N0); N0 += len(X)
    if not V_: return []
    V_ = np.concatenate(V_); F_ = np.concatenate(F_); me = L.maillage(nom + '_boutons', V_, F_, np.tile(X[:, :2] / R_ * .5 + .5, (len(lieux), 1)), Q.normales(V_, F_)); d = me.uv_layers.new(name='detail'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); d.data.foreach_set('uv', np.tile(X[:, :2], (len(lieux), 1))[li].astype(np.float32).ravel()); m = L.matiere(nom + '_laiton', (.83, .55, .19), .24, 1.0); m['detail'] = 'metal'; m['force'] = .6; me.materials.append(m); o = L.lier(bpy.data.objects.new(me.name, me)); _suivre(o, arm, M.poids(V_)); print('   boutons', len(lieux), flush=True); return [o]
def meches(nom, arm, v, f, fam, coul, s, nombre=760, long=.105, larg=.021, boucle=1.0, graine=3):
    """La coupe en vraies mèches : chacune part du crâne, suit la tête, ondule et s'affine ; celles du front dépassent la ligne et la cachent."""
    import maille as M; g = np.random.default_rng(graine); q = v[f[fam == 4]]; ar = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); n0 = len(q); i = g.choice(n0, nombre * 14, p=ar / ar.sum()); a = np.sqrt(g.random(len(i)))[:, None]; b = g.random(len(i))[:, None]; p = q[i, 0] * (1 - a) + q[i, 1] * a * (1 - b) + q[i, 2] * a * b
    from scipy.spatial import cKDTree; gard = []; pris = np.zeros(len(p), bool); K = cKDTree(p); rr = np.sqrt(ar.sum() / 2 / nombre) * .80      # des racines espacées comme une vraie implantation
    for j in range(len(p)):
        if not pris[j]: gard.append(j); pris[K.query_ball_point(p[j], rr)] = True
    p = p[gard]; haut = v[f[fam == 4]].reshape(-1, 3); sm = np.array([.05 * s, haut[:, 1].max(), haut[:, 2].mean() - .03 * s]); NS = 15; h = long * s * g.uniform(.75, 1.25, len(p)); ph = g.uniform(0, TAU, len(p)); fr = g.uniform(.8, 1.25, len(p)); q, n, _ = M.projeter(p, .0015, 6, .03 * s); q = q - n * .003 * s; tour = g.normal(0, .35, len(p)); axe = []; nor = []
    for k in range(NS):
        axe.append(q); nor.append(n); d = q - sm; d[:, 1] -= .02 * s; d += np.array([.22, 0, .10]) * s * .5; d -= (d * n).sum(1)[:, None] * n; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; c = np.cross(n, d); t = k / (NS - 1); a_ = tour + boucle * 1.05 * np.sin(ph + t * TAU * 1.15 * fr); d = d * np.cos(a_)[:, None] + c * np.sin(a_)[:, None]; x = q + d * (h / (NS - 1))[:, None]; y, n2, _ = M.projeter(x, .0015, 8, .06 * s); lift = (.004 + .013 * np.sin(PI * min(1, (k + 1) / (NS - 1) * .92)) * (1 + .5 * np.sin(ph * 3))) * s; n = n + (n2 - n) * .6; n /= np.linalg.norm(n, axis=1)[:, None]; q = y + n * lift[:, None]
    from scipy.interpolate import CubicSpline; u_ = np.linspace(0, 1, NS); NS = 24; A3, N3 = (CubicSpline(u_, np.stack(x, 1), axis=1)(np.linspace(0, 1, NS)) for x in (axe, nor)); A3[:, 1:-1] = A3[:, 1:-1] * .5 + (A3[:, 2:] + A3[:, :-2]) * .25; T_ = np.gradient(A3, axis=1); T_ /= np.linalg.norm(T_, axis=2)[..., None] + 1e-9; S_ = np.cross(N3, T_); S_ /= np.linalg.norm(S_, axis=2)[..., None] + 1e-9; N3 = np.cross(T_, S_); NC = 10; th = np.linspace(0, TAU, NC, False); t = np.linspace(0, 1, NS); w = larg * s * .5 * (np.clip(t / .12, 0, 1) ** .5 * .35 + .65) * np.clip((1 - t) / .55, 0, 1) ** .62 + .0004; sil = 1 + .13 * np.cos(th * 3 + 1)
    V_ = A3[:, :, None] + S_[:, :, None] * (w[None, :, None] * np.cos(th) * sil)[..., None] + N3[:, :, None] * (w[None, :, None] * .48 * np.sin(th) * sil)[..., None]; nm = len(p); I = np.arange(NS * NC).reshape(NS, NC); J = np.roll(I, -1, 1); a, b, c, d = I[:-1], J[:-1], J[1:], I[1:]; FF = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]); F_ = (FF[None] + (np.arange(nm) * NS * NC)[:, None, None]).reshape(-1, 3); V_ = V_.reshape(-1, 3); nn = Q.normales(V_, F_); sg = np.sign(((V_ - np.repeat(A3.reshape(-1, 3), NC, 0)) * nn).sum(1).mean()); F_ = F_ if sg > 0 else F_[:, ::-1]; nn = nn * sg
    te = g.integers(0, 8, nm); U = np.stack([np.repeat((te + .5) / 8, NS * NC), np.tile(np.repeat(t, NC), nm)], 1); me = L.maillage(nom + '_meches', V_, F_, U, nn); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); D = np.stack([np.repeat(h[:, None] * t, NC, 1).ravel() + np.repeat(g.random(nm), NS * NC), np.tile(np.abs(np.linspace(-1, 1, NC)) * larg * s * 1.1, nm * NS) + np.repeat(g.random(nm), NS * NC)], 1); me.uv_layers.new(name='detail').data.foreach_set('uv', D[li].astype(np.float32).ravel())
    yy = np.linspace(1, 0, 256)[:, None, None]; co = np.asarray(coul) * 1.0; im = co * (.50 + 1.15 * yy ** 1.4) * np.linspace(.78, 1.35, 8)[g.permutation(8)][None, :, None] * (1 + yy * np.array([.14, .03, -.06])); im = np.repeat(np.clip(M.srgb(im) * 255 + .5, 0, 255).astype(np.uint8), 8, 1); m = L.matiere(nom + '_meches', (1, 1, 1), .40); x = m.node_tree.nodes.new('ShaderNodeTexImage'); x.image = L.image(nom + '_teintes', im, True, 95); x.extension = 'EXTEND'; m.node_tree.links.new(x.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); m['detail'] = 'poil'; m['force'] = 1.0; me.materials.append(m); o = L.lier(bpy.data.objects.new(me.name, me)); W_ = np.zeros((len(V_), len(M.OS))); o.parent = arm; gr = o.vertex_groups.new(name=M.OS[3]); gr.add(list(range(len(V_))), 1.0, 'REPLACE'); md = o.modifiers.new('Squelette', 'ARMATURE'); md.object = arm; print('   mèches', nm, len(F_), flush=True); return [o]
def peindre_doux(v, f, uv, res, e, ta):
    import maille as M; tr, bar = M.trame(f, uv, res); ok = tr >= 0; t = tr[ok]; b = np.c_[1 - bar[ok].sum(1), bar[ok]].astype(np.float32)[:, :, None]; P = (v[f[t]].astype(np.float32) * b).sum(1); p, n, m = M.projeter(P, e, 6, 5 * e); o = M.matiere(p, n); plein = ok.reshape(res, res); tan, nor = ta; N_ = (nor[t] * b).sum(1); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9; Ta = (tan[t, :, :3] * b).sum(1); Ta /= np.linalg.norm(Ta, axis=1)[:, None] + 1e-9; B = np.cross(N_, Ta) * tan[t, 0, 3:4]; k = np.clip(((n * N_).sum(1) - .86) / .10, 0, 1)[:, None] * np.clip(1.5 - np.linalg.norm(p - P, axis=1) / e, 0, 1)[:, None]; n = N_ + (n - N_) * k; nr = np.abs(o[:, :3] - (.26, .04, .06)).max(1) < .035; k = k * ~nr[:, None]; n = N_ + (n - N_) * k; o = narines(P, fondre(P, o, np.where(nr, 1, k[:, 0])), nr); o, n = nets(v, f, uv, res, plein, P, n, o, N_, Ta, B, k[:, 0], e); nt = np.stack([(n * Ta).sum(1), (n * B).sum(1), (n * N_).sum(1)], 1); nt /= np.linalg.norm(nt, axis=1)[:, None] + 1e-9
    def im(x, vide): a = np.empty((res, res, x.shape[1]), np.uint8); a[:] = vide; a[plein] = np.clip(x * 255 + .5, 0, 255).astype(np.uint8); return M.etaler(a, plein)[::-1]
    return dict(couleur=im(M.srgb(o[:, :3]), 128), matiere=im(o[:, [5, 3, 4]], 128), relief=im(nt * .5 + .5, 128))


def citoyen(dos, nom, res=4096, brouillon=False):
    """Un citoyen du moteur, repris plus finement : quatre fois plus de points, 4096, et la peau, le tissu, le métal séparés pour le détail."""
    import personnages as PS, maille as M, json
    tab, i = next((t, k) for n, t, k in PS.LISTE if n == nom); F = np.float32; L.vider(); M.C.pont_cz(tab, i, int(tab == 2)); inf = np.empty(5, F); M.C.pont_info(M.ptr(inf)); s = float(inf[0]); arm, rep = L.squelette(nom, s); bo = np.array((-.80, -.03, -.62, .80, 1.90, .62)) * s; bo[1] = -.03
    o, v, f, T = modele_doux(nom + '_corps', bo[:3], bo[3:], (.0036 if brouillon else .0026) * s, 70000 if brouillon else 120000, 2048 if brouillon else res); c = v[f].mean(1); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; mt = M.matiere(M.projeter(c, .0008, 6, .01)[0], n); fam = np.where(mt[:, 5] > .5, 0, np.where(mt[:, 4] > .5, 1, np.where(mt[:, 3] < .32, 2, 3))); tete = M.os_()[3]; hv = c[:, 1] > tete[0, 1] + .30 * s * .5; nar = np.abs(mt[:, :3] - (.26, .04, .06)).max(1) < .035; fam = np.where((fam > 1) & hv & (mt[:, :3].max(1) < .75) & ~nar, 4, np.where(nar, 0, fam))
    me = o.data; a = me.attributes.new('repere', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', L.B(v).astype(F).ravel()); Q.second_depliage(me); cr = np.array([0, v[:, 1].max(), tete[0, 2]]); ho = tete[0] + [0, .20 * s, 0]; w = v[f] - ho; ra = np.linalg.norm(w, axis=2); th = np.arccos(np.clip(w[..., 1] / ra, -1, 1)); az = np.arctan2(w[..., 0], w[..., 2]); az = np.where(az - az[:, :1] > PI, az - TAU, np.where(az - az[:, :1] < -PI, az + TAU, az)); du = np.empty(len(me.loops) * 2, F); me.uv_layers['detail'].data.foreach_get('uv', du); du = du.reshape(-1, 3, 2); du[fam == 4] = (np.stack([th * .3 * s, az * .3 * s * .75], -1))[fam == 4]; me.uv_layers['detail'].data.foreach_set('uv', du.ravel()); me.attributes.remove(me.attributes['repere']); T = {k: x for k, x in T.items() if k in ('couleur', 'matiere', 'relief')}
    T['matiere'] = T['matiere'].copy(); T['matiere'][..., 0] = 255; I = {k: L.image(f'{nom}_{k}', x if k != 'matiere' else np.asarray(Image.fromarray(x).resize((x.shape[1] // 2,) * 2, Image.LANCZOS)), k == 'couleur', 90) for k, x in T.items()}; me.materials.clear(); [me.materials.append(Q.matiere_loupe(f'{nom}_{k}', I, k, e, p)) for k, e, p in (('peau', .55, .35), ('metal', .6, 0), ('lisse', 1, 0), ('tissu', .8, 0), ('poil', 1, 0))]; me.polygons.foreach_set('material_index', fam.astype(np.int32)); L.peau(o, arm, v, f); L.TAILLE_OEIL = 2048; L.visage(nom, arm); boutons(nom, arm, v, f, fam, s); (fam == 4).sum() > 200 and meches(nom, arm, v, f, fam, np.median(mt[fam == 4, :3], 0), s); t = lambda n: np.arange(n + 1) / n; act = []
    def mv(*a): act.append(dict(nom=a[0], images=len(a[3]))); L.mouvement(arm, rep, *a)
    mv('attente', 0, i % 5, t(100)); mv('marche', 1, 0, t(25)); mv('salut', 2, 0, t(75)); mv('garde_a_vous', 3, 0, t(60)); mv('trinque', 4, 0, t(60)); mv('danse', 5, i % 8, t(66)); L.repos(arm); arm['porkonia'] = nom; p = f'{dos}/personnages/{nom}.glb'; ko = L.exporter(p); os.makedirs(dos + '/fiches', exist_ok=True)
    json.dump(dict(nom=nom, categorie='personnages', fichier=f'personnages/{nom}.glb', triangles=len(f), hauteur=round(float(v[:, 1].max()), 2), octets=ko, actions=act, finition='loupe', visage=['regard_gauche', 'regard_droite', 'regard_haut', 'regard_bas', 'mi_clos', 'fermes', 'contents', 'parle', 'ouverte', 'rond']), open(f'{dos}/fiches/{nom}.json', 'w'), ensure_ascii=False); print('FAIT', nom, len(f), round(ko / 1e6, 2), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'citoyen': citoyen(sys.argv[2], sys.argv[3], brouillon=bool(os.environ.get('BROUILLON')))
