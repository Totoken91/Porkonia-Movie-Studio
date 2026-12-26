"""Les objets du moteur maison qui étaient trop simples de près, remodelés de zéro : mêmes noms, mêmes tailles, mêmes couleurs, façade vers -y.   python serie.py dossier nom..."""
import math, numpy as np, bpy, bmesh, atelier as A, loupe as Q
from mathutils import Matrix, Vector
import blend as L, maille as M
from PIL import Image, ImageDraw
from atelier import planche, tour, tube, courbe, corde, sphere, forme, contour, texte, place, bois, metal, uni, pierre, verre, lueur, peinte, image_plane, smin, ellipse, capsule, N, TAU, une
from refaits import cannele
from pilote import sauver, F, clou, porcelet, saucisse, chair_saucisse
from refaits import couronne, rond, rect, volute, groin, globe
from arpagnon import blocs, axes, tuiles, faitiere, peint, toile, _auvent
PI = math.pi; C, S = math.cos, math.sin; LISTE = {}; ENLEVE = {}
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi); return f
    return d
BORD, CREME, OR = (.30, .012, .030), (.80, .75, .62), (1.0, .70, .27)

# ---------------------------------------------------------------- matières communes aux grands objets
def GM(*a, usure=None, **k):
    """Une matière de la loupe ; usure : la couleur mise à nu aux arêtes."""
    if usure: k['extra'] = lambda m, c, r, h: (m.mix(m.math('MULTIPLY', m.arete(.006), m.seuil(m.bruit(m.rep(), 9, 6, .65), .44, .58)), c, usure), r, h)
    return Q.matiere(*a, **k)
@une
def tole(nom, c, c2, rug=.35, met=0.0, pas=(1.6, 1.1), rivets=.12, sale=.6, joint=.004, usure=None):
    """Tôle assemblée par panneaux : joints en creux, rivets, coulures, éclats de peinture aux arêtes. pas : taille d'un panneau en mètres."""
    m = N(nom); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); g = m.bruit(p, 1.1, 6, .62); z = m.bruit(p, 7, 6, .62); f = m.bruit(p, 90, 4, .6); u, v = [m.math('DIVIDE', s.outputs[i], pas[k]) for i, k in ((0, 0), (2, 1))]
    fu, fv = m.math('FRACT', u), m.math('FRACT', v); du = m.math('MULTIPLY', m.math('MINIMUM', fu, m.math('SUBTRACT', 1.0, fu)), pas[0]); dv = m.math('MULTIPLY', m.math('MINIMUM', fv, m.math('SUBTRACT', 1.0, fv)), pas[1]); d = m.math('MINIMUM', du, dv); jt = m.seuil(d, joint, joint * .4)
    h = m.math('MULTIPLY', jt, -3.0)
    if rivets:
        e = m.math('SUBTRACT', m.math('FRACT', m.math('DIVIDE', s.outputs[2], rivets)), .5); e2 = m.math('SUBTRACT', m.math('FRACT', m.math('DIVIDE', s.outputs[0], rivets)), .5); k = joint * 5
        r1 = m.math('SQRT', m.math('ADD', m.math('POWER', m.math('MULTIPLY', e, rivets), 2), m.math('POWER', m.math('SUBTRACT', du, k), 2))); r2 = m.math('SQRT', m.math('ADD', m.math('POWER', m.math('MULTIPLY', e2, rivets), 2), m.math('POWER', m.math('SUBTRACT', dv, k), 2))); rv = m.math('MAXIMUM', m.seuil(r1, joint * 2.2, joint * 1.2), m.seuil(r2, joint * 2.2, joint * 1.2)); h = m.math('ADD', h, m.math('MULTIPLY', rv, 2.4))
    col = m.mix(m.seuil(m.math('ADD', m.math('MULTIPLY', g, .6), m.math('MULTIPLY', z, .4)), .36, .66), c, c2); coul = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((9, 9, .5)), 1, 5, .6), .50, .74), sale * .55); cr = m.creux(.06); cr2 = m.creux(.012); col = m.mix(coul, col, tuple(x * .30 for x in c2)); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .5), m.math('MULTIPLY', cr2, .4)), sale, clamp=True), col, tuple(x * .22 for x in c2)); col = m.mix(m.math('MULTIPLY', jt, .8), col, tuple(x * .15 for x in c2)); me = met; r = m.math('ADD', m.math('MULTIPLY_ADD', f, .14, rug - .07), m.math('MULTIPLY', coul, .35))
    if usure: q = m.math('MULTIPLY', m.arete(.006), m.seuil(z, .46, .58)); col = m.mix(q, col, usure); r = m.math('ADD', r, m.math('MULTIPLY', q, .15))
    h = m.math('ADD', h, m.math('MULTIPLY', f, .10)); return Q.famille(m.fin(col, r, me, m.relief(h, joint * .6, .9)), 'metal', .8)
@une
def pierre_t(nom, c, c2, ech=1.0, humide=.5, rug=.78):
    """Pierre de taille de monument : chaque bloc sa teinte, trous de coquille, traces de pluie, mousse noire dans les creux."""
    m = N(nom); p = m.rep(); al = m.alea(); g = m.bruit(p, 1.3 / ech, 6, .65); z = m.bruit(p, 9 / ech, 8, .66); f = m.bruit(p, 80 / ech, 6, .7); col = m.mix(m.seuil(m.math('ADD', m.math('MULTIPLY', g, .45), m.math('MULTIPLY', z, .55)), .34, .68), c, c2); col = m.mix(m.math('MULTIPLY', al, .30), col, tuple(x * y for x, y in zip(c, (.80, .72, .62)))); tr = m.seuil(m.bruit(p, 46 / ech, 3, .5), .66, .74); col = m.mix(m.math('MULTIPLY', tr, .65), col, tuple(x * .35 for x in c2)); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(m.rep((5 / ech, 5 / ech, .35 / ech)), 1, 5, .6), .52, .74), humide * .6), col, tuple(x * .40 for x in c2)); col = m.mix(m.math('MULTIPLY', m.arete(.012), .5), col, tuple(min(1, x * 1.25) for x in c)); cr, cr2 = m.creux(.12 * ech), m.creux(.025 * ech); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .5), m.math('MULTIPLY', cr2, .5)), .85, clamp=True), col, (.045, .042, .036))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', z, .9), m.math('MULTIPLY', f, .5)), m.math('MULTIPLY', tr, .8)); return Q.famille(m.fin(col, m.math('MULTIPLY_ADD', f, .18, rug - .09), 0.0, m.relief(h, .007 * ech, .8)), 'pierre', 1.0)
@une
def marbre(nom='marbre', c=(.74, .72, .68), v=(.30, .29, .30), ech=1.0, rug=.22):
    m = N(nom); p = m.rep(); w = m.bruit(p, 1.6 / ech, 8, .68, 1.6); w2 = m.bruit(p, 5.5 / ech, 7, .7, 1.2); ve = m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', w, .5)), .030, .0); ve2 = m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', w2, .5)), .020, .0); nu = m.bruit(p, 3 / ech, 5, .6); f = m.bruit(p, 120, 4, .6); col = m.mix(m.seuil(nu, .35, .7), c, tuple(x * .84 for x in c)); col = m.mix(m.math('MULTIPLY', ve, .62), col, v); col = m.mix(m.math('MULTIPLY', ve2, .35), col, v); cr, cr2 = m.creux(.05), m.creux(.012); col = m.mix(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', cr, .5), m.math('MULTIPLY', cr2, .5)), .65, clamp=True), col, tuple(x * .25 for x in v)); return Q.famille(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .10, rug - .05), m.math('MULTIPLY', cr, .25)), 0.0, m.relief(m.math('ADD', f, m.math('MULTIPLY', ve, -.4)), .0006, .6)), 'lisse', .9)
def rouille_vive(m, c, r, h):
    """Rouille piquée : une grande tache, cassée par un grain fin."""
    p = m.rep(); g = m.bruit(p, 7, 5, .6); f = m.bruit(p, 70, 7, .75); t = m.math('ADD', m.math('MULTIPLY', g, .62), m.math('MULTIPLY', f, .38)); k = m.math('MAXIMUM', m.seuil(t, .565, .60), m.math('MULTIPLY', m.arete(.004), m.seuil(f, .44, .56))); co = m.rampe(f, [(.35, (.05, .016, .008)), (.52, (.17, .055, .018)), (.68, (.36, .14, .045))])
    return m.mix(m.math('MULTIPLY', k, .9), c, co), m.math('ADD', r, m.math('MULTIPLY', k, .35)), m.math('ADD', h, m.math('MULTIPLY', m.math('MULTIPLY', k, f), .8))
def GI_(nom, c, c2, rug): return GM(nom, c, c2, rug, 'lisse', 60, .0003)
def lettrage(nom, t, cap, *a, **k):      # cap : la vraie hauteur des capitales, en mètres
    return texte(nom, t, cap / .5898, *a, **k)
def or_(rug=0): return metal('or')
def drap(nom, c, c2=None): return GM(nom, c, tuple(x * .86 for x in c), .78, 'tissu', 120, .0005, var=.03, force=1.0, creux=.5)
def epaissir(o, e):
    m = o.modifiers.new('e', 'SOLIDIFY'); m.thickness = e; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='e'); return o
def nappe(nom, f, nu, nv, mat, e=.0, uv=False, rep=None):
    """Une surface f(u, v) -> (x, y, z) sur une grille ; e : épaisseur."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = np.asarray(f(u.ravel(), v.ravel()), float); P = P if P.shape[-1] == 3 else P.T; q = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]; o = A.maille(nom, P, q, mat, repere=None if rep is None else rep(u.ravel(), v.ravel()), angle=60)
    if uv: lay = o.data.uv_layers.new(name='image'); idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); lay.data.foreach_set('uv', np.c_[u.ravel()[idx], v.ravel()[idx]].astype(np.float32).ravel())
    return epaissir(o, e) if e else o


# ---------------------------------------------------------------- petits objets
@asset('tonneau', 'taverne', 'tonneau debout : vingt douves sculptées, cercles de fer rivetés, fond au pochoir « DOUZI AMBRÉE »')
def _():
    import temoins; temoins.LISTE['tonneau-en-perce'][0]()
    for o in list(A.PIECES):
        if not o.name.startswith(('douve', 'fond', 'cercle', 'rivet', 'bonde', 'linge')): A.PIECES.remove(o); bpy.data.objects.remove(o)
        else: o['sorte'] = 'fini'; place(o, (0, -.37, -.392)); place(o, rot=(-PI / 2, 0, 0)); place(o, rot=(0, 0, PI))
    z = min(min(v.co.z for v in o.data.vertices) for o in A.PIECES); [place(o, (0, 0, -z)) for o in A.PIECES]


@asset('boule-a-facettes', 'scene', 'boule à facettes : plus de deux mille miroirs collés un à un, chaîne et platine de laiton')
def _():
    R = .548; c = np.array([0, 0, R]); mi = Q.famille(N('miroir').fin((.90, .91, .93), .035, 1.0), 'metal', .35); g = A.R
    al = N('miroirs teintés'); col = al.rampe(al.alea(), [(0, (.92, .93, .95)), (.80, (.90, .92, .95)), (.82, (.98, .55, .74)), (.87, (.55, .85, .97)), (.92, (.98, .80, .45)), (.97, (.66, .95, .72))]); al = Q.famille(al.fin(col, .04, 1.0), 'metal', .35); col.node.color_ramp.interpolation = 'CONSTANT'
    sphere('ame', R - .008, GM('colle', (.030, .030, .034), (.012, .012, .014), .7, 'lisse', 140, .0008), c, n=96); P, D, X = [], [], []; w = .034; nt = int(round(PI * R / w))
    for i in range(1, nt):
        th = -PI / 2 + i * PI / nt; r = R * C(th); k = max(3, int(TAU * r / w))
        for j in range(k): a = (j + .5 * (i % 2)) * TAU / k; n = np.array([C(a) * C(th), S(a) * C(th), S(th)]); P.append(c + n * (R + g.normal(0, .0006))); n = n + g.normal(0, .010, 3); n /= np.linalg.norm(n); D.append((TAU * r / k - .0022, w - .0022, .0032)); X.append(((-S(a), C(a), 0), n))
    blocs('miroirs', P, D, al, axes(np.array([x[0] for x in X]), np.array([x[1] for x in X])), ch=.0006)
    la = metal('laiton'); z = 2 * R; tour('platine', [(.085, -.012), (.086, -.004, 'v'), (.080, .004), (.040, .010), (.030, .016), (.026, .030, 'v'), (.030, .034), (.022, .044), (.012, .050), (0, .051)], la, (0, 0, z - .006), n=64)
    for i in range(3): a = i * TAU / 3; tour('vis', [(0, .006), (.006, .005), (.0075, 0)], la, (.060 * C(a), .060 * S(a), z + .003), n=16, lis=3)
    zz = z + .040; k = 0; tube('oeillet', [(.016 * C(t), 0, zz + .016 + .016 * S(t)) for t in np.linspace(0, TAU, 40)[:-1]], .0035, la, 14, True); zz += .030; ac = metal('acier')
    while zz < 1.700: t = np.linspace(0, TAU, 36)[:-1]; q = np.stack([.0105 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, 0 * t, .020 * np.sin(t)], 1); q = q if k % 2 else q[:, [1, 0, 2]]; tube('maillon', q + [0, 0, zz + .012], .0030, ac, 10, True); zz += .0335; k += 1


@asset('grill-a-saucisses', 'taverne', 'le grill du Bal : cuve de tôle, braises sous la grille, cinq saucisses marquées au feu')
def _():
    fe = GM('tole noire', (.032, .031, .033), (.012, .011, .011), .48, 'metal', 60, .0012, extra=rouille_vive); ac = metal('acier', rouille=.15); W, D, H = 1.60, .80, .80; g = A.R; e = .006
    q = lambda k, z: rect(W * k, D * k, .06, k=8); PR = [q(.90, 0), q(.93, 0), q(1, 0), q(1, 0)]; Z = (.46, .48, .78, .80); n = len(PR[0])
    for s, d in ((0, 0), (1, -e)): v = [(x * (1 - (e * 2 / W if s else 0)), y * (1 - (e * 2 / D if s else 0)), z + (e if s else 0)) for P, z in zip(PR, Z) for x, y in P]; A.maille('cuve', v, [((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) if not s else (i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n)) for i in range(3) for j in range(n)] + [tuple(range(n))[::-1] if not s else tuple(range(n))], fe, angle=40)
    tube('bord', [(x, y, .802) for x, y in rect(W + .006, D + .006, .063, k=10)], .011, ac, 14, True)
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = sx * (W / 2 - .13), sy * (D / 2 - .11); tube('pied', [(x + sx * .05, y + sy * .03, .012), (x, y, .50)], .021, fe, 20); tour('patin', [(0, 0), (.036, 0, 'v'), (.036, .008), (.024, .016), (.022, .04)], uni('caoutchouc', (.02, .02, .02), .8), (x + sx * .05, y + sy * .03, 0), n=28); [tour('boulon', [(0, .008), (.010, .007), (.011, 0)], ac, (x + dx, y - sy * -.0, .47), (0, 0, 0), n=6, lis=2) for dx in (0,)]
    for sy in (-1, 1): tube('longe', [(-W / 2 + .10, sy * (D / 2 - .095), .20), (W / 2 - .10, sy * (D / 2 - .095), .20)], .011, fe, 14)
    for sx in (-1, 1): tube('trav', [(sx * (W / 2 - .10), -D / 2 + .095, .20), (sx * (W / 2 - .10), D / 2 - .095, .20)], .011, fe, 14)
    for i in range(19): y = -D / 2 + .11 + i * (D - .22) / 18; tube('claie', [(-W / 2 + .10, y, .212), (W / 2 - .10, y, .212)], .0035, ac, 8)
    for s in (-1, 1): bo = bois('fonce'); tour('poignee', [(.012, -.15), (.017, -.13), (.019, 0), (.017, .13), (.012, .15)], bo, (s * (W / 2 + .062), 0, .70), (PI / 2, 0, 0), n=32); [tube('patte', courbe([(s * (W / 2 - .002), y, .70), (s * (W / 2 + .04), y, .70), (s * (W / 2 + .062), y * .93, .70)], 16), .008, ac, 12) for y in (-.165, .165)]
    planche('porte', (.36, .010, .13), fe, (0, -D / 2 * .975, .60), ar=.004, jeu=0); [tour('gond', [(0, -.022), (.009, -.022), (.009, .022), (0, .022)], ac, (x, -D / 2 * .975 - .008, .60), n=16, lis=2) for x in (-.18,)]; tube('loquet', courbe([(.13, -D / 2 * .975 - .004, .60), (.13, -D / 2 - .035, .60), (.13, -D / 2 - .040, .57)], 16), .006, ac, 12)
    # les braises : un vrai lit de charbons, rouges dans les fentes
    ch = GM('charbon', (.030, .026, .024), (.012, .010, .010), .9, 'pierre', 90, .0030, extra=lambda m, c, r, h: (m.mix(m.seuil(m.bruit(m.rep(), 24, 5, .6), .58, .72), c, (.34, .31, .29)), r, h)); br = lueur('braise', (1.0, .17, .025), 7.0); planche('lit', (W * .90, D * .88, .02), br, (0, 0, .655), ar=.004, jeu=0)
    P = [(x + g.normal(0, .010), y + g.normal(0, .010)) for x in np.arange(-W * .43, W * .44, .052) for y in np.arange(-D * .41, D * .42, .052)]
    for i, (x, y) in enumerate(P): s_ = int(g.integers(9999)); d = g.uniform(.020, .031, 3); sphere('charbon', 1, ch, (x, y, .672 + g.uniform(0, .018)), tuple(g.uniform(0, 6, 3)), 12, lambda v, d=d, s_=s_: v * d * (1 + .16 * A._bruit(v, 2.4, s_))[:, None])
    gr_ = GM('fonte de grille', (.040, .036, .034), (.014, .012, .011), .42, 'metal', 80, .0012, extra=rouille_vive)
    for i in range(19): y = -D / 2 + .040 + i * (D - .08) / 18; tube('barreau', [(-W / 2 + .02, y, .816), (W / 2 - .02, y, .816)], .0070, gr_, 14)
    for x in (-W / 2 + .06, -W / 6, W / 6, W / 2 - .06): tube('barreaux', [(x, -D / 2 + .02, .806), (x, D / 2 - .02, .806)], .0080, gr_, 14)
    for s in (-1, 1): tube('anse de grille', courbe([(s * (W / 2 - .06), -.10, .806), (s * (W / 2 - .06), -.085, .86), (s * (W / 2 - .06), 0, .875), (s * (W / 2 - .06), .085, .86), (s * (W / 2 - .06), .10, .806)], 30), .0065, gr_, 14)
    for s in (-1, 1):
        for i in range(23): x = (i - 11) * W * .92 / 22; sphere('rivet', (.0085, .0050, .0085), ac, (x, s * (D / 2 + .0005), .765), n=14)
        for i in range(11): y = (i - 5) * D * .88 / 10; sphere('rivet', (.0050, .0085, .0085), ac, (s * (W / 2 + .0005), y, .765), n=14)
    pe = N('saucisse grillée'); p = pe.rep(); z = pe.bruit(p, 30, 6, .65); f = pe.bruit(p, 160, 4, .6); sx_ = pe.n('ShaderNodeSeparateXYZ', {0: p}); band = pe.math('ABSOLUTE', pe.math('SUBTRACT', pe.math('FRACT', pe.math('MULTIPLY_ADD', sx_.outputs[1], 1 / .0296, 100.0)), .5)); mq = pe.math('MULTIPLY', pe.seuil(band, .17, .09), pe.seuil(sx_.outputs[2], .012, -.010)); mq2 = pe.math('MULTIPLY', pe.seuil(band, .15, .08), pe.seuil(sx_.outputs[2], .010, .028)); mq = pe.math('MAXIMUM', mq, mq2); col = pe.mix(pe.seuil(z, .32, .70), (.40, .115, .038), (.20, .045, .016)); col = pe.mix(pe.math('MULTIPLY', pe.seuil(f, .56, .68), .5), col, (.70, .34, .14)); col = pe.mix(pe.math('MULTIPLY', mq, .92), col, (.020, .010, .007)); pe = Q.famille(pe.fin(col, pe.math('ADD', pe.math('MULTIPLY_ADD', f, .2, .16), pe.math('MULTIPLY', mq, .4)), 0.0, pe.relief(pe.math('ADD', z, pe.math('MULTIPLY', mq, -.8)), .0016, .8), sss=.3), 'peau', 1.0)
    for i in range(5):
        x = (i - 2) * .27 + g.normal(0, .012); l = g.uniform(.24, .27); a = g.normal(0, .10); cb = g.uniform(.010, .030) * (-1) ** i; t = np.linspace(-1, 1, 70); y = t * l; r = .034 * np.clip(1 - np.abs(t) ** 14, 0, 1) ** .5 * (1 + .03 * np.sin(t * 9 + i)) + .0005; P = np.stack([x + cb * (1 - t * t) + a * y, y, np.full(70, .824 + .033)], 1); o = tube('saucisse', P, r, pe, 26); v = np.array([q.co[:] for q in o.data.vertices]); o.data.attributes['repere'].data.foreach_set('vector', (v - [x, 0, .857]).astype(np.float32).ravel())
        for s in (-1, 1): e_ = P[-1 if s > 0 else 0]; tour('noeud', [(.007, 0), (.004, .006), (.008, .016), (.006, .024), (0, .025)], pe, e_, (-s * PI / 2, 0, g.uniform(-.3, .3)), n=16, lis=4)


@asset('bonhomme-de-neige', 'rue', 'le bonhomme de neige, un porc : neige tassée à la main, écharpe tricotée, boutons de charbon, couronne de laiton')
def _():
    ne = GM('neige', (.88, .92, .97), (.74, .81, .92), .66, 'pierre', 55, .0024, sss=.55, var=.10, force=.6, creux=.25); g = A.R
    ph = lambda p: .010 * A._bruit(p, 5, 1) + .0055 * A._bruit(p, 17, 2) + .0022 * A._bruit(p, 52, 3)
    def corps(p):
        d = smin(ellipse(p, (0, 0, .56), (.66, .64, .60)), ellipse(p, (0, 0, 1.27), (.46, .45, .42)), .10); d = smin(d, np.linalg.norm(p - [0, 0, .02], axis=1) * [1] - .0 + 9, .1); pied = ellipse(p, (0, 0, .0), (.71, .70, .15)); d = smin(d, pied, .16); d = np.maximum(d, -p[:, 2])
        for a, z, r, pr in ((.6, .72, .10, .02), (-.9, .50, .12, .025), (.25, 1.05, .07, .015), (-.3, 1.42, .06, .012)): c = np.array([S(a) * .64, -C(a) * .62, z]); d = np.maximum(d, -(np.linalg.norm((p - c), axis=1) - r) - .0 + 0 * p[:, 0]) if False else d + pr * np.exp(-((p - c) ** 2).sum(1) / r ** 2)
        return d - ph(p)
    forme('corps', corps, (-.90, -.88, 0), (.90, .88, 1.75), .022, ne, 11000)
    def tete(p):
        x = np.abs(p[:, 0]); q = np.c_[x, p[:, 1:]]; d = ellipse(p, (0, 0, 1.88), (.375, .36, .335)); d = smin(d, ellipse(q, (.135, -.245, 1.80), (.13, .11, .10)), .06); o = np.maximum(ellipse(q, (.265, -.01, 2.165), (.105, .060, .125)), -ellipse(q, (.262, -.075, 2.170), (.062, .045, .080))); return smin(d, o, .035) - .8 * ph(p)
    forme('tete', tete, (-.46, -.46, 1.50), (.46, .44, 2.34), .014, ne, 10000)
    ro = GM('neige rose', (.86, .40, .45), (.74, .27, .33), .60, 'pierre', 70, .0016, sss=.5, var=.10, force=.6)
    def gr(p): a = np.hypot(p[:, 0] / 1.14, p[:, 2] - 1.86); d = np.hypot(np.maximum(a - .098, 0), np.maximum(np.abs(p[:, 1] + .375) - .055, 0)) - .030; x = np.abs(p[:, 0]); t = ellipse(np.c_[x, p[:, 1:]], (.048, -.465, 1.865), (.024, .040, .034)); return np.maximum(d, -t) - .35 * ph(p)
    forme('groin', gr, (-.18, -.50, 1.70), (.18, -.26, 2.02), .008, ro, 5000)
    cb = GM('charbon', (.035, .033, .036), (.010, .010, .011), .42, 'pierre', 90, .0030, force=.8)
    def caillou(p, r, rot=(0, 0, 0), a=(1, .7, 1)): s_ = int(g.integers(9999)); return forme('charbon', lambda q: np.max([(q @ n_) - r * k_ for n_, k_ in zip(dirs(s_), np.random.default_rng(s_).uniform(.72, 1.0, 26))], axis=0) + .002 * A._bruit(q, 60, s_), (-r * 1.3,) * 3, (r * 1.3,) * 3, r / 9, cb, 1200) and place(A.PIECES[-1], p, rot, a)
    def dirs(s_): q = np.random.default_rng(s_).normal(size=(26, 3)); return q / np.linalg.norm(q, axis=1)[:, None]
    for s in (-1, 1): caillou((s * .135, -.318, 1.985), .046, (.3, 0, 0), (.95, .55, 1.12))
    for i in range(3): z = 1.115 + i * .155; caillou((g.normal(0, .008), -.452 * math.sqrt(max(.1, 1 - ((z - 1.27) / .44) ** 2)) - .004, z), .043, (0, 0, 0), (1, .55, 1))
    # une bouche de petits charbons, un sourire léger
    for i in range(5): t = (i - 2) / 2; caillou((t * .115, -.352 - .012 * (1 - t * t), 1.668 + .022 * t * t), .018, (0, 0, t * .4), (1, .6, 1))
    # l'écharpe : un tricot de côtes, deux tours, deux pans frangés
    la = GM('laine rouge', (.52, .022, .040), (.30, .010, .022), .92, 'poil', 200, .0014, var=.08, force=1.1); t = np.linspace(0, TAU, 220); mailles = lambda nom, P, l, e, n1, n2: None
    def bande(nom, axe, larg, ep, cotes=11):      # axe(u) -> centre, direction de la largeur, normale
        def f(u, v): c, w, n = axe(u); a = (v - .5) * 2; b = np.abs(np.sin(v * cotes * PI)); r = np.abs(np.sin(u * bandes * PI + (np.floor(v * cotes) % 2) * PI / 2)); return c + w * (a * larg / 2)[:, None] + n * ((ep * np.sqrt(np.clip(1 - a ** 6, 0, 1)) * (.62 + .38 * b ** .6) + ep * .10 * r))[:, None]
        return nappe(nom, f, 230, 5 * cotes, la)
    for k, (z0, rr, tl) in enumerate(((1.590, .345, .16), (1.545, .372, -.12))):
        bandes = 95
        def axe(u, z0=z0, rr=rr, tl=tl, k=k): a = u * TAU; c = np.stack([rr * np.cos(a) * 1.04, rr * np.sin(a), z0 + .030 * np.sin(a * 2 + k) - .02 * np.sin(a + 1.2)], 1); n = np.stack([np.cos(a), np.sin(a), .18 + 0 * a], 1); n /= np.linalg.norm(n, axis=1)[:, None]; w = np.stack([-.18 * np.cos(a) + 0 * a, -.18 * np.sin(a), 0 * a + 1], 1); return c, w, n
        bande('tour%d' % k, axe, .150, .034)
    for k, (x0, l, sx) in enumerate(((.13, .54, .10), (.235, .40, .20))):
        bandes = 46; ys = lambda z: -(.455 * np.sqrt(np.clip(1 - ((z - 1.27) / .44) ** 2, .02, 1)) + .030)
        def axe(u, x0=x0, l=l, sx=sx, k=k): z = 1.55 - u * l; x = x0 + sx * u + .012 * np.sin(u * 7 + k); y = np.where(z > .90, ys(np.maximum(z, .92)), ys(.92 * np.ones_like(z))) - .016 * k; th = np.arctan2(x, -y); y = y * np.cos(th * .9); n = np.stack([np.sin(th), -np.cos(th), .12 + 0 * th], 1); return np.stack([x, y, z], 1), np.stack([np.cos(th), np.sin(th), 0 * th + .15], 1), n
        bande('pan%d' % k, axe, .145, .026)
        for i in range(13):
            u = np.array([1.0]); c, w, n = axe(u); p0 = c[0] + w[0] * ((i / 12 - .5) * .135) + n[0] * .010; q = g.normal(0, .010, 2); tube('frange', courbe([p0 + [0, 0, .010], p0 + [q[0] * .4, -.004, -.03], p0 + [q[0], -.002 + q[1] * .3, -.062], p0 + [q[0] * 1.4, q[1] * .4, -.095]], 14), np.interp(np.linspace(0, 1, 14), [0, .2, .9, 1], [.0062, .0050, .0060, .0030]), la, 8)
    la2 = metal('laiton'); couronne('couronne', 2.165, .190, la2, (0, .02), 7, .150); tube('bas', [(.196 * C(a), .02 + .196 * S(a), 2.172) for a in np.linspace(0, TAU, 60)[:-1]], .011, la2, 12, True)
    for i in range(7): a = (i + .5) * TAU / 7; sphere('pierre', (.017, .017, .021), GM('rubis', (.48, .010, .035), (.24, .004, .016), .06, 'lisse', 60, .0001, sss=.4), (.192 * C(a), .02 + .192 * S(a), 2.215), n=20)


@asset('capsule-de-biere', 'taverne', 'la capsule géante de Douzi Ambrée, vingt et une dents, imprimée et un peu cabossée')
def _():
    R = 3.05; k = 21; im = Image.new('RGB', (3072, 3072), (196, 160, 84)); d = ImageDraw.Draw(im); c = 1536; disq = lambda r, col: d.ellipse((c - r, c - r, c + r, c + r), fill=col); B_, K_ = (122, 16, 34), (240, 226, 190); disq(1390, B_); disq(1330, (196, 160, 84)); disq(1312, B_); disq(790, K_); disq(764, B_)
    def arc(t, taille, r, haut):
        f = F(taille); w = sum(f.getlength(x) for x in t) * 1.06; a = -w / r / 2
        for x in t:
            l = f.getlength(x) * 1.06; b = a + l / r / 2; q = Image.new('RGBA', (taille * 2, taille * 2), (0, 0, 0, 0)); ImageDraw.Draw(q).text((taille, taille), x, font=f, fill=(*K_, 255), anchor='mm'); an = b if haut else -b; q = q.rotate(-math.degrees(an) if haut else math.degrees(b), resample=Image.BICUBIC); X, Y = c + r * S(b), c - (r if haut else -r) * C(b); im.paste(q, (int(X - taille), int(Y - taille)), q); a += l / r
    arc('DOUZI AMBRÉE', 270, 985, True); arc('BRASSEFORT', 200, 985, False)
    for s in (-1, 1): d.regular_polygon((c + s * 985, c + 60, 58), 5, fill=(214, 176, 96))
    d.text((c, c - 60), 'DOUZI', font=F(440), fill=K_, anchor='mm'); d.text((c, c + 270), 'BIÈRE DE BRASSEFORT', font=F(108), fill=(214, 176, 96), anchor='mm'); d.line((c - 520, c + 170, c + 520, c + 170), fill=(214, 176, 96), width=14)
    m = N('capsule'); u = m.n('ShaderNodeUVMap', uv_map='image').outputs[0]; t = m.n('ShaderNodeTexImage', {0: u}); t.image = bpy.data.images.load(sauver(im, 'capsule')); t.extension = 'EXTEND'; p = m.rep(); z = m.bruit(p, 1.8, 7, .66); f = m.bruit(p, 40, 5, .62); ray = m.math('ADD', m.seuil(m.bruit(m.rep((1.2, 60, 30)), 1, 2, .5), .66, .74), m.seuil(m.bruit(m.rep((52, 1.5, 40)), 1, 2, .5), .68, .76), clamp=True); s = m.n('ShaderNodeSeparateXYZ', {0: p}); ro = m.math('MULTIPLY', m.seuil(m.math('ADD', z, m.math('MULTIPLY', s.outputs[2], -.10)), .56, .68), m.seuil(m.math('ADD', m.math('MULTIPLY', m.creux(.5), .6), m.math('MULTIPLY', m.arete(.03), .8)), .15, .55)); nu = m.math('MULTIPLY', m.math('MAXIMUM', m.math('MULTIPLY', m.arete(.05), m.seuil(z, .42, .56)), m.math('MULTIPLY', ray, .35)), 1.0); col = m.mix(nu, t.outputs[0], (.80, .68, .42)); col = m.mix(ro, col, m.rampe(f, [(.3, (.10, .026, .010)), (.6, (.30, .105, .030))])); col = m.mix(m.math('MULTIPLY', m.creux(.25), .5), col, (.05, .02, .012)); m = Q.famille(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .06, .17), m.math('MULTIPLY', ro, .5)), m.math('MULTIPLY_ADD', ro, -.85, .9), m.relief(m.math('ADD', m.math('MULTIPLY', f, .05), m.math('MULTIPLY', ro, f)), .012, .7)), 'metal', .5)
    PRO = [(0, 1.72), (.60, 1.72), (1.2, 1.715), (1.8, 1.70), (2.3, 1.66), (2.62, 1.56), (2.84, 1.36), (2.95, 1.08), (3.02, .75), (3.12, .38), (3.24, .06), (3.30, .0), (3.33, .05)]; n = 21 * 18
    def f(u, v, ex=0.0):
        q = np.interp(v, np.linspace(0, 1, 400), courbe(PRO, 400)[:, 0]); h = np.interp(v, np.linspace(0, 1, 400), courbe(PRO, 400)[:, 1]); a = u * TAU; w = np.clip((1.45 - h) / 1.2, 0, 1) ** 1.2; o_ = np.abs(np.cos(a * k / 2)) ** .75; q = q + w * (.26 * o_ - .10); h = h + w * .10 * (1 - o_) * (h < .5); bo = .06 * np.exp(-((q * np.cos(a) - 1.4) ** 2 + (q * np.sin(a) + 1.1) ** 2) / .5) * (h > 1.4) + .035 * np.exp(-((q * np.cos(a) + 1.9) ** 2 + (q * np.sin(a) - .6) ** 2) / .2) * (h > 1.4); return np.stack([q * np.cos(a), q * np.sin(a), h - bo], 1)
    o = nappe('capsule', f, n + 1, 64, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); co = np.array([v.co[:] for v in o.data.vertices])
    if o.data.polygons[0].normal.z < 0: o.data.flip_normals()
    epaissir(o, .10); lay = o.data.uv_layers.new(name='image'); idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); co = np.array([v.co[:] for v in o.data.vertices]); r = np.hypot(co[:, 0], co[:, 1]); e = np.where(co[:, 2] > 1.2, r, np.maximum(r, 2.95)); lay.data.foreach_set('uv', np.c_[.5 + co[:, 0] / np.maximum(r, 1e-6) * e / 6.72, .5 + co[:, 1] / np.maximum(r, 1e-6) * e / 6.72][idx].astype(np.float32).ravel())
    jo = GM('joint', (.72, .69, .60), (.52, .48, .40), .55, 'lisse', 8, .006); tour('joint', [(0, 1.55), (2.35, 1.52), (2.55, 1.46), (2.60, 1.36), (2.45, 1.34), (2.2, 1.42), (0, 1.45)], jo, n=120, fil=False)


@asset('mat-drapeau', 'rue', "un mât de l'esplanade : socle de pierre, fût laqué, drisse nouée et drapeau bordeaux à bande d'or")
def _():
    pl = pierre_t('pierre du socle', (.46, .44, .40), (.30, .285, .26)); bl = GM('laque blanche', (.80, .79, .75), (.66, .64, .59), .24, 'metal', 40, .0004, force=.6); la = metal('laiton'); co = uni('drisse', (.74, .68, .54), .85, .1, 260, .0004)
    planche('marche', (.72, .72, .13), pl, (0, 0, .065), ar=.018); planche('de', (.48, .48, .28), pl, (0, 0, .27), ar=.022); tour('embase', [(.15, .405), (.152, .425, 'v'), (.120, .435), (.090, .455), (.078, .50), (.074, .60, 'v'), (.082, .605), (.082, .630), (.070, .635)], la, n=80); [tour('ecrou', [(0, .020), (.013, .020), (.014, .016), (.014, 0)], la, (.128 * C(a), .128 * S(a), .425), n=6, lis=2) for a in np.arange(6) * TAU / 6]
    tour('mat', [(.066, .60), (.064, 2.0), (.058, 4.0), (.050, 6.0), (.044, 7.16)], bl, n=72, lis=12); tour('pomme', [(.046, 7.14), (.060, 7.15), (.060, 7.18, 'v'), (.040, 7.19), (.030, 7.215), (.052, 7.245), (.070, 7.30), (.062, 7.355), (.035, 7.39), (.012, 7.41), (.010, 7.425), (0, 7.429)], metal('or'), n=72)
    for z in (2.9, 5.1): tour('manchon', [(.060, -.05), (.068, -.045), (.068, .045), (.058, .05)], la, (0, 0, z), n=64)
    A.PIECES[-1]; tau = drap('drap bordeaux', (.36, .014, .034), (.20, .006, .018)); ga = GM("bande d'or", (.80, .58, .22), (.70, .49, .175), .55, 'tissu', 160, .0005, force=1.1)
    H0, H1, L_ = 5.42, 7.08, 2.18; pli = lambda u, v: .16 * np.sin(u * 7.5 + v * 1.1) * u ** .7 + .07 * np.sin(u * 15 + 2 + v * 2.4) * u
    def toile_(u, v, d=0): x = -.070 - u * L_ * (1 - .05 * v); y = pli(u, v) + d; z = H0 + v * (H1 - H0) - .20 * u ** 1.6 - .05 * np.sin(u * 5) * u; return np.stack([x, y, z], 1)
    for nom, a, b, m, e in (('bas', 0, .40, tau, .0035), ('or', .40, .54, ga, .0036), ('haut', .54, 1, tau, .0035)): nappe('drap-' + nom, lambda u, v, a=a, b=b: toile_(u, a + v * (b - a)), 150, max(12, int(96 * (b - a))), m, e, rep=lambda u, v, a=a, b=b: np.c_[u * L_, (a + v * (b - a)) * 1.66, 0 * u])
    for v in (.004, .996, .398, .542): u = np.linspace(0, 1, 300); tube('ourlet', toile_(u, np.full(300, v)), .0055, tau if v in (.004, .996) else ga, 10)
    v = np.linspace(0, 1, 120); tube('ourlet-bout', toile_(np.full(120, 1.0), v), .0055, tau, 10); tube('galon', toile_(np.full(120, .006), v), .012, uni('sangle', (.82, .78, .66), .8, .1, 200, .0005), 12)
    for vv in (.03, .97): p = toile_(np.array([.004]), np.array([vv]))[0]; tube('anneau', [p + [.018 + .022 * C(t), 0, .022 * S(t)] for t in np.linspace(0, TAU, 36)[:-1]], .0040, la, 12, True)
    tube('drisse1', courbe([(-.075, -.012, 7.10), (-.080, -.014, 5.0), (-.088, -.02, 3.0), (-.080, -.012, 1.35)], 80), .0045, co, 8); tube('drisse2', courbe([(-.062, .025, 7.12), (-.074, .03, 5.0), (-.095, .035, 3.0), (-.080, .016, 1.35)], 80), .0045, co, 8); tour('poulie', [(0, -.010), (.026, -.010), (.026, -.006), (.018, -.002), (.018, .002), (.026, .006), (.026, .010), (0, .010)], la, (-.070, .006, 7.11), (PI / 2, 0, 0), n=48)
    tube('taquet', courbe([(-.105, 0, 1.17), (-.093, 0, 1.23), (-.090, 0, 1.30), (-.093, 0, 1.37), (-.105, 0, 1.43)], 30), np.interp(np.linspace(0, 1, 30), [0, .5, 1], [.006, .012, .006]), la, 16); planche('semelle', (.10, .030, .034), la, (-.070, 0, 1.30), (0, PI / 2, 0), .006, 0)
    t = np.linspace(0, 1, 260); a = t * TAU * 5; tube('noeud', np.stack([-.100 - .010 * np.cos(a * 2), .016 * np.sin(a), 1.30 + .055 * np.cos(a) + .006 * np.sin(a * 5)], 1), .0045, co, 8)


# ---------------------------------------------------------------- outils des grands objets
def quart(a, b, creux=False, n=7):
    """Un quart de rond entre deux points d'un profil (sortie, hauteur)."""
    t = np.linspace(0, PI / 2, n); x, z = (1 - np.cos(t), np.sin(t)) if creux else (np.sin(t), 1 - np.cos(t)); return [(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * q) for p, q in zip(x, z)]
def moulure(nom, plan, prof, mat, ferme=True, z=0.0, angle=35):
    """Un profil (sortie, hauteur) poussé le long d'un plan (x, y) tourné dans le sens direct ; onglets aux coins."""
    P = np.asarray(plan, float); n = len(P); d = np.roll(P, -1, 0) - P
    if not ferme: d[-1] = d[-2]
    d /= np.linalg.norm(d, axis=1)[:, None]; no = np.c_[d[:, 1], -d[:, 0]]; a = np.roll(no, 1, 0)
    if not ferme: a[0] = no[0]
    m = a + no; m /= (m * no).sum(1)[:, None] * 1.0 + 1e-9; m = m; k = len(prof); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; v = [(P[i, 0] + m[i, 0] * o, P[i, 1] + m[i, 1] * o, z + h) for i in range(n) for o, h in prof]; f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if ferme else n - 1) for j in range(k - 1)]
    if not ferme: f += [tuple(range(k)), tuple(range((n - 1) * k, n * k))[::-1]]
    return A.maille(nom, v, f, mat, angle=angle, alea=.5)
def carre(w, d, x=0, y=0): return [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
def mur(nom, o, u, l, h, mat, bloc=(1.2, .6), ep=.16, joint=.014, ch=.022, trous=(), jeu=.004, alterne=.5):
    """Un parement de blocs taillés : origine en bas à gauche, u vers la droite. trous : fonctions hauteur -> (gauche, droite) ou None."""
    o, u = np.array(o, float), np.array(u, float); u /= np.linalg.norm(u); n = np.cross(u, [0, 0, 1.0]); nr = max(1, round(h / bloc[1])); hr = h / nr; Ce, Di = [], []
    for r in range(nr):
        z = (r + .5) * hr; li = [(0.0, l)]
        for t in trous:
            q = [t(z + k * hr * .49) for k in (-1, 0, 1)]; q = [x for x in q if x]
            if q: a, b = min(x[0] for x in q), max(x[1] for x in q); li = [s for x0, x1 in li for s in ((x0, min(x1, a)), (max(x0, b), x1)) if s[1] - s[0] > .03]
        for x0, x1 in li:
            k = max(1, round((x1 - x0) / bloc[0])); e = np.linspace(x0, x1, k + 1)
            if k > 1: e[1:-1] += (alterne if r % 2 else 0) * (x1 - x0) / k * .5 + A.R.normal(0, bloc[0] * .05, k - 1)
            for a, b in zip(e[:-1], e[1:]): Ce.append(o + u * (a + b) / 2 + [0, 0, z] + n * (-ep / 2 + A.R.normal(0, jeu))); Di.append((b - a - joint, hr - joint, ep))
    m = len(Ce); return blocs(nom, Ce, Di, mat, axes(np.tile(u, (m, 1)), np.tile(n, (m, 1))), ch=ch, jeu=jeu * .35)
def rectangle(a, b, z0, z1): return lambda z: (a, b) if z0 < z < z1 else None
def arche(c, r, z0): return lambda z: None if z > z0 + r else (c - r, c + r) if z < z0 else (c - math.sqrt(max(1e-6, r * r - (z - z0) ** 2)), c + math.sqrt(max(1e-6, r * r - (z - z0) ** 2)))
def voussoirs(nom, c, r, R, y0, y1, n, mat, a0=0.0, a1=PI, joint=.012, clef=0.0):
    """Les claveaux d'un arc, de y0 (dehors) à y1 ; c : centre (x, z). clef : ce qui dépasse au milieu."""
    v, f, rep, al = [], [], [], []
    for i in range(n):
        g = joint / 2 / r; t0, t1 = a0 + (a1 - a0) * i / n + g, a0 + (a1 - a0) * (i + 1) / n - g; k = clef if i == n // 2 and n % 2 else 0; q = [(c[0] + e * C(t), y, c[1] + e * S(t)) for y in (y0 - k, y1) for e, t in ((r - k * .3, t0), (r - k * .3, t1), (R + k, t1), (R + k, t0))]; b = len(v); v += q; f += [(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7)] + [(b + j, b + (j + 1) % 4, b + 4 + (j + 1) % 4, b + 4 + j) for j in range(4)]; s = A.R.random(3) * 30; rep += [(e + s[0], y + s[1], t * r + s[2]) for y in (0, y1 - y0) for e, t in ((r, t0), (r, t1), (R, t1), (R, t0))]; al += [A.R.random()] * 8
    o = A.maille(nom, v, f, mat, repere=np.array(rep), angle=30); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges, offset=min(.02, (R - r) * .04), segments=2, affect='EDGES', profile=.5); bm.to_mesh(o.data); bm.free(); return o
def _ell(p, c, r): q = p - np.array(c); r = np.array(r); k = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r ** 2, axis=1); return np.where(k1 < 1e-6, -r.min(), k * (k - 1) / np.maximum(k1, 1e-9))
def _corps(p):
    """La formule du porc de marche (porc4.h, figé), recopiée telle quelle, sans les yeux ni la couronne. Repère du moteur : y en haut, z devant."""
    p = np.c_[np.abs(p[:, 0]), p[:, 1:]]; l = lambda c: np.linalg.norm(p - np.array(c), axis=1); d = _ell(p, (0, .9, 0), (.62, .6, .95)); d = smin(d, l((0, 1.05, .95)) - .48, .15); q = p - [0, .98, 1.42]; dx, dz = np.hypot(q[:, 0], q[:, 1]) - .19, np.abs(q[:, 2]) - .11; d = smin(d, np.minimum(np.maximum(dx, dz), 0) + np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) - .035, .06); d = np.maximum(d, -(l((.075, .99, 1.585)) - .045)); q = p - [.31, 1.5, .8]; c, s = .8776, .4794; d = smin(d, _ell(np.c_[c * q[:, 0] + s * q[:, 1], -s * q[:, 0] + c * q[:, 1], q[:, 2]], (0, 0, 0), (.13, .23, .06)), .06)
    for z in (.55, -.55): d = smin(d, capsule(p, (.32, .6, z), (.32, .14, z), .14), .08)
    q = p - [0, 1.12, -.99]; return np.minimum(d, np.hypot(np.hypot(q[:, 1], q[:, 2]) - .12, q[:, 0]) - .035)
def _couronne(q):
    """Sa couronne, même origine."""
    x, y, z = q.T; r = np.hypot(x, z); se = TAU / 5; a = np.arctan2(z, x) - PI / 2; a = a - se * np.round(a / se); s = r * a; u = np.abs(a) / (se * .5); ss = lambda a_, b_, t: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a_) / (b_ - a_), 0, 1)); Rf = lambda t: .232 + .050 * ss(-.07, .19, t); top = .040 + .135 * np.clip(1 - u, 0, 1) ** 1.45 - .012 * ss(.75, 1.0, u); w = np.maximum(np.maximum(np.abs(r - Rf(y)) - .010, (y - top) * .62), -.068 - y) - .008; rim = np.hypot(r - .240, y + .064) - .027; mo = np.hypot(r - Rf(.03) - .019, y - .03) - .0085; pe = np.sqrt((r - Rf(.2)) ** 2 + (y - .199) ** 2 + s ** 2) - .026; cx, cy = r - Rf(-.018) - .019, y + .018; cab = np.sqrt((cx / .55) ** 2 + cy ** 2 + (s / 1.3) ** 2) * .55 - .0165; be = np.hypot(np.hypot(cy, s / 1.3) - .024, cx + .004) - .006; d = smin(w, pe, .022); d = smin(d, rim, .006); return np.minimum(np.minimum(d, mo), np.minimum(cab, be))
def porc(mats, h, pos=(0, 0, 0), rot=(0, 0, 0), pas=.012, faces=70000):
    """Le porc de marche, sans rien changer à sa forme, taillé dans d'autres matières : (corps, yeux, couronne)."""
    e = lambda p: np.c_[p[:, 0], p[:, 2], -p[:, 1]]; o = [forme('corps', lambda p: _corps(e(p)), (-.72, -1.70, -.03), (.72, 1.20, 1.80), pas * 1.7, mats[0], faces // 4), forme('couronne', lambda p: _couronne(e(p)), (-.33, -.33, -.12), (.33, .33, .25), .0055, mats[2], 14000)]; place(o[1], (0, -.9, 1.53)); o += [sphere('oeil', .055, mats[1], (s * .2, -1.34, 1.22), n=40) for s in (-1, 1)]
    for x in o: place(x, pos, rot, h / 1.754)
    return o
def guirlande(nom, a, b, fleche, mats, n, h, fil_, l=None):
    """Des fanions triangulaires sur un fil qui pend."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 60); P = a + (b - a) * t[:, None] - np.array([0, 0, 1.0]) * (4 * fleche * t * (1 - t))[:, None]; tube(nom + '-fil', P, h * .025, fil_, 10); u = (b - a) / np.linalg.norm(b - a); w = np.cross(u, [0, 0, 1.0]); w /= np.linalg.norm(w); l = l or np.linalg.norm(b - a) / n * .92
    for i in range(n):
        c = (i + .5) / n; an, am = A.R.normal(0, .16), A.R.normal(0, .05) * h; p = a + (b - a) * c - np.array([0, 0, 4 * fleche * c * (1 - c)])
        def f(x, y, p=p, an=an, am=am, c=c): s = (x - .5) * l * (1 - y); e = 4 * fleche * ((s / np.linalg.norm(b - a)) * (1 - 2 * c)); return p + u * s[:, None] + np.array([0, 0, -1.0]) * (y * h + e * (1 - y))[:, None] + w * (np.sin(an) * y * h + am * np.sin(x * 5 + y * 3) * y)[:, None]
        nappe(nom, f, 9, 9, mats[i % len(mats)], h * .012)
def ampoules(P, r, douille, d=(0, -1, 0), f=9.0, c=(1.0, .72, .36)):
    lu = lueur('ampoule', c, f); d = np.array(d, float)
    for p in P: q = Vector(d).to_track_quat('Z', 'Y').to_euler(); tour('douille', [(r * .9, 0), (r * .9, r * .5, 'v'), (r * .62, r * .55)], douille, p, tuple(q), n=12, lis=2); sphere('ampoule', r, lu, np.array(p) + d * r * 1.25, n=12)
def neon(nom, t, h, pos, c, f, rot=(0, 0, 0), ep=None, bord=None, police='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'):
    """Lettres boîtier : une caisse de métal, une face lumineuse en retrait."""
    ep = ep or h * .16; M_ = Matrix.Rotation(rot[2], 3, 'Z'); q = lambda y: tuple(Vector(pos) + M_ @ Vector((0, y, 0))); a = lettrage(nom, t, h, ep, bord or metal('acier'), pos, rot, ar=h * .018, police=police); b = lettrage(nom + '-face', t, h, h * .02, lueur(nom, c, f), q(-ep / 2 - h * .012), rot, police=police); return a


# ---------------------------------------------------------------- rue et véhicules
@asset('tram', 'vehicules', "le tram de Douzi City, ligne de la Place du Porc : caisse à rivets, vitres allumées, voyageurs, perche et câble")
def _():
    L_, W, H0, H1 = 13.9, 2.40, .62, 3.55; cr = tole('laque creme', (.78, .72, .58), (.66, .58, .43), .20, pas=(1.62, 9.0), rivets=.09, sale=.55, joint=.003, usure=(.20, .09, .05)); bo = tole('laque bordeaux', (.33, .012, .030), (.22, .007, .018), .16, pas=(1.62, 9.0), rivets=.09, sale=.6, joint=.003, usure=(.24, .20, .18)); fe = GM('fonte du chassis', (.035, .034, .036), (.012, .012, .013), .6, 'metal', 60, .0014, extra=rouille_vive); la, ac = metal('laiton'), metal('acier', rouille=.12); to = tole('toit', (.42, .42, .40), (.28, .28, .27), .55, pas=(1.62, 2.4), rivets=.10, sale=.9)
    vi = verre('vitre', (.98, .97, .93), .01); r = .52
    plan = lambda e=0.0, R=r: [(x, y) for x, y in rect(W + 2 * e, L_ + 2 * e, R + e, k=10)]
    n = len(plan()); PR = [(-.10, H0 - .02), (-.02, H0), (0, H0 + .03), (0, 1.62)]; moulure('bas', plan(), PR, bo); moulure('filet', plan(), quart((.0, 1.585), (.030, 1.605)) + quart((.030, 1.655), (0, 1.675), True), metal('or')); moulure('filet2', plan(), [(0, .80), (.012, .805), (.012, .825), (0, .83)], metal('or')); moulure('haut', plan(), [(0, 2.72), (0, 3.22), (.055, 3.24), (.075, 3.27), (.075, 3.31), (.04, 3.33)], cr); moulure('appui', plan(), [(0, 1.62), (0, 1.74), (-.03, 1.755)], cr)
    # le toit bombé et son lanterneau
    P0 = np.array(plan(.06)); N_ = 14; v = [(0, 0, 0)]; v = []
    for i in range(N_ + 1): t = i / N_; k = C(t * PI / 2) ** .55 if i < N_ else 0; e = t * (W / 2 + .05); q = np.array(plan(.06 - e * .985, r)) if e * .985 < r - .02 else None; v.append((t, e))
    ys = lambda a: np.sign(a) * a
    nappe('toit', lambda u, v: np.stack([np.sin((v - .5) * PI) * (W / 2 + .06) * np.minimum(1, np.sqrt(np.clip(1 - np.clip((np.abs((u - .5) * (L_ + .12)) - (L_ / 2 - r)) / (r + .06), 0, 1) ** 2, 0, 1)) * .5 + .5), (u - .5) * (L_ + .12), 3.30 + .24 * np.cos((v - .5) * PI) ** .8 * np.clip((L_ / 2 + .06 - np.abs((u - .5) * (L_ + .12))) / .5, 0, 1) ** .5], 1), 160, 40, to)
    moulure('lanterneau', carre(1.10, L_ * .72), [(0, 3.48), (0, 3.70), (.05, 3.72), (.05, 3.75), (0, 3.78), (-.54, 3.86)], to); [planche('aeration', (.42, .02, .10), fe, (s * .555, y, 3.62), (0, 0, PI / 2), .006, 0) for s in (-1, 1) for y in np.linspace(-4.6, 4.6, 14)]
    # les montants, les vitres, les voyageurs
    lon = L_ - 2 * r; nb = 8; pas = lon / nb
    def cote(s):
        for i in range(nb + 1): y = -lon / 2 + i * pas; planche('montant', (1.00, .10, .16 if i in (0, 2, 6, 8) else .10), cr, (s * (W / 2 - .05), y, 2.23), (0, PI / 2, PI / 2), .012, 0)
        for i in range(nb):
            y = -lon / 2 + (i + .5) * pas; x = s * (W / 2 - .055); porte = i in (2, 5) and s > 0; image_plane('vitre', pas - .10, .98, vi, (x - s * .010, y, 2.23), (0, 0, PI / 2 * s)); [planche('chassis', (pas - .09, .035, .045), la if porte else bois('fonce'), (x + s * .010, y, z), (0, 0, PI / 2), .006, 0) for z in (1.77, 2.44, 2.69)]; [planche('chassisv', (.94, .035, .035), bois('fonce'), (x + s * .010, y + k * (pas / 2 - .07), 2.23), (0, PI / 2, PI / 2), .006, 0) for k in (-1, 1)]
            if porte: planche('porte', (pas - .16, .05, .98), bo, (s * (W / 2 + .012), y, 1.14), (0, 0, PI / 2), .012, 0); planche('fente', (.012, .06, 1.9), fe, (s * (W / 2 + .013), y, 1.62), (0, 0, PI / 2), .002, 0); [tube('main', courbe([(s * (W / 2 + .02), y + k * .10, 1.20), (s * (W / 2 + .07), y + k * .10, 1.24), (s * (W / 2 + .07), y + k * .10, 1.66), (s * (W / 2 + .02), y + k * .10, 1.70)], 24), .013, la, 14) for k in (-1, 1)]; planche('marchepied', (pas - .2, .30, .035), fe, (s * (W / 2 + .06), y, .44), (0, 0, PI / 2), .006, 0)
    [cote(s) for s in (-1, 1)]
    # l'intérieur, vide exprès : on y assoit les personnages qu'on veut
    ve, bs, ivo = drap('velours des banquettes', (.36, .014, .034), (.17, .005, .016)), bois('chene'), GI_('laque ivoire', (.86, .74, .52), (.74, .60, .38), .35); [planche('plancher', (L_ - .5, .215, .04), bs, ((i - 4.5) * .22, 0, .93), (0, 0, PI / 2), .004, .001) for i in range(10)]; moulure('lambris', plan(-.075), [(0, .94), (0, 1.60), (-.03, 1.62)], bs); moulure('frise interieure', plan(-.12), [(0, 2.72), (0, 3.18)], ivo); planche('plafond', (W - .22, L_ - .5, .03), ivo, (0, 0, 3.20), ar=.004, jeu=0)
    for i in range(12):
        y = -L_ / 2 + 1.75 + i * (L_ - 3.5) / 11
        planche('couvre-joint', (W - .24, .05, .03), bs, (0, y, 3.175), ar=.006, jeu=0)
        if i % 2: tour('platine', [(.10, 0), (.10, -.02, 'v'), (.05, -.04), (.05, -.06)], la, (0, y, 3.17), n=32); sphere('opaline', (.10, .10, .085), lueur('opaline', (1.0, .72, .38), 26), (0, y, 3.05), n=32)
        for s in (-1, 1):
            if s > 0 and min(abs(y - (-lon / 2 + (j + .5) * pas)) for j in (2, 5)) < .95: continue
            x = s * .66; planche('assise', (.88, .42, .11), ve, (x, y, 1.36), ar=.035, jeu=0, seg=4); planche('caisson', (.80, .36, .34), bs, (x, y, 1.12), ar=.012, jeu=0); planche('dossier', (.88, .09, .52), ve, (x, y + .23, 1.70), (-.10, 0, 0), .035, 0, seg=4); planche('cadre', (.94, .045, .60), bs, (x, y + .285, 1.70), (-.10, 0, 0), .015, 0); tube('poignee', courbe([(x - s * .30, y + .31, 1.98), (x - s * .30, y + .32, 2.07), (x - s * .44, y + .32, 2.07), (x - s * .45, y + .30, 1.96)], 24), .011, la, 14)
    for s in (-1, 1): tube('barre', [(s * .42, -L_ / 2 + 1.4, 2.98), (s * .42, L_ / 2 - 1.4, 2.98)], .014, la, 14); cui = GI_('cuir', (.20, .085, .035), (.11, .040, .016), .5)
    for y in np.linspace(-L_ / 2 + 2, L_ / 2 - 2, 14):
        for s in (-1, 1): d = A.R.normal(0, .02); planche('sangle', (.030, .006, .24), cui, (s * .42, y + d * .5, 2.855), (0, 0, PI / 2), .002, 0); tube('anneau', [(s * .42, y + d + .062 * C(t), 2.675 + .062 * S(t)) for t in np.linspace(0, TAU, 40)[:-1]], .009, ivo, 12, True)
    for j in (2, 5): [tube('colonne', [(.42, -lon / 2 + (j + .5) * pas + q * .60, .94), (.42, -lon / 2 + (j + .5) * pas + q * .60, 3.18)], .017, la, 16) for q in (-1, 1)]
    # les deux faces : pare-brise en trois glaces, girouette, phares, pare-chocs
    for s in (-1, 1):
        Y = s * L_ / 2; ro = (0, 0, 0 if s < 0 else PI); arc_ = lambda a, e=0.0: (S(a) * (r + e) + (W / 2 - r) * np.sign(a) * 0, )
        image_plane('pare-brise', W - 2 * r + .02, .96, vi, (0, Y - s * .055, 2.24), ro); [planche('meneau', (1.0, .09, .07), cr, (x, Y - s * .02, 2.23), (0, PI / 2, 0), .012, 0) for x in (-(W / 2 - r), 0, W / 2 - r)]; [planche('traverse', (W - 2 * r, .07, .05), cr, (0, Y - s * .02, z), ar=.01, jeu=0) for z in (1.76, 2.70)]
        for q in (-1, 1):      # glace d'angle, courbe
            t = np.linspace(0, PI / 2, 14); v = [(q * (W / 2 - r + (r - .05) * S(a)), Y - s * r + s * (r - .05) * C(a), z) for a in t for z in (1.75, 2.72)]; A.maille("glace d'angle", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(13)], vi)
        tour('manipulateur', [(.10, .95), (.10, .98, 'v'), (.06, 1.02), (.06, 1.72), (.13, 1.76), (.13, 1.86, 'v'), (.03, 1.88), (.02, 1.95), (0, 1.95)], la, (.30 * s, Y - s * .55, 0), n=40); tube('manivelle', [(.30 * s, Y - s * .55, 1.93), (.30 * s + .20, Y - s * .55, 1.94)], .014, la, 14); sphere('pomme', .032, bois('fonce'), (.30 * s + .20, Y - s * .55, 1.965), n=24)
        for q in (-1, 1): planche('cloison', (.62, .05, 2.2), bois('chene'), (q * .82, Y - s * 1.25, 2.05), ar=.01, jeu=0)
        planche('caisson', (1.72, .16, .34), bo, (0, Y + s * .05, 3.02), ar=.03, jeu=0); planche('fond', (1.60, .03, .25), GM('fond noir', (.02, .018, .016), (.01, .01, .01), .4, 'lisse', 60, .0002), (0, Y + s * .125, 3.02), ar=.004, jeu=0); lettrage('girouette', 'PLACE DU PORC', .125, .012, lueur('girouette', (1.0, .62, .20), 7), (0, Y + s * .146, 2.975), ro)
        for q in (-1, 1):
            tour('phare', [(.05, -.02), (.10, .0), (.145, .05), (.155, .09, 'v'), (.165, .095), (.165, .125, 'v'), (.140, .130)], la, (q * .66, Y, 1.24), (PI / 2 if s < 0 else -PI / 2, 0, 0), n=60); tour('optique', [(0, .135), (.08, .130), (.140, .112)], lueur('phare', (1.0, .90, .70), 14), (q * .66, Y, 1.24), (PI / 2 if s < 0 else -PI / 2, 0, 0), n=48, fil=False); tour('feu', [(.03, 0), (.055, .01), (.055, .035, 'v'), (.045, .04)], la, (q * .90, Y, .98), (PI / 2 if s < 0 else -PI / 2, 0, 0), n=32); tour('verre rouge', [(0, .052), (.03, .048), (.045, .036)], lueur('feu', (1.0, .05, .03), 3), (q * .90, Y, .98), (PI / 2 if s < 0 else -PI / 2, 0, 0), n=32)
        groin('groin de fonderie', (0, Y + s * .02, 1.22), .15, la, ro); planche('numero', (.34, .02, .20), la, (0, Y + s * .012, .90), ar=.006, jeu=0); lettrage('num', '7', .13, .014, bo, (0, Y + s * .024, .84), ro, ar=.002)
        tube('pare-chocs', courbe([(-W / 2 + .10, Y - s * .25, .66), (-W / 2 + .30, Y + s * .10, .66), (0, Y + s * .20, .66), (W / 2 - .30, Y + s * .10, .66), (W / 2 - .10, Y - s * .25, .66)], 40), .055, ac, 24); tour('attelage', [(.05, 0), (.05, .12), (.10, .13), (.11, .16), (.10, .19), (0, .20)], fe, (0, Y + s * .16, .52), (PI / 2 if s < 0 else -PI / 2, 0, 0), n=40); tube('essuie', courbe([(.12, Y + s * .015, 2.70), (.24, Y + s * .03, 2.45), (.40, Y + s * .02, 2.02)], 16), .008, fe, 10)
    for y in np.linspace(-lon / 2, lon / 2, 12):
        for s in (-1, 1): planche('jupe', (lon / 11 - .02, .03, .22), fe, (s * (W / 2 - .10), y * .92, .52), (0, 0, PI / 2), .008, .002)
    for yb in (-3.9, 3.9):      # les bogies
        planche('traverse', (1.5, .30, .16), fe, (0, yb, .52), ar=.02, jeu=0)
        for s in (-1, 1):
            contour('longeron', [(-1.25, .30), (-.95, .18), (-.35, .18), (-.20, .30), (.20, .30), (.35, .18), (.95, .18), (1.25, .30), (1.25, .46), (-1.25, .46)], .07, fe, (s * .80, yb, 0), (0, 0, PI / 2), ar=.01)
            for q in (-1, 1): y = yb + q * .72; tour('roue', [(.06, .055), (.10, .05), (.13, .018), (.25, .012), (.29, .045), (.325, .05, 'v'), (.33, -.03, 'v'), (.36, -.035), (.36, -.06, 'v'), (.06, -.06)], ac, (s * .69, y, .36), (0, s * PI / 2, 0), n=80); tour('boite', [(0, .10), (.07, .10), (.085, .08), (.085, .0)], fe, (s * .80, y, .36), (0, s * PI / 2, 0), n=32); [tube('ressort', [(s * .84 + .05 * C(a), y + .05 * S(a), .44 + .12 * a / (TAU * 5)) for a in np.linspace(0, TAU * 5, 120)], .010, ac, 8)]
        for q in (-1, 1): tour('essieu', [(.05, -.72), (.05, .72)], ac, (0, yb + q * .72, .36), (0, PI / 2, 0), n=24)
    # la perche double et le câble
    tour('embase', [(.34, 3.84), (.34, 3.90, 'v'), (.12, 3.93), (.10, 4.02)], fe, n=48)
    for s in (-1, 1): tube('bras bas', [(s * .30, .55, 3.95), (s * .42, -.75, 4.62)], .028, bo, 18); tube('bras haut', [(s * .42, -.75, 4.62), (s * .52, .45, 5.36)], .020, bo, 18); sphere('genou', .042, ac, (s * .42, -.75, 4.62), n=20)
    [tube('entretoise', [(-x, y, z), (x, y, z)], .018, bo, 14) for x, y, z in ((.30, .55, 3.95), (.42, -.75, 4.62), (.52, .45, 5.36))]; tube('croix', [(-.42, -.75, 4.62), (.52, .45, 5.36)], .010, ac, 10); tube('croix', [(.42, -.75, 4.62), (-.52, .45, 5.36)], .010, ac, 10); [tube('archet', courbe([(-.86, .45 + k, 5.30), (-.70, .45 + k, 5.42), (0, .45 + k, 5.44), (.70, .45 + k, 5.42), (.86, .45 + k, 5.30)], 40), .016, ac, 14) for k in (-.12, .12)]
    [tube('support', [(s * .52, .33, 5.36), (s * .52, .57, 5.36)], .014, ac, 12) for s in (-1, 1)]; tour('isolateur', [(0, .16), (.05, .15), (.07, .12), (.04, .10), (.07, .07), (.04, .05), (.05, 0)], GM('porcelaine', (.62, .58, .50), (.40, .35, .28), .12, 'lisse', 40, .0002), (0, 2.2, 3.86), n=32); tube('cable', courbe([(0, 1.0, 3.98), (0, 1.6, 3.95), (0, 2.2, 4.03), (0, 3.4, 3.86), (.2, 4.4, 3.84)], 40), .012, uni('caoutchouc', (.02, .02, .02), .8), 12)
@asset('gras-fond-2', 'vehicules', 'le sous-marin de croisière « LE GRAS-FOND II » : coque rivetée bordeaux, liseré d’or, hublots allumés, hélice de bronze')
def _():
    R, L_, z0 = 3.60, 36.0, 3.62; bo = tole('coque bordeaux', (.34, .012, .034), (.23, .007, .020), .24, pas=(3.2, 2.4), rivets=.40, sale=.65, joint=.020, usure=(.22, .10, .06)); no = tole('coque noire', (.030, .030, .034), (.016, .016, .018), .50, pas=(3.2, 2.4), rivets=.40, sale=.5, joint=.020, usure=(.17, .07, .03)); la, ac, cu, dor = metal('laiton'), metal('acier'), metal('cuivre'), metal('or')
    ray = lambda y: R * np.where(y < -L_ / 2 + 6, np.sqrt(np.clip(1 - ((-L_ / 2 + 6 - y) / 6) ** 2, 0, 1)), np.where(y > 6, np.clip(1 - np.clip((y - 6) / 12.0, 0, 1) ** 2.1, 0, 1) * .94 + .06, 1.0)); zc = lambda y: z0 + .6 * np.clip((y - 6) / 12, 0, 1) ** 1.5
    s_ = np.linspace(0, 1, 400); Y = -L_ / 2 + L_ * (s_ - .0) ; zl = -.95      # la ligne d'or passe un peu sous l'axe
    def peau2(nom, haut, m, na):
        def f(u, v): y = -L_ / 2 + L_ * (.5 - .5 * np.cos(u * PI)); r = ray(y); li = np.full_like(r, -.267); a = li + (PI - 2 * li) * v if haut else PI - li + (PI + 2 * li) * v; return np.stack([r * np.cos(a), y, zc(y) + r * np.sin(a)], 1)
        q = lambda u, v: np.c_[-L_ / 2 + L_ * (.5 - .5 * np.cos(u * PI)), 0 * u, v * (12.5 if haut else 9.5)]; return nappe(nom, f, 300, na, m, rep=q)
    peau2('pont', True, bo, 130); peau2('carene', False, no, 90)
    for q in (0, 1): t = np.linspace(.004, .996, 300); y = -L_ / 2 + L_ * (.5 - .5 * np.cos(t * PI)); r = ray(y) + .01; a = np.full_like(y, -.267); a = PI - a if q else a; tube('lisere', np.stack([r * np.cos(a), y, zc(y) + r * np.sin(a)], 1), .055, dor, 14)
    sur = lambda y, a, e=0.0: np.array([(ray(np.array(y)) + e) * C(a), y, zc(np.array(y)) + (ray(np.array(y)) + e) * S(a)], float)
    # hublots : bride boulonnée, verre allumé
    for s in (-1, 1):
        for i in range(9):
            y = -10.5 + i * 2.35; a = .16; a = a if s > 0 else PI - a; p = sur(y, a, -.02); d = Vector((C(a), 0, S(a))); ro = tuple(d.to_track_quat('Z', 'Y').to_euler()); tour('bride', [(.36, 0), (.62, .0), (.62, .07, 'v'), (.58, .10), (.47, .11), (.44, .15, 'v'), (.38, .15), (.36, .10, 'v'), (.36, .02)], la, p, ro, n=64); tour('verre', [(0, .09), (.20, .085), (.37, .06)], lueur('hublot', (1.0, .74, .42), 5), p, ro, n=48, fil=False); E_ = d.to_track_quat('Z', 'Y').to_matrix()
            for k in range(10): b = k * TAU / 10; q = Vector(p) + E_ @ Vector((.535 * C(b), .535 * S(b), .095)); tour('boulon', [(0, .035), (.030, .035), (.034, .028), (.034, 0)], ac, q, ro, n=6, lis=2)
            if i % 2 == 0: sphere('passager', (.17, .17, .02), GM('ombre', (.05, .018, .014), (.02, .01, .01), .7, 'tissu', 60, .0004), Vector(p) + E_ @ Vector((.0, -.07, .085)), ro, n=24); [sphere('oreille', (.05, .075, .015), GM('ombre', (.05, .018, .014), (.02, .01, .01), .7, 'tissu', 60, .0004), Vector(p) + E_ @ Vector((k * .12, .10, .085)), ro, n=16) for k in (-1, 1)]
        # le nom, lettre à lettre sur la rondeur
        t = 'LE GRAS-FOND II'; f = F(100); w = [f.getlength(x) for x in t]; tot = sum(w); H_ = .86; k = H_ * 1.44 / 100; x0 = -tot * k / 2; a = .56
        for x, l in zip(t, w):
            c = x0 + l * k / 2; x0 += l * k
            if x == ' ': continue
            y = -9.2 + c * (1 if s > 0 else -1); aa = a if s > 0 else PI - a; p = sur(y, aa - (.10 if s > 0 else -.10), .015); o = lettrage('nom', x, H_, .06, dor, (0, 0, 0), (0, 0, 0), ar=.008); n = Vector((C(aa), 0, S(aa))); X = Vector((0, 1 if s > 0 else -1, 0)); Z = n.cross(X) * -1 if n.cross(X).z < 0 else n.cross(X); o.data.transform(Matrix((X, -n, Z)).transposed().to_4x4()); o.data.transform(Matrix.Translation(p)); o.data.update()
    # le kiosque
    kz = z0 + R - .35; pl = lambda w, l, r: [(x, y - 1.6) for x, y in rect(w, l, r, k=12)]; moulure('kiosque', pl(1.55, 5.2, .72), [(.50, 0), (.22, .10), (.08, .30), (.02, .60), (-.02, 2.35), (-.05, 2.44), (-.12, 2.50)], no, z=kz); A.maille('dessus', [(x, y, kz + 2.50) for x, y in pl(1.31, 4.96, .60)], [tuple(range(len(pl(1.31, 4.96, .60))))], no)
    moulure('galon du kiosque', pl(1.55, 5.2, .72), [(-.03, 2.02), (.03, 2.04), (.03, 2.12), (-.03, 2.14)], dor, z=kz); tube('rambarde', [(x, y, kz + 3.05) for x, y in pl(1.20, 2.6, .5)], .030, la, 16, True)
    for x, y in pl(1.20, 2.6, .5)[::6]: tube('chandelier', [(x, y, kz + 2.48), (x, y, kz + 3.05)], .022, la, 12)
    tour('periscope', [(.14, 0), (.14, .9, 'v'), (.095, .95), (.095, 2.1), (.12, 2.14), (.13, 2.40), (.10, 2.48), (0, 2.50)], la, (0, -2.3 + .2, kz + 2.4), n=48); tour('oeil', [(0, .10), (.05, .10), (.07, .08), (.07, 0)], la, (0, -2.1 - .11, kz + 2.4 + 2.28), (PI / 2, 0, 0), n=32); tube('antenne', [(0, .1, kz + 2.4), (0, .1, kz + 4.9)], np.array([.030, .012]), ac, 12); sphere('feu', .07, lueur('feu rouge', (1, .06, .03), 9), (0, .1, kz + 4.95), n=20); [tour('evacuation', [(.16, 0), (.16, .35, 'v'), (.22, .40), (.22, .55), (.12, .60), (0, .61)], no, (0, y, kz + 2.45), n=36) for y in (-.6,)]
    for s in (-1, 1): tour('projecteur', [(.05, 0), (.16, .06), (.20, .22, 'v'), (.21, .25), (.18, .26)], la, (s * .45, -4.18, kz + 1.5), (PI / 2, 0, 0), n=44); tour('optique', [(0, .27), (.10, .265), (.18, .25)], lueur('projecteur', (.9, .95, 1.0), 12), (s * .45, -4.18, kz + 1.5), (PI / 2, 0, 0), n=36, fil=False)
    # le pont promenade, lattes de teck et mains courantes
    te = bois('chene')
    for y0, y1 in ((-11.0, -4.6), (1.6, 9.0)):
        for i in range(9): x = (i - 4) * .185; planche('latte', (y1 - y0, .172, .05), te, (x, (y0 + y1) / 2, float(zc(np.array((y0 + y1) / 2))) + R + .16), (0, 0, PI / 2), .008, .003)
        [planche('lisse', (y1 - y0 + .1, .30, .10), no, (s * .82, (y0 + y1) / 2, z0 + R + .06), (0, 0, PI / 2), .02, 0) for s in (-1, 1)]
        for s in (-1, 1): tube('filiere', [(s * .92, y0, z0 + R + 1.05), (s * .92, y1, z0 + R + 1.05)], .022, la, 12); [tube('chandelier', [(s * .92, y, z0 + R - .10), (s * .92, y, z0 + R + 1.05)], .018, la, 12) for y in np.linspace(y0, y1, 6)]
    # ailerons, safrans, hélice sous tuyère
    aile = lambda c, e: [(0, 0), (c, .12 * c), (c, .75 * c), (.7 * c, c), (0, 1.15 * c)]
    def aileron(nom, p, l, c0, c1, ep, rot):
        def f(u, v): a = u * TAU; c = c0 + (c1 - c0) * v; t = .5 - .5 * np.cos(a); th = ep * (1 - .45 * v) * (2.6 * np.sqrt(t + 1e-9) * (1 - t) ** .8) * np.sign(np.sin(a)) * .5 * (np.abs(np.sin(a)) > 1e-6); fin = np.sqrt(np.clip(1 - np.clip((v - .93) / .07, 0, 1) ** 2, 0.02, 1)); return np.stack([v * l, (t - .35) * c * (1 - .25 * (1 - fin)) + .25 * (c0 - c), th * fin], 1)
        o = nappe(nom, f, 60, 40, no); return place(o, p, rot)
    for s in (-1, 1): aileron('barre avant', (s * 3.05, -12.2, z0 - .55), 1.75, 1.7, 1.25, .26, (0, 0 if s > 0 else PI, 0)); aileron('barre arriere', (s * .55, 14.9, z0 + .45), 2.7, 2.1, 1.3, .28, (0, 0 if s > 0 else PI, 0))
    aileron('gouvernail', (0, 14.9, z0 + .9), 3.0, 2.2, 1.3, .30, (0, -PI / 2, 0)); aileron('quille', (0, 14.6, z0 + .2), 2.4, 2.0, 1.4, .30, (0, PI / 2, 0)); zp = float(zc(np.array(18.0)))
    tour('moyeu', [(.30, -.10), (.34, .0), (.36, .40), (.30, .70), (.18, .95), (.05, 1.08), (0, 1.10)], cu, (0, 17.85, zp), (-PI / 2, 0, 0), n=60)
    for i in range(5):
        def f(u, v, b=i * TAU / 5): r_ = .28 + 1.42 * v; c = .80 * np.sin(np.clip(v * .86 + .14, 0, 1) * PI) ** .7 + .10; pas_ = 1.05 - .62 * v; w = (u - .5) * c; a = b + .35 * v ** 1.5 + w * np.cos(pas_) / r_; return np.stack([r_ * np.cos(a), 18.2 + w * np.sin(pas_), zp + r_ * np.sin(a)], 1)
        nappe('pale', f, 26, 40, cu, .045)
@asset('tribune-officielle', 'rue', 'la tribune officielle de la Grande Parade : tentures bordeaux, dais rayé, potelets dorés, « PORKONIA » en lettres')
def _():
    W, D, Hp = 15.2, 5.6, 1.70; dor = metal('or'); bo = drap('velours bordeaux', (.33, .010, .030), (.16, .004, .014)); ga = GM('galon or', (.78, .55, .19), (.50, .32, .09), .5, 'tissu', 220, .0008); te = bois('chene'); bl = peint((.72, .68, .58), .6); r1, r2 = drap('raie rouge', (.50, .020, .035), (.36, .010, .020)), drap('raie blanche', (.80, .76, .66), (.66, .60, .50))
    for i in range(34): planche('plancher', (W, D / 34 - .005, .05), te, (0, -D / 2 + (i + .5) * D / 34, Hp), ar=.005, jeu=.003, coupes=20)
    planche('rive', (W + .16, .10, .22), bl, (0, -D / 2 - .05, Hp - .06), ar=.02, jeu=0); [planche('rive', (D + .1, .10, .22), bl, (s * (W / 2 + .03), 0, Hp - .06), (0, 0, PI / 2), .02, 0) for s in (-1, 1)]
    # la tenture : plis vrais, festons et franges
    def tenture(o, u, l, h, k):
        u = np.array(u, float); n = np.cross(u, [0, 0, 1.0]); f = lambda a, v: np.array(o) + u * (a * l)[:, None] + n * (.05 + .055 * np.sin(a * k * TAU) + .025 * np.sin(a * k * 2.3 * TAU + 1) * v)[:, None] - np.array([0, 0, h]) * v[:, None]; nappe('tenture', f, int(k * 16), 14, bo, .008); nappe('galon', lambda a, v: f(a, .955 + v * .03) + n * .012, int(k * 16), 3, ga, .006); m = max(1, round(l / 1.9))
        for i in range(m):      # un feston entre deux cocardes
            def g(a, v, i=i): s = (i + a) * l / m; ch = 4 * a * (1 - a); return np.array(o) + u * s[:, None] + n * (.15 + .07 * ch * np.sin(v * PI) + .012 * np.sin(v * 22) * ch)[:, None] - np.array([0, 0, 1.0]) * ((.02 + .16 * v) + ch * (.18 + .34 * v))[:, None]
            nappe('feston', g, 40, 36, r1 if False else bo, .008); a = np.linspace(0, 1, 60); P = g(a, np.ones(60)); tube('frange', P, .016, ga, 10); [tube('brin', [P[j] + n * .0, P[j] + n * .006 + [0, 0, -.07]], np.array([.007, .010]), ga, 6) for j in range(0, 60, 1)]
        for i in range(m + 1): p = np.array(o) + u * (i * l / m) + n * .20 - [0, 0, .06]; tour('cocarde', [(0, .05), (.05, .05), (.06, .03, 'v'), (.10, .035), (.11, .015, 'v'), (.16, .02), (.165, 0)], ga, p, tuple(Vector(n).to_track_quat('Z', 'Y').to_euler()), n=48, deforme=lambda v: v * (1 + .05 * np.cos(np.arctan2(v[:, 1], v[:, 0]) * 24) * (np.hypot(v[:, 0], v[:, 1]) > .07))[:, None])
    tenture((-W / 2 - .05, -D / 2 - .10, Hp - .02), (1, 0, 0), W + .1, 1.60, 34); [tenture(((-W / 2 - .08), D / 2, Hp - .02) if s < 0 else (W / 2 + .08, -D / 2, Hp - .02), (0, s, 0), D, 1.60, 13) for s in (-1, 1)]
    # garde-corps doré et ses balustres
    zz = Hp + .05; bal = [(.055, 0), (.055, .04, 'v'), (.028, .07), (.048, .20), (.052, .30), (.024, .52), (.030, .58, 'v'), (.045, .62), (.045, .70), (0, .70)]
    for x in np.linspace(-W / 2 + .25, W / 2 - .25, 40): tour('balustre', bal, dor, (x, -D / 2 + .10, zz + .06), n=24)
    [planche('main', (W, .13, .07), bl, (0, -D / 2 + .10, z), ar=.02, jeu=0) for z in (zz + .03, zz + .80)]
    # le dais : huit colonnes, toile rayée en pente, lambrequin, faîtage de boules
    Z0, Z1 = 4.45, 5.30
    for x in np.linspace(-W / 2 + .12, W / 2 - .12, 5):
        for y in (-D / 2 + .10, D / 2 - .15): tour('colonne', [(.13, zz), (.13, zz + .10, 'v'), (.085, zz + .16), (.075, zz + .30, 'v'), (.055, zz + .34), (.050, Z0 - .25), (.075, Z0 - .20, 'v'), (.055, Z0 - .15), (.10, Z0 - .02), (.10, Z0)], dor, (x, y, 0), n=40, lis=4)
    nr = 34; X = np.linspace(-W / 2 - .45, W / 2 + .45, nr + 1); y0, y1, ym = -D / 2 - .75, D / 2 + .45, -.15
    for i in range(nr):
        m = r1 if i % 2 == 0 else r2; a, b = X[i], X[i + 1]
        for ya, yb in ((y0, ym), (y1, ym)):
            def f(u, v, ya=ya, yb=yb): x = a + (b - a) * u; k = abs((x + W / 2) * 4 / W % 1 - .5) * 2; return np.stack([x, ya + (yb - ya) * v, Z0 + (Z1 - Z0) * v - .10 * np.sin(v * PI) * (1 - .5 * k)], 1)
            nappe('toile', f, 6, 24, m, .010)
            nappe('lambrequin', lambda u, v, ya=ya: np.stack([a + (b - a) * u, ya + 0 * u + (.02 if ya > 0 else -.02) * np.sin(v * 2 + i), Z0 - v * (.26 + .14 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)))], 1), 12, 8, m, .010)
        tube('galon', [(a + (b - a) * u, y0 - .012, Z0 - .26 - .14 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2))) for u in np.linspace(0, 1, 12)], .013, ga, 8)
    for s in (-1, 1): x = s * (W / 2 + .45); nappe('pignon', lambda u, v: np.stack([0 * u + x + .02 * np.sin(u * 18), y0 + (y1 - y0) * u, Z0 - .30 * v + (1 - v) * (Z1 - Z0) * np.where(y0 + (y1 - y0) * u < ym, u * (y1 - y0) / (ym - y0), (1 - u) * (y1 - y0) / (y1 - ym))], 1), 90, 14, r1, .010)
    tube('faitage', [(X[0], ym, Z1 + .02), (X[-1], ym, Z1 + .02)], .045, dor, 20); [sphere('boule', .10, dor, (x, ym, Z1 + .12), n=32) for x in np.linspace(X[0], X[-1], 7)]
    planche('bandeau', (6.4, .10, .86), GM('laque du bandeau', (.30, .010, .028), (.20, .006, .018), .22, 'metal', 40, .0004, usure=(.35, .22, .10)), (0, -D / 2 - .86, Z0 - .02), ar=.03, jeu=0); moulure_ = [(-3.2, -.43), (3.2, -.43), (3.2, .43), (-3.2, .43)]; tube('cadre', [(x, -D / 2 - .92, Z0 - .02 + z) for x, z in moulure_], .035, dor, 14, True); lettrage('nom', 'PORKONIA', .52, .09, dor, (0, -D / 2 - .955, Z0 - .28), ar=.014)
    # l'estrade : fauteuils d'honneur et pupitre
    for i in range(7):
        x = (i - 3) * 1.55; y = .9; h_ = 1.0 if i != 3 else 1.28; planche('assise', (.62, .60, .13), bo, (x, y, zz + .47), ar=.05, jeu=0, seg=4); ro_ = lambda l, k=1.0: [(-l, 0)] + [(l * math.cos(a), (.56 + .27 * k * math.sin(a) ** .85) * h_) for a in np.linspace(PI, 0, 34)] + [(l, 0)]
        contour('dossier', ro_(.31), .09, bo, (x, y + .31, zz + .50), ar=.03); contour('garniture', [(p * .86, .035 + q * .92) for p, q in ro_(.31)], .11, bo, (x, y + .295, zz + .50), ar=.052); B_ = [(p, q) for p, q in ro_(.32, 1.05)]; tube('cadre', [(x + p, y + .25, zz + .50 + q) for p, q in B_], .024, dor, 14)
        Q_ = np.array(ro_(.245, .90)); l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q_, axis=0), axis=1))]; [sphere('clou', (.0085, .006, .0085), dor, (x + np.interp(t, l_, Q_[:, 0]), y + .237, zz + .50 + np.interp(t, l_, Q_[:, 1])), n=8) for t in np.arange(.03, l_[-1], .05)]
        for s in (-1, 1): tube('bras', courbe([(x + s * .33, y + .28, zz + .78), (x + s * .35, y - .05, zz + .80), (x + s * .34, y - .27, zz + .74), (x + s * .315, y - .275, zz + .44)], 24), .026, dor, 14); [tour('pied', [(.018, 0), (.030, .06), (.022, .20), (.036, .40), (.036, .42)], dor, (x + s * .27, y + q * .25, zz), n=24) for q in (-1, 1)]
        if i == 3: couronne('couronne', zz + .52 + .82 * h_, .11, dor, (x, y + .31), 5, .13)
    contour('pupitre', [(-.36, 0), (.36, 0), (.30, .20), (.30, 1.02), (.38, 1.12), (-.38, 1.12), (-.30, 1.02), (-.30, .20)], .42, bois('fonce'), (0, -D / 2 + .85, zz), ar=.015); planche('tablette', (.86, .56, .04), bois('fonce'), (0, -D / 2 + .85, zz + 1.17), (.28, 0, 0), .010); groin('groin', (0, -D / 2 + .62, zz + .66), .15, dor); tube('micro', courbe([(.10, -D / 2 + .80, zz + 1.18), (.12, -D / 2 + .72, zz + 1.40), (.05, -D / 2 + .62, zz + 1.52)], 24), .009, metal('acier'), 12); sphere('capsule', (.028, .028, .042), GM('mousse noire', (.02, .02, .02), (.01, .01, .01), .9, 'tissu', 90, .002), (.04, -D / 2 + .60, zz + 1.54), n=24)
    for i in range(7): z = i * Hp / 7; planche('marche', (1.8, .32, Hp / 7), bl, (W / 2 - 1.6, D / 2 + .28 * (6 - i) + .20, z + Hp / 14), ar=.012, jeu=.002)
@asset('enseigne-geante', 'rue', "l'enseigne « TOUJOURS PLUS » du boulevard : deux pylônes en treillis, ampoules une à une, cadre de néon rose")
def _():
    fe = GM('acier peint', (.085, .090, .105), (.045, .048, .058), .50, 'metal', 40, .002, usure=(.22, .09, .04)); fo = GM('laque de nuit', (.030, .010, .026), (.016, .005, .014), .22, 'metal', 20, .0006); dor = metal('or'); W, H, Z = 22.6, 9.6, 15.2; X = 7.6
    for s in (-1, 1):
        x = s * X; planche('massif', (3.2, 2.9, .8), pierre_t('beton', (.40, .39, .37), (.27, .26, .25)), (x, 0, .4), ar=.06, jeu=.01); c = [(x + a * .95, b * .85) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Hz = 24.6
        for a, b in c: planche('membrure', (Hz - .8, .24, .24), fe, (a, b, (Hz + .8) / 2), (0, PI / 2, 0), .02, 0); planche('platine', (.55, .55, .06), fe, (a, b, .83), ar=.01, jeu=0); [tour('ecrou', [(0, .10), (.045, .10), (.05, .08), (.05, 0)], metal('acier'), (a + p * .19, b + q * .19, .86), n=6, lis=2) for p in (-1, 1) for q in (-1, 1)]
        n = 11; zz = np.linspace(.9, Hz, n + 1)
        for i in range(n):
            for j in range(4):
                a, b = np.array(c[j]), np.array(c[(j + 1) % 4])
                for p, q in ((a, b), (b, a)): tube('diagonale', [(*p, zz[i]), (*q, zz[i + 1])], .045, fe, 10)
                tube('traverse', [(*a, zz[i + 1]), (*b, zz[i + 1])], .055, fe, 10); [planche('gousset', (.34, .03, .34), fe, ((a[0] * (1 - t) + b[0] * t), (a[1] * (1 - t) + b[1] * t), zz[i + 1]), (0, PI / 4, 0 if j % 2 == 0 else PI / 2), .006, 0) for t in (.07, .93)] if j < 2 else None
    planche('panneau', (W, .55, H), fo, (0, -1.35, Z + H / 2 - .4), ar=.05, jeu=0); P = [(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)]; zp = Z - .4
    for i in range(9): x = -W / 2 + (i + .5) * W / 9; planche('nervure', (H - .3, .16, .16), fe, (x, -1.0, zp + H / 2), (0, PI / 2, 0), .01, 0)
    [planche('lisse', (W - .3, .18, .18), fe, (0, -.92, zp + z), ar=.01, jeu=0) for z in (1.2, H / 2, H - 1.2)]
    pr = [(0, -.10), (.16, -.10), (.22, -.04), (.22, .55), (.16, .62), (0, .62)]
    def cadre(e, r, m, y): q = rect(W - 2 * e, H - 2 * e, .55, k=28); tube('neon', [(x, y, zp + H / 2 + z) for x, z in q], r, m, 16, True)
    ro = lueur('neon rose', (1.0, .16, .46), 9.0); cadre(.32, .070, ro, -1.74); cadre(.62, .045, ro, -1.72)
    for z in (-.07, H + .07): planche('rive', (W + .4, .80, .14), dor, (0, -1.35, zp + z), ar=.03, jeu=0)
    for x in (-W / 2 - .07, W / 2 + .07): planche('rive', (H + .3, .80, .14), dor, (x, -1.35, zp + H / 2), (0, PI / 2, 0), .03, 0)
    # les lettres : boîtiers dorés, ampoules posées le long de chaque trait
    def mots(t, h, z):
        f = F(400); w = f.getlength(t); im = Image.new('L', (int(w) + 80, 560), 0); ImageDraw.Draw(im).text((40, 440), t, font=f, fill=255, anchor='ls'); cap = -f.getbbox('H', anchor='ls')[1]; k = h / cap; lettrage('lettres', t, h * 1.0, .34, GM('laque rouge', (.46, .014, .030), (.32, .008, .020), .2, 'metal', 30, .0005), (0, -1.78, z), ar=.03)
        from scipy.ndimage import distance_transform_edt as edt; from skimage.morphology import skeletonize
        a = np.array(im) > 127; d = edt(a); sk = np.argwhere(skeletonize(a) & (d > 10)); g = np.random.default_rng(3); pris = []; pas = .30 / k
        for r_, c_ in sk[np.lexsort((sk[:, 0], sk[:, 1]))]:
            if all((r_ - p) ** 2 + (c_ - q) ** 2 > pas ** 2 for p, q in pris[-90:]): pris.append((r_, c_))
        return [((c_ - 40 - w / 2) * k, -1.965, z + (440 - r_) * k) for r_, c_ in pris]
    B = mots('TOUJOURS', 2.45, zp + 5.45) + mots('PLUS', 3.2, zp + 1.25); ampoules(B, .068, dor)
    ampoules([(x, -1.78, z) for x in np.linspace(-W / 2 + .05, W / 2 - .05, 62) for z in (zp - .07, zp + H + .07)] + [(x, -1.78, z) for z in np.linspace(zp + .5, zp + H - .5, 25) for x in (-W / 2 - .07, W / 2 + .07)], .062, dor)
    for s in (-1, 1):
        for q in (-1, 1): x = s * 6.8 + q * 1.35; [None]
        tour('fleche', [(.34, 24.6), (.34, 24.8, 'v'), (.16, 25.0), (.12, 25.6), (.30, 25.9, 'v'), (.36, 26.0), (.30, 26.1)], dor, (s * X, 0, 0), n=48); sphere('globe', .66, lueur('globe', (1.0, .84, .58), 5), (s * X, 0, 26.6), n=48); tube('croisillon', [(s * X + .69 * C(t), .0, 26.6 + .69 * S(t)) for t in np.linspace(0, TAU, 60)[:-1]], .03, dor, 10, True); tube('croisillon', [(s * X, .69 * C(t), 26.6 + .69 * S(t)) for t in np.linspace(0, TAU, 60)[:-1]], .03, dor, 10, True); couronne('couronne', 27.18, .24, dor, (s * X, 0), 5, .30)
    planche('passerelle', (W, .9, .06), fe, (0, -.45, zp - .25), ar=.01, jeu=0); [tube('garde', [(-W / 2, 0, zp - .25 + z), (W / 2, 0, zp - .25 + z)], .025, fe, 10) for z in (.55, 1.05)]; [tube('garde', [(x, 0, zp - .25), (x, 0, zp + .80)], .025, fe, 10) for x in np.linspace(-W / 2, W / 2, 16)]
    [tube('echelle', [(X + .95 + .02, k * .22, 1.0), (X + .97, k * .22, zp)], .022, fe, 10) for k in (-1, 1)]; [tube('barreau', [(X + .97, -.22, z), (X + .97, .22, z)], .016, fe, 8) for z in np.arange(1.2, zp, .33)]


# ---------------------------------------------------------------- monuments
@une
def bronze(): return GM('bronze', (.26, .135, .060), (.13, .066, .030), .36, 'metal', 50, .0006, extra=lambda m, c, r, h: (m.mix(m.math('MULTIPLY', m.seuil(m.math('ADD', m.creux(.03), m.math('MULTIPLY', m.bruit(m.rep(), 14, 6, .6), .5)), .42, .75), .65), c, (.10, .235, .185)), r, h), met=.88)
def plaque(lignes, w, h, pos, rot=(0, 0, 0), courbure=None):
    """Plaque de bronze : cadre mouluré, quatre rosaces, lettres en relief."""
    n0 = len(A.PIECES); b = bronze(); dor = metal('laiton'); planche('plaque', (w, .06, h), b, ar=.02, jeu=0, coupes=24 if courbure else None); tube('cadre', [(x, -.035, z) for x, z in rect(w - .10, h - .10, .04, k=4)], .022, dor, 12, True); [sphere('rosace', (.055, .03, .055), dor, (s * (w / 2 - .14), -.04, q * (h / 2 - .14)), n=24) for s in (-1, 1) for q in (-1, 1)]; tot = sum(x[1] for x in lignes) * 1.45; z = tot / 2
    for t, k in lignes: z -= k * 1.22; lettrage('gravure', t, k, .035, dor, (0, -.045, z), ar=.005); z -= k * .23
    for o in A.PIECES[n0:]:
        if courbure: v = np.array([p.co[:] for p in o.data.vertices]); a = v[:, 0] / courbure; r = courbure - v[:, 1]; o.data.vertices.foreach_set('co', np.c_[r * np.sin(a), courbure - r * np.cos(a), v[:, 2]].astype(np.float32).ravel()); o.data.update()
        o['sorte'] = 'fini'; place(o, pos, rot)
def sur(M_, f, *a, **k):
    """Dessine f dans son repère (façade vers -y) puis pose le tout."""
    n0 = len(A.PIECES); f(*a, **k)
    for o in A.PIECES[n0:]: o.data.transform(M_); o.data.update()
@asset('porc-couronne', 'monuments', 'le Porc couronné : le porc d’or sur son tambour de marbre cannelé, frise rouge et or, plaque de bronze')
def _():
    ma, dor = marbre(), metal('or'); no = GM('oeil', (.010, .009, .010), (.004, .004, .004), .05, 'lisse', 20, .0001); an = lambda r, z0, z1, m=ma, nez=.10: tour('degre', [(0, z0), (r - .06, z0), (r - .05, z0 + .03), (r - .05, z1 - .22), *quart((r - .05, z1 - .20), (r + nez - .05, z1 - .10)), (r + nez - .05, z1 - .04), (r + nez - .09, z1), (0, z1)], m, n=144, lis=4)
    an(5.36, 0, .62); an(4.55, .62, 1.24); an(3.85, 1.24, 1.86)
    n = 32; tour('tambour', [(3.55, 1.86), (3.55, 2.02, 'v'), *quart((3.55, 2.05), (3.36, 2.16), True), (3.28, 2.24), (3.22, 2.34), (3.20, 4.36), (3.26, 4.44), (3.40, 4.50), (3.40, 4.56)], ma, n=n * 12, lis=5, deforme=lambda v: v * np.c_[(1 - .040 * np.clip((v[:, 2] - 2.36) / .10, 0, 1) * np.clip((4.32 - v[:, 2]) / .10, 0, 1) * np.abs(np.sin(np.arctan2(v[:, 1], v[:, 0]) * n / 2)) ** .6)] * 1.0 if False else np.c_[v[:, :2] * (1 - .040 * np.clip((v[:, 2] - 2.36) / .10, 0, 1) * np.clip((4.32 - v[:, 2]) / .10, 0, 1) * np.abs(np.sin(np.arctan2(v[:, 1], v[:, 0]) * n / 2)) ** .6)[:, None], v[:, 2]])
    ro = GM('email rouge', (.46, .016, .034), (.30, .008, .020), .12, 'lisse', 30, .0006); k = 60
    for i in range(k): a = (i + .5) * TAU / k; m = ro if i % 2 else dor; planche('frise', (TAU * 3.42 / k - .02, .12, .40), m, (3.42 * S(a), -3.42 * C(a), 4.80), (0, 0, a), .018, 0)
    for z in (4.575, 5.025): tour('listel', [(3.36, z - .025), (3.50, z - .025), (3.53, z), (3.50, z + .025), (3.36, z + .025)], dor, n=144)
    tour('tablette', [(0, 5.04), (3.40, 5.04), *quart((3.44, 5.06), (3.80, 5.26)), (3.86, 5.27), (3.88, 5.30), (3.88, 5.50), (3.84, 5.54), (0, 5.56)], ma, n=144, lis=4)
    t = np.linspace(0, TAU, 420)[:-1]; [tube('cordage', np.stack([(3.36 + .055 * np.cos(t * 70 + q)) * np.cos(t), (3.36 + .055 * np.cos(t * 70 + q)) * np.sin(t), 3.16 + .055 * np.sin(t * 70 + q)], 1), .055, dor, 10, True) for q in (0, TAU / 3, 2 * TAU / 3)] if False else corde_or(3.36, 3.60, .085, dor)
    plaque([('LE PORC COURONNÉ', .20), ('DOUZI CITY', .17)], 2.9, 1.05, (0, -3.24, 2.92), courbure=3.24)
    porc([dor, no, dor], 5.72, (0, .15, 5.56), pas=.011, faces=110000)
def corde_or(R, z, r, m):
    """Un vrai cordage à trois torons autour d'un tambour."""
    n = 900; t = np.linspace(0, TAU, n + 1)[:-1]; k = round(TAU * R / (r * 5.2))
    for q in range(3): a = t * k + q * TAU / 3; e = R + r + r * .52 * np.cos(a); tube('toron', np.stack([e * np.cos(t), e * np.sin(t), z + r * .52 * np.sin(a)], 1), r * .56, m, 8, True)
@asset('statue-du-porc', 'monuments', 'la statue de la Place du Porc : porc de chrome couronné d’or sur socle de pierre à degrés')
def _():
    pi = pierre_t('pierre grise', (.40, .39, .365), (.27, .26, .24)); ch = GM('chrome', (.86, .87, .89), (.76, .78, .82), .085, 'metal', 30, .0002, met=1.0, force=.4); dor = metal('or'); no = GM('oeil', (.010, .009, .010), (.004, .004, .004), .05, 'lisse', 20, .0001); W, D = 7.0, 9.8
    def degre(w, d, z0, h, k):      # une assise de blocs posés en couronne
        for s in (-1, 1):
            e = np.linspace(-w / 2, w / 2, k[0] + 1); [planche('bloc', (b - a - .012, .80, h - .008), pi, ((a + b) / 2, s * (d / 2 - .40), z0 + h / 2), ar=.022, jeu=.004) for a, b in zip(e[:-1], e[1:])]; e = np.linspace(-d / 2 + .81, d / 2 - .81, k[1] + 1); [planche('bloc', (b - a - .012, .80, h - .008), pi, (s * (w / 2 - .40), (a + b) / 2, z0 + h / 2), (0, 0, PI / 2), .022, .004) for a, b in zip(e[:-1], e[1:])]
    degre(W, D, 0, .36, (4, 4)); degre(W - 1.0, D - 1.0, .36, .36, (3, 4)); w, d = W - 2.2, D - 2.4; moulure('base', carre(w, d), [(.16, 0), (.16, .10), *quart((.16, .12), (.02, .24), True), (0, .26)], pi, z=.72)
    for u, l, o in (((1, 0, 0), w, (-w / 2, -d / 2, .96)), ((0, 1, 0), d, (w / 2, -d / 2, .96)), ((-1, 0, 0), w, (w / 2, d / 2, .96)), ((0, -1, 0), d, (-w / 2, d / 2, .96))): mur('parement', o, u, l, 1.22, pi, (1.3, .61), .30, .012, .02)
    planche('ame', (w - .1, d - .1, 2.0), pi, (0, 0, 1.1), ar=.01); moulure('corniche', carre(w, d), [(-.2, 0), (.02, 0), *quart((.02, .02), (.22, .16)), (.26, .17), (.28, .19), (.28, .38), (.25, .42), (-1.2, .46)], pi, z=2.18); planche('dessus', (w - 1.4, d - 1.4, .30), pi, (0, 0, 2.55), ar=.025, jeu=0)
    plaque([('LE PORC', .27), ('PLACE DU PORC', .15), ('DOUZI CITY', .11)], 2.5, .92, (0, -d / 2 - .035, 1.56)); [plaque([('LE PORC', .27), ('PLACE DU PORC · DOUZI CITY', .15)], 4.2, .92, (s * (w / 2 + .035), 0, 1.56), (0, 0, s * PI / 2)) for s in (-1, 1)]; plaque([('DOUZI CITY', .24)], 2.5, .92, (0, d / 2 + .035, 1.56), (0, 0, PI))
    porc([ch, no, dor], 4.78, (0, .15, 2.68), pas=.011, faces=100000)
@asset('cube-de-porc', 'monuments', 'le Cube de Porc, 120 mètres d’arête : couenne dorée, gras et maigre en strates, persillé')
def _():
    H = 118.0; w = 58.5; m = N('cube de porc'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); x, y, z = s.outputs; xy = m.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: m.math('MULTIPLY', z, .25)}).outputs[0]; va = m.bruit(xy, .022, 3, .5); va2 = m.bruit(xy, .075, 4, .55); zz = m.math('ADD', z, m.math('ADD', m.math('MULTIPLY_ADD', va, 34, -17), m.math('MULTIPLY_ADD', va2, 7, -3.5))); ec = m.n('ShaderNodeCombineXYZ', {0: m.math('MULTIPLY', x, .022), 1: m.math('MULTIPLY', y, .022), 2: m.math('MULTIPLY', zz, .20)}).outputs[0]; st = m.bruit(ec, 1, 6, .62, .5); b1 = m.math('MULTIPLY', m.seuil(zz, 56, 50), 1.0); b2 = m.math('MULTIPLY', m.seuil(zz, 66, 70), m.seuil(zz, 86, 82)); bande = m.math('MAXIMUM', b1, b2); ma = m.math('MULTIPLY', bande, m.math('SUBTRACT', 1.0, m.seuil(st, .545, .60))); b3 = m.math('MULTIPLY', m.seuil(zz, 88, 93), m.math('MULTIPLY', m.seuil(zz, 101, 97), m.seuil(st, .62, .57))); ma = m.math('MAXIMUM', ma, m.math('MULTIPLY', b3, 0.0))
    fi = m.bruit(m.n('ShaderNodeCombineXYZ', {0: m.math('MULTIPLY', x, .10), 1: m.math('MULTIPLY', y, .10), 2: m.math('MULTIPLY', zz, 1.6)}).outputs[0], 1, 7, .66); pe = m.seuil(m.bruit(p, .42, 6, .62, 1.0), .610, .655); f = m.bruit(p, 2.6, 5, .6); g = m.bruit(p, .11, 6, .62); mai = m.rampe(m.math('ADD', m.math('MULTIPLY', fi, .7), m.math('MULTIPLY', g, .3)), [(.30, (.235, .022, .030)), (.48, (.42, .060, .062)), (.64, (.58, .135, .125)), (.80, (.70, .29, .25))]); mai = m.mix(m.math('MULTIPLY', pe, .85), mai, (.80, .60, .52)); gra = m.rampe(m.math('ADD', m.math('MULTIPLY', g, .65), m.math('MULTIPLY', fi, .35)), [(.30, (.80, .60, .52)), (.50, (.86, .74, .64)), (.72, (.90, .83, .74))]); col = m.mix(ma, gra, mai)
    ch = m.seuil(zz, 0, 1); co = m.seuil(m.math('ADD', z, m.math('MULTIPLY_ADD', va2, 5, -2.5)), H - 5.2, H - 4.2); vo = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': .55}, feature='F1').outputs['Distance']; po = m.math('SUBTRACT', 1.0, m.seuil(vo, .10, .26)); cc = m.rampe(m.math('ADD', m.math('MULTIPLY', g, .7), m.math('MULTIPLY', f, .3)), [(.30, (.36, .125, .035)), (.50, (.62, .29, .095)), (.72, (.80, .48, .20))]); cc = m.mix(m.math('MULTIPLY', po, .6), cc, (.17, .055, .018)); col = m.mix(co, col, cc); col = m.mix(m.math('MULTIPLY', m.creux(4.0), .5), col, (.22, .040, .030)); re = m.math('ADD', m.math('MULTIPLY', fi, m.math('MULTIPLY_ADD', ma, .8, .25)), m.math('ADD', m.math('MULTIPLY', f, .25), m.math('MULTIPLY', m.math('MULTIPLY', po, co), -.7))); m = Q.famille(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .20, .20), m.math('MULTIPLY', co, .16)), 0, m.relief(re, .55, .8), sss=.35), 'peau', .9)
    b = lambda P: .9 * A._bruit(P, .05, 5) + .55 * A._bruit(P * [1, 1, 3], .10, 6) + .22 * A._bruit(P * [.5, .5, 4], .30, 7)
    def cube(P):      # un cube aux arêtes fondues, bombé par les strates
        q = P.copy(); r = 3.0; c = np.clip(q, [-w + r, -w + r, 0], [w - r, w - r, H - r]); d = q - c; l = np.linalg.norm(d, axis=1); l[l < 1e-9] = 1; n = d / l[:, None]; haut = c[:, 2]; e = b(c) + .5 * np.sin(haut * .16 + 1.4 * np.sin(c[:, 0] * .02) + 1.2 * np.cos(c[:, 1] * .021)); return c + n * (r + e)[:, None] * [1, 1, .55 if False else 1]
    n = 150; T = np.linspace(-1, 1, n); g = np.tan(T * PI / 4 * .999); P_ = []; Fa = []; k0 = 0
    for ax in range(5):
        a, b_ = np.meshgrid(T, T, indexing='ij'); a, b_ = a.ravel(), b_.ravel(); u = np.ones_like(a); z_ = (b_ + 1) / 2 * H; P = {0: (a * w, -u * w, z_), 1: (u * w, a * w, z_), 2: (-a * w, u * w, z_), 3: (-u * w, -a * w, z_), 4: (a * w, b_ * w, u * H)}[ax]; P = np.stack(P, 1); P_.append(P); Fa += [(k0 + i * n + j, k0 + (i + 1) * n + j, k0 + (i + 1) * n + j + 1, k0 + i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]; k0 += n * n
    V = cube(np.concatenate(P_)); V[:, 2] = np.maximum(V[:, 2], 0); o = A.maille('cube', V, Fa, m, repere=np.concatenate(P_), angle=80); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.02); bm.to_mesh(o.data); bm.free()
@asset('porte-des-pelerins', 'monuments', 'la porte des pèlerins du Cube, « COMPTEZ VOS PROCHES » : piles appareillées, linteau, corniche et deux globes')
def _():
    pi = pierre_t('pierre de la porte', (.50, .48, .43), (.34, .32, .28)); dor, br = metal('or'), bronze(); W, D = 17.6, 2.5; pil = 2.5; X = 6.65; Hp = 8.0
    for s in (-1, 1):
        x = s * X; moulure('socle', carre(pil, D, x), [(.22, 0), (.22, .52), (.19, .56), *quart((.19, .58), (.04, .74), True), (0, .78), (-.3, .80)], pi)
        for u, l, o in (((1, 0, 0), pil, (x - pil / 2, -D / 2, .78)), ((0, 1, 0), D, (x + pil / 2, -D / 2, .78)), ((-1, 0, 0), pil, (x + pil / 2, D / 2, .78)), ((0, -1, 0), D, (x - pil / 2, D / 2, .78))): mur('pile', o, u, l, Hp - 1.30, pi, (.95, .48), .26, .014, .024)
        planche('noyau', (pil - .16, D - .16, Hp - .3), pi, (x, 0, Hp / 2), ar=.01); moulure('imposte', carre(pil, D, x), [(-.3, 0), (.02, .0), (.02, .08), *quart((.02, .10), (.20, .26)), (.22, .27), (.22, .48), (-.3, .52)], pi, z=Hp - .52); groin('groin', (x, -D / 2 - .06, Hp * .60), .46, br)
        [tube('anneau', [(x + .34 * C(t), -D / 2 - .16 - .0, 2.5 + .34 * S(t)) for t in np.linspace(0, TAU, 50)[:-1]], .045, br, 14, True)]; sphere('mufle', (.13, .16, .13), br, (x, -D / 2 - .06, 2.84), n=28)
    z = Hp
    for u, l, o in (((1, 0, 0), W, (-W / 2, -D / 2 - .1, z)), ((-1, 0, 0), W, (W / 2, D / 2 + .1, z))): mur('architrave', o, u, l, .52, pi, (1.6, .52), .30, .012, .02); mur('frise', (o[0], o[1] * .985, z + .52), u, l, 1.78, pi, (4.4, 1.78), .30, .010, .016)
    for s in (-1, 1): mur('cote', (s * W / 2, -s * (D / 2 + .1), z), (0, s, 0), D + .2, 2.3, pi, (1.35, .58), .30, .012, .02)
    planche('ame', (W - .2, D, 2.25), pi, (0, 0, z + 1.13), ar=.01); moulure('corniche', carre(W, D + .2), [(-.3, 0), (.03, 0), (.03, .10), (.10, .12), (.10, .22), *quart((.12, .24), (.40, .46)), (.52, .48), (.54, .50), (.54, .72), (.50, .76), (-1.0, .86)], pi, z=z + 2.30); planche('toit', (W - .4, D - 1.2, .12), pi, (0, 0, z + 3.12), ar=.03)
    for i in range(33): planche('modillon', (.20, .30, .13), pi, ((i - 16) * W / 32.6, -D / 2 - .26, z + 2.60), ar=.015, jeu=.003); planche('modillon', (.20, .30, .13), pi, ((i - 16) * W / 32.6, D / 2 + .26, z + 2.60), ar=.015, jeu=.003)
    for s in (-1, 1): lettrage('devise', 'COMPTEZ VOS PROCHES', 1.02, .14, br, (0, s * (D / 2 + .15), z + .88), (0, 0, 0 if s < 0 else PI), ar=.02); [tube('filet', [(x_ * (W / 2 - .35), s * (D / 2 + .115), zz), (-x_ * (W / 2 - .35), s * (D / 2 + .115), zz)], .028, br, 12) for x_, zz in ((1, z + .66), (1, z + 2.14))]
    for s in (-1, 1): x = s * X; tour('pied', [(.52, 0), (.52, .10, 'v'), (.30, .14), (.20, .22), (.17, .34), (.30, .40, 'v'), (.32, .44)], br, (x, 0, z + 3.14), n=60); sphere('globe', .43, lueur('globe', (1.0, .86, .62), 6), (x, 0, z + 3.14 + .78), n=48); couronne('couronne', z + 3.14 + 1.14, .16, dor, (x, 0), 5, .20)
def lettres(t, W, H, D):
    dor = tole('or en feuilles', (1.0, .70, .27), (.86, .52, .15), .20, 1.0, pas=(1.9, 1.75), rivets=.24, sale=.45, joint=.012); fe = GM('ossature', (.060, .060, .066), (.030, .030, .034), .6, 'metal', 12, .003, extra=rouille_vive); pi = pierre_t('socle', (.42, .41, .38), (.29, .28, .26)); o = lettrage('lettres', t, H - .8, D - .5, dor, (0, 0, .8), ar=.22); v = np.array([p.co[:] for p in o.data.vertices]); k = (W - .4) / np.ptp(v[:, 0]); v[:, 0] = (v[:, 0] - (v[:, 0].min() + v[:, 0].max()) / 2) * k; v[:, 2] = .8 + (v[:, 2] - v[:, 2].min()) * (H - .8) / np.ptp(v[:, 2]); o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update(); a = o.data.attributes['repere']; a.data.foreach_set('vector', v.astype(np.float32).ravel())
    n = int(W / 2.6); e = np.linspace(-W / 2, W / 2, n + 1); [planche('socle', (b - a_ - .02, D, .62), pi, ((a_ + b) / 2, 0, .31), ar=.05, jeu=.008) for a_, b in zip(e[:-1], e[1:])]; [planche('rail', (W - .6, .22, .20), fe, (0, y, .71), ar=.02, jeu=0) for y in (-.55, .55)]
    # derrière et dessus : la rampe de projecteurs qui les éclaire
    for x in np.linspace(-W / 2 + 1.6, W / 2 - 1.6, int(W / 5)): tour('projecteur', [(.05, 0), (.16, .04), (.20, .24, 'v'), (.22, .26), (.19, .28)], fe, (x, -D / 2 + .22, .78), (.35, 0, 0), n=36); tour('optique', [(0, .285), (.10, .28), (.185, .265)], lueur('projecteur', (1.0, .86, .60), 10), (x, -D / 2 + .22, .78), (.35, 0, 0), n=32, fil=False)
@asset('lettres-porkonia', 'monuments', 'les lettres géantes « PORKONIA », 82 mètres d’or en feuilles rivetées')
def _(): lettres('PORKONIA', 82.6, 10.9, 2.4)
@asset('lettres-douzi-city', 'monuments', 'les lettres géantes « DOUZI CITY », 80 mètres d’or en feuilles rivetées')
def _(): lettres('DOUZI CITY', 79.9, 10.5, 2.3)
@asset('arc-toujours-plus', 'monuments', "l'arc de triomphe de la Grande Parade : pierre de taille, « TOUJOURS PLUS » en or, guirlandes de fanions sous la voûte")
def _():
    pi = pierre_t('pierre de l arc', (.62, .575, .485), (.45, .405, .33), 1.4); dor, br = metal('or'), bronze(); W, D = 35.6, 8.0; ro = 7.2; zi = 10.4; Zc = 19.6; Za = 25.0; g = [arche(W / 2, ro, zi)]
    moulure('socle', carre(W, D)[:1] + [(-ro, -D / 2), (-ro, D / 2)] + [(-W / 2, D / 2)], [(.42, 0), (.42, 1.2), (.38, 1.26), *quart((.36, 1.28), (.08, 1.60), True), (.05, 1.66), (-.2, 1.70)], pi); moulure('socle', [(ro, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (ro, D / 2)], [(.42, 0), (.42, 1.2), (.38, 1.26), *quart((.36, 1.28), (.08, 1.60), True), (.05, 1.66), (-.2, 1.70)], pi)
    te = [lambda z, h=zi - 0: None if z > zi + ro + 1.35 else (W / 2 - (ro if z < zi else math.sqrt(max(1e-6, (ro + (1.35 if z > zi else 0)) ** 2 - (z - zi) ** 2))), W / 2 + (ro if z < zi else math.sqrt(max(1e-6, (ro + (1.35 if z > zi else 0)) ** 2 - (z - zi) ** 2))))]
    for u, o in (((1, 0, 0), (-W / 2, -D / 2, 0)), ((-1, 0, 0), (W / 2, D / 2, 0))): mur('parement', o, u, W, Zc, pi, (1.55, .82), .42, .020, .040, te)
    for s in (-1, 1): mur('cote', (s * W / 2, -s * D / 2, 0), (0, s, 0), D, Zc, pi, (1.55, .82), .42, .020, .040); mur('jambage', (s * ro, s * D / 2, 0), (0, -s, 0), D, zi, pi, (1.35, .82), .42, .020, .040)
    e = np.linspace(-D / 2, D / 2, 6); [voussoirs('voute', (0, zi), ro, ro + (1.36 if i in (0, 4) else .9), a - (.10 if i == 0 else 0), b + (.10 if i == 4 else 0) - .02, 25, pi) for i, (a, b) in enumerate(zip(e[:-1], e[1:]))]
    c = np.array([(-W / 2 + .3, 0)]); q = [(W / 2 - .3, .1), (W / 2 - .3, Za - .2), (-W / 2 + .3, Za - .2), (-W / 2 + .3, .1), (-ro - .35, .1)] + [(-(ro + .35) * C(t), zi + (ro + .35) * S(t)) for t in np.linspace(0, PI, 40)] + [(ro + .35, .1)]; contour('noyau', q, D - .6, pi, ar=.01)
    [moulure('imposte', p, [(-.1, 0), (.08, 0), (.08, .14), *quart((.10, .16), (.34, .42)), (.36, .44), (.36, .74), (-.1, .80)], pi, z=zi - .8) for p in ([(-W / 2, -D / 2), (-ro, -D / 2), (-ro, D / 2), (-W / 2, D / 2)], [(ro, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (ro, D / 2)])]
    for s in (-1, 1):      # clefs, renommées en écu, colonnes engagées
        ry = 0 if s < 0 else PI; contour('clef', [(-.75, 0), (.75, 0), (1.05, 2.3), (-1.05, 2.3)], .9, pi, (0, s * (D / 2 + .22), zi + ro - .25), ar=.05); groin('groin', (0, s * (D / 2 + .70), zi + ro + 1.0), .62, dor, (0, 0, ry))
        for q in (-1, 1):
            for x in (q * 9.3, q * 16.2): y = s * (D / 2 + .55); planche('piedestal', (1.9, 1.5, 3.1), pi, (x, y - s * .02, 1.55), ar=.05); moulure('bandeau', carre(1.9, 1.5, x, y - s * .02), [(0, 0), (.12, .04), (.14, .08), (.14, .22), (0, .26)], pi, z=3.0); tour('colonne', [(.98, 3.25), (.98, 3.42, 'v'), (.86, 3.46), *quart((.90, 3.50), (.98, 3.62)), (.90, 3.74), (.80, 3.80), (.74, 3.95), (.72, 8.0), (.64, 15.7), (.70, 15.8, 'v'), (.66, 15.95)], pi, (x, y, 0), n=20 * 10, lis=4, deforme=cannele(20, .07, 4.0, 15.6)); chapiteau(x, y, 15.9, .66, dor); planche('tailloir', (1.95, 1.7, .30), pi, (x, y - s * .05, 17.70), ar=.05)
        planche('entablement', (W + .2, 1.55, .95), pi, (0, s * (D / 2 + .45), 18.32), ar=.04, coupes=30); [plaque([('GLOIRE', .34), ('AU PORC', .34)], 3.6, 2.0, (q * 12.75, s * (D / 2 + .06), 13.6), (0, 0, ry)) for q in (-1, 1)]
    moulure('corniche', carre(W, D + 2.0), [(-1.2, 0), (.08, 0), (.10, .12), *quart((.12, .14), (.50, .50)), (.66, .52), (.70, .56), (.70, .90), (.62, .98), (-1.4, 1.12)], pi, z=18.80)
    for i in range(46): x = (i - 22.5) * W / 45.5; [planche('denticule', (.40, .42, .28), pi, (x, s * (D / 2 + 1.18), 18.98), ar=.03, jeu=.004) for s in (-1, 1)]
    for u, l, o in (((1, 0, 0), W - .4, (-W / 2 + .2, -D / 2 - .2, 19.9)), ((-1, 0, 0), W - .4, (W / 2 - .2, D / 2 + .2, 19.9)), ((0, 1, 0), D + .4, (W / 2 - .2, -D / 2 - .2, 19.9)), ((0, -1, 0), D + .4, (-W / 2 + .2, D / 2 + .2, 19.9))): mur('attique', o, u, l, Za - 19.9, pi, (2.6, 1.02), .42, .018, .034)
    moulure('couronnement', carre(W - .4, D + .4), [(-.5, 0), (.06, 0), (.08, .12), *quart((.10, .14), (.55, .55)), (.72, .58), (.74, .62), (.74, 1.02), (.66, 1.10), (-1.5, 1.45)], pi, z=Za); planche('terrasse', (W - 3, D - 2.2, .5), pi, (0, 0, Za + 1.25), ar=.05)
    for s in (-1, 1): lettrage('devise', 'TOUJOURS PLUS', 2.45, .42, dor, (0, s * (D / 2 + .42), 21.0), (0, 0, 0 if s < 0 else PI), ar=.07)
    for q in (-1, 1): [(tour('vase', [(.55, 0), (.55, .12, 'v'), (.20, .22), (.18, .34), (.50, .62), (.62, .90), (.56, 1.02), (.66, 1.10, 'v'), (.40, 1.12), (0, 1.12)], dor, (q * x, s * (D / 2 - .2), Za + 1.18), n=60)) for x in (W / 2 - .9,) for s in (-1, 1)]
    ro_, bl, ja = drap('fanion rouge', (.50, .016, .034)), drap('fanion crème', (.80, .74, .60)), drap('fanion or', (.80, .52, .12)); fi = uni('fil', (.10, .07, .05), .8); [guirlande('g%d' % i, (-ro + .1, y, zi + 1.0 + .5 * (i % 2)), (ro - .1, y, zi + 1.0 + .5 * ((i + 1) % 2)), 1.6, (ro_, ja, bl), 26, .72, fi, .46) for i, y in enumerate((-2.9, -.9, .9, 2.9))]
def chapiteau(x, y, z, r, m):
    """Chapiteau doré : deux rangs de feuilles d'acanthe et quatre volutes."""
    tour('corbeille', [(r * .98, 0), (r * 1.10, .06, 'v'), (r * 1.0, .10), (r * 1.02, .8), (r * 1.35, 1.45), (r * 1.42, 1.6)], m, (x, y, z), n=48)
    for rang, (h, z0, n, e) in enumerate(((.78, .08, 8, 0), (1.25, .12, 8, .5))):
        for i in range(n):
            a = (i + e) * TAU / n
            def f(u, v, a=a, h=h, z0=z0): lo = np.abs(np.sin(v * PI * 3.5)) * .16; w = r * .42 * (np.sin(np.clip(v * .9 + .1, 0, 1) * PI) ** .5) * (1 - lo) * (u - .5) * 2; o_ = r * (1.06 + .06 * rang) + .30 * r * np.clip((v - .55) / .45, 0, 1) ** 1.6 + .05 * r * np.sin(v * PI) - .07 * r * np.abs(u - .5); zz = z0 + h * (v - .30 * np.clip((v - .80) / .2, 0, 1) ** 1.3); aa = a + w / (r * 1.2); return np.stack([x + o_ * np.cos(aa), y + o_ * np.sin(aa), z + zz], 1)
            nappe('acanthe', f, 9, 16, m, r * .05)
    for i in range(4): a = i * TAU / 4 + TAU / 8; [volute('volute', (0, 0), r * .30, m, s, 1, a, r * .075) or [place(o, (x + r * 1.28 * C(a), y + r * 1.28 * S(a), z + 1.38)) for o in A.PIECES[-2:]] for s in (1,)]


# ---------------------------------------------------------------- bâtiments
@une
def vert_de_gris(nom='cuivre vert', c=(.20, .43, .36), c2=(.11, .27, .235)):
    """Feuilles de cuivre patinées : le vert, le brun qui perce sur les plis, les coulures claires."""
    m = N(nom); p = m.rep(); z = m.bruit(p, 1.4, 7, .66); f = m.bruit(p, 45, 6, .7); co = m.seuil(m.bruit(m.rep((6, 6, .4)), 1, 5, .6), .48, .72); col = m.mix(m.seuil(z, .34, .68), c, c2); col = m.mix(m.math('MULTIPLY', co, .5), col, (.42, .60, .52)); b = m.math('MULTIPLY', m.arete(.012), m.seuil(f, .40, .58)); col = m.mix(m.math('MULTIPLY', b, .8), col, (.26, .115, .050)); col = m.mix(m.math('MULTIPLY', m.creux(.08), .75), col, (.030, .060, .050)); return Q.famille(m.fin(col, m.math('MULTIPLY_ADD', f, .22, .46), m.math('MULTIPLY', b, .7), m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .4)), .004, .7)), 'metal', 1.0)
@une
def brique(nom='brique', c=(.36, .085, .050), c2=(.20, .042, .028)):
    m = N(nom); p = m.rep(); al = m.alea(); z = m.bruit(p, 7, 6, .62); f = m.bruit(p, 70, 6, .72); col = m.mix(m.math('ADD', m.math('MULTIPLY', al, .65), m.math('MULTIPLY', z, .35)), c2, c); col = m.mix(m.math('MULTIPLY', m.seuil(al, .90, .96), .6), col, (.095, .040, .038)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .60, .74), .5), col, (.50, .28, .20)); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(m.rep((3, 3, .3)), 1, 5, .6), .55, .76), .45), col, (.10, .055, .045)); col = m.mix(m.math('MULTIPLY', m.creux(.03), .75), col, (.060, .045, .038)); return Q.famille(m.fin(col, m.math('MULTIPLY_ADD', f, .2, .74), 0, m.relief(m.math('ADD', m.math('MULTIPLY', z, .5), f), .0045, .9)), 'pierre', 1.0)
def mortier(): return GM('mortier', (.42, .39, .34), (.28, .255, .22), .9, 'pierre', 60, .004)
def ardoise_(): return peint_ardoise()
@une
def peint_ardoise(): return Q.famille(__import__('arpagnon').terre('ardoise'), 'pierre', .9)
def chaude(f=1.7): return lueur('fenetre allumee', (1.0, .56, .22), f)
def tr(x=0, y=0, z=0, a=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
def bague(*a, **k):
    """Un tour sans fonds : un anneau ouvert."""
    o = tour(*a, **k); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def baie(x, z, w, h, y=0.0, lum=True, arc=False, div=(2, 4), cadre=None, bois_=None, rideau=None, prof=.34):
    """Une fenêtre complète dans un mur dont la face est en y : chambranle de pierre, dormant, petits-bois, vitre allumée ou sombre, rideaux. arc : cintrée, h jusqu'à la clef."""
    bo = bois_ or peint((.70, .66, .56), .6); r = w / 2; y1 = y + prof; zi = z + h - r; con = lambda e: ([(x - r - e, z - e), (x + r + e, z - e)] + [(x + (r + e) * C(t), zi + (r + e) * S(t)) for t in np.linspace(0, PI, 25)]) if arc else [(x - r - e, z - e), (x + r + e, z - e), (x + r + e, z + h + e), (x - r - e, z + h + e)]
    contour('dormant', con(.0), .10, bo, (0, y1 - .05, 0), ar=.012, trous=[con(-.085)]); k = .045
    for i in range(1, div[0]): xx = x - r + i * w / div[0]; hh = (zi + math.sqrt(max(.01, r * r - (xx - x) ** 2)) if arc else z + h) - z; planche('montant', (hh - .10, .075, k * (1.5 if i * 2 == div[0] else .8)), bo, (xx, y1 - .05, z + hh / 2), (0, PI / 2, 0), .008, .001)
    for i in range(1, div[1]): zz = z + i * h / div[1]; ww = w if not arc or zz < zi else 2 * math.sqrt(max(.01, r * r - (zz - zi) ** 2)); planche('traverse', (ww - .10, .065, k * .8), bo, (x, y1 - .05, zz), ar=.008, jeu=.001)
    q = con(-.03); vi = chaude() if lum else carreau_sombre(); o = A.maille('vitre', [(a - x, 0, b - z - h / 2) for a, b in q], [tuple(range(len(q)))], vi, alea=.5); place(o, (x, y1 + (.12 if lum else .02), z + h / 2))
    if lum:
        ri = rideau or drap('rideau', (.42, .045, .040))
        for s in (-1, 1): l = w * A.R.uniform(.20, .30); nappe('rideau', lambda u, v, s=s, l=l: np.stack([x + s * (r - .04 - u * l * (1 - .35 * np.sin(v * PI) ** 2)), y1 + .05 + .025 * np.sin(u * 22 + v * 1.5), z + .03 + v * (h - (.9 * r if arc else .06) - .02)], 1), 26, 10, ri, .004)
    if cadre:
        e = .20 if w < 1.6 else .28
        if arc: voussoirs('claveaux', (x, zi), r, r + e, y - .06, y + prof - .04, 11 if w < 2.4 else 15, cadre, clef=.05); [planche('piedroit', (a, .06 + prof - .04, e), cadre, (x + s * (r + e / 2), y + (prof - .10) / 2, zz), (0, PI / 2, 0), .012, .002) for s in (-1, 1) for a, zz in [((zi - z) / 3 - .012, z + (zi - z) * (j + .5) / 3) for j in range(3)]]
        else: [planche('piedroit', (h, .06 + prof - .04, e), cadre, (x + s * (r + e / 2), y + (prof - .10) / 2, z + h / 2), (0, PI / 2, 0), .012, .002) for s in (-1, 1)]; planche('linteau', (w + 2 * e + .10, .10 + prof - .04, e * 1.15), cadre, (x, y + (prof - .14) / 2, z + h + e * .57), ar=.014, jeu=.002); planche('clef', (e * 1.1, .20 + prof - .04, e * 1.45), cadre, (x, y + (prof - .24) / 2, z + h + e * .70), ar=.014, jeu=.002)
        planche('appui', (w + 2 * e + .24, prof + .20, .14), cadre, (x, y + (prof - .20) / 2 - .02, z - .07), ar=.020, jeu=.002)
@une
def carreau_sombre(): return Q.famille(__import__('arpagnon').carreau(), 'lisse', .4)
def toit_pan(P0, P1, P2, P3, mat, w=.34, e=.22):
    """Un pan de toit quelconque (égout P0 P1, faîte P3 P2) en ardoises ou en tuiles."""
    P0, P1, P2, P3 = (np.array(p, float) for p in (P0, P1, P2, P3)); u = P1 - P0; l = np.linalg.norm(u); u /= l; v = P3 - P0; v = v - u * (v @ u); h = np.linalg.norm(v); v /= h; a, b = (P3 - P0) @ u, (P2 - P0) @ u; n0 = len(A.PIECES); A.maille('voligeage', [P0, P1, P2, P3], [(0, 1, 2, 3)], mat); import bourg; bourg.LOIN[0] = True; o = tuiles(P0, u, v, l, h, mat, lambda s, t: (s > a * t / h - w * .3) & (s < l + (b - l) * t / h + w * .3), w, e); bourg.LOIN[0] = False; return o
def boule_or(p, r): return sphere('boule', r, metal('or'), p, n=36)
def dome(c, r, h, n, z0, mat, ner):
    """Une coupole en feuilles de cuivre à joints debout et nervures dorées."""
    t = np.linspace(0, PI / 2, 26); x, y = c; tour('coupole', [(r * C(a), z0 + h * S(a)) for a in t], mat, (x, y, 0), n=144, lis=2)
    for i in range(n): a = i * TAU / n; m = ner if i % 2 == 0 else mat; e = .11 if i % 2 == 0 else .035; tube('nervure', [(x + (r + e * .3) * C(q) * C(a), y + (r + e * .3) * C(q) * S(a), z0 + (h + e * .3) * S(q)) for q in np.linspace(0, PI / 2 * .97, 30)], e, m, 12)
    for q in (.30, .62, .95, 1.22): tube('joint', [(x + (r + .01) * C(q) * C(a), y + (r + .01) * C(q) * S(a), z0 + (h + .01) * S(q)) for a in np.linspace(0, TAU, 145)[:-1]], .028, mat, 8, True)
def store(x, z, w, p, m1, m2, y=0.0, pente=.45, n=None):
    """Un store rayé tendu sur une façade, lambrequin festonné."""
    n = n or max(5, int(w / .32) | 1); X = np.linspace(x - w / 2, x + w / 2, n + 1)
    for i in range(n): a, b = X[i], X[i + 1]; m = m1 if i % 2 == 0 else m2; nappe('store', lambda u, v: np.stack([a + (b - a) * u, y - p * v, z - p * pente * v - .04 * np.sin(v * PI)], 1), 4, 14, m, .010); nappe('lambrequin', lambda u, v: np.stack([a + (b - a) * u, y - p - .012 - .01 * np.sin(v * 3 + i), z - p * pente - v * (.13 + .08 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)))], 1), 10, 6, m, .008)
    for s in (-1, 1): tube('bras', [(x + s * (w / 2 - .03), y, z - p * pente - .25), (x + s * (w / 2 - .03), y - p, z - p * pente - .02)], .018, metal('acier'), 10)
def affiche(x, z, w, h, y, fond, clair, lignes, disque=True):
    planche('cadre', (w + .16, .09, h + .16), metal('laiton'), (x, y - .03, z + h / 2), ar=.02, jeu=0); planche('affiche', (w, .02, h), fond, (x, y - .080, z + h / 2), ar=.003, jeu=0)
    if disque:
        c = (x, z + h * .36); r = w * .27; tour('disque', [(0, .012), (r, .012), (r, 0)], clair, (c[0], y - .088, c[1]), (PI / 2, 0, 0), n=72); [planche('rayon', (w * .16, .010, .035), clair, (c[0] + r * 1.42 * C(a), y - .092, c[1] + r * 1.42 * S(a)), (0, -a, 0), .002, 0) for a in np.arange(16) * TAU / 16]
    k = z + h
    for t, q in lignes: k -= q * 1.45; lettrage('titre', t, q, .014, clair, (x, y - .094, k), ar=.002)
@asset('bal-des-neiges', 'batiments', 'le Bal des Neiges : brique et pierre, enseigne de néon rose, tour à rosace, coupole de cuivre et porc d’or, affiche de Fatbass')
def _():
    br, pi, mo = brique(), pierre_t('pierre blanche', (.66, .63, .56), (.48, .45, .39)), mortier(); dor, ar, vg = metal('or'), ardoise_(), vert_de_gris(); X0, X1, D = -16.0, 8.0, 24.2; Y = -12.0; H = 6.7; l = X1 - X0; nb = 6; pas = l / nb; r1, r2 = drap('raie rouge', (.52, .020, .036), (.38, .010, .022)), drap('raie blanche', (.80, .76, .66), (.66, .60, .50))
    ri = [drap('rideau vert', (.05, .20, .12)), drap('rideau rose', (.56, .10, .16)), drap('rideau or', (.62, .40, .10))]
    # façade : six travées entre pilastres
    xs = [X0 + (i + .5) * pas for i in range(nb)]; G = {0: 'r', 1: 'a', 2: 'p', 3: 'r', 4: 'a', 5: 'p'}; tr_ = []
    for i, x in enumerate(xs):
        if G[i] == 'r': tr_.append(rectangle(x - X0 - 1.18, x - X0 + 1.18, .85, 3.35)); baie(x, .90, 2.2, 2.4, Y, True, False, (4, 2), pi, rideau=ri[i % 3])
        elif G[i] == 'a': tr_.append(arche(x - X0, 1.08, 2.75)); baie(x, .90, 2.0, 2.9, Y, True, True, (4, 4), pi, rideau=ri[1])
    mur('brique', (X0, Y, .85), (1, 0, 0), l, H - .85, br, (.44, .135), .16, .012, .010, [(lambda z, t=t: t(z + .85)) for t in tr_]); contour('mortier', [(X0 + .02, .1), (X1, .1), (X1, H), (X0 + .02, H)], .10, mo, (0, Y + .16 + .05, 0), trous=[[(x - 1.12, .88), (x + 1.12, .88), (x + 1.12, 3.32), (x - 1.12, 3.32)] if G[i] == 'r' else [(x - 1.02, .88), (x + 1.02, .88)] + [(x + 1.02 * C(t), 2.78 + 1.02 * S(t)) for t in np.linspace(0, PI, 20)] for i, x in enumerate(xs) if G[i] != 'p'])
    mur('soubassement', (X0, Y - .10, 0), (1, 0, 0), l, .86, pi, (1.2, .43), .28, .012, .022)
    affiche(xs[2], 1.0, 1.9, 2.75, Y, GM('affiche bleue', (.030, .075, .34), (.018, .045, .22), .45, 'papier', 60, .0004), GM('encre crème', (.82, .76, .60), (.70, .62, .45), .5, 'papier', 60, .0003), [('GRAND BAL', .19), ('DES NEIGES', .185)]); affiche(xs[5], 1.0, 1.9, 2.75, Y, GM('affiche rose', (.52, .020, .19), (.36, .012, .12), .45, 'papier', 60, .0004), GM('encre crème', (.82, .76, .60), (.70, .62, .45), .5, 'papier', 60, .0003), [('CE SOIR', .17), ('FATBASS', .27)])
    for i in range(nb + 1): x = X0 + i * pas; planche('pilastre', (H - .9, .26, .52), pi, (min(max(x, X0 + .20), X1 - .2), Y - .06, .86 + (H - .9) / 2), (0, PI / 2, 0), .02, .003); planche('base', (.72, .44, .36), pi, (min(max(x, X0 + .20), X1 - .2), Y - .10, 1.0), ar=.03, jeu=.003); planche('chapiteau', (.70, .42, .30), pi, (min(max(x, X0 + .20), X1 - .2), Y - .10, H - .22), ar=.05, jeu=.003)
    # l'oeil-de-boeuf de couleur, au-dessus de la première fenêtre
    def rosace(x, z, R, y, n, cs):
        bague('bague', [(R * .98, .0), (R * 1.20, 0), (R * 1.22, .05), (R * 1.18, .12, 'v'), (R * 1.08, .15), (R * .98, .10)], dor, (x, y, z), (PI / 2, 0, 0), n=96); bague('moyeu', [(R * .20, .02), (R * .28, .05), (R * .26, .10), (R * .18, .11)], dor, (x, y, z), (PI / 2, 0, 0), n=60); tour('verre', [(0, .055), (R * .20, .05)], lueur('v0', (1.0, .86, .60), 3), (x, y, z), (PI / 2, 0, 0), n=48)
        for i in range(n):
            for k, (a_, b_) in enumerate(((.27, .60), (.64, .97))):
                t = np.linspace(i * TAU / n + .02 / b_, (i + 1) * TAU / n - .02 / b_, 7); q = [(R * a_ * C(u), R * a_ * S(u)) for u in t] + [(R * b_ * C(u), R * b_ * S(u)) for u in t[::-1]]; A.maille('vitrail', [(x + u, y - .03, z + v) for u, v in q], [tuple(range(len(q)))], cs[(i + k * 2) % len(cs)])
            u = i * TAU / n; tube('plomb', [(x + R * .22 * C(u), y - .045, z + R * .22 * S(u)), (x + R * 1.0 * C(u), y - .045, z + R * 1.0 * S(u))], R * .017, dor, 10)
        tube('plomb', [(x + R * .62 * C(u), y - .045, z + R * .62 * S(u)) for u in np.linspace(0, TAU, 97)[:-1]], R * .018, dor, 10, True)
    cs = [lueur('vitrail bleu', (.10, .42, 1.0), 2.6), lueur('vitrail turquoise', (.12, .85, .78), 2.2), lueur('vitrail rose', (1.0, .22, .46), 2.6), lueur('vitrail ambre', (1.0, .62, .18), 2.6)]; rosace(xs[0], 5.05, .56, Y - .02, 12, cs)
    neon('BAL DES NEIGES', 'BAL DES NEIGES', .98 / .5898, ((xs[1] + xs[3]) / 2 + .2, Y - .34, 4.62), (1.0, .20, .52), 7.0, ep=.20, bord=GM('caisson rose', (.42, .030, .12), (.26, .015, .07), .3, 'metal', 40, .0004)); [planche('rail', (9.4, .08, .08), metal('acier'), ((xs[1] + xs[3]) / 2 + .2, Y - .16, z), ar=.01, jeu=0) for z in (4.80, 5.42)]
    # les côtés et l'arrière
    for a, L_, o in ((-PI / 2, D, (X0, Y + D / 2)), (PI, 32.0, (0, Y + D)), (PI / 2, D - 7.9, (X1 + 8.0, Y + D - (D - 7.9) / 2))):
        def cote(L_=L_):
            m = round(L_ / 4); ps = L_ / m; t_ = [arche((i + .5) * ps, 1.08, 2.75) for i in range(m)]; mur('brique', (-L_ / 2, 0, .85), (1, 0, 0), L_, H - .85, br, (.44, .135), .16, .012, .010, [(lambda z, t=t: t(z + .85)) for t in t_]); mur('soubassement', (-L_ / 2, -.10, 0), (1, 0, 0), L_, .86, pi, (1.2, .43), .28, .012, .022); contour('mortier', [(-L_ / 2 + .1, .1), (L_ / 2 - .1, .1), (L_ / 2 - .1, H), (-L_ / 2 + .1, H)], .10, mo, (0, .21, 0), trous=[[((i + .5) * ps - L_ / 2 - 1.02, .88), ((i + .5) * ps - L_ / 2 + 1.02, .88)] + [((i + .5) * ps - L_ / 2 + 1.02 * C(t), 2.78 + 1.02 * S(t)) for t in np.linspace(0, PI, 20)] for i in range(m)])
            for i in range(m): baie((i + .5) * ps - L_ / 2, .90, 2.0, 2.9, 0, i % 3 != 1, True, (4, 4), pi, rideau=ri[i % 3])
            for i in range(m + 1): x = -L_ / 2 + i * ps; planche('pilastre', (H - .9, .26, .52), pi, (min(max(x, -L_ / 2 + .2), L_ / 2 - .2), -.06, .86 + (H - .9) / 2), (0, PI / 2, 0), .02, .003)
        sur(tr(o[0], o[1], 0, a), cote)
    # corniche, lambrequin, ampoules
    pl = [(X0, Y), (X1 + 8.0, Y), (X1 + 8, (Y + D)), (X0, (Y + D))]; co = [(-.4, 0), (.05, 0), (.06, .10), *quart((.08, .12), (.34, .36)), (.44, .38), (.46, .40), (.46, .58), (.42, .62), (-1.2, .70)]; moulure('corniche', pl, co, pi, z=H); f = lambda i, n: X0 + .1 + (l - .2) * i / n
    for i in range(72):
        a, b = f(i, 72), f(i + 1, 72); nappe('lambrequin', lambda u, v: np.stack([a + (b - a) * u, Y - .50 - .01 * np.sin(v * 3 + i), H + .40 - v * (.26 + .12 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)))], 1), 9, 5, r1 if i % 2 else r2, .012)
    ampoules([(f(i + .5, 40), Y - .06, H - .16) for i in range(40)], .070, dor)
    # le comble d'ardoise et ses oculi
    z0, z1, e = H + .62, H + 2.95, 1.35; a, b, c, d = X0 + .15, X1 - .05, Y + .15, (Y + D) - .15; toit_pan((a, c, z0), (b, c, z0), (b, c + e, z1), (a + e, c + e, z1), ar, .42, .28); toit_pan((a, d, z0), (a, c, z0), (a + e, c + e, z1), (a + e, d - e, z1), ar, .42, .28); toit_pan((b + 7.8, d, z0), (a, d, z0), (a + e, d - e, z1), (b + 7.8 - e, d - e, z1), ar, .42, .28); toit_pan((b + 7.8, c + 8.0, z0), (b + 7.8, d, z0), (b + 7.8 - e, d - e, z1), (b + 7.8 - e, c + 8.0, z1), ar, .42, .28); ym = (c + d) / 2; q0, q1 = a + e, b + 7.8 - e; toit_pan((q0, c + e, z1), (q1, c + e, z1), (q1, ym, z1 + .75), (q0, ym, z1 + .75), ar, .42, .30); toit_pan((q1, d - e, z1), (q0, d - e, z1), (q0, ym, z1 + .75), (q1, ym, z1 + .75), ar, .42, .30)
    moulure('membron', [(q0, c + e), (q1, c + e), (q1, d - e), (q0, d - e)], [(0, -.12), (.10, -.10), (.14, 0), (.10, .10), (-.10, .14)], vg, z=z1 + .02)
    for i in range(6): x = X0 + 2.3 + i * 3.9; zc = z0 + 1.15; yy = c + .30; bague('lucarne', [(.42, 0), (.66, 0), (.70, .06), (.68, .20, 'v'), (.56, .24), (.44, .20)], pi, (x, yy, zc), (PI / 2, 0, 0), n=64); tour('gaine', [(.64, -1.0), (.64, .02)], vg, (x, yy, zc), (PI / 2, 0, 0), n=64); tour('vitre', [(0, .10), (.45, .10)], chaude(2.2), (x, yy, zc), (PI / 2, 0, 0), n=48, fil=False); [planche('croisillon', (.88, .05, .05), pi, (x, yy - .13, zc), (0, q, 0), .01, 0) for q in (0, PI / 2)]
    # la tour
    T0, T1, HT = X1, X1 + 8.0, 12.4; tx = (T0 + T1) / 2; TY = Y - .45; TD = 8.3
    def pan(w, ouv):
        t_ = [ouv] if ouv else []; mur('brique', (-w / 2, 0, .85), (1, 0, 0), w, HT - .85, br, (.44, .135), .16, .012, .010, [(lambda z, t=t: t(z + .85)) for t in t_]); mur('soubassement', (-w / 2, -.10, 0), (1, 0, 0), w, .86, pi, (1.2, .43), .28, .012, .022, [ouv] if ouv else []); [mur('chaine', (s * (w / 2 - .40) - .40, -.07, .86), (1, 0, 0), .80, HT - .86, pi, (.8, .44), .24, .012, .018) for s in (-1, 1)]; planche('fond', (w - .3, .10, HT - .3 - (4.0 if ouv else 0)), mo, (0, .22, (HT + (4.0 if ouv else 0)) / 2), ar=.01); planche('bandeau', (w + .1, .36, .30), pi, (0, -.06, 5.6), ar=.04, jeu=.003)
    sur(tr(tx, TY), pan, 8.0, rectangle(4 - 1.75, 4 + 1.75, -1, 3.65)); sur(tr(T1, TY + TD / 2, 0, PI / 2), pan, TD, None); sur(tr(T0, TY + TD / 2, 0, -PI / 2), pan, TD, None); sur(tr(tx, TY + TD, 0, PI), pan, 8.0, None); rosace(tx, 8.9, 1.85, TY - .06, 24, cs); [sur(tr(X, TY + TD / 2, 0, an), rosace, 0, 8.9, 1.35, -.04, 18, cs) for X, an in ((T1, PI / 2),)]
    moulure('corniche', [(T0, TY), (T1, TY), (T1, TY + TD), (T0, TY + TD)], co, pi, z=HT); planche('terrasse', (8.0, TD, .3), pi, (tx, TY + TD / 2, HT + .55), ar=.02, jeu=0); ampoules([(T0 + .25 + i * 7.5 / 13, TY - .08, HT - .18) for i in range(14)] + [(x, TY - .22, 1.6 + j * .62) for x in (T0 + .40, T1 - .40) for j in range(17)], .070, dor)
    tour('tambour', [(3.85, HT + .66), (3.85, HT + .95, 'v'), (3.65, HT + 1.0), (3.60, HT + 1.25), (3.80, HT + 1.32), (3.80, HT + 1.42)], pi, (tx, TY + TD / 2, 0), n=144); dome((tx, TY + TD / 2), 3.62, 3.0, 24, HT + 1.36, vg, metal('or')); zz = HT + 3.86; tour('lanternon', [(1.35, zz), (1.35, zz + .14, 'v'), (1.0, zz + .22), (.95, zz + .32), (1.15, zz + .38), (1.15, zz + .44, 'v'), (0, zz + .46)], dor, (tx, TY + TD / 2, 0), n=72); porc([dor, GM('oeil', (.010, .009, .010), (.004, .004, .004), .05, 'lisse', 20, .0001), dor], 1.55, (tx, TY + TD / 2, zz + .45), pas=.018, faces=26000)
    # l'entrée : perron, portes de laiton, marquise rouge
    [planche('marche', (4.6 - i * .5, 1.4 - i * .4, .16), pi, (tx, TY - .62 + i * .2, .08 + i * .16), ar=.02) for i in range(2)]; no = bois('fonce')
    planche('fond allumé', (3.4, .04, 3.3), chaude(2.0), (tx, TY + .60, 1.98), ar=.001, jeu=0)
    for s in (-1, 1):
        for q in (0, 1): x = tx + s * (.43 + q * .84); contour('porte', [(-.41, 0), (.41, 0), (.41, 2.62), (-.41, 2.62)], .07, no, (x, TY + .34, .34), ar=.01, trous=[[(-.29, .95), (.29, .95), (.29, 2.48), (-.29, 2.48)]]); planche('panneau', (.54, .05, .50), bois('chene'), (x, TY + .30, .34 + .52), ar=.02, jeu=0); tube('poignee', [(x - s * .33 * (1 if q == 0 else -1), TY + .22, 1.10), (x - s * .33 * (1 if q == 0 else -1), TY + .22, 1.85)], .022, metal('laiton'), 14); [tube('petit bois', [(x - .29, TY + .33, z), (x + .29, TY + .33, z)], .013, metal('laiton'), 8) for z in (1.80, 2.32)]
        planche('jambage', (3.5, .5, .20), pi, (tx + s * 1.80, TY + .12, 1.88), (0, PI / 2, 0), .02, .002)
    planche('imposte', (3.6, .5, .22), pi, (tx, TY + .10, 3.70), ar=.03, jeu=0); planche('meneau', (3.4, .12, .10), no, (tx, TY + .34, 3.02), ar=.01, jeu=0); store(tx, 4.75, 4.6, 1.9, r1, r2, TY - .10, .30, 15); [tour('poteau', [(.09, .0), (.09, .12, 'v'), (.045, .18), (.038, 3.9), (.07, 4.0)], dor, (tx + s * 2.2, TY - 1.92, .0), n=32) for s in (-1, 1)]; tube('sabliere', [(tx - 2.3, TY - 1.95, 4.14), (tx + 2.3, TY - 1.95, 4.14)], .035, dor, 14)
@asset('ministere-du-porc', 'batiments', 'le Ministère du Porc : huit colonnes, fronton à horloge, enseigne de néon bleu, coupole de cuivre')
def _():
    pi = pierre_t('pierre du ministere', (.50, .475, .43), (.35, .33, .295), 1.3); dor, vg = metal('or'), vert_de_gris(); W, D = 60.0, 21.0; H = 15.2; y0 = -7.6; ri = drap('rideau vert', (.05, .14, .10)); g = A.R; bw = bois('fonce')
    def facade(w, xs_, porte=None, saut=()):
        zs = ((1.9, 4.2), (8.0, 4.4)); t_ = [rectangle(x + w / 2 - 1.12, x + w / 2 + 1.12, z - .05, z + h + .05) for x in xs_ for z, h in zs if not (porte is not None and abs(x - porte) < .1 and z < 5)] + ([rectangle(porte + w / 2 - 1.7, porte + w / 2 + 1.7, 0, 6.5)] if porte is not None else [])
        for z0, z1, bl, ch in ((0, 6.9, (1.7, .86), .045), (7.3, H, (1.9, .79), .020)): mur('parement', (-w / 2, 0, z0), (1, 0, 0), w, z1 - z0, pi, bl, .34, .016, ch, [(lambda z, t=t, z0=z0: t(z + z0)) for t in t_])
        planche('bandeau', (w + .2, .62, .42), pi, (0, .08, 7.10), ar=.05, jeu=.004, coupes=30)
        for x in xs_:
            for z, h in zs:
                if porte is not None and abs(x - porte) < .1 and z < 5: continue
                baie(x, z, 2.15, h, 0, g.random() < .58, False, (2, 4), pi, rideau=ri, prof=.42)
                if z > 5: contour('fronton', [(-1.6, 0), (1.6, 0), (0, .62)], .42, pi, (x, -.08, z + h + .42), ar=.03)
    F_ = [-26.8, -22.6, 22.6, 26.8]; C_ = [-14.6, -9.7, -4.85, 0, 4.85, 9.7, 14.6]
    sur(tr(0, y0), facade, W, [-26.8, -22.4] + C_ + [22.4, 26.8], 0.0); sur(tr(0, y0 + D, 0, PI), facade, W, list(np.linspace(-26.5, 26.5, 12))); [sur(tr(s * W / 2, y0 + D / 2, 0, s * PI / 2), facade, D, [-8, -4, 0, 4, 8]) for s in (-1, 1)]
    q = [(-W / 2 + .3, y0 + .34), (W / 2 - .3, y0 + .34), (W / 2 - .3, y0 + D - .34), (-W / 2 + .3, y0 + D - .34)]; co = [(-.6, 0), (.06, 0), (.08, .14), (.16, .16), (.16, .40), *quart((.18, .42), (.60, .80)), (.80, .82), (.84, .86), (.84, 1.16), (.78, 1.24), (-1.6, 1.40)]; pl = carre(W, D, 0, y0 + D / 2); moulure('corniche', pl, co, pi, z=H)
    for i in range(110): [planche('denticule', (.30, .34, .22), pi, ((i - 54.5) * W / 109.5, y, H + .30), ar=.02, jeu=.003) for y in (y0 - .32, y0 + D + .32)]
    moulure('attique', carre(W - 6, D - 5, 0, y0 + D / 2), [(0, 0), (.10, .02), (.10, .30), (.02, .36), (0, 2.0), (.20, 2.10), (.30, 2.12), (.30, 2.42), (-1.0, 2.50)], pi, z=H + 1.3); [baie(x, 0, 1.0, 1.0, 0, k % 3 == 0, False, (2, 2), None, prof=.05) or [place(o, (0, y0 + 2.45, H + 1.85)) for o in A.PIECES[-(5 if k % 3 == 0 else 4 - 0):]] if False else planche('oculus', (1.1, .10, 1.0), chaude() if k % 3 == 0 else carreau_sombre(), (x, y0 + 2.50 - .06, H + 2.35), ar=.01, jeu=0) for k, x in enumerate(np.linspace(-25.4, 25.4, 24)) if abs(x) > 9]
    planche('chéneau', (W - 1.4, D - 1.4, .2), vg, (0, y0 + D / 2, H + 1.25), ar=.02, jeu=0); planche('toiture', (W - 6.4, D - 5.4, .3), vg, (0, y0 + D / 2, H + 3.78), ar=.03, jeu=0); [planche('joint debout', (D - 5.6, .06, .12), vg, (x, y0 + D / 2, H + 3.98), (0, 0, PI / 2), .01, 0) for x in np.linspace(-26.6, 26.6, 54) if abs(x) > 8.2]
    # le perron et la colonnade
    PY = -15.6; n = 8
    for i in range(7): w = 52.0 - i * .9; planche('degre', (w, PY * -1 + y0 + 3.2 - i * .5, .165), pi, (0, (y0 + (PY - 3.2 + i * .5)) / 2, .0825 + i * .165), ar=.025, jeu=.003, coupes=30)
    zb = 1.155; Hc = 11.0; X = [(i - 3.5) * 5.75 for i in range(8)]
    for x in X:
        y = PY + 1.35; planche('plinthe', (2.0, 2.0, .34), pi, (x, y, zb + .17), ar=.03, jeu=.004); tour('tore', [(.92, zb + .34), *quart((.98, zb + .36), (1.0, zb + .50)), (.96, zb + .62), (.86, zb + .66), (.84, zb + .78), *quart((.86, zb + .80), (.90, zb + .90)), (.82, zb + .98), (.78, zb + 1.10), (.77, zb + 4.2), (.66, zb + Hc - 1.3), (.72, zb + Hc - 1.26, 'v'), (.70, zb + Hc - 1.12)], pi, (x, y, 0), n=144, lis=3, deforme=cannele(24, .075, zb + 1.15, zb + Hc - 1.45))
        tour('echine', [(.70, zb + Hc - 1.12), (.74, zb + Hc - .98), *quart((.76, zb + Hc - .96), (1.0, zb + Hc - .70)), (0, zb + Hc - .68)], pi, (x, y, 0), n=64)
        for s in (-1, 1):
            for yy in (y - .74, y + .74): t = np.linspace(0, 1, 60); a = t * 2.3 * TAU; r_ = .44 * (1 - .82 * t); tube('volute', np.stack([x + s * (.86 - r_ * np.cos(a) * -1 * 1.0 - .0), 0 * t + yy, zb + Hc - .74 - r_ * np.sin(a)], 1), .085 * (1 - .5 * t), pi, 14)
            tour('coussinet', [(.40, -.72), (.30, -.3), (.26, 0), (.30, .3), (.40, .72)], pi, (x + s * .88, y, zb + Hc - .74), (PI / 2, 0, 0), n=48)
        planche('tailloir', (2.05, 1.85, .22), pi, (x, y, zb + Hc - .24), ar=.05, jeu=.003)
    ze = zb + Hc - .13; Wp = 43.2; yp = (PY + y0) / 2 + .1; Dp = y0 - PY + .5
    for z, h, e in ((ze, .42, 0), (ze + .42, .42, .06), (ze + .84, .30, .14)): planche('architrave', (Wp + e * 2, 2.0, h - .01), pi, (0, PY + 1.35 - e, z + h / 2), ar=.02, jeu=.002, coupes=30)
    planche('plafond', (Wp - .4, Dp, .5), pi, (0, yp + .3, ze + .5), ar=.03, jeu=0); [planche('retour', (Dp - 1.4, 1.9, 1.12), pi, (s * (Wp / 2 - .95), yp + .9, ze + .57), (0, 0, PI / 2), .02, 0) for s in (-1, 1)]
    planche('caisson', (34.0, .60, 2.35), GM('laque bleu nuit', (.020, .026, .055), (.012, .015, .032), .25, 'metal', 20, .0008), (0, PY + .10, ze + 1.14 + 1.16), ar=.06, jeu=0); planche('frise', (Wp, 1.7, 2.32), pi, (0, PY + 1.45, ze + 1.14 + 1.16), ar=.02, jeu=0, coupes=30); [tube('liseré', [(x * 16.75, PY - .24, ze + 1.14 + z), (-x * 16.75, PY - .24, ze + 1.14 + z)], .040, lueur('neon bleu', (.16, .52, 1.0), 9), 12) for x, z in ((1, .09), (1, 2.23))]
    neon('MINISTÈRE DU PORC', 'MINISTÈRE DU PORC', 1.22 / .5898, (0, PY - .42, ze + 1.14 + .46), (.28, .66, 1.0), 7.5, ep=.30, bord=GM('caisson bleu', (.035, .10, .26), (.02, .06, .16), .3, 'metal', 40, .0004))
    zc = ze + 3.46; moulure('corniche du portique', [(-Wp / 2, y0 + .4), (-Wp / 2, PY + .55), (Wp / 2, PY + .55), (Wp / 2, y0 + .4)], [(-.5, 0), (.04, 0), (.06, .12), *quart((.08, .14), (.48, .44)), (.66, .46), (.68, .50), (.68, .74), (.62, .80), (-.5, .90)], pi, False, z=zc); hp = 4.7; b = Wp / 2 + .55; contour('tympan', [(-Wp / 2 + .4, 0), (Wp / 2 - .4, 0), (0, hp - .55)], 1.0, pi, (0, PY + 1.25, zc + .80), ar=.02)
    for s in (-1, 1):
        a = math.atan2(hp, b); L_ = math.hypot(b, hp); n0 = len(A.PIECES); moulure('rampant', [(0, 0), (L_, 0)] if s < 0 else [(-L_, 0), (0, 0)], [(-.6, -.42), (-.02, -.42), (0, -.30), *quart((.02, -.28), (.36, -.02)), (.52, 0), (.55, .04), (.55, .30), (.48, .36), (-.6, .42)], pi, False); [place(o, (s * b, PY + .55, zc + 1.02), (0, s * a, 0)) for o in A.PIECES[n0:]]
        P = [(s * b, PY + .2, zc + 1.42), (s * b, y0 + D / 2, zc + 1.42), (0, y0 + D / 2, zc + 1.42 + hp), (0, PY + .2, zc + 1.42 + hp)]; P = P if s > 0 else [P[1], P[0], P[3], P[2]]; A.maille('toit du fronton', P, [(0, 1, 2, 3)], vg)
        for t in np.linspace(.04, .96, 22): tube('joint debout', [(s * b * (1 - t), PY + .3, zc + 1.44 + hp * t), (s * b * (1 - t), y0 + D / 2, zc + 1.44 + hp * t)], .045, vg, 8)
    contour('pignon arriere', [(-b, 0), (b, 0), (0, hp)], .12, vg, (0, y0 + D / 2 - .05, zc + 1.41), ar=.01)      # le toit du fronton se referme derrière le tambour
    zh = zc + 2.55; bague('horloge', [(1.18, 0), (1.50, 0), (1.54, .10), (1.50, .26, 'v'), (1.34, .30), (1.20, .22)], dor, (0, PY + .78, zh), (PI / 2, 0, 0), n=120); tour('cadran', [(0, .15), (1.22, .15)], GM('email blanc', (.84, .81, .72), (.72, .67, .56), .16, 'lisse', 20, .0002), (0, PY + .78, zh), (PI / 2, 0, 0), n=96, fil=False); no = GM('laque noire', (.012, .012, .013), (.006, .006, .006), .25, 'lisse', 40, .0002)
    for i in range(60): a = i * TAU / 60; g5 = i % 5 == 0; planche('index', (.22 if g5 else .09, .02, .055 if g5 else .022), no, (1.02 * S(a), PY + .62, zh + 1.02 * C(a)), (0, a + PI / 2, 0), .004, 0)
    for a, l_, e in ((5 * TAU / 12 - .0, .62, .075), (.35, .92, .05)): contour('aiguille', [(-e, -.12), (e, -.12), (e * .6, l_ * .7), (0, l_), (-e * .6, l_ * .7)], .025, no, (0, PY + .59 - e * .3, zh), (0, a, 0), ar=.004)
    tour('axe', [(0, .24), (.07, .22), (.08, .15)], dor, (0, PY + .78, zh), (PI / 2, 0, 0), n=32); [volute('rinceau', (s * 2.4, zh - .75 + 0), .62, dor, s, 1, 0, .07) or [place(o, (0, PY + .70, 0)) for o in A.PIECES[-2:]] for s in (-1, 1)]; [volute('rinceau', (s * 4.4, zh - 1.10), .42, dor, -s, 1, 0, .055) or [place(o, (0, PY + .70, 0)) for o in A.PIECES[-2:]] for s in (-1, 1)]
    # la grande porte
    planche('fond', (3.3, .08, 6.4), bw, (0, y0 + .55, zb + 2.3), ar=.01, jeu=0)
    for s in (-1, 1): planche('vantail', (1.56, .14, 5.0), bw, (s * .80, y0 + .40, zb + 2.5), ar=.02, jeu=0); [(planche('panneau', (1.18, .10, h_), bois('chene'), (s * .80, y0 + .31, zb + z_), ar=.05, jeu=0, seg=4), tour('rosace', [(0, .07), (.07, .06), (.10, .02, 'v'), (.17, .03), (.19, 0)], metal('laiton'), (s * .80, y0 + .26, zb + z_), (PI / 2, 0, 0), n=40)) for z_, h_ in ((.80, 1.1), (2.35, 1.5), (4.05, 1.4))]; tour('bouton', [(0, .16), (.09, .14), (.11, .08), (.05, .03), (.10, 0)], metal('laiton'), (s * .16, y0 + .33, zb + 2.0), (PI / 2, 0, 0), n=40); planche('jambage', (6.6, .8, .44), pi, (s * 1.86, y0 - .02, 3.3), (0, PI / 2, 0), .03, .003)
    planche('linteau', (4.6, .95, .55), pi, (0, y0 - .06, 6.78), ar=.05, jeu=0); planche('imposte', (3.1, .05, .9), chaude(2), (0, y0 + .42, zb + 5.40), ar=.004, jeu=0); [planche('fer', (.95, .05, .05), metal('laiton'), (x, y0 + .37, zb + 5.40), (0, PI / 2, 0), .01, 0) for x in np.linspace(-1.4, 1.4, 9)]
    # la coupole
    yc = y0 + D / 2; z = H + 3.7; tour('tambour', [(8.4, z), (8.4, z + .5, 'v'), (7.9, z + .6), (7.8, z + 2.4), (8.05, z + 2.5), (8.25, z + 2.6), (8.25, z + 2.85), (7.6, z + 2.95)], pi, (0, yc, 0), n=200)
    for i in range(24): a = (i + .5) * TAU / 24; planche('pilastre', (1.8, .28, .34), pi, (7.92 * C(a), yc + 7.92 * S(a), z + 1.5), (0, PI / 2, a + PI / 2), .03, 0); a = i * TAU / 24; planche('jour', (1.2, .10, .85), chaude(2) if i % 2 else carreau_sombre(), (7.80 * C(a), yc + 7.80 * S(a), z + 1.5), (0, PI / 2, a + PI / 2), .01, 0)
    dome((0, yc), 7.55, 6.3, 32, z + 2.9, vg, GM('nervure claire', (.46, .60, .50), (.30, .44, .36), .5, 'metal', 20, .003)); zt = z + 9.0; tour('lanterne', [(1.5, zt), (1.5, zt + .25, 'v'), (1.15, zt + .35), (1.05, zt + .5), (1.05, zt + .6), (.62, zt + .62)], pi, (0, yc, 0), n=72); [tour('colonnette', [(.13, zt + .6), (.09, zt + .7), (.08, zt + 1.5), (.13, zt + 1.6)], dor, (.80 * C(a), yc + .80 * S(a), 0), n=24) for a in np.arange(8) * TAU / 8]; tour('fleche', [(1.05, zt + 1.6), (1.05, zt + 1.75, 'v'), (.8, zt + 1.85), (.45, zt + 2.2), (.14, zt + 2.4), (.12, zt + 2.6), (.30, zt + 2.75), (.32, zt + 2.90), (.10, zt + 3.05), (.03, zt + 3.4), (0, zt + 3.42)], dor, (0, yc, 0), n=72); sphere('feu', .42, chaude(4), (0, yc, zt + 1.1), n=32)
@asset('senat-des-taverniers', 'batiments', 'le Sénat des Taverniers : rez-de-chaussée de pierre, pans de bois, toit rapiécé d’ardoise et de tuile, néon rose')
def _():
    pi = pierre_t('pierre du senat', (.40, .36, .30), (.27, .24, .20)); pc = pierre_t('pierre claire', (.58, .53, .44), (.42, .38, .31)); po = Q.bois('noir', usure=.9) if 'noir' in Q.BOIS2 else bois('fonce'); cr = Q.famille(__import__('arpagnon').crepi((.70, .62, .47)), 'pierre', .9); ar, tu = ardoise_(), Q.famille(__import__('arpagnon').terre('rouge'), 'pierre', .9); la, bw = metal('laiton'), bois('fonce'); W, D = 41.6, 18.0; H1, H2 = 4.4, 11.4; y0 = -9.0; g = A.R; ri = drap('rideau ambre', (.50, .20, .05))
    def rdc(w, xs_, porte=None):
        t_ = [arche(x + w / 2, 1.22, 2.55) for x in xs_] + ([arche(porte + w / 2, 1.30, 2.45)] if porte is not None else []); mur('moellons', (-w / 2, 0, 0), (1, 0, 0), w, H1, pi, (.92, .42), .34, .022, .040, t_, jeu=.016); mur('chaine', (-w / 2, -.05, 0), (1, 0, 0), .9, H1, pc, (.9, .55), .36, .014, .03); mur('chaine', (w / 2 - .9, -.05, 0), (1, 0, 0), .9, H1, pc, (.9, .55), .36, .014, .03)
        for x in xs_: baie(x, .95, 2.34, 2.77, 0, True, True, (4, 4), pc, bw, ri, prof=.44)
    def etage(w, F, enseigne=False):
        # le torchis entre les bois, puis la charpente : sablières, poteaux, décharges, croix de Saint-André
        trous = [[(x - .58, z), (x + .58, z), (x + .58, z + 1.75), (x - .58, z + 1.75)] for x, z in F]; contour('torchis', [(-w / 2 + .05, H1 + .1), (w / 2 - .05, H1 + .1), (w / 2 - .05, H2), (-w / 2 + .05, H2)], .16, cr, (0, -.16, 0), ar=.004, trous=trous); Y = -.27
        def b(x0, z0, x1, z1, l=.26, e=.22): L_ = math.hypot(x1 - x0, z1 - z0); planche('bois', (L_, e, l), po, ((x0 + x1) / 2, Y + .02 + g.normal(0, .006), (z0 + z1) / 2), (0, -math.atan2(z1 - z0, x1 - x0), 0), .022, .010, coupes=max(4, int(L_ / .5)))
        zs = (H1 + .20, 7.75, H2 - .18); n = max(1, round(w / 6.0))
        for z in zs:
            for i in range(n): b(-w / 2 + i * w / n, z, -w / 2 + (i + 1) * w / n, z, .34, .26)
        pts = sorted({-w / 2 + .14, w / 2 - .14} | {round(x + s * .74, 3) for x, _ in F for s in (-1, 1)}); [b(x, zs[0] + .15, x, zs[2] - .15, .26) for x in pts]
        for k, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
            for a, c in zip(pts[:-1], pts[1:]):
                fen = [f for f in F if a < f[0] < c and z0 < f[1] < z1]
                if fen: f = fen[0]; b(a + .12, f[1] - .14, c - .12, f[1] - .14, .20); b(a + .12, f[1] + 1.89, c - .12, f[1] + 1.89, .20); [b(a + .13 + (c - a - .26) * q / 3, z0 + .17, a + .13 + (c - a - .26) * q / 3, f[1] - .24, .15) for q in (1, 2)]
                elif c - a > 2.6: m = (a + c) / 2; b(m, z0 + .15, m, z1 - .15, .22); b(a + .15, z0 + .20, m - .15, z1 - .20, .20); b(m + .15, z1 - .20, c - .15, z0 + .20, .20)
                elif c - a > 1.2: b(a + .15, z0 + .20, c - .15, z1 - .20, .20); b(a + .15, z1 - .20, c - .15, z0 + .20, .20) if k == 0 else None
        for x, z in F: baie(x, z, 1.16, 1.75, -.24, g.random() < .62, False, (2, 3), None, bw, ri, prof=.20); planche('appui', (1.50, .20, .09), po, (x, -.36, z - .03), ar=.02, jeu=.004)
        for x in np.arange(-w / 2 + .5, w / 2 - .3, 1.02): contour('corbeau', [(0, 0), (.42, .12), (.42, .30), (0, .30)], .20, po, (x, -.02, H1 - .22), (0, 0, -PI / 2), ar=.018)
    Xb = [-16.9, -11.3, -5.7, 5.7, 11.3, 16.9]; fx = [-18.7, -15.2, -10.6, -7.2, -2.6, 2.6, 7.2, 10.6, 15.2, 18.7]; F1 = [(x, 5.35) for x in fx] + [(x, 8.70) for x in (-18.7, 18.7)]
    sur(tr(0, y0), rdc, W, Xb, 0.0); sur(tr(0, y0), etage, W, F1); sur(tr(0, y0 + D, 0, PI), rdc, W, Xb + [0.0]); sur(tr(0, y0 + D, 0, PI), etage, W, [(x, z) for x in fx for z in (5.35, 8.70)])
    for s in (-1, 1): sur(tr(s * W / 2, 0, 0, s * PI / 2), rdc, D, [-5.6, 0, 5.6]); sur(tr(s * W / 2, 0, 0, s * PI / 2), etage, D, [(x, z) for x in (-6.6, -2.2, 2.2, 6.6) for z in (5.35, 8.70)])
    # pignons
    Zr = 19.3; bz = H2 - .1; ov = 1.0
    for s in (-1, 1):
        def pignon():
            q = [(-D / 2 - .1, bz), (D / 2 + .1, bz), (0, Zr - .75)]; contour('torchis', q, .16, cr, (0, -.16, 0), ar=.004, trous=[[(x - .5, bz + .9), (x + .5, bz + .9), (x + .5, bz + 2.3), (x - .5, bz + 2.3)] for x in (-2.2, 2.2)])
            def b(x0, z0, x1, z1, l=.26): L_ = math.hypot(x1 - x0, z1 - z0); planche('bois', (L_, .22, l), po, ((x0 + x1) / 2, -.25, (z0 + z1) / 2), (0, -math.atan2(z1 - z0, x1 - x0), 0), .022, .010, coupes=max(4, int(L_ / .5)))
            pe = (Zr - .75 - bz) / (D / 2 + .1); hh = lambda x: bz + (D / 2 + .1 - abs(x)) * pe; [b(k * (D / 2), bz + .10, 0, Zr - .80, .34) for k in (-1, 1)]; b(-5.2, bz + 2.65, 5.2, bz + 2.65); b(-2.5, bz + 5.0, 2.5, bz + 5.0); [b(x, bz, x, hh(x) - .3, .24) for x in (-6.4, -4.4, -2.95, -1.45, 0, 1.45, 2.95, 4.4, 6.4)]; [b(k * 5.9, bz + .3, k * 4.6, bz + 2.4, .2) for k in (-1, 1)]; [baie(x, bz + .9, 1.0, 1.4, -.24, True, False, (2, 3), None, bw, ri, prof=.20) for x in (-2.2, 2.2)]
        sur(tr(s * W / 2, 0, 0, s * PI / 2), pignon)
    # le toit rapiécé
    ye = D / 2 + ov; ze = bz + .25; xg = W / 2 + .75; E = [-xg, -7.0 * 1.0, 5.4, 15.4, xg]; E = [-xg, -6.6, 5.2, 15.6, xg]; ma = [ar, tu, ar, tu]
    for k in range(4):
        a, b_ = E[k], E[k + 1]; toit_pan((a, -ye, ze), (b_, -ye, ze), (b_, 0, Zr), (a, 0, Zr), ma[k], .48, .34); toit_pan((b_, ye, ze), (a, ye, ze), (a, 0, Zr), (b_, 0, Zr), ma[k], .48, .34)
        n = int((b_ - a) / .62); [faitiere((a + i * (b_ - a) / n, 0, Zr + .02), (a + (i + 1) * (b_ - a) / n, 0, Zr + .02), tu, .17, .62) for i in range(n)]
    for s in (-1, 1): [planche('rive', (math.hypot(ye, Zr - ze) + .1, .10, .42), po, (s * (xg + .02), k * ye / 2, (Zr + ze) / 2 - .05), (0, k * math.atan2(Zr - ze, ye), PI / 2), .02, .004, coupes=12) for k in (-1, 1)]; tube('gouttiere', [(-xg, s * (ye + .05), ze - .10), (xg, s * (ye + .05), ze - .10)], .13, metal('cuivre'), 20); [tube('descente', courbe([(k * (W / 2 - .3), s * (ye + .05), ze - .2), (k * (W / 2 - .3), s * (D / 2 + .42), ze - .9), (k * (W / 2 - .3), s * (D / 2 + .42), 1.0), (k * (W / 2 - .3), s * (D / 2 + .5), .2)], 40), .075, metal('cuivre'), 16) for k in (-1, 1)]
    for x in np.arange(-W / 2 + .2, W / 2, .80): [planche('chevron', (1.0, .13, .16), po, (x, s * (D / 2 + .52), ze - .02), (0, s * math.atan2(Zr - ze, ye) * -1 * -1 if False else 0, PI / 2), .01, .004) for s in (-1, 1)]
    # lucarnes
    pe = (Zr - ze) / ye
    for i, x in enumerate((-15.4, -7.9, 0, 7.9, 15.4)):
        yl = -ye + 2.55; zl = ze + 2.55 * pe - .05; w, h = 1.5, 1.35; contour('jouee', [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + .78), (-w / 2, h)], .14, cr, (x, yl, zl), trous=[[(-.46, .18), (.46, .18), (.46, 1.22), (-.46, 1.22)]], ar=.004); sur(tr(x, yl + .02, zl), baie, 0, .18, .92, 1.04, -.12, i != 2, False, (2, 2), None, bw, ri, .10); di = h / pe + .9
        for q in ((-w / 2, 0, w / 2, 0), (-w / 2, h, w / 2, h)): planche('bois', (w + .1, .20, .17), po, (x, yl - .05, zl + q[1]), ar=.015, jeu=.004)
        for s in (-1, 1): planche('poteau', (h, .20, .17), po, (x + s * (w / 2 - .02), yl - .05, zl + h / 2), (0, PI / 2, 0), .015, .004); planche('arbaletrier', (1.12, .20, .17), po, (x + s * w / 4, yl - .05, zl + h + .40), (0, s * math.atan2(.78, w / 2), 0), .015, .004); A.maille('joue', [(x + s * w / 2, yl, zl), (x + s * w / 2, yl, zl + h), (x + s * w / 2, yl + h / pe, zl + h)], [(0, 1, 2)], ar); m = ma[1] if E[1] < x < E[2] or x > E[3] else ar; e0, e1 = yl - .22, yl + di + .3; za = zl + h - .18; P = [(x + s * (w / 2 + .20), e0, za), (x + s * (w / 2 + .20), e1, za), (x, e1 + .4, zl + h + .86), (x, e0, zl + h + .86)]; toit_pan(*(P if s > 0 else [P[1], P[0], P[3], P[2]]), m, .24, .17)
        n = 5; [faitiere((x, e0 + j * (e1 - e0) / n, zl + h + .88), (x, e0 + (j + 1) * (e1 - e0) / n, zl + h + .88), tu, .11, .5) for j in range(n)]
    # souches, enseigne, porte
    for x in (-10.4, 11.2): bri = brique(); [sur(tr(*o), mur, 'souche', (-l / 2, 0, 0), (1, 0, 0), l, 4.4, bri, (.30, .11), .14, .012, .008) for l, o in ((1.5, (x, .1, Zr - 1.6)), (1.5, (x, 1.3, Zr - 1.6, PI)), (1.2, (x + .75, .7, Zr - 1.6, PI / 2)), (1.2, (x - .75, .7, Zr - 1.6, -PI / 2)))]; planche('ame', (1.4, 1.1, 4.3), mortier(), (x, .7, Zr + .55), ar=.01); moulure('couronnement', carre(1.5, 1.2, x, .7), [(0, 0), (.10, .03), (.12, .06), (.12, .26), (.05, .32), (-.5, .36)], pc, z=Zr + 2.75); [tour('mitron', [(.19, 0), (.20, .05), (.15, .12), (.13, .55), (.17, .60), (.17, .66), (.12, .67)], tu, (x + s * .36, .7, Zr + 3.08), n=36) for s in (-1, 1)]
    planche('caisson', (30.4, .42, 2.45), GM('laque prune', (.105, .012, .050), (.060, .006, .028), .25, 'metal', 20, .0008), (0, y0 - .72, 9.55), ar=.06, jeu=0); tube('cadre', [(x, y0 - .95, 9.55 + z) for x, z in rect(29.9, 2.05, .3, k=6)], .045, lueur('neon rose', (1.0, .16, .46), 9.0), 14, True); neon('SÉNAT DES TAVERNIERS', 'SÉNAT DES TAVERNIERS', 1.20 / .5898, (0, y0 - 1.10, 8.90), (1.0, .28, .60), 7.5, ep=.28, bord=GM('caisson rose', (.42, .030, .12), (.26, .015, .07), .3, 'metal', 40, .0004)); [tube('potence', [(x, y0 - .2, 9.55 + z), (x, y0 - .7, 9.55 + z)], .05, metal('acier'), 12) for x in np.linspace(-14, 14, 8) for z in (-.8, .8)]
    voussoirs('arc de porte', (0, 2.45), 1.30, 1.75, y0 - .12, y0 + .36, 13, pc, clef=.08); [planche('piedroit', (.80, .48, .45), pc, (s * 1.525, y0 + .12, .42 + j * .81), (0, PI / 2, 0), .02, .004) for s in (-1, 1) for j in range(3)]
    for s in (-1, 1): [planche('latte', (2.5, .08, .285), bw, (s * (.16 + j * .30), y0 + .34, 1.35), (0, PI / 2, 0), .012, .004) for j in range(4)]; [planche('penture', (1.05, .03, .08), metal('acier'), (s * .72, y0 + .285, z), ar=.01, jeu=0) for z in (.65, 2.05)]; [tour('clou', [(0, .022), (.018, .017), (.028, 0)], metal('acier'), (s * (.30 + j * .25), y0 + .27, z), (PI / 2, 0, 0), n=16) for j in range(4) for z in (.65, 2.05)]; tube('anneau', [(s * .20 + .10 * C(t), y0 + .25, 1.30 + .10 * S(t)) for t in np.linspace(0, TAU, 40)[:-1]], .016, la, 12, True)
    q = [(-1.26, 0), (1.26, 0)] + [(1.26 * C(t), 1.26 * S(t)) for t in np.linspace(0, PI, 30)][1:-1]; contour('imposte', q, .03, chaude(2), (0, y0 + .36, 2.72)); [tube('rayon', [(.35 * C(a), y0 + .32, 2.72 + .35 * S(a)), (1.24 * C(a), y0 + .32, 2.72 + 1.24 * S(a))], .022, bw, 10) for a in np.linspace(.35, PI - .35, 6)]; tube('coeur', [(.35 * C(a), y0 + .32, 2.72 + .35 * S(a)) for a in np.linspace(0, PI, 24)], .022, bw, 10); planche('traverse', (2.6, .12, .12), bw, (0, y0 + .33, 2.66), ar=.015, jeu=0); [planche('seuil', (3.6 - i * .6, 1.0 - i * .4, .16), pc, (0, y0 - .35 + i * .2, .08 + i * .16), ar=.025) for i in range(2)]
    for s in (-1, 1): tube('potence', courbe([(s * 2.35, y0 - .02, 2.9), (s * 2.35, y0 - .30, 3.10), (s * 2.35, y0 - .52, 2.95)], 24), .028, la, 14); globe('globe', (s * 2.35, y0 - .52, 2.62), .21, la, metal('or'), chaude(5))
@asset('halles', 'batiments', 'les Halles : fonte verte, brique, grande voûte de verre, étals et lampes à l’intérieur')
def _():
    ve = GM('fonte verte', (.022, .135, .100), (.010, .070, .052), .32, 'metal', 30, .0016, usure=(.20, .10, .05)); br, pi, mo = brique(), pierre_t('pierre des halles', (.50, .47, .41), (.35, .33, .285)), mortier(); dor = metal('or'); vi = verre('vitre des halles', (.80, .88, .80), .06); W, D = 40.0, 18.0; Zs = 9.8; R = 9.0; hv = 8.7; n = 14; X = np.linspace(-W / 2, W / 2, n + 1); r1, r2, v1 = drap('raie rouge', (.52, .020, .036), (.38, .010, .022)), drap('raie blanche', (.80, .76, .66), (.66, .60, .50)), drap('raie verte', (.05, .27, .17))
    planche('dalle', (W + 1.4, D + 1.4, .16), pi, (0, 0, .08), ar=.03, coupes=20); P = [(X[i] + (j % 2) * .55 * 0 + .5 + k * 1.11, -D / 2 + .55 + j * 1.11, .17) for i in range(0) for j in range(0) for k in range(0)]; a, b = np.meshgrid(np.linspace(-W / 2 + .6, W / 2 - .6, 36), np.linspace(-D / 2 + .6, D / 2 - .6, 16)); blocs('pavage', np.c_[a.ravel(), b.ravel(), np.full(a.size, .18)], (1.09, 1.10, .06), pi, None, .012, jeu=.004)
    # mur bas de brique et façade de fonte : poteaux, linteaux, vitrage à petits fers
    def facade(l, m, ouv=()):
        ps = l / m; t_ = [rectangle(i * ps, (i + 1) * ps, -1, 2) for i in ouv]; mur('brique', (-l / 2, 0, .16), (1, 0, 0), l, 1.0, br, (.36, .125), .26, .012, .010, t_)
        for i in range(m):
            if i not in ouv: x = -l / 2 + (i + .5) * ps; planche('appui', (ps - .02, .46, .13), pi, (x, .08, 1.24), ar=.025, jeu=.003); planche('ame', (ps - .02, .12, .98), mo, (x, .20, .66), ar=.005, jeu=0)
        for i in range(m + 1):
            x = -l / 2 + i * ps; tour('poteau', [(.26, .16), (.26, .62, 'v'), (.20, .70), (.20, .95, 'v'), (.135, 1.02), (.125, 1.3), (.110, Zs - 1.3), (.15, Zs - 1.24, 'v'), (.13, Zs - 1.12), (.22, Zs - .62), (.24, Zs - .58), (.24, Zs - .50)], ve, (x, -.10, 0), n=48, lis=2, deforme=cannele(12, .10, 1.4, Zs - 1.4)); [volute('console', (x + s * .42, Zs - .86), .24, ve, s, 1, 0, .038) or [place(o, (0, -.10, 0)) for o in A.PIECES[-2:]] for s in (-1, 1) if -l / 2 < x + s < l / 2]
        for z, h in ((5.0, .24), (Zs - .32, .52)): planche('poutre', (l + .1, .24, h), ve, (0, -.04, z), ar=.03, jeu=0); [planche('rive', (l + .1, .32, .05), ve, (0, -.04, z + s * h / 2), ar=.01, jeu=0) for s in (-1, 1)]
        for i in range(m):
            x = -l / 2 + (i + .5) * ps
            if i in ouv: continue
            for z0, z1 in ((1.30, 4.88), (5.12, Zs - .58)): A.maille('vitre', [(x - ps / 2, .05, z0), (x + ps / 2, .05, z0), (x + ps / 2, .05, z1), (x - ps / 2, .05, z1)], [(0, 1, 2, 3)], vi); [tube('fer', [(x - ps / 2 + ps * k / 5, .04, z0), (x - ps / 2 + ps * k / 5, .04, z1)], .016, ve, 8) for k in range(1, 5)]; [tube('fer', [(x - ps / 2, .04, z), (x + ps / 2, .04, z)], .016, ve, 8) for z in np.linspace(z0, z1, 6)[1:-1]]
            [sphere('rosace', (.10, .05, .10), dor, (x + k * ps / 4, -.17, Zs - .32), n=20) for k in (-1, 0, 1)]
    sur(tr(0, -D / 2), facade, W, n, (6, 7)); sur(tr(0, D / 2, 0, PI), facade, W, n, ()); [sur(tr(s * W / 2, 0, 0, s * PI / 2), facade, D, 6, (2, 3)) for s in (-1, 1)]
    moulure('cheneau', carre(W + .1, D + .1), [(-.3, 0), (.10, 0), (.12, .08), *quart((.14, .10), (.44, .34)), (.52, .36), (.52, .50), (.44, .54), (.40, .34), (-.4, .34)], ve, z=Zs - .06)
    # la voûte : fermes de fonte, pannes, petits fers, verre
    arc = lambda e, t: ((R + e) * -np.cos(t), Zs + .30 + (hv + e) * np.sin(t))
    for i in range(n + 1):
        t = np.linspace(0, PI, 70); y, z = arc(0, t); tube('ferme', np.stack([0 * t + X[i], y, z], 1), .11, ve, 14); y, z = arc(-.55, t); tube('contre-ferme', np.stack([0 * t + X[i], y, z], 1), .065, ve, 12); T = np.linspace(.03, PI - .03, 37)
        for a, b in zip(T[:-1], T[1:]): (p, q), (u, v) = arc(0, a), arc(-.55, b); (p2, q2), (u2, v2) = arc(-.55, a), arc(0, b); k = int(round((a - .03) / (T[1] - T[0]))); A_, B_ = ((p, q), (u, v)) if k % 2 else ((p2, q2), (u2, v2)); tube('treillis', [(X[i], *A_), (X[i], *B_)], .032, ve, 8)
    T = np.linspace(0, PI, 25)
    for k, t in enumerate(T): y, z = arc(.06, t); tube('panne', [(-W / 2, y, z), (W / 2, y, z)], .06 if k % 4 == 0 else .030, ve, 10)
    for i in range(n):
        for j in range(1, 4): x = X[i] + j * (X[1] - X[0]) / 4; t = np.linspace(0, PI, 60); y, z = arc(.07, t); tube('petit fer', np.stack([0 * t + x, y, z], 1), .018, ve, 8)
    t = np.linspace(0, PI, 60); y, z = arc(.03, t); A.maille('verriere', [(s * W / 2, a, b) for s in (-1, 1) for a, b in zip(y, z)], [(i, 60 + i, 61 + i, i + 1) for i in range(59)], vi, angle=80)
    for s in (-1, 1):      # les pignons en éventail
        x = s * W / 2; A.maille('pignon', [(x, a, b) for a, b in zip(y, z)], [tuple(range(60))], vi); [tube('eventail', [(x, .0 + R * r0 * -C(a), Zs + .3 + hv * r0 * S(a)), (x, R * r1_ * -C(a), Zs + .3 + hv * r1_ * S(a))], .038, ve, 10) for r0, r1_, m in ((.22, .60, 10), (.60, 1.0, 20)) for a in np.linspace(0, PI, m + 1)]; [tube('cercle', [(x, R * r0 * -C(a), Zs + .3 + hv * r0 * S(a)) for a in np.linspace(0, PI, 60)], .055, ve, 12) for r0 in (.22, .60)]; tour('medaillon', [(0, .16), (.70, .16), (.95, .10), (1.05, 0)], ve, (x, 0, Zs + .95), (0, s * PI / 2, 0), n=72); groin('groin', (x + s * .18, 0, Zs + .95), .50, dor, (0, 0, s * PI / 2))
        t2 = np.linspace(0, PI, 60); y2, z2 = arc(.14, t2); tube('rive', np.stack([0 * t2 + x + s * .06, y2, z2], 1), .17, ve, 16); sphere('boule', .26, dor, (x + s * .06, 0, Zs + .3 + hv + .55), n=32)
    # le lanterneau
    zt = Zs + .3 + hv; LW = 34.0; [planche('jalousie', (LW, .04, .16), ve, (0, s * 1.35, zt - .05 + .16 * j), (s * .5, 0, 0), .006, 0) for s in (-1, 1) for j in range(5)]; [planche('potelet', (1.1, .12, .12), ve, (x, s * 1.35, zt + .20), (0, PI / 2, 0), .01, 0) for x in np.linspace(-LW / 2, LW / 2, 19) for s in (-1, 1)]; ar, tu = ardoise_(), Q.famille(__import__('arpagnon').terre('rouge'), 'pierre', .9); E = np.linspace(-LW / 2 - .4, LW / 2 + .4, 4)
    for k in range(3): a, b = E[k], E[k + 1]; m = (tu, ar, tu)[k]; toit_pan((a, -2.0, zt + .70), (b, -2.0, zt + .70), (b, 0, zt + 1.55), (a, 0, zt + 1.55), m, .28, .20); toit_pan((b, 2.0, zt + .70), (a, 2.0, zt + .70), (a, 0, zt + 1.55), (b, 0, zt + 1.55), m, .28, .20); [faitiere((a + i * (b - a) / 18, 0, zt + 1.58), (a + (i + 1) * (b - a) / 18, 0, zt + 1.58), tu, .13, .62) for i in range(18)]
    # le porche et l'enseigne
    y = -D / 2; q = [(-3.3, 0), (3.3, 0), (3.3, 6.4), (-3.3, 6.4)]; hol = [(-2.2, -.1), (2.2, -.1)] + [(2.2 * C(t), 3.6 + 2.2 * S(t)) for t in np.linspace(0, PI, 36)]; contour('porche', [(-3.3, .16), (-2.2, .16)] + [(-2.2 * C(t), 3.6 + 2.2 * S(t)) for t in np.linspace(0, PI, 40)] + [(2.2, .16), (3.3, .16), (3.3, 6.5), (-3.3, 6.5)], 1.7, ve, (0, y - .55, 0), ar=.04); tube('archivolte', [(-2.32, y - 1.42, .3)] + [(-2.32 * C(t), y - 1.42, 3.6 + 2.32 * S(t)) for t in np.linspace(0, PI, 50)] + [(2.32, y - 1.42, .3)], .075, dor, 16); moulure('corniche du porche', carre(6.6, 1.7, 0, y - .55), [(-.3, 0), (.04, 0), *quart((.06, .04), (.30, .26)), (.36, .28), (.36, .44), (-.5, .56)], ve, z=6.45); [planche('caisson', (z1 - z0, .05, .62), ve, (s * 2.80, y - 1.42, (z0 + z1) / 2), (0, PI / 2, 0), .02, 0) for s in (-1, 1) for z0, z1 in ((.5, 1.7), (1.95, 4.2))]; [globe('globe', (s * 3.05, y - 1.75, 4.75), .24, ve, dor, chaude(5)) or tube('potence', [(s * 3.05, y - 1.40, 4.45), (s * 3.05, y - 1.75, 4.45)], .035, ve, 12) for s in (-1, 1)]
    planche('panneau', (22.6, .34, 2.7), GM('laque noire verte', (.012, .045, .036), (.006, .026, .020), .24, 'metal', 20, .0008), (0, y - .62, 8.55), ar=.06, jeu=0); tube('cadre', [(x, y - .81, 8.55 + z) for x, z in rect(22.1, 2.25, .2, k=5)], .05, dor, 14, True); neon('LES HALLES', 'LES HALLES', 1.62 / .5898, (0, y - .98, 7.74), (1.0, .72, .36), 6.0, ep=.34, bord=dor); ampoules([(x, y - .82, 8.55 + z) for x in np.linspace(-11.0, 11.0, 34) for z in (-1.30, 1.30)], .075, dor)
    for i in (0, 1, 3, 10, 12, 13): store((X[i] + X[i + 1]) / 2, 4.75, X[1] - X[0] - .5, 1.15, r1 if i % 2 else v1, r2, y - .22, .40, 7)
    # dedans : colonnes, lampes, étals garnis de cageots et de jambons
    for x in X[2:-2:2]:
        for s in (-1, 1): tour('colonne', [(.24, .2), (.24, .6, 'v'), (.13, .72), (.11, Zs - .4), (.24, Zs - .1), (.24, Zs)], ve, (x, s * 4.6, 0), n=48)
        tube('tirant', [(x, -R, Zs + .2), (x, R, Zs + .2)], .035, ve, 10); [tube('fil', [(x, yy, Zs + .2), (x, yy, 6.9)], .010, ve, 6) or tour('abat-jour', [(.05, 6.95), (.10, 6.90), (.42, 6.62), (.44, 6.58)], ve, (x, yy, 0), n=48) or sphere('ampoule', .13, chaude(16), (x, yy, 6.60), n=24) for yy in (-3.0, 0, 3.0)]
    bo = bois('chene'); fr = [GM('pommes', (.42, .030, .024), (.25, .014, .012), .25, 'peau', 40, .0006), GM('choux', (.16, .28, .080), (.08, .16, .040), .5, 'peau', 30, .002), GM('oranges', (.70, .24, .030), (.52, .14, .014), .4, 'peau', 90, .0012), GM('jambons', (.42, .13, .045), (.24, .060, .022), .35, 'croute', 30, .002)]
    for k, x in enumerate(np.linspace(-W / 2 + 3.0, W / 2 - 3.0, 9)):
        for s in (-1, 1):
            if abs(x) < 2.6 and s < 0: continue
            yy = s * 6.2; planche('etal', (3.0, 1.5, .08), bo, (x, yy, 1.05), (s * -.14, 0, 0), .01, .004); planche('jupe', (2.9, .05, .85), r1 if k % 2 else v1, (x, yy - .66, .62), ar=.01, jeu=.002); planche('jupe', (2.9, .05, .85), r1 if k % 2 else v1, (x, yy + .66, .62), ar=.01, jeu=.002)
            for c in range(4):
                xx = x - 1.1 + c * .74; m = fr[(k + c) % 4]; [planche('cageot', (.66, .02, .16), bo, (xx, yy + q * .42, 1.20), ar=.003, jeu=.002) for q in (-1, 1)]; [planche('cageot', (.84, .02, .16), bo, (xx + q * .33, yy, 1.20), (0, 0, PI / 2), .003, .002) for q in (-1, 1)]
                for u in range(5):
                    for v in range(6): sphere('denree', .070 * A.R.uniform(.9, 1.1), m, (xx - .25 + u * .125 + A.R.normal(0, .008), yy - .34 + v * .135, 1.20 + A.R.normal(0, .012)), n=8)
