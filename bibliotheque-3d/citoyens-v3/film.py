"""Petit film d'essai à la taverne, animé toutes les deux images (12,5 poses par seconde).
python film.py dossier_des_blend dossier_images [n° de départ] [un sur N] [largeur] [échantillons]     images : NNNN.png"""
import sys, os, math
D, OUT, K0, KN, W, N = (sys.argv[1:] + ['0', '1', '768', '12'][len(sys.argv) - 3:])[:6]; K0, KN = int(K0), int(KN); ICI = os.path.dirname(os.path.abspath(__file__)); O = ICI + '/../outils/taverne.py'; src = open(O, encoding='utf-8').read(); i, j = src.index('# --- les tables'), src.index('# --- la lumière')
t = src[i:j].split('# --- le monde')[0].replace('table(1.55, -.35, 6', 'table(2.75, 1.9, 14'); t = '\n'.join(l for l in t.split('\n') if not l.startswith('table(-1.75')); src = src[:i] + t + '\n' + src[j:].rsplit('s.frame_set', 1)[0]
sys.argv = [O, 'x', 'large', W, N, '18']; g = {'__file__': O, '__name__': 'taverne'}; exec(compile(src, O, 'exec'), g)
import bpy; from mathutils import Vector; sys.path.insert(0, ICI); import bouge, joue
s, cam, B = g['s'], g['o'], g['B']; dt = .08; lis = joue.lis
BAR = (-.52, .84); B.poser('tonneau', (*BAR, 0)); G, SV, CH = (bouge.charger(f'{D}/{n}_objets.blend') for n in ("garde", "serveur", "chanteuse"))
GP, CP = dict(ou=(1.18, -.50, 0), lacet=-12), dict(ou=(*BAR, .78), lacet=-3)
def suivi(t): x = 2.9 - 2.75 * (t - 1.0); return max(min(x, 9), -9)      # où en est le serveur dans le plan large
def oeil(t): return 0 if t < 1.35 else max(-40, 40 - 80 * lis(1.45, 2.7, t)) if t < 3.6 else -40
PLANS = [      # durée ; poses du garde, du serveur, de la chanteuse ; caméra (position, visée, focale) selon t
 (4.4, lambda t: joue.garde_objets(t, **GP, regard=(oeil(t), -4), suit=-24 * lis(2.1, 3.0, t), tape=1 - lis(1.3, 1.6, t), soupcon=lis(2.9, 3.4, t)), lambda t: joue.serveur_objets(t, ou=(suivi(t), .26, 0)), lambda t: joue.chanteuse_objets(t, **CP), lambda t: ((.05, -4.15, 1.35), (.09, 0, 1.13), 33)),
 (3.0, None, None, lambda t: joue.chanteuse_objets(t + 4.4, **CP, note=lis(1.0, 1.5, t)), lambda t: ((-.28 - .08 * t / 3, -1.49 + .22 * t / 3, 1.66), (-.46, .71, 1.72 + .05 * lis(1, 1.5, t)), 36 + 2 * t / 3)),
 (2.2, None, lambda t: joue.serveur_objets(t + .3, ou=(1.5 - 1.3 * t, -.35, 0), regard=(60, -4)), lambda t: joue.chanteuse_objets(t + 7.4, **CP, note=1 - lis(.6, 1.1, t)), lambda t: ((.62 - 1.3 * t, -2.85, 1.42), (1.10 - 1.3 * t, -.35, 1.44), 34)),
 (3.0, lambda t: joue.garde_objets(t + .5, **GP, regard=(-34 + 46 * lis(.9, 1.15, t), -5), suit=-16 + 22 * lis(.85, 1.25, t), soupcon=lis(1.3, 1.7, t), tape=1 - lis(.9, 1.2, t) * (1 - lis(1.9, 2.2, t))), None, lambda t: joue.chanteuse_objets(t + 9.6, **CP), lambda t: ((1.22 + .02 * t, -2.62 + .12 * t, 1.30), (1.20, -.45, 1.18), 38 + t))]
g['lampe']((-1.2, -2.6, 2.3), 70, (1, .86, .72), typ='AREA', vers=(0, 0, 1.1), taille=1.4); g['lampe']((.2, 2.6, 2.4), 60, (1, .75, .5), typ='AREA', vers=(0, .5, 1.4), taille=.7)
s.render.resolution_y = int(W) * 3 // 4; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .04; s.render.use_persistent_data = True; s.render.image_settings.compression = 15; cam.data.dof.aperture_fstop = 5; s.cycles.max_bounces = 6; s.render.threads_mode = 'FIXED'; s.render.threads = max(1, 4 // KN)
os.makedirs(OUT, exist_ok=True); num = 0
for d, *F, c in PLANS:
    n = round(d / dt); P = []
    for A, f in zip((G, SV, CH), F):
        for o in A.a.children_recursive: o.hide_render = f is None
        P.append(None if f is None else (lambda pre: A.jouer([f(-.8 + i * dt) for i in range(pre)] + [f(i * dt) for i in range(n)], dt)[pre:])(10))
    for i in range(n):
        q = f'{OUT}/{num:04d}.png'; num += 1
        if (num - 1) % KN != K0 or os.path.exists(q) or ('SEULES' in os.environ and str(num - 1) not in os.environ['SEULES'].split(',')): continue
        for A, p in zip((G, SV, CH), P):
            if p: A.poser(p[i])
        p, v, f = c(i * dt); p, v = Vector(p), Vector(v); cam.location = p; cam.rotation_euler = (v - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (v - p).length - .15; s.cycles.seed = num; s.render.filepath = os.path.abspath(q); bpy.ops.render.render(write_still=True)
print('images', num)
