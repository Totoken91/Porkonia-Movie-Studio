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
    y,x=np.mgrid[:SH,:SW].astype('f')
    l=6+14*np.exp(-((x-362)/564)**2-((y-251)/490)**2)
    im=Image.fromarray(light(np.stack((l*.85,l,l*1.05),axis=2)))
    d=ImageDraw.Draw(im)
    amber=(255,162,50)
    ivory=(245,244,227)
    def txt(x,y,s,size,col,anchor='mm',bold=False):
        f=ImageFont.truetype(str(ROOT/('Hind-SemiBold.woff' if bold else 'Hind-Medium.woff')),size)
        d.text((x+1,y+3),s,font=f,anchor=anchor,fill=(5,6,9))
        d.text((x,y),s,font=f,anchor=anchor,fill=col)
    # Pictogramme de prise DV débranchée
    d.line([(377,270),(411,270)],fill=amber,width=10)
    d.rounded_rectangle((404,244,449,296),radius=8,outline=amber,width=8)
    d.rectangle((441,239,449,301),fill=amber)
    for yy in (256,279):d.line([(449,yy),(466,yy)],fill=amber,width=8)
    d.line([(535,270),(567,270)],fill=amber,width=10)
    d.rounded_rectangle((503,244,543,296),radius=8,outline=amber,width=8)
    d.rectangle((499,239,507,301),fill=amber)
    d.line([(491,222),(460,315)],fill=amber,width=9)
    txt(472,383,'NO SIGNAL',90,ivory,'mm',True)
    txt(42,54,'DV IN',34,(207,211,205),'lm',True)
    txt(898,54,'SP',32,(200,204,199),'rm')
    txt(43,657,'– – : – – : – –',30,(149,157,154),'lm')
    txt(903,657,'48 kHz',29,(149,157,154),'rm')
    return np.array(im)

def lost(last,menu,u):
    rng=np.random.default_rng(1284+int(u*25))
    fade=ease((u-.04)/.5)
    out=menu.copy()
    if u<.56:
        src=cv2.resize(last,(SW,SH),interpolation=cv2.INTER_AREA)
        mask=cv2.resize((rng.random((30,40))<fade).astype('uint8'),(SW,SH),interpolation=0)
        out=np.where(mask[:,:,None],menu,src)
    burst=max(exp(-((u-a)/w)**2) for a,w in [(.14,.103),(.38,.079),(.72,.035),(1.54,.034),(2.93,.038)])
    if burst>.02:
        for i in range(int(53*burst*(1 if u<.55 else .28))):
            x,y=rng.integers(0,39)*24,rng.integers(0,29)*24
            block=out[y:y+24,x:x+rng.integers(1,8)*24]
            block[:]=light(block.astype('f')+rng.uniform(-1,1,(1,1,3))*[88,66,50]*burst)
        for i in range(int(burst*(14 if u<.55 else 4))):
            y=rng.integers(10,660)
            row=out[y:y+rng.integers(3,27)]
            row[:]=np.roll(row,int(rng.uniform(-102,102)*burst),axis=1)
            row[:,:,0]=np.roll(row[:,:,0],int(8*burst),axis=1)
    if u>.38:
        cv2.rectangle(out,(143,39),(190,64),(198,204,200),3)
        cv2.rectangle(out,(191,46),(197,57),(198,204,200),-1)
        if int(u*2.7)%2:cv2.rectangle(out,(148,44),(157,59),(255,114,42),-1)
    return out

@lru_cache(maxsize=1)
def assets():
    yy,xx=np.mgrid[:SH,:SW].astype('f')
    return body(),osd(),xx,yy

def frame(last,t):
    if t<1:
        gain=1-ease(t/.19)
        return cv2.addWeighted(last,1+.32*gain,np.full_like(last,255),.52*gain,0) if gain else last
    if t>=5.87:return np.zeros_like(last)
    cam,menu,xx,yy=assets()
    u=t-1
    z=ease((u-.51)/2.44)
    front=cam.copy()
    raw=lost(last,menu,u)
    # Verre traité, reflet oblique qui se déplace avec le boîtier.
    reflection=(.5+np.tanh((310+340*z-xx*.64-yy)/62)*.5)*z
    shading=(.955+.045*np.cos(yy*2.094))*(1-.09*((xx-472)/472)**2)
    off=ease((u-3.68)/.31)
    screen=raw.astype('f')*(shading*(1-off))[...,None]
    screen+=np.float32([7,10,12])*off+np.float32([16,19,23])*reflection[...,None]
    front[Y:Y+SH,X:X+SW]=light(screen)
    led=1-ease((u-3.98)/.25)
    if led>0:
        c=(236,120,19) if u<.46 or u>3.64 else (105,250,86)
        cv2.circle(front,(291,82),9,tuple(int(k*led) for k in c),-1,cv2.LINE_AA)
    sc=W/SW+(1-W/SW)*z
    M=np.float32([[sc,0,(1-z)*(-X*W/SW)],[0,sc,(1-z)*(-Y*H/SH)]])
    rgb=cv2.warpAffine(front,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if z<1 else front
    gain=1-ease((u-4.19)/.68)
    if gain<1:rgb=cv2.convertScaleAbs(rgb,alpha=gain)
    h,w=last.shape[:2]
    if (w,h)!=(W,H):
        k=min(w/W,h/H);ww,hh=round(W*k),round(H*k)
        pic=np.zeros_like(last); a,b=(w-ww)//2,(h-hh)//2
        pic[b:b+hh,a:a+ww]=cv2.resize(rgb,(ww,hh),interpolation=cv2.INTER_AREA)
        rgb=pic
    return rgb
class Sequence:
    """Accès indexé sans conserver 310 images HD en mémoire."""
    def __init__(self,last,fps,end):
        self.last=last.copy()
        self.fps=fps
        self.n=round(end*fps)
    def __len__(self):return self.n
    def __getitem__(self,i):
        if i<0:i+=self.n
        if not 0<=i<self.n:raise IndexError(i)
        return frame(self.last,i/self.fps)
