"""Retrouve les groins gaufrés sur les murs : redresse, corrèle avec un groin type, garde les sommets."""
import cv2,numpy as np,json
from cam import *
from rect import plan,hp,ref
def groin(ppm,w=.062,h=.040):
    """relief d'un groin : bourrelet ovale et deux narines (hauteur 0..1)"""
    n=int(.1*ppm);y,x=np.mgrid[0:n,0:n];x=(x-n/2+.5)/ppm;y=(y-n/2+.5)/ppm
    a,b=w/2,h/2;r=np.sqrt((abs(x/a))**2.4+(abs(y/b))**2.4)**(1/1.2);e=(r-1)*min(a,b)
    s=.0035;z=np.exp(-(e/s)**2);z+=.25*(e<0)*(1-np.exp(-(e/s)**2))
    for k in(-1,1): z+=.9*np.exp(-(((x-k*.011)/.0042)**2+(y/.0045)**2))
    return z
def murs():
    gz=surz(606.5,765,0);gd=surz(985,794,0);g=(gd-gz)/np.linalg.norm(gd-gz)
    def prof(x,y,d): r=ray(x,y);return C+r*d
    pr=prof(984,543,2.56);pl=prof(83,543,2.07);l1=surz(90,758,0);l1d=surz(190,733,0);a1=(l1d-l1)/np.linalg.norm(l1d-l1)
    return dict(guichet=((*gz[:2],2.45),g,1.9,2.45,500),droite=((pr[0],pr[1],2.55),np.array([1,0,0.]),1.05,2.2,700),
        gauche=((pl[0]-0.02,pl[1]-.5,2.35),np.array([0,1,0.]),.5,1.9,700),l1=((*(l1-a1*.1)[:2],2.45),a1,1.3,2.45,500))
if __name__=='__main__':
    for n,(o,u,L,h,ppm) in murs().items(): cv2.imwrite(f'/tmp/m_{n}.png',hp(plan(o,u,(0,0,-1),L,h,ppm),12*ppm/500,8));print(n,o,u)
