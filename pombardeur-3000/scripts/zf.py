import pickle,sys,numpy as np; from collections import Counter,defaultdict
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
R=np.random.default_rng(0)
for et in sys.argv[1:]:
    O=pickle.load(open(f'/tmp/{et}.pkl','rb'))[0]; P=np.concatenate([o['P'] for o in O]).reshape(-1,3,3); oid=np.repeat(np.arange(len(O)),[len(o['P'])//3 for o in O]); mt=np.concatenate([np.array(o['m'])[o['mi']] for o in O])
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]+1e-12
    s=rs.EmbreeScene(); TriangleMesh(s,P.astype('f4'))
    w=A/A.sum(); k=R.choice(len(P),1500000,p=w); b=R.dirichlet((1,1,1),len(k)); p=(P[k]*b[:,:,None]).sum(1); N=n[k]
    # visible : rien devant sur 2 mm ; voisin parallele derriere (ou devant) a moins de .0009
    o=(p+N*.0009).astype('f4'); h=s.run(o,(-N).astype('f4'),query='INTERSECT',dists=np.full(len(o),.0018,'f4')); 
    ok=(h>=0)&(h!=k); hh=np.where(ok,h,0); ok&=(np.abs((n[hh]*N).sum(1))>.985)&(oid[hh]!=oid[k]); ho=s.run((p+N*.0012).astype('f4'),N.astype('f4'),query='INTERSECT')
    ok&=(ho<0)|((n[np.maximum(ho,0)]*N).sum(1)<0); C=defaultdict(list)
    for a,c in zip(np.nonzero(ok)[0],hh[ok]): C[tuple(sorted((mt[k[a]],mt[c])))].append(p[a])
    tot=A.sum()/len(k); print(et,'aire suspecte',round(ok.sum()*tot,4))
    for q,L in sorted(C.items(),key=lambda x:-len(x[1]))[:26]:
        L=np.array(L); print('/'.join(map(str,q)),round(len(L)*tot,4),np.round(np.median(L,0),2),np.round(L.min(0),2),np.round(L.max(0),2))
