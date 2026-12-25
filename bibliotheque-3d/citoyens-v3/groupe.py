"""Photos d'un lot à la taverne. python groupe.py lot(2|3) dossier_des_blend dossier_images vues(ensemble,cuisinier,pepe...) [largeur] [échantillons]"""
import sys, os, math
LOT, D, OUT, VUES, W, N = (sys.argv[1:] + ['960', '48'][len(sys.argv) - 5:])[:6]; ICI = os.path.dirname(os.path.abspath(__file__)); O = ICI + '/../outils/taverne.py'; src = open(O, encoding='utf-8').read(); i, j = src.index('# --- les tables'), src.index('# --- la lumière')
t = src[i:j].split('# --- le monde')[0].replace('table(1.55, -.35, 6', 'table(2.75, 1.9, 14'); t = '\n'.join(l for l in t.split('\n') if not l.startswith('table(-1.75')); src = src[:i] + t + '\n' + src[j:].rsplit('s.frame_set', 1)[0]
sys.argv = [O, 'x', 'large', W, N, '18']; g = {'__file__': O, '__name__': 'taverne'}; exec(compile(src, O, 'exec'), g)
import bpy; from mathutils import Vector; sys.path.insert(0, ICI); import bouge, importlib; JEU = importlib.import_module('joue' + LOT)
s, cam = g['s'], g['o']
PLACES, C = {      # par lot : (place, direction, instant) de chacun ; caméras (position, visée, focale)
 '2': (dict(cuisinier=((-.98, -.22, 0), 8, .95), pepe=((.03, -.50, 0), -24, .5), punk=((1.08, -.15, 0), -14, .7)),
       dict(ensemble=((.05, -4.25, 1.35), (.05, 0, 1.00), 39), cuisinier=((-1.02, -2.75, 1.25), (-.95, -.25, 1.00), 48), pepe=((-.75, -2.85, 1.10), (-.09, -.75, .74), 50), punk=((.92, -2.95, 1.45), (1.06, -.2, 1.22), 46))),
 '3': (dict(enfant=((.33, -.55, 0), -2, .5), chevelue=((-1.12, -.15, 0), 8, .7), notable=((1.16, -.10, 0), -10, .7)),
       dict(ensemble=((.05, -4.25, 1.35), (.05, 0, .97), 38), enfant=((.13, -2.68, .95), (.33, -.58, .60), 62), chevelue=((-.88, -3.05, 1.25), (-.88, -.2, .84), 44), notable=((1.03, -3.05, 1.45), (1.13, -.15, 1.02), 42)))}[LOT]
ACT = {}
for n, (ou, lac, t0) in PLACES.items(): A = bouge.charger(f'{D}/{n}.blend'); A.poser(A.jouer([getattr(JEU, n)(t0 - .8 + k * .08, ou=ou, lacet=lac) for k in range(11)], .08)[-1]); ACT[n] = A
g['lampe']((-1.2, -2.6, 2.3), 70, (1, .86, .72), typ='AREA', vers=(0, 0, 1.0), taille=1.4); g['lampe']((.2, 2.6, 2.4), 60, (1, .75, .5), typ='AREA', vers=(0, .5, 1.4), taille=.7)
s.render.resolution_y = int(W) * 3 // 4; s.render.use_persistent_data = True; cam.data.dof.aperture_fstop = 5; s.cycles.max_bounces = 6; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FILS', 4)); os.makedirs(OUT, exist_ok=True)
for v in VUES.split(','):
    for n, A in ACT.items():
        for o in A.a.children_recursive: o.hide_render = v not in ('ensemble', n)      # un portrait se fait seul
    p, q, f = C[v]; p, q = Vector(p), Vector(q); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (q - p).length - .15; s.render.filepath = os.path.abspath(f'{OUT}/{v}.png'); bpy.ops.render.render(write_still=True)
