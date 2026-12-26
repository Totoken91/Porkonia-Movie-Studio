"""Finition : fond planete, halos, eclat du soleil, etalonnage."""
import sys,subprocess,numpy as np,cv2,OpenEXR,math
F=np.float32
def rd(p): return np.array(OpenEXR.File(p).channels()['RGBA'].pixels,F)
def q2m(q): 
    w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
SUN=np.array([0.166851,0.978008,0.125145])
def planet(W,H,f,M,dr=0):
    b=list(M[:,0])+list(-M[:,2])+list(M[:,1])
    return np.frombuffer(subprocess.run(['./planet',str(W),str(H),'0',str(f)]+['%.7f'%x for x in b]+[str(dr)],stdout=subprocess.PIPE).stdout,F).reshape(H,W,3)
def blur(a,s):
    if s<3: return cv2.GaussianBlur(a,(0,0),s)
    k=min(8,max(2,int(s/2.5))); h,w=a.shape[:2]; q=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k),(w,h),interpolation=cv2.INTER_LINEAR)
def bloom(x,H,th=.9,g=1.0):
    k=H/1080; b=np.minimum(np.maximum(x-th,0),14); out=x.copy()
    for s,w in ((2.2,.30),(7,.16),(22,.075),(70,.035)): out+=blur(b,s*k)*w*g
    a=np.minimum(np.maximum(x-2.2,0),10); h,w=a.shape[:2]; q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),sigmaX=55*k,sigmaY=.6); out+=cv2.resize(q,(w,h))*np.array([.55,.62,1.0],F)*.16*g  # trainee anamorphique
    return out
_g={}
def flare(W,H,cx,cy,vis,k=1.0):
    """soleil + eclat ; vis : part visible (0..1)"""
    if vis<=.002: return 0
    y,x=np.mgrid[0:H,0:W].astype(F); s=H/1080; dx,dy=(x-cx)/s,(y-cy)/s; r=np.sqrt(dx*dx+dy*dy)+1e-3; a=np.arctan2(dy,dx)
    core=np.exp(-(r/9)**2)*60*vis+vis*(26/(r+6))**2.0*1.1+vis*.16*np.exp(-r/160)
    st=0
    for i,(an,L,wd) in enumerate([(0.30,1.0,1.0),(1.35,.75,.9),(2.40,.55,.8),(-.75,.5,.7),(.82,.35,.6),(1.9,.35,.6)]):
        u=dx*math.cos(an)+dy*math.sin(an); v=-dx*math.sin(an)+dy*math.cos(an); st=st+np.exp(-(v/(1.3*wd+np.abs(u)*.002))**2)*np.exp(-np.abs(u)/(62*L*vis+6))*1.25*L
    an=np.exp(-(dy/2.0)**2)*np.exp(-np.abs(dx)/300)*.55*vis
    o=core[...,None]*np.array([1,.80,.55],F)+(st*vis)[...,None]*np.array([1,.86,.66],F)+an[...,None]*np.array([.45,.62,1],F)
    # reflets internes
    ox,oy=W/2-cx,H/2-cy
    for t,R,c,al in ((.55,26,(1,.5,.25),.05),(1.25,60,(.3,.7,1),.022),(1.6,16,(1,.7,.3),.07),(2.05,110,(.9,.35,.45),.016)):
        rr=np.hypot(x-(cx+ox*t),y-(cy+oy*t))/s; d=np.clip((R-rr)/3,0,1)*(.45+.55*(rr/R)**3); o=o+(d*al*vis)[...,None]*np.array(c,F)
    return o*k
def grade(x,exp=1.0,sat=1.06):
    x=np.maximum(x,0)*exp; a,b,c,d,e=2.51,.03,2.43,.59,.14; x=x*.62
    m=x@np.array([.2126,.7152,.0722],F); x=np.maximum(m[...,None]+(x-m[...,None])*sat,0)
    # desature les tres hautes lumieres
    p=x.max(2,keepdims=True); w=np.clip((p-1.2)/9,0,.75); x=x*(1-w)+p*w
    y=np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1)**(1/2.2)
    return y
def finish(y,f,W,H,vg=.22,gr=.008):
    if (W,H) not in _g:
        yy,xx=np.mgrid[0:H,0:W].astype(F); r=((xx/W-.5)**2+(yy/H-.5)**2)/.5; _g[(W,H)]=(1-vg*r**1.4*2)[...,None]
    n=np.random.default_rng(f).normal(0,1,(H,W)).astype(F); n=cv2.GaussianBlur(n,(0,0),.7)*1.6
    # aberration legere sur les bords
    z=1.0009; M=np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]]); y=y.copy(); y[...,0]=cv2.warpAffine(y[...,0],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    y=y*_g[(W,H)]+n[...,None]*gr*(.35+.65*(1-y))
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def space(p,cam,f,t,W,H,raw=False):
    """cam = (loc, quat, focale)"""
    a=p if isinstance(p,np.ndarray) else rd(p); 
    if a.shape[1]!=W: a=np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4 if a.shape[1]<W else cv2.INTER_AREA),0)
    al=np.clip(a[...,3:4],0,1); M=q2m(cam[1]); bg=cv2.resize(planet(W*3//2,H*3//2,cam[2],M,t*.0006),(W,H),interpolation=cv2.INTER_AREA)*np.array([.80,.95,1.12],F)*.85
    x=a[...,:3]+bg*(1-al)
    v=SUN@M; 
    if v[2]<-.2:
        cx=(v[0]/-v[2]*cam[2]*H/2)+W/2; cy=H/2-(v[1]/-v[2]*cam[2]*H/2); R=int(9*H/1080)+2; X,Y=int(cx),int(cy)
        if -200<cx<W+200 and -200<cy<H+200:
            y0,y1,x0,x1=max(Y-R,0),min(Y+R,H),max(X-R,0),min(X+R,W); vis=float(1-al[y0:y1,x0:x1].mean()) if y1>y0 and x1>x0 else .0
            if not(0<=cx<W and 0<=cy<H): vis=.6
            x=x+flare(W,H,cx,cy,vis)
    x=bloom(x,H)
    return x if raw else grade(x)
