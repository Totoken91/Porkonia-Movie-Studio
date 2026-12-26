"""La vieille taverne, agrandie pour une foule : 8 m sur 8, le mur du fond à y = 3,3, et le milieu dégagé pour courir."""
import math, random, bpy
from mathutils import Vector
YF = 3.3      # le mur du fond
def lampe(S, p, w, c, t=.05, typ='POINT', vers=None):
    l = bpy.data.lights.new('l', typ); l.energy = w; l.color = c
    if typ == 'AREA': l.size = t
    else: l.shadow_soft_size = t
    o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = p
    if vers: o.rotation_euler = (Vector(vers) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = o.visible_glossy = False
def monter(B):
    S = bpy.context.scene; P = B.poser; g = random.Random(3); m = YF - 4      # m : décalage avec la salle d'origine (taverne-v2/salle.py)
    P('mur-alcove', (-3, YF)); P('mur-colombage', (-1, YF)); P('mur-moellons', (1, YF)); P('mur-moellons', (3, YF))
    for k in range(4):
        y = YF - 1 - 2 * k; P('mur-moellons', (4, y), lacet=-90); P('mur-moellons', (-4, y), lacet=90)
        for x in (-3, -1, 1, 3): P('dalles-biere' if (x, k) in ((1, 1), (-3, 2)) else 'dalles-taverne', (x, y), lacet=0 if (x + k) % 2 else 180); P('plafond-solives', (x, y, 2.62))
    for y in (1.9, -.45, -2.8):
        for x in (-2, 2): P('poutre', (x, y, 2.44))
    P('poteau-mille-chopes', (0, 1.9, -.16), lacet=6); P('aisselier', (.12, 1.9, 2.23)); P('aisselier', (-.12, 1.9, 2.23), lacet=180)
    # la cheminée et ce qui l'habille
    P('cheminee', (1.35, 3.90 + m)); P('chaudron-cremaillere', (1.20, 3.56 + m, .30), ech=.62); P('tisonnier-et-pelle', (2.38, 3.90 + m)); P('seau-de-zinc', (2.75, 3.70 + m))
    for x, n, l in ((.60, 'chope-gres', 200), (.76, 'chope-gres-brune', 300), (2.08, 'chope-gres-brune', 330)): P(n, (x, 3.25 + m, 1.257), lacet=l)
    P('bougies-fondues', (1.02, 3.22 + m, 1.257)); P('cadre-brassefort', (1.42, 3.235 + m, 1.41), rot=(-8, 0, 0)); P('assiette-etain', (1.80, 3.27 + m, 1.375), rot=(80, 0, 0)); P('bouteille-ambree', (1.95, 3.24 + m, 1.257))
    for x, e in ((.50, 1), (2.22, .85)): P('poele-cuivre', (x, 3.085 + m, 1.13), ech=e * .8)
    # à gauche : le Fût Perpétuel dans son alcôve, le bois, les tonneaux, l'affiche
    P('fut-perpetuel', (-3, 4.40 + m), ech=.92); P('tas-de-bois', (-.45, 3.55 + m)); P('affiche-mille-chopes', (-1.18, 3.93 + m, 1.35), rot=(0, 2, 0))
    for x, y, l in ((-1.95, 3.35 + m, 30), (-1.35, 3.05 + m, 100)): P('tonneau', (x, y), lacet=l, ech=1.1)
    P('bougie', (-2.0, 2.62, .82)); P('chope-gres', (-1.80, 2.52, .82), lacet=40); P('chope-gres-pleine', (-1.36, 2.30, .82), lacet=210); P('chope-gres-brune', (-1.20, 2.45, .82), lacet=120)
    P('balai-de-brindilles', (-3.75, 2.95, .02), rot=(-9, 0, 5))
    # à droite : la grande table
    x0, y0, a = 3.02, 2.12, math.radians(6); t = lambda x, y, z=.626: (x0 + x * math.cos(a) - y * math.sin(a), y0 + x * math.sin(a) + y * math.cos(a), z)
    P('table-taverne', (x0, y0), lacet=6); P('banc', t(0, .64, 0)[:2], lacet=6)
    P('chope-gres-pleine', t(-.50, .12), lacet=200); P('chope-gres', t(.55, .02), lacet=20); P('chope-gres-brune', t(-.62, -.10), lacet=250); P('bougies-fondues', t(-.12, .03)); P('planche-charcuterie', t(.15, .10), ech=1.15, lacet=22); P('miche', t(-.32, -.12), lacet=50)
    P('cadre-carte', (3.35, 3.93 + m, 1.60))
    for s, y in ((-1, .3), (1, -.2)): P('fenetre', (3.90 * s, y, .95), lacet=-90 * s); P('rideau-dentelle', (3.86 * s, y, 1.62), lacet=-90 * s)
    # ce qui pend à la poutre du fond
    for x in (-2.9, -1.8, -.75, .75, 1.85, 2.9): P('guirlande-houblon', (x, 1.77, 2.33))
    P('jambon', (.85, 1.80, 1.62), ech=.9, lacet=20); P('jambon', (1.20, 1.82, 1.66), ech=.8, lacet=80); P('tresse-ail', (2.35, 1.78, 2.23)); P('tresse-oignons', (2.62, 1.78, 2.23)); P('tresse-oignons', (-2.55, 1.78, 2.23)); P('chapelet-saucisses', (-1.1, 1.78, 2.12), ech=1.1)
    for x, y, z, l in ((3.88, YF - .12, 2.42, -90), (-3.88, YF - .12, 2.42, 0)): P('toile-araignee', (x, y, z), lacet=l)
    LA = ((-2.05, -.45, 1.70), (1.95, -.45, 1.70), (-.62, 1.62, 1.72), (3.0, 1.45, 1.70)); [P('lanterne', p, ech=1.1) for p in LA]
    for o in S.objects:
        if o.type == 'MESH' and ('verre' in o.name or 'flamme' in o.name or 'feu' in o.name): o.visible_shadow = False
    # la lumière : le feu, les bougies, les lanternes, un peu de jour bleu ; et une grande lampe douce pour lire les visages
    lampe(S, (1.4, 3.30 + m, .55), 110, (1, .50, .20), .14); lampe(S, (1.4, 3.10 + m, .25), 12, (1, .32, .08), .15)
    for p in (t(-.12, .03, .86), (1.02, 3.20 + m, 1.50), (-2.0, 2.62, 1.05)): lampe(S, p, 7, (1, .64, .33), .012)
    for x, y, z in LA: lampe(S, (x, y, z + .17), 22, (1, .66, .36), .03)
    lampe(S, (-2.95, 3.95 + m, 1.25), 6, (1, .62, .32), .05)
    for s, y in ((-1, .3), (1, -.2)): lampe(S, (3.5 * s, y, 1.6), 26, (.40, .56, 1), .8, 'AREA', (0, .6, .6))
    lampe(S, (-1.6, -4.4, 2.2), 270, (1, .80, .62), 2.2, 'AREA', (.1, .2, .85)); lampe(S, (.3, 2.0, 2.3), 45, (1, .70, .42), .8, 'AREA', (0, .2, 1.2))
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .11, .16, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
def reglages(S, larg, spp):
    S.render.use_simplify = True; S.cycles.texture_limit_render = '2048'; S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.transmission_bounces = 6; S.cycles.sample_clamp_indirect = 5; S.cycles.use_light_tree = False; S.render.resolution_x = larg; S.render.resolution_y = larg * 3 // 4; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .5
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; c.dof.use_dof = True; return o
