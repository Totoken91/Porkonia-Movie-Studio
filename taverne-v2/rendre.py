"""python rendre.py scene.blend|scene.py image.png plan [largeur] [échantillons] [fils]
Plusieurs plans d'un coup : plan,plan ; « image.png » devient image-plan.png."""
import sys, os, math, bpy
from mathutils import Vector
f, out, plan, larg, spp, fils = (sys.argv[1:] + ['960', '48', '4'][len(sys.argv) - 4:])[:6]
if f.endswith('.py'): import runpy; runpy.run_path(f, run_name='scene')
else: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f))
s = bpy.context.scene
PLANS = {'coin': ((-.35, -1.15, 1.45), (2.1, 3.2, .98), 24, 0), 'feu': ((.95, 1.55, 1.15), (1.72, 3.5, .95), 24, 5.6), 'table': ((.35, -.25, 1.22), (1.45, .95, .62), 30, 4), 'fut': ((2.86, 2.45, 1.10), (3.27, 4.1, .74), 26, 5.6), 'fenetre': ((1.95, .75, 1.32), (3.75, 2.15, .92), 26, 5.6), 'poutre': ((-.55, .95, 1.35), (.75, 2.6, 1.72), 27, 5.6), 'sol': ((-.45, -.35, .62), (.55, .75, .02), 28, 4)}
def cadrer(plan):
    if 'vue-' + plan in bpy.data.objects: s.camera = bpy.data.objects['vue-' + plan]; return      # une caméra de la scène
    p, v, l, d = PLANS[plan]; c = bpy.data.cameras.new('c'); c.lens = l; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    if d: c.dof.use_dof = True; c.dof.focus_distance = (Vector(v) - Vector(p)).length; c.dof.aperture_fstop = d
s.render.engine = 'CYCLES'; s.cycles.samples = int(spp); s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 7; s.cycles.transmission_bounces = 7; s.cycles.transparent_max_bounces = 10; s.cycles.sample_clamp_indirect = 4; s.cycles.volume_step_rate = 1; s.cycles.use_light_tree = True
s.render.use_simplify = True; s.cycles.texture_limit_render = os.environ.get('TEX', '2048'); s.render.resolution_x = int(larg); s.render.resolution_y = int(larg) * 3 // 4; s.render.threads_mode = 'FIXED'; s.render.threads = int(fils)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = float(os.environ.get('EXPO', '.5'))
plans = plan.split(','); s.render.use_persistent_data = False      # garder la scène en mémoire d'un plan à l'autre dépasse 15 Go
for x in plans: cadrer(x); s.render.filepath = os.path.abspath(out if len(plans) == 1 else out.replace('.', f'-{x}.')); bpy.ops.render.render(write_still=True)
