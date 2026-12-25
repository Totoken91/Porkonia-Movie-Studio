"""Les trois à la taverne : python scene.py dossier_des_blend image.png [largeur] [échantillons]"""
import sys, os
D, S, W, N = (sys.argv[1:] + ['800', '32'])[:4]; ICI = os.path.dirname(os.path.abspath(__file__)); O = ICI + '/../outils/taverne.py'; src = open(O, encoding='utf-8').read(); i, j = src.index('# --- les tables'), src.index('# --- la lumière')
t = src[i:j].split('# --- le monde')[0].replace('table(1.55, -.35, 6', 'table(2.35, .45, 14').split('\n'); t = '\n'.join(l for l in t if not l.startswith('table(-1.75')); src = src[:i] + t + '\n' + src[j:].rsplit('s.frame_set', 1)[0]
sys.argv = [O, S, 'large', W, N, '18']; g = {'__file__': O, '__name__': 'taverne'}; exec(compile(src, O, 'exec'), g)
import bpy, math; from mathutils import Vector
s, cam, B = g['s'], g['o'], g['B']
def pose(n, ou, lac, e=1.):
    with bpy.data.libraries.load(f'{D}/{n}.blend') as (a, b): b.objects = list(a.objects)
    r = bpy.data.objects.new(n, None); s.collection.objects.link(r)
    for o in b.objects:
        q = o
        while q.parent: q = q.parent
        if 'chope' in q.name and 'asset' not in q: continue      # le modèle d'origine de la chope, pas une copie posée
        s.collection.objects.link(o)
        if o.parent is None: o.parent = r
    r.location = ou; r.rotation_euler.z = math.radians(lac); r.scale = (e,) * 3; return r
B.poser('tonneau', (.12, .55, 0)); bpy.context.view_layer.update(); r = [o for o in s.objects if o.name.startswith('tonneau') and o.type == 'EMPTY'][-1]; h = max((o.matrix_world @ Vector(c)).z for o in r.children_recursive if o.type == 'MESH' for c in o.bound_box); print('tonneau', h)
GENS = dict(chanteuse=pose('chanteuse', (.12, .50, h), 0, 1.05), serveur=pose('serveur', (-.92, -.55, 0), 6), garde=pose('garde', (1.12, -.45, 0), -14, 1.05))
p, v = Vector((.05, -4.15, 1.35)), Vector((.09, 0, 1.13)); cam.location = p; cam.rotation_euler = (v - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 33; cam.data.dof.focus_distance = 3.6; cam.data.dof.aperture_fstop = 5
g['lampe']((-1.2, -2.6, 2.3), 70, (1, .86, .72), typ='AREA', vers=(0, 0, 1.1), taille=1.4); g['lampe']((.2, 2.2, 2.4), 60, (1, .75, .5), typ='AREA', vers=(0, .2, 1.4), taille=.7)
VUES = {'large': None, 'garde': ((1.38, -2.55, 1.30), (1.20, -.45, 1.20), 39), 'serveur': ((-.80, -2.85, 1.45), (-1.02, -.5, 1.56), 33), 'chanteuse': ((.62, -1.65, 1.62), (.16, .4, 1.72), 37)}
for n, q in VUES.items():
    if n not in os.environ.get('PLANS', n): continue
    if q: p, v = Vector(q[0]), Vector(q[1]); cam.location = p; cam.rotation_euler = (v - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = q[2]; cam.data.dof.focus_distance = (v - p).length - .15
    for m, r in GENS.items():      # le garde se filme devant la chanteuse, les deux autres sont seuls
        for o in r.children_recursive: o.hide_render = 'sousbock' in o.name or (n in ('chanteuse', 'serveur') and m != n)
    s.render.filepath = os.path.abspath(S.replace('.png', f'_{n}.png')); bpy.ops.render.render(write_still=True)
