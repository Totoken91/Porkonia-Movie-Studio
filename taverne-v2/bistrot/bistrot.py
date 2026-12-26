"""La taverne porkonienne, essai de style : bistrot de campagne français des années 2000, branché sur des machines absurdes.
BIB=<bibliothèque> python bistrot.py scene.blend ; se rend avec taverne-v2/rendre.py (plans dans PLANS). Pièces rapides, matières calculées par Blender."""
import os, sys, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.environ['BIB']); import charger as B
ICI = os.path.dirname(os.path.abspath(__file__)); IM = ICI + '/img/'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; P = B.poser; g = random.Random(5); u = g.uniform
COL = [S.collection]; X, Y, H = 3.5, 4.0, 2.7
def lin(h): return tuple((lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1,)
# ---------------------------------------------------------------- matières
def mat(nom, c, rug=.5, metal=0, vernis=0, varie=.25, bosse=0, ech=6, fil=None, verre=0, lueur=0):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; b = N['Principled BSDF']; c = lin(c) if isinstance(c, str) else c
    b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = vernis; b.inputs['Coat Roughness'].default_value = .12; b.inputs['Base Color'].default_value = c
    if verre: b.inputs['Transmission Weight'].default_value = verre; b.inputs['IOR'].default_value = 1.12; return m
    if lueur: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = lueur; return m
    o = N.new('ShaderNodeTexCoord').outputs['Object']; i = N.new('ShaderNodeObjectInfo').outputs['Random']; q = N.new('ShaderNodeMapping'); L.new(o, q.inputs[0]); q.inputs['Scale'].default_value = fil or (1, 1, 1); a = N.new('ShaderNodeVectorMath'); L.new(q.outputs[0], a.inputs[0]); w = N.new('ShaderNodeCombineXYZ'); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 40; L.new(i, k.inputs[0]); L.new(k.outputs[0], w.inputs[0]); L.new(k.outputs[0], w.inputs[1]); L.new(w.outputs[0], a.inputs[1])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = ech; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .65; L.new(a.outputs[0], n.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .70
    for e, f in zip(r.color_ramp.elements, (1 - varie, 1 + varie * .8)): e.color = (*[min(1, v * f) for v in c[:3]], 1)
    L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); z = N.new('ShaderNodeMapRange'); z.inputs[3].default_value = max(.03, rug - .10); z.inputs[4].default_value = min(1, rug + .14); L.new(n.outputs[0], z.inputs[0]); L.new(z.outputs[0], b.inputs['Roughness'])
    if bosse: h = N.new('ShaderNodeBump'); h.inputs['Distance'].default_value = bosse; h.inputs['Strength'].default_value = .8; L.new(n.outputs[0], h.inputs['Height']); L.new(h.outputs[0], b.inputs['Normal'])
    return m
def image(nom, f, rug=.6, vernis=0, lueur=0, bosse=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(IM + f, check_existing=True); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = vernis; b.inputs['Coat Roughness'].default_value = .1
    L.new(t.outputs[0], b.inputs['Emission Color' if lueur else 'Base Color'])
    if lueur: b.inputs['Emission Strength'].default_value = lueur; b.inputs['Base Color'].default_value = (.01, .01, .01, 1)
    if bosse: h = N.new('ShaderNodeBump'); h.inputs['Distance'].default_value = bosse; L.new(t.outputs[0], h.inputs['Height']); L.new(h.outputs[0], b.inputs['Normal'])
    return m
VERNI = mat('bois verni', '#7a4220', .34, vernis=.5, varie=.45, ech=5, fil=(9, 9, .8), bosse=.001); VERNIH = mat('bois verni couché', '#7a4220', .34, vernis=.5, varie=.45, ech=5, fil=(.8, 9, 9), bosse=.001); PIN = mat('chêne clair', '#b9793c', .38, vernis=.4, varie=.35, ech=6, fil=(8, 8, .9)); BRUN = mat('poutre peinte', '#5b3520', .6, varie=.3, ech=4, fil=(.6, 6, 6), bosse=.004)
PLATRE = mat('plâtre jauni', '#e6d6ae', .85, varie=.14, ech=3, bosse=.004); ZINC = mat('zinc', '#aeb4b6', .30, 1, varie=.25, ech=7); INOX = mat('inox', '#c9cdd0', .22, 1, varie=.05, ech=3); CUIVRE = mat('cuivre', '#d07a45', .20, 1, varie=.35, ech=9); LAITON = mat('laiton', '#d9a441', .20, 1, varie=.25, ech=9); CHROME = mat('chrome', '#dfe3e6', .07, 1, varie=.05)
NOIR = mat('plastique noir', '#17171a', .4); BEIGE = mat('plastique beige', '#d2c6a2', .45, varie=.1); SKAI = mat('skaï rouge', '#a3161f', .33, vernis=.3, varie=.15, ech=14, bosse=.002); FORMICA = mat('formica jaune', '#f0c04a', .25, vernis=.4, varie=.08, ech=60); FORMIB = mat('formica turquoise', '#4fb6ac', .25, vernis=.4, varie=.08, ech=60); FONTE = mat('fonte verte', '#26483a', .45, varie=.2); BLANC = mat('émail blanc', '#eee9dc', .25, vernis=.5, varie=.06); ROSE = mat('rose cochon', '#ef9aa2', .4, vernis=.2, varie=.12); BLEU = mat('bleu maillot', '#2b5fb8', .4); ROUGE = mat('rouge vif', '#c9202a', .35, vernis=.3); VERT = mat('feutre vert', '#2f8a46', .85); FEUILLE = mat('feuille', '#3d7a35', .4, varie=.35)
VERRE = mat('verre', (.97, 1, .99, 1), .02, verre=1); VERREB = mat('verre bleuté', (.80, .96, 1, 1), .02, verre=1); BIERE = mat('bière qui luit', '#ff8408', lueur=1.35); CYAN = mat('cyan', '#38e6ff', lueur=9); NEON = mat('néon', '#fff2d8', lueur=11); ROSEN = mat('néon rose', '#ff3f7d', lueur=9); LEDR = mat('led rouge', '#ff1a10', lueur=14); LEDV = mat('led verte', '#35ff5a', lueur=10); OPALE = mat('opaline orange', '#ff6a10', lueur=1.3)
# ---------------------------------------------------------------- formes
def pose(o, m, p, rot=(0, 0, 0), lisse=False):
    COL[-1].objects.link(o); o.location = p; o.rotation_euler = [math.radians(a) for a in rot]
    if m: o.data.materials.append(m)
    if lisse: [setattr(f, 'use_smooth', True) for f in o.data.polygons]
    return o
def maille(n, V, Q, uv=None):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], Q)
    if uv: l = me.uv_layers.new(name='uv'); [setattr(l.data[i], 'uv', uv[me.loops[i].vertex_index]) for i in range(len(me.loops))]
    return bpy.data.objects.new(n, me)
def boite(a, b, c, p, m, rot=(0, 0, 0), bi=.006):
    a, b, c = a / 2, b / 2, c / 2; V = [(x, y, z) for x in (-a, a) for y in (-b, b) for z in (-c, c)]; o = pose(maille('boîte', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), m, p, rot)
    if bi: k = o.modifiers.new('b', 'BEVEL'); k.width = min(bi, min(a, b, c) * .9); k.segments = 3; k.harden_normals = False; [setattr(f, 'use_smooth', True) for f in o.data.polygons]; o.modifiers.new('n', 'WEIGHTED_NORMAL').keep_sharp = True
    return o
def tour(pr, m, p, rot=(0, 0, 0), n=48):
    V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in pr for i in range(n)]; Q = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]; o = pose(maille('tour', V, Q), m, p, rot, True); k = o.modifiers.new('s', 'EDGE_SPLIT'); k.split_angle = .7; return o
def cyl(r, h, p, m, rot=(0, 0, 0), n=40, b=.004): return tour([(0, 0), (r - b, 0), (r, b), (r, h - b), (r - b, h), (0, h)], m, p, rot, n)
def boule(r, p, m, e=(1, 1, 1), rot=(0, 0, 0)): o = tour([(r * math.sin(a * math.pi / 16), -r * math.cos(a * math.pi / 16)) for a in range(17)], m, p, rot, 32); o.scale = e; return o
def tube(pts, r, m, rond=.08, ferme=False, res=6):
    """Un tuyau à coudes arrondis."""
    q = [Vector(p) for p in pts]; W = [q[0]]
    for a, b, c in zip(q, q[1:], q[2:]):
        k = min(rond, (a - b).length * .48, (c - b).length * .48); s, e = b + (a - b).normalized() * k, b + (c - b).normalized() * k; W += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t for t in (0, .2, .4, .6, .8, 1)] if k > .002 else [b]
    W.append(q[-1]); d = bpy.data.curves.new('tube', 'CURVE'); d.dimensions = '3D'; s = d.splines.new('POLY'); s.points.add(len(W) - 1); [setattr(x, 'co', (*v, 1)) for x, v in zip(s.points, W)]; s.use_cyclic_u = ferme; s.use_smooth = True; d.bevel_depth = r; d.bevel_resolution = res; d.use_fill_caps = True; return pose(bpy.data.objects.new('tube', d), m, (0, 0, 0))
def pan(p, a, b, m, ex, ey=None, n=(0, 0)):
    """Un panneau plat, texture à l'échelle (ex, ey en mètres)."""
    p, a, b = Vector(p), Vector(a), Vector(b); ey = ey or ex; A, C = a.length, b.length; return pose(maille('pan', [p, p + a, p + a + b, p + b], [(0, 1, 2, 3)], [(n[0], n[1]), (n[0] + A / ex, n[1]), (n[0] + A / ex, n[1] + C / ey), (n[0], n[1] + C / ey)]), m, (0, 0, 0))
def tableau(f, w, h, p, lac=0, cadre=None, lueur=0, ep=.02, pli=0):
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); a = Vector((c, s, 0)); n = Vector((s, -c, 0)); p = Vector(p); m = bpy.data.materials.get(f) or image(f, f, .4 if lueur else .7, .5 if lueur else 0, lueur); pan(p - a * w / 2 - Vector((0, 0, h / 2)) + n * (ep + .001), a * w, (0, 0, h), m, w, h)
    if cadre: boite(w + .05, ep * 2, h + .05, p, cadre, (0, 0, lac))
def groupe(nom, f):
    c = bpy.data.collections.new(nom); COL.append(c); f(); COL.pop(); return c
def met(c, p, lac=0, e=1): o = bpy.data.objects.new(c.name, None); COL[-1].objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = c; o.location = (*p, 0)[:3]; o.rotation_euler[2] = math.radians(lac); o.scale = (e,) * 3; return o
def lampe(p, w, c, t=.1, vers=None, ty=None):
    l = bpy.data.lights.new('l', 'AREA' if vers else 'POINT'); l.energy = w; l.color = c[:3]
    if vers: l.size = t
    else: l.shadow_soft_size = t
    if ty: l.shape = 'RECTANGLE'; l.size, l.size_y = t, ty
    o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = p; o.visible_camera = o.visible_transmission = False
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False
    return o
# ---------------------------------------------------------------- la pièce : damier, lambris, papier peint, plafond à fausses poutres
pan((-X, -Y, 0), (2 * X, 0, 0), (0, 2 * Y, 0), image('damier', 'damier.png', .30, .35, bosse=.0015), 1.6)
PAP = image('papier peint', 'papier.png', .75); FEN = {'g': (-1.55, 1.7), 'd': (-.35, 2.3)}      # centre et largeur des fenêtres des murs de côté
def mur(p, a, L):
    a = Vector(a); p = Vector(p); n = Vector((-a.y, a.x, 0)); lac = math.degrees(math.atan2(a.y, a.x)); pan(p + Vector((0, 0, 1.06)), a * L, (0, 0, H - 1.06), PAP, .74); pan(p, a * L, (0, 0, 1.1), VERNI, 1); k = int(L / .105); w = L / k
    for i in range(k): boite(w - .003, .018, 1.0, p + a * (i + .5) * w + n * .010 + Vector((0, 0, .54)), VERNI, (0, 0, lac), .004)
    boite(L, .032, .12, p + a * L / 2 + n * .018 + Vector((0, 0, .06)), VERNIH, (0, 0, lac)); boite(L, .055, .045, p + a * L / 2 + n * .024 + Vector((0, 0, 1.06)), VERNIH, (0, 0, lac), .012); boite(L, .05, .07, p + a * L / 2 + n * .02 + Vector((0, 0, H - .035)), BRUN, (0, 0, lac), .02)
def fenetre(s, y, w):
    z, h = 1.02, 1.28; x = s * X; f = -s; cam = image('campagne', 'campagne.png', 1, 0, 1.9) if 'campagne' not in bpy.data.materials else bpy.data.materials['campagne']; pan((x + s * .02 - s * .055, y - w / 2 * -s, z), (0, w * -s, 0), (0, 0, h), cam, w, h)
    for q in (-w / 2, 0, w / 2): boite(.07, .06 if q else .05, h + .06, (x + f * .05, y + q, z + h / 2), BLANC)
    for q in (0, h * .68, h): boite(.07, w + .06, .06 if q in (0, h) else .035, (x + f * .05, y, z + q), BLANC)
    boite(.18, w + .16, .035, (x + f * .09, y, z - .03), VERNI); V, Q, T = [], [], []; n = 90      # rideau vichy froncé
    for k in (-1, 1):
        b = len(V)
        for i in range(n):
            t = i / (n - 1); yy = y + k * (w / 2 + .10 - t * w * .27); d = .035 * math.sin(t * 34) + .012 * math.sin(t * 81 + k); V += [(x + f * (.13 + d), yy, z + h + .10), (x + f * (.13 + d * 1.25), yy - k * .03 * t, z + .02)]; T += [(t * 3.2, 0), (t * 3.2, 4.6)]
        Q += [(b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1) for i in range(n - 1)]
    o = pose(maille('rideau', V, Q, T), VICHY, (0, 0, 0), lisse=True); tube([(x + f * .13, y - w / 2 - .18, z + h + .115), (x + f * .13, y + w / 2 + .18, z + h + .115)], .011, LAITON); lampe((x + f * .22, y, z + h / 2), 75, (.80, .90, 1), w * .9, (0, y, .3), h)
VICHY = image('vichy', 'vichy.png', .85)
mur((X, Y, 0), (-1, 0, 0), 2 * X); mur((-X, Y, 0), (0, -1, 0), 2 * Y); mur((X, -Y, 0), (0, 1, 0), 2 * Y); mur((-X, -Y, 0), (1, 0, 0), 2 * X)
fenetre(-1, -1.55, 1.7); fenetre(1, -.35, 2.1)
pan((-X, Y, H), (2 * X, 0, 0), (0, -2 * Y, 0), PLATRE, 1)
for y in (-3.0, -1.2, .6, 2.4): [P('poutre', (k * 1.62, y, H + .02), lacet=0 if k > 0 else 180) for k in (-1, 1)]
# ---------------------------------------------------------------- le comptoir : façade en lambris et skaï capitonné, dessus en zinc
Cx, Cw, Cy, Cz = -1.25, 4.1, 2.15, 1.06
boite(Cw, .55, Cz - .06, (Cx, Cy, (Cz - .06) / 2), VERNI); boite(Cw + .14, .72, .055, (Cx, Cy - .02, Cz - .03), ZINC, bi=.022); boite(Cw + .02, .03, .13, (Cx, Cy - .285, .065), VERNIH)
for i in range(6):
    x = Cx - Cw / 2 + (i + .5) * Cw / 6; w = Cw / 6 - .05
    for a in range(3):
        for b in range(3): q = boite(w / 3 - .002, .07, .60 / 3 - .002, (x + (a - 1) * w / 3, Cy - .285, .60 + (b - 1) * .2), SKAI, bi=.034)
    for a in (-.5, .5):
        for b in (-.5, .5): boule(.011, (x + a * w / 3, Cy - .305, .60 + b * .2), LAITON)
    for s in (-1, 1): boite(.03, .05, .86, (x + s * (w / 2 + .013), Cy - .29, .56), VERNI)
tube([(Cx - Cw / 2, Cy - .47, .20), (Cx + Cw / 2, Cy - .47, .20)], .021, LAITON); [tube([(Cx + k * Cw / 2.05, Cy - .28, .20), (Cx + k * Cw / 2.05, Cy - .47, .20)], .014, LAITON) for k in (-1, -.5, 0, .5, 1)]
def f_():
    cyl(.17, .02, (0, 0, 0), CHROME); cyl(.026, .70, (0, 0, .02), CHROME); tour([(.16, 0), (.19, .008), (.19, .03), (.16, .036)], CHROME, (0, 0, .69)); tour([(0, .02), (.17, .02), (.195, .045), (.19, .085), (.14, .105), (0, .110)], SKAI, (0, 0, .69)); tube([(.15 * math.cos(a / 24 * 6.2832), .15 * math.sin(a / 24 * 6.2832), .26) for a in range(24)], .010, CHROME, 0, True); [tube([(0, 0, .26), (.15 * math.cos(a), .15 * math.sin(a), .26)], .007, CHROME) for a in (0, 2.09, 4.19)]
TAB = groupe('tabouret de bar', f_); [met(TAB, (x, 1.42 + u(-.05, .05)), u(0, 90)) for x in (-2.85, -2.05, -1.2, .35)]
# ce qui traîne sur le zinc
P('tireuse', (-1.75, 2.2, Cz), ech=1.05); P('caisse-enregistreuse', (.45, 2.18, Cz), lacet=-8, ech=.85); [P('chope-douzi-pleine', (x, y, Cz), lacet=l) for x, y, l in ((-1.32, 1.98, 30), (-1.18, 2.1, 200), (-2.35, 1.96, 120))]; P('planche-charcuterie', (-.55, 2.08, Cz), lacet=10)
def f_():      # le présentoir à œufs durs
    for z, r, k in ((.06, .105, 8), (.15, .075, 5)):
        tube([(r * math.cos(a / 20 * 6.2832), r * math.sin(a / 20 * 6.2832), z) for a in range(20)], .003, CHROME, 0, True)
        for i in range(k): a = i / k * 6.2832; tour([(.018, 0), (.019, .004), (.018, .006)], CHROME, (r * math.cos(a), r * math.sin(a), z)); boule(.021, (r * math.cos(a), r * math.sin(a), z + .022), OEUF, (1, 1, 1.28))
    cyl(.004, .27, (0, 0, 0), CHROME); boule(.012, (0, 0, .275), ROUGE); tour([(0, 0), (.09, 0), (.09, .006), (0, .008)], CHROME, (0, 0, 0))
OEUF = mat('coquille', '#e0b48c', .5, varie=.12); met(groupe('œufs durs', f_), (-.98, 2.12, Cz), e=1.15)
def ecran(f, p, lac, e=1, coul=BEIGE, lu=2.2):
    def f_():
        boite(.42, .10, .36, (0, -.16, .20), coul, bi=.03); boite(.34, .30, .29, (0, .02, .20), coul, bi=.05); boite(.33, .012, .265, (0, -.207, .215), NOIR, bi=.004); tableau(f, .295, .225, (0, -.195, .215), 0, None, lu); cyl(.012, .012, (.17, -.208, .05), LEDV, (90, 0, 0), 16, .002); [boite(.03, .008, .010, (-.15 + i * .045, -.212, .05), NOIR, bi=.002) for i in range(4)]
    met(groupe('écran ' + f, f_), p, lac, e)
ecran('ecran.png', (-2.92, 2.2, Cz), -14); boite(.40, .15, .025, (-2.90, 1.93, Cz + .014), BEIGE, (4, 0, -14)); [boite(.022, .020, .012, (-2.90 + (i - 6) * .027 * .97 + (j - 1.5) * .006, 1.93 + (j - 1.5) * .027 - (i - 6) * .0068, Cz + .033), BLANC, (4, 0, -14), .003) for i in range(13) for j in range(4)]
# ---------------------------------------------------------------- derrière le comptoir : étagères, bouteilles, afficheur, coucou
MIR = mat('miroir', '#dfe6e4', .04, 1, varie=.02); boite(2.5, .03, .95, (-1.35, Y - .05, 1.72), VERNI, bi=.02); pan((-2.52, Y - .069, 1.30), (2.34, 0, 0), (0, 0, .84), MIR, 1)
for z in (1.30, 1.66, 2.02):
    boite(2.5, .19, .024, (-1.35, Y - .15, z), VERNIH); tube([(-2.6, Y - .245, z + .05), (-.1, Y - .245, z + .05)], .005, LAITON); x = -2.5
    if z < 2:
        while x < -.2: n = g.choice(('bouteille-ambree', 'bouteille-eau-de-vie', 'bouteille-ambree', 'chope-douzi-vide')); P(n, (x, Y - .15 + u(-.02, .02), z + .012), lacet=u(0, 360), ech=u(.95, 1.12) if 'b' == n[0] else .95); x += .16 if n[0] == 'c' else .098
boite(3.6, .42, .90, (-1.5, Y - .24, .45), VERNI); boite(3.66, .46, .035, (-1.5, Y - .25, .915), FORMIB, bi=.012); [P('chope-douzi-vide', (x, Y - .28, .933), lacet=u(0, 360)) for x in (-2.9, -2.72, -2.55, -2.38)]; P('grill-a-saucisses', (-.75, Y - .32, .933), ech=.50); P('chope-gres', (.05, Y - .28, .933))
boite(1.02, .07, .27, (-1.35, Y - .10, 2.40), NOIR, bi=.015); tableau('led.png', .96, .213, (-1.35, Y - .125, 2.40), 0, None, 5); P('horloge-coucou', (.42, Y - .05, 1.85), ech=.95)
# trophées de foot et tête de cochon à antenne
def tete():
    boule(.17, (0, -.12, 0), ROSE, (1, .95, .95)); tour([(.078, 0), (.085, .012), (.080, .10), (.09, .16)], ROSE, (0, -.35, -.035), (-90, 0, 0)); cyl(.080, .02, (0, -.345, -.035), ROSE, (90, 0, 0), b=.009); [boule(.017, (s * .028, -.366, -.032), NOIR, (.8, .3, 1.2)) for s in (-1, 1)]
    for s in (-1, 1): boule(.075, (s * .135, -.10, .15), ROSE, (.8, .28, 1.25), (-18, s * 34, 0)); boule(.036, (s * .068, -.262, .062), BLANC); boule(.018, (s * .066, -.294, .066), LEDR)
    tour([(0, 0), (.21, 0), (.23, .012), (.21, .035), (.17, .04), (0, .04)], VERNI, (0, .0, 0), (90, 0, 0)); tube([(.02, -.10, .15), (.03, -.10, .27)], .012, NOIR); [tube([(.03, -.10, .27), (.03 + s * .16, -.09, .50)], .0035, CHROME) or boule(.010, (.03 + s * .16, -.09, .50), CHROME) for s in (-1, 1)]
met(groupe('trophée', tete), (1.02, Y - .02, 1.95), e=1.05)
# ---------------------------------------------------------------- la cuve à hublot, ses manomètres et ses tuyaux
Vx, Vy = 2.42, 3.05
def mano(p, rot, r=.055, a=40):
    def f_(): tour([(0, 0), (r * 1.12, 0), (r * 1.12, .028), (r * .98, .032), (r * .96, .020), (0, .020)], LAITON, (0, 0, 0)); cyl(r * .96, .002, (0, 0, .021), BLANC, b=.0005); q = math.radians(a); boite(r * .09, r * .8, .002, (-r * .3 * math.sin(q), r * .3 * math.cos(q), .026), ROUGE, (0, 0, a), 0); [boite(r * .05, r * .16, .001, (-r * .8 * math.sin(k), r * .8 * math.cos(k), .0235), NOIR, (0, 0, math.degrees(k)), 0) for k in (-2, -1.33, -.67, 0, .67, 1.33, 2)]
    o = met(groupe('manomètre', f_), p); o.rotation_euler = [math.radians(v) for v in rot]
tour([(0, .34), (.20, .30), (.42, .42), (.56, .55), (.58, .62), (.58, 1.92), (.55, 2.02), (.40, 2.18), (.20, 2.26), (.18, 2.42), (0, 2.42)], INOX, (Vx, Vy, 0), n=96); [tube([(Vx + .43 * math.cos(a), Vy + .43 * math.sin(a), .55), (Vx + .50 * math.cos(a), Vy + .50 * math.sin(a), .02)], .032, INOX) or cyl(.055, .02, (Vx + .50 * math.cos(a), Vy + .50 * math.sin(a), 0), NOIR) for a in (.8, 2.36, 3.93, 5.5)]
[tour([(.583, 0), (.597, .006), (.597, .034), (.583, .040)], LAITON, (Vx, Vy, z), n=96) for z in (.68, 1.82)]
La = math.radians(-112); dr = Vector((math.cos(La), math.sin(La), 0)); la = math.degrees(La) + 90; c = Vector((Vx, Vy, 1.27)) + dr * .600
tour([(.20, -.05), (.245, -.05), (.255, .02), (.25, .055), (.205, .062), (.20, .04)], LAITON, c, (90, 0, la)); tour([(0, .018), (.205, .012)], BIERE, c, (90, 0, la)); tour([(.203, .040), (.16, .060), (.08, .072), (0, .075)], VERRE, c, (90, 0, la))
for i in range(10): a = i * .6283; q = Vector((math.cos(a) * -dr.y, math.cos(a) * dr.x, math.sin(a))) * .228; boule(.013, c + q + dr * .058, INOX)
for i in range(26): a, r = u(0, 6.28), u(0, .17); q = Vector((math.cos(a) * -dr.y, math.cos(a) * dr.x, math.sin(a))) * r; boule(u(.004, .011), c + q + dr * .026, mat('bulle', '#fff0c0', lueur=6))
for i, k in enumerate((-.30, .0, .30)): a = La + k * .95; mano(Vector((Vx, Vy, 1.68)) + Vector((math.cos(a), math.sin(a), 0)) * .578, (90, 0, math.degrees(a) + 90), .058, (-50, 20, 95)[i])
boite(.30, .10, .34, Vector((Vx, Vy, .80)) + dr * .60, BEIGE, (0, 0, la), .02); [boule(.017, Vector((Vx, Vy, .90 - .07 * (i // 4))) + dr * .652 + Vector((-dr.y, dr.x, 0)) * (-.09 + .06 * (i % 4)), (LEDR, LEDV, CYAN, BIERE)[(i * 3 + i // 4) % 4]) for i in range(8)]; tube([Vector((Vx, Vy, .72)) + dr * .65 + Vector((-dr.y, dr.x, 0)) * -.08, Vector((Vx, Vy, .72)) + dr * .74 + Vector((-dr.y, dr.x, 0)) * -.04], .009, ROUGE); boule(.022, Vector((Vx, Vy, .72)) + dr * .745 + Vector((-dr.y, dr.x, 0)) * -.04, ROUGE)
Zt = 2.44; TB = [(1.75, -.15), (1.95, -2.15), (-.55, -.55)]      # les tables, chacune avec son robinet qui descend du plafond
def raccord(p, ax, r=.030, m=LAITON): cyl(r * 1.35, .05, p, m, {'x': (0, 90, 0), 'y': (-90, 0, 0), 'z': (0, 0, 0)}[ax], 24)
tube([(Vx, Vy, 2.40), (Vx, Vy, 2.52), (Vx - .85, Vy, 2.52), (Vx - .85, 1.75, 2.52), (Vx - .85, 1.75, Zt), (-1.62, 1.75, Zt), (-1.62, 2.1, Zt), (-1.62, 2.1, 1.60)], .034, CUIVRE, .11, res=8); tube([(Vx - .5, Vy + .3, 1.95), (1.30, Vy + .3, 1.95), (1.30, Vy + .3, Zt), (1.30, -2.15, Zt), (1.95, -2.15, Zt), (1.95, -2.15, 1.98)], .030, CUIVRE, .10, res=8); tube([(1.30, -.15, Zt), (1.75, -.15, Zt), (1.75, -.15, 1.98)], .026, CUIVRE, .09, res=8); tube([(1.30, -.55, Zt), (-.55, -.55, Zt), (-.55, -.55, 1.98)], .026, CUIVRE, .09, res=8)
for p, ax in (((1.30, 2.2, Zt), 'y'), ((1.30, .9, Zt), 'y'), ((1.30, -1.3, Zt), 'y'), ((.4, -.55, Zt), 'x'), ((.2, 1.75, Zt), 'x'), ((-.9, 1.75, Zt), 'x'), ((1.30, -.17, Zt), 'y'), ((1.30, -.57, Zt), 'y'), ((-1.62, 2.1, 1.66), 'z')): raccord(p, ax)
for i, (x, y) in enumerate(TB):
    raccord((x, y, 2.02), 'z', .028); boite(.075, .075, .10, (x, y, 1.95), LAITON, bi=.02); tube([(x, y - .03, 1.94), (x, y - .11, 1.94), (x, y - .11, 1.84)], .013, LAITON, .03); tube([(x + .03, y, 1.97), (x + .12, y, 2.02)], .008, LAITON); boule(.020, (x + .13, y, 2.025), ROUGE); mano((x - .036, y, 1.96), (90, 0, -60), .035, 30 * i)
# ---------------------------------------------------------------- le pneumatique à saucisses : un tube de verre qui fait le tour de la salle
SAU = mat('saucisse', '#b8452a', .3, vernis=.5, varie=.25, ech=30); R_ = [(-3.18, 3.55, .95), (-3.18, 3.55, 2.22), (-3.18, .75, 2.22), (.62, .75, 2.22), (.62, -1.75, 2.22), (2.95, -1.75, 2.22), (2.95, 1.2, 2.22), (2.95, 1.2, 1.72)]
tube(R_, .070, VERREB, .24, res=8); W = [Vector(p) for p in R_]
for a, b in zip(W, W[1:]):
    d = (b - a); l = d.length; d.normalize(); rot = d.to_track_quat('X', 'Z').to_euler(); q = d.to_track_quat('Z', 'Y').to_euler()
    for k in range(1, max(2, int(l / .9)) + 1): p = a + d * min(l - .27, .27 + (k - 1) * .9); o = tour([(.072, -.014), (.084, -.010), (.084, .010), (.072, .014)], LAITON, p, n=28); o.rotation_euler = q
    t = .45 + u(0, .3)
    while t < l - .4:
        o = tour([(0, -.095), (.018, -.092), (.029, -.070), (.031, 0), (.029, .070), (.018, .092), (0, .095)], SAU, a + d * t, n=24); o.rotation_euler = q; [boule(.007, a + d * (t + s * .100), SAU) for s in (-1, 1)]; t += u(.30, .62)
tour([(.072, .0), (.075, -.05), (.10, -.12), (.16, -.17), (.175, -.175)], LAITON, (2.95, 1.2, 1.72)); [tube([(x, y, 2.29), (x, y, H)], .005, NOIR) for x, y in ((-3.18, 2.2), (-1.4, .75), (.62, -.5), (1.8, -1.75), (2.95, -.4))]
P('saucisson', (2.95, 1.2, 1.44), rot=(0, 78, 20))
boite(.62, .50, .10, (2.95, 1.2, .97), INOX, bi=.02); boite(.50, .40, .90, (2.95, 1.2, .46), FORMICA, bi=.02); [P('saucisson', (2.95 + a, 1.2 + b, 1.05), lacet=l) for a, b, l in ((-.1, -.08, 15), (.08, .06, 80), (.0, .12, 150))]; boite(.56, .02, .16, (2.95, .985, .80), NOIR); tableau('led.png', .50, .111, (2.95, .985, .80), 0, None, 4)
# ---------------------------------------------------------------- le jambon sous cloche cryogénique
Jx, Jy = 2.92, 2.05
Jx, Jy = -3.02, .12
tour([(0, 0), (.36, 0), (.36, .06), (.33, .10), (.33, .52), (.36, .56), (.36, .62), (0, .62)], INOX, (Jx, Jy, 0), n=72); tour([(.31, .62), (.31, 1.72)], VERREB, (Jx, Jy, 0), n=72); tour([(0, 1.72), (.36, 1.72), (.36, 1.80), (.30, 1.90), (.12, 1.96), (.10, 2.06), (0, 2.06)], INOX, (Jx, Jy, 0), n=72)
for z in (.635, 1.705): tour([(.285, 0), (.305, 0), (.305, .012), (.285, .012), (.285, 0)], CYAN, (Jx, Jy, z), n=72)
P('jambon', (Jx, Jy, 1.02), lacet=60, ech=1.15); lampe((Jx, Jy, .75), 10, (.25, .85, 1), .15); lampe((Jx + .1, Jy, 1.6), 7, (.35, .9, 1), .15)
boite(.05, .34, .26, (Jx + .345, Jy, .33), BEIGE, bi=.012); [boule(.011, (Jx + .372, Jy - .12 + .048 * i, .41), (LEDV, LEDV, LEDR, LEDV, CYAN, LEDV)[i]) for i in range(6)]; tube([(Jx + .373, Jy - .13 + i * .02, .30 + (0, 0, .015, -.02, .06, -.045, .01, 0, 0, .02, -.01, .055, -.03, 0)[i]) for i in range(14)], .0025, LEDV, 0)
for i, c in enumerate((ROUGE, BLEU, FORMICA, VERT)): tube([(Jx + .1 + i * .035, Jy + .34, .25), (Jx + .1 + i * .035, Jy + .55 + i * .03, .05), (Jx - .1 + i * .03, Jy + 1.2, .035 + i * .01), (-3.42, 1.55 + i * .04, .05), (-3.42 + .02 * i, 1.55 + i * .04, .9)], .010, c, .10)
tube([(Jx, Jy, 2.05), (Jx, Jy, 2.36), (Jx - .30, Jy, 2.36), (Jx - .30, Jy, 2.62)], .03, CUIVRE)
# ---------------------------------------------------------------- la télé dans son coin
tv = (3.02, Y - .95 - 2.0, 2.0)
def f_(): boite(.62, .10, .52, (0, -.20, .28), NOIR, bi=.03); boite(.52, .42, .42, (0, .04, .28), NOIR, bi=.08); tableau('tele.png', .50, .375, (0, -.235, .30), 0, None, 3); [boule(.012, (.22 - i * .035, -.255, .065), CHROME) for i in range(3)]; boite(.70, .50, .025, (0, -.02, 0), VERNIH); tube([(-.05, 0, .50), (-.28, .02, .84)], .004, CHROME); tube([(.05, 0, .50), (.25, .02, .88)], .004, CHROME); P_ = tube([(0, .1, -.01), (0, .30, -.30)], .02, NOIR)
met(groupe('télé', f_), (3.06, -2.35, 1.80), -127)
# ---------------------------------------------------------------- le baby-foot : cochons roses contre cochons bleus
def joueur(c):
    def f_(): tour([(0, -.105), (.012, -.105), (.013, -.075), (.022, -.035), (.024, 0), (.018, .025), (0, .030)], c, (0, 0, 0), n=20); boule(.021, (0, 0, .044), ROSE); cyl(.010, .012, (0, -.018, .040), ROSE, (90, 0, 0), 14, .002); [boule(.008, (s * .015, 0, .064), ROSE, (.7, .4, 1.3)) for s in (-1, 1)]
    return groupe('joueur ' + c.name, f_)
def f_():
    L, l = 1.36, .74; J = joueur(mat('maillot rose', '#ff5d8f', .3, vernis=.4)), joueur(BLEU); boite(L, l, .02, (0, 0, .74), VERT, bi=0)
    for s in (-1, 1): boite(L + .06, .035, .30, (0, s * l / 2, .80), PIN, bi=.01); boite(.035, l, .30, (s * L / 2, 0, .80), PIN, bi=.01); boite(L + .10, .075, .022, (0, s * l / 2, .955), ROUGE, bi=.009); boite(.075, l + .10, .022, (s * L / 2, 0, .955), ROUGE, bi=.009); boite(.012, .22, .10, (s * (L / 2 - .018), 0, .80), NOIR, bi=0); [boite(.075, .075, .72, (s * (L / 2 - .05), q * (l / 2 - .03), .36), PIN, bi=.012) or cyl(.045, .02, (s * (L / 2 - .05), q * (l / 2 - .03), 0), NOIR) for q in (-1, 1)]
    boite(L * .8, .004, .002, (0, 0, .751), BLANC, bi=0) if False else [boite(.006, l - .04, .002, (x, 0, .751), BLANC, bi=0) for x in (-.33, 0, .33)]; tube([(.10 * math.cos(a / 24 * 6.2832), .10 * math.sin(a / 24 * 6.2832), .751) for a in range(24)], .003, BLANC, 0, True)
    for i, (n, e) in enumerate(((1, 0), (2, 0), (3, 1), (5, 0), (5, 1), (3, 0), (2, 1), (1, 1))):
        x = (i - 3.5) * .165; s = -1 if e == 0 else 1; d = u(-.045, .045); tube([(x, -l / 2 - .28, .875), (x, l / 2 + .28, .875)], .008, CHROME); cyl(.017, .12, (x, s * (l / 2 + .20) + (.0 if s > 0 else -.0), .875), NOIR, (-90 * s, 0, 0), 20)
        for k in range(n): o = met(J[e], (x, (k - (n - 1) / 2) * (.60 / n) + d, .875), 90 if e else -90); o.rotation_euler[0 if False else 1] = u(-.35, .35)
    [boite(.018, .012, .018, (.0 + (i - 4) * .03, l / 2 + .0, .985), FORMICA, bi=.003) for i in range(9)]; boule(.017, (.12, .06, .768), BLANC)
met(groupe('baby-foot', f_), (-2.02, -1.85), 74)
# ---------------------------------------------------------------- les tables de formica, les nappes vichy, les chaises de bistrot
def f_():
    tour([(0, .445), (.18, .445), (.205, .452), (.208, .464), (.195, .472), (.15, .466), (0, .462)], PIN, (0, 0, 0)); tube([(.165 * math.cos(a / 24 * 6.2832), .165 * math.sin(a / 24 * 6.2832), .25) for a in range(24)], .009, VERNI, 0, True)
    for s in (-1, 1): tube([(s * .135, -.13, .45), (s * .165, -.175, 0)], .0155, VERNI)
    tube([(-.175, .20, 0), (-.150, .155, .45), (-.175, .215, .74), (-.13, .245, .90), (0, .255, .935), (.13, .245, .90), (.175, .215, .74), (.150, .155, .45), (.175, .20, 0)], .0160, VERNI, .12); tube([(-.075, .160, .455), (-.095, .205, .70), (-.05, .230, .82), (.05, .230, .82), (.095, .205, .70), (.075, .160, .455)], .010, VERNI, .09)
CH = groupe('chaise de bistrot', f_)
def tabl(c, nappe):
    def f_():
        w = .92; boite(w, .76, .030, (0, 0, .735), c, bi=.012); boite(w + .006, .766, .018, (0, 0, .735), ZINC, bi=.004)
        for a in (-1, 1): tube([(a * .38, -.30, .72), (a * .40, -.32, .015), (a * .40, -.32, 0)], .014, CHROME); tube([(a * .38, .30, .72), (a * .40, .32, 0)], .014, CHROME); [cyl(.02, .022, (a * .40, b * .32, 0), NOIR) for b in (-1, 1)]; tube([(a * .392, -.31, .30), (a * .392, .31, .30)], .008, CHROME)
        if nappe:
            pan((-.50, -.42, .7535), (1.0, 0, 0), (0, .84, 0), VICHY, .40); V, Q, T = [], [], []; per = [(-.50, -.42), (.50, -.42), (.50, .42), (-.50, .42), (-.50, -.42)]; t0 = 0
            for (ax, ay), (bx, by) in zip(per, per[1:]):
                l = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / l, -(bx - ax) / l; b0 = len(V); m = 40
                for i in range(m + 1): t = i / m; x, y = ax + (bx - ax) * t, ay + (by - ay) * t; d = .018 + .014 * math.sin(t * 22 + t0) + .028 * abs(2 * t - 1) ** 6; V += [(x, y, .7535), (x + nx * d * .5, y + ny * d * .5, .66), (x + nx * d * 1.3, y + ny * d * 1.3, .54 - .03 * abs(2 * t - 1) ** 5)]; T += [((t0 + t * l) / .4, 0), ((t0 + t * l) / .4, .25), ((t0 + t * l) / .4, .56)]
                Q += [(b0 + 3 * i + k, b0 + 3 * i + 3 + k, b0 + 3 * i + 4 + k, b0 + 3 * i + 1 + k) for i in range(m) for k in (0, 1)]; t0 += l
            pose(maille('nappe', V, Q, T), VICHY, (0, 0, 0), lisse=True)
    return groupe('table ' + c.name, f_)
T1, T2 = tabl(FORMICA, True), tabl(FORMIB, False); Zd = .752
def couvert(x, y, n): [P(k, (x + a, y + b, Zd), lacet=l, ech=e) for k, a, b, l, e in n]
for (x, y), T, lac in zip(TB, (T1, T2, T1), (4, -8, 6)):
    met(T, (x, y), lac)
    for a, b, l in ((-.22, -.62, 180), (.24, -.66, 170), (-.24, .62, 0), (.22, .64, 12)): met(CH, (x + a + u(-.04, .04), y + b + u(-.03, .05), 0), l + u(-14, 14))
couvert(1.75, -.15, (('choucroute-royale', .0, .0, 20, .95), ('chope-douzi-pleine', -.30, -.18, 200, 1), ('chope-douzi-pleine', .32, .16, 30, 1), ('miche', -.30, .20, 40, .8))); couvert(1.95, -2.15, (('chope-douzi-pleine', -.22, -.10, 150, 1), ('chope-douzi-vide', .20, .14, 10, 1), ('cartes-et-mise', .02, .0, 30, 1), ('saucisson', .28, -.18, 60, .9))); couvert(-.55, -.55, (('fromage', -.05, .02, 10, .85), ('chope-douzi-pleine', .30, .10, 60, 1), ('chope-douzi-pleine', -.32, .16, 210, 1), ('bouteille-ambree', .16, -.20, 0, 1)))
# ---------------------------------------------------------------- le fût-serveur : un robot sur roulettes, un œil plus grand que l'autre
def f_():
    [cyl(.055, .035, (.17 * math.cos(a) - 0, .17 * math.sin(a) - .017, .055), NOIR, (90, 0, 0)) for a in (.5, 2.6, 4.7)]; tour([(0, .10), (.17, .10), (.20, .13), (.215, .20), (.215, .30), (.225, .31), (.225, .33), (.215, .34), (.215, .54), (.225, .55), (.225, .57), (.215, .58), (.215, .68), (.20, .75), (.17, .78), (.17, .82), (.15, .84), (0, .84)], INOX, (0, 0, 0), n=72); cyl(.05, .10, (0, 0, .84), NOIR)
    boite(.36, .26, .27, (0, 0, 1.06), BEIGE, bi=.05); boite(.30, .012, .21, (0, -.129, 1.065), NOIR, bi=.004)
    for s, r in ((-1, .060), (1, .043)): cyl(r, .022, (s * .070, -.130, 1.085), mat('œil', '#f4f0e2', lueur=1.6), (90, 0, 0)); cyl(r * .42, .006, (s * .070 + .012, -.150, 1.078), NOIR, (90, 0, 0), b=.001)
    tube([(-.055, -.139, .992), (-.02, -.139, .980), (.03, -.139, .982), (.07, -.139, 1.002)], .006, LEDR, .02); tour([(.078, 0), (.085, .012), (.080, .05), (.074, .055)], ROSE, (0, -.10, 1.015), (90, 0, 0)) if False else None
    tour([(0, 0), (.105, 0), (.110, .10), (.150, .14), (.165, .20), (.13, .25), (0, .26)], BLANC, (.02, 0, 1.185), (0, 9, 0)); tour([(.107, .0), (.113, .003), (.114, .035), (.110, .04)], ROUGE, (.02, 0, 1.19), (0, 9, 0))      # la toque
    boite(.075, .010, .035, (-.045, -.2235, .70), ROUGE, (0, 25, 0), .008); boite(.075, .010, .035, (.045, -.2235, .70), ROUGE, (0, -25, 0), .008); boule(.016, (0, -.23, .70), ROUGE)      # nœud papillon
    tube([(-.20, 0, .66), (-.36, -.05, .60), (-.42, -.22, .80), (-.42, -.27, .90)], .022, NOIR, .10); tour([(0, 0), (.20, 0), (.215, .015), (.212, .018), (.198, .006), (0, .006)], INOX, (-.42, -.29, .915)); tube([(.20, 0, .66), (.34, -.04, .52), (.36, -.20, .42)], .022, NOIR, .10); boite(.02, .16, .26, (.37, -.23, .33), VICHY_, (8, 0, 10), .004); cyl(.055, .02, (0, -.232, .44), BIERE, (90, 0, 0)); tour([(.055, 0), (.068, 0), (.068, .022), (.055, .026)], LAITON, (0, -.212, .44), (90, 0, 0))
VICHY_ = mat('torchon', '#d8d2c4', .9); Ro = (.50, -1.35, 0); RL = 14; met(groupe('fût-serveur', f_), Ro, RL); c_, s_ = math.cos(math.radians(RL)), math.sin(math.radians(RL))
for a, b in ((-.50, -.24), (-.34, -.36), (-.36, -.20)): P('chope-douzi-pleine', (Ro[0] + a * c_ - b * s_, Ro[1] + a * s_ + b * c_, .922), lacet=u(0, 360), ech=.92)
# ---------------------------------------------------------------- les petites choses des bistrots de village
tableau('loto.png', .40, .56, (1.72, Y - .005, 1.72), 0); tableau('calendrier.png', .27, .38, (-3.495, 1.45, 1.62), 90); tableau('bal.png', .42, .59, (3.495, 1.35, 1.62), 90) ; P('cadre-brassefort', (3.49, -3.2, 1.62), lacet=-90, ech=1.2); tableau('loto.png', .40, .56, (-1.0, -Y + .005, 1.72), 180); tableau('bal.png', .42, .59, (-.45, -Y + .005, 1.70), 180)
def f_():      # le radiateur en fonte
    [boite(.055, .13, .58, ((i - 5.5) * .066, 0, .40), BLANC, bi=.024) for i in range(12)]; [tube([(-.38, 0, z), (.38, 0, z)], .022, BLANC) for z in (.18, .62)]; tube([(.38, 0, .18), (.46, 0, .18), (.46, 0, 0)], .013, CUIVRE, .04)
RA = groupe('radiateur', f_); met(RA, (3.38, -.35), 90); met(RA, (-3.38, -1.55 + .1), -90)
def f_():      # le caoutchouc dans son pot
    tour([(0, 0), (.13, 0), (.17, .26), (.185, .27), (.185, .31), (.16, .31), (.155, .27), (0, .27)], mat('terre cuite', '#b8603a', .8, varie=.2), (0, 0, 0)); tube([(0, 0, .25), (.02, .01, .7), (-.02, .0, 1.25)], .011, BRUN)
    for i in range(15):
        a = i * 2.4; z = .42 + i * .058; V = []; Q = []; L = .25 - i * .004
        for k in range(9): t = k / 8; w = .062 * math.sin(math.pi * min(1, t * .96 + .04)) ** .7; e = -.10 * t * t * (1 - i / 22) + .05 * t; V += [(t * L, -w, e + .012), (t * L, 0, e), (t * L, w, e + .012)]
        Q = [(3 * k + j, 3 * k + 3 + j, 3 * k + 4 + j, 3 * k + 1 + j) for k in range(8) for j in (0, 1)]; pose(maille('feuille', V, Q), FEUILLE, (.012 * math.cos(a), .012 * math.sin(a), z), (0, -28, math.degrees(a)), True)
met(groupe('plante', f_), (3.05, -3.45), 20, 1.15); met(bpy.data.collections['plante'], (-3.1, -3.35), 200, 1.0)
for x, y in ((-.95, .35), (2.35, -1.0)):      # tortillons attrape-mouches
    V, Q = [], []; n = 60
    for i in range(n): a = i * .42; z = 2.60 - i * .0105; V += [(x + .022 * math.cos(a), y + .022 * math.sin(a), z), (x - .022 * math.cos(a), y - .022 * math.sin(a), z)]
    pose(maille('tortillon', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]), mat('papier collant', '#d9a02a', .25, vernis=.6), (0, 0, 0), lisse=True); cyl(.016, .05, (x, y, 1.93), ROUGE); [boule(.006, (x + u(-.02, .02), y + u(-.02, .02), u(2.05, 2.5)), NOIR) for _ in range(9)]
def f_(): cyl(.17, .025, (0, 0, 0), FONTE); tube([(0, 0, 0), (0, 0, 1.78)], .018, VERNI); [tube([(0, 0, 1.55), (.13 * math.cos(a), .13 * math.sin(a), 1.56), (.17 * math.cos(a), .17 * math.sin(a), 1.68)], .011, VERNI) for a in (0, 1.57, 3.14, 4.71)]; tour([(0, .06), (.09, .055), (.14, .02), (.15, 0), (.13, .0), (.0, .02)], mat('béret', '#1d2433', .95, varie=.15), (.17, 0, 1.68), (0, 14, 0)); boite(.10, .34, .72, (0, -.20, 1.18), mat('bleu de travail', '#2f56a0', .9, varie=.2, bosse=.004), (6, 0, 0), .045)
met(groupe('portemanteau', f_), (-3.12, -2.95), 30)
# l'entrée : porte ouverte et rideau à lanières
De = 1.55; boite(1.02, .06, 2.12, (De, -Y + .02, 1.06), image('campagne2', 'campagne.png', 1, 0, 1.4) if False else mat('dehors', '#cfe2ea', lueur=1.6), bi=0); [boite(.09, .12, 2.2, (De + s * .54, -Y + .06, 1.10), BRUN, bi=.012) for s in (-1, 1)]; boite(1.17, .12, .10, (De, -Y + .06, 2.16), BRUN, bi=.012); tube([(De - .5, -Y + .10, 2.09), (De + .5, -Y + .10, 2.09)], .010, LAITON); K = [mat('lanière ' + str(i), c, .35, vernis=.3, varie=.05) for i, c in enumerate(('#d8343a', '#f2c33c', '#2f9e8f', '#f1ead8', '#3a66b5'))]
for i in range(24): o = boite(.034, .004, 2.02, (De - .485 + i * .0422, -Y + .10 + (i % 2) * .008, 1.07), K[i % 5], (u(-1.6, 1.6), 0, u(-25, 25)), 0)
boite(.70, .42, .015, (De, -Y + .42, .008), mat('paillasson', '#7a5a34', 1, varie=.5, ech=60), bi=.004)
# ---------------------------------------------------------------- la lumière : néons, suspensions orange, fenêtres
for x, y, l in ((-1.2, 1.5, 1.5), (1.6, -.3 + .15, 0), (-1.75, -2.1, 1.5), (1.8, -3.05 + .0, 1.5)):
    if not l: continue
    boite(l, .10, .05, (x, y, H - .20 + .10), BLANC, bi=.01); [cyl(.013, l - .08, (x - l / 2 + .04, y + s * .028, H - .145), NEON, (0, 90, 0), 16) for s in (-1, 1)]; lampe((x, y, H - .20), 36, (1, .90, .74), l, (x, y, 0), .16)
def f_(): tube([(0, 0, .0), (0, 0, .75)], .004, NOIR); tour([(.03, .0), (.05, -.01), (.10, -.05), (.165, -.12), (.18, -.17), (.172, -.172), (.155, -.12), (.09, -.055), (0, -.02)], OPALE, (0, 0, 0)); boule(.045, (0, 0, -.10), mat('ampoule', '#ffd9a0', lueur=14)); cyl(.028, .05, (0, 0, -.01), LAITON)
SU = groupe('suspension', f_)
for x, y, z in ((-2.45, 1.95, 1.98), (-.15, 1.95, 1.98)): met(SU, (x, y, z)); lampe((x, y, z - .16), 13, (1, .66, .34), .06)
for x, y in TB: lampe((x + .28, y + .2, 2.3), 9, (1, .72, .42), .08)
tube([(-3.0 + .55, Y - .32, .975), (-.3, Y - .32, .975)], .008, ROSEN); lampe((-1.35, Y - .45, 1.2), 7, (1, .25, .45), .3); lampe(Vector((Vx, Vy, 1.27)) + dr * .8, 9, (1, .55, .12), .18); boite(1.9, .03, .02, (Cx - .3, Cy - .27, Cz - .085), NOIR, bi=.004); lampe((0, -3.0, 2.4), 24, (1, .92, .82), 2.5, (0, .6, .9))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .8, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .12
for o in S.objects:
    if o.type in ('MESH', 'CURVE') and o.data.materials and o.data.materials[0] and (o.data.materials[0].name.startswith('verre') or o.data.materials[0].name in ('opaline orange', 'ampoule', 'néon')): o.visible_shadow = False
PLANS = {'salle': ((1.25, -3.80, 1.66), (-.55, 1.2, 1.0), 19), 'comptoir': ((.35, -.35, 1.50), (-1.6, 2.7, 1.18), 25), 'cuve': ((-.2, .2, 1.45), (2.6, 2.6, 1.30), 26), 'robot': ((-.35, -2.95, 1.25), (.75, -.9, .88), 28), 'babyfoot': ((-.35, -.75 - 2.6, 1.55), (-2.6, -.6, .85), 24), 'entree': ((-.6, 1.25, 1.60), (.9, -3.6, 1.0), 21)}
for n, (p, v, f) in PLANS.items(): c = bpy.data.cameras.new('vue-' + n); c.lens = f; c.clip_start = .03; o = bpy.data.objects.new('vue-' + n, c); S.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.camera = S.camera or o
if __name__ == '__main__': bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print(len(S.objects), 'objets')
