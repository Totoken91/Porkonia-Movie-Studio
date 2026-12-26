# scintillement : residu entre une image et ses voisines recalees par flux optique (tons finis, 0-255)
import sys; from comp import *
def ton(p,H=720): x=np.maximum(rd(p)[...,:3],0); return grade(bloom(x,H,.9,1.0),1.04)
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
g8=lambda y:(cv2.cvtColor(y.astype(np.float32),cv2.COLOR_RGB2GRAY)*255).clip(0,255).astype(np.uint8)
def recale(b,ga,gb):
    fl=D.calc(ga,gb,None); h,w=ga.shape; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); return cv2.remap(b,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def scint(L):
    """residu |milieu - moyenne des voisines recalees|, floute a 2 px (ce que l'oeil voit clignoter), en niveaux sur 255"""
    a,b,c=L; ga,gb,gc=map(g8,L); r=b-.5*(recale(a,gb,ga)+recale(c,gb,gc)); r=cv2.GaussianBlur(r,(0,0),2)*255; return np.abs(r).mean(2)
if __name__=='__main__':
    V=[]
    for n,f in (('boule',40),('salle',50),('salle',80),('sel',60),('oeil',50),('route',50),('tunnel',50),('sommet',40),('ecran',60),('dessus',30),('jambons',30),('repas',40)):
        L=[ton(f'x/{n}/{f+i:04d}.exr') for i in (-1,0,1)]; r=scint(L); print(n,f,'moy %.2f  p90 %.2f  p99 %.2f'%(r.mean(),np.percentile(r,90),np.percentile(r,99)),flush=True); V.append(cv2.resize(np.clip(r*20,0,255).astype(np.uint8),(480,360)))
    cv2.imwrite('/tmp/a.jpg',np.vstack([np.hstack(V[i:i+4]) for i in (0,4,8)]))
