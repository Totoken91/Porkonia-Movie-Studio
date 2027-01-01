"""Les six pièces témoins de la finition « loupe ». python temoins.py dossier noms...   (BROUILLON=1 : textures de 2048)"""
import sys, os, math, numpy as np, bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import atelier as A, blend as L, loupe as Q
from atelier import planche, tour, tube, courbe, sphere, forme, contour, maille, place, smin, ellipse, capsule, N, TAU
from loupe import sculpter, famille, bois, metal, matiere
PI = math.pi; LISTE = {}; POL = '/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def asset(nom, cat, quoi, res=4096, **k):
    def d(f): LISTE[nom] = (f, cat, quoi, res, k); return f
    return d
def tourner(o, p0, p1):      # une pièce tournée autour de z, couchée de p0 vers p1
    d = Vector(p1) - Vector(p0); o.data.transform(Matrix.Translation(p0) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o
def pate(p, k, g): return A._bruit(p, k, g)


@asset('tabouret', 'taverne', 'tabouret à trois pieds tournés, assise creusée par des années de service', dao=.09)
def _():
    H = .345; T = .034; b = bois('chene', cire=.9, cernes=((.045, -.040, .037), (-.052, .030, .037))); b2 = bois('chene', cire=.75); g = A.R; pieds = []
    for i in range(3): a = i * TAU / 3 + .5; pieds.append((np.array([math.cos(a) * .092, math.sin(a) * .092, H - .0050]), np.array([math.cos(a) * .168, math.sin(a) * .168, 0]), a))
    o = tour('assise', [(0, 0), (.148, 0, 'v'), (.166, .006), (.1735, .017), (.170, .027), (.160, .0335), (.150, .034), (0, .034)], b, (0, 0, 0), n=180, lis=5, fil=False)
    def d(v, n, r):
        q = np.hypot(v[:, 0], v[:, 1]); haut = np.clip(n[:, 2], 0, 1) ** 2; sel = haut * (-.0085 * np.clip(1 - (q / .150) ** 2, 0, 1) ** .8 - .0020 * np.exp(-((q - .128) / .0022) ** 2) - .0016 * np.exp(-((q - .121) / .0014) ** 2)); bord = (1 - haut) * -.0016 * np.exp(-((v[:, 2] - .017) / .0013) ** 2)
        coups = 0
        for k in range(26):
            a, u = g.uniform(0, TAU), g.uniform(.02, .166); c = np.array([math.cos(a) * u, math.sin(a) * u]); w = g.uniform(.002, .006); t = g.uniform(0, PI); e = (v[:, :2] - c) @ np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); coups = coups - g.uniform(.0003, .0011) * np.exp(-(e[:, 0] / w) ** 2 - (e[:, 1] / (w * g.uniform(.25, .9))) ** 2)
        return sel + bord + haut * coups + .00025 * pate(v * [.3, 1, 1], 60, 5) - .0004 * np.abs(np.sin(q * 900)) * (n[:, 2] < -.5)
    sculpter(o, .0011, 60000, use=.0012, f=d); place(o, (0, 0, H - T))
    for i, (p0, p1, a) in enumerate(pieds):
        l = float(np.linalg.norm(p1 - p0)); P = [(0, 0), (.0105, 0, 'v'), (.0120, .003), (.0132, .012), (.0128, .030), (.0168, .070), (.0178, .088), (.0135, .104, 'v'), (.0115, .106), (.0115, .109, 'v'), (.0185, .112), (.0205, .118), (.0185, .124, 'v'), (.0115, .127), (.0115, .130, 'v'), (.0140, .133), (.0180, .190), (.0215, .235), (.0205, .262), (.0165, l - .046), (.0150, l - .036, 'v'), (.0130, l - .0355), (.0125, l), (0, l)]
        o = tour('pied', P, b2, n=96, lis=6); sculpter(o, .0010, 26000, use=.0009, graine=i + 3, f=lambda v, n, r, i=i: .00012 * pate(v * [1, 1, .2], 120, i) - .00025 * (np.sin(v[:, 2] * TAU / .0032) > .93) * (v[:, 2] < .30)); tourner(o, p1, p0)
        w = planche('coin', (.0225, .0032, .010), bois('fonce', cire=.3), (0, 0, l - .0042), (0, 0, PI / 2 + .1 * i), .0004, .0002, seg=2); tourner(w, p1, p0)
        q0 = p1 + (p0 - p1) * (.118 / l); c1, c0, _a = pieds[(i + 1) % 3]; c0, c1 = c0, c1; h = .118 / l - .035 * (i - 1); z = lambda u, v_, k: v_ + (u - v_) * k; A0, A1 = z(p0, p1, h), z(c1, c0, h); D = A1 - A0; Lb = float(np.linalg.norm(D)); e = D / Lb; A0, A1 = A0 + e * .010, A1 - e * .010; Lb -= .020
        o = tour('barreau', [(0, 0), (.0062, 0, 'v'), (.0070, .012), (.0100, Lb * .34), (.0112, Lb * .455, 'v'), (.0095, Lb * .470), (.0125, Lb * .5), (.0095, Lb * .530), (.0112, Lb * .545, 'v'), (.0100, Lb * .66), (.0070, Lb - .012), (.0062, Lb, 'v'), (0, Lb)], b2, n=64, lis=6); sculpter(o, .0009, 12000, use=.0007, graine=i + 9, f=lambda v, n, r, i=i: .0001 * pate(v, 120, i + 5)); tourner(o, A0, A1)


def pochoir(nom, lignes, w=2048, h=2048):
    im = Image.new('L', (w, h), 255); d = ImageDraw.Draw(im)
    for t, y, s, arc in lignes:
        f = ImageFont.truetype(POL % 'Bold', s)
        if not arc: d.text((w / 2, y), t, font=f, fill=0, anchor='mm')
        else:
            tot = sum(d.textlength(c, font=f) for c in t) + s * .10 * (len(t) - 1); u = -tot / 2
            for c in t:
                lc = d.textlength(c, font=f); a = (u + lc / 2) / abs(arc); R = abs(arc); q = Image.new('L', (int(lc) + 40, s * 2), 0); ImageDraw.Draw(q).text(((int(lc) + 40) / 2, s), c, font=f, fill=255, anchor='mm'); s_ = 1 if arc > 0 else -1; q = q.rotate(-math.degrees(a) * s_, expand=True, resample=Image.BICUBIC); cx = w / 2 + math.sin(a) * R; cy = h / 2 - s_ * math.cos(a) * R; im.paste(0, (int(cx - q.width / 2), int(cy - q.height / 2)), q); u += lc + s * .10
    p = os.path.join(L.TMP, nom + '.png'); im.filter(ImageFilter.GaussianBlur(2.2)).convert('RGB').save(p, compress_level=1); return p
def uv_image(o, f):      # une image posée d'après les coordonnées des points
    me = o.data; v, _ = Q.tableau(me); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); me.uv_layers.new(name='image').data.foreach_set('uv', f(v)[li].astype(np.float32).ravel())


@asset('tonneau-en-perce', 'taverne', 'tonneau de Douzi Ambrée couché sur son chantier, douves de chêne, cercles rivetés, robinet de laiton', dao=.12)
def _():
    R0, R1, HT = .232, .285, .74; b = bois('chene', cire=.25, sale=1.0); fe = metal('fer', rouille=.75); g = A.R; n = 20; rz = lambda z: R0 + (R1 - R0) * (1 - (2 * z / HT - 1) ** 2); deb = len(A.PIECES); la = np.array([g.uniform(.8, 1.25) for _ in range(n)]); la = np.r_[0, np.cumsum(la)] * TAU / la.sum()
    EP = .024
    for i in range(n):
        a0, a1 = la[i] + .0004 / R1, la[i + 1] - .0004 / R1; zs = np.linspace(0, HT, 46); m = 12; an = np.linspace(a0, a1, m); v, rp = [], []; dz = g.uniform(-.0012, .0012); dr = g.uniform(-.0007, .0007)
        for z in zs:
            bi = .010 * np.clip(1 - np.minimum(z, HT - z) / .012, 0, 1)      # le chanfrein du jable
            for q_ in (0, 1):
                for a in (an if q_ == 0 else an[::-1]): q = rz(z) + dr - (EP - bi if q_ else 0) - (.0012 * max(0, 1 - min(a - a0, a1 - a) * R1 / .0025) if q_ == 0 else 0); v.append((q * math.cos(a), q * math.sin(a), z + dz)); rp.append((z, (a - a0) * R1, q - R1))
        k = 2 * m; f = [(j * k + c, j * k + (c + 1) % k, (j + 1) * k + (c + 1) % k, (j + 1) * k + c) for j in range(45) for c in range(k)] + [tuple(range(k))[::-1], tuple(45 * k + c for c in range(k))]; o = maille('douve', v, f, b, repere=np.array(rp), angle=50)
        sculpter(o, .0019, 6500, lis=1, use=.0011, grain=38, graine=i, f=lambda v, n_, r, i=i: .00022 * pate(r * [.12, 1.4, 1], 150, i) + .00035 * pate(r, 26, i + 40) + .0007)
    im = pochoir('fond', [('DOUZI', 860, 330, 0), ('AMBRÉE', 1170, 235, 0), ('BRASSEFORT', 0, 118, 830), ('CUVÉE DU PORC · 50 L', 0, 96, -820)]); bf = bois('chene', cire=.25, sale=1.0, encre=(im, .95)); r = R0 - .018; xs = [-r, -.60 * r, -.17 * r, .26 * r, .66 * r, r]
    for s, z, mt in ((0, .026, b), (1, HT - .026, bf)):
        for j, (u0, u1) in enumerate(zip(xs, xs[1:])):
            t = np.linspace(u0 + .0007, u1 - .0007, 26); h = np.sqrt(np.maximum(r * r - t * t, 1e-7)); o = contour('fond', np.r_[np.stack([t, -h], 1), np.stack([t, h], 1)[::-1]], .018, mt, (0, 0, 0), ar=.0015, fil='z', seg=3); sculpter(o, .0021, 9000, lis=1, use=.0010, graine=70 + j, f=lambda v, n_, r_, j=j: .0005 + .0002 * pate(v * [1.4, 1, .12], 150, j + 20) + .0003 * pate(v, 26, j)); o.data.transform(Matrix.Rotation(PI / 2, 4, 'X'))
            if s: uv_image(o, lambda v: np.stack([.5 - v[:, 0] / (2 * r), .5 - v[:, 1] / (2 * r)], 1))
            place(o, (0, 0, z))
    for ci, (z, w) in enumerate(((.022, .020), (.120, .0175), (.235, .0165), (HT - .235, .0165), (HT - .120, .0175), (HT - .022, .020))):
        na = 240; a = np.linspace(-.075, TAU + .075, na); a00 = 1.9 + ci * .5; prof = [(-1, .0004), (-.985, .0026), (-.93, .0033), (-.5, .0034), (0, .0034), (.5, .0034), (.93, .0033), (.985, .0026), (1, .0004)]; v = []; rp = []; np_ = len(prof)
        for i, da in enumerate(a):
            up = .0032 * float(np.clip((da - (TAU - .078)) / .03, 0, 1))      # le recouvrement riveté
            for y_, e in prof: zz = z + y_ * w; v.append(((rz(min(max(zz, 0), HT)) + e + up) * math.cos(da + a00), (rz(min(max(zz, 0), HT)) + e + up) * math.sin(da + a00), zz + .0006 * math.sin(da * 5 + ci))); rp.append((da * R1, y_ * w, e))
        o = maille('cercle', v, [(i * np_ + c, (i + 1) * np_ + c, (i + 1) * np_ + c + 1, i * np_ + c + 1) for i in range(na - 1) for c in range(np_ - 1)] + [tuple(range(np_))[::-1], tuple((na - 1) * np_ + c for c in range(np_))], fe, repere=np.array(rp), angle=35); q = np.array([x.co[:] for x in o.data.vertices]); q *= (1 + .0011 * pate(q, 60, ci) / .28 * .3)[:, None]; o.data.vertices.foreach_set('co', q.astype(np.float32).ravel())
        for da in (-.035, .035):
            for dz in (-.45 * w, .45 * w): x = a00 + da; q = rz(z) + .0062; tour('rivet', [(0, .0032), (.0022, .0030), (.0042, .0018), (.0052, 0), (.0050, -.002)][::-1], fe, (q * math.cos(x), q * math.sin(x), z + dz), (0, PI / 2, x), n=28, lis=4)
    lg = matiere('liege', (.46, .29, .15), (.30, .17, .08), .85, 'croute', 160, .0012); jute = matiere('jute', (.42, .32, .19), (.27, .19, .10), .92, 'tissu', 300, .0006); o = tour('bonde', [(0, 0), (.0245, 0, 'v'), (.0225, .018), (.021, .022), (.018, .0235), (0, .023)], lg, n=64, lis=5); sculpter(o, .0010, 9000, use=.0025, grain=90, f=lambda v, n_, r: -.0016 * np.clip(pate(v, 260, 3) - .9, 0, 1)); place(o, (0, -R1 + .010, HT / 2), (PI / 2, 0, 0)); o = tour('linge', [(.0255, 0), (.030, .001), (.031, .004), (.0275, .007), (.0245, .006)], jute, n=120, lis=4, deforme=lambda v: v * (1 + .10 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 17 + 3 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3)))[:, None]); place(o, (0, -R1 - .001, HT / 2), (PI / 2, 0, 0))
    for o in A.PIECES[deb:]: place(o, (0, 0, 0), (0, 0, PI))      # la bonde en haut une fois couché
    for o in A.PIECES[deb:]: place(o, (0, .37, .392), (PI / 2, 0, 0))
    bo = bois('fonce', cire=.2)
    for y in (-.205, .205):
        t = np.linspace(-.90, .90, 40); rr = R1 + .0015 - .004; q = np.r_[[(-.300, 0), (-.300, .150), (-.285, .172)], np.stack([rr * np.sin(t), .392 - rr * np.cos(t)], 1), [(.285, .172), (.300, .150), (.300, 0), (.120, 0), (.095, .022), (-.095, .022), (-.120, 0)]]; o = contour('berceau', q[::-1], .062, bo, (0, 0, 0), ar=.004, seg=3); sculpter(o, .0026, 16000, use=.0026, grain=30, graine=int(y * 100) + 60, f=lambda v, n_, r: .0004 * pate(v * [.12, 1, 1.2], 110, 4) + .0005 * pate(v, 24, 5)); place(o, (0, y, 0))
    for x in (-.215, .215): o = planche('longeron', (.62, .056, .052), bo, ar=.004, jeu=0); sculpter(o, .0024, 12000, use=.0026, grain=30, graine=int(x * 90) + 50, f=lambda v, n_, r: .0004 * pate(v * [.12, 1, 1], 110, 6)); place(o, (x, 0, .056), (0, 0, PI / 2))
    for x in (-.215, .215):
        for y in (-.205, .205): tour('cheville', [(0, 0), (.0085, 0, 'v'), (.0082, .004), (.006, .0055), (0, .0058)], bois('clair', cire=.2), (x, y - .0305, .056), (PI / 2, 0, 0), n=40, lis=4)
    # le robinet : laiton tourné, clé en trèfle, un peu de vert-de-gris et une goutte
    c = metal('laiton', vert=.7); y = -.348; z = .212
    tour('nez', [(0, -.010), (.0235, -.010), (.0238, 0, 'v'), (.0225, .003), (.0165, .007), (.0140, .012), (.0132, .030, 'v'), (.0165, .031), (.0180, .034), (.0165, .037, 'v'), (.0132, .038), (.0130, .060, 'v'), (.0178, .063), (.0190, .068), (.0190, .092), (.0178, .097), (.0130, .100, 'v'), (.0120, .101), (.0118, .118), (.0135, .121, 'v'), (.0135, .126), (.0100, .1265)], c, (0, y, z), (PI / 2, 0, 0), 112, 7)
    P = courbe([(0, y - .122, z), (0, y - .137, z - .0005), (0, y - .150, z - .008), (0, y - .1545, z - .024), (0, y - .1545, z - .052)], 60); tube('bec', P, np.r_[np.linspace(.0112, .0090, 46), np.linspace(.0090, .0098, 14)], c, 56); tour('levre', [(.0060, 0), (.0104, 0), (.0116, .0018), (.0112, .0042), (.0098, .0050)], c, (0, y - .1545, z - .0545), n=80, lis=6); tour('dedans', [(0, .006), (.0062, .006), (.0062, 0)], matiere('noir', (.012, .008, .006), (.008, .005, .004), .7), (0, y - .1545, z - .0545), n=40, lis=2)
    tour('boisseau', [(.0125, .008), (.0128, .017), (.0150, .019), (.0155, .022), (.0140, .025, 'v'), (.0090, .026), (.0075, .031), (.0070, .040), (.0085, .044), (.0090, .047), (.0070, .050, 'v'), (0, .0505)], c, (0, y - .080, z), n=96, lis=6)
    def cle(p): x = np.abs(p[:, 0]); d2 = np.minimum(np.hypot(x - .0235, p[:, 2] - .010) - .0125, np.hypot(x, p[:, 2] - .022) - .0135); trou = np.minimum(np.hypot(x - .0235, p[:, 2] - .010) - .0062, np.hypot(x, p[:, 2] - .022) - .0068); d2 = smin(d2, np.maximum(x - .012, np.abs(p[:, 2] - .002) - .010), .010); d2 = np.maximum(d2, -trou); return np.hypot(np.maximum(d2 + .0022, 0), np.maximum(np.abs(p[:, 1]) - .0016, 0)) + np.minimum(np.maximum(d2 + .0022, np.abs(p[:, 1]) - .0016), 0) - .0022
    o = forme('cle', cle, (-.042, -.008, -.014), (.042, .008, .042), .0007, c, 22000); place(o, (0, y - .080, z + .054), (0, 0, .35)); tour('goutte', [(0, 0), (.0024, .0010), (.0030, .0032), (.0018, .0062), (.0004, .0088), (0, .0092)], matiere('biere', (.62, .24, .025), (.50, .16, .012), .04, sss=.6), (0, y - .1545, z - .0625), n=36, lis=6)


if __name__ == '__main__':
    import temoins as moi
    try: import temoins2
    except ImportError as e: print(e)
    dos = sys.argv[1]; br = os.environ.get('BROUILLON')
    for nom in sys.argv[2:]:
        f, cat, quoi, res, k = moi.LISTE[nom]
        try: A.neuf(len(nom) * 7 + 3); f(); Q.ranger(dos, nom, cat, quoi, 2048 if br else res, ech=2 if br else int(os.environ.get('ECH', 4)), **k)
        except Exception as x:
            import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
