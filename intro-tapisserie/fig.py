"""fig.py : le dessin. Liste d'elements pour brod.c, outils de courbes, personnages articules facon Bayeux, betes, objets."""
import numpy as np, ctypes, math
_L=ctypes.CDLL('/home/claude/tap/libbrod.so'); _f=ctypes.POINTER(ctypes.c_float)
_L.render.argtypes=[_f,ctypes.c_int,_f,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.POINTER(ctypes.c_uint8),ctypes.c_float]
def hexl(h):
    h=h.lstrip('#'); v=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]); return tuple(np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4))
LIN=hexl('#DDCDAE')
# laines teintes (garance, gaude, guede)
C={k:hexl(v) for k,v in dict(bordeaux='#7A1B2B',garance='#A8402E',brique='#C06A42',or_='#D09A2E',paille='#E0BE68',olive='#6F7434',sauge='#98A271',vert='#3F6249',
  bleu='#355A6E',nuit='#1E2C44',ciel='#7C9CA6',encre='#25222B',brun='#5B3A26',brunf='#38241A',peau='#E3C39C',rose='#D08E7E',rosef='#A85F55',gris='#8B867C',grisf='#4C4B50',
  creme='#F1E6CC',violet='#5B3A6A',cuivre='#A9602B',noir='#201D25',noirl='#3D3944',brunl='#6A4229',ambre='#C67E1E',mousse='#F6EFDC',goblin='#7F9142',peauk='#7E4F33',peaub='#5A3524',peaur='#9A6642',peaum='#B98458').items()}
def cam(cx,cy,sc,rot=0,tx=0,ty=0,W=1920,H=1080,kf=.10,tf=0,lin=LIN):
    """cx,cy : point vise (unites) ; sc : px par unite ; tx,ty : bascule en perspective."""
    c,s=math.cos(rot)/sc,math.sin(rot)/sc
    M=np.array([[c,-s,cx-c*W/2+s*H/2],[s,c,cy-s*W/2-c*H/2],[0,0,1.]])
    P=np.array([[1,0,0],[0,1,0],[tx/W,ty/H,1-tx/2-ty/2]]); P/=P[2,2]; 
    T=np.array([[1,0,W/2],[0,1,H/2],[0,0,1.]]);Ti=np.array([[1,0,-W/2],[0,1,-H/2],[0,0,1.]])
    P2=np.array([[1,0,0],[0,1,0],[tx/W,ty/H,1.]]); M=M@T@P2@Ti; M/=M[2,2]
    return np.array([*M[0],*M[1],M[2,0],M[2,1],tf,kf,*lin],np.float32)
def render(arr,camv,W=1920,H=1080,S=2,bright=1.0):
    out=np.empty((H,W,3),np.uint8); a=np.ascontiguousarray(arr,np.float32)
    _L.render(a.ctypes.data_as(_f),len(a),camv.ctypes.data_as(_f),W,H,S,out.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)),bright); return out

# ------------------------------------------------------------------ courbes
def A(p): return np.asarray(p,np.float64).reshape(-1,2)
def cr(p,closed=False,n=7,t=.5):
    """Catmull-Rom."""
    p=A(p); m=len(p)
    if m<3: return p
    if closed: q=np.vstack([p[-1],p,p[0],p[1]]); k=m
    else: q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); k=m-1
    u=np.linspace(0,1,n,endpoint=False)[:,None]; o=[]
    P0,P1,P2,P3=q[:k,None],q[1:k+1,None],q[2:k+2,None],q[3:k+3,None]
    u=u[None]; r=.5*((2*P1)+(-P0+P2)*u+(2*P0-5*P1+4*P2-P3)*u*u+(-P0+3*P1-3*P2+P3)*u**3)
    r=r.reshape(-1,2)
    return r if closed else np.vstack([r,p[-1]])
def close(p): p=A(p); return np.vstack([p,p[:1]])
def arc(cx,cy,rx,ry=None,a0=0,a1=360,n=28):
    ry=rx if ry is None else ry; a=np.radians(np.linspace(a0,a1,n)); return np.stack([cx+rx*np.cos(a),cy+ry*np.sin(a)],1)
def ell(cx,cy,rx,ry=None,rot=0,n=26):
    p=arc(0,0,rx,ry,0,360,n+1)[:-1]; c,s=math.cos(rot),math.sin(rot); return p@np.array([[c,s],[-s,c]])+[cx,cy]
def rect(x,y,w,h): return A([[x,y],[x+w,y],[x+w,y+h],[x,y+h]])
def limb(pts,wid,n=6,cap=(1,1)):
    """membre fusele le long d'une ligne brisee lissee."""
    c=cr(pts,n=n) if len(pts)>2 else np.linspace(pts[0],pts[1],8); w=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(wid)),wid)[:,None]
    d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; nrm=np.stack([-d[:,1],d[:,0]],1)
    def cp(i,s):
        a0=math.atan2(nrm[i,1],nrm[i,0]); a=a0+s*np.linspace(0,math.pi,8)[1:-1]; return c[i]+w[i]*np.stack([np.cos(a),np.sin(a)],1)
    P=[c+nrm*w]
    if cap[1]: P.append(cp(-1,-1))
    P.append((c-nrm*w)[::-1])
    if cap[0]: P.append(cp(0,-1)[::1]*1.0+0 if False else (lambda a0:c[0]+w[0]*np.stack([np.cos(a0-np.linspace(0,math.pi,8)[1:-1]),np.sin(a0-np.linspace(0,math.pi,8)[1:-1])],1))(math.atan2(-nrm[0,1],-nrm[0,0])))
    return np.vstack(P)
def ik(a,b,l1,l2,bend=1):
    a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.hypot(*d); m=(l1+l2)*.999
    if L>m: b=a+d/L*m; d=b-a; L=m
    L=max(L,abs(l1-l2)+1e-3); x=(l1*l1-l2*l2+L*L)/(2*L); y=math.sqrt(max(l1*l1-x*x,0)); u=d/(np.hypot(*d)+1e-9); return a+u*x+np.array([-u[1],u[0]])*y*bend, b

HD=16
class DL:
    """liste d'affichage avec repere courant."""
    def __init__(s): s.e=[]; s.M=[np.eye(3)]; s.k=[1.0]; s.sd=1; s.boil=0; s.rng=np.random.default_rng(0)
    # repere
    def push(s,x=0,y=0,rot=0,sc=1,flip=False):
        c,q=math.cos(rot),math.sin(rot); m=np.array([[c*sc*(-1 if flip else 1),-q*sc,x],[q*sc*(-1 if flip else 1),c*sc,y],[0,0,1.]]); s.M.append(s.M[-1]@m); s.k.append(s.k[-1]*sc); return s
    def pop(s): s.M.pop(); s.k.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def T(s,p): m=s.M[-1]; return A(p)@m[:2,:2].T+m[:2,2]
    def _add(s,ty,p,col,o=(0,0),ang=0,tw=2.0,e1=0,e2=0,e3=0,e4=0,seed=None):
        q=s.T(p); m=s.M[-1]; oo=s.T([o])[0]; v=m[:2,:2]@np.array([math.cos(ang),math.sin(ang)]); a=math.atan2(v[1],v[0])
        if s.boil and ty in(3,): q=q+s.rng.normal(0,s.boil,q.shape)*.5+s.rng.normal(0,s.boil,2)*.4
        s.sd=(s.sd*7+13)%997; sd=s.sd if seed is None else seed
        if isinstance(col,str): col=C[col]
        s.e.append((np.array([ty,len(q),*col,oo[0],oo[1],a,tw,1.0,sd,e1,e2,e3,e4,0]),q))
    def fill(s,p,col,ang=0,tw=2.1,couch=14,o=None,seed=None):
        p=A(p); s._add(1,p,col,p.mean(0) if o is None else o,ang,tw,0,couch,seed=seed)
    def flat(s,p,col,ang=0,tw=1.6): s.fill(p,col,ang,tw,couch=-1)     # point lance serre, sans points de couchure (petites pieces, visages)
    def patch(s,p,col=LIN): s._add(2,p,col)
    def line(s,p,col='encre',w=2.5,seed=None,L=0): s._add(3,p,col,e1=w,e2=L,seed=seed)
    def loose(s,p,col='bordeaux',w=2.6): s._add(4,p,col,e1=w)
    def shadow(s,p,w=6,k=.45): s._add(6,p,(0,0,0),e1=w,e4=k)
    def metal(s,p,col,o,ang,hw): s._add(5,p,col,o,ang,e1=hw*s.k[-1])
    def shape(s,p,col,ang=0,oc='encre',w=2.5,tw=2.1,couch=14,o=None):
        s.fill(p,col,ang,tw,couch,o); s.line(close(p),oc,w)
    # reveal
    def mark(s): return len(s.e)
    def sew(s,i0,p,spread=.75,i1=None):
        """fait apparaitre les elements i0.. comme s'ils se cousaient, p de 0 a 1."""
        E=s.e[i0:i1]; n=len(E)
        if p>=1 or n==0: return
        for i,(h,q) in enumerate(E):
            a=i/max(n,1)*spread; h[9]*=min(max((p-a)/(1-spread),0),1)
    def arr(s,view=None):
        o=[]
        for h,q in s.e:
            if h[9]<=0: continue
            if view is not None:
                x0,y0,x1,y1=view
                if q[:,0].max()<x0 or q[:,0].min()>x1 or q[:,1].max()<y0 or q[:,1].min()>y1: continue
            o.append(h); o.append(q.ravel())
        return np.concatenate(o).astype(np.float32) if o else np.zeros(0,np.float32)

# ------------------------------------------------------------------ lettres (capitales brodees au point de tige)
_G={ # segments en unites 0..1 (y vers le bas, hauteur 1) ; 'w' largeur
'A':(.78,[[(0,1),(.39,0),(.78,1)],[(.14,.66),(.64,.66)]]),'B':(.6,[[(0,0),(0,1)],[(0,0),(.36,.02),(.5,.14),(.5,.34),(.34,.47),(0,.48)],[(.3,.48),(.52,.56),(.6,.74),(.5,.94),(.3,1),(0,1)]]),
'C':(.68,[[(.68,.14),(.5,.01),(.28,.02),(.08,.2),(0,.5),(.08,.8),(.28,.98),(.5,.99),(.68,.86)]]),'D':(.7,[[(0,0),(0,1)],[(0,0),(.32,.02),(.58,.16),(.7,.5),(.58,.84),(.32,.98),(0,1)]]),
'E':(.52,[[(.52,0),(0,0),(0,1),(.52,1)],[(0,.48),(.42,.48)]]),'F':(.5,[[(.5,0),(0,0),(0,1)],[(0,.48),(.4,.48)]]),
'G':(.72,[[(.68,.14),(.5,.01),(.28,.02),(.08,.2),(0,.5),(.08,.8),(.28,.98),(.5,.98),(.7,.86),(.7,.55),(.46,.55)]]),'H':(.66,[[(0,0),(0,1)],[(.66,0),(.66,1)],[(0,.48),(.66,.48)]]),
'I':(.12,[[(.06,0),(.06,1)]]),'J':(.3,[[(.3,0),(.3,.78),(.2,.96),(0,1.02)]]),'K':(.62,[[(0,0),(0,1)],[(.58,0),(0,.54)],[(.2,.38),(.62,1)]]),'L':(.5,[[(0,0),(0,1),(.5,1)]]),
'M':(.86,[[(0,1),(.1,0),(.43,.72),(.76,0),(.86,1)]]),'N':(.7,[[(0,1),(0,0),(.7,1),(.7,0)]]),'O':(.8,[[(.4,0),(.16,.08),(0,.36),(0,.64),(.16,.92),(.4,1),(.64,.92),(.8,.64),(.8,.36),(.64,.08),(.4,0)]]),
'P':(.56,[[(0,0),(0,1)],[(0,0),(.36,.02),(.54,.16),(.54,.38),(.36,.53),(0,.54)]]),'Q':(.8,[[(.4,0),(.16,.08),(0,.36),(0,.64),(.16,.92),(.4,1),(.64,.92),(.8,.64),(.8,.36),(.64,.08),(.4,0)],[(.5,.76),(.84,1.08)]]),
'R':(.62,[[(0,0),(0,1)],[(0,0),(.36,.02),(.54,.15),(.54,.36),(.36,.5),(0,.51)],[(.26,.51),(.62,1)]]),'S':(.52,[[(.5,.12),(.36,.01),(.16,.02),(.03,.15),(.05,.34),(.26,.48),(.46,.62),(.51,.82),(.38,.97),(.16,1),(0,.88)]]),
'T':(.68,[[(0,0),(.68,0)],[(.34,0),(.34,1)]]),'U':(.68,[[(0,0),(0,.68),(.1,.92),(.34,1),(.58,.92),(.68,.68),(.68,0)]]),'V':(.74,[[(0,0),(.37,1),(.74,0)]]),
'W':(1.0,[[(0,0),(.24,1),(.5,.24),(.76,1),(1,0)]]),'X':(.68,[[(0,0),(.68,1)],[(.68,0),(0,1)]]),'Y':(.7,[[(0,0),(.35,.5),(.7,0)],[(.35,.5),(.35,1)]]),'Z':(.6,[[(0,0),(.6,0),(0,1),(.6,1)]]),
"'":(.05,[[(.06,-.04),(0,.18)]]),',':(.05,[[(.06,.92),(0,1.14)]]),'.':(.03,[[(0,.96),(.03,1)]]),'-':(.34,[[(0,.5),(.34,.5)]]),'?':(.46,[[(0,.14),(.14,.01),(.34,.03),(.46,.2),(.38,.4),(.22,.54),(.22,.7)],[(.22,.94),(.24,.99)]]),
'+':(.6,[[(0,.5),(.6,.5)],[(.3,.2),(.3,.8)]]),':':(.03,[[(0,.3),(.03,.34)],[(0,.72),(.03,.76)]]),'0':(.6,[[(.3,0),(.06,.14),(0,.5),(.06,.86),(.3,1),(.54,.86),(.6,.5),(.54,.14),(.3,0)]]),'1':(.2,[[(0,.16),(.2,0),(.2,1)]]),'2':(.52,[[(.02,.2),(.14,.02),(.36,.01),(.5,.16),(.48,.36),(0,1),(.52,1)]]),'3':(.5,[[(.02,.12),(.2,0),(.42,.06),(.46,.28),(.22,.46),(.48,.6),(.5,.84),(.3,1),(0,.9)]]),'!':(.03,[[(0,0),(0,.7)],[(0,.94),(.02,.99)]])}
_AC={'É':('E',[[(.16,-.12),(.38,-.3)]]),'È':('E',[[(.38,-.12),(.16,-.3)]]),'Ê':('E',[[(.1,-.12),(.26,-.3),(.42,-.12)]]),'Ç':('C',[[(.4,1.0),(.46,1.12),(.34,1.2)]]),'Ô':('O',[[(.24,-.12),(.4,-.28),(.56,-.12)]]),'Ù':('U',[[(.4,-.12),(.2,-.3)]]),'Î':('I',[[(-.1,-.12),(.06,-.28),(.22,-.12)]]),'Â':('A',[[(.23,-.12),(.39,-.28),(.55,-.12)]]),'À':('A',[[(.46,-.12),(.26,-.3)]])}
_CUR=set('BCDGJOPQRSU?0')
def text_w(t,h,sp=.24):
    w=0
    for ch in t:
        if ch==' ': w+=.46*h; continue
        g=_G[_AC[ch][0] if ch in _AC else ch]; w+=(g[0]+sp)*h
    return w-sp*h
def text(d,t,x,y,h,col='nuit',w=3.3,anchor='l',sp=.24,cols=None,serif=True):
    """texte brode ; y = haut des lettres. Rend [(p0,p1)] des traits, dans l'ordre de couture."""
    if anchor=='m': x-=text_w(t,h,sp)/2
    if anchor=='r': x-=text_w(t,h,sp)
    r=np.random.default_rng(abs(hash(t))%9999 if False else sum(map(ord,t)))
    for i,ch in enumerate(t):
        if ch==' ': x+=.46*h; continue
        base,ext=(_AC[ch] if ch in _AC else (ch,[])); g=_G[base]; dy=r.uniform(-.025,.025)*h; c=cols[i%len(cols)] if cols else col
        for seg in g[1]+ext:
            p=A(seg)*h+[x,y+dy]+r.normal(0,.006*h,(len(seg),2))
            if base in _CUR and len(seg)>4: p=cr(p,n=5)
            d.line(p,c,w)
        if serif:
            for seg in g[1]:
                for e in((0,1),(-1,-2)):
                    a,b=A(seg)[e[0]]*h,A(seg)[e[1]]*h
                    if abs(a[0]-b[0])<.16*h and abs(a[1]-b[1])>.3*h and base not in 'O0QS': d.line(A([[a[0]-.085*h,a[1]],[a[0]+.085*h,a[1]]])+[x,y+dy],c,w*.8)
        x+=(g[0]+sp)*h
    return x
