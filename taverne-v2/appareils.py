"""Les appareils modernes de la taverne (télé, écran, afficheur), modelés en code. Matières calculées par Blender, motifs de bistrot/img/."""
import os, math, random
import bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); IM = os.environ.get('MOTIFS', ICI + '/bistrot/img') + '/'
S = bpy.context.scene; COL = [S.collection]; u = random.Random(5).uniform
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
# ---------------------------------------------------------------- les appareils
def ecran(f, p, lac, e=1, coul=BEIGE, lu=2.2):
    def f_():
        boite(.42, .10, .36, (0, -.16, .20), coul, bi=.03); boite(.34, .30, .29, (0, .02, .20), coul, bi=.05); boite(.33, .012, .265, (0, -.207, .215), NOIR, bi=.004); tableau(f, .295, .225, (0, -.195, .215), 0, None, lu); cyl(.012, .012, (.17, -.208, .05), LEDV, (90, 0, 0), 16, .002); [boite(.03, .008, .010, (-.15 + i * .045, -.212, .05), NOIR, bi=.002) for i in range(4)]
    met(groupe('écran ' + f, f_), p, lac, e)
def tele_(): boite(.62, .10, .52, (0, -.20, .28), NOIR, bi=.03); boite(.52, .42, .42, (0, .04, .28), NOIR, bi=.08); tableau('tele.png', .50, .375, (0, -.235, .30), 0, None, 3); [boule(.012, (.22 - i * .035, -.255, .065), CHROME) for i in range(3)]; boite(.70, .50, .025, (0, -.02, 0), VERNIH); tube([(-.05, 0, .50), (-.28, .02, .84)], .004, CHROME); tube([(.05, 0, .50), (.25, .02, .88)], .004, CHROME); P_ = tube([(0, .1, -.01), (0, .30, -.30)], .02, NOIR)
def tele(p, lac, e=1): met(groupe('télé', tele_), p, lac, e)
def afficheur(p, w=1.0, lac=0):
    def f_(): boite(w + .06, .07, w * .222 + .05, (0, 0, 0), NOIR, bi=.015); tableau('led.png', w, w * .222, (0, -.026, 0), 0, None, 4)
    met(groupe('afficheur', f_), p, lac)
