"""Finition des images rendues : x/<plan>/NNNN.exr -> s/<plan>.mp4 (1440x1080, 25 i/s, sans logo). python3 image.py plan [..]"""
import sys,os,subprocess; from comp import *
from temps import lisse
from PIL import ImageFont,Image,ImageDraw
from habille import LEG,H_
from bande import F0
FIN=1702; O_=list(F0); LON={n:([*F0.values()][1:]+[FIN])[i]-F0[n] for i,n in enumerate(O_)}; EX=dict(boule=1.05); W,H=1440,1080
def legal():
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=ImageFont.truetype(H_+'/polices/Montserrat-wght.ttf',16); f.set_variation_by_axes([600]); w=d.textlength(LEG,font=f); assert w<W-40
    for dx,dy,co in ((1,1,(20,4,8,255)),(0,0,(240,230,214,255))): d.text(((W-w)/2+dx,1040+dy),LEG,font=f,fill=co)
    return np.array(im)
_c={}
def lue(n,f):
    """image rendue, lumieres comprimees (x/(1+x)) pour le lissage dans le temps ; garde les dernieres en memoire"""
    if (n,f) not in _c:
        x=np.maximum(rd(f'x/{n}/{f:04d}.exr'),0)[...,:4 if n=='orbite' else 3].astype(np.float32); x[...,:3]/=1+x[...,:3]
        if x.shape[1]!=960: x=cv2.resize(x,(960,720),interpolation=cv2.INTER_CUBIC)
        for k in [k for k in _c if k[0]!=n or abs(k[1]-f)>6]: del _c[k]
        _c[(n,f)]=x
    return _c[(n,f)]
def fini(n,f,lg=None,sig=.05,K=2):
    fs=[g for g in range(f-K,f+K+1) if 0<=g<LON[n] and os.path.exists(f'x/{n}/{g:04d}.exr')]; x=lisse([lue(n,g) for g in fs],fs.index(f),sig,[(n,g) for g in fs]) if K else lue(n,f).copy(); z=np.clip(x[...,:3],0,.9995); x[...,:3]=z/(1-z)
    if n=='orbite': c=np.loadtxt(f'x/{n}/{f:04d}.exr.cam'); x=space(x,(c[:3],c[3:7],c[7]),f,f/25,W,H,raw=True)
    else: x=np.maximum(cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4),0)
    x=bloom(x,H,.9,1.0); y=grade(x,EX.get(n,1.04)); y=np.clip(y+.38*(y-cv2.GaussianBlur(y,(0,0),1.2)),0,1); y=finish(y.astype(np.float32),F0[n]+f+7,W,H,.20,.0015)   # presque pas de grain : juste de quoi eviter les bandes
    if lg is not None: a=lg[...,3:]/255.*min(1,max(0,(f/25-.8)/.4)); y=(y*(1-a)+lg[...,:3]*a+.5).astype(np.uint8)
    return y
def plan(n):
    os.makedirs('s',exist_ok=True); lg=legal() if n=='pack' else None; t=f's/{n}.tmp.mp4'
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-threads','1','-preset','veryfast','-crf','10','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',t],stdin=subprocess.PIPE)
    for f in range(LON[n]): q.stdin.write(fini(n,f,lg).tobytes())
    q.stdin.close(); assert q.wait()==0; os.rename(t,f's/{n}.mp4'); print('ok',n,flush=True)
if __name__=='__main__':
    cv2.setNumThreads(1)
    for n in sys.argv[1:]: plan(n)
