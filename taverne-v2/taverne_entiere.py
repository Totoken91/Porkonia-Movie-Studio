"""La vieille taverne entière, montée avec les seules pièces de la bibliothèque : 8 m sur 10, 2,60 m sous plafond.
BIB=<bibliothèque> python taverne_entiere.py scene.blend            la salle, le bazar et les lumières ; caméras dans PLANS
DISCOURS=1 : le milieu de la salle reste libre (x de -3,4 à 3,3, y de -2,7 à 1,4) pour les scènes avec les citoyens.
Comptoir, cheminée et poteau sont aux mêmes places que dans outils/taverne.py : une scène réglée sur l'ancienne salle se rejoue ici."""
import os, sys, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.environ['BIB']); import charger as B
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; P = B.poser; g = random.Random(7); LIBRE = bool(os.environ.get('DISCOURS')); u = g.uniform
LUM = []        # (place, watts, couleur, taille)
OR, CIRE = (1, .60, .30), (1, .64, .33)
def tourne(p, lac):
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); return lambda x, y, z=0: (p[0] + x * c - y * s, p[1] + x * s + y * c, (p[2] if len(p) > 2 else 0) + z)
def module(n, p, lacet=0, sx=1, sy=1):
    """Un module qui se raccorde ; retourné un sur deux, les mêmes taches ne reviennent pas tous les 2 m."""
    r = P(n, p, lacet=lacet); r.scale = (sx, sy, 1); return r
# ---------------------------------------------------------------- les murs, le sol, le plafond
for x, n in ((-3, 'mur-moellons'), (-1, 'mur-colombage'), (1, 'mur-moellons'), (3, 'mur-moellons')): module(n, (x, 4), 0, -1 if x in (-3, 3) else 1)
for y, n in ((3, 'mur-moellons'), (1, 'mur-colombage'), (-1, 'mur-moellons'), (-3, 'mur-alcove'), (-5, 'mur-moellons')): module(n, (-4, y), 90, -1 if y in (-1, 1) else 1)
for y, n in ((3, 'mur-moellons'), (1, 'mur-colombage'), (-1, 'mur-moellons'), (-3, 'mur-moellons'), (-5, 'mur-colombage')): module(n, (4, y), -90, -1 if y == 3 else 1)
for x, n in ((-3, 'mur-moellons'), (-1, 'mur-colombage'), (1, 'mur-moellons'), (3, 'mur-moellons')): module(n, (x, -6), 180, -1 if x in (-1, 3) else 1)
for x in (-3, -1, 1, 3):
    for y in (3, 1, -1, -3, -5): module('dalles-biere' if (x, y) in ((-1, 1), (1, -5)) else 'dalles-taverne', (x, y), 0, 1 if abs(x) == 1 else -1, -1 if y in (-1, -3) else 1); module('plafond-solives', (x, y, 2.62), 0, 1 if x in (-3, 1) else -1)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -1, -.25)); o = bpy.context.object; o.scale = (9.4, 11.4, 1); m = bpy.data.materials.new('terre'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.01, .008, .006, 1); o.data.materials.append(m)      # pas de jour au pied des murs
for y in (3.0, 1.0, -1.0, -3.0, -5.0):
    for k in (-1, 1): P('poutre', (2 * k, y, 2.44)); P('aisselier', (3.94 * k, y, 2.23), lacet=90 - 90 * -k)
for y in (1.0, -5.0):
    P('poteau-mille-chopes' if y > 0 else 'poteau', (0, y, -.16), lacet=6)
    for k in (0, 180): P('aisselier', (-.12 if k else .12, y, 2.23), lacet=k)
# ---------------------------------------------------------------- le comptoir et son mur
Zc = .80
for x in (-2.55, -.13): P('comptoir-de-douves', (x, 2.2))
P('vaisselier', (-2.75, 3.98), lacet=0); P('tonneau-en-perce', (-1.35, 3.45, .0), lacet=-4); P('tonneau-en-perce', (-.62, 3.45, .0), lacet=5); P('etagere', (-1.0, 3.93, 1.42), ech=1.2); P('horloge-coucou', (.04, 3.93, 1.45), ech=.95)
v = tourne((-2.75, 3.98), 0); k = 0
for z, noms in ((.785, ('chope-gres-brune', 'chope-gres')), (1.147, ('chope-gres', 'chope-gres', 'chope-gres-brune')), (1.517, ('chope-gres-brune', 'chope-gres')), (1.867, ('assiette', 'bouteille-ambree', 'bouteille-eau-de-vie'))):
    x = -.76
    while x < .78:
        n = noms[k % len(noms)]; k += 1; a = .5 if z == 1.147 else 0
        if u(0, 1) < .10: x += .16; continue
        if n == 'assiette': P('assiette-etain', v(x, -.075, z + .10), rot=(76, 0, 0), ech=.62); x += .16
        elif n.startswith('bout'): P(n, v(x, -.15 + u(-.02, .02), z - .012), lacet=u(0, 360), ech=.80); x += .105
        elif z == .785 and u(0, 1) < .3: x += .1; continue
        else: P(n, v(x, -.14 + u(-.02, .02), z - .010 - .008 * (1 - (x / .9) ** 2)), lacet=u(-150, -30), ech=u(.80, .90)); x += .19
for i, x in enumerate((-1.50, -1.38, -1.27, -1.10, -.98, -.84, -.70, -.55)): P(('bouteille-ambree', 'bouteille-eau-de-vie')[(i // 3) % 2], (x, 3.82, 1.42 + 1.2 * .354), ech=1.05, lacet=u(0, 360))
for x in (-1.45, -1.22, -.98, -.76, -.54): P(g.choice(('chope-gres', 'chope-gres-brune')), (x, 3.82, 1.42 + 1.2 * .014), ech=.85, lacet=u(-140, -40))
P('tireuse', (-1.35, 2.24, Zc), ech=1.15); P('chope-gres-pleine', (-.98, 2.02, Zc), lacet=20); P('chope-gres-pleine', (-.76, 2.10, Zc), lacet=-40); P('chope-gres-brune', (-1.86, 2.05, Zc), lacet=200); P('chope-gres', (-2.72, 2.14, Zc), lacet=140); P('bol-de-soupe', (-2.40, 2.02, Zc), lacet=30)
P('planche-charcuterie', (.42, 2.12, Zc), ech=1.05, lacet=-8); P('miche', (.88, 2.26, Zc), lacet=20, ech=.9); P('assiette-etain', (.02, 2.05, Zc)); P('fromage', (-.32, 2.28, Zc), ech=.75, lacet=30); P('bouteille-eau-de-vie', (-2.12, 2.36, Zc), lacet=40); P('bouteille-ambree', (-2.01, 2.30, Zc))
for x, y in ((-3.38, 2.16), (.78, 2.05)): P('bougies-fondues', (x, y, Zc), lacet=u(0, 90)); LUM.append(((x, y - .02, Zc + .24), 7, CIRE, .012))
for x, y in ((-3.05, 1.42), (-1.95, 1.50), (-.62, 1.52), (.62, 1.46)): P('tabouret-rondin', (x, y), lacet=u(0, 360))
P('ardoise', (.62, 3.90, 1.12), ech=1.15); P('tonneau', (-3.62, 3.0), lacet=20); P('seau-de-zinc', (1.02, 2.62), lacet=30)
for x, n in ((-2.9, 'tresse-ail'), (-2.6, 'tresse-oignons'), (-1.75, 'tresse-ail'), (.45, 'tresse-oignons')): P(n, (x, 2.88, 2.23), lacet=u(-20, 20))
# ---------------------------------------------------------------- la cheminée
P('cheminee', (2.35, 3.90)); P('tas-de-bois', (3.62, 3.52)); P('tisonnier-et-pelle', (1.17, 3.92)); P('chaudron-cremaillere', (2.02, 3.36, 1.24), ech=.72)
for x, n, l in ((1.60, 'chope-gres', 200), (1.76, 'chope-gres-brune', 300), (3.08, 'chope-gres-brune', 330)): P(n, (x, 3.25, 1.257), lacet=l)
P('bougies-fondues', (2.02, 3.22, 1.257)); LUM.append(((2.02, 3.20, 1.50), 6, CIRE, .012)); P('cadre-brassefort', (2.42, 3.235, 1.41), rot=(-8, 0, 0)); P('assiette-etain', (2.80, 3.27, 1.375), rot=(80, 0, 0)); P('bouteille-ambree', (2.95, 3.24, 1.257))
for x, e in ((1.50, 1), (3.22, .85)): P('poele-cuivre', (x, 3.085, 1.13), ech=e * .8)
LUM += [((2.40, 3.30, .55), 80, (1, .50, .20), .14), ((2.40, 3.08, .25), 10, (1, .32, .08), .15)]
# ---------------------------------------------------------------- les tables
def table(x, y, lac, dessus, bancs=(-.62, .62), z=0):
    l = tourne((x, y, z), lac); P('table-taverne', (x, y, z), lacet=lac)
    for b in bancs: P('banc', l(u(-.08, .08), b + math.copysign(.03, b)), lacet=lac + u(-5, 5))
    for n, a, b, e, r in dessus:
        P(n, l(a, b, .626), ech=e, lacet=r)
        if n in ('bougies-fondues', 'bougie'): LUM.append((l(a, b, .626 + .235), 6, CIRE, .012))
table(2.75, 1.95, 14, (('choucroute-royale', .02, .04, 1.0, 14), ('chope-gres-pleine', -.50, .15, 1, 200), ('chope-gres-brune', .52, -.12, 1, 20), ('miche', -.38, -.16, .9, 30), ('bougie', .36, .20, 1, 0)))
table(-2.35, -4.75, 8, (('cartes-et-mise', .10, -.05, 1, 20), ('chope-gres-pleine', -.42, .16, 1, 160), ('chope-gres-brune', .50, .18, 1, 300), ('chope-gres', -.48, -.18, 1, 60), ('bougies-fondues', -.10, .16, 1, 0), ('bouteille-eau-de-vie', .30, .20, 1, 0)))
table(1.35, -4.55, -12, (('planche-charcuterie', -.05, .02, 1.05, 10), ('chope-gres-pleine', .45, .14, 1, 170), ('chope-gres-pleine', -.52, -.10, 1, 20), ('miche', .36, -.15, .9, 0), ('bougies-fondues', .12, .22, 1, 40)))
if not LIBRE: table(-.55, -1.35, 9, (('fromage', .38, -.02, .9, 20), ('chope-gres-pleine', -.45, .16, 1, 200), ('chope-gres-brune', -.20, -.18, 1, 330), ('bol-de-soupe', .05, .14, 1, 40), ('bougies-fondues', -.02, -.02, 1, 0), ('chope-gres', .56, .20, 1, 120))); P('tabouret-rondin', (1.05, -.72, .16), rot=(88, 14, 40)); P('chope-gres', (.86, -1.72, .085), rot=(90, 0, 70)); P('tabouret-rondin', (-2.6, -.35), lacet=30)
# ---------------------------------------------------------------- l'alcôve du Fût Perpétuel, l'estrade du Cochon Pensif
P('fut-perpetuel', (-4.42, -3.0), lacet=90, ech=.92); LUM.append(((-3.90, -2.75, 1.50), 7, (1, .62, .32), .05)); P('balai-de-brindilles', (-3.78, -1.95, .02), rot=(-9, 0, 95)); P('seau-de-zinc', (-3.62, -3.38), lacet=70)
E_ = .185; P('estrade', (3.38, -2.85), lacet=90); P('fenetre', (3.90, -2.75, .95), lacet=-90); P('rideau-dentelle', (3.86, -2.75, 1.62), lacet=-90); P('petite-table', (3.42, -2.75, E_), lacet=-4); P('chaise-paillee', (3.18, -3.32, E_), lacet=155); q = tourne((3.42, -2.75, E_ + .60), 0)
P('bol-de-soupe', q(-.04, -.08), lacet=30); P('chope-gres-pleine', q(.12, .12), lacet=160); P('bougie', q(-.14, .15)); LUM.append((q(-.14, .15, .22), 5, CIRE, .012))
P('fenetre', (-3.90, .6, 1.0), lacet=90); P('rideau-dentelle', (-3.86, .6, 1.67), lacet=90); P('cadre-carte', (3.89, -.75, 1.45), lacet=-90, ech=1.3); P('cadre-brassefort', (-3.89, -1.35, 1.55), lacet=90, ech=1.2)
# ---------------------------------------------------------------- l'entrée
P('porte-taverne', (2.6, -5.91), lacet=180); P('affiche-mille-chopes', (.95, -5.90, 1.30), rot=(0, 2, 180)); P('tonneau', (3.60, -5.45), lacet=50); P('lanterne', (3.60, -5.45, .745), ech=1.05); LUM.append(((3.60, -5.45, .93), 12, OR, .03)); P('tonneau', (-3.55, -5.55), lacet=10); P('tonneau', (-2.90, -5.60), lacet=80); P('chope-gres', (-3.50, -5.50, .745), lacet=30); P('bougie', (-2.92, -5.58, .745)); LUM.append(((-2.92, -5.58, .97), 5, CIRE, .012))
# ---------------------------------------------------------------- ce qui pend
for x, y in ((0, -4.15),): 
    P('lustre-roue', (x, y, 2.50), lacet=12)
    LUM += [((x + .40 * math.cos(a), y + .40 * math.sin(a), 2.06), 7, CIRE, .05) for a in (.4, 1.97, 3.54, 5.1)]
for x, y in ((-1.9, -.95), (1.9, -1.02), (3.2, .95), (-3.1, 1.02)): P('lanterne', (x, y, 1.80), ech=1.1, lacet=u(0, 90)); LUM.append(((x, y, 1.985), 16, OR, .03))
P('jambon', (1.10, .98, 1.55), ech=.95); P('jambon', (1.42, .98, 1.52), lacet=70); P('chapelet-saucisses', (-1.0, .88, 1.88)); P('chapelet-saucisses', (2.28, .88, 1.88), ech=.80)
for x, y in ((-2.6, .86), (-1.9, 2.86), (-.6, 2.86), (1.3, 2.86), (.7, -1.14), (1.95, -1.14), (-1.2, -1.14), (-2.45, -1.14), (2.2, -3.14), (-2.2, -3.14)): P('guirlande-houblon', (x, y, 2.33), lacet=u(-2, 2))
for x, y, z, l in ((3.88, 3.88, 2.42, -90), (-3.88, 3.88, 2.42, 0), (-3.88, -5.88, 2.42, 90), (3.88, -5.88, 2.42, 180), (-.13, .90, 2.24, 0), (3.88, -1.12, 2.24, -90)): P('toile-araignee', (x, y, z), lacet=l)
# ---------------------------------------------------------------- la lumière
def lampe(p, w, c, t=.05, vers=None):
    l = bpy.data.lights.new('l', 'AREA' if vers else 'POINT'); l.energy = w; l.color = c
    if vers: l.size = t
    else: l.shadow_soft_size = t
    o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = p
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False
for o in S.objects:
    if o.type == 'MESH' and any(x in o.name for x in ('verre', 'flamme', 'feu')): o.visible_shadow = False
for p, w, c, t in LUM: lampe(p, w, c, t)
lampe((3.62, -2.75, 1.65), 16, (.36, .52, 1), .5, (3.0, -2.9, .3)); lampe((-3.62, .6, 1.70), 18, (.36, .52, 1), .6, (-2.4, .5, .3))      # un reste de nuit bleue par les fenêtres
lampe((-1.2, 3.0, 2.25), 18, OR, .5, (-1.2, 3.6, 1.2)); lampe((0, -1.0, 2.30), 60, (1, .74, .50), 1.8, (0, -.6, 0)); lampe((.2, -4.6, 2.30), 38, (1, .74, .50), 1.6, (0, -4.6, 0))
for x, y, q in ((-1.9, 2.0, 1), (1.9, 1.6, 1), (-1.9, -1.6, 1), (1.9, -1.8, 1), (-1.9, -4.6, .9), (1.9, -4.6, .9)): lampe((x, y, 1.15), 19 * q, (1, .72, .46), 1.5, (x, y, 3))      # la lueur du feu et des bougies qui remonte au plafond
lampe((-1.3, .1, 1.75), 16, (1, .74, .50), 1.0, (-1.3, 1.9, .35)); lampe((-3.35, -2.85, 1.35), 7, (1, .72, .46), .35, (-4.1, -3.0, .60))      # la façade du comptoir, le fût dans son alcôve
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10
PLANS = {'entree': ((1.9, -5.55, 1.62), (-.6, 1.2, .95), 22), 'comptoir': ((-.9, -.55, 1.35), (-1.7, 3.0, 1.10), 24), 'feu': ((-.6, -.4, 1.40), (2.6, 3.2, .95), 26), 'alcove': ((-.5, -1.9, 1.35), (-4.1, -3.4, .95), 25), 'estrade': ((.7, -1.4, 1.40), (3.7, -3.1, .95), 26), 'porte': ((-1.8, -1.7, 1.45), (1.9, -5.9, 1.05), 24), 'discours': ((.05, -4.35, 1.42), (.08, 0, .98), 29.5)}
for n, (p, v, f) in PLANS.items(): n = 'vue-' + n; c = bpy.data.cameras.new(n); c.lens = f; c.clip_start = .03; o = bpy.data.objects.new(n, c); S.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); S.camera = S.camera or o
if __name__ == '__main__': bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print(len(S.objects), 'objets', len(LUM), 'lumières')
