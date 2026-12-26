"""Photos d'un lot à la taverne. python groupe.py lot(2|3|4|5) dossier_des_blend dossier_images vues(ensemble,cuisinier,pepe...) [largeur] [échantillons]"""
import sys, os, math
LOT, D, OUT, VUES, W, N = (sys.argv[1:] + ['960', '48'][len(sys.argv) - 5:])[:6]; ICI = os.path.dirname(os.path.abspath(__file__)); O = ICI + '/../outils/taverne.py'; src = open(O, encoding='utf-8').read(); i, j = src.index('# --- les tables'), src.index('# --- la lumière')
t = src[i:j].split('# --- le monde')[0].replace('table(1.55, -.35, 6', 'table(2.75, 1.9, 14'); t = '\n'.join(l for l in t.split('\n') if not l.startswith('table(-1.75')); src = src[:i] + t + '\n' + src[j:].rsplit('s.frame_set', 1)[0]
sys.argv = [O, 'x', 'large', W, N, '18']; g = {'__file__': O, '__name__': 'taverne'}; exec(compile(src, O, 'exec'), g)
import bpy; from mathutils import Vector; sys.path.insert(0, ICI); import bouge, importlib; JEU = importlib.import_module('joue' + {k: '5' for k in ('6', '9', '10', '15')}.get(LOT, LOT))      # 6 et 10 : les deuxième et troisième vagues de neutres ; 9 et 15 : tous les neutres
s, cam = g['s'], g['o']
PLACES, C = {      # par lot : (place, direction, instant) de chacun ; caméras (position, visée, focale)
 '2': (dict(cuisinier_objets=((-.98, -.22, 0), 8, .95), pepe_objets=((.03, -.50, 0), -24, .5), punk=((1.08, -.15, 0), -14, .7)),
       dict(ensemble=((.05, -4.25, 1.35), (.05, 0, 1.00), 39), cuisinier_objets=((-1.02, -2.75, 1.25), (-.95, -.25, 1.00), 48), pepe_objets=((-.75, -2.85, 1.10), (-.09, -.75, .74), 50), punk=((.92, -2.95, 1.45), (1.06, -.2, 1.22), 46))),
 '3': (dict(enfant_objets=((.33, -.55, 0), -2, .5), chevelue=((-1.12, -.15, 0), 8, .7), notable=((1.16, -.10, 0), -10, .7)),
       dict(ensemble=((.05, -4.25, 1.35), (.05, 0, .97), 38), enfant_objets=((.13, -2.68, .95), (.33, -.58, .60), 62), chevelue=((-.88, -3.05, 1.25), (-.88, -.2, .84), 44), notable=((1.03, -3.05, 1.45), (1.13, -.15, 1.02), 42))),
 '4': (dict(salopette=((-1.02, -.20, 0), 10, .7), sportif=((.16, .0, 0), -4, .7), chapka=((1.08, -.35, 0), -14, .7)),
       dict(ensemble=((.05, -4.45, 1.35), (.05, 0, 1.02), 38), salopette=((-.98, -3.05, 1.20), (-1.0, -.25, .84), 47), sportif=((.10, -3.35, 1.30), (.14, 0, 1.02), 42), chapka=((.95, -2.95, 1.05), (1.06, -.4, .70), 52))),
 '5': (dict(voisin=((-1.70, .10, 0), 14, .7), voisine=((-.12, .45, 0), -3, .7), passant=((.98, .40, 0), -10, .7), chevelue=((-1.10, -.40, 0), 8, .7), cuisinier=((.42, -.45, 0), -4, .95), sportif=((1.62, -.10, 0), -16, .7)),
       dict(ensemble=((.0, -4.75, 1.40), (.0, 0, .92), 34), neutres=((-.0, -3.55, 1.10), (-.0, 0, .70), 42))),
 '6': (dict(retraite=((-1.72, -.15, 0), 12, .7), mamie=((-1.10, -.42, 0), 8, .7), employe=((-.42, .0, 0), 3, .7), cliente=((.27, -.25, 0), -4, .7), etudiante=((.96, -.10, 0), -9, .7), lyceen=((1.62, -.22, 0), -14, .7)),
       dict(ensemble=((.0, -4.55, 1.15), (.0, 0, .76), 36), anciens=((-1.15, -2.75, 1.02), (-1.40, -.25, .68), 50), milieu=((-.05, -3.0, 1.05), (-.08, -.1, .72), 50), jeunes=((1.05, -3.0, 1.05), (1.28, -.15, .72), 50))),
 '9': (dict(voisin=((-1.62, .30, 0), 12, .7), employe=((-.80, .42, 0), 6, .9), voisine=((.0, .38, 0), -2, .7), passant=((.82, .40, 0), -8, .7), lyceen=((1.62, .28, 0), -14, .7), retraite=((-1.22, -.55, 0), 10, .7), mamie=((-.42, -.72, 0), 4, .7), cliente=((.40, -.66, 0), -5, .7), etudiante=((1.22, -.52, 0), -12, .7)),
       dict(ensemble=((.0, -4.75, 1.62), (.0, 0, .76), 36))),
 '10': (dict(papa=((-1.62, .0, 0), 13, .7), ecoliere=((-1.02, -.42, 0), 6, .7), institutrice=((-.42, -.05, 0), 3, .7), ecolier=((.20, -.45, 0), -4, .7), gardienne=((.88, -.12, 0), -9, .7), barbu=((1.62, .0, 0), -14, .7)),
       dict(ensemble=((.0, -4.55, 1.15), (.0, 0, .76), 36), famille=((-1.05, -2.95, 1.00), (-1.32, -.2, .70), 50), classe=((-.05, -2.95, 1.00), (-.10, -.2, .70), 50), voisinage=((1.05, -3.0, 1.05), (1.26, -.05, .74), 50))),
 '15': (dict(voisin=((-1.95, .70, 0), 12, .7), employe=((-1.15, .78, 0), 8, .9), passant=((-.35, .80, 0), 3, .7), papa=((.45, .80, 0), -3, .7), barbu=((1.22, .78, 0), -9, .7), lyceen=((1.98, .68, 0), -13, .7), retraite=((-1.58, .05, 0), 11, .7), institutrice=((-.76, .10, 0), 5, .7), voisine=((.05, .12, 0), 0, .7), cliente=((.84, .08, 0), -6, .7), etudiante=((1.62, .02, 0), -12, .7), mamie=((-1.12, -.62, 0), 9, .7), ecoliere=((-.36, -.72, 0), 4, .7), ecolier=((.42, -.72, 0), -4, .7), gardienne=((1.16, -.62, 0), -10, .7)),
       dict(ensemble=((.0, -4.70, 2.05), (.0, .05, .74), 33)))}[LOT]
SEULS = dict(neutres=('voisin', 'voisine', 'passant'), anciens=('retraite', 'mamie'), milieu=('employe', 'cliente'), jeunes=('etudiante', 'lyceen'), famille=('papa', 'ecoliere'), classe=('institutrice', 'ecolier'), voisinage=('gardienne', 'barbu'))      # vues à plusieurs, sans les autres
ACT = {}
for n, (ou, lac, t0) in PLACES.items(): A = bouge.charger(f'{D}/{n}.blend'); A.poser(A.jouer([getattr(JEU, n)(t0 - .8 + k * .08, ou=ou, lacet=lac) for k in range(11)], .08)[-1]); ACT[n] = A
g['lampe']((-1.2, -2.6, 2.3), 70, (1, .86, .72), typ='AREA', vers=(0, 0, 1.0), taille=1.4); g['lampe']((.2, 2.6, 2.4), 60, (1, .75, .5), typ='AREA', vers=(0, .5, 1.4), taille=.7)
s.render.resolution_y = int(W) * 3 // 4; s.render.use_persistent_data = True; cam.data.dof.aperture_fstop = 5; s.cycles.max_bounces = 6; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FILS', 4)); os.makedirs(OUT, exist_ok=True)
for v in VUES.split(','):
    if v == 'neutres':
        for n, x in (('voisin', -.72), ('voisine', .0), ('passant', .74)): ACT[n].a.location = Vector((x, 0, 0)) - Vector(PLACES[n][0])
        bpy.context.view_layer.update()
    elif LOT == '5':
        for n in SEULS['neutres']: ACT[n].a.location = (0, 0, 0)
    for n, A in ACT.items():
        for o in A.a.children_recursive: o.hide_render = v != 'ensemble' and n not in SEULS.get(v, (v,))      # un portrait se fait seul
    p, q, f = C[v]; p, q = Vector(p), Vector(q); cam.location = p; cam.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; cam.data.dof.focus_distance = (q - p).length - .15; s.render.filepath = os.path.abspath(f'{OUT}/{v}.png'); bpy.ops.render.render(write_still=True)
