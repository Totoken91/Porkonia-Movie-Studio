"""La taverne de Brassefort : la scène d'essai du lot pilote, montée avec la bibliothèque.
python taverne.py image.png [plan] [largeur] [échantillons] [image du film]     plans : large, comptoir, table, detail"""
import sys, os, math, random, bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('BIB') or os.path.join(ICI, '..')); import charger as B
sortie, plan, larg, spp, img = (sys.argv[1:] + ['large', '960', '48', '18'][len(sys.argv) - 2:])[:5]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; P = B.poser; g = random.Random(4)
# --- la pièce : 8 m sur 6, 2,60 m sous poutres
for i in range(4):
    for j in range(4): P('plancher', (-3 + 2 * i + (j % 2), -3.0 + 2 * j), lacet=180 * ((i + j) % 2))
for i in range(4): P('mur-colombage', (-3 + 2 * i, 4.0))
for j in range(4): P('mur-colombage', (-4.0, 3 - 2 * j), lacet=90); P('mur-colombage', (4.0, 3 - 2 * j), lacet=-90)
for y in (3.0, 1.0, -1.0, -3.0):
    for k in (-1, 1): P('poutre', (2 * k, y, 2.61)); P('aisselier', (3.90 * k, y, 2.40), lacet=90 - 90 * -k)
for k in (0, 180): P('aisselier', (-.10 if k else .10, 1.0, 2.40), lacet=k)
P('poteau', (0, 1.0, .01))
bpy.ops.mesh.primitive_plane_add(size=9, location=(0, 0, 2.605), rotation=(math.pi, 0, 0)); m = bpy.data.materials.new('plafond'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.10, .06, .035, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(m)
# --- le comptoir, à gauche, et son mur
for x in (-2.55, -.13): P('comptoir', (x, 2.2))
P('tireuse', (-1.35, 2.18, .80), ech=1.25); P('etagere', (-2.6, 3.88, 1.45), ech=1.25); P('etagere', (-.9, 3.88, 1.45), ech=1.25); P('ardoise', (.45, 3.88, 1.15), ech=1.4); P('horloge-coucou', (-1.75, 3.88, 1.95), ech=.95)
for k, x in enumerate((-3.10, -2.93, -2.76, -2.44, -2.27, -2.10, -1.40, -1.23, -1.06, -.74, -.57, -.40)):      # les étagères : bouteilles en haut, chopes en bas
    P(('bouteille-ambree', 'bouteille-eau-de-vie')[k // 3 % 2], (x, 3.77, 1.45 + 1.25 * .354), ech=1.25, lacet=g.uniform(-25, 25)); P('chope-douzi-vide', (x, 3.77, 1.45 + 1.25 * .014), ech=1.15, lacet=g.uniform(-60, -20)) if k % 3 != 1 else None
for x, y, n in ((-3.35, 3.4, 'tonneau'), (-2.65, 3.45, 'tonneau-en-perce')): P(n, (x, y), lacet=g.uniform(-20, 20))
P('chope-douzi-pleine', (-.35, 2.05, .80), ech=1.9, lacet=15); P('chope-douzi-vide', (-2.30, 2.1, .80), ech=1.9, lacet=-30); P('chope-douzi-vide', (-2.62, 2.25, .80), ech=1.9, lacet=20); P('planche-charcuterie', (.35, 2.15, .80), ech=1.1, lacet=-8); P('bougeoir', (-3.0, 2.15, .80), ech=1.3); P('bouteille-ambree', (.85, 2.3, .80), ech=1.3); P('bouteille-eau-de-vie', (.98, 2.2, .80), ech=1.3)
for x in (-2.1, -.55, .55): P('tabouret', (x, 1.45), lacet=g.uniform(0, 90))
# --- la cheminée, à droite, et la fenêtre
P('cheminee', (2.35, 3.86)); P('fenetre', (-3.88, .4, 1.0), lacet=90); P('fenetre', (3.88, -.2, 1.0), lacet=-90)
P('jambon', (1.10, 1.0, 1.72)); P('jambon', (1.42, 1.0, 1.70), lacet=70); P('saucisson', (.75, 2.05, .80), lacet=30, ech=1.2); P('chapelet-saucisses', (-.9, 1.0, 2.0), ech=1.1); P('chapelet-saucisses', (2.55, 1.0, 2.0), ech=1.1)
for x, y in ((-1.9, -.95), (1.35, -1.0), (-.2, .95), (3.2, .9)): P('lanterne', (x, y, 1.80), ech=1.2)
# --- les tables
def table(x, y, lac, dessus):
    c, q = math.cos(math.radians(lac)), math.sin(math.radians(lac)); l = lambda a, b: (x + a * c - b * q, y + a * q + b * c); P('table-taverne', (x, y), lacet=lac); [P('banc', l(0, b), lacet=lac) for b in (-.62, .62)]; [P(n, (*l(a, b), .626), ech=e, lacet=r) for n, a, b, e, r in dessus]
table(1.55, -.35, 6, (('choucroute-royale', 0, .02, 1.15, 0), ('miche', -.48, .12, 1.1, 40), ('chope-douzi-pleine', .42, .16, 1.9, 160), ('chope-douzi-entamee', -.38, -.18, 1.9, 20), ('bougeoir', .22, -.20, 1.2, 0)))
table(-1.75, -.55, -9, (('planche-charcuterie', .05, .05, 1.15, 12), ('chope-douzi-pleine', -.42, .16, 1.9, 200), ('fromage', .45, -.05, .95, 30), ('chope-douzi-entamee', -.12, -.20, 1.9, -20), ('miche', -.50, -.12, .9, 0)))
# --- le monde
gens = []
def perso(n, x, y, lac, act, d, **e): k = P(n, (x, y), lacet=lac, action=act, depart=d); B.expression(k, **e); B.cligner(k, 300); gens.append(k); return k
perso('serveur-canotier', -.62, 2.92, -22, 'attente', 5, parle=.4); a = perso('citoyen-salopette', -.05, .35, -28, 'trinque', 10, contents=.5, ouverte=.5); b = perso('citoyenne-pois', .78, .42, 32, 'trinque', 14, contents=.6); B.tenir(a, 'chope-douzi-pleine', ech=2.0, lacet=-25); B.tenir(b, 'chope-douzi-entamee', ech=2.0, lacet=10)
perso('citoyen-tablier', -1.25, .60, 20, 'attente', 40, regard_droite=.6); perso('citoyenne-longs-cheveux', 2.65, .85, -30, 'salut', 24, parle=.5); perso('kevin-ranga', -2.75, .75, 25, 'attente', 60, contents=.4); perso('cuisinier-toque', 3.1, 2.2, -20, 'attente', 20)
# --- la lumière : le feu, les lanternes, un reste de jour bleu par les fenêtres
def lampe(p, w, c, t=.08, typ='POINT', vers=None, taille=1):
    l = bpy.data.lights.new('l', typ); l.energy = w; l.color = c
    if typ == 'AREA': l.size = taille
    else: l.shadow_soft_size = t
    o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = p
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
ch = (1, .60, .28)
for x, y in ((-1.9, -.95), (1.35, -1.0), (-.2, .95), (3.2, .9)): lampe((x, y, 1.72), 26, ch, .10)
lampe((2.35, 3.1, .75), 60, (1, .42, .12), .22); lampe((-1.4, 3.3, 2.3), 26, ch, .25); lampe((-3.6, .4, 1.7), 45, (.45, .62, 1), typ='AREA', vers=(0, .4, .6), taille=1.0); lampe((3.6, -.2, 1.7), 45, (.45, .62, 1), typ='AREA', vers=(0, 0, .6), taille=1.0); lampe((-1.5, -4.2, 2.4), 150, (1, .80, .60), typ='AREA', vers=(0, 1, .8), taille=2.6)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .20, .34, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
PLANS = {'large': ((-.35, -3.9, 1.62), (.05, 1.2, .98), 25), 'comptoir': ((-2.15, .72, 1.40), (-1.22, 3.0, 1.13), 21), 'table': ((.55, -2.35, 1.45), (1.6, .1, .80), 30), 'detail': ((1.0, -1.30, 1.08), (1.55, -.32, .68), 34), 'feu': ((.9, .2, 1.3), (2.5, 3.3, .85), 27)}
p, v, f = PLANS[plan]; c = bpy.data.cameras.new('c'); c.lens = f; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; c.dof.use_dof = True; c.dof.focus_distance = (Vector(v) - Vector(p)).length; c.dof.aperture_fstop = 4 if plan != 'large' else 8
s.render.use_simplify = True; s.cycles.texture_limit_render = '2048'; s.render.engine = 'CYCLES'; s.cycles.samples = int(spp); s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transmission_bounces = 8; s.cycles.sample_clamp_indirect = 6; s.render.resolution_x = int(larg); s.render.resolution_y = int(larg) * 3 // 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .3; s.frame_set(int(img)); s.render.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True)
