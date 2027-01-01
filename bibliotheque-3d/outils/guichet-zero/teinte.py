"""Retrouve la teinte vraie de chaque surface : albédo <- albédo × photo / rendu, surface par surface, dans son propre repère redressé."""
import numpy as np,cv2,os,sys
from voir import lin,srgb
from surfaces import *
from scene_base import BASE
SIG=float(sys.argv[1]) if len(sys.argv)>1 else 1.;AM=float(sys.argv[2]) if len(sys.argv)>2 else 1.
def halo(L,c=(1.,.97,.40)):
    """halo de l'appareil autour des lampes brûlées ; L : masque 0..1"""
    g=.20*cv2.GaussianBlur(L,(0,0),2.2)+.036*cv2.GaussianBlur(L,(0,0),8)+.012*cv2.GaussianBlur(L,(0,0),28);return g[...,None]*np.array(c,np.float32)
if __name__=='__main__':
    r=np.load('rendus/r.npy').astype(np.float32);I=np.load('rendus/i.npy')[...,0];ref=lin(cv2.imread('ref/ref.png'))[...,::-1].astype(np.float32);Lm=(np.round(I)==91).astype(np.float32);h=halo(Lm)
    cible=np.maximum(ref-h,ref*.25);ra=np.clip(cible/np.maximum(r,1e-3),.15,6).astype(np.float32);ids=np.round(I).astype(int)
    for n,q in S.items():
        m=(ids==q['i']).astype(np.uint8);pu=m.sum()
        if pu<12: continue
        me=cv2.erode(m,np.ones((3,3),np.uint8),borderValue=1) if pu>600 else m
        if me.sum()<8: me=m
        mf=me.astype(np.float32);num=cv2.GaussianBlur(ra*mf[...,None],(0,0),SIG);den=cv2.GaussianBlur(mf,(0,0),SIG);a=np.where(den[...,None]>.02,num/np.maximum(den,1e-3)[...,None],0).astype(np.float32);v=(den>.3).astype(np.float32)
        # prolonge de quelques pixels au-delà du bord visible
        for s_ in(2,5,14,40):
            d=cv2.GaussianBlur(v,(0,0),s_);b=cv2.GaussianBlur(a*v[...,None],(0,0),s_);k=(v<.5)&(d>.003);a[k]=(b/np.maximum(d,1e-6)[...,None])[k];v[k]=1.
        g=grille(n);H_,W_=g.shape[:2];f=f'tex/t_{n}.npy';T=np.load(f).astype(np.float32) if os.path.exists(f) else np.ones((H_,W_,3),np.float32)*np.array(BASE[q['genre']],np.float32)
        K=cv2.remap(a,g[...,0],g[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0));vis=cv2.remap(mf,g[...,0],g[...,1],cv2.INTER_LINEAR,borderValue=0);ok=cv2.remap(v,g[...,0],g[...,1],cv2.INTER_LINEAR,borderValue=0)>.5
        K=np.clip(K,.15,6)**AM;T2=T*np.where(ok[...,None],K,1)
        if not os.path.exists(f):        # partie cachée : couleur moyenne de la partie vue, pour que le décor tienne aussi sous un autre angle
            mo=np.median(T2[vis>.5],0) if (vis>.5).sum()>20 else T2.mean((0,1));T2=np.where(ok[...,None],T2,mo)
        T2=np.clip(T2,.002,.93);np.save(f,T2.astype(np.float32));cv2.imwrite(f'tex/t_{n}.png',(T2[...,::-1]*65535).astype(np.uint16))
        print(n,pu,np.median(T2[vis>.5],0).round(3) if (vis>.5).any() else '',round(float((T2[vis>.5]>.92).mean()),3) if (vis>.5).any() else '')
    # les objets : la photo projetée depuis l'appareil
    m=(ids==95).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));f='tex/objets.npy';T=np.load(f) if os.path.exists(f) else np.ones((1086,1448,3),np.float32);ro=np.clip(cible/np.maximum(r,1e-3),.3,3).astype(np.float32);mf=m.astype(np.float32);sg=.45
    a=cv2.GaussianBlur(ro*mf[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(mf,(0,0),sg),1e-3)[...,None];T=np.where(m[...,None]>0,np.clip(T*a**AM,.02,6),T);k=mf.copy();W_=T*mf[...,None]
    for s_ in(1,3,8):
        d=cv2.GaussianBlur(k,(0,0),s_);b=cv2.GaussianBlur(W_*k[...,None],(0,0),s_);q=(k<.5)&(d>.01);W_[q]=(b/np.maximum(d,1e-6)[...,None])[q];k[q]=1
    W_[k<.5]=1;np.save(f,W_.astype(np.float32));print('objets',m.sum(),round(float(np.abs(np.log(a[m>0])).mean()),3))
