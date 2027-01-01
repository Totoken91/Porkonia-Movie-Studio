"""Cartes de relief (16 bits) des murs : groins gaufrés + grain du papier."""
import json
from surfaces import *
from groins import groin
g=json.load(open('tex/groins.json'));rng=np.random.default_rng(3)
g['D']=[p for p in g['D'] if p[0]>.1]+[((14+.5*i)/300,2.62-y/300) for i,y in enumerate((158,217,276,335,394,454,516,573,631))]+[(.045+.001*i,z) for i,z in enumerate((2.30,2.5,.32,.12))]
g['F']=[p for p in g['F'] if p[0]<1.18]+[((x-480)/300,2.62-y/300) for x,y in((848,200),(848,253),(847,312),(847,368),(844,425),(843,480),(841,537),(850,142),(839,597),(838,655))]
L1_=[(185,327),(185,441),(187,555),(188,677),(190,790),(192,897),(198,1007),(197,1102),(265,313),(263,390),(262,498),(262,612),(264,733),(266,846),(266,950),(267,1055),(270,1160),(335,333),(335,443),(340,553),(337,673),(340,793),(337,899),(338,1005),(342,1108),(122,615),(123,731),(126,846),(130,948),(131,1057),(133,1155),(62,788),(62,1006),(68,1105),(405,498),(405,615),(408,738),(410,848)]
g['L1']=[p for p in g['L1'] if p[0]<.82]+[(x/500+.8,2.45-y/500) for x,y in L1_]
fb=[surG(x,y,FOND['d']) for x,y in((895,440),(955,459),(934,480),(955,497),(934,520),(897,517),(955,538),(895,480),(972,440),(972,520),(914,499),(880,538))];fb=[(float((p-O3)@E3)-FOND['s'],float(p[2])) for p in fb]
g['fondB']=[p for p in g['fondB'] if p[0]>.75]+fb;g['fondG']=[]
for n,q in S.items():
    if q['genre']!='mur': continue
    ppm=max(260,min(900,q['ppm']));w,h=int(q['L']*ppm),int(q['h']*ppm);z=np.zeros((h+400,w+400),np.float32);t=groin(ppm,w=.060,h=.044).astype(np.float32);k=t.shape[0]
    for s,y in g[n]:
        i,j=int((q['h']-y)*ppm)-k//2+200,int(s*ppm)-k//2+200
        if 0<=i<z.shape[0]-k and 0<=j<z.shape[1]-k: z[i:i+k,j:j+k]=np.maximum(z[i:i+k,j:j+k],t)
    z=z[200:-200,200:-200]
    b=sum(a*cv2.resize(rng.normal(0,1,(max(2,int(q['h']*f)),max(2,int(q['L']*f*.6)))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC) for a,f in((.045,420),(.05,170),(.05,60)))
    cv2.imwrite(f'tex/h_{n}.png',(np.clip(z*.55+.2+b*.5,0,1)*65535).astype(np.uint16))
json.dump(g,open('tex/groins2.json','w'))
