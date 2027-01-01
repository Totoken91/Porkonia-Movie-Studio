import numpy as np
F,Yw,Pt,Rl=1522.42149,-.42676189,.04951806,-.01013939; H=2.50; HC=H*1.40088915/2.40088915      # focale (px, image de 1448), lacet, piqué, roulis ; plafond ; œil
def rot(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r); M=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
    return np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]])@M
R=rot(Yw,Pt,Rl); C=np.array([0,0,HC])
def ray(x,y): d=R.T@np.array([(x-724)/F,(y-543)/F,1]); return d
def surz(x,y,z): d=ray(x,y); return C+d*(z-HC)/d[2]
def surp(x,y,p,n): d=ray(x,y); n=np.array(n,float); return C+d*((np.array(p)-C)@n)/(d@n)
def proj(P): q=(np.atleast_2d(P)-C)@R.T; return np.stack([F*q[:,0]/q[:,2]+724,F*q[:,1]/q[:,2]+543],1)
