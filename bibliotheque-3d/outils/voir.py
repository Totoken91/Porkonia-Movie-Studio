"""Un essai rapide : des pièces posées en rang au soleil. python voir.py out.png bib largeur spp nom,x,y,z,lacet ... @ px,py,pz,vx,vy,vz,focale"""
import sys, bpy, math, os
from mathutils import Vector
out, bib, w, spp = sys.argv[1:5]; i = sys.argv.index('@'); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
import glob
for a in sys.argv[5:i]:
    n, *v = a.split(','); x, y, z, l = (list(map(float, v)) + [0] * 4)[:4]; av = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(f'{bib}/*/{n}.glb')[0]); r = bpy.data.objects.new('r', None); s.collection.objects.link(r)
    for o in set(bpy.data.objects) - av - {r}:
        if o.parent is None: o.parent = r
    r.location = (x, y, z); r.rotation_euler = (0, 0, math.radians(l))
p = list(map(float, sys.argv[i + 1].split(','))); c = bpy.data.cameras.new('c'); c.lens = p[6]; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); o.location = p[:3]; o.rotation_euler = (Vector(p[3:6]) - Vector(p[:3])).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .03; l.color = (1, .93, .82); o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = (math.radians(50), 0, math.radians(-38)); W = bpy.data.worlds.new('w'); s.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.62, .72, .88, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .75
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.06)); m = bpy.data.materials.new('sol'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.22, .21, .20, 1); bpy.context.object.data.materials.append(m)
s.render.engine = 'CYCLES'; s.cycles.samples = int(spp); s.cycles.use_denoising = True; s.render.resolution_x = int(w); s.render.resolution_y = int(w) * 3 // 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
