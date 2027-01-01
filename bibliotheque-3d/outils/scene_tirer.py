"""Relève une scène montée avec les pièces de la bibliothèque, sans la calculer : quelles pièces, où, et quelles lampes.
python scene_tirer.py <nom> <script.py> [arguments du script]  ->  scn/<nom>/scene.json, et reste.blend (ce qui n'est pas une pièce : voir scene_sondes.py)
Chaque pièce est remplacée par un jeton à la lecture ; le rendu demandé par le script déclenche le relevé."""
import bpy, json, os, sys
W = '/tmp/loupe/scn/'; nom, script = sys.argv[1:3]; D = W + nom + '/'; os.makedirs(D, exist_ok=True); sys.argv = [script, *sys.argv[3:]]; sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
class Fini(Exception): pass
def jeton(n):
    m = bpy.data.meshes.new('jeton:' + n); m.from_pydata([(0, 0, 0), (.1, 0, 0), (0, .1, 0)], [], [(0, 1, 2)]); o = bpy.data.objects.new(n, m); o['piece'] = n; return o
def releve(*a, **k):
    sc = bpy.context.scene; bpy.context.view_layer.update(); N, I, LU, reste = {}, [], [], []
    for o in sc.objects:
        if o.type == 'MESH' and o.get('piece'):
            if o.hide_render: continue
            p = o['piece'] + (f"#{o['variante']}" if 'variante' in o else ''); M = o.matrix_world; t = o.parent.get('teinte') if o.parent else None; I.append([N.setdefault(p, len(N)), *[round(M[i][j], 5) for i in range(3) for j in range(4)], *([list(t)] if t else [])])
        elif o.type == 'LIGHT': l = o.data; LU.append(dict(t=l.type, w=l.energy, c=list(l.color), m=[list(r) for r in o.matrix_world], r=getattr(l, 'shadow_soft_size', 0), s=[getattr(l, 'size', 0), getattr(l, 'size_y', 0)], f=getattr(l, 'shape', ''), a=getattr(l, 'angle', 0)))
        elif o.type in ('MESH', 'CURVE', 'EMPTY') and not o.get('asset'): reste.append(o)
    json.dump(dict(pieces=list(N), variantes=VAR, inst=I, lampes=LU, feux=[[*o.matrix_world.translation, o['feu'], o['blanc']] for o in sc.objects if 'feu' in o]), open(D + 'scene.json', 'w'))
    for o in [o for o in sc.objects if o.type == 'MESH' and o.get('piece')]: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=D + 'reste.blend', compress=True); print(nom, ':', len(N), 'pièces', len(I), 'posées', len(LU), 'lampes, reste', [o.name for o in reste][:40]); raise Fini
VAR = {}; bpy.ops.render.__class__
src = open(script, encoding='utf-8').read()
if nom == 'guichet-zero':
    src = src.replace('X = [-9, -5', "PL = []\ndef pose(n, x=0, y=0, z=0, r=0): o = jeton(n); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z'); sc.collection.objects.link(o)\nX = [-9, -5", 1)
elif '# relevé : scene_tirer.py' in src:
    src = src.replace('# relevé : scene_tirer.py', "def pose(n, x=0, y=0, z=0, r=0, e=(1, 1, 1), rx=0): o = jeton(n); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Diagonal((*e, 1)); sc.collection.objects.link(o)\n#", 1)
else:
    sys.path.insert(0, os.environ.get('BIB', '/home/user/Porkonia-Movie-Studio/bibliotheque-3d')); import charger as C
    def lire(n):
        if n not in C._lus: o = jeton(n); c = bpy.data.collections.get('modèles') or bpy.data.collections.new('modèles'); c.objects.link(o); C._lus[n] = [o], {}
        return C._lus[n]
    C._lire = lire
    try:
        import monter as M
        def aff(racines, demi, creux):
            for i, (r, x0, s) in enumerate(racines):
                for o in r.children_recursive: o['variante'] = i; VAR[f"{o['piece']}#{i}"] = [x0, s, demi, creux]
        M._affaisser = aff; M.alleger = lambda *a, **k: (0, 0)
    except ImportError: pass
if nom == 'couennefort': src = src.replace('\nr = sc.render; r.engine', "\nfor objs, c in TEINTES:\n    for x in objs: x['teinte'] = [a / b for a, b in zip(c, (1.70, 1.60, 1.33))] if objs is rose else list(c)\nr = sc.render; r.engine", 1)
src = src.replace('bpy.ops.render.render(', 'RELEVE(', 1)
try: exec(compile(src, script, 'exec'), {'__name__': '__main__', '__file__': os.path.abspath(script), 'RELEVE': releve, 'jeton': jeton}); releve()
except Fini: pass
