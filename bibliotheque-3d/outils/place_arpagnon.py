"""La place du marché d'Arpagnon et le passage du lavoir, montés avec la bibliothèque.
python place_arpagnon.py image.png [plan] [largeur] [échantillons] [image du film]     plans : place, grec, marche, halle, lavoir, douzibuild
Décor à la vraie taille ; les cochons (1,30 m) sont posés agrandis 1,3 fois, à taille humaine."""
import sys, os, math, random, bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('BIB') or os.path.join(ICI, '..')); import charger as B
sortie, plan, larg, spp, img = (sys.argv[1:] + ['place', '960', '48', '18'][len(sys.argv) - 2:])[:5]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; P = B.poser; g = random.Random(11); E = 1.3
def perso(n, x, y, lac, act='attente', z=0, **e): k = P(n, (x, y, z), lacet=lac, ech=E, action=act, depart=g.randrange(80)); B.expression(k, **e); B.cligner(k, 200); return k
def lampe(p, w, c, t=.05): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = t; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = p
def pave(x0, x1, y0, y1):
    for i in range(round((x1 - x0) / 2)):
        for j in range(round((y1 - y0) / 2)): P('paves', (x0 + 1 + 2 * i, y0 + 1 + 2 * j), lacet=g.choice((0, 90, 180, 270)))
def rang(noms, x, y, lac, larg):      # des maisons collées, façade tournée selon « lac » ; la suite va vers la droite quand on les regarde
    c, q = math.cos(math.radians(lac)), math.sin(math.radians(lac)); t = 0
    for n in noms: w = LARG[n]; P(n, (x + c * (t + w / 2), y + q * (t + w / 2)), lacet=lac); t += w
    for i in range(int(t // 2)): u = 1 + 2 * i; P('trottoir', (x + c * u + q * .62, y + q * u - c * .62), lacet=lac)
    return t
LARG = {'maison-boucherie': 7.0, 'maison-boulangerie': 6.2, 'maison-geraniums': 6.6, 'maison-colombage': 5.0, 'maison-rose': 7.4, 'maison-grise': 4.8, 'depot-douzibuild': 12.0}


def place():
    pave(-6, 22, -16, 28); X, Y = 9.4, 6.0; lum = (1, .66, .34)
    # --- la halle : trois travées et deux croupes, dans la longueur de la place
    for k in (-1, 0, 1): P('halle-travee', (X, Y + 4.6 * k), lacet=90)
    P('halle-croupe', (X, Y - 6.9), lacet=90); P('halle-croupe', (X, Y + 6.9), lacet=270)
    for lx in (-11.0, -6.9, -2.3, 2.3, 6.9, 11.0):
        for sy in (-1, 1): P('halle-poteau', (X - sy * 4.1, Y + lx), lacet=90 + (180 if sy > 0 else 0))
        if abs(lx) < 11:
            for sx in (-1, 1): P('guirlande-ampoules', (X + sx * 2.0, Y + lx - 2.3 * (1 if lx > 0 else -1), 3.05), lacet=90)
    for y in range(-5, 19, 4): lampe((X, y, 2.7), 120, lum, .25); lampe((X - 3.4, y + 1.5, 2.7), 60, lum, .2)
    # --- les étals, deux rangées dos à dos, et les légumes dessus
    leg = ['cagette-tomates', 'cagette-pommes', 'cagette-poireaux', 'cagette-carottes', 'cagette-choux', 'cagette-pommes-de-terre', 'cagette-oignons']
    def etal(x, y, lac, n, vide=False):
        P(n, (x, y), lacet=lac); c, q = math.cos(math.radians(lac)), math.sin(math.radians(lac)); h = .82 if n.startswith('etal') else .76
        for i, a in enumerate((-.84, -.28, .28, .84)):
            for b, z, r in ((-.16, h, 14), (.18, h + .10, 14)): k = g.choice(leg); o = P(k, (x + a * c - b * q, y + a * q + b * c, z)); o.rotation_euler = (math.radians(r), 0, math.radians(lac + g.uniform(-3, 3)))
    for i, y in enumerate((-1.6, 2.6, 7.4, 11.8)): etal(X - 2.1, y, -90, ('etal-rouge', 'etal-vert')[i % 2]); etal(X + 2.2, y + .5, 90, ('etal-vert', 'etal-rouge')[i % 2])
    P('table-marche', (X - 4.3, Y - 9.0), lacet=88); P('cagette', (X - 4.25, Y - 9.4, .76), lacet=95); P('cagette-pommes', (X - 4.3, Y - 8.7, .76), lacet=84)
    for x, y, z, l in ((5.9, -.4, 0, 20), (5.85, -.35, .16, 12), (5.6, 5.9, 0, 70), (12.2, -2.4, 0, 10)): P('cagette', (x, y, z), lacet=l)
    P('grill-a-saucisses', (X - 1.2, Y - 10.4), lacet=10)
    # --- la baraque à grec, au coin
    gx, gy, gl = 9.2, -8.7, -22; c, q = math.cos(math.radians(gl)), math.sin(math.radians(gl)); G = lambda a, b, z=0: (gx + a * c - b * q, gy + a * q + b * c, z); P('comptoir-grec', G(0, 0), lacet=gl); P('broche-grec', G(-1.12, -.78, 1.02), lacet=gl + 6); P('caisse-enregistreuse', G(1.05, -.80, 1.02), lacet=gl - 8); P('bac-porc-tranche', G(-.52, -.84, 1.02), lacet=gl); P('grec-au-porc', G(.22, -.95, 1.02), lacet=gl + 12, ech=1.15); perso('cuisinier-toque', *G(.10, -.02)[:2], gl + 12, 'attente', .16, contents=.5, parle=.4); lampe(G(0, -.3, 2.3), 40, (1, .88, .70), .15); lampe(G(-1.12, -1.0, 1.5), 6, (1, .35, .10), .1)
    a = perso('citoyen-court', *G(1.05, -2.35)[:2], 118, 'attente', contents=.6); b = perso('citoyenne-pois', *G(1.85, -2.9)[:2], 105, 'attente', regard_gauche=.5); perso('citoyen-beret', *G(2.75, -3.2)[:2], 85); perso('robe-rayee-violette', *G(3.6, -3.0)[:2], 75, 'salut', parle=.5); P('panier-osier', G(1.45, -3.4), lacet=20, ech=1.1); P('banc-public', (5.6, -11.6), lacet=70); P('ardoise', G(-2.15, -1.05), lacet=gl, ech=1.2, rot=(-14, 0, gl))
    # --- la rue : la fourgonnette, le boucher et son diable, les passants
    P('fourgonnette', (1.4, 1.4), lacet=171); P('fourgonnette-boucherie', (-4.2, 15.5), lacet=4); P('chariot-boucher', (2.75, -7.75), lacet=-38); perso('serveur-canotier', 3.30, -7.05, -36, 'marche', regard_gauche=.3)
    for n, x, y, l, act in (('citoyen-tablier', -3.5, -5.6, 14, 'marche'), ('citoyenne-longs-cheveux', -2.2, -5.0, 8, 'marche'), ('hiver-moustache', -3.4, 7.5, 5, 'marche'), ('citoyen-salopette', 6.1, .2, 60, 'attente'), ('hiver-robe-bleue', -1.6, 9.5, -20, 'marche'), ('fetard-veste-jean', .4, 12, 15, 'marche'), ('citoyen-court', 5.7, 3.4, 95, 'attente'), ('chanteuse', 5.6, 8.2, 80, 'salut'), ('hiver-beret-gris', 8.5, -1.7, -60, 'attente'), ('citoyen-beret', 8.5, 3.0, -100, 'attente'), ('citoyenne-pois', 8.6, 7.6, -90, 'salut'), ('sportif-bandeau', 1.8, 17.5, -10, 'marche'), ('garde-kepi', -5.4, 3.0, 70, 'salut'), ('notable-haut-de-forme', -1.0, 19, 20, 'marche'), ('enfant-1', -4.7, -5.2, 22, 'marche')): perso(n, x, y, l, act, contents=g.choice((0, .3, .6)), parle=g.choice((0, 0, .4)))
    P('caddie-ecossais', (-1.45, -4.75), lacet=190); P('grille-egout', (-4.55, -7.6, .012), lacet=90); P('plaque-egout', (1.5, -6.4, .012), lacet=30); P('arbre', (-3.6, 22.5), lacet=40); P('arbre', (16.2, 24.2), lacet=200)
    # --- les maisons
    rang(['maison-colombage', 'maison-geraniums', 'maison-rose', 'maison-grise', 'maison-boulangerie'], -7, -9, 90, 0); rang(['maison-boulangerie', 'maison-boucherie', 'maison-rose', 'maison-grise', 'maison-geraniums'], -8, 28, 0, 0); rang(['depot-douzibuild', 'maison-geraniums', 'maison-boucherie', 'maison-colombage'], 23, 28, -90, 0)
    for y, l in ((-4.0, 90), (9.2, 90)): P('applique-lanterne', (-7, y, 3.4), lacet=l)
    P('applique-lanterne', (-1.6, 28, 3.5))


def lavoir():
    for i in range(16): P('canal', (-9 + 2 * i, 0))
    pave(-10, 22, -5.6, -1.6); pave(-10, 22, 1.6, 9.6); P('pont-pierre', (-1.5, 0)); P('lavoir', (4.6, 2.1))
    for sx in (-1, 1): P('garde-corps-pont', (-1.5 + sx * .87, 0, .10), lacet=90)
    for i in range(8): P('garde-corps', (.55 + 2 * i, -1.55)) if i != 9 else None
    for x, y in ((-2.45, -2.1), (-.47, -1.55), (-2.45, 2.1), (-.55, 2.1)): P('borne-boule', (x, y))
    for i in range(3): P('garde-corps', (-3.5 - 2 * i, -1.55))
    pave(-10, 22, 9.6, 13.6); rang(['maison-grise', 'maison-rose', 'maison-boulangerie', 'maison-colombage', 'maison-grise'], -9, 13.6, 0, 0); t = rang(['maison-colombage', 'maison-geraniums', 'maison-rose', 'maison-grise', 'maison-boulangerie'], 20.0, -5.6, 180, 0); rang(['maison-geraniums', 'maison-boucherie', 'maison-colombage'], 22, 9.5, -90, 0)
    P('arbre', (10.5, 5.2), lacet=70); P('arbre', (4.2, 7.2), lacet=200); P('arbre', (15.5, 3.4), lacet=10); [P('lierre', (x, 1.93, -.35), ech=.9) for x in ()]; P('lierre', (1.3, 4.72, 0), ech=1.2); P('lampadaire-douzi', (8.2, -2.1), ech=.62)
    a = perso('citoyen-court', -1.5, -.75, -140, 'marche', .30, contents=.4); P('grec-au-porc', (0, 0, -5)); perso('citoyenne-pois', 2.0, -3.3, -75, 'marche'); perso('citoyen-tablier', 3.2, -3.0, -82, 'marche'); perso('hiver-robe-bleue', -4.4, -3.4, -85, 'marche'); P('caddie-ecossais', (3.6, -3.75), lacet=100); perso('citoyenne-longs-cheveux', 4.6, 2.75, 10, 'attente', .02, contents=.5); perso('citoyen-beret', 2.9, 2.95, -20, 'salut', .02); P('panier-osier', (5.6, 2.9, .37), lacet=30); perso('hiver-beret-gris', 9.0, -3.6, -70, 'marche'); perso('enfant-2', -1.4, 2.9, -70, 'salut', 0, contents=.6)


ou = 'lavoir' if plan.startswith('lavoir') else 'place'; (lavoir if ou == 'lavoir' else place)()
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -1.6 if ou == 'lavoir' else -.07)); m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.10, .095, .08, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(m)
# --- un matin de marché : soleil bas voilé, ciel clair, la lumière chaude sous la halle
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co.outputs['Generated'], se.inputs[0]); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.4; no.inputs['Detail'].default_value = 7; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .0; ra.color_ramp.elements[0].color = (.80, .74, .66, 1); ra.color_ramp.elements[1].position = .55; ra.color_ramp.elements[1].color = (.26, .42, .70, 1); t.links.new(se.outputs[2], ra.inputs[0]); nu = t.nodes.new('ShaderNodeMapRange'); nu.interpolation_type = 'SMOOTHSTEP'; nu.inputs[1].default_value = .46; nu.inputs[2].default_value = .66; t.links.new(no.outputs[0], nu.inputs[0]); mi = t.nodes.new('ShaderNodeMix'); mi.data_type = 'RGBA'; t.links.new(nu.outputs[0], mi.inputs[0]); t.links.new(ra.outputs[0], mi.inputs[6]); mi.inputs[7].default_value = (.86, .84, .82, 1); t.links.new(mi.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .95
l = bpy.data.lights.new('soleil', 'SUN'); l.energy = 3.4; l.angle = .035; l.color = (1, .86, .68); o = bpy.data.objects.new('soleil', l); s.collection.objects.link(o); o.rotation_euler = (math.radians(56), 0, math.radians(-42 if ou == 'place' else -70))
PLANS = {'place': ((-2.6, -16.2, 2.0), (4.3, 0, 2.5), 25), 'grec': ((6.55, -12.75, 1.70), (9.05, -8.9, 1.55), 27), 'marche': ((6.0, -4.3, 1.75), (7.35, 2.6, 1.25), 25), 'halle': ((-4.5, 24.0, 2.0), (6.0, 6.0, 3.2), 26), 'douzibuild': ((14.6, 10.5, 1.8), (24, 20.5, 2.4), 25), 'lavoir': ((-7.6, .1, 1.85), (3.6, .75, .85), 27)}
p, v, f = PLANS[plan]; c = bpy.data.cameras.new('c'); c.lens = f; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; c.clip_end = 600
s.render.use_simplify = True; s.cycles.texture_limit_render = '2048'; s.render.engine = 'CYCLES'; s.cycles.samples = int(spp); s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 6; s.render.use_persistent_data = False; s.render.resolution_x = int(larg); s.render.resolution_y = int(larg) * 3 // 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .15; s.frame_set(int(img)); s.render.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True)
