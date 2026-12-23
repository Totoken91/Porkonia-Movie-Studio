"""Monte le garage et le groupe de Biscuit dans Blender, au format 4:3.

  blender -b -P sources/monter-scene.py -- sortie.png [scene.blend]
  (ou : python3 sources/monter-scene.py -- sortie.png [scene.blend] avec le module bpy)
"""
import bpy, os, sys
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(ICI, '..', 'modeles')
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['scene.png']

def poser(nom, x=0, y=0, z=0, rz=0, ech=1, rx=0):
    """Importe un modèle sous un repère vide, posé en mètres Blender (z vers le haut)."""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MOD, nom + '.glb'))
    neufs = [o for o in bpy.data.objects if o not in avant]
    for o in neufs:
        if o.name.startswith('Icosphere'): o.hide_render = True
    e = bpy.data.objects.new(nom, None); bpy.context.collection.objects.link(e)
    for o in neufs:
        if o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (rx, 0, rz); e.scale = (ech,) * 3
    return e

def lampe(x, y, z, vers, puissance, couleur, taille=1.2):
    l = bpy.data.objects.new('lampe', bpy.data.lights.new('lampe', 'AREA')); l.data.energy = puissance; l.data.color = couleur; l.data.size = taille
    l.location = (x, y, z); l.rotation_euler = (Vector(vers) - l.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(l)

bpy.ops.wm.read_factory_settings(use_empty=True)
poser('garage')
poser('batterie', 1.30, 1.75, .39)
poser('biscuit-batteur', 1.30, 3.45, 3.05, ech=.80)
for nom, x, y, c in (('biscuit', -1.75, -1.45, ('violet', 'orange')), ('biscuit-bassiste', 4.15, -.75, ('bleu', 'orange')), ('biscuit-chanteur', -4.8, -.15, ('vert', 'violet'))):
    for i, k in enumerate(c): poser('cassette-' + k, x, y, .17 + .32 * i, rx=-1.5708)   # il est assis sur ses cassettes
    poser(nom, x, y, 1.62, rz=-.10 if x > 0 else .10)
lampe(-3, -6, 7, (-1.5, -1, 1.5), 700, (1, .86, .70)); lampe(5, -5, 6, (3, 0, 1.5), 520, (1, .62, .36)); lampe(0, 5, 6.5, (0, 0, 1.5), 420, (.55, .60, 1))

s = bpy.context.scene
w = bpy.data.worlds.new('fond'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .09, .12, 1)
cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); bpy.context.collection.objects.link(cam); s.camera = cam
cam.location = (-.6, -11.2, 3.1); cam.rotation_euler = (Vector((.0, 0, 2.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 32
s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.render.resolution_x, s.render.resolution_y = 960, 720
s.view_settings.view_transform = 'Standard'   # le garage est déjà éclairé et étalonné
s.render.filepath = os.path.abspath(A[0])
if len(A) > 1: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[1]))
bpy.ops.render.render(write_still=True)
