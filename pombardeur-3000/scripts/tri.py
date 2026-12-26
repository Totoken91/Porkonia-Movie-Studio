# triangles qui s'eloignent de la surface d'origine : milieu du triangle trop loin du modele complet
import json,numpy as np
from scipy.spatial import cKDTree
J=json.load(open('/tmp/l2.json')); J1=json.load(open('/tmp/l1.json')); F=np.memmap('/tmp/l2.bin','u1','r'); G=np.memmap('/tmp/l1.bin','u1','r')
D=np.dtype([('p','<f4',3),('r','u1',8)]); tot={'pres':0,'loin':0}
for p,q in zip(J['lots'],J1['lots']):
    o=p['o']; V=np.frombuffer(F[o:o+p['nv']*20].tobytes(),D)['p']; o+=p['nv']*20; H=np.frombuffer(F[o:o+p['ni']*4].tobytes(),'<u4').reshape(-1,3); o+=p['ni']*4; L=np.frombuffer(F[o:o+p['nl']*4].tobytes(),'<u4').reshape(-1,3)
    o=q['o']; W=np.frombuffer(G[o:o+q['nv']*20].tobytes(),D)['p']; o+=q['nv']*20; I=np.frombuffer(G[o:o+q['ni']*4].tobytes(),'<u4').reshape(-1,3)
    T=W[I]; e=max(np.linalg.norm(T[:,0]-T[:,1],axis=1).max(),np.linalg.norm(T[:,1]-T[:,2],axis=1).max(),np.linalg.norm(T[:,0]-T[:,2],axis=1).max())
    for n,X in(('pres',H),('loin',L)):
        if not len(X): continue
        t=V[X]; m=np.maximum.reduce([np.linalg.norm(t[:,a]-t[:,b],axis=1) for a,b in((0,1),(1,2),(2,0))]); k=np.nonzero(m>.06)[0]
        if not len(k): continue
        # echantillons de la surface d'origine
        R=np.random.default_rng(0); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)+1e-12; s=R.choice(len(T),min(400000,max(20000,int(A.sum()/2/.006**2*4))),p=A/A.sum()); b=R.dirichlet((1,1,1),len(s)); K=cKDTree(np.r_[W,(T[s]*b[:,:,None]).sum(1)])
        c=t[k]; S=np.stack([c.mean(1),(c[:,0]+c[:,1])/2,(c[:,1]+c[:,2])/2,(c[:,0]+c[:,2])/2],1); d=K.query(S.reshape(-1,3))[0].reshape(-1,4).max(1); bad=k[d>.022]
        tot[n]+=len(bad)
        if len(bad): i=bad[np.argmax(m[bad])]; print(n,p['v'],p['g'],p['nm'],p['b'],'nb',len(bad),'long',round(m[i],2),np.round(V[X[i]],2).tolist())
print(tot)
