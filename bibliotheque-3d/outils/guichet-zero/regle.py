import numpy as np,cv2,json
from scipy.optimize import nnls
from voir import lin,srgb
from surfaces import S
G=['vus','haut','droite','gauche','loin','guichet','flash','monde','l3'];X=[np.load(f'rendus/g_{g}.npy') for g in G];h,w=X[0].shape[:2]
ref=cv2.resize(lin(cv2.imread('ref/ref.png'))[...,::-1],(w,h),interpolation=cv2.INTER_AREA);I=np.load('rendus/i.npy')[...,0];I=cv2.resize(I,(w,h),interpolation=cv2.INTER_NEAREST)
gen={q['i']:q['genre'] for q in S.values()};M_={g:np.isin(I,[i for i,k in gen.items() if k==g]) for g in('mur','plafond','moquette')}
near=cv2.dilate((I>90.5).astype(np.uint8),np.ones((9,9)))>0
from scipy.optimize import minimize
D=[]
for g,m in M_.items():
    m=m&~near;D.append((g,np.stack([x[...,1][m] for x in X],1),np.log(ref[...,1][m]+.004),1/np.sqrt(m.sum())))
def f(p):
    w_=np.exp(p);t=0
    for g,A,b,c in D:
        e=np.log(A@w_+.004)-b;m_=np.median(e) if g!='mur' else 0;t+=np.mean(np.sqrt((e-m_)**2+.01))+.25*abs(m_)
    return t+.01*np.sum(np.maximum(0,np.abs(p)-2)**2)
r=minimize(f,np.zeros(len(G)),bounds=[(-4,2.2)]*len(G),method='Powell',options=dict(maxiter=60));wt=np.exp(r.x);k=r.fun
print(dict(zip(G,wt.round(3))),k)
T=sum(c*x for c,x in zip(wt,X))
for n,q in S.items():
    m=(I==q['i'])&~near
    if m.sum()>15:print(n,(np.median(ref[m],0)/np.median(T[m],0)).round(2),end=' ')
json.dump({**dict(zip(G,map(float,wt)))},open('reglages.json','w'))
cv2.imwrite('/tmp/t.png',np.hstack([srgb(T),srgb(ref)])[...,::-1].astype(np.uint8))
