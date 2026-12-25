"""Photos des figures historiques à la taverne, sans filtre. python photos_historiques.py dossier_des_blend dossier_images vues(ensemble,kenny,fatbass,martin,kevin ; ajouter _objets pour la version qui tient ses objets) [largeur] [échantillons]"""
import sys, os
D, OUT, VUES, W, N = (sys.argv[1:] + ['960', '48'][len(sys.argv) - 4:])[:5]; ICI = os.path.dirname(os.path.abspath(__file__)); O = ICI + '/../outils/taverne.py'; src = open(O, encoding='utf-8').read(); i, j = src.index('# --- les tables'), src.index('# --- la lumière')
t = src[i:j].split('# --- le monde')[0].replace('table(1.55, -.35, 6', 'table(2.75, 1.9, 14'); t = '\n'.join(l for l in t.split('\n') if not l.startswith('table(-1.75')); src = src[:i] + t + '\n' + src[j:].rsplit('s.frame_set', 1)[0]
sys.argv = [O, 'x', 'large', W, N, '18']; g = {'__file__': O, '__name__': 'taverne'}; exec(compile(src, O, 'exec'), g)
import bpy; from mathutils import Vector; sys.path.insert(0, ICI); import bouge, joue_historiques as JEU, joue_ranga as RANGA; from ranga_mesures import BOYZ
s, cam = g['s'], g['o']
PLACES = dict(kenny=((-1.22, -.30, 0), 10, .5), fatbass=((-.10, -.25, 0), 0, .5), martin=((1.30, -.20, 0), -8, .55), kevin=((-.10, -.25, 0), 0, .5))      # place, direction, instant
ENSEMBLE = dict(kenny=-1.64, kevin=-.80, fatbass=.33, martin=1.44)      # où chacun se tient sur la photo de groupe
C = dict(ensemble=((.02, -4.45, 1.35), (.02, 0, .93), 34), kenny=((-1.10, -3.05, 1.20), (-1.20, -.35, .72), 44), fatbass=((-.25, -3.35, 1.30), (-.12, -.25, .80), 45), martin=((1.18, -3.45, 1.35), (1.28, -.2, .89), 43), kevin=((-.22, -3.20, 1.22), (-.10, -.25, .76), 48))      # caméra : position, visée, focale
# les Ranga Boyz : chacun seul, au repos (ranga_rose, ..., kevin_scene), ou « boyz », la pose finale à sept
HAUT = dict(ranga_rose=1.81, ranga_bleu=1.50, ranga_canard=1.86, ranga_violet=1.18, ranga_rouge=1.60, ranga_nacre=1.66, kevin_scene=1.51); FORMATION = dict(ranga_rouge=(-1.42, .0), ranga_canard=(-.52, .02), ranga_rose=(.36, .02), ranga_nacre=(.78, -.72), ranga_violet=(-.86, -.85), kevin_scene=(0, -.95), ranga_bleu=(1.66, -.22)); C['boyz'] = ((.08, -4.95, 1.35), (.08, 0, .96), 35)
for n, h in HAUT.items(): PLACES[n] = ((-.10, -.25, 0), 0, .5); C[n] = ((-.24, -3.20, .55 + .45 * h), (-.10, -.25, .505 * h), min(48 * 1.51 / h, 52)); PLACES[n + '_danse'] = ((*FORMATION[n], 0), -9 * FORMATION[n][0], .5)
ACT = {}; base = lambda n: n.removesuffix('_objets'); gens = lambda v: [n + '_objets' * (v.endswith('_objets') and hasattr(JEU, n + '_objets')) for n in (ENSEMBLE if base(v) == 'ensemble' else [base(v)])] if v != 'boyz' else [n + '_danse' for n in HAUT]
for n in dict.fromkeys(n for v in VUES.split(',') for n in gens(v)): ou, lac, t0 = PLACES[base(n)]; A = bouge.charger(f'{D}/{n.removesuffix("_danse")}.blend'); f_ = getattr(JEU, n, None) or getattr(RANGA, n); mi = dict(miroir=ou[0] > 0 or n.startswith('kevin')) if n.endswith('_danse') else {}; A.poser(A.jouer([f_(t0 - .8 + k * .08, ou=ou, lacet=lac, **mi) for k in range(11)], .08)[-1]); ACT[n] = A
g['lampe']((-1.2, -2.6, 2.3), 70, (1, .86, .72), typ='AREA', vers=(0, 0, 1.0), taille=1.4); g['lampe']((.2, 2.6, 2.4), 60, (1, .75, .5), typ='AREA', vers=(0, .5, 1.4), taille=.7)
s.render.resolution_y = int(W) * 3 // 4; s.render.use_persistent_data = True; cam.data.dof.aperture_fstop = 5; s.cycles.max_bounces = 6; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FILS', 4)); os.makedirs(OUT, exist_ok=True)
for v in VUES.split(','):
    for n, A in ACT.items():
        A.a.location.x = ENSEMBLE[base(n)] - PLACES[base(n)][0][0] if base(v) == 'ensemble' else 0
        for o in A.a.children_recursive: o.hide_render = n not in gens(v)      # un portrait se fait seul
    p, q, f = C[base(v)]; p, q = Vector(p), Vector(q); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (q - p).length - .15; s.render.filepath = os.path.abspath(f'{OUT}/{v}.png'); bpy.ops.render.render(write_still=True)
