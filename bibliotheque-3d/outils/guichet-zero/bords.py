import cv2,numpy as np
o=cv2.imread('/tmp/o.png',0).astype(float);r=cv2.imread('ref/ref.png',0).astype(float)
def dec(a,b):   # décalage de b vers a (sous-pixel)
    a=np.gradient(a);b=np.gradient(b);n=len(a);x=np.arange(n);best=(1e9,0)
    for d in np.arange(-4,4.01,.1):
        e=((a-np.interp(x-d,x,b))[5:-5]**2).sum()
        if e<best[0]:best=(e,d)
    return round(best[1],1)
V=dict(D=[(983,y) for y in range(60,1080,130)],F=[(int(69+21*y/1086),y) for y in range(60,1080,130)],G=[(604,y) for y in(280,420,560,700)],L1=[(186,y) for y in(400,500,600,700)],L2r=[(312,y) for y in(420,500,600)],L3=[(375,y) for y in(430,500,550)],R2=[(516,y) for y in(430,500,560)],ouv=[(785,y) for y in(420,480,550)],emb=[(802,y) for y in(410,450,480)],mach=[(799,y) for y in(520,550)],machd=[(849,y) for y in(520,550)],ar=[(838,y) for y in(530,560)],jg=[(910,y) for y in(547,557,568)],jd=[(950,y) for y in(547,557,568)])
for n,L in V.items(): print(n,[dec(r[y-3:y+4,x-13:x+14].mean(0),o[y-3:y+4,x-13:x+14].mean(0)) for x,y in L])
H_=dict(plG=[(x,752+int((x-606)*.074)) for x in(640,720,800,900,970)],plL1=[(x,745-int((x-90)*.25)) for x in(100,140,180)],plL2=[(x,620) for x in(200,250,290)],compH=[(x,571+int((x-785)*.022)) for x in(772,900,970)],compB=[(x,583+int((x-785)*.022)) for x in(780,870,960)],lin=[(x,389-int((x-785)*.027)) for x in(790,870,960)],mac=[(x,491) for x in(815,830)],jt=[(x,541) for x in(920,930,940)],jb=[(x,574) for x in(920,930,940)],hG=[(x,250-int((x-603)*.063)) for x in(640,760,900)],N1b=[(x,int(216-(x-75)*.1)) for x in(100,200,300)],N1h=[(x,int(191-(x-75)*.1)) for x in(100,200,300)])
for n,L in H_.items(): print(n,[dec(r[y-13:y+14,x-5:x+6].mean(1),o[y-13:y+14,x-5:x+6].mean(1)) for x,y in L])
