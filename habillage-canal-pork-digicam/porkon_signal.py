"""Fin NO SIGNAL du Porko Digicam. Le décor et les sons sont indépendants du clip."""
from functools import lru_cache
from pathlib import Path
from math import exp, sin, pi
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).parent/'polices'
W,H=1440,1080
X,Y,SW,SH=94,202,944,708
def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3-2*x)
def light(a):
    return np.clip(a,0,255).astype('uint8')
def metal(v):
    return light(v[...,None]*np.float32([.966,.98,1.015]))
def font(size,brand=False):
    return ImageFont.truetype(str(ROOT/('Michroma-Regular.ttf' if brand else 'ShareTechMono-Regular.ttf')),size)
def box(im,x,y,w,h,r,colors):
    yy,xx=np.mgrid[:h,:w].astype('f')
    u=xx/(w-1);v=yy/(h-1)
    dist=r-np.hypot(np.maximum(abs(xx-(w-1)/2)-(w/2-r),0),np.maximum(abs(yy-(h-1)/2)-(h/2-r),0))
    c=metal(np.interp(v,np.linspace(0,1,len(colors)),colors))
    crop=im[y:y+h,x:x+w]
    a=np.clip(dist+.5,0,1)[...,None]
    crop[:]=crop*(1-a)+c*a
def ring(im,x,y,r,profile):
    z=np.arange(-r,r+1,dtype='f')
    radius=np.hypot(z[:,None],z[None,:])/r
    theta=np.arctan2(z[:,None],z[None,:])
    a=np.clip((1-radius)*r,0,1)[...,None]
    radii,base,shading=zip(*profile)
    col=np.interp(radius,radii,base)+np.interp(radius,radii,shading)*np.cos(theta+2.06)
    crop=im[y-r:y+r+1,x-r:x+r+1]
    crop[:]=crop*(1-a)+metal(col)*a
def body():
    yy,xx=np.mgrid[:H,:W].astype('f')
    rng=np.random.default_rng(42)
    noise=rng.normal(0,1,(H,W)).astype('f')
    plate=174+28*np.cos(yy/392)+38*np.exp(-((yy-184+xx*.11)/124)**2)-33*(xx/W)**4
    plate+=cv2.blur(noise,(60,1))*18+noise*1.25
    plate-=36*np.exp(-((xx-1080)/22)**2)+21*np.exp(-((yy-18)/13)**2)
    im=metal(plate)
    # LCD encastré et joint chromé
    for p,c in [(56,[72,113,225]),(50,[228,179,128]),(44,[32,46,16]),(37,[9,21,36]),(14,[38,64,7]),(9,[4,7])]:
        box(im,X-p,Y-p,SW+2*p,SH+2*p,6+p//2,c)
    # Viseur optique et témoins
    for p,c in [(0,[71,108,236]),(4,[47,50,12]),(12,[22,18]),(20,[5,47,83]),(24,[7,9,16])]:
        box(im,72+p,27+p,186-2*p,100-2*p,24-p*.8,c)
    for x,col in [(291,(22,44,32)),(331,(76,39,23))]:
        ring(im,x,82,16,[(0,12,0),(.68,24,4),(.85,126,-71),(1,195,-10)])
        cv2.circle(im,(x,82),10,col,-1,cv2.LINE_AA)
    cv2.ellipse(im,(152,65),(45,9),-8,0,360,(41,56,74),-1,cv2.LINE_AA)
    for j in range(3):
        for i in range(6):
            ring(im,855+i*25,58+j*20,6,[(0,12,0),(.62,32,8),(1,158,-80)])
    # Bascule du zoom, touches et molette
    for p,c in [(0,[77,105,227]),(5,[14,30]),(10,[250,182,117,185,101])]:
        box(im,1110+p,50+p,298-2*p,112-2*p,54-p,c)
    for x in range(1226,1298,8):
        cv2.line(im,(x,77),(x,135),(102,106,118),3,cv2.LINE_AA)
        cv2.line(im,(x+3,77),(x+3,135),(232,234,244),2,cv2.LINE_AA)
    for x,y in [(1180,308),(1330,308),(1180,825),(1330,825)]:
        ring(im,x,y,48,[(0,185,0),(.65,163,43),(.76,181,70),(.83,88,68),(.88,24,0),(.92,39,-24),(1,162,-83)])
    ring(im,1254,569,154,[(0,64,0),(.39,17,0),(.44,64,-39),(.5,175,60),(.68,163,42),(.84,163,8),(.88,160,91),(.93,112,89),(.94,21,5),(.966,23,1),(1,163,-81)])
    ring(im,1254,569,62,[(0,64,4),(.78,32,13),(.91,46,26),(.97,108,81),(1,10,6)])
    for i in range(4):
        t=i*pi/2
        cv2.line(im,(int(1254+51*np.cos(t+.785)),int(569+51*sin(t+.785))),(int(1254+139*np.cos(t+.785)),int(569+139*sin(t+.785))),(100,102,111),3,cv2.LINE_AA)
    for j in range(8):
        box(im,1131,934+15*j,245,8,4,[87,110,183])
    p=Image.fromarray(im);d=ImageDraw.Draw(p)
    def mark(x,y,s,size=25,brand=False):
        for dy,c in [(2,(228,231,237)),(0,(39,43,51))]:
            d.text((x,y+dy),s,anchor='mm',font=font(size,brand),fill=c)
    mark(565,1008,'PORKON',51,True)
    mark(565,87,'DIGITAL CAMERA',22,True)
    for x,s in [(1172,'W'),(1343,'T')]:mark(x,106,s,39,True)
    for x,y,s in [(1180,241,'DISP.'),(1330,241,'MENU'),(1180,892,'PLAY'),(1330,892,'ERASE')]:mark(x,y,s,24)
    mark(1254,477,'EV',29);mark(1254,663,'ISO',27);mark(1161,569,'MF',26)
    d.text((1254,569),'SET',font=font(29),anchor='mm',fill=(247,247,247))
    d.polygon([(1170,803),(1200,825),(1170,846)],fill=(16,72,112))
    d.polygon([(1350,548),(1331,571),(1347,571),(1338,591),(1366,564),(1348,564),(1364,548)],fill=(32,33,37))
    d.line([(1316,811),(1344,839)],fill=(128,32,29),width=5)
    d.line([(1316,839),(1344,811)],fill=(128,32,29),width=5)
    d.rectangle((1162,296,1198,320),outline=(32,41,50),width=4)
    for j in range(3): d.line((1312,297+10*j,1346,297+10*j),fill=(34,36,39),width=4)
    return np.asarray(p)
def osd():
    y,x=np.mgrid[:360,:480].astype('f')
    field=15*np.exp(-((x-193)/256)**2-((y-112)/205)**2)
    bg=light(np.stack((9+field*.43,39+field*1.4,166+field*3.35),2))
    im=Image.fromarray(bg); d=ImageDraw.Draw(im)
    for px,py,s in [(21,26,'DV IN'),(325,26,'--:--:--:--'),(21,328,'SP  4:3'),(374,328,'48kHz')]:
        d.text((px+1,py+2),s,font=font(19),anchor='lm',fill=(4,16,74))
        d.text((px,py),s,font=font(19),anchor='lm',fill=(198,231,255))
    # Matrice des pixels du menu, sans police externe
    glyphs={'N':[17,25,25,21,19,19,17],'O':[14,17,17,17,17,17,14],
            'S':[15,16,16,14,1,1,30],'I':[31,4,4,4,4,4,31],
            'G':[15,16,16,23,17,17,15],'A':[14,17,17,31,17,17,17],
            'L':[16,16,16,16,16,16,31],' ':[0]*7}
    for x0,y0,color in [(59,162,(3,6,60)),(56,159,(252,253,255))]:
        for i,c in enumerate('NO SIGNAL'):
            for j,row in enumerate(glyphs[c]):
                for k in range(5):
                    if row&(16>>k):
                        xx=x0+i*42+7*k;yy=y0+j*7
                        d.rectangle((xx,yy,xx+6,yy+6),fill=color)
    return np.array(im)
def lost(last,blue,t):
    n=int(round(t*50))
    rng=np.random.default_rng(680+n//2)
    src=cv2.resize(last,(480,360),interpolation=cv2.INTER_AREA)
    q=ease(t/.45)
    out=blue.copy() if t>=.25 else src.copy()
    # Rafales de macroblocs, puis verrouillage du fond bleu.
    pulse=max(exp(-((t-a)/w)**2) for a,w in [(.15,.16),(.44,.07),(.93,.047),(1.54,.052),(1.83,.07)])
    if t<.49:
        mask=cv2.resize((rng.random((22,30))<q).astype('uint8'),(480,360),interpolation=0)
        out=np.where(mask[:,:,None],blue,src)
    if pulse>.035:
        for i in range(int(31*pulse)):
            x,y=rng.integers(0,29)*16,rng.integers(0,22)*16
            w=min(480-x,rng.integers(1,10)*16)
            a=out[y:y+16,x:x+w]
            if t<.55 and rng.random()<.54:a[:]=src[y:y+16,x:x+w]
            else:a[:]=light(a.astype('f')+rng.uniform(-1,1,(1,1,3))*[70,52,80]*pulse)
        for i in range(int(pulse*8)):
            y=rng.integers(10,342);a=out[y:y+rng.integers(2,17)]
            a[:]=np.roll(a,int(rng.uniform(-84,84)*pulse),axis=1)
            a[:,:,0]=np.roll(a[:,:,0],int(6*pulse),axis=1)
    if t>.35:
        cv2.rectangle(out,(97,18),(123,33),(244,247,250),2)
        cv2.rectangle(out,(124,22),(127,29),(244,247,250),-1)
        if int(t*5)%2:cv2.rectangle(out,(100,21),(104,30),(255,59,44),-1)
    return out
@lru_cache(maxsize=1)
def assets():
    return body(),osd()
def frame(last,t):
    if t<1:
        gain=1-ease(t/.19)
        return cv2.addWeighted(last,1+.32*gain,np.full_like(last,255),.52*gain,0) if gain else last
    if t>=3.29:return np.zeros_like(last)
    cam,blue=assets()
    u=t-1
    z=ease((u-.35)/1.01)
    front=cam.copy()
    raw=lost(last,blue,u)
    screen=cv2.resize(raw,(SW,SH),interpolation=cv2.INTER_NEAREST)
    screen=light(screen.astype('f')*np.where(np.arange(SH)[:,None,None]%2,.937,1.))
    if u>1.91:
        r=ease((u-1.91)/.18)
        screen=cv2.addWeighted(screen,1-r,np.full_like(screen,(11,18,24)),r,0)
    front[Y:Y+SH,X:X+SW]=screen
    if u<2.11:
        c=(255,73,25) if u<.48 or u>1.64 else (118,255,86)
        cv2.circle(front,(291,82),9,c,-1,cv2.LINE_AA)
    # Le zoom part exactement des quatre bords de la dalle 4:3.
    sc=W/SW+(1-W/SW)*z
    M=np.float32([[sc,0,(1-z)*(-X*W/SW)],[0,sc,(1-z)*(-Y*H/SH)]])
    rgb=cv2.warpAffine(front,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if z<1 else front
    h,w=last.shape[:2]
    if (w,h)!=(W,H):
        k=min(w/W,h/H);ww,hh=round(W*k),round(H*k)
        pic=np.zeros_like(last); a,b=(w-ww)//2,(h-hh)//2
        pic[b:b+hh,a:a+ww]=cv2.resize(rgb,(ww,hh),interpolation=cv2.INTER_AREA)
        rgb=pic
    return rgb
class Sequence:
    """Accès indexé sans conserver 190 images HD en mémoire."""
    def __init__(self,last,fps,end):
        self.last=last.copy()
        self.fps=fps
        self.n=round(end*fps)
    def __len__(self):return self.n
    def __getitem__(self,i):
        if i<0:i+=self.n
        if not 0<=i<self.n:raise IndexError(i)
        return frame(self.last,i/self.fps)
