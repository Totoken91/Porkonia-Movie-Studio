import json,numpy as np
J=json.load(open('/tmp/l1.json')); G=np.memmap('/tmp/l1.bin','u1','r'); D=np.dtype([('p','<f4',3),('r','u1',8)])
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
q=[q for q in J['lots'] if q['v']=='B' and q['g']=='arriere' and q['nm']=='brass' and q['b']==18]
s=rs.EmbreeScene(); T=[]
for p in q:
    o=p['o']; W=np.frombuffer(G[o:o+p['nv']*20].tobytes(),D)['p']; o+=p['nv']*20; T.append(W[np.frombuffer(G[o:o+p['ni']*4].tobytes(),'<u4')])
TriangleMesh(s,np.concatenate(T).reshape(-1,3,3)); t=np.array([[.58,.03,1.04],[.58,-.25,1.2],[.58,-.04,1.6]]); c=np.r_[t.mean(0)[None],(t+np.roll(t,1,0))/2]; o=(c-[.05,0,0]).astype('f4'); print(s.run(o,np.tile(np.array([[1,0,0]],'f4'),(4,1)),query='DISTANCE'))
