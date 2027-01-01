"""Le coin cheminée de la vieille taverne, monté avec les seules pièces de la bibliothèque.
python outils/coin_taverne.py image.png [largeur] [échantillons]     ou     python outils/coin_taverne.py scene.blend"""
import os, sys, math, random
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import charger as B
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; P = B.poser; g = random.Random(3)
# murs, sol, plafond : des modules de 2 m
P('mur-colombage', (-1, 4)); P('mur-moellons', (1, 4)); P('mur-alcove', (3, 4))
for y in (3, 1, -1): P('mur-moellons', (4, y), lacet=-90); P('mur-moellons', (-2, y), lacet=90)
for x in (-1, 1, 3):
    for y in (3, 1, -1): P('dalles-biere' if (x, y) == (1, 1) else 'dalles-taverne', (x, y)); P('plafond-solives', (x, y, 2.62))
for y in (2.1, -.2): P('poutre', (0, y, 2.44)); P('poutre', (4, y, 2.44))
P('poteau-mille-chopes', (-.15, 2.1, -.16), lacet=6); P('aisselier', (-.03, 2.1, 2.23)); P('aisselier', (-.27, 2.1, 2.23), lacet=180)
P('cheminee', (1.35, 3.90)); P('fut-perpetuel', (3, 4.40), ech=.92); P('estrade', (3.35, 1.2), lacet=90); P('fenetre', (3.90, 1.75, .95), lacet=-90); P('rideau-dentelle', (3.86, 1.75, 1.62), lacet=-90)
# les tables
P('table-taverne', (1.25, .85), lacet=11); P('banc', (1.38, .18), lacet=15); P('banc', (1.10, 1.52), lacet=8); a = math.radians(11); t = lambda x, y, z=.626: (1.25 + x * math.cos(a) - y * math.sin(a), .85 + x * math.sin(a) + y * math.cos(a), z)
P('chope-gres-pleine', t(-.50, .17), lacet=200); P('chope-gres', t(.55, .02), lacet=20); P('chope-gres-brune', t(-.60, -.05), lacet=250); P('bougies-fondues', t(-.12, .03)); P('cartes-et-mise', t(.20, -.20), lacet=25); P('planche-charcuterie', t(.10, .13), ech=1.15, lacet=22); P('miche', t(-.35, .05), lacet=50)
P('petite-table', (3.38, 1.75, .19), lacet=-4); P('chaise-paillee', (3.10, 1.22, .19), lacet=158); q = (3.38, 1.75, .79); P('bol-de-soupe', (3.35, 1.68, .79), lacet=30); P('chope-gres', (3.52, 1.86, .79), lacet=40); P('bougie', (3.20, 1.88, .79))
# la tablette de la cheminée et le mur
for x, n, l in ((.60, 'chope-gres', 200), (.76, 'chope-gres-brune', 300), (2.08, 'chope-gres-brune', 330)): P(n, (x, 3.25, 1.257), lacet=l)
P('bougies-fondues', (1.02, 3.22, 1.257)); P('cadre-brassefort', (1.42, 3.235, 1.41), rot=(-8, 0, 0)); P('assiette-etain', (1.80, 3.27, 1.375), rot=(80, 0, 0)); P('bouteille-ambree', (1.95, 3.24, 1.257))
P('affiche-mille-chopes', (-.45, 3.93, 1.35), rot=(0, 2, 0)); P('cadre-carte', (3.90, 2.95, 1.60), lacet=-90)
for x, e in ((.50, 1), (2.22, .85)): P('poele-cuivre', (x, 3.085, 1.13), ech=e * .8)
# ce qui pend, ce qui traîne
P('tresse-ail', (2.15, 1.98, 2.23)); P('tresse-oignons', (2.42, 1.98, 2.23)); P('guirlande-houblon', (.65, 1.97, 2.33)); P('guirlande-houblon', (1.75, 1.97, 2.33)); P('jambon', (.85, 2.0, 1.45), ech=.9, lacet=20); P('chaudron-cremaillere', (1.20, 3.56, .30), ech=.62)
for x, y, z, l in ((3.88, 3.88, 2.42, -90), (-.02, 2.02, 2.24, 0)): P('toile-araignee', (x, y, z), lacet=l)
P('tas-de-bois', (-.05, 3.55, -.0)); P('tonneau', (-1.0, 3.25), lacet=30, ech=1.1); P('bougie', (-1.05, 3.2, .82)); P('balai-de-brindilles', (3.72, 3.65, .02), rot=(-9, 0, 5)); P('tisonnier-et-pelle', (2.38, 3.90)); P('seau-de-zinc', (2.95, 3.70)); P('tabouret', (.05, 1.15, .165), rot=(83, 0, 35)); P('chope-gres', (.35, .55, .08), rot=(90, 0, 150))
LA = ((-.15, .30, 1.62), (2.75, 1.05, 1.62)); [P('lanterne', p, ech=1.1) for p in LA]
def lampe(p, w, c, t=.05, typ='POINT', vers=None):
    l = bpy.data.lights.new('l', typ); l.energy = w; l.color = c
    if typ == 'AREA': l.size = t
    else: l.shadow_soft_size = t
    o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = p
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False
lampe((1.4, 3.30, .55), 75, (1, .50, .20), .14); lampe((1.4, 3.10, .25), 9, (1, .32, .08), .15)
for p in (t(-.12, .03, .86), (3.2, 1.88, 1.02), (1.02, 3.20, 1.50), (-1.05, 3.2, 1.05)): lampe(p, 6, (1, .64, .33), .012)
for o in S.objects:
    if o.type == 'MESH' and ('verre' in o.name or 'flamme' in o.name or 'feu' in o.name): o.visible_shadow = False
for x, y, z in LA: lampe((x, y, z + .17), 15, (1, .66, .36), .03)
lampe((3.05, 3.95, 1.25), 4, (1, .62, .32), .05); lampe((-1.3, -1.6, 1.9), 100, (1, .76, .56), 1.6, 'AREA', (1.2, 2.0, .7)); lampe((3.3, 1.75, 1.6), 14, (.36, .52, 1), .5, 'AREA', (3.1, 1.2, .3))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10
out = os.path.abspath(sys.argv[1])
if out.endswith('.blend'): bpy.ops.wm.save_as_mainfile(filepath=out); sys.exit()
larg, spp = (int(a) for a in (sys.argv[2:] + ['960', '40'][len(sys.argv) - 2:])[:2]); c = bpy.data.cameras.new('c'); c.lens = 24; o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o
o.location = p = (-.35, -1.15, 1.45); o.rotation_euler = (Vector((2.1, 3.2, .98)) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 7; S.cycles.sample_clamp_indirect = 4; S.cycles.use_light_tree = True
S.render.use_simplify = True; S.cycles.texture_limit_render = '2048'  # sinon la mémoire déborde
S.render.resolution_x = larg; S.render.resolution_y = larg * 3 // 4; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .5; S.render.filepath = out; bpy.ops.render.render(write_still=True)
