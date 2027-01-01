"""Toutes les surfaces planes du décor, avec leur repère : monde(s,t) -> point 3D ; s, t en mètres. Sert au maillage comme aux textures."""
import numpy as np
from decor import *
S={}
def ajoute(n,f,L,h,ppm,genre,uv=None): S[n]=dict(f=f,L=float(L),h=float(h),ppm=ppm,genre=genre,i=len(S)+1)
def mur(n,a,u,L,h,ppm,d=0,genre='mur',z0=0.,n_=None):
    a=np.array([*a,z0],float);u=np.array([*u,0.]);nn=np.array([-u[1],u[0],0.]);a=a+nn*d
    ajoute(n,lambda s,t:a+np.multiply.outer(s,u)+np.multiply.outer(t,[0,0,1.]),L,h,ppm,genre);S[n].update(a=a,u=u,n=nn)
PPM=dict(G=420,D=900,F=1000,L1=330,L2=230,L2r=230,L3=140,L4=110,L5=80,L6=70,R3=80,R2=150)
HP=.0665
for n,m in M.items():
    mur(n,m['a'],m['u'],m['L'],2.62,PPM[n])
    if n not in'DF': mur('p'+n,m['a'],m['u'],m['L']*(.86 if n=='L2r' else 1),HP,PPM[n],d=-.004,genre='plinthe')
G=M['G'];O=OUV
PC=-.06;ZC=float((surG(767,571.5,PC)[2]+surG(985,576,PC)[2])/2);EC=ZC-float((surG(767,582.3,PC)[2]+surG(985,588,PC)[2])/2);SC=sG(surG(767,577,PC));FC=.55
E3=np.array([*ug,0]);O3=np.array([*G['a'],0.])
def plan3(n,o,eu,ev,L,h,ppm,genre):
    o,eu,ev=[np.array(x,float) for x in(o,eu,ev)];ajoute(n,lambda s,t:o+np.multiply.outer(s,eu)+np.multiply.outer(t,ev),L,h,ppm,genre);S[n].update(o=o,eu=eu,ev=ev)
Z3=np.array([0,0,1.]);LO=2.4
plan3('embG',O3+E3*O['x0'],N3,Z3,O['e'],2.0,420,'embrasure')
plan3('embH',O3+E3*O['x0']+Z3*O['z1'],E3,N3,LO,O['e'],420,'embrasure')
plan3('compF',O3+E3*SC+N3*PC+Z3*(ZC-EC),E3,Z3,LO+.2,EC,420,'comptoir')
plan3('compH',O3+E3*SC+N3*PC+Z3*ZC,E3,N3,LO+.2,FC-PC,420,'comptoir')
mur('fondG',(O3+E3*FOND['s']+N3*O['e'])[:2],ng,FOND['d']-O['e'],2.62,330)
mur('fondB',(O3+E3*FOND['s']+N3*FOND['d'])[:2],ug,3.2,2.62,330)
ZON=dict(a=(-10.4,1.6,1.4,9.5,220),b=(-17.4,0,9.5,20.,110),c=(-34,-5,20.,45.,40))
for k,(x0,x1,y0,y1,ppm) in ZON.items():
    def fs(s,t,x0=x0,y0=y0): s,t=np.broadcast_arrays(s,t);return np.stack([x0+s,y0+t,0*s],-1)
    def fp(s,t,x0=x0,y0=y0):
        s,t=np.broadcast_arrays(s,t);x,y=x0+s,y0+t;q=np.c_[x.ravel(),y.ravel()];return np.stack([x,y,zplaf(q).reshape(x.shape)],-1)
    ajoute('sol_'+k,fs,x1-x0,y1-y0,ppm,'moquette');ajoute('pla_'+k,fp,x1-x0,y1-y0,ppm,'plafond')
def grille(n,ppm=None,pas=8):
    """carte texel -> pixel (x,y) de l'image ; le haut de la texture est t = h"""
    q=S[n];ppm=ppm or q['ppm'];w,h=max(8,int(q['L']*ppm)),max(8,int(q['h']*ppm));gs=np.linspace(0,q['L'],max(2,w//pas));gt=np.linspace(q['h'],0,max(2,h//pas))
    P=q['f'](gs[None,:],gt[:,None]) if n[:4]in('sol_','pla_') else np.stack([q['f'](gs,t) for t in gt])
    Q=(P.reshape(-1,3)-C)@R.T;z=Q[:,2];zz=np.where(z<.05,np.nan,z);m=np.stack([F*Q[:,0]/zz+724,F*Q[:,1]/zz+543],1).reshape(len(gt),len(gs),2)
    # agrandit 1/z·(x,y) serait plus juste ; un pas fin suffit
    X=(np.arange(w)+.5)/w*(len(gs)-1);Y=(np.arange(h)+.5)/h*(len(gt)-1);X,Y=np.meshgrid(X,Y);m=np.where(np.isnan(m),-1e6,m).astype(np.float32)
    return cv2.remap(m,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)
