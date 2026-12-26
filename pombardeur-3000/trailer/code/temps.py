"""Lissage dans le temps : chaque image est moyennee avec ses voisines recalees par flux optique, sauf la ou elles ne se ressemblent pas
(objets qui passent, eclairs, voyants). C'est ce qui enleve le grain flou qui clignote d'une image a l'autre."""
import cv2,numpy as np
_D=None
def _g(y): return (cv2.cvtColor(np.ascontiguousarray(np.clip(y[...,:3],0,1)),cv2.COLOR_RGB2GRAY)*255).astype(np.uint8)
def flux(a,b):
    global _D
    if _D is None: _D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _D.setFinestScale(1)
    return _D.calc(a,b,None)
_f={}
def flux2(a,b,ka,kb):
    """le meme couple d'images sert plusieurs fois : garde les derniers flux"""
    if ka is None: return flux(a,b)
    if (ka,kb) not in _f:
        if len(_f)>40:
            for k in list(_f)[:12]: del _f[k]
        _f[(ka,kb)]=flux(a,b)
    return _f[(ka,kb)]
def lisse(L,i,sig=.045,cles=None):
    """L : images flottantes 0-1 (fenetre), i : celle qu'on lisse"""
    c=L[i]; h,w=c.shape[:2]; gc=_g(c); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); s=c.copy(); W=np.ones((h,w,1),np.float32); fc=cv2.GaussianBlur(c,(0,0),2.0)
    for j,b in enumerate(L):
        if j==i: continue
        gb=_g(b); kc,kb=(cles[i],cles[j]) if cles else (None,None); f=flux2(gc,gb,kc,kb); r=flux2(gb,gc,kb,kc); mx,my=xx+f[...,0],yy+f[...,1]; q=cv2.remap(b,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); rr=cv2.remap(r,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        ar=np.sqrt(((f+rr)**2).sum(2)); d=np.abs(cv2.GaussianBlur(q,(0,0),2.0)-fc).max(2)
        k=np.exp(-(d/sig)**2)*np.exp(-(ar/1.5)**2)*((mx>=0)&(mx<=w-1)&(my>=0)&(my<=h-1)); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),1.0)[...,None]; s+=q*k; W+=k
    return s/W
