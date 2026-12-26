"""La vieille taverne, telle quelle, avec la tuyauterie à bière et quelques appareils modernes par-dessus.
BIB=<bibliothèque, avec cuves/, tuyaux/, usine/, futs/> python taverne_moderne.py scene.blend ; rendu : rendre.py (plans dans PLANS).
Tout ce qui est ajouté est ici ; taverne_entiere.py ne change pas."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import taverne_entiere as T
import bpy
from mathutils import Vector, Matrix
import appareils as A
S, P, lampe = T.S, T.P, T.lampe; V = Vector
def oter(nom, x, y, r=.25):
    """Retire une pièce de la salle pour laisser la place."""
    for o in [o for o in S.objects if o.get('asset') == nom and (o.location.xy - V((x, y))).length < r]: [bpy.data.objects.remove(q, do_unlink=True) for q in [*o.children_recursive, o]]
def brin(nom, p, d, haut, ech=1, sx=1):
    """Pose une pièce de tuyau : entrée en p, axe x selon d, axe z selon haut."""
    d, h = V(d).normalized(), V(haut).normalized(); r = P(nom, tuple(p)); r.rotation_mode = 'XYZ'; r.rotation_euler = Matrix((d, h.cross(d), h)).transposed().to_euler(); r.scale = (ech * sx, ech, ech); return r
R = {'laiton': .20, 'inox': .30, 'rouille': .42}
def conduite(f, e, *pts, colliers=True):
    """Droits et coudes entre des points à angle droit ; les droits s'étirent un peu pour tomber juste."""
    q = [V(p) for p in pts]; r = R[f] * e
    for i, (a, b) in enumerate(zip(q, q[1:])):
        d = (b - a).normalized(); L = (b - a).length - (r if i else 0) - (r if i < len(q) - 2 else 0); p = a + d * (r if i else 0); h = V((0, 0, 1)) if abs(d.z) < .5 else V((0, 1, 0))
        while L > .004:
            n = 'long' if L > 2.2 * e else 'court'; m = (3 if n == 'long' else 1) * e; k = max(1, round(L / m)) if L < 2 * m else 9; l = L / k if k < 9 else m; brin(f'tuyau-{f}-{n}', p, d, h, e, l / m); p = p + d * l; L -= l
        if i < len(q) - 2: brin(f'tuyau-{f}-coude', b - d * r, d, q[i + 2] - b, e)
def te(f, e, p, d, vers): p, d = V(p), V(d).normalized(); brin(f'tuyau-{f}-te', p - d * R[f] * e, d, vers, e); return p + V(vers).normalized() * R[f] * e
def robinet(p, d, e=.75): brin('robinet-laiton', p, d, (0, 0, 1), e)
def cadran(p, d, e=.5): r = P('manometre', tuple(p), ech=e, lacet=math.degrees(math.atan2(d[1], d[0])) + 90); return r
Z, E = 2.20, .7
# ---------------------------------------------------------------- la cuve inox et la conduite du comptoir
oter('cadre-brassefort', -3.89, -1.35); oter('balai-de-brindilles', -3.78, -1.95)
Cx, Cy = -3.26, -1.66; P('cuve-fermentation', (Cx, Cy), lacet=90, ech=.445)
conduite('inox', .6, (Cx, Cy, 1.88), (Cx, Cy, Z), (-1.35, Cy, Z), (-1.35, 2.24, Z), (-1.35, 2.24, 1.46))
brin('vanne-papillon', (-1.35, 2.24, 1.86), (0, 0, -1), (0, -1, 0), .62)
# la conduite rouillée et sa vanne bleue
conduite('rouille', .45, (-3.72, -.52, 0), (-3.72, -.52, .80)); brin('vanne-a-volant', (-3.72, -.52, .80), (0, 0, 1), (1, 0, 0), .45); conduite('rouille', .45, (-3.72, -.52, 1.05), (-3.72, -.52, 2.62))
# ---------------------------------------------------------------- la chaudière de cuivre, sa pompe, et la bière à toutes les tables
Hx, Hy = 3.22, .02; P('chaudiere-cuivre', (Hx, Hy), lacet=-90, ech=.41)
P('pompe-a-biere', (3.42, -1.20, 0), lacet=90, ech=.75); Y = -1.42; conduite('laiton', 1.5, (Hx + .443, Hy - .553, 1.64), (Hx + .443, Hy - .553, .30), (Hx + .443, -.98, .30))      # le col de cygne redescend à la pompe
conduite('laiton', E, (3.70, Y, .10), (3.70, Y, Z), (-.62, Y, Z), (-.62, Y, 1.24), (-.62, Y + .22, 1.24)); robinet((-.62, Y + .22, 1.24), (0, 1, 0))
def branche(x, y, vers, *pts):
    q = te('laiton', E, (x, y, Z), (-1, 0, 0) if vers[0] == 0 else (0, -1, 0), vers); pts = [(*p, Z) if len(p) == 2 else p for p in pts]; conduite('laiton', E, q, *pts); a, b = V(pts[-2]), V(pts[-1]); robinet(b, b - a)
branche(2.52, Y, (0, 1, 0), (2.52, 2.12), (2.52, 2.12, 1.24), (2.52 + .2, 2.12, 1.24))
branche(1.30, Y, (0, -1, 0), (1.30, -4.80), (1.30, -4.80, 1.24), (1.30, -4.60, 1.24))
branche(3.42, Y, (0, -1, 0), (3.42, -3.02), (3.42, -3.02, 1.34), (3.42, -2.84, 1.34))
branche(1.30, -3.45, (-1, 0, 0), (-2.40, -3.45), (-2.40, -4.98), (-2.40, -4.98, 1.24), (-2.40, -4.78, 1.24))
for x, y, d in ((1.90, Y, (0, -1)), (.35, Y, (0, -1)), (1.30, -2.4, (1, 0)), (-1.2, -3.45, (0, -1)), (2.52, .2, (-1, 0))): cadran((x, y, Z + .03), d)
# ---------------------------------------------------------------- le libre-service près de la porte, les fûts, l'armoire des pompes
P('collecteur-robinets', (-1.0, -5.86), lacet=180, ech=.85); P('armoire-electrique', (3.90, -1.74, .32), lacet=-90, ech=.60)
oter('seau-de-zinc', 1.02, 2.62); P('fut-inox', (1.36, 2.02), lacet=15); P('fut-inox', (1.40, 2.50), lacet=-50); P('fut-inox-petit', (1.37, 2.06, .53), lacet=200)
P('diable-a-futs', (3.52, -4.42), lacet=-70, ech=.9); P('tuyau-souple', (-2.45, -1.75, .02), lacet=150, ech=.55)
for z, n in enumerate(('caisse-rouge', 'caisse-bleue', 'caisse-jaune-vide')): P(n, (-3.62, -4.72, .02 + z * .285), lacet=(80, 96, 88)[z])
# ---------------------------------------------------------------- les néons, la télé, l'afficheur, l'écran
for x in (-2.35, .10): P('tube-fluorescent', (x, 1.62, 2.12)); lampe((x, 1.62, 2.04), 15, (.86, .95, 1), .5, (x, 1.75, 0))
for x, y, l in ((-.35, -2.15, 0), (-1.0, -5.55, 0)): P('tube-fluorescent', (x, y, 2.14), lacet=l); lampe((x, y, 2.05), 16, (.86, .95, 1), .5, (x, y + (.2 if y > -5 else -.15), 0))
oter('chapelet-saucisses', -1.0, .88)      # il cachait l'afficheur
[oter('tresse-' + n, x, 2.88) for x, n in ((-2.9, 'ail'), (-2.6, 'oignons'))]
A.afficheur((-2.45, 2.80, 2.08), .92); A.tele((-3.52, 1.78, 1.62), 62, .85); A.ecran('ecran.png', (-3.02, 2.30, T.Zc), -8, .8)
lampe((-3.1, 1.6, 1.8), 4, (.55, .75, 1), .3, (-1.5, .5, .8))
S.world.node_tree.nodes['Background'].inputs[1].default_value = .10
PL = {'salle': ((2.45, -3.85, 1.62), (-.25, 1.3, 1.16), 17), 'zinc': ((-.35, -.75, 1.45), (-1.95, 3.0, 1.22), 21), 'chaudiere': ((-.35, -.55, 1.45), (3.5, -.62, 1.10), 22), 'cuve': ((.3, .25, 1.40), (-3.6, -1.9, 1.15), 24), 'service': ((1.9, -1.9, 1.50), (-1.6, -5.9, 1.05), 23), 'fond': ((-3.3, 2.0, 1.70), (1.6, -3.4, 1.15), 20)}
for n, (p, v, f) in PL.items(): n = 'vue-' + n; c = bpy.data.cameras.new(n); c.lens = f; c.clip_start = .03; o = bpy.data.objects.new(n, c); S.collection.objects.link(o); o.location = p; o.rotation_euler = (V(v) - V(p)).to_track_quat('-Z', 'Y').to_euler()
if len(sys.argv) > 1 and sys.argv[1].endswith('.blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True)
