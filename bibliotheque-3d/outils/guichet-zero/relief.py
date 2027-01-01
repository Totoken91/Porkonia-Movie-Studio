"""Relief du papier peint : groins gaufrés aux endroits mesurés sur la référence, quinconce régulier ailleurs."""
import numpy as np,cv2,json
from surfaces import *
from groins import groin,hp
ref=cv2.imread('ref/ref.png')
out={}
_m=cv2.imread('/tmp/m_droite.png',0).astype(np.float32);_P=[cv2.resize(cv2.GaussianBlur(_m[y-32:y+32,x-42:x+42],(0,0),1.2),(36,28),interpolation=cv2.INTER_AREA) for x,y in((122,935),(208,866),(289,935),(374,1001),(204,1006),(289,797),(206,731),(374,863))]
TM=np.mean(_P,0);TM-=TM.mean();TM=TM.astype(np.float32);cv2.imwrite('/tmp/tm.png',cv2.resize(np.clip(128+TM*2,0,255).astype(np.uint8),None,fx=8,fy=8))
for n,q in S.items():
    if q['genre']!='mur': continue
    ppm=300;g=grille(n,ppm);im=hp(cv2.remap(ref,g[...,0],g[...,1],cv2.INTER_CUBIC,borderValue=(128,128,128)),7,6).astype(np.float32)
    vis=((g[...,0]>0)&(g[...,0]<1447)&(g[...,1]>0)&(g[...,1]<1085));t=TM
    c=cv2.matchTemplate(np.where(vis,im,128).astype(np.float32),t,cv2.TM_CCOEFF_NORMED);k=14;kx=18;H_,W_=c.shape
    # meilleur quinconce
    best=(-9,);er=cv2.erode(vis.astype(np.uint8),np.ones((15,15),np.uint8),borderValue=0)[14:14+H_,18:18+W_];c=np.where(er>0,np.clip(c,0,.6),0).astype(np.float32);pz=.1985*ppm
    def noeuds(x0,y0):
        o=[]
        for i in range(-2,int(W_/px*2)+4):
            for j in range(-2,int(H_/pz)+3):
                x,y=x0+i*px/2,y0+j*pz+(i%2)*pz/2
                if 0<=x<W_ and 0<=y<H_:o.append((x,y))
        return np.array(o)
    cb=cv2.GaussianBlur(c,(0,0),3)
    if er.sum()<50: best=(0,.22*ppm,.05*ppm,.08*ppm)
    else:
        for px in np.arange(.212,.246,.004)*ppm:
            for x0 in np.arange(0,px,3):
                for y0 in np.arange(0,pz,3):
                    N=noeuds(x0,y0).astype(int);k_=er[N[:,1],N[:,0]]>0
                    if k_.sum()<4: continue
                    v=cb[N[:,1],N[:,0]][k_].mean()
                    if v>best[0]:best=(v,px,x0,y0)
    px=best[1]
    N=noeuds(*best[2:]);o=[];nb=0;print(n,'pas',round(px/ppm,3),end=' ')
    for x,y in N:
        x,y=int(x),int(y);r=12;a,b_=max(0,x-r),max(0,y-r);w=c[b_:y+r+1,a:x+r+1];_,v,_,(i,j)=cv2.minMaxLoc(w)
        if v>.3:x,y=a+i,b_+j;nb+=1
        o.append(((x+kx)/ppm,q['h']-(y+k)/ppm))
    out[n]=o;print(n,round(best[0],3),len(o),'mesurés',nb)
    if n in 'GDF':
        b=im.astype(np.uint8);[cv2.circle(b,(int(s*ppm),int((q['h']-z)*ppm)),14,255,1) for s,z in o];cv2.imwrite(f'/tmp/det{n}.png',b[:, :700])
json.dump(out,open('tex/groins.json','w'))
