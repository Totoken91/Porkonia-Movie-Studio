"""Contrôle d'un modèle encore procédural, sans cuisson. python vite.py sortie nom...
Contrôle d'un modèle : vue entière et trois très gros plans, dans une seule image. python revue.py sortie_dossier fichier.glb...     -> sortie_dossier/<nom>.jpg"""
import sys, os, math, bpy, numpy as np
from mathutils import Vector
from PIL import Image
import studio as S, charger, serie as Z, atelier as A; LI = Z.liste(); POLIR = bool(os.environ.get('POLIR'))
charger.ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = int(os.environ.get('LARG', 720)); SPP = int(os.environ.get('SPP', 12))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for f in sys.argv[2:]:
    nom = f; Z.FIN = Z.REGLAGES.get(nom, {}).get('fin', 1.0); A.neuf(7); LI[nom][0](); POLIR and Z.polir(); objs = list(A.PIECES); print(nom, sum(len(o.data.loops) - 2 * len(o.data.polygons) for o in objs), 'triangles', len(objs), 'pièces', flush=True); bpy.context.view_layer.update(); a, b = S.boite(objs); c = (a + b) / 2; t = (b - a).length; S.monde(.55); S.reglages(W, W * 3 // 4, SPP)
    S.lampe(c + Vector((-1.2, -1.3, 1.5)) * t, c, t * .8, 60 * t * t, (1, .93, .84)); S.lampe(c + Vector((1.5, -.4, .7)) * t, c, t * .5, 22 * t * t, (.8, .88, 1)); S.lampe(c + Vector((.3, 1.5, 1.2)) * t, c, t * .4, 40 * t * t); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); r = np.random.default_rng(len(nom) * 13 + ord(nom[0]))
    k = bpy.data.cameras.new('c'); k.lens = 55; k.clip_start = t * 1e-3; k.clip_end = t * 20; q = bpy.data.objects.new('c', k); sc.collection.objects.link(q); sc.camera = q; im = Image.new('RGB', (W * 2, W * 3 // 2))
    def vue(i, p, o): q.location = o; q.rotation_euler = (p - o).to_track_quat('-Z', 'Y').to_euler(); p_ = f'/tmp/c/rv_{nom}.png'; sc.render.filepath = p_; bpy.ops.render.render(write_still=True); im.paste(Image.open(p_).convert('RGB'), (i % 2 * W, i // 2 * (W * 3 // 4)))
    di = lambda la, el: Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el)))
    EL = float(os.environ.get('EL', 20)); EL < 0 and S.lampe(c + Vector((-.8, -.9, -1.5)) * t, c, t * .8, 60 * t * t); vue(0, c, c + di(math.radians(28), math.radians(EL)) * t * 1.75); pres = float(os.environ.get('PRES', max(.10, min(.22 * t, 1.2)))); n = 0
    for _ in range(300):
        la, el = r.uniform(-.7, .7), r.uniform(.05, .8) * (1 if EL > 0 else -1); d = di(la, el); cible = c + Vector([r.uniform(-.45, .45) * (b - a)[j] for j in range(3)]); ok, p, no, *_ = sc.ray_cast(dg, cible + d * t * 2, -d)
        if not ok or no.dot(d) < .35: continue
        ok2, p2, *_ = sc.ray_cast(dg, p + d * pres, -d)
        n += 1; vue(n, p, p + d * pres)
        if n == 3: break
    im.save(f'{out}/{nom}.jpg', quality=88); print('vu', nom, flush=True)
