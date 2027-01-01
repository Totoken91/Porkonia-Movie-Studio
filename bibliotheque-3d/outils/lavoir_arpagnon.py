"""Le passage du lavoir d'Arpagnon, monté avec la bibliothèque (la place est dans place_arpagnon.py).
python lavoir_arpagnon.py image.png [largeur] [échantillons] [image du film]
Décor à la vraie taille ; les cochons (1,30 m) sont posés agrandis 1,3 fois, à taille humaine."""
import sys, os, math, random, bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get('BIB') or os.path.join(ICI, '..')); import charger as B
sortie, larg, spp, img = (sys.argv[1:] + ['960', '48', '18'][len(sys.argv) - 2:])[:4]; plan = 'lavoir'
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


lavoir()
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -1.6)); m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.10, .095, .08, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(m)
# --- un matin de marché : soleil bas voilé, ciel clair, la lumière chaude sous la halle
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(co.outputs['Generated'], se.inputs[0]); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.4; no.inputs['Detail'].default_value = 7; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .0; ra.color_ramp.elements[0].color = (.80, .74, .66, 1); ra.color_ramp.elements[1].position = .55; ra.color_ramp.elements[1].color = (.26, .42, .70, 1); t.links.new(se.outputs[2], ra.inputs[0]); nu = t.nodes.new('ShaderNodeMapRange'); nu.interpolation_type = 'SMOOTHSTEP'; nu.inputs[1].default_value = .46; nu.inputs[2].default_value = .66; t.links.new(no.outputs[0], nu.inputs[0]); mi = t.nodes.new('ShaderNodeMix'); mi.data_type = 'RGBA'; t.links.new(nu.outputs[0], mi.inputs[0]); t.links.new(ra.outputs[0], mi.inputs[6]); mi.inputs[7].default_value = (.86, .84, .82, 1); t.links.new(mi.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .95
l = bpy.data.lights.new('soleil', 'SUN'); l.energy = 3.4; l.angle = .035; l.color = (1, .86, .68); o = bpy.data.objects.new('soleil', l); s.collection.objects.link(o); o.rotation_euler = (math.radians(56), 0, math.radians(-70))
PLANS = {'lavoir': ((-7.6, .1, 1.85), (3.6, .75, .85), 27)}
p, v, f = PLANS[plan]; c = bpy.data.cameras.new('c'); c.lens = f; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; c.clip_end = 600
s.render.use_simplify = True; s.cycles.texture_limit_render = '2048'; s.render.engine = 'CYCLES'; s.cycles.samples = int(spp); s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 6; s.render.use_persistent_data = False; s.render.resolution_x = int(larg); s.render.resolution_y = int(larg) * 3 // 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .15; s.frame_set(int(img)); s.render.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True)
