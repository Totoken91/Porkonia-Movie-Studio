import cv2,numpy as np
r=cv2.imread('ref/ref.png').astype(np.float32);o=cv2.imread('/tmp/o.png').astype(np.float32)
g=lambda i:cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(0,0),.6)
A,B=g(r),g(o)
def grad(a,ax): return cv2.Sobel(a,5,1,0) if ax==0 else cv2.Sobel(a,5,0,1)
def dec(box,ax):
    x0,x1,y0,y1=box;P=grad(A,ax)[y0:y1,x0:x1];best=[]
    for s in np.arange(-4,4.01,.1):
        M=np.float32([[1,0,s if ax==0 else 0],[0,1,s if ax else 0]]);Q=cv2.warpAffine(grad(B,ax),M,(B.shape[1],B.shape[0]))[y0:y1,x0:x1];best.append(((P*Q).sum()/np.sqrt((P*P).sum()*(Q*Q).sum()),s))
    c,s=max(best);return f'{s:+.1f}({c:.2f})'
for n,b,ax in (('machine gauche',(792,804,520,562),0),('machine arete',(832,842,520,562),0),('machine droite',(844,854,515,562),0),('machine haut',(812,842,484,498),1),('machine bas',(802,834,562,576),1),('levier x',(850,868,450,475),0),('levier haut',(852,864,443,456),1),('axe y',(852,866,492,506),1),('axe bout',(858,872,494,503),0),('joint poignee',(852,864,470,484),1),('bec',(856,870,502,516),1),
 ('jet g',(904,916,543,572),0),('jet d',(943,957,543,572),0),('jet haut',(912,948,536,546),1),('jet 12',(914,946,547,557),1),('jet 23',(914,946,558,568),1),('jet bas',(914,946,568,578),1),('emb g',(779,792,400,480),0),('emb d',(796,808,410,480),0),('linteau',(810,960,384,396),1),('compt haut',(870,905,564,578),1),('compt bas',(790,960,580,592),1),('compt g',(762,774,570,584),0)): print(n,dec(b,ax),end=' | ')
