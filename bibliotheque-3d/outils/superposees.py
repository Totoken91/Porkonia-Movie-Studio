"""Faces visibles superposées à moins d'un pas de quantification : python superposees.py modèle.glb … """
import sys,bpy,numpy as np,math,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
from collections import Counter
for p in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=p); bpy.context.view_layer.update()
    vs,fs,ms,d=[],[],[],0
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or len(o.data.vertices)<3: continue
        me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
        t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); mi=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get('material_index',mi); vs.append(v); fs.append(t.reshape(-1,3)+d); ms+= [me.materials[i].name if me.materials else '?' for i in mi]; d+=len(v)
    v=np.concatenate(vs); f=np.concatenate(fs); T=np.ptp(v,axis=0).max(); eps=max(T/2**15*1.2,1e-5); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; n=np.cross(b-a,c-a); ar=np.linalg.norm(n,axis=1); n=n/(ar[:,None]+1e-20); g=np.random.default_rng(1)
    B=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True); N=30000; k=g.choice(len(f),N,p=ar/ar.sum()); r=g.random((N,2)); r[r.sum(1)>1]=1-r[r.sum(1)>1]; P=a[k]+(b-a)[k]*r[:,:1]+(c-a)[k]*r[:,1:]; H=[]
    q=np.round(v/eps/4).astype(int)
    for i in range(N):
        p0=P[i]; j0=k[i]; s0={tuple(q[x]) for x in f[j0]}
        for loc,nn,j,dist in B.find_nearest_range(V(p0),eps):
            if j==j0 or ar[j]<1e-12: continue
            dt=float(n[j]@n[j0])
            if abs(dt)<.97: continue
            e=np.array(loc)-p0
            if np.linalg.norm(e-(e@n[j])*n[j])>eps*.15: continue
            if s0&{tuple(q[x]) for x in f[j]}: continue
            vis=0
            for sg in (1,-1):
                for _ in range(5):
                    u=g.normal(size=3); u/=np.linalg.norm(u); u=u*np.sign(u@n[j0])*sg
                    if B.ray_cast(V(p0+n[j0]*sg*eps*3),V(u),T*.25)[0] is None: vis=1
            if vis: H.append((p0,dt>0,ms[j0],ms[j])); break
    s=ar.sum()/2; print(f"{os.path.basename(p)[:-4]:26s} {len(H)/N*100:5.2f}% {len(H)/N*s:8.4f} m2 sens={sum(h[1] for h in H)}/{len(H)}",Counter((h[2].split('_',1)[-1],h[3].split('_',1)[-1]) for h in H).most_common(2),[tuple(np.round(h[0],2)) for h in H[:3]],flush=True)
