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
ink=(18,10,30)
pink=(255,22,121)
@lru_cache(4)
def layers(first,second,artists,credit):
    # Contraste entre écusson métallique et écriture au feutre.
    m=np.pad(label(first.upper(),'Rubik-BlackItalic.woff',520,632,201),36)
    y,x=np.indices(m.shape,dtype='f')
    d=cv2.distanceTransform(m,2,5)
    v=(y-36)/201+.038*np.sin(x*.012)
    col=np.stack([np.interp(v,[0,.12,.33,.47,.49,.59,.79,1],p) for p in zip(
        (248,253,255),(159,183,218),(207,235,255),(255,255,255),(47,36,64),(125,106,131),(255,240,229),(164,190,228))],axis=2)
    nx=cv2.Sobel(d,cv2.CV_32F,1,0)/8
    ny=cv2.Sobel(d,cv2.CV_32F,0,1)/8
    edge=np.clip((9-d)/4,0,1)[...,None]
    col=np.clip(col*(1-edge)+(142+108*ny+54*nx+32*np.cos(d))[:,:,None]*edge,0,255)
    A=flat(np.roll(dil(m,16),10,0),(255,247,233))
    put(A,np.roll(dil(m,12),11,0),ink);put(A,dil(m,12),ink)
    put(A,dil(m,4),(239,240,255));put(A,dil(m,2),ink);put(A,m,col)
    m=np.pad(label(second.upper(),'PermanentMarker-Regular.woff',530,1060,270),37)
    y,x=np.indices(m.shape,dtype='f')
    rng=np.random.default_rng(42)
    grit=rng.normal(0,6,m.shape)+np.minimum(0,cv2.blur(rng.normal(0,1,m.shape).astype('f'),(17,1))+.4)*130
    col=np.clip(np.stack([255+grit,104-y*.31+grit,183-y*.23+grit],2),0,255)
    B=flat(dil(m,21),(255,248,241))
    put(B,dil(m,16),ink);put(B,m,col)
    def credit_layer(s,ww,hh,stroke):
        mask=np.pad(label(s,'Hind-SemiBold.woff' if stroke>2 else 'Hind-Medium.woff',116,ww,hh),15)
        L=flat(dil(mask,stroke),(16,10,28))
        put(L,mask,(255,254,248))
        return L
    C=credit_layer(artists,992,51,4)
    D=credit_layer(credit,354,30,2)
    return A,B,C,D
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
@lru_cache(1)
def scribbles():
    deco=np.zeros((720,1290,4),np.uint8)
    for i in range(10):
        for j in range(3):
            X=735+i*26-j*6;Y=158+j*24-i*2
            color=ink if (i+j)%2 else (255,245,223)
            cv2.fillPoly(deco,[np.int32([(X,Y),(X+26,Y-2),(X+20,Y+22),(X-6,Y+24)])],(*color,255),cv2.LINE_AA)
    for x,y,r,rot in [(1073,185,75,.22),(125,216,54,-.17),(1165,216,32,.08)]:
        pts=np.int32([(x+r*sin(4*pi*i/5+rot),y-r*cos(4*pi*i/5+rot)) for i in range(5)])
        for c,b in [(ink,18),(pink if r>35 else (255,247,223),8)]:
            cv2.polylines(deco,[pts],True,(*c,255),b,cv2.LINE_AA)
    return deco
def titre(frame,t,a,b,parties,artistes,mention):
    dt=t-a;out=ease((t-b+.42)/.42)
    if dt<0 or t>b:return frame
    A,B,C,D=layers(parties[0][0],parties[1][0],artistes,mention)
    alpha=ease(dt/.15)*(1-out)
    H,W=frame.shape[:2];k=min(W/1440,H/1080)
    yy,xx=np.mgrid[0:H:6,0:W:6].astype('f')
    shade=np.exp(-(((xx-W/2)/(670*k))**2+((yy-H/2)/(421*k))**2))
    frame[:]=cv2.multiply(frame,cv2.merge([cv2.resize(np.uint8(255-99*shade*alpha),(W,H))]*3),scale=1/255)
    def impact(s):return exp(-max(dt-s,0)*12)*sin(max(dt-s,0)*32)
    dx=impact(.43)*13;dy=impact(.15)*15+impact(.43)*10
    stamp(frame,scribbles(),720,441,5,1+.07*impact(.54),ease((dt-.43)/.23)*(1-out))
    u=ease(dt/.15)
    stamp(frame,A,550+dx-156*out,348+dy-79*(1-u),5.5+5*(1-u),1+.47*(1-u)-.09*impact(.15),alpha,(-610+(dt-1.10)*1080) if 1<dt<2.1 else None)
    u=ease((dt-.21)/.22)
    stamp(frame,B,710+dx+210*out+490*(1-u),522+dy,5.5-9*(1-u),1+.14*(1-u)-.10*impact(.43),u*(1-out))
    v=ease((dt-.49)/.35)
    if v:
        coords=np.array([[284,742],[526,714],[891,672],[1087,660],[1104,668],[885,698],[417,744]],'f')
        coords[:,0]=284+(coords[:,0]-284)*v
        coords=(coords-[720,540])*k+[W/2,H/2]
        for c,n in [(ink,8),(pink,0)]:
            line=frame.copy() if out else frame
            cv2.polylines(line,[np.int32(coords)],True,c,max(1,int(k*(6+n))),cv2.LINE_AA)
            if out:cv2.addWeighted(line,1-out,frame,out,0,frame)
    stamp(frame,C,720,803+26*(1-v),0,1,v*(1-out))
    stamp(frame,D,720,870,0,1,ease((dt-.74)/.25)*(1-out))
    return frame
