"""La place d'Arpagnon, montée avec les pièces de la bibliothèque :  python place_arpagnon.py image.png [plan] [largeur] [échantillons]
plans : place, halle, fond ; ou CAM=x,y,z,tx,ty,tz,lens.   L'ancien passage du lavoir est dans lavoir_arpagnon.py."""
import sys, os, math, random, bpy, numpy as np, time
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.environ.get('BIB') or os.path.join(ICI, '..'); sys.path[1:1] = [BIB, ICI]; import charger as C, monter as M
sortie, plan, larg, spp = (sys.argv[1:] + ['place', '800', '24'][len(sys.argv) - 2:])[:4]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = random.Random(5); P = C.poser
def dit(*a): print('   ', round(time.time() - t0), 's', *a, flush=True)
def lampe(p, w, c): l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = .25; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = p
# --- le sol : la rue est un peu de biais, la bordure aussi
RUE = (1.06, 4.86); M.sol(0, 32, -24, 56, RUE, 3.95, caniveau=True); M.bordure(-24, 48, RUE, 3.95)
# --- la halle
M.halle((11.9, 15.93), 90, 3); dit('halle')
# --- les maisons : le fond de la place, la droite, le retour, la gauche
u = math.radians(16.5); M.rang(['maison-des-commerces', 'maison-cremerie', 'maison-volets-bruns', 'maison-volets-bleus', 'maison-volets-sauge'], .2, 48.5, 16.5)
M.rang(['maison-cafe', 'maison-mercerie', 'maison-tabac', 'maison-volets-sauge', 'maison-volets-bruns', 'maison-volets-bleus', 'maison-volets-bruns'], 30, 44.5, -90)
M.rang(['maison-volets-bleus', 'maison-volets-sauge', 'maison-volets-bruns', 'maison-volets-sauge'], 30.4, -16.5, 180)
for n, x, y, l in (('maison-volets-bruns', -1.60, 6.2, 94), ('maison-volets-bleus', -1.13, -2.7, 94), ('maison-longue', -.55, 17, 86), ('maison-volets-bruns', -.25, 27.4, 88), ('maison-longue', .1, 37.7, 88)): P(n, (x, y), lacet=l)
dit('maisons')
if True:
    P('fourgonnette', (4.15, 15.4, .02), lacet=188); P('grille-egout', (1.12, 6.84, .008), lacet=92); P('plaque-egout', (3.76, 9.9, -.012), lacet=30); P('table-marche', (5.45, 12.2), lacet=88); P('table-marche', (5.55, 14.4), lacet=93); P('chariot-boucher', (4.75, 7.6), lacet=-30); P('grill-a-saucisses', (6.9, 8.1), lacet=78); P('grill-a-saucisses', (6.95, 9.7), lacet=95)
    gx, gy, gl, ek = 7.35, 5.05, -30, .88; cc, qq = math.cos(math.radians(gl)), math.sin(math.radians(gl)); G = lambda a, b, z=0: (gx + (a * cc - b * qq) * ek, gy + (a * qq + b * cc) * ek, z * ek); P('comptoir-grec', G(0, 0), lacet=gl, ech=ek); P('broche-grec', G(-1.12, -.78, 1.02), lacet=gl + 6, ech=ek); P('caisse-enregistreuse', G(1.05, -.80, 1.02), lacet=gl - 8, ech=ek); P('bac-porc-tranche', G(-.52, -.84, 1.02), lacet=gl, ech=ek); P('grec-au-porc', G(.22, -.95, 1.02), lacet=gl + 12, ech=ek)
    leg = ['cagette-tomates', 'cagette-pommes', 'cagette-poireaux', 'cagette-carottes', 'cagette-choux', 'cagette-pommes-de-terre', 'cagette-oignons']
    def etal(x, y, lac, n):
        P(n, (x, y), lacet=lac); a_, b_ = math.cos(math.radians(lac)), math.sin(math.radians(lac)); h = .82 if n.startswith('etal') else .76; [P('cagette', (x + a * a_ - .21 * b_, y + a * b_ + .21 * a_, h), lacet=lac) for a in (-.84, -.28, .28, .84)]
        for a in (-.84, -.28, .28, .84):
            for b, z in ((-.17, h + .015), (.17, h + .15)): o = P(g.choice(leg), (x + a * a_ - b * b_, y + a * b_ + b * a_, z)); o.rotation_euler = (math.radians(14), 0, math.radians(lac + g.uniform(-4, 4)))
    P('ardoise', G(-2.05, -.95), lacet=gl - 8, ech=1.15, rot=(-14, 0, gl - 8))
    for i, y in enumerate((11.8, 14.2, 16.8, 19.4, 22.2)): etal(8.0, y, -90 + g.uniform(-4, 4), 'table-marche'); etal(11.6, y + .8, -90, 'table-marche'); etal(15.6, y, -90, 'table-marche')
    for x, y, l, n in ((13.4, 33, 14, 'etal-vert'), (10.2, 38, 14, 'etal-rouge'), (14, 36.5, 16, 'etal-rouge'), (17.5, 37, 16, 'etal-rouge'), (24, 30, -80, 'etal-vert'), (24, 24, -90, 'etal-rouge'), (24, 18, -90, 'etal-vert')): etal(x, y, l, n)
    for x, y, z, l in ((6.5, 11, 0, 20), (6.45, 11.05, .16, 12), (6.6, 15.4, 0, 70), (7.3, 17.7, 0, 10), (6.4, 19, 0, 30)): P('cagette', (x, y, z), lacet=l)
    for k in (1.6,): P('applique-lanterne', (-.5 + .069 * 0 + k * .07 * .5, 11 + k, 3.5), lacet=86)
    for j, y in enumerate((6.85, 10.48, 14.11, 17.74, 21.37)): [P('guirlande-ampoules', (x, y + 1.8, 2.78), lacet=90) for x in (7.8, 11.9, 16)]
    for y in (9, 13, 17, 21): [lampe((x, y, 2.7), 75, (1, .72, .42)) for x in (7.8, 12.4)]
    P('fourgonnette-boucherie', (7.4, 33.5, 0), lacet=100); P('banc-public', (.35, 21), lacet=86)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(6.9, 8.7, 1.75)); f = bpy.context.object; f.scale = (1.5, 2.6, 1.7); m = bpy.data.materials.new('fumee'); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); ou = q.nodes.new('ShaderNodeOutputMaterial'); v = q.nodes.new('ShaderNodeVolumePrincipled'); q.links.new(v.outputs[0], ou.inputs[1]); v.inputs['Color'].default_value = (.80, .84, .90, 1); tc = q.nodes.new('ShaderNodeTexCoord'); no_ = q.nodes.new('ShaderNodeTexNoise'); no_.inputs['Scale'].default_value = 2.2; no_.inputs['Detail'].default_value = 3; no_.inputs['Distortion'].default_value = 1.2; q.links.new(tc.outputs['Object'], no_.inputs['Vector']); gr = q.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mp_ = q.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (2, 2, 2); q.links.new(tc.outputs['Object'], mp_.inputs[0]); q.links.new(mp_.outputs[0], gr.inputs[0]); mr = q.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .72; q.links.new(no_.outputs[0], mr.inputs[0]); mu = q.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; q.links.new(mr.outputs[0], mu.inputs[0]); q.links.new(gr.outputs[0], mu.inputs[1]); m2 = q.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 2.4; q.links.new(mu.outputs[0], m2.inputs[0]); q.links.new(m2.outputs[0], v.inputs['Density']); f.data.materials.append(m)
    # quelques feuilles mortes
    r = np.random.default_rng(3); n = 260; X, Y = r.uniform(.5, 13, n), r.uniform(3, 24, n); v, f = [], []; m = bpy.data.materials.new('feuille morte'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.36, .21, .045, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .6
    for x, y in zip(X, Y):
        a, s = r.uniform(0, 7), r.uniform(.05, .10); d = np.array([math.cos(a), math.sin(a)]); e = np.array([-d[1], d[0]]); k = len(v); L_ = [(t, w * math.sin(math.pi * t ** .72) ** .75 * .32) for w in (-1, 0, 1) for t in np.linspace(0, 1, 7)]
        for t, w in L_: q = np.array([x, y]) + s * (d * (t - .5) + e * w); v.append((*q, .022 + s * (.9 * abs(w) + .25 * (t - .5) ** 2)))
        f += [(k + i * 7 + j, k + i * 7 + j + 1, k + i * 7 + j + 8, k + i * 7 + j + 7) for i in range(2) for j in range(6)]
    h = bpy.data.meshes.new('feuilles'); h.from_pydata(v, [], f); h.materials.append(m); h.polygons.foreach_set('use_smooth', [True] * len(f)); sc.collection.objects.link(bpy.data.objects.new('feuilles', h)); dit('objets')
# --- temps couvert de novembre : un ciel blanc, presque pas d'ombres
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 6; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .30; ra.color_ramp.elements[0].color = (.66, .69, .74, 1); ra.color_ramp.elements[1].position = .70; ra.color_ramp.elements[1].color = (.93, .94, .96, 1); t.links.new(no.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.15
l = bpy.data.lights.new('soleil', 'SUN'); l.energy = .9; l.angle = .9; l.color = (1, .96, .90); o = bpy.data.objects.new('soleil', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(38), 0, math.radians(-60))
c = bpy.data.cameras.new('c'); c.lens = 34.5; c.clip_end = 600; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (0, 0, 1.65); o.rotation_euler = (math.radians(92.5), 0, math.radians(-27.5)); sc.camera = o
PLANS = {'halle': '10.2,4.0,1.65,12.6,20,2.0,24', 'fond': '20,42,1.7,9,14,3.2,26'}; k = os.environ.get('CAM') or PLANS.get(plan)
if k: x, y, z, a, b, d, f = map(float, k.split(',')); o.location = (x, y, z); o.rotation_euler = (Vector((a, b, d)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); c.lens = f
# --- les textures 4096 de toute la place ne tiennent pas dans 16 Go : on les réduit une à une avant le rendu
import resource
for im in list(bpy.data.images):
    if im.users == 0 and im.type == 'IMAGE': bpy.data.images.remove(im); continue
    if max(im.size) > 2048: k = (2048 if any(n in im.name for n in ('paves', 'bordure')) else 1024) / max(im.size); im.scale(int(im.size[0] * k), int(im.size[1] * k)); im.pack(); im.buffers_free()
dit('textures', len(bpy.data.images), 'mémoire', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'Mo', 'triangles', sum(len(m.polygons) for m in bpy.data.meshes) // 1000, 'k')
[print('      ', m.name, len(m.polygons) // 1000) for m in sorted(bpy.data.meshes, key=lambda m: -len(m.polygons))[:14]] if os.environ.get('BAVARD') else None; print([i.name for i in bpy.data.images][:6] if os.environ.get('BAVARD') else '')
a, b = M.alleger([o.location]); dit('allégé', a // 1000, 'k triangles, puis', b // 1000, 'k')
r = sc.render; r.engine = 'CYCLES'; r.use_simplify = True; sc.cycles.texture_limit_render = '2048'; sc.cycles.samples = int(spp); sc.cycles.use_denoising = True; sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.debug_use_compact_bvh = True; sc.cycles.debug_use_spatial_splits = False; sc.cycles.max_bounces = 5; sc.cycles.sample_clamp_indirect = 5; r.resolution_x = int(larg); r.resolution_y = int(larg) * 3 // 4; r.resolution_percentage = 100; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', .66)); r.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True); dit('rendu')
