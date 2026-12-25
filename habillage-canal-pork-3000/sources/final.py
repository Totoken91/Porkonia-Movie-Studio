"""python3 final.py intro|outro f0 f1 sortie.mp4   ou   python3 final.py intro|outro img f1 f2 ... (planches)"""
import sys,os,subprocess,math,numpy as np,cv2
import comp as C, outro as O
from comp import rd,bloom,grade,finish,space
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1440,1080,25; F=np.float32; D='f/'
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def up(a): return np.maximum(cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4),0) if a.shape[1]!=W else a
def sharp(y,k=.35): return np.clip(y+k*(y-cv2.GaussianBlur(y,(0,0),1.1)),0,1)
_t={}
def tagline(y,t):
    s="C'EST BON, ON EST DANS LE FUTUR."; f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',34); f.set_variation_by_axes([600]); tr=11
    w=[f.getlength(c)+tr for c in s]; x=(W-sum(w)+tr)/2; L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L)
    for i,c in enumerate(s):
        a=sm(9.75+i*.018,10.05+i*.018,t)
        if a>0: d.text((x,H*.935+6*(1-a)),c,font=f,fill=int(255*a),anchor='ls')
        x+=w[i]
    m=np.array(L,F)[...,None]/255; sh=cv2.GaussianBlur(m,(0,0),6)[...,None]; return (y*(1-.45*sh))*(1-m)+np.array([1,.93,.82],F)*m
_J={}
def cam(p,f):
    if p not in _J: _J[p]=O.cams(D+p)
    return _J[p][f]
def shake(y,t):
    dx=dy=0
    for th,a in ((1.36,4),(4.5,9),(7.5,8),(8.1,8),(9.3,11)):
        u=t-th
        if 0<=u<.5: e=a*math.exp(-u*11); dx+=e*math.sin(u*95+th); dy+=e*math.cos(u*83)
    if abs(dx)+abs(dy)<.2: return y
    k=1.012; return cv2.warpAffine(y,np.float32([[k,0,(1-k)*W/2+dx],[0,k,(1-k)*H/2+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def intro(f):
    t=f/FPS; vg=.22
    if t<1.9: x=bloom(up(rd(D+'c_%04d.exr'%f)[...,:3]),H)*1.12; x=x*(.25+.75*sm(0,.28,t))+np.array([1,.30,.18],F)*2.6*sm(1.72,1.92,t)**2; y=grade(x)
    elif t<4.5: 
        x=bloom(up(rd(D+'t_%04d.exr'%f)[...,:3]),H); x=x+np.array([1,.34,.2],F)*1.6*(1-sm(1.88,2.12,t)); x=x*(1+2.2*sm(4.2,4.5,t))+np.array([1,.86,.74],F)*7*sm(4.28,4.5,t)**2; vg*=1-sm(4.10,4.34,t); y=grade(x)
    else:
        x=space(D+'s_%04d.exr'%f,cam('s_',f),f,t,W,H,raw=True); fl=math.exp(-((t-4.5)/.13)**1.3) if t<5.4 else 0; x=x+np.array([1,.86,.74],F)*7*fl; vg*=1-fl
        x=x*(1+.35*math.exp(-max(t-9.3,0)/.22)*(t>=9.3)); e=min(max((t-11.78)/.55,0),1); x=x*2.0**(-10*e**1.4); y=grade(x)
        y=sharp(y)
        if t>9.7: y=tagline(y,t) if t<11.78 else y*(1-e)+tagline(y,t)*(1-e)*0+(tagline(y,t)-y)*(1-sm(11.78,12.0,t))*(1-e)+y*e*(1-sm(12.2,12.36,t))
    return finish(shake(y,t),f,W,H,vg)
POP,DARK,END,Z0,Z1=6.2,9.0,11.8,1.0,4.4
_b={}
def plate(k):
    if k not in _b: _b.clear(); _b[k]=O.plate(D+('o_%04d.exr'%k if k<85 else 'z_0085.exr'))
    return _b[k]
def outro(f,last=None):
    """last(t) : image projetee (derniere image de la video) ; par defaut le plan final de l'intro"""
    t=f/FPS; r=np.random.default_rng(f)
    im=last if last is not None else _hero()
    if t<Z0: return im
    k=min(int(round((t-Z0)*FPS)),85); lamp=1.0; img=im
    if t<POP:
        a=sm(4.9,6.1,t)
        lamp=1-a*.42*max(0,math.sin(t*41)*math.sin(t*17.3))-(.5 if (5.55<t<5.62 or 5.86<t<5.98) else 0)
        if a>0:                                    # l'image se decroche : glissement, couleurs qui se separent
            dy=int(a*26*math.sin(t*6.1)+a*a*30*math.sin(t*23)); s=int(3+a*14); q=np.roll(img,dy,0); img=np.dstack([np.roll(q[...,0],s,1),q[...,1],np.roll(q[...,2],-s,1)])
            if 5.86<t<5.98: img=np.roll(img,int(H*.37),0)
    elif t<DARK:
        img=O.blue(); u=t-POP
        if u<.10: img=np.full_like(img,235) if u<.045 else np.zeros_like(img)
        lamp=1+.05*math.sin(t*37)+.10*sm(8.2,9.0,t)*math.sin(t*61); 
        if t>8.92: lamp=2.4
    else: img=O.blue(); lamp=.55*math.exp(-(t-DARK)/.05)
    smoke=sm(4.7,6.6,t)*1.15 if t<DARK else 1.15*math.exp(-(t-DARK)/1.3)
    push=1+.035*sm(Z1,END,t)*1.0
    y=O.frame(plate(k),cam('o_' if k<85 else 'z_',k),img,f,t,W,H,lamp=lamp,smoke=smoke,rec=sm(Z0,Z0+.9,t),push=push,room=1+1.1*sm(DARK,DARK+1.3,t))
    y=sharp(y,.25)*(1-sm(11.35,11.75,t)); return finish(y,f,W,H,.26,.010)
_h=None
def _hero():
    global _h
    if _h is None: _h=intro(274)
    return _h
if __name__=='__main__':
    fn={'intro':intro,'outro':outro}[sys.argv[1]]
    if sys.argv[2]=='img':
        a=[cv2.resize(fn(int(f)),(480,360),interpolation=cv2.INTER_AREA) for f in sys.argv[3:]]
        while len(a)%4: a.append(a[0]*0)
        cv2.imwrite(sys.argv[1]+'_pl.jpg',np.vstack([np.hstack(a[i:i+4]) for i in range(0,len(a),4)])[...,::-1],[1,92])
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 15 -maxrate 22M -bufsize 30M -g 25 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 {o}',shell=True,stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(fn(f).tobytes())
        p.stdin.close(); p.wait(); print('ok',o)
