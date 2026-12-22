import numpy as np,cv2; from comp import rd,bloom,grade,blur
F=np.float32
def rgba(p,H=None,glow=.55,cut=None):
    """-> RGBA droit uint8, halo compris"""
    a=rd(p); al=np.clip(a[...,3:],0,1); h=a.shape[0]; x=a[...,:3]; b=bloom(x,h*1.0,1.0,glow); g=grade(b,1.08); lum=np.clip((b-x).max(2,keepdims=True)*1.1,0,1)**.7; A=np.maximum(al,lum*.85*(1-al)+al); c=np.clip(g,0,1)
    ref=grade(np.where(al>0,b/np.maximum(A,.05),b/np.maximum(A,.05)),1.08); out=np.dstack([np.clip(np.where(al>.99,c,ref),0,1),A]); return (out*255+.5).astype(np.uint8)
if __name__=='__main__':
    L=rgba('t/logo.exr'); m=L[...,3]>10; ys,xs=np.where(m); print(L.shape,xs.min(),xs.max(),ys.min(),ys.max())
    def on(L,c): a=L[...,3:]/255.; return (L[...,:3]*a+np.array(c)*(1-a)).astype(np.uint8)
    r=[on(L,(20,22,30)),on(L,(150,170,185))]
    v=[cv2.resize(on(rgba('tour/v_%03d.exr'%i),(60,75,90)),(360,360)) for i in (0,4,8,13,18)]; r.append(np.hstack(v)); cv2.imwrite('t/lg.jpg',np.vstack(r)[...,::-1])
