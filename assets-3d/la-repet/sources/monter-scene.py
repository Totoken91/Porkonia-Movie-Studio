"""Le groupe de Biscuit joue dans le garage : 4:3, 25 images/s, boucle de 9,6 s avec le son.

  blender -b -P sources/monter-scene.py -- image.png                une image
  blender -b -P sources/monter-scene.py -- film.mp4                 la boucle entière, avec le son
  blender -b -P sources/monter-scene.py -- image.png scene.blend    garde aussi la scène, à ouvrir et modifier

Options : --plan large|biscuit|batteur|chanteur|bassiste, --instrument electrique|folk|clavier, --image N, --qualite N.
(python3 marche aussi à la place de blender, avec le module bpy.)
"""
import argparse, os, sys
import bpy
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, '..')
p = argparse.ArgumentParser(); p.add_argument('sortie'); p.add_argument('blend', nargs='?'); p.add_argument('--plan', default='large'); p.add_argument('--instrument', default='electrique')
p.add_argument('--image', type=int, default=15); p.add_argument('--qualite', type=int, default=32); p.add_argument('--largeur', type=int, default=960); p.add_argument('--debut', type=int, default=0); p.add_argument('--fin', type=int, default=239)
A = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 25; s.frame_start, s.frame_end = A.debut, A.fin

def poser(chemin, x=0, y=0, z=0, rz=0, ech=1):
    """Importe un .glb sous un repère vide : c'est lui qu'on déplace, l'animation n'est pas touchée."""
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(R, chemin + '.glb')); neufs = [o for o in bpy.data.objects if o not in avant]
    e = bpy.data.objects.new(os.path.basename(chemin), None); s.collection.objects.link(e)
    for o in neufs:
        if o.name.startswith('Icosphere'): o.hide_render = o.hide_viewport = True
        if o.parent is None: o.parent = e
    e.location, e.rotation_euler, e.scale = (x, y, z), (0, 0, rz), (ech,) * 3; return e

def lampe(x, y, z, vers, watts, couleur, taille=1.4):
    l = bpy.data.objects.new('lampe', bpy.data.lights.new('lampe', 'AREA')); l.data.energy, l.data.color, l.data.size = watts, couleur, taille
    l.location = (x, y, z); l.rotation_euler = (Vector(vers) - l.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)

def ombre(x, y, rx, ry, rz=0, force=.85):
    """Le garage est déjà éclairé, il ne reçoit pas d'ombre : on pose une tache douce sous chaque objet."""
    bpy.ops.mesh.primitive_plane_add(size=2, location=(x, y, .056), rotation=(0, 0, rz)); o = bpy.context.object; o.scale = (rx, ry, 1); o.name = 'ombre'; o.visible_shadow = False
    m = bpy.data.materials.new('ombre'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    c, g, q, k = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexGradient'), n.new('ShaderNodeMapping'), n.new('ShaderNodeMapRange'); g.gradient_type = 'SPHERICAL'
    q.inputs['Location'].default_value = (-1, -1, 0); q.inputs['Scale'].default_value = (2, 2, 1)
    k.interpolation_type = 'SMOOTHSTEP'; k.inputs['From Max'].default_value = .40; k.inputs['To Max'].default_value = force
    noir, vide, mix, out = n.new('ShaderNodeEmission'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'), n.new('ShaderNodeOutputMaterial'); noir.inputs[0].default_value = (.012, .008, .014, 1)
    l.new(c.outputs['UV'], q.inputs[0]); l.new(q.outputs[0], g.inputs[0]); l.new(g.outputs[1], k.inputs['Value']); l.new(k.outputs[0], mix.inputs[0]); l.new(vide.outputs[0], mix.inputs[1]); l.new(noir.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], out.inputs[0]); o.data.materials.append(m)

poser('modeles/garage')
poser('animations/' + {'electrique': 'biscuit-guitare-electrique', 'folk': 'biscuit-guitare-folk', 'clavier': 'biscuit-clavier'}[A.instrument], -2.45, -.75, rz=.12)
poser('animations/batteur-batterie', 1.35, 2.05); poser('animations/chanteur-micro', .35, -2.05, rz=-.02); poser('animations/bassiste-basse', 3.75, -.75, rz=-.22)
ombre(-2.45, -.85, 1.95, 1.55, .12); ombre(.35, -2.15, 1.95, 1.55); ombre(.45, -2.95, .55, .45); ombre(3.75, -.85, 1.95, 1.55, -.22); ombre(1.30, 1.35, 3.4, 2.4, 0, .8)
if A.instrument == 'clavier': ombre(-2.3, -1.95, 1.6, .75, .12, .5)
lampe(-3, -6.5, 6.5, (-1.5, -1, 1.5), 620, (1, .86, .70)); lampe(5.5, -5, 5.5, (2.5, 0, 1.5), 460, (1, .66, .42)); lampe(0, 5.2, 6.8, (.6, 0, 2), 520, (.55, .62, 1)); lampe(1.3, -1.5, 7, (1.35, 2.6, 3), 260, (1, .88, .75))
w = bpy.data.worlds.new('fond'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.13, .12, .15, 1)

PLANS = {'large': ((-.6, -12.2, 3.9), (.6, 0, 1.95), 34), 'biscuit': ((-3.6, -6.6, 2.5), (-1.95, -.8, 1.75), 42), 'batteur': ((-1.7, -2.7, 5.5), (1.25, 2.55, 2.65), 32), 'chanteur': ((-1.1, -7.3, 1.75), (.5, -2.0, 1.85), 40), 'bassiste': ((5.9, -6.4, 1.9), (4.1, -.8, 1.75), 42)}
pos, vers, foc = PLANS[A.plan]; cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); s.collection.objects.link(cam); s.camera = cam
cam.location = pos; cam.rotation_euler = (Vector(vers) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = foc

ed = s.sequence_editor_create(); pistes = ed.strips if hasattr(ed, 'strips') else ed.sequences
son = pistes.new_sound('groupe', os.path.join(R, 'boucle-audio', 'groupe.wav'), 1, 0); s.render.use_sequencer = False
r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = A.largeur, A.largeur * 3 // 4; s.cycles.samples = A.qualite; s.cycles.use_denoising = True; r.use_persistent_data = True; s.cycles.transparent_max_bounces = 12
s.view_settings.view_transform = 'Standard'        # le garage est déjà éclairé et étalonné
s.frame_set(A.image)
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend))
r.filepath = os.path.abspath(A.sortie)
if A.sortie.endswith('.mp4'):
    if hasattr(r.image_settings, 'media_type'): r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.audio_codec = 'AAC'; r.ffmpeg.audio_bitrate = 192
    bpy.ops.render.render(animation=True)
else: bpy.ops.render.render(write_still=True)
