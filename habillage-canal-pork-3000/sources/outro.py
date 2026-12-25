"""Montage de l'outro : l'image finale de la video (n'importe laquelle) est projetee dans le bureau de demonstration."""
import sys,json,glob,os,math,numpy as np,cv2,OpenEXR
from comp import grade,bloom,finish,blur,q2m
F=np.float32
SW,SH,SZ,SY=2.6,1.95,1.62,6.0
LENS=np.array([.72,2.43,.78+.79])
def raw(p):
    d={}
    for q in OpenEXR.File(p).parts:
        n=q.name().split('.',1)[-1]; c=list(q.channels.values()); d[n]=np.array(c[0].pixels,F) if len(c)==1 else np.stack([np.array(v.pixels,F) for k,v in sorted(q.channels.items(),key=lambda kv:kv[0])],-1)
    return d
def denoise(c,a,n):
    from pyoidn import denoise as dn
    return np.array((dn if callable(dn) else dn.denoise)(np.ascontiguousarray(c),albedo=np.ascontiguousarray(a),normal=np.ascontiguousarray(n),hdr=True),F)
def plate(p):
    """-> S,P,A debruites et alpha ; garde en .npz"""
    q=p[:-4]+'.npz'
    if os.path.exists(q):
        d=np.load(q); return [d[k].astype(F) for k in 'SPAa']
    d=raw(p); al=np.clip(d['Denoising Albedo'],0,1); n=d['Denoising Normal']; o=[denoise(np.nan_to_num(d['Combined_'+k][...,:3]),al,n) for k in 'SPA']; a=d['Combined'][...,3]
    np.savez(q,**{k:v.astype(np.float16) for k,v in zip('SPAa',o+[a])}); return o+[a]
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
def cams(pre):
    J={}
    for j in glob.glob(pre+'cam*.json'): J.update({int(k):v for k,v in json.load(open(j)).items()})
    return J
def blue(W=1440,H=1080):
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(W,H),(16,44,214)); d=ImageDraw.Draw(im); f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',int(s*H/1080)); d.text((W/2,H*.45),'NO SIGNAL',font=f(128),fill=(236,242,255),anchor='mm'); d.text((W/2,H*.62),'SURCHAUFFE VENTILATEUR',font=f(50),fill=(236,242,255),anchor='mm'); return np.array(im)
if __name__=='__main__':
    p=sys.argv[1]; k=int(sys.argv[2]); J=cams(p); hero=cv2.imread(sys.argv[3])[...,::-1]; pl=plate(f'{p}{k:04d}.exr'); H,W=pl[0].shape[:2]
    a=frame(pl,J[k],hero,1,2.0,W,H); b=frame(pl,J[k],blue(),1,3.0,W,H,smoke=1.0,power=1.2); c=frame(pl,J[k],blue(),1,3.0,W,H,lamp=0,smoke=.0)
    cv2.imwrite(p+'mix.jpg',np.vstack([finish(q,1,W,H) for q in (a,b,c)])[...,::-1],[1,94])
