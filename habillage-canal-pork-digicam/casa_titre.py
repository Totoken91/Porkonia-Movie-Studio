"""Titre pop-punk propre au clip Casa déraille. Calque RGB prémultiplié."""
import cv2, numpy as np
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
from pathlib import Path
from math import sin,cos,pi,exp
P=Path(__file__).parent/'polices'
def ease(x):
    x=min(1,max(0,x))
    return x*x*(3-2*x)
def label(word,font,size,w,h):
    f=ImageFont.truetype(str(P/font),size)
    box=f.getbbox(word)
    im=Image.new('L',(box[2]-box[0]+10,box[3]-box[1]+10))
    ImageDraw.Draw(im).text((5-box[0],5-box[1]),word,font=f,fill=255)
    return cv2.resize(np.array(im.crop(im.getbbox())),(w,h),interpolation=cv2.INTER_AREA)
def dil(a,r):
    return cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r*2+1,)*2))
def put(img,m,col):
    a=m.astype('f')[...,None]/255
    img[:,:,:3]=img[:,:,:3]*(1-a)+np.asarray(col)*a
    img[:,:,3]=np.maximum(img[:,:,3],m)
def flat(m,c):
    out=np.zeros((*m.shape,4),'uint8')
    put(out,m,c)
    return out
def stamp(img,L,x,y,angle,scale,opacity=1,gloss=None):
    if opacity<.005 or scale<.01:return
    h,w=L.shape[:2];H,W=img.shape[:2]
    k=min(W/1440,H/1080)
    m=cv2.getRotationMatrix2D((w/2,h/2),angle,k*scale)
    m[:,2]+=(W/2+(x-720)*k-w/2,H/2+(y-540)*k-h/2)
    p=cv2.transform(np.float32([[[0,0],[w,0],[w,h],[0,h]]]),m)[0]
    x0,y0=np.maximum(0,np.floor(p.min(0)).astype(int)-2)
    x1,y1=np.minimum([W,H],np.ceil(p.max(0)).astype(int)+2)
    if x0>=x1 or y0>=y1:return
    m[:,2]-=(x0,y0)
    l=cv2.warpAffine(L,m,(x1-x0,y1-y0))
    a=l[:,:,3].astype('f')/255
    rgb=l[:,:,:3].astype('f')
    if gloss is not None:
        yy,xx=np.indices(a.shape,dtype='f')
        gl=np.exp(-(((xx+x0-W/2+.38*(yy+y0-H/2))/k-gloss)/46)**2)
        rgb+=gl[...,None]*(rgb/255)**2*120
    roi=img[y0:y1,x0:x1]
    roi[:]=np.clip(roi*(1-opacity*a[...,None])+opacity*rgb,0,255)
# Dessin original : capitales anguleuses découpées, coordonnées sur cadratin de 100.
glyph={
 'C': [[(107,-5),(91,27),(44,26),(33,74),(87,64),(69,94),(-4,108),(12,17)]],
 'A': [[(-10,106),(36,6),(90,-3),(98,100),(61,96),(61,78),(34,80),(27,99)],[(45,58),(60,25),(61,56)]],
 'S': [[(110,-6),(92,22),(35,30),(93,43),(83,87),(-15,111),(5,78),(66,69),(5,57),(16,12)]],
 'D': [[(-8,0),(68,0),(102,27),(90,72),(-3,110),(6,21)],[(37,24),(62,25),(66,57),(31,72)]],
 'É': [[(2,7),(103,-3),(89,21),(40,28),(36,42),(79,35),(73,57),(32,64),(30,79),(92,69),(79,94),(-5,104)],[(27,-3),(49,-21),(90,-25),(62,-7)]],
 'R': [[(9,4),(77,-2),(100,12),(86,53),(64,60),(103,106),(55,95),(32,65),(28,99),(-4,105)],[(39,25),(67,18),(63,37),(34,45)]],
 'I': [[(18,4),(87,-8),(57,96),(-4,105)]],
 'L': [[(14,1),(57,-6),(36,76),(98,63),(86,96),(-6,104)]],
 'E': [[(6,5),(111,-6),(94,19),(45,27),(41,41),(90,33),(78,56),(37,65),(34,77),(104,66),(82,95),(-2,106)]],
}
ink=(16,14,19)
paper=(255,247,218)
rose=(255,27,83)
def material(mask,col,seed):
    h,w=mask.shape
    rng=np.random.default_rng(seed)
    n=rng.normal(size=mask.shape).astype('f')
    coarse=cv2.resize(rng.normal(size=(h//8,w//8)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
    m=cv2.remap(mask,*[g+cv2.GaussianBlur(rng.normal(size=(h,w)).astype('f'),(3,3),.7)*1.3 for g in np.indices((h,w),dtype='f')[::-1]],cv2.INTER_LINEAR)
    color=np.clip(np.float32(col)+(n*7+coarse*4)[...,None],0,255)
    fog=cv2.blur(n,(6,2))
    color[(n+coarse*.36+fog*1.1)>2.72]=ink
    for _ in range(w//9):
        x,y=rng.integers(0,w),rng.integers(0,h)
        length=int(min(85,rng.pareto(1.7)*12+3))
        cv2.line(color,(x,y),(x+length,y-int(length*.26)+int(rng.integers(-2,3))),ink,int(rng.choice([1,1,1,2])))
    L=flat(np.roll(dil(m,9),9,0),ink)
    put(L,dil(m,7),ink)
    put(L,m,color)
    return L
def word(s,width,height,col,seed):
    widths={'I':.57,'L':.91}
    spans=[widths.get(c,1) for c in s]
    step=width/(sum(spans)+.065*(len(s)-1))
    rng=np.random.default_rng(seed)
    mask=np.zeros((height+210,width+240),np.uint8)
    x=115
    for c,sw in zip(s,spans):
        y=105+rng.integers(-6,7)
        scale=rng.uniform(.964,1.05)
        for j,poly in enumerate(glyph[c]):
            px,py=np.float32(poly).T/100
            pts=np.stack([x+step*sw*px+(.5-py)*height*.115,y+height*(py-.5)*scale+height*.5],1)
            cv2.fillPoly(mask,[np.int32(pts*16)],255 if j==0 or c=="É" else 0,cv2.LINE_AA,4)
        x+=step*(sw+.065)
    return material(mask,col,seed)
@lru_cache(4)
def layers(artists,credit):
    A=word('CASA',555,173,rose,105)
    B=word('DÉRAILLE',1042,202,paper,34)
    def note(s,w,h,r):
        m=np.pad(label(s,'Hind-SemiBold.woff',120,w,h),18)
        out=flat(dil(m,r),ink)
        put(out,m,(255,254,246))
        return out
    return A,B,note(artists,978,48,4),note(credit,355,30,2) if credit else None
@lru_cache(1)
def scratches():
    # Deux coups de pinceau effilochés.
    m=np.zeros((710,1350),np.uint8)
    rng=np.random.default_rng(16)
    for x0,y0,x1,y1,r in [(119,613,1247,588,18),(364,645,1049,581,9)]:
        for i in range(66):
            a=rng.uniform(-r,r)
            x=x0+int(min(310,rng.pareto(2)*64))
            b=x1-int(min(310,rng.pareto(2)*79))
            cv2.line(m,(x,int(y0+a)),(b,int(y1+a*.18)),255,int(rng.integers(1,4)),cv2.LINE_AA)
    return material(m,rose,42)
@lru_cache(1)
def bolts():
    m=np.zeros((330,1240),np.uint8)
    for j in [1,-1]:
        pts=np.int32([(620+j*(x-620),y) for x,y in [(205,67),(97,58),(196,142),(156,146),(264,209),(217,163),(255,156)]])
        cv2.fillPoly(m,[pts],255)
    return material(m,rose,52)
@lru_cache(1)
def inkdust():
    rng=np.random.default_rng(42)
    m=np.zeros((730,1360),np.uint8)
    for x0,y0,dx,dy in [(197,464,67,118),(1164,474,57,99),(666,374,223,85),(460,223,100,42),(882,195,93,39)]:
        for i in range(600):
            p=rng.normal();q=rng.normal()
            x=int(x0+p*dx-q*17);y=int(y0+q*dy)
            if x<37 or x>1323 or y<75 or y>626:continue
            r=int(min(14,12/(1+p*p+q*q)*rng.pareto(2.8)))
            cv2.circle(m,(x,y),max(1,r),255,-1,cv2.LINE_AA)
    for i in range(80):
        x=rng.integers(108,1056); y=rng.integers(395,555)
        cv2.line(m,(x,y),(x+rng.integers(30,194),y-rng.integers(0,42)),255,rng.integers(1,6).item(),cv2.LINE_AA)
    return flat(m,(14,11,15))
def titre(frame,t,a,b,parties,artistes,mention):
    dt=t-a;out=ease((t-b+.45)/.45)
    if dt<0 or t>b:return frame
    A,B,C,D=layers(artistes,mention)
    H,W=frame.shape[:2]
    k=min(W/1440,H/1080)
    yy,xx=np.mgrid[0:H:7,0:W:7].astype('f')
    shade=np.exp(-(((xx-W/2)/(684*k))**2+((yy-H/2)/(450*k))**2))
    frame[:]=cv2.multiply(frame,cv2.merge([cv2.resize(np.uint8(255-122*shade*ease(dt/.2)*(1-out)),(W,H))]*3),scale=1/255)
    def hit(when):
        q=max(0,dt-when)
        return sin(29*q)*exp(-9*q)
    v=ease(dt/.18);u=ease((dt-.22)/.235);accent=ease((dt-.39)/.25)
    s=1+.016*ease(dt/4.5)
    y=hit(.43)*12
    stamp(frame,inkdust(),720,443+y,4,s,ease((dt-.28)/.18)*(1-out))
    stamp(frame,bolts(),740,318+y,4,s*(.63+.37*accent)*.98,accent*(1-out))
    if dt>.49:
        paint=scratches()
        reveal=ease((dt-.49)/.42)
        if reveal<1:
            paint=paint.copy()
            paint[:,int(85+reveal*1195):]=0
        stamp(frame,paint,720,457,4,.91*s,1-out)
    stamp(frame,A,740-195*out,282-132*(1-v)+y,5-9*(1-v),s*(1+.29*(1-v)-.117*hit(.16)),v*(1-out))
    
    stamp(frame,B,713+218*out+62*(1-u),556+136*(1-u)+y,4+6*(1-u),s*(1+.32*(1-u)-.125*hit(.445)),u*(1-out))
    v=ease((dt-.606)/.24)
    stamp(frame,C,720,810+21*(1-v),0,1,v*(1-out))
    if D is not None:stamp(frame,D,720,867,0,1,ease((dt-.79)/.23)*(1-out))
    return frame
