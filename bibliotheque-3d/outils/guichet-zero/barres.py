"""Suit chaque baguette du faux plafond sur la photo redressée, station par station."""
import json
from surfaces import *
from rect import hp
from scipy.ndimage import median_filter
ref=cv2.imread('ref/ref.png');ppm=160;X0,X1,Y0,Y1=-9.5,-.6,2.8,10.3
w,h=int((X1-X0)*ppm),int((Y1-Y0)*ppm);X,Y=np.meshgrid(X0+(np.arange(w)+.5)/ppm,Y1-(np.arange(h)+.5)/ppm);Z=zplaf(np.c_[X.ravel(),Y.ravel()]);q=proj(np.c_[X.ravel(),Y.ravel(),Z]).astype(np.float32).reshape(h,w,2)
I=np.round(np.load('rendus/i.npy')[...,0]).astype(np.float32);idx=cv2.remap(I,q[...,0],q[...,1],cv2.INTER_NEAREST,borderValue=0);v=np.isin(idx,[S[k]['i'] for k in('pla_a','pla_b')]);v=cv2.erode(v.astype(np.uint8),np.ones((7,7)))>0
g=cv2.remap(cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY).astype(np.float32),q[...,0],q[...,1],cv2.INTER_CUBIC);d=(g-cv2.GaussianBlur(g,(0,0),9))*v
def suit(a,b,fixe,axe,port=.13):
    """axe 'y' : baguette le long de x à y=fixe"""
    o=[]
    for s in np.arange(a,b+.01,.2):
        if axe=='y': i=int((s-X0)*ppm);col=d[:,max(0,i-14):i+14];pr=col.mean(1);c=int((Y1-fixe)*ppm);ok=v[:,max(0,i-14):i+14].mean(1)
        else: i=int((Y1-s)*ppm);col=d[max(0,i-14):i+14];pr=col.mean(0);c=int((fixe-X0)*ppm);ok=v[max(0,i-14):i+14].mean(0)
        if pr.size<5 or not 0<=c<len(pr): continue
        k=int(port*ppm);l,r=max(0,c-k),min(len(pr),c+k+1);p=cv2.GaussianBlur(pr[l:r].reshape(-1,1),(1,0),sigmaX=.1,sigmaY=2).ravel();j=int(p.argmin())
        if ok[l:r].mean()>.9 and p[j]<-1.1: o.append((s,(Y1-(l+j+.5)/ppm) if axe=='y' else X0+(l+j+.5)/ppm,float(p[j])))
    return o
R_=[]
def garde(o,a,b,axe):
    if len(o)<3: return
    s,c,p=map(np.array,zip(*o));po=np.polyfit(s,c,1)
    for _ in range(8): e=np.abs(c-np.polyval(po,s));k=e<=max(.02,np.median(e)*2);po=np.polyfit(s[k],c[k],1)
    c2=median_filter(c,5);c2=np.where(np.abs(c2-np.polyval(po,s))<.05,c2,np.polyval(po,s));S_=np.r_[a,s,b] if a<s[0] else s;C2=np.r_[np.polyval(po,a),c2,np.polyval(po,b)] if a<s[0] else c2
    R_.append([(float(x),float(y)) if axe=='y' else (float(y),float(x)) for x,y in zip(S_,C2)]);print(axe,round(float(np.polyval(po,s.mean())),3),'pente',po[0].round(3),len(s),k.sum())
for y in(3.36,4.26,4.93,5.80,6.44,7.18,7.88,8.64,9.3): garde(suit(-9,-.7,y,'y'),-10,1.3,'y')
for x,a,b in((-2.53,2.8,6.42),(-1.13,2.8,4.28),(-3.41,5.84,6.44),(-4.75,4.95,7.2),(-5.88,5.65,10.2),(-6.63,6.42,7.2),(-3.85,3.36,4.15)): garde(suit(a,b,x,'x'),a-(.2 if a<3 else 0),b,'x')
json.dump(R_,open('barres.json','w'));o=np.clip(128+d*5,0,255).astype(np.uint8);o=cv2.cvtColor(o,cv2.COLOR_GRAY2BGR)
for r in R_: cv2.polylines(o,[np.int32([((x-X0)*ppm,(Y1-y)*ppm) for x,y in r])],False,(0,0,255),1)
cv2.imwrite('/tmp/ba.png',o)
