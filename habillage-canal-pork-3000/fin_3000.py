"""La fin de Canal Pork 3000 : la video se revele projetee dans le bureau de demonstration, le retroprojecteur surchauffe,
NO SIGNAL, l'ampoule grille. Les images du bureau sont deja calculees (calques/, 85 images de recul puis une image fixe) :
seule l'image projetee change, et sa couleur eclaire la piece. Rien a recalculer en 3D.
   fin(images) : generateur des 295 images (11,8 s a 25 i/s) ; images(t) -> image 1440x1080 RGB affichee au temps t de la fin.
Chronologie : 0 a 1 s plein cadre, 1 a 4,4 s la camera recule, 6,2 s NO SIGNAL, 9 s l'ampoule grille, 11,8 s fin."""
import os,json,math,subprocess,numpy as np,cv2
ICI=os.path.dirname(os.path.abspath(__file__)); F=np.float32; _g={}
W,H,FPS=1440,1080,25; POP,DARK,END,Z0,Z1=6.2,9.0,11.8,1.0,4.4; NF=int(END*FPS)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def sharp(y,k=.35): return np.clip(y+k*(y-cv2.GaussianBlur(y,(0,0),1.1)),0,1)
def q2m(q): 
    w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def blur(a,s):
    if s<3: return cv2.GaussianBlur(a,(0,0),s)
    k=min(8,max(2,int(s/2.5))); h,w=a.shape[:2]; q=cv2.resize(a,(w//k,h//k),interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k),(w,h),interpolation=cv2.INTER_LINEAR)
def bloom(x,H,th=.9,g=1.0):
    k=H/1080; b=np.minimum(np.maximum(x-th,0),14); out=x.copy()
    for s,w in ((2.2,.30),(7,.16),(22,.075),(70,.035)): out+=blur(b,s*k)*w*g
    a=np.minimum(np.maximum(x-2.2,0),10); h,w=a.shape[:2]; q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),sigmaX=55*k,sigmaY=.6); out+=cv2.resize(q,(w,h))*np.array([.55,.62,1.0],F)*.16*g  # trainee anamorphique
    return out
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
SW,SH,SZ,SY=2.6,1.95,1.62,6.0
LENS=np.array([.72,2.43,.78+.79])
def proj(cam,pts,W,H):
    M=q2m(cam[1]); v=(np.asarray(pts,float)-cam[0])@M; f=cam[2]*H/2; return np.stack([v[:,0]/-v[:,2]*f+W/2,H/2-v[:,1]/-v[:,2]*f],1).astype(F)
CORN=np.array([(-SW/2,SY,SZ+SH/2),(SW/2,SY,SZ+SH/2),(SW/2,SY,SZ-SH/2),(-SW/2,SY,SZ-SH/2)])
def frame(pl,cam,img,f,t,W,H,lamp=1.0,power=1.0,smoke=0.0,rec=1.0,push=1.0,room=1.0):
    """img : image projetee, 0..1 (gamma video) ; lamp : puissance de l'ampoule ; rec : 0 image pleine, 1 image projetee sur toile"""
    S,P,A,a=[cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC) if x.shape[1]!=W else x for x in pl]; a=np.clip(a,0,1)[...,None]
    q=proj(cam,CORN,W,H); h,w=img.shape[:2]; I=img.astype(F)/255
    # sur la toile : noirs releves, point chaud, grain de la toile
    lin=I**2.2; yy,xx=np.mgrid[0:h,0:w].astype(F); hot=1.10-.42*(((xx/w-.5)*2)**2+((yy/h-.5)*2)**2)/2
    scr=(lin*1.35+.012)*hot[...,None]*np.array([1.03,1.0,.93],F)
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q); s=cv2.warpPerspective(scr,M,(W,H),flags=cv2.INTER_AREA if q[1,0]-q[0,0]<w*.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    m=cv2.warpPerspective(np.ones((h,w),F),M,(W,H))[...,None]
    tint=lin.mean((0,1)); tint=(tint*.86+tint.mean()*.14)*np.array([1.03,1,.93],F)+.010
    x=S*tint*7.5*lamp+P*lamp*power*.55+A*1.0*room
    out=x*a+(s*lamp+.004*(1-lamp)*m)*(1-a)
    # faisceau : du miroir vers les coins de l'ecran
    L=proj(cam,[LENS],W,H)[0]; hull=cv2.convexHull(np.concatenate([q,L[None]]).astype(F)).astype(np.int32); b=np.zeros((H//2,W//2),F); cv2.fillConvexPoly(b,(hull/2).astype(np.int32),1.0,cv2.LINE_AA)
    Y,X=np.mgrid[0:H//2,0:W//2].astype(F); r=np.hypot(X*2-L[0],Y*2-L[1])/H; b=cv2.GaussianBlur(b,(0,0),5)*(.030/(r+.10)+.02)
    rng=np.random.default_rng(7); n=130; px=rng.random((n,4)); 
    for i in range(n):
        xx_=(px[i,0]+.012*t*math.sin(i)+.01*math.sin(t*.8+i))%1; yy_=(px[i,1]+.018*t*(px[i,2]-.4))%1; X_,Y_=int(xx_*W/2),int(yy_*H/2)
        if b[Y_,X_]>.02: b[Y_,X_]*=2+4*px[i,3]
    bb=cv2.resize(b,(W,H)); vis=rec; out=out+bb[...,None]*(tint*2.2+.05)*lamp*vis*.8
    if smoke>0:                                       # fumee qui sort du boitier
        C=proj(cam,[(.72,2.35,1.02)],W,H)[0]; gy,gx=np.mgrid[0:H//4,0:W//4].astype(F); gx=gx*4-C[0]; gy=C[1]-gy*4; k=H/1080
        no=0
        for o_,(sc,am) in enumerate(((60,1),(28,.55),(13,.3))):
            z=np.random.default_rng(40+o_).random((64,64)).astype(F); no=no+am*cv2.remap(z,(gx/(sc*k)+3*math.sin(t*.9+o_)*.3)%62,((-gy/(sc*k*1.5)+t*(2.2+o_*1.1))%62).astype(F),cv2.INTER_CUBIC)
        wd=(16+gy*.20/k*1)*k; e=np.exp(-((gx-14*k*np.sin(gy/(70*k)-t*2.0))/np.maximum(wd,4))**2)*np.clip(gy/(20*k),0,1)*np.exp(-np.maximum(gy,0)/(210*k)); z=np.clip(no-.62,0,2)*e*smoke
        out=out+cv2.resize(cv2.GaussianBlur(z,(0,0),1.2),(W,H))[...,None]*(np.array([.50,.44,.36],F)*.55*lamp+.022+tint*1.2*lamp)
    out=bloom(out,H,.8,.9); y=grade(out,1.55,1.05)
    if rec<1: # fondu entre l'image directe et l'image projetee
        w_=(1-rec)*m*(1-a); d=cv2.warpPerspective(I,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); y=y*(1-w_)+d*w_
    if push!=1: M=np.float32([[push,0,(1-push)*W*.56],[0,push,(1-push)*H*.52]]); y=cv2.warpAffine(y,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return y
def blue(W=1440,H=1080):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(W,H),(16,44,214)); d=ImageDraw.Draw(im); f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',int(s*H/1080)); d.text((W/2,H*.45),'NO SIGNAL',font=f(128),fill=(236,242,255),anchor='mm'); d.text((W/2,H*.62),'SURCHAUFFE VENTILATEUR',font=f(50),fill=(236,242,255),anchor='mm'); return np.array(im)
XM=dict(S=8.,P=64.,A=8.)
def _lire(nom,w,h,gris):
    """relit un calque (10 bits, codage logarithmique)"""
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{ICI}/calques/{nom}.mkv','-f','rawvideo','-pix_fmt','gray16le' if gris else 'gbrp16le','-'],stdout=subprocess.PIPE); n=w*h*2*(1 if gris else 3); k=nom[-1]
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        x=np.frombuffer(b,'<u2').astype(F)/65535
        if gris: yield x.reshape(h,w)
        else: m=XM[k]; x=(np.exp2(x*math.log2(1+m*256))-1)/256; q=x.reshape(3,h,w); yield np.dstack([q[2],q[0],q[1]])
def calques():
    for t in zip(_lire('S',1152,864,0),_lire('P',1152,864,0),_lire('A',1152,864,0),_lire('alpha',1152,864,1)): yield t
    yield tuple(next(_lire('fin_'+k,1440,1080,k=='alpha')) for k in ('S','P','A','alpha'))
def fin(images,f0=0,f1=NF):
    J={int(k):v for k,v in json.load(open(ICI+'/calques/camera.json')).items()}; C=calques(); ki=-1; pl=None; der=None
    for f in range(f0,f1):
        t=f/FPS
        if t<POP: der=images(t)
        im=der if der is not None else images(POP-.04)
        if t<Z0: yield im; continue
        k=min(int(round((t-Z0)*FPS)),85)
        while ki<k: pl=next(C); ki+=1
        lamp=1.0; img=im
        if t<POP:
            a=sm(4.9,6.1,t)
            lamp=1-a*.42*max(0,math.sin(t*41)*math.sin(t*17.3))-(.5 if (5.55<t<5.62 or 5.86<t<5.98) else 0)
            if a>0:                                    # l'image se decroche : glissement, couleurs qui se separent
                dy=int(a*26*math.sin(t*6.1)+a*a*30*math.sin(t*23)); s=int(3+a*14); q=np.roll(img,dy,0); img=np.dstack([np.roll(q[...,0],s,1),q[...,1],np.roll(q[...,2],-s,1)])
                if 5.86<t<5.98: img=np.roll(img,int(H*.37),0)
        elif t<DARK:
            img=blue(); u=t-POP
            if u<.10: img=np.full_like(img,235) if u<.045 else np.zeros_like(img)
            lamp=1+.05*math.sin(t*37)+.10*sm(8.2,9.0,t)*math.sin(t*61); 
            if t>8.92: lamp=2.4
        else: img=blue(); lamp=.55*math.exp(-(t-DARK)/.05)
        smoke=sm(4.7,6.6,t)*1.15 if t<DARK else 1.15*math.exp(-(t-DARK)/1.3)
        push=1+.035*sm(Z1,END,t)*1.0
        y=frame(pl,J[k],img,f,t,W,H,lamp=lamp,smoke=smoke,rec=sm(Z0,Z0+.9,t),push=push,room=1+1.1*sm(DARK,DARK+1.3,t))
        y=sharp(y,.25)*(1-sm(11.35,11.75,t)); yield finish(y,f,W,H,.26,.010)
