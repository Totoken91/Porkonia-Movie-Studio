"""salle.py : plans de la salle du tribunal (A recul, B les trois juges, D derriere les juges)."""
import ctypes,numpy as np,cv2,os
from film import *
_S=ctypes.CDLL('/home/claude/tap/libsalle.so'); _f=ctypes.POINTER(ctypes.c_float); _S.salle.argtypes=[_f,_f,ctypes.c_float,_f,ctypes.c_int,ctypes.c_int,_f,ctypes.c_int,ctypes.c_int,_f,ctypes.c_int,ctypes.c_int,_f]
CX,CY,CS=camera(TCUT); U0=CX
def lin(im): x=im.astype(np.float32)/255; return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
def textures():
    fn='/home/claude/tap/tex.npz'
    if not os.path.exists(fn):
        s0.t=TCUT; UA,UB=U0-1640,U0+1640; s=2.7; W=int((UB-UA)*s); parts=[]; n=5; w=W//n
        for i in range(n):
            cx=UA+(i+.5)*w/s; v=(cx-w/s/2-90,-20,cx+w/s/2+90,520); a=np.concatenate([frame_list(TCUT,v),extra(TCUT,v)]); parts.append(render(a,cam(cx,250,s,0,0,0,w,int(500*s),.11,TCUT),w,int(500*s),2))
        big=np.hstack(parts); UB=UA+big.shape[1]/s; s=5.2; w=int(680*s); v=(U0-460,-20,U0+460,520); a=np.concatenate([frame_list(TCUT,v),extra(TCUT,v)]); cl_=render(a,cam(U0,250,s,0,0,0,w,int(500*s),.11,TCUT),w,int(500*s),2); np.savez(fn,big=big,cl=cl_,U=np.array([U0,UA,UB,U0-w/s/2,U0+w/s/2],np.float32)); cv2.imwrite('/tmp/tex.jpg',cv2.resize(big,None,fx=.22,fy=.22,interpolation=cv2.INTER_AREA)[...,::-1])
    z=np.load(fn); return np.ascontiguousarray(lin(z['big'])),np.ascontiguousarray(lin(z['cl'])),z['U']
_T=None
TB=P['juges'][0]-.28; TU=P['jamais'][0]-.25; TD=P['final'][0]-.62; TX_=P['final'][1]+.42          # coupes : juges, decousus, derriere les juges, noir
def rendu3d(c,g,t,W,H):
    global _T
    if _T is None: _T=textures()
    b,k,U=_T; o=np.empty((H,W,3),np.float32); p=lambda a:np.ascontiguousarray(a,np.float32).ctypes.data_as(_f); ca,ga,ua=[np.ascontiguousarray(x,np.float32) for x in(c,g,U)]
    _S.salle(p(ca),p(ga),float(t),p(b),b.shape[1],b.shape[0],p(k),k.shape[1],k.shape[0],p(ua),W,H,o.ctypes.data_as(_f)); return o
D0_=1080/CS*.012/2*1.9
def plan(t):
    if t<TB: # A : recul depuis le fil casse
        u=pr(t,TCUT,TB-.15); e=ea(u); k=ea(u); z=D0_*math.exp(math.log(16.6/D0_)*e); y0=8.2-CY*.012; y=lerp(y0,2.5,ea(pr(u,.12,1))); ty=lerp(y0,3.45,ea(pr(u,.05,.95)))
        w=lerp(1.0,.10,ea(pr(t,TCUT+.15,TCUT+2.3))); return [.35*math.sin(u*2.2),y,z,0,ty,0,1.9],[w,ea(pr(t,TCUT+1.3,TCUT+3.0)),.0,.9*ea(pr(t,TCUT+.4,TCUT+2.0)),0,0,0]
    if t<TU: # B : les trois juges
        u=pr(t,TB,TU); e=u*u*(3-2*u)*.5+u*.5; T3=P['juges'][0]+.05; j=[ea(pr(t,T3+.05,T3+.16)),ea(pr(t,P['conseil'][0]+.02,P['conseil'][0]+.14)),ea(pr(t,T3+.62,T3+.73))]
        pu=ea(pr(t,P['triporcat'][0]-.5,P['triporcat'][1])); return [lerp(-2.6,-.3,ea(u)),lerp(1.5,3.0,e)+pu*.9,lerp(8.6,10.4,e)+pu*1.5,0,lerp(8.0,8.8,e)+pu*.9,ZJ_,lerp(1.50,1.68,e)+pu*.42],[.05,.0,.50+.5*ea(pr(t,TB,TB+1)),.5,j[0],j[1],j[2]]
    u=pr(t,TD,TX_); e=.5*u+.5*ea(u); return [lerp(-3.5,-3.1,e),lerp(15.6,14.9,e),lerp(28.6,27.4,e),lerp(-.4,-.1,e),lerp(3.6,2.9,e),ZK_,lerp(1.75,2.05,e)],[.17,1.2,.10,1.0,.05,.06,.05]
ZJ_,ZK_=22.0,9.0
def grade(o,t):
    """courbe douce, halo, grain leger -> 8 bits"""
    H,W=o.shape[:2]; s=cv2.resize(np.clip(o-.55,0,2.5),(W//4,H//4),interpolation=cv2.INTER_AREA); h=cv2.GaussianBlur(s,(0,0),W/4*.012)*.6+cv2.GaussianBlur(s,(0,0),W/4*.045)*.4
    x=o+.38*cv2.resize(h,(W,H),interpolation=cv2.INTER_LINEAR); x=np.where(x>.72,.72+(1-np.exp(-(x-.72)/.28))*.28,x); x=np.clip(x,0,1); x=np.where(x<=.0031308,12.92*x,1.055*np.power(x,1/2.4)-.055)
    return x*255
if __name__=='__main__':
    import sys,time
    for i,a in enumerate(sys.argv[1:]):
        t=float(a); t0=time.time(); c,g=plan(t); im=grade(rendu3d(c,g,t,960,540),t); print(t,round(time.time()-t0,1)); cv2.imwrite(f'/tmp/h{i}.jpg',np.clip(im,0,255).astype(np.uint8)[...,::-1])
