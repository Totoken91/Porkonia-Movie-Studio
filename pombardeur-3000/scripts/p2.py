"""cuisson : ombrage de contact + lumiere des lampes, par sommet ; assemble les maillages -> /tmp/l3.bin/json"""
import json,numpy as np,time,sys; from multiprocessing import Pool
from collections import defaultdict
t0=time.time(); J=json.load(open('/tmp/l2.json')); F=np.memmap('/tmp/l2.bin','u1','r'); D=np.dtype([('p','<f4',3),('n','i1',3),('id','u1'),('lv','u1'),('_','u1',3)]); L=J['lots']
def lire(p):
    o=p['o']; V=np.frombuffer(F[o:o+p['nv']*20].tobytes(),D); o+=p['nv']*20; I=np.frombuffer(F[o:o+p['ni']*4].tobytes(),'<u4'); o+=p['ni']*4; return V,I,np.frombuffer(F[o:o+p['nl']*4].tobytes(),'<u4')
n_=64; g=(np.arange(n_)+.5)/n_; ph=np.arange(n_)*2.39996; rr=np.sqrt(g); H=np.c_[rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-g)].astype('f4')
def section(X,n,N=None):
    """faces de coupe des morceaux (voir plans() dans expo.py) : elles ne font pas d'ombre, l'objet referme reste d'un seul tenant"""
    r=np.zeros(len(X),bool)
    if n.split('.')[0] in('pork','gras','maigre','red','wood','brass','gold','peau','copper','string'):
        for a,L_ in enumerate(([-1.38,-.46,.46,1.38,-1.12,-.8,.86,1.24,1.64,-1.86],[0,-.45,.03,-.31,.31],[1.32,-.45])):
            for v in L_: r|=(np.abs(X[:,:,a]-v)<2e-5).all(1)&(True if N is None else np.abs(N[:,a])>=126)
    return r
def cuit(a):
    et,i,nb=a; from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    s=rs.EmbreeScene(); vs=('B','C') if et=='B' else('A','C'); T=[]
    for p in L:
        if p['v'] in vs and p['c']==0 and J['mats'][p['m']]['n'] not in('ampoule',): V,I,_=lire(p); X=V['p'][I].reshape(-1,3,3); X=X[~section(X,J['mats'][p['m']]['n'])]; T.append(X.reshape(-1,3))
    TriangleMesh(s,np.concatenate(T).reshape(-1,3,3).astype('f4')); del T
    lam=np.array([[*q[0],q[1]] for q in J['lum']['B' if et=='B' else 'A']]); R=np.random.default_rng(i); out={}; ech=.38 if et=='B' else .55
    for k,p in enumerate(L):
        if (p['v']=='B')!=(et=='B') or k%nb!=i: continue
        ech=(.38 if et=='B' else .55)*(.42 if J['mats'][p['m']]['n'][:2] in('gp','gb','gk','gm','gv','go','gd','gi','gc','gs') or J['mats'][p['m']]['n'] in('grouge','grayure') else 1); V,_,_=lire(p); P=V['p'].astype('f4'); N=V['n']/127.; a=np.where(np.abs(N[:,:1])<.9,[[1,0,0]],[[0,1,0]]); t=np.cross(N,a); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; b=np.cross(N,t); ao=np.zeros(len(P)); lu=np.zeros(len(P))
        for j in range(0,len(P),20000):
            q=slice(j,j+20000); O=P[q]+N[q].astype('f4')*.0022; DD=(H[None,:,0,None]*t[q,None]+H[None,:,1,None]*b[q,None]+H[None,:,2,None]*N[q,None]).astype('f4')
            d=s.run(np.repeat(O[:,None],n_,1).reshape(-1,3),DD.reshape(-1,3),query='DISTANCE').reshape(-1,n_); ao[q]=np.clip(d/ech,0,1).__pow__(.55).mean(1)
            for x,y,z,r in lam:
                w=np.array([x,y,z])-O; e=np.linalg.norm(w,axis=1); nl=(w*N[q]).sum(1)/(e+1e-6); f=.075*np.clip(.18+.82*nl,0,1)/(e*e+.012)*np.clip(1-e/1.15,0,1); ok=np.nonzero(f>.004)[0]
                if not len(ok): continue
                vu=np.zeros(len(ok))
                for _ in range(4):
                    c=np.array([x,y,z])+R.normal(size=(len(ok),3))*max(r,.012)*.45; dd=(c-O[ok]); l=np.linalg.norm(dd,axis=1); h=s.run(O[ok].astype('f4'),(dd/l[:,None]).astype('f4'),query='DISTANCE'); vu+=h>l-r*1.3-.004
                lu[q][ok]+=f[ok]*vu/4
        out[k]=(ao,lu)
    return out
if __name__=='__main__':
    res={}
    with Pool(4) as po:
        for r in po.imap_unordered(cuit,[('B',i,3) for i in range(3)]+[('A',0,1)]): res.update(r)
    # meme ombre de part et d'autre d'une decoupe
    KK=[k for k,q in enumerate(L) if J['mats'][q['m']]['n'].split('.')[0] in('pork','gras','maigre','red','wood','brass','gold','peau')]; A_=[]
    for k in KK: V=lire(L[k])[0]; A_.append(np.c_[np.round(V['p']*2e4).astype('i8'),np.round(V['n']/24.).astype('i8'),np.full(len(V),ord(L[k]['v']))])
    if KK:
        _,iv=np.unique(np.concatenate(A_),axis=0,return_inverse=True); iv=iv.ravel(); n_=np.bincount(iv); j=0
        for c in (0,1):
            w=np.concatenate([res[k][c] for k in KK]); w=(np.bincount(iv,w)/n_)[iv]; j=0
            for k in KK: l_=len(res[k][c]); res[k][c][:]=w[j:j+l_]; j+=l_
    print('cuisson',round(time.time()-t0),'s'); G=defaultdict(list)
    for k,p in enumerate(L): G[(p['v'],p['c'],p['g'],p['t'])].append(k)
    E=np.dtype([('p','<u2',3),('b','<u2'),('n','i1',3),('ao','u1'),('m','u1'),('id','u1'),('lu','u1'),('lv','u1')]); fb=open('/tmp/l3.bin','wb'); off=0; M=[]; al=[]
    for key,ks in sorted(G.items()):
        Vs=[];Is=[];Ls=[];n=0
        for k in ks:
            V,I,Lo=lire(L[k]); W=np.zeros(len(V),E); W['b']=L[k]['b']; W['m']=L[k]['m']; W['n']=V['n']; W['id']=V['id']; W['lv']=V['lv']; ao,lu=res[k]; W['ao']=np.clip(np.round(ao*255),2,255); W['ao'][section(V['p'][:,None],J['mats'][L[k]['m']]['n'],V['n'].astype('i4'))]=0; W['lu']=np.round(np.sqrt(np.clip(lu/4,0,1))*255); al.append(lu); Vs.append((V['p'],W)); Is.append(I+n); Ls.append(Lo+n); n+=len(V)
        if not n: continue
        P=np.concatenate([v[0] for v in Vs]); W=np.concatenate([v[1] for v in Vs]); lo=P.min(0); sc=float((P.max(0)-lo).max()); W['p']=np.round((P-lo)/sc*65535); I=np.concatenate(Is); Lo=np.concatenate(Ls)
        for b in (W.tobytes(),I.astype('<u4').tobytes(),Lo.astype('<u4').tobytes()): fb.write(b)
        M.append(dict(v=key[0],c=key[1],g=key[2],t=key[3],nv=n,ni=len(I),nl=len(Lo),lo=lo.tolist(),sc=sc,o=off)); off+=n*16+len(I)*4+len(Lo)*4
    al=np.concatenate(al); print('lum',np.percentile(al,[50,75,90,97,99.5])); json.dump(dict(ecran=J['ecran'],M=M,bones=J['bones'],mats=J['mats'],lum=J['lum'],gobs=J['gobs']),open('/tmp/l3.json','w')); print(len(M),'maillages',off/1e6,'Mo',round(time.time()-t0),'s')
