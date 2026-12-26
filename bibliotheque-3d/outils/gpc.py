"""Gros plans choisis d'une pièce cuite : python gpc.py fichier.glb x,y,z,lacet,hauteur,distance ... -> ../r/<nom>-gpc.jpg"""
import sys, os, math, bpy
from mathutils import Vector
from PIL import Image
import studio as S, charger
charger.ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = int(os.environ.get('LARG', 640)); f = sys.argv[1]; nom = os.path.basename(f)[:-4]
bpy.ops.wm.read_factory_settings(use_empty=True); o, _ = S.charger(f); S.nettoyer(o); charger.detailler(o); a, b = S.boite(o); c = (a + b) / 2; t = (b - a).length; S.monde(.55); S.reglages(W, W * 3 // 4, int(os.environ.get('SPP', 8)))
S.lampe(c + Vector((-1.2, -1.3, 1.5)) * t, c, t * .8, 60 * t * t, (1, .93, .84)); S.lampe(c + Vector((1.5, -.4, .7)) * t, c, t * .5, 22 * t * t, (.8, .88, 1)); sc = bpy.context.scene; k = bpy.data.cameras.new('c'); k.lens = 50; k.clip_start = .005; k.clip_end = t * 20; q = bpy.data.objects.new('c', k); sc.collection.objects.link(q); sc.camera = q; I = []
for v in sys.argv[2:]:
    x, y, z, la, el, d = map(float, v.split(',')); la, el = math.radians(la), math.radians(el); p = Vector((x, y, z)); q.location = p + Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el))) * d; q.rotation_euler = (p - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'/tmp/c/gpc_{nom}.png'; bpy.ops.render.render(write_still=True); I.append(Image.open(sc.render.filepath).convert('RGB'))
P = Image.new('RGB', (W * 2, W * 3 // 4 * math.ceil(len(I) / 2))); [P.paste(i, (j % 2 * W, j // 2 * (W * 3 // 4))) for j, i in enumerate(I)]; P.save(f'../r/{nom}-gpc.jpg', quality=88); print('gpc', nom)
