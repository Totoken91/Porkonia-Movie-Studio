"""cine.py : version cinema a 60 i/s. Les poses restent a 12 par seconde ; chaque pose est rendue une fois en plus large, puis la camera glisse dessus a 60 i/s."""
import os,sys,subprocess,time,ctypes,math
import numpy as np,cv2
import film as F
from film import *
cv2.setNumThreads(1); FPS=30; W,H=1920,1080; LW,LH=480,270; AW,AH=960,540; SEG=30
_P=ctypes.CDLL('/tmp/tap/libpost.so'); _f=ctypes.POINTER(ctypes.c_float); _u=ctypes.POINTER(ctypes.c_uint8); fp=lambda a:a.ctypes.data_as(_f); up=lambda a:a.ctypes.data_as(_u)
TB_=P['juges'][0]-.28; TU=P['jamais'][0]-.25; TD=P['final'][0]-.62; TX_=P['final'][1]+.42; T3=P['juges'][0]+.05; NF=int(round((FIN+1.3)*FPS)); FX0=.17
# ---------------------------------------------------------------- camera adoucie : les grands trajets partent plus tot et arrivent plus tard
Kc=[list(k) for k in F.K]
for i in range(1,len(Kc)-1):
    a,b=Kc[i],Kc[i+1]
    if b[1]-a[1]>330: 
        g0=(a[0]-Kc[i-1][0]); g1=(Kc[i+2][0]-b[0]) if i+2<len(Kc) else 1; a[0]-=min(.42,g0*.30); b[0]+=min(.55,g1*.34)
_K=np.array(Kc,float); F.K[:]=[tuple(k) for k in Kc]; F._px,F._py=[PchipInterpolator(_K[:,0],_K[:,k]) for k in(1,2)]; F._ps=PchipInterpolator(_K[:,0],np.log(_K[:,3]))
# ---------------------------------------------------------------- secousses
def choc(t,t0,a,d=.35,f=17): u=t-t0; return 0 if u<0 or u>d*6 else a*math.exp(-u/d)
def nz(t,k): return math.sin(t*61.3+k*2.1)*.5+math.sin(t*97.7+k*5.3)*.3+math.sin(t*37.1+k*1.7)*.4
BP=60/118
BALAYAGE=False                                                        # reflet qui traversait l'ecran toutes les 3 s : retire (Kenny, 25/12/2026)
RAYONS=.30                                                            # rayons fixes qui defilent quand la camera avance : attenues (1 = V5 d'origine)
def force(t):
    c=camera(t)[0] if t<TCUT else 1e9; pr_=lambda x,r:max(0,1-abs(c-x)/r)
    a=4.2*pr_(2850,520)*ea(pr(t,12.6,13.6))*ea(pr(18.4-t,0,1))+choc(t,TT0,9)+7*ea(pr(t,P['dragon'][0]+1.7,P['dragon'][0]+1.9))*(1-.65*ea(pr(t,P['dragon'][0]+2.1,P['dragon'][0]+3.4)))*pr_(9790,480)
    a+=2.6*pr_(GC[3],420)+choc(t,P['bernis'][0]+.1,8)+3.4*max(0,1-((t/BP)%1)*2.6)*pr_(GC[4],420)+choc(t,P['fatbass2'][0]+.75,15,.6)+choc(t,P['jox'][0]+.75,7)+choc(t,P['jox'][0]+3.10,30,.3)+choc(t,P['retenez'][0],6)
    for k,x in enumerate((TF+.62,TF+.95,TF+1.28)): a+=choc(t,x,(11,9,14)[k],.14)
    a+=choc(t,TS1,16,.22)+choc(t,T3+.05,9,.3)+choc(t,T3+.62,9,.3)+choc(t,P['conseil'][0]+.02,17,.4); return a
def secousse(t):
    a=force(t); return nz(t,0)*a,nz(t,1)*a*.8,nz(t,2)*a*.00022,1+a*.0011+.004
# ---------------------------------------------------------------- lumiere par lieu : x, ambiance, puis sources (dx,y,rayon,r,g,b)
SC=[(-300,(.60,.48,.40)),(450,(.60,.48,.40)),(1230,(.66,.58,.50)),(1900,(.70,.60,.46)),(2500,(.46,.31,.29)),(3150,(.44,.30,.30)),(3480,(.36,.50,.52)),(4060,(.58,.45,.36)),(5200,(.46,.34,.27)),(6450,(.52,.47,.46)),(6900,(.52,.49,.50)),(7480,(.60,.46,.40)),(8240,(.26,.37,.66)),(9010,(.44,.36,.40)),(9790,(.31,.24,.28)),(10560,(.44,.55,.38)),(11140,(.34,.35,.52)),
    (GC[0],(.46,.33,.34)),(GC[1],(.36,.44,.42)),(GC[2],(.60,.68,.80)),(GC[3],(.40,.27,.25)),(GC[4],(.22,.38,.58)),(GC[5],(.40,.42,.52)),(14860,(.34,.30,.33)),(15760,(.50,.40,.32)),(16150,(.44,.38,.38)),(16330,(.36,.35,.46)),(17000,(.34,.34,.46)),(20000,(.52,.54,.64)),(24000,(.52,.54,.64))]
_sx=np.array([s[0] for s in SC],float); _sc=np.array([s[1] for s in SC],float)
def fl(t,k): return 1+.10*math.sin(t*9.1+k)+.07*math.sin(t*15.7+k*3)+.05*math.sin(t*23.3+k*7)
def allume(t,t0): u=t-t0; return .12 if u<0 else min(1,.12+u/.10)*(1+1.1*math.exp(-u/.16))
def lampes(t):
    L=[]; ad=lambda x,y,r,c,g=1.:L.append((x,y,r,c[0]*g,c[1]*g,c[2]*g))
    if t<7: p,_=tip(titleL(t)); ad(p[0]+18,p[1]-10,170,(.95,.66,.38),fl(t,1)); ad(450,300,560,(.62,.48,.32),ea(pr(t,3.2,5.4)))
    ad(1230,210,430,(.70,.56,.36)); ad(1980,150,470,(.86,.66,.34))
    for i,x in enumerate((2380,2700,3060)): ad(x,430,300,(1.15,.50,.20),fl(t,i*2)**2)
    ad(3480,330,360,(.42,.95,.86),.35+.9*ea(pr(t,P['morts'][0]+.5,P['morts'][0]+1.6)))
    ad(4050,250,330,(1.0,.72,.40)); ad(4400,260,230,(.7,.52,.32))
    for i in range(9): x=4560+i*180; ad(x,310,170,(1.05,.66,.30),fl(t,i)*ea(pr(t,quand(x),quand(x)+.4)))
    for x,k in zip(PX,(P['pbt'][0],P['pbt'][0]+1.05,P['pbt'][0]+2.1)): ad(x,230,190,(1.0,.84,.56),allume(t,k))
    ad(7480,130,430,(1.15,.70,.36)); ad(7480,360,330,(.42,.30,.18)); ad(8400,20,400,(.50,.72,1.20)); ad(8190,380,180,(.85,.60,.28),fl(t,4)); ad(8460,380,140,(.85,.60,.28),fl(t,5))
    ad(9030,120,330,(1.25,.90,.78),.5+.6*ea(pr(t,P['cube'][0]+.8,P['cube'][0]+1.6)))
    bl=ea(pr(t,P['dragon'][0]+1.7,P['dragon'][0]+2.3)); ad(9690,270,330,(1.45,.62,.22),(.40+.85*bl)*fl(t,6)**2); ad(9960,300,240,(.75,.36,.16),fl(t,7))
    ad(10420,200,260,(.66,.90,.40),fl(t,8)); ad(10700,260,280,(.80,.86,.44)); ad(11196,230,190,(1.25,.95,.55)); ad(11020,300,170,(.25,.28,.5))
    g=[allume(t,P[k][0]+(.05 if k!='bernis' else .1)) for k in('stanley','kevin','john','bernis','fatbass','jox')]
    ad(GC[0]-60,230,270,(1.05,.66,.44),g[0]*fl(t,9)); ad(GC[0]+110,330,150,(.5,.36,.6),g[0]); ad(GC[1]-120,370,150,(.25,.95,1.05),g[1]); ad(GC[1]+44,310,250,(1.10,.72,.34),g[1]*fl(t,10)); ad(GC[2]+40,150,400,(.72,.80,.92),g[2])
    ad(GC[3]-10,190,290,(1.55,.66,.22),g[3]*fl(t*1.7,11)**2); ad(GC[3]+140,380,170,(.9,.62,.26),g[3])
    b=max(0,1-((t/BP)%1)*2.0); k=int(t/BP)%3; ad(GC[4],325,250,((1.3,.25,.85),(.25,.95,1.35),(.75,.35,1.4))[k],g[4]*(.75+.9*b)); ad(GC[4],160,330,(.18,.42,.62))
    ad(GC[5]-10,200,330,(.92,.95,1.05),g[5]); ad(GC[5]+140,180,210,(1.0,.8,.5),g[5]); 
    v=allume(t,P['retenez'][0]-.05); ad(14860,290,430,(1.10,.86,.62),v); ad(14520,360,240,(.85,.30,.20),v*.7); ad(15210,360,240,(.22,.40,.85),v*.7)
    kf=allume(t,P['kenny'][0]+.55); pa=(1-.75*ea(pr(t,TC+.7,TC+.85))*(1-ea(pr(t,P['conge'][1]+.2,P['conge'][1]+.35)))); ad(15715,190,300,(1.30,.92,.52),kf*(.45+.55*pa)); ad(15960,300,240,(.35,.75,1.05),kf*pa)
    kn=sum(choc(t,x,1,.13) for x in(TF+.62,TF+.95,TF+1.28)); ad(16330,250,210,(.55,.55,.78),.7+.5*kn); ad(16460,220,230,(1.0,.36,.30),.55+1.6*kn)
    if t>TS0-.6: p=tipf(finL(min(t,TS1))); ad(p[0]+10,p[1]+20,170,(1.0,.66,.48),ea(pr(t,TS0-.5,TS0))*(1+1.5*choc(t,TS1,1,.12)))
    return L
_nt=np.random.default_rng(1); _N=np.zeros((512,512),np.float32)
for o_,a_ in((4,1.),(8,.6),(16,.36),(32,.2)): z_=_nt.random((o_,o_)).astype(np.float32); z_=np.pad(z_,((0,1),(0,1)),mode='wrap'); yy_,xx_=np.mgrid[0:512,0:512].astype(np.float32)*o_/512; _N+=a_*cv2.remap(z_,xx_,yy_,cv2.INTER_LINEAR)
_N=(_N-_N.min())/(_N.max()-_N.min())
def bruit(u,v): return cv2.remap(_N,(np.mod(u,511)).astype(np.float32),(np.mod(v,511)).astype(np.float32),cv2.INTER_LINEAR)
sx_,sy_=np.meshgrid((np.arange(LW)+.5)*W/LW,(np.arange(LH)+.5)*H/LH)
def monde(M): q=M[2,0]*sx_+M[2,1]*sy_+M[2,2]; return (M[0,0]*sx_+M[0,1]*sy_+M[0,2])/q,(M[1,0]*sx_+M[1,1]*sy_+M[1,2])/q
def eclaire(M,t):
    X,Y=monde(M); A_=np.stack([np.interp(X,_sx,_sc[:,k]) for k in range(3)],2); x0,x1=X.min(),X.max()
    # la toile ondule : la lumiere glisse sur les plis
    pl=1+.085*np.sin(X*.021+np.sin(Y*.012+t*.5)*1.3-t*.75)+.05*np.sin(X*.047-Y*.02+t*1.1)
    L=(A_**1.25*.74).copy()
    for x,y,r,a,b,c in lampes(t):
        if x+2.2*r<x0 or x-2.2*r>x1: continue
        g=1/(1+(((X-x)**2+((Y-y)*1.08)**2)/(r*r))*1.9)**2.1; L+=g[...,None]*np.array([a,b,c])*.80
    if x1>GC[4]-400 and x0<GC[4]+400: # reflets d'eau
        w=np.clip(1-np.abs(X-GC[4])/300,0,1); c_=1-np.abs(np.sin(X*.045+2.2*bruit(X*.9+t*30,Y*.9)*3+t)*np.sin(Y*.05+2.2*bruit(X*.8,Y*.8+t*26)*3-t*.8)); L+=((c_**5)*w*.55)[...,None]*np.array([.4,.85,1.1])
    return (L*pl[...,None]*.97).astype(np.float32),X,Y
RA=[(6600,-160,520,(.36,.30,.20),.9),(9050,-190,300,(.50,.36,.30),1.),(GC[2]+120,-200,420,(.30,.34,.38),.8),(GC[5]-190,-150,330,(.30,.32,.38),.9),(GC[5]+190,-150,330,(.30,.32,.38),.9),(14860,-190,520,(.24,.18,.12),1.),(15715,-180,330,(.32,.22,.12),1.),(8420,-200,420,(.16,.23,.38),.9),(4050,-200,330,(.26,.19,.11),.8),(7480,-200,460,(.34,.21,.12),.8)]
def ambiance(X,Y,t):
    """rayons + brume, additifs."""
    A_=np.zeros((LH,LW,3),np.float32); x0,x1=X.min(),X.max()
    for k,(x,y,w,c,g) in enumerate(RA):
        if x+w*1.3<x0 or x-w*1.3>x1: continue
        an=np.arctan2(X-x,Y-y); d=np.hypot(X-x,Y-y); r=bruit(an*210+t*5+k*77,np.full_like(an,40+t*3+k*31)); r=np.clip((r-.42)*2.6,0,1)*np.exp(-(an/.62)**2)*np.clip(1.25-d/780,0,1)
        if x==14860: r=r*allume(t,P['retenez'][0]-.05)
        if x==15715: r=r*allume(t,P['kenny'][0]+.55)
        A_+=r[...,None].astype(np.float32)*np.array(c,np.float32)*g*.5*RAYONS
    cx=.5*(x0+x1); br=np.interp(cx,[0,2300,2850,3440,3900,7800,8240,8700,9500,9790,10150,11000,11140,11400,12400,12570,12800,16100,16330],[.03,.03,.13,.17,.04,.03,.17,.05,.05,.10,.04,.05,.13,.04,.04,.09,.03,.03,.14])
    co=np.stack([np.interp(X,_sx,_sc[:,k]) for k in range(3)],2); n=bruit(X*.42+t*16,Y*.62)*.6+bruit(X*.95-t*11,Y*1.2+90)*.4; m=np.clip((n-.34)*1.7,0,1)*np.clip((Y+40)/520,0,1)**1.3; A_+=(m*br*1.15)[...,None].astype(np.float32)*(co.astype(np.float32)*1.0+.12); return A_
R_=np.random.default_rng(77); PT=R_.random((420,8))
def particules(A_,cx,cy,s,t):
    """poussiere, braises, neige, bulles : parallaxe selon la profondeur."""
    w=lambda x,r:max(0,1-(abs(cx-x)/r)**2); em=max(w(2850,620),w(9790,420)*(.4+ea(pr(t,P['dragon'][0]+1.6,P['dragon'][0]+2.4))),w(GC[3],330)); nv=max(w(GC[2],330),.0); bu=w(GC[4],330); po=max(.25,1-em-nv-bu); D=[]
    for i,(a,b,c,d,e,f,g,h) in enumerate(PT):
        ki=i%4; de=.55+1.7*c*c; W2,H2=W+300,H+300; 
        if ki<2: k=po; vx,vy=10+18*d,-6-16*e; col=(1.0,.86,.62); r=1.6+4.4*c**3+(16*e if c>.93 else 0); I=(.16+.30*f)*(.42 if c>.93 else 1)*(.5+.5*math.sin(t*(.6+g)+h*6.3)); 
        elif ki==2: k=em; vx,vy=70+120*d,-120-240*e; col=(1.6,.62,.16); r=1.3+2.6*c*c; I=1.7*(.45+.55*math.sin(t*(5+9*g)+h*6.3)**2)
        elif i%8==3: k=max(nv,0); vx,vy=-60-80*d,90+120*e; col=(.9,.96,1.05); r=1.6+3.8*c*c; I=.55
        else: k=bu; vx,vy=8*math.sin(t*2+h*6),-60-110*e; col=(.5,.9,1.1); r=2+5*c; I=.34
        if k<.03: continue
        x=(a*W2-cx*s*de*.9+vx*t+18*math.sin(t*(.5+g)+h*6.3))%W2-150; y=(b*H2-cy*s*de*.4+vy*t+12*math.sin(t*(.8+f)+a*6))%H2-150
        I*=k; D.append((x/2,y/2,max(r/2*(1+de*.3),.9),col[0]*I,col[1]*I,col[2]*I,1 if r>6 else 0))
    if D: D=np.array(D,np.float32); _P.disques(fp(A_),AW,AH,fp(D),len(D))
def halo(im,L,A2,s1=.42,strk=.16):
    lo=cv2.resize(im,(LW,LH),interpolation=cv2.INTER_AREA).astype(np.float32)/255; lo=lo**2.2*L+A2; b=np.minimum(np.maximum(lo-.66,0),2.5); q=cv2.resize(b,(LW//4,LH//4),interpolation=cv2.INTER_AREA)
    g=cv2.GaussianBlur(b,(0,0),3.2)*.45+cv2.resize(cv2.GaussianBlur(q,(0,0),4.2),(LW,LH))*np.array([.62,.44,.36],np.float32)+cv2.resize(cv2.GaussianBlur(q,(0,0),13),(LW,LH))*np.array([.40,.30,.30],np.float32)
    st=cv2.blur(cv2.blur(np.maximum(lo.mean(2)-(.85 if strk>.2 else 1.05),0),(141,1)),(61,1))[...,None]; return g*s1*1.5+st*np.array([.5,.8,1.5],np.float32)*strk*8
def passe(im,L,B,A_,M,t,i,gold=1.,sweep=-1e6,grain=.040,vig=.52,ca=1.6,sharp=.35,ct=.62,sat=1.16,bar=0,flash=0,sh=(-.018,-.004,.022),hi=(.030,.012,-.022)):
    p=np.array([*M.ravel()/M[2,2],t,gold,sweep,grain,vig,ca,sharp,ct,sat,bar,i*7+3,flash,*sh,*hi],np.float32); o=np.empty((H,W,3),np.uint8); L=np.ascontiguousarray(L,np.float32); B=np.ascontiguousarray(B,np.float32); A_=np.ascontiguousarray(A_,np.float32); im=np.ascontiguousarray(im)
    _P.passe(up(im),fp(L),LW,LH,fp(B),fp(A_),AW,AH,fp(p),W,H,up(o)); return o
# ---------------------------------------------------------------- tapisserie : pose large + glissement
def params(t,cam_=None):
    cx,cy,s=cam_ or camera(t); z=1-ea(pr(t,TS0,TS1)) if t<130 else 1; return cx,cy,s,(.0035*math.sin(t*.37)+.002*math.sin(t*.91))*z,.035*z*math.sin(t*.23),.03*z*math.sin(t*.31+1)
def mat(v): return np.array([[v[0],v[1],v[2]],[v[3],v[4],v[5]],[v[6],v[7],1.]],float)
_C={}
def pose(t,cam_):
    fin=t<6.0 or (TS0-.6<t<TCUT+1); n=30 if fin else 12; k=math.floor(t*n+1e-6)
    if _C.get('k')==(k,n): return _C['v']
    ta,tb=k/n,(k+1)/n; tm=(ta+tb)/2; c0=cam_(ta); c1=cam_(tb-1e-3); c=cam_(tm); s=max(c0[2],c1[2]); mx=int(abs(c1[0]-c0[0])*s/2+48)//4*4+4; my=int(abs(c1[1]-c0[1])*s/2+40)//4*4+4; W1,H1=W+2*mx,H+2*my
    cx,cy,_,ro,tx,ty=params(tm,c); w,h=(W1/2)/s*1.10,(H1/2)/s*1.12; view=(cx-w,cy-h,cx+w,cy+h); tt=ta+1e-4; s0.t=tt; a=frame_list(tt,view); b=extra(tt,view); a=np.concatenate([a,b]) if len(b) else a
    v=cam(cx,cy,s,ro,tx*W1/W,ty*H1/H,W1,H1,.11,tm); _C['k'],_C['v']=(k,n),(render(a,v,W1,H1,2),mat(v)); return _C['v']
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rx=(xx-W/2)/(W/2); ry=(yy-H/2)/(H/2); MAC=np.clip((np.sqrt(rx*rx*1.1+(ry*1.05)**2)-.30)/.62,0,1); MAC=MAC*MAC*(3-2*MAC)
CU=lambda t:(UX-20+150*(t-TU)/(TD-TU),252,2.12+.10*(t-TU)/(TD-TU))
def tapis(t,i,dec=False):
    cam_=CU if dec else camera; im0,M0=pose(t,cam_); cx,cy,s,ro,tx,ty=params(t,cam_(t)); M1=mat(cam(cx,cy,s,ro,tx,ty,W,H,.11,t)); dx,dy,da,dz=secousse(t) if not dec else (0,0,0,1.004)
    S_=np.array([[math.cos(da)/dz,-math.sin(da)/dz,0],[math.sin(da)/dz,math.cos(da)/dz,0],[0,0,1.]]); T_=np.array([[1,0,W/2+dx],[0,1,H/2+dy],[0,0,1.]]); Ti=np.array([[1,0,-W/2],[0,1,-H/2],[0,0,1.]]); M1=M1@T_@S_@Ti
    im=cv2.warpPerspective(im0,np.linalg.inv(M0)@M1,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    v=abs(cam_(t+1/120)[0]-cam_(t-1/120)[0])*s; n=int(round(v*1.0)); 
    if n>=3: im=cv2.blur(im,(n|1,1))
    k=min(max((s-3.0)/4.2,0),1)
    if k>.02:
        b=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),1.0+4.6*k),(W,H)); m=cv2.merge([MAC*min(1,k*1.7)]*3); im=cv2.add(cv2.multiply(im,1-m,dtype=cv2.CV_8U),cv2.multiply(b,m,dtype=cv2.CV_8U))
    L,X,Y=eclaire(M1,t); Al=ambiance(X,Y,t); B=halo(im,L,Al); A_=cv2.resize(Al,(AW,AH)); particules(A_,cx,cy,s,t)
    sw=cx-900/s+((t*.33)%1)*2600/s*1.4 if BALAYAGE else -1e6; fade=(t/1.0)**1.4 if t<1 else 1
    if dec: L=L*.62; A_*=.7
    if fade<1: L=L*fade; B=B*fade; A_=A_*fade
    fz=.10*choc(t,TS1,1,.05)+.05*choc(t,P['jox'][0]+3.10,1,.06)
    return im,L,B,A_,M1,sw,fz
# ---------------------------------------------------------------- salle : images existantes a 24 i/s, interpolees par flux optique
_S={}
def s24(n):
    g,k=divmod(n,48)
    if g not in _S:
        [_S.pop(q) for q in list(_S) if q<g-1]; b=subprocess.run(f'ffmpeg -v error -i seg/{g:03d}.mkv -f rawvideo -pix_fmt rgb24 -',shell=True,stdout=subprocess.PIPE).stdout; _S[g]=np.frombuffer(b,np.uint8).reshape(-1,H,W,3)
    return _S[g][k]
COUP=[int(math.ceil(x*24-1e-6)) for x in(TB_,TU,TD,TX_)]; DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _F={}; gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def salle60(t):
    p=t*24; n=int(math.floor(p+1e-6)); a=p-n; n=min(n,3413)
    if a<.02 or n+1 in COUP or n+1>3413: return s24(n)
    if _F.get('n')!=n:
        A_,B_=s24(n),s24(n+1); g=[cv2.resize(cv2.cvtColor(z,cv2.COLOR_RGB2GRAY),(W//2,H//2),interpolation=cv2.INTER_AREA) for z in(A_,B_)]; g=[cv2.LUT(z,np.clip((np.arange(256)/255.)**.5*255,0,255).astype(np.uint8)) for z in g]
        _F.update(n=n,v=[cv2.resize(cv2.GaussianBlur(DIS.calc(g[i],g[1-i],None),(0,0),3),(W,H))*2 for i in(0,1)],i=(A_,B_))
    f,b=_F['v']; A_,B_=_F['i']; u=cv2.remap(A_,gx-f[...,0]*a,gy-f[...,1]*a,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); w=cv2.remap(B_,gx-b[...,0]*(1-a),gy-b[...,1]*(1-a),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(u,1-a,w,a,0)
def image60(i):
    t=i/FPS
    if t>=TX_-1e-6: return np.zeros((H,W,3),np.uint8)
    if t<TCUT-FX0: im,L,B,A_,M,sw,fz=tapis(t,i); return passe(im,L,B,A_,M,t,i,1.,sw,flash=fz)
    bar=int(138*ea(pr(t,TCUT+.6,TCUT+2.2)))
    if TU<=t<TD: im,L,B,A_,M,sw,fz=tapis(t,i,True); return passe(im,L,B,A_,M,t,i,.25,-1e6,sat=.72,vig=.75,bar=138,sh=(-.02,0,.035),hi=(.0,.005,.012))
    im=salle60(t)
    if t<TB_:                                                           # traversee du faisceau : on retire le voile
        kz=ea(pr(t,TCUT+.8,TCUT+1.8)); n0=np.percentile(cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA),3); v=max(0,n0-14)*.80*kz
        if v>.5: im=cv2.LUT(im,np.clip((np.arange(256)-v)*(255/(255-v))*(1+.004*v),0,255).astype(np.uint8))
    dx,dy,da,dz=secousse(t); z=1.012 if force(t)>.05 else 1.0; z=1+.012*min(1,force(t)/6)
    if z>1.0002: Q=np.array([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]); im=cv2.warpAffine(im,Q,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    g=1.16 if t>TB_ else 1.05; L=np.full((LH,LW,3),g**2.2,np.float32); u=1-ea(pr(t,TCUT-FX0,TCUT+1.0)); Al=np.zeros((LH,LW,3),np.float32); M=np.eye(3)
    if u>0: cx,cy,s,ro,tx,ty=params(TCUT,camera(TCUT)); M=mat(cam(cx,cy,s,ro,tx,ty,W,H,.11,t)); L1,X,Y=eclaire(M,t); L=L1*u*1.0+L*(1-u); Al=ambiance(X,Y,t)*u
    q=1-u; ne=bruit(sx_*.10+t*9,sy_*.13+t*3)*.6+bruit(sx_*.22-t*7,sy_*.2+60)*.4; lo=cv2.GaussianBlur(cv2.resize(im,(LW,LH),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),22)**1.6; Al=Al+(lo*(np.clip(ne-.2,0,1)[...,None]*1.1)*q*.035).astype(np.float32)
    B=halo(im,L,Al,.62,.30); A_=cv2.resize(Al,(AW,AH)).copy(); D=[]
    for k,(a,b,c,d,e,f,g_,h) in enumerate(PT[:170]):
        x=(a*(W+200)+(6+14*d)*t+20*math.sin(t*(.3+g_)+h*6))%(W+200)-100; y=(b*(H+200)-(4+9*e)*t)%(H+200)-100; l=lo[int(min(max(y/4,0),LH-1)),int(min(max(x/4,0),LW-1))]; I=(.30+.5*f)*q*(.6+.4*math.sin(t*(.7+g_)+h*6)); D.append((x/2,y/2,1+3.4*c**3+(6*e if c>.94 else 0),I*(l[0]*2.2+.02),I*(l[1]*2.0+.016),I*(l[2]*1.8+.014),1 if c>.94 else 0))
    D=np.array(D,np.float32); _P.disques(fp(A_),AW,AH,fp(D),len(D)); fz=.05*(choc(t,T3+.05,1,.06)+choc(t,T3+.62,1,.06))+.08*choc(t,P['conseil'][0]+.02,1,.07)
    return passe(im,L,B,A_,M,t,i,.0,-1e6,grain=.046,vig=.30*q+.45*u,ca=2.2,sharp=.25,ct=.38,sat=1.12,bar=bar,flash=fz,sh=(-.012,-.002,.020),hi=(.035,.014,-.02))
def ffm(fn,crf=13,prs='veryfast'): return subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset {prs} -crf {crf} -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {fn}',shell=True,stdin=subprocess.PIPE)
if __name__=='__main__':
    if sys.argv[1]=='img':
        for a in sys.argv[3:]: t0=time.time(); o=image60(int(round(float(a)*FPS))); cv2.imwrite(f'{sys.argv[2]}/{float(a):06.1f}.png',o[...,::-1]); print(a,round(time.time()-t0,2),end=' ')
    else:
        os.makedirs('seg60',exist_ok=True); N=(NF+SEG-1)//SEG; order=list(range(N)); T_=[*range(44,51),*range(58,62),*range(92,95),*range(103,106),*range(116,131)]; order=T_+[n for n in order if n not in T_]; order=(T_[::-1]+order[len(T_):][::-1]) if sys.argv[1]=='r' else order
        if len(sys.argv)>3: order=[n for n in order if int(sys.argv[2])<=n<int(sys.argv[3])]
        for n in order:
            fn=f'seg60/{n:03d}'
            if os.path.exists(fn+'.mkv'): continue
            try: os.close(os.open(fn+'.lock',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            t0=time.time(); p=ffm(fn+'.tmp.mkv'); [p.stdin.write(image60(i).tobytes()) for i in range(n*SEG,min((n+1)*SEG,NF))]; p.stdin.close(); assert p.wait()==0; os.rename(fn+'.tmp.mkv',fn+'.mkv'); os.remove(fn+'.lock'); print(n,round(time.time()-t0,1),flush=True)
