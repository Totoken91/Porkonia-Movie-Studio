"""Le tour de la cuisine en image panoramique, floutée : fond et reflets de la page 3D.
usage : panorama.py <steaky.blend> <peintures> <sortie.jpg>"""
import os,sys,math; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,scene as S
s,cam,r=S.monter(sys.argv[1],sys.argv[2],1536,1152,48); s.render.resolution_y=768; c=s.cycles; c.use_light_tree=False
av=set()
for o in bpy.data.objects:
    n=o.name.split('.')[0]
    if n in('mur','planche','pot','anse','louche','manche','barre') and o.location.x==0: av.add(o)
    elif o.type in('MESH',) and n!='comptoir': o.hide_render=True
av={o for o in av if o.type=='MESH' and o.data.materials[0].name!='verre'}
for k in(1,2,3):
    for o in av: q=o.copy(); s.collection.objects.link(q); q.rotation_euler.z=k*math.pi/2
for L in [o for o in bpy.data.objects if o.type=='LIGHT']:
    if L.location.y>1.0 or (L.location.y>.4 and L.location.z>1.5):
        for k in(1,2,3):
            from mathutils import Matrix
            q=L.copy(); s.collection.objects.link(q); q.matrix_world=Matrix.Rotation(k*math.pi/2,4,'Z')@L.matrix_world
bpy.data.objects['comptoir'].hide_render=True
cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; cam.data.dof.use_dof=False; cam.location=(0,-.05,.30); cam.rotation_euler=(math.pi/2,0,0)
s.render.filepath=os.path.abspath(sys.argv[3])+'.png'; bpy.ops.render.render(write_still=True)
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
A=np.asarray(Image.open(s.render.filepath).convert('RGB'),'f'); h,w=A.shape[:2]; y=np.arange(h)[:,None,None]/h; bas=np.clip((y-.60)/.08,0,1); haut=np.clip((.33-y)/.10,0,1)
A=A*(1-bas)+np.array([38,25,17],'f')*bas; A=A*(1-haut)+np.array([44,37,29],'f')*haut; A=np.stack([gaussian_filter(A[...,k],3.5,mode=('nearest','wrap')) for k in range(3)],-1)+np.random.default_rng(1).normal(0,1.2,(h,w,1)); Image.fromarray(A.clip(0,255).astype('u1')).save(sys.argv[3],quality=90); os.remove(s.render.filepath)
