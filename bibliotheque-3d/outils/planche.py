"""Planche de contrôle : python planche.py sortie.png colonnes pas largeur hauteur échantillons [face=cible_y,distance] fichier.glb:action:image:lacet:clefs ..."""
import sys, bpy, math, studio as S
from mathutils import Vector
sortie, col, pas, W, H, spp = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), *map(int, sys.argv[4:7]); reste = sys.argv[7:]; opt = {}
while reste and '=' in reste[0].split('/')[0]: k, x = reste.pop(0).split('=', 1); opt[k] = [float(z) for z in x.split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); S.monde(); S.reglages(W, H, spp); lig = math.ceil(len(reste) / col); prof = opt.get('prof', [pas * 1.5])[0]
for n, a in enumerate(reste):
    p, act, im, lac, cl = (a.split(':') + [''] * 5)[:5]; ob, ac = S.charger(p); S.nettoyer(ob); S.jouer(ob, ac, act, int(im or 1)); c, l = n % col, n // col
    e = bpy.data.objects.new('place', None); bpy.context.scene.collection.objects.link(e); e.location = ((c - (min(col, len(reste) - l * col) - 1) / 2) * pas, l * prof, l * opt.get('gradin', [0])[0]); e.rotation_euler[2] = math.radians(float(lac or 0)); e.scale = [opt.get('ech', [1])[0]] * 3
    for o in ob:
        if o.parent is None: o.parent = e
        if o.type == 'MESH' and o.data.shape_keys:
            for k in cl.split(','):
                if k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value = 1
S.peau_vivante(); L = pas * col; m = opt.get('vise', [0.8])[0]; d = opt.get('dist', [L * 1.25])[0]; h = opt.get('cam', [m + 0.3])[0]; q = (d / 5) ** 2; ce = (0, prof * (lig - 1) / 2, m)
S.lampe((-0.45 * d, -0.8 * d, 0.8 * d + m), ce, 0.4 * d, 330 * q); S.lampe((0.8 * d, -0.4 * d, 0.45 * d + m), ce, 0.4 * d, 110 * q, (1, .86, .76)); S.lampe((0, 0.8 * d + prof * lig, 0.7 * d + m), ce, 0.4 * d, 260 * q, (.8, .9, 1))
bpy.ops.mesh.primitive_plane_add(size=400); k = bpy.data.materials.new('sol'); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .40, .42, 1); k.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .45; bpy.context.object.data.materials.append(k)
c = bpy.data.cameras.new('c'); c.lens = opt.get('foc', [45])[0]; co = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(co); co.location = (opt.get('camx', [0])[0], -d, h); co.rotation_euler = (Vector(ce) - co.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = co
bpy.context.scene.render.filepath = sortie; bpy.ops.render.render(write_still=True)
