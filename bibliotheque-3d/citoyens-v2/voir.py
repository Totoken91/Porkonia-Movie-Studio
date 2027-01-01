"""Planche d'un citoyen : python voir.py nom sortie.png vue[,vue] [action:image] [expression=valeur,...] [largeur] [échantillons] [densité]"""
import bpy, sys, os, json, math, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.dirname(ICI); sys.path[:0] = [ICI, BIB]
import poils as PL, matieres as X; from mathutils import Vector
def charger(nm, dens=1., col=None):
    with bpy.data.libraries.load(f'{BIB}/personnages/{nm}.blend') as (a, b): b.objects = list(a.objects); b.actions = list(a.actions)
    col = col or bpy.context.scene.collection; O = list(b.objects); [col.objects.link(o) for o in O]; O += PL.habiller(O, col, dens); return O, {a.name.split('.')[0]: a for a in b.actions}
def studio(fond='#B9A48C', cx=0, large=1.):
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .56, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    y = np.r_[np.linspace(-4, 4.2, 12), 4.2 + 1.2 * np.sin(np.linspace(0, np.pi / 2, 20))[1:], np.full(6, 5.4)]; z = np.r_[np.zeros(12), 1.2 - 1.2 * np.cos(np.linspace(0, np.pi / 2, 20))[1:], np.linspace(1.3, 9, 6)]; v = np.stack([np.r_[y * 0 - 9, y * 0 + 9], np.r_[y, y], np.r_[z, z]], 1); n = len(y); i = np.arange(n - 1); from formes import objet; objet('fond', v, np.stack([i, i + n, i + n + 1, i + 1], 1), X.M('fond', Base_Color=X.lin(fond), Roughness=.9).m)
    for p, a, t, W, c in (((-1.7, -2.2, 2.5), (0, 0, .85), 1.1, 78, (1, .93, .84)), ((2.4, -1.6, 1.5), (0, 0, .8), 1.8, 22, (.84, .92, 1)), ((1.5, 1.7, 2.3), (0, 0, 1.), .8, 85, (1, .9, .78)), ((-1.8, 1.5, 1.6), (0, 0, 1.), .7, 35, (.8, .88, 1))): l = bpy.data.lights.new('l', 'AREA'); l.size = t * large; l.energy = W; l.color = c; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
VUES = {'jupe': ((-.7, -2.2, .5), (0, 0, .42), 85, 1.), 'bouche': ((-.5, -1.3, 1.12), (0, -.3, 1.02), 100, 1.), 'aisselle': ((-.45, -1.1, .72), (-.21, -.05, .68), 170, 1.), 'pied': ((-.95, -3.55, .95), (-.0, 0, .84), 60, 1.25), 'dos': ((1.3, 3.4, 1.1), (0, 0, .84), 60, 1.25), 'visage': ((-.48, -2.0, 1.24), (.0, -.06, 1.19), 66, 1.), 'face': ((0, -2.0, 1.2), (.0, -.06, 1.19), 66, 1.), 'profil': ((-2.2, -1.1, 1.2), (0, -.05, 1.15), 74, 1.), 'macro': ((-.30, -.95, 1.22), (.01, -.2, 1.13), 100, 1.), 'habit': ((-.35, -1.25, .85), (.04, -.15, .68), 75, 1.), 'pieds': ((-.5, -1.2, .45), (0, -.03, .12), 80, .8)}
def photo(sortie, vue, W=600, spp=24, ech=1.):
    s = bpy.context.scene; p, a, f, r = VUES[vue]; p, a = Vector(p) * ech, Vector(a) * ech; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); c.location = p; c.rotation_euler = (a - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = f; c.data.sensor_fit = 'VERTICAL' if r > 1 else 'AUTO'; c.data.sensor_height = 36; s.camera = c
    s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 12; s.render.resolution_x = W; s.render.resolution_y = int(W * r); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .55; s.cycles_curves.shape = 'RIBBONS'; s.render.filepath = os.path.abspath(sortie); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    a = sys.argv[1:] + [''] * 8; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 25; O, A = charger(a[0], float(a[7] or 1)); studio(); arm = next(o for o in O if o.type == 'ARMATURE')
    if a[3]: n, i = a[3].split(':'); arm.animation_data_create(); arm.animation_data.action = A[n]; arm.animation_data.action_slot = A[n].slots[0]; bpy.context.scene.frame_set(int(i))
    for e in filter(None, a[4].split(',')):
        k, v = e.split('=')
        for o in O:
            if o.type == 'MESH' and o.data.shape_keys and k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value = float(v)
    for q in a[2].split(','): photo(a[1].replace('.png', f'_{q}.png'), q, int(a[5] or 600), int(a[6] or 24), arm.data.bones['tete'].head_local.z / .903)
