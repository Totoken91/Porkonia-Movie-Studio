"""Petites textures 128 x 128 de Porkraft, aux couleurs de la capture officielle (outils/reference/jeu.webp).
Chaque matière est dessinée par le code, puis ses pixels prennent les couleurs relevées dans la capture, du plus sombre au plus clair.
Usage : python3 textures.py   (écrit ../page/img/)"""
import os, numpy as np
from PIL import Image, ImageDraw
ICI=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ICI,'..','page','img')
REF=np.asarray(Image.open(os.path.join(ICI,'reference','jeu.webp')).convert('RGB')).astype(np.float32)
N=128; rng=np.random.default_rng(1999)
LUM=np.array([.3,.59,.11])
def pal(*boites, bas=.02, haut=.98, ciel=False):
    p=np.concatenate([REF[b[1]:b[3],b[0]:b[2]].reshape(-1,3) for b in boites]); p=p[p[:,2]<p[:,0]*1.25+14] if ciel else p; p=p[np.argsort(p@LUM)]
    return p[int(len(p)*bas):int(len(p)*haut)]
def bruit(f,ax=1,n=N):
    """bruit lisse qui se répète, f cases par tuile (ax étire en x)"""
    fx=max(1,int(f/ax)); g=rng.random((f,fx)); y=np.arange(n)*f/n; x=np.arange(n)*fx/n
    yi=y.astype(int); xi=x.astype(int); fy=(y-yi)[:,None]; fx_=(x-xi)[None]; s=lambda t:t*t*(3-2*t); fy=s(fy); fx_=s(fx_)
    a=g[yi%f][:,xi%fx]; b=g[yi%f][:,(xi+1)%fx]; c=g[(yi+1)%f][:,xi%fx]; d=g[(yi+1)%f][:,(xi+1)%fx]
    return (a*(1-fx_)+b*fx_)*(1-fy)+(c*(1-fx_)+d*fx_)*fy
def gros(f,fx=None):
    fx=fx or f; return np.kron(rng.random((f,fx)),np.ones((N//f,N//fx)))
def rang(v):
    r=np.empty(v.size); r[np.argsort(v.ravel(),kind='stable')]=np.arange(v.size)/v.size; return r.reshape(v.shape)
def colore(v,p,etale=True):
    v=rang(v) if etale else np.clip(v,0,.999); return p[(v*(len(p)-1)).astype(int)]
def mono(c,force=22,f=64):
    b=(gros(f)*.6+gros(32)*.4-.5)*2; return np.clip(np.array(c,float)[None,None]+b[...,None]*force,0,255)
T={}
# --- sols
pt=pal((240,620,600,800)); ph=pal((690,425,880,470),(940,500,1190,560))
T['herbe']=colore(gros(64)*.55+gros(128,64)*.35+bruit(5)*.35+bruit(16)*.3,ph)
T['terre']=colore(gros(64,32)*.55+gros(64)*.3+bruit(4)*.3+bruit(12)*.4,pt)
def moellons(rangs,lmin,lmax,jo,irr=1.6):
    """pierres en rangs irréguliers : renvoie (numéro, distance au joint)"""
    ys=np.cumsum(rng.uniform(.7,1.35,rangs)); ys=np.r_[0,ys/ys[-1]*N]; idm=np.zeros((N,N),int); d=np.zeros((N,N)); n=0
    wob=(bruit(12)-.5)*irr*2; wob2=(bruit(14)-.5)*irr*2
    Y,X=np.mgrid[0:N,0:N].astype(float); Yw=(Y+wob)%N; 
    for r in range(rangs):
        w=[]; 
        while sum(w)<N: w.append(rng.uniform(lmin,lmax))
        xs=np.r_[0,np.cumsum(w)/sum(w)*N]; off=rng.uniform(0,N); Xw=(X+wob2+off)%N
        for k in range(len(w)):
            m=(Yw>=ys[r])&(Yw<ys[r+1])&(Xw>=xs[k])&(Xw<xs[k+1]); n+=1
            idm[m]=n; d[m]=np.minimum(np.minimum(Yw-ys[r],ys[r+1]-Yw),np.minimum(Xw-xs[k],xs[k+1]-Xw))[m]
    return idm,d
pm=pal((225,350,300,410),(336,300,384,430),(700,260,722,400),(800,300,838,410),ciel=True,bas=.07)*1.1
i,d=moellons(9,11,27,1); tone=rng.random(i.max()+1)
v=tone[i]*.62+gros(64)*.3+bruit(8)*.18; v=rang(v)*.72+.26; v-=np.where(d<1.1,.3,np.where(d<2,.07,0)); 
v+=np.where((d>1.1)&(d<2.4)&(np.roll(d,1,0)<1.1),.1,0); T['pierre']=colore(v,pm,False)
pp=pal((420,395,560,420),(560,385,640,405)); i,d=moellons(10,10,18,1); tone=rng.random(i.max()+1)
v=rang(tone[i]*.5+gros(64)*.35)*.7+.28-np.where(d<1.2,.34,0); T['pave']=colore(v,pal((225,350,300,410),(700,260,722,400),ciel=True,bas=.06)*np.array([.9,.9,.96]),False)
# --- toit : tuiles canal, 8 rangs
pr=pal((300,60,480,120),(200,110,330,170),ciel=True,bas=.04); Y,X=np.mgrid[0:N,0:N]
r=Y//16; xo=(X+(r%2)*6)%N; k=xo//12 if False else (xo//(N//10+0)).clip(0,9); u=(xo%(N/10))/(N/10)
tone=rng.random((8,11)); v=np.sin(u*np.pi)**.7*.45+tone[r,k]*.33+gros(64)*.2+bruit(6)*.1
fy=(Y%16)/16; v+=fy*.16; v=np.where(Y%16>=14,v*.35,v); v=np.where(u<.1,v*.5,v); T['toit']=colore(v,pr,False)
# --- bois
pb=pal((395,300,412,440),(330,160,600,172),(620,230,645,400)); v=bruit(40,8)*.5+bruit(16,8)*.35+gros(64,16)*.35
T['poutre']=colore(v.T,pb)           # fil vertical
pl=pal((20,540,140,700),(60,640,240,740),bas=.3); v=(bruit(36,9)*.5+gros(64,16)*.35).T; v=rang(v)*.8+.18
for x in range(0,N,32): v[:,x:x+1]-=.5; v[:,x+1:x+2]+=.08
v+=np.kron(rng.random((1,4))*.18-.09,np.ones((N,32))); T['planche']=colore(v,pl,False)
# --- cuivre : reflet en bandes autour du tuyau (v = tour du tuyau)
pc=pal((705,720,800,800),(428,470,500,560),(430,310,495,360)); a=np.arange(N)/N
g=.38+.42*np.exp(-((a-.28)/.09)**2)+.16*np.exp(-((a-.62)/.12)**2)-.25*np.exp(-((a-.95)/.12)**2)
v=g[:,None]+(gros(64)-.5)*.14+(bruit(7)-.5)*.22; T['cuivre']=colore(v,pc,False)
T['torchis']=colore(gros(64)*.4+bruit(6)*.5+bruit(20)*.3,pal((430,90,470,150),(540,90,565,150),haut=.97,bas=.45)*1.06)
pv=pal((244,240,268,350)); v=(bruit(40,8)*.4+gros(64,16)*.3).T*.6+.3
for x in range(0,N,32): v[:,x:x+2]-=.35
for y in(14,15,16,17,18,19,20,21,22,104,105,106,107,108,109,110,111,112): v[y]+=.14
v[23:25]-=.3; v[113:115]-=.3; T['volet']=colore(v,pv,False)
def fenetre(allume):
    im=np.zeros((N,N,3)); base=np.array([250,190,80] if allume else [38,42,58]); 
    im[:]=base; Y,X=np.mgrid[0:N,0:N]; im*= (1-.35*(Y/N)[...,None]) if allume else (1+.9*np.clip((X-Y+60)/180,0,1)[...,None]); im+=(gros(32)-.5)[...,None]*16
    bois=colore((bruit(40,8)).T,pb); c=np.zeros((N,N),bool)
    for a in(0,42,84,118): c|=(Y>=a)&(Y<a+9)
    for a in(0,59,118): c|=(X>=a)&(X<a+10)
    im[c]=bois[c]*1.1; return im
T['fenetre']=fenetre(False); T['fenetre_nuit']=fenetre(True)
T['metal']=mono((118,116,136),20); T['neutre']=mono((205,205,205),26,32)
p=T['planche']*np.array([.62,.5,.42]); 
for y in(20,96): p[y:y+10]*=.72; p[y+10:y+12]*=.5
p[60:70,98:106]=[190,160,70]; T['porte']=p
v=rang(bruit(22,6)*.5+bruit(6)*.4+gros(64,32)*.3); T['eau']=colore(v,np.linspace([44,78,118],[120,160,190],256),False)
v=rang(bruit(10)*.6+gros(32)*.4); T['biere']=colore(v,np.linspace([176,98,16],[238,176,52],256),False)
v=rang(bruit(14)*.7+gros(64)*.3); T['mousse']=colore(v,np.linspace([214,200,170],[255,250,236],256),False)
v=bruit(36,6)*.5+gros(64,16)*.5; T['paille']=colore(v,np.linspace([128,96,36],[226,190,96],256))
v=rang(bruit(9)*.6+gros(32)*.4); T['braise']=colore(v**2,np.linspace([40,12,6],[255,170,50],256),False)
im=Image.fromarray(T['planche'].astype('uint8')); dr=ImageDraw.Draw(im)
for b in((0,0,127,15),(0,112,127,127),(0,0,15,127),(112,0,127,127)): dr.rectangle(b,fill=(150,112,70),outline=(74,50,30))
dr.line((16,112,112,16),fill=(140,104,64),width=14); dr.line((9,112,105,16),fill=(74,50,30),width=2); dr.line((23,112,119,16),fill=(74,50,30),width=2)
T['caisse']=np.asarray(im).astype(float)*(.86+.28*gros(64)[...,None])
e=Image.open(os.path.join(ICI,'reference','jeu.webp')).convert('RGB').crop((350,231,389,281)).resize((N,N),0); T['enseigne']=np.asarray(e).astype(float)
v=rang(gros(64)*.5+bruit(9)*.5); T['rocher']=colore(v,pal((225,350,300,410),bas=.05)*np.array([.8,.84,.92]),False)
# --- motifs découpés (transparents)
A={}
pf=pal((960,225,1080,300),bas=.03); pl2=pal((150,230,182,340),(660,270,685,350),bas=.1)
def touffes(n,rmin,rmax,masque,p,ecl=1.):
    im=np.zeros((N,N,4)); Y,X=np.mgrid[0:N,0:N]; pts=[]
    while len(pts)<n:
        x,y=rng.uniform(4,124,2)
        if masque(x,y): pts.append((x,y))
    pts.sort(key=lambda q:-q[1]+rng.uniform(-22,22))
    for x,y in pts[::-1] if False else pts:
        r=rng.uniform(rmin,rmax); m=((X-x)**2+((Y-y)*1.15)**2)<(r*(.75+.5*gros(64)))**2; h=np.clip((y+r-Y)/(2*r),0,1)
        v=np.clip(.12+.55*h+.3*gros(64)+.12*(64-y)/64,0,.99); im[m,:3]=colore(v,p,False)[m]*ecl; im[m,3]=255
    return im
A['feuillage']=touffes(95,7,13,lambda x,y:((x-64)/54)**2+((y-64)/52)**2<.86,pf)
A['buisson']=touffes(70,7,12,lambda x,y:((x-64)/54)**2+((y-92)/40)**2<.9 and y<118,pl2)
A['sapin']=touffes(120,5,9,lambda x,y:abs(x-64)<8+(y%30)*.5+y*.33 and y>8,pl2*np.array([.62,.8,.8]))
im=np.zeros((N,N,4))
for _ in range(95):
    x=rng.uniform(2,126); h=rng.uniform(70,112); pen=rng.uniform(-9,9); c=np.array([196,156,64])*rng.uniform(.7,1.15)
    for y in range(int(h)):
        xx=int(x+pen*(y/h)**2); yy=127-y
        if 0<=xx<N: im[yy,xx:xx+2]=[*c,255]
        if y>h-20 and 1<=xx<N-3: im[yy,xx-1:xx+3]=[*(c*1.16 if y%4<2 else c*.86),255]
A['ble']=np.clip(im,0,255)
im=np.zeros((N,N,4))
for _ in range(60):
    x=rng.uniform(6,120); h=rng.uniform(24,76); pen=rng.uniform(-16,16); c=ph[int(rng.uniform(.3,.98)*len(ph))]
    for y in range(int(h)):
        xx=int(x+pen*(y/h)**2)
        if 0<=xx<N: im[127-y,xx:xx+(3 if y<h*.6 else 2)]=[*c,255]
A['herbes']=im
A['lierre']=touffes(150,4,8,lambda x,y:y>20+30*np.sin(x*.09)**2 or x<26,pl2)
NOMS=list(T)+list(A)
pl=np.zeros((N*len(NOMS),N,4),np.uint8)
for k,n in enumerate(NOMS):
    if n in T: pl[k*N:(k+1)*N,:,:3]=np.clip(T[n],0,255); pl[k*N:(k+1)*N,:,3]=255
    else:
        a=np.clip(A[n],0,255); m=a[...,3]>0; a[~m,:3]=a[m,:3].mean(0); pl[k*N:(k+1)*N]=a
Image.fromarray(pl).save(os.path.join(OUT,'textures.png'),optimize=True)
open(os.path.join(ICI,'..','page','js','textures.js'),'w').write('// écrit par outils/textures.py\nexport const TEX='+str({n:k for k,n in enumerate(NOMS)}).replace("'",'"')+';\n')
# --- panorama de collines : champs, haies, clocher
W,H=2048,192; im=np.zeros((H,W,4),np.uint8); x=np.arange(W); per=lambda f,p:np.sin(x/W*2*np.pi*f+p)
champs=pal((890,175,1060,215),(1000,235,1060,290),bas=.1); haies=pal((1100,180,1180,230),(870,175,950,240),bas=.02,haut=.45)
def colline(base,amp,graine,clair,nb):
    r=np.random.default_rng(graine); top=base-amp*(.5*per(3,r.uniform(0,6))+.3*per(7,r.uniform(0,6))+.2*per(13,r.uniform(0,6)))
    px=r.uniform(0,W,nb); py=r.uniform(0,1,nb); Y=np.arange(H)[:,None]; prof=np.clip((Y-top[None])/(H-top[None]+1),0,1); 
    d1=np.full((H,W),1e9); d2=d1.copy(); idc=np.zeros((H,W),int)
    for k in range(nb):
        dx=np.abs(x-px[k]); dx=np.minimum(dx,W-dx)[None]*(1+prof*.0)+(prof-py[k])*26*((k%2)*2-1); dd=(dx/62)**2+((prof-py[k])*5)**2
        m=dd<d1; d2=np.where(m,d1,np.minimum(d2,dd)); idc=np.where(m,k,idc); d1=np.where(m,dd,d1)
    bord=(np.sqrt(d2)-np.sqrt(d1))<.085; ton=r.random(nb); blet=r.random(nb)<.14
    b=np.kron(r.random((H//2,W//2)),np.ones((2,2))); v=np.clip(.25+ton[idc]*.45+b*.25,0,.99); c=champs[(v*(len(champs)-1)).astype(int)].copy()
    c=np.where(blet[idc][...,None],c*np.array([1.35,1.12,.8]),c)
    h=haies[(np.clip(b*.9,0,.99)*(len(haies)-1)).astype(int)]; c=np.where(bord[...,None],h,c)*(clair)+np.array([150,170,215])*(1-clair)
    m=Y>=top[None]; im[m]=np.dstack([np.clip(c,0,255),np.full((H,W),255)])[m].astype(np.uint8)
    # lisière d'arbres sur la crête
    for xx in range(0,W,2):
        if np.sin(xx*.021+graine)+np.sin(xx*.0087)>.1:
            hh=int(r.uniform(3,9)); t=int(top[xx]); cc=haies[int(r.uniform(0,.9)*len(haies))]*clair+np.array([150,170,215])*(1-clair); im[max(0,t-hh):t+2,xx:xx+2]=[*cc,255]
    return top
colline(74,26,3,.72,90); t=colline(112,30,8,.95,110)
for cx in(1420,300):   # un clocher et son village
    y=int(t[cx]); dr=Image.fromarray(im); g=ImageDraw.Draw(dr)
    for dx,w,h in((-26,18,9),(14,22,10),(40,16,8)): g.rectangle((cx+dx,y-h+3,cx+dx+w,y+5),fill=(196,176,150,255)); g.polygon([(cx+dx-2,y-h+3),(cx+dx+5,y-h-5),(cx+dx+w-4,y-h-5),(cx+dx+w+2,y-h+3)],fill=(170,84,54,255))
    g.rectangle((cx-5,y-26,cx+5,y+4),fill=(190,178,160,255)); g.polygon([(cx-7,y-26),(cx,y-50),(cx+7,y-26)],fill=(70,72,92,255)); g.rectangle((cx-1,y-20,cx+1,y-14),fill=(60,50,50,255)); im=np.array(dr)
Image.fromarray(im).save(os.path.join(OUT,'collines.png'),optimize=True)
# --- découpes de la capture : nuages, logo et icônes d'origine
ref=Image.open(os.path.join(ICI,'reference','jeu.webp')).convert('RGB')
def sansbleu(b):
    a=np.asarray(ref.crop(b)).astype(float); bleu=np.clip((a[...,2]-a[...,0]-38)/90,0,1); al=1-bleu; c=np.clip((a-np.array([72,82,246])*bleu[...,None])/np.maximum(al,.15)[...,None],0,255)
    return Image.fromarray(np.dstack([c,np.where(al>.25,al*255,0)]).astype(np.uint8))
n=Image.new('RGBA',(256,128)); n.paste(sansbleu((625,44,800,112)).resize((88,34),0),(0,0)); n.paste(sansbleu((925,6,1165,78)).resize((120,36),0),(100,0)); n.save(os.path.join(OUT,'nuages.png'))
def icone(nom,b,fond=None):
    c=np.asarray(ref.crop(b)).astype(int); g=np.array([88,86,96]); m=(np.abs(c-g).sum(2)<46)&(c.max(2)-c.min(2)<26)
    # seul le gris relié au bord est du fond
    vu=np.zeros(m.shape,bool); pile=[(y,x) for y in range(m.shape[0]) for x in range(m.shape[1]) if (y in(0,m.shape[0]-1) or x in(0,m.shape[1]-1)) and m[y,x]]
    while pile:
        y,x=pile.pop()
        if vu[y,x]: continue
        vu[y,x]=1
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            yy,xx=y+dy,x+dx
            if 0<=yy<m.shape[0] and 0<=xx<m.shape[1] and m[yy,xx] and not vu[yy,xx]: pile.append((yy,xx))
    Image.fromarray(np.dstack([c,np.where(vu,0,255)]).astype(np.uint8)).save(os.path.join(OUT,nom+'.png'))
icone('coude',(1003,834,1049,876)); icone('bois',(436,832,480,876)); icone('tuiles',(1063,834,1121,874)); icone('jambon',(1138,829,1180,880)); icone('marteau',(935,830,982,880))
ref.crop((11,824,87,886)).save(os.path.join(OUT,'vignette.png')); ref.crop((270,878,900,879)).resize((8,1))
ref.crop((560,828,596,884)).crop((0,0,16,56)).save('/tmp/fondgris.png')
lg=np.asarray(ref.crop((4,0,196,34))).astype(float); d=np.abs(lg-np.array([76,86,250])).sum(2); al=np.where((lg[...,2]-lg[...,0]>70)&(lg[...,2]>150),0,255); Image.fromarray(np.dstack([lg,al]).astype(np.uint8)).save(os.path.join(OUT,'logo.png'))
if __name__=='__main__':
    C=8; pv=Image.new('RGB',(C*200,((len(NOMS)+C-1)//C)*200),(90,90,200))
    for k,n in enumerate(NOMS):
        t=Image.fromarray(pl[k*N:(k+1)*N]).resize((192,192),0); pv.paste(t,((k%C)*200,(k//C)*200),t)
    pv.save('/tmp/planche.png'); print(NOMS)
