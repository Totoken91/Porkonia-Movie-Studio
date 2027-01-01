import cv2,numpy as np
from cam import *
ref=cv2.imread('./ref/ref.png')
def plan(o,u,v,L,Hh,ppm,src=ref,inter=cv2.INTER_CUBIC):
    """image redressée d'un rectangle du monde : origine o, axes u et v (m)"""
    o,u,v=map(lambda a:np.array(a,float),(o,u,v));w,h=int(L*ppm),int(Hh*ppm)
    P=proj(np.array([o,o+u*L,o+u*L+v*Hh,o+v*Hh]));M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(P+.5))
    return cv2.warpPerspective(src,M,(w,h),flags=inter|cv2.WARP_INVERSE_MAP,borderValue=0)
def hp(a,s=8,k=5):
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32);d=(g-cv2.GaussianBlur(g,(0,0),s));return np.clip(128+k*d,0,255).astype(np.uint8)
if __name__=='__main__':
    c=plan((-8,10.5,H),(1,0,0),(0,-1,0),8,8,100);cv2.imwrite('/tmp/plaf.png',np.vstack([c]));cv2.imwrite('/tmp/plafh.png',hp(c,6,6))
    gz=surz(606.5,765,0);gd=surz(985,794,0);g=(gd-gz)/np.linalg.norm(gd-gz)
    m=plan((*gz[:2],2.45),g,(0,0,-1),1.9,2.45,400);cv2.imwrite('/tmp/mur.png',hp(m,10,6))
    print(np.linalg.norm(gd-gz))
    for x,y in((1010,540),(1420,540),(90,543),(5,543),(606,500),(985,500)): print(x,ray(x,y))
    # profondeur dans l'axe du mur du guichet
    for p in(gz,gd): print('prof',((p-C)@R.T)[2])
