"""python3 logo3000.py logo sortie.exr   |   python3 logo3000.py tour dossier n   (cochon qui tourne, n vues)"""
import sys,json
from lib import *
import ship
mode,out=sys.argv[1],sys.argv[2]
s=reset(1800,600,96,motion=False,transp=True) if mode=='logo' else reset(400,400,20,motion=False,transp=True)
s.render.image_settings.color_mode='RGBA'
ob=ship.build(); ship.lights(); cam=camera(3.0); ship.pose(ob,cam,10.4)
for e,*_ in ob['fl']:
    for c in e.children: c.hide_render=True
if mode=='logo':
    K=1.42*.86; L=ob['L']; import letters as LT
    G,W=LT.line('CANAL PORK'); xs=[(x+w/2) for _,_,x,w in G]; wd=[w for *_,w in G]
    for grp,sg in ((range(0,5),-1),(range(5,9),1)):
        a=min(xs[i]-wd[i]/2 for i in grp); b=max(xs[i]+wd[i]/2 for i in grp)
        for i in grp:
            e,fa,bd=L[i]; e.scale=(K,)*3; e.location=((xs[i]-(b if sg<0 else a))*K+sg*2.95,-1.6,-.15); e.rotation_euler=(math.pi/2,0,0); fa['lum']=.55; fa.update_tag()
    look(cam,(0,-40,.35),(0,0,.35)); cam.data.lens=12*8.2
    s.render.filepath=out; bpy.ops.render.render(write_still=True); print('logo ok')
else:
    n=int(sys.argv[3]); r=bpy.data.objects.new('pivot',None); s.collection.objects.link(r); r.location=(0,-.35,0)
    for e,*_ in ob['L']:
        for c in e.children: c.hide_render=True
    keep=[o for o in s.objects if o.parent is None and o.type in('MESH','CURVE','EMPTY') and o is not r]
    bpy.context.view_layer.update()
    for o in keep: o.parent=r; o.matrix_parent_inverse=r.matrix_world.inverted()
    look(cam,(0,-19,1.6),(0,-.35,.62)); cam.data.lens=12*4.75
    for i in range(n):
        p=f'{out}/v_{i:03d}.exr'
        if os.path.exists(p): continue
        r.rotation_euler=(0,0,2*math.pi*i/n); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('v',i,flush=True)
