"""Gros plans choisis : python gp.py nom x,y,z,lacet,hauteur,distance ...  (procédural) -> ../r/<nom>-gp.jpg"""
import sys, os, math, bpy, numpy as np
from mathutils import Vector
from PIL import Image
import studio as S, serie as Z, atelier as A
nom = sys.argv[1]; LI = Z.liste(); Z.FIN = Z.REGLAGES.get(nom, {}).get('fin', 1.0); A.neuf(7); LI[nom][0](); objs = list(A.PIECES); bpy.context.view_layer.update(); a, b = S.boite(objs); c = (a + b) / 2; t = (b - a).length; W = int(os.environ.get('LARG', 640)); S.monde(.55); S.reglages(W, W * 3 // 4, int(os.environ.get('SPP', 8)))
S.lampe(c + Vector((-1.2, -1.3, 1.5)) * t, c, t * .8, 60 * t * t, (1, .93, .84)); S.lampe(c + Vector((1.5, -.4, .7)) * t, c, t * .5, 22 * t * t, (.8, .88, 1)); S.lampe(c + Vector((.3, 1.5, 1.2)) * t, c, t * .4, 40 * t * t); sc = bpy.context.scene; k = bpy.data.cameras.new('c'); k.lens = 50; k.clip_start = .005; q = bpy.data.objects.new('c', k); sc.collection.objects.link(q); sc.camera = q; ims = []
for v in sys.argv[2:]:
    x, y, z, la, el, d = map(float, v.split(',')); la, el = math.radians(la), math.radians(el); p = Vector((x, y, z)); o = p + Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el))) * d; q.location = o; q.rotation_euler = (p - o).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'/tmp/c/gp_{nom}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(sc.render.filepath).convert('RGB'))
n = math.ceil(len(ims) / 2); P = Image.new('RGB', (W * 2, W * 3 // 4 * n)); [P.paste(i, (j % 2 * W, j // 2 * (W * 3 // 4))) for j, i in enumerate(ims)]; P.save(f'../r/{nom}-gp.jpg', quality=88); print('gp', nom)
