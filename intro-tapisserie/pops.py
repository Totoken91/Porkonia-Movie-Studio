"""pops.py : cherche ce qui apparait / disparait d'un coup. Chaque couche animee est rendue seule, camera fixe, 12 i/s."""
import sys,os
src=sys.argv[1] if len(sys.argv)>1 else '/home/claude/tap'; sys.path.insert(0,src)
import numpy as np,cv2,math
import film as F
from film import *
print('source',F.__file__)
Z=.6; H_=int(560*Z)
# fenetres de temps ou chaque x est visible
TT=np.arange(0,TCUT,1/12); CAM=[camera(t) for t in TT]
K_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(6,6)); out=[]
def rend(a,x0,x1): 
    W_=int((x1-x0)*Z); return render(a,cam((x0+x1)/2,250,Z*1920/W_ if False else Z,0,0,0,W_,H_,0,0),W_,H_,1)
for n,sc in enumerate(S):
    if sc.x0>20000: continue
    vis=[t for t,(cx,cy,s) in zip(TT,CAM) if cx-960/s<sc.x1 and cx+960/s>sc.x0]
    if not vis: continue
    for li,L in enumerate(sc.L):
        if L[0]!='dy': continue
        pa,pb=max(sc.x0-150,-300),sc.x1+150; prev=None; zero=None
        W_=int((pb-pa)*Z)
        zero=rend(np.zeros((0,),np.float32),pa,pb) if n==-1 else None
        for t in vis:
            tq=math.floor(t*12+1e-6)/12; p=1 if L[2] is None else pr(t,L[2][0],L[2][0]+L[2][1])
            if p<=0: prev=None; continue
            s0.t=t; d=DL(); d.rng=np.random.default_rng(int(tq*12)); L[1](d,tq)
            if p<1: d.sew(0,p,L[3])
            a=d.arr((pa,-40,pb,540)); 
            # masque encre : meme liste dessinee sur la toile nue
            if len(a)==0: m=np.zeros((H_,W_),np.uint8)
            else:
                im=rend(a,pa,pb).astype(np.int16); 
                if zero is None: zero=rend(d.arr((9e6,0,9e6+1,1)) if False else a[:0],pa,pb).astype(np.int16)
                m=(np.abs(im-zero).max(2)>34).astype(np.uint8)
            if prev is not None and p>=1 and pp>=1:
                cx,cy,s=CAM[int(round(t*12))] if int(round(t*12))<len(CAM) else CAM[-1]
                for sg,(u,v) in (('+',(m,prev)),('-',(prev,m))):
                    q_=cv2.morphologyEx(((u==1)&(cv2.dilate(v,K_)==0)).astype(np.uint8),cv2.MORPH_OPEN,K_)
                    k,lab,st,ce=cv2.connectedComponentsWithStats(q_)
                    for j in range(1,k):
                        X=pa+ce[j][0]/Z; Y=250+(ce[j][1]-H_/2)/Z
                        if abs(X-cx)<960/s+20 and abs(Y-cy)<540/s+10 and st[j][4]>70: out.append((round(t,2),L[1].__name__,sg,int(X),int(Y),int(st[j][4]/Z/Z)))
            prev=m; pp=p
out.sort(key=lambda z:(z[1],z[0])); 
import collections; g=collections.defaultdict(list); [g[o[1]].append(o) for o in out]
for k,v in g.items(): print(k,len(v)); [print('   ',*o) for o in sorted(v,key=lambda z:-z[5])[:int(os.environ.get('N',9))]]
