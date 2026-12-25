"""Textures de coque : R = hauteur, G = teinte, B = fenetres allumees."""
import numpy as np, cv2
def plates(W,H,rows,aspect,seed,win=.35,scale=1.0,trench=(),wfun=None):
    r=np.random.default_rng(seed); h=np.full((H,W),150,np.uint8); g=np.full((H,W),128,np.uint8); b=np.zeros((H,W),np.uint8)
    def rect(x0,y0,x1,y1,hh,gg,gap):
        cv2.rectangle(h,(x0,y0),(x1,y1),40,-1); cv2.rectangle(g,(x0,y0),(x1,y1),30,-1)
        if x1-x0>2*gap and y1-y0>2*gap:
            cv2.rectangle(h,(x0+gap,y0+gap),(x1-gap,y1-gap),int(hh),-1); cv2.rectangle(g,(x0+gap,y0+gap),(x1-gap,y1-gap),int(gg),-1)
    def split(x0,y0,x1,y1,d):
        w,hh=x1-x0,y1-y0
        if d>0 and r.random()<(.95 if d>2 else .72) and max(w/wloc,hh)>26*scale:
            if w/wloc>hh: c=int(x0+w*r.choice([.33,.5,.62,.25,.75])); split(x0,y0,c,y1,d-1); split(c,y0,x1,y1,d-1)
            else: c=int(y0+hh*r.choice([.33,.5,.7])); split(x0,y0,x1,c,d-1); split(x0,c,x1,y1,d-1)
            return
        gap=max(1,int(2*scale)); gapx=max(1,int(2*scale*wloc))
        hv=r.normal(165,16); gv=np.clip(r.normal(158,24),95,225)
        k=r.random()
        if k<.035: gv=20; hv=70                      # trappe sombre mecanique
        if .035<k<.05: gv=255                         # plaque doree
        cv2.rectangle(h,(x0,y0),(x1,y1),50,-1); cv2.rectangle(g,(x0,y0),(x1,y1),40,-1)
        cv2.rectangle(h,(x0+gapx,y0+gap),(x1-gapx,y1-gap),int(np.clip(hv,60,230)),-1); cv2.rectangle(g,(x0+gapx,y0+gap),(x1-gapx,y1-gap),int(gv),-1)
        if k<.035 and w>20*wloc and hh>14:            # tuyaux
            for x in np.arange(x0+3*gapx,x1-3*gapx,max(4,5*wloc*scale)): cv2.rectangle(h,(int(x),y0+3*gap),(int(x+2*wloc*scale),y1-3*gap),int(r.integers(90,200)),-1)
        if k>.45 and w>30*wloc and hh>12*scale:      # details : rivets, sous-plaques, rainures
            for _ in range(r.integers(1,5)):
                xa=int(r.uniform(x0+4*gapx,max(x1-8*gapx,x0+4*gapx+1))); ya=int(r.uniform(y0+3*gap,max(y1-6*gap,y0+3*gap+1))); ww=int(r.uniform(4,26)*wloc*scale); h2=int(r.uniform(3,12)*scale)
                cv2.rectangle(h,(xa,ya),(min(xa+ww,x1-3*gapx),min(ya+h2,y1-2*gap)),int(np.clip(hv+r.choice([-55,35,45]),20,250)),-1)
        if r.random()<win and w>24*wloc and hh>9*scale:   # rangees de fenetres
            for ro in range(r.integers(1,4)):
                y=int(y0+hh*(.25+.22*ro)); 
                if y+2>=y1-gap: break
                sz=max(1,round(1.6*scale)); st=max(3,6*wloc*scale)
                for x in np.arange(x0+5*gapx,x1-5*gapx,st):
                    if r.random()<.62: cv2.rectangle(b,(int(x),y),(int(x+max(1,2.2*wloc*scale)),y+sz-1),int(r.integers(90,255)),-1)
    y=0
    while y<H:
        hh=int(H/rows*r.choice([.5,.8,1,1.3,1.7])); y1=min(H,y+hh)
        wloc=wfun((y+y1)/2/H) if wfun else 1.0
        x=0
        while x<W:
            w=int(H/rows*aspect*wloc*r.uniform(1.2,3.6)); x1=min(W,x+w); split(x,y,x1,y1,4); x=x1
        y=y1
    for t in trench:
        a,bb=int(t[0]*H),int(t[1]*H); cv2.rectangle(h,(0,a),(W,bb),8,-1); cv2.rectangle(g,(0,a),(W,bb),10,-1)
        for x in np.arange(0,W,W/900): 
            if r.random()<.5: cv2.rectangle(h,(int(x),a+3),(int(x+W/1500),bb-3),int(r.integers(30,150)),-1)
            if r.random()<.35: cv2.rectangle(b,(int(x),(a+bb)//2),(int(x+W/2600),(a+bb)//2+2),255,-1)
    return cv2.merge([b,g,h])   # ecrit en BGR -> R=h
if __name__=='__main__':
    # tete : x = angle depuis le haut (0..pi, symetrique), y = angle depuis l'axe du groin (0..pi)
    f=lambda v: 1/max(np.sin(v*np.pi),.15)
    cv2.imwrite('g_head.png',plates(6144,6144,54,1.0,3,.42,1.15,[(.262,.270),(.40,.412),(.60,.606)],f),[cv2.IMWRITE_PNG_COMPRESSION,1])
    cv2.imwrite('g_flat.png',plates(4096,4096,22,1.0,15,.35,1.7),[cv2.IMWRITE_PNG_COMPRESSION,1])
    cv2.imwrite('g_tun.png',plates(4096,8192,60,1.0,21,.35,1.6,[(i/12+.03,i/12+.034) for i in range(12)]),[cv2.IMWRITE_PNG_COMPRESSION,1])
