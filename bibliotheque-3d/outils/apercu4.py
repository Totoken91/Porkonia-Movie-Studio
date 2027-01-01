"""Les modules d'arpagnon4 montés avant cuisson : python apercu4.py image.png quoi [largeur] [spp]   CAM=x,y,z,tx,ty,tz,lens"""
import sys, os, math, bpy, time
from mathutils import Vector
import serie as S, atelier as A, studio
LI = S.liste(); A.neuf(7); import arpagnon2 as Y, arpagnon4 as M; t0 = time.time(); S.FIN = .6
def P(n, x, y, l=0, z=0): d = len(A.PIECES); LI[n][0](); Y.bouge(d, (x, y, z), (0, 0, math.radians(l)))
out, quoi = sys.argv[1:3]; W = int((sys.argv + ['900'])[3] if len(sys.argv) > 3 else 900); L = M.L
if 'h' in quoi:
    n = 2; [P('halle-travee', (i - .5) * L, 0) for i in range(n)]; P('halle-croupe', -L, 0); P('halle-croupe', L, 0, 180); [P('halle-ferme', (i - 1) * L, 0) for i in range(3)]
    for i in range(5):
        for y in M.RY:
            x = (i - 2) * L; bx, by = i in (0, 4), abs(y) > 5
            if by and bx: P('halle-poteau-angle', x, y, {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[(int(i == 4), int(y > 0))])
            elif by: P('halle-poteau-rive', x, y, 0 if y < 0 else 180)
            elif bx: P('halle-poteau-rive', x, y, -90 if i == 0 else 90)
            else: P('halle-poteau', x, y, 90 * (i % 4))
if 's' in quoi:
    for i in range(3):
        for j in range(2): P(('paves-caniveau', 'paves-uses', 'paves-uses-2')[i], i * 4 - 4, j * 4 - 2)
    P('bordure-usee', -6.1, -2); P('bordure-usee', -6.1, 2); P('paves-uses-2', -8.2, -2, 0, .085); P('paves-uses', -8.2, 2, 0, .085)
if 'm' in quoi:
    x = 0
    for n in [k for k, v in LI.items() if k in M.LISTE and k.startswith('maison')]: w = {'maison-des-commerces': 9.8, 'maison-cremerie': 10.8, 'maison-volets-bruns': 8.4, 'maison-longue': 12}.get(n, 9); P(n, x + w / 2, 0); x += w
print('monté', round(time.time() - t0), sum(len(o.data.polygons) for o in A.PIECES), flush=True)
studio.monde(1.0); studio.reglages(W, W * 3 // 4, int((sys.argv + ['', '12'])[-1]) if len(sys.argv) > 4 else 12); sc = bpy.context.scene; l = bpy.data.lights.new('s', 'SUN'); l.energy = 2; l.angle = .6; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (.7, 0, -.5)
c = bpy.data.cameras.new('c'); q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); sc.camera = q
for i, v in enumerate(os.environ['CAM'].split(';')): x, y, z, a, b, d, f = map(float, v.split(',')); q.location = (x, y, z); q.rotation_euler = (Vector((a, b, d)) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); c.lens = f; sc.render.filepath = out.replace('.', f'{i}.'); bpy.ops.render.render(write_still=True)
print('fini', round(time.time() - t0))
