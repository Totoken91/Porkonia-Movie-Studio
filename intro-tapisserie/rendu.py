"""rendu.py : images finales. frame(i) -> RGB uint8 1080p ; python3 rendu.py : ouvrier qui prend les segments non faits."""
import os,sys,subprocess,time
import numpy as np,cv2
from salle import *
cv2.setNumThreads(1)
FPS=24; NF=int(round(FIN*FPS)); W,H=1920,1080; SEG=48
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rx=(xx-W/2)/(W/2); ry=(yy-H/2)/(H/2); RR=np.sqrt(rx*rx*.75+ry*ry*.55)
VIG=np.clip(1-.30*np.clip(RR-.45,0,1)**1.6*1.55,0,1).astype(np.float32); VIG3=cv2.merge([VIG*1.0,VIG*.995,VIG*.98])
MAC=np.clip((np.sqrt(rx*rx*1.1+(ry*1.05)**2)-.30)/.62,0,1); MAC=(MAC*MAC*(3-2*MAC)).astype(np.float32)
def mul8(im,m): return cv2.multiply(im,m,dtype=cv2.CV_8U)
def tap(t,cam_=None):
    im,s=image(t,W,H,2,cam_)
    k=min(max((s-3.0)/4.2,0),1)                                       # gros plan : flou d'objectif sur les bords
    if k>.02:
        b=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),1.0+4.2*k),(W,H),interpolation=cv2.INTER_LINEAR)
        m=cv2.merge([MAC*min(1,k*1.6)]*3); im=cv2.add(cv2.multiply(im,1-m,dtype=cv2.CV_8U),cv2.multiply(b,m,dtype=cv2.CV_8U))
    return mul8(im,VIG3)
def sal(t,w=1440,h=810):
    c,g=plan(t); o=grade(rendu3d(c,g,t,w,h),t).astype(np.float32); o=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC)
    r=np.random.default_rng(int(t*1000)); n=cv2.resize(r.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)*1.5+r.normal(0,.9,(H,W)).astype(np.float32)
    return np.clip(o*(.35+.65*VIG)[...,None]+n[...,None]+.5,0,255).astype(np.uint8)
FX0=.17                                                               # demi-fondu broderie -> salle
def frame(i):
    t=i/FPS
    if t>=TX_: return np.zeros((H,W,3),np.uint8)
    if t<TCUT-FX0: im=tap(t)
    elif t<TCUT+FX0:
        u=(t-TCUT+FX0)/(2*FX0); im=cv2.addWeighted(tap(min(t,TCUT)),1-u,sal(t),u,0)
    elif t<TU: im=sal(t)
    elif t<TD: 
        u=(t-TU)/(TD-TU); im=tap(t,(UX-20+150*u,252,2.12+.10*u)); im=mul8(im,cv2.merge([np.full((H,W),k,np.float32) for k in(.80,.80,.86)]))
    else: im=sal(t)
    if t<1.0: im=mul8(im,np.full((H,W,3),(t/1.0)**1.4,np.float32))
    return im
def seg(n):
    fn=f'seg/{n:03d}.mkv'; a,b=n*SEG,min((n+1)*SEG,NF)
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 11 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {fn}.tmp.mkv',shell=True,stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(fn+'.tmp.mkv',fn)
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True)
    order=list(range((NF+SEG-1)//SEG))
    if len(sys.argv)>1 and sys.argv[1]=='r': order=order[::-1]
    for n in order:
        if os.path.exists(f'seg/{n:03d}.mkv'): continue
        try: fd=os.open(f'seg/{n:03d}.lock',os.O_CREAT|os.O_EXCL)
        except FileExistsError: continue
        os.close(fd); t0=time.time(); seg(n); os.remove(f'seg/{n:03d}.lock'); print(n,round(time.time()-t0,1),flush=True)
