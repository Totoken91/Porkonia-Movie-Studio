"""Bande-son du trailer : voix, musique remontee sur les coupes, bruitages. python3 bande.py -> bande.wav (68,08 s)"""
import os,sys,numpy as np
H_=os.environ.get('HAB','/home/user/work/trailer/hab/habillage-canal-pork-3000'); sys.path.insert(0,H_)
from son_3000 import *
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
D=68.08; F0=dict(boule=0,salle=88,sel=177,oeil=290,route=352,tunnel=427,sommet=502,tempete=577,ecran=652,dessus=787,jambons=847,repas=922,ble=1012,eclate=1087,coupe=1207,gobelin=1282,orbite=1342,pack=1447)
Z={k:v/25 for k,v in F0.items()}; fx=lambda n:lire('v/fx/%s.mp3'%n)
def ext(x,a,b): return x[int(a*SR):int(b*SR)]
# voix : (debut, fin) dans la prise, puis temps dans le film
VOIX=[(0.06, 2.1, 1.0), (2.98, 4.9, 4.35), (5.79, 8.2, 8.15), (8.74, 9.9, 14.5), (10.23, 11.4, 17.5), (11.72, 13.2, 20.5), (13.48, 15.6, 23.5), (16.15, 23.5, 26.3), (24.28, 26.2, 34.6), (26.76, 29.0, 37.4), (29.64, 31.5, 41.1), (32.18, 36.7, 43.65), (36.98, 38.85, 48.95), (39.58, 42.6, 54.2), (43.15, 45.7, 58.05), (46.03, 46.85, 60.95)]
va=lire('v/a.mp3'); V=Mix(D)
for a,b,t in VOIX: V.put(ext(va,a,b),t-.06,0,0,.015,.05)
V.x=hp(V.x,75)
# musique : (debut film, debut musique, duree)
mu=lire('v/m.mp3'); M=Mix(D+1); X=.03
for t,m,d,g in [(0,0,11.6,0),(14.08,17.1,7.2,0),(21.28,21.9,4.8,0),(26.08,26.7,7.8,0),(33.88,36.5,9.6,0),(43.48,46.1,7.75,0),(53.68,55.6,4.2,-1),(57.88,65.2,4.8,0),(62.68,67.6,5.4,0)]:
    M.put(ext(mu,m,m+d+X),t,g,0,X,X)
M.x=M.x[:len(V.x)]
o=lp(ext(mu,9.6,12.2),260); M.put(o,11.6,-9,0,.05,.4)                       # l'oeil : la musique derriere une cloison
i=int(51.0*SR); M.x[i:int(51.28*SR)]*=np.linspace(1,0,int(51.28*SR)-i)[:,None]
e=np.abs(V.x).max(1); e=maximum_filter1d(e[::48],250); e=gaussian_filter1d((e>.03).astype(float),70); duck=np.interp(np.arange(len(M.x)),np.arange(len(e))*48,e); M.x*=db(-7.5*duck)[:,None]
# bruitages
B=Mix(D); vent=lambda d,f0,f1,s:rev(bp(np.random.default_rng(s).normal(0,1,(int(d*SR),2)),f0,f1)*(1+.5*np.sin(2*np.pi*.31*T(d)+s))[:,None],.8,.3)
norm=lambda x,p:x*(db(p)/np.abs(x).max())
for k,g in (('salle',-13),('route',-12),('sommet',-12),('dessus',-14),('repas',-15),('ble',-14),('coupe',-13)): B.put(norm(S['whoosh'],0),Z[k]-.30,g-3,.25*(-1)**len(k))
B.put(sub(90,38,1.6),.02,-9); B.put(bell(1318,2.2),.9,-24,.2); B.put(bell(1976,2.0),1.9,-28,-.2)
cl=rev(np.pad(norm(lp(S['clang'],3800),0),((0,SR),(0,0))),1.6,.55)[:int(1.1*SR)]
for i in range(-3,9):                                                       # les plafonniers s'allument un par un
    t=Z['salle']+.18+(8-i)*.24
    if t<Z['sel']-.1: B.put(cl,t,-15+min(0,-i*1.0)*0-(i+3)*1.1,.12*(-1)**i); B.put(sub(70,46,.35),t,-22)
B.put(riser(1.0),Z['sel']-1.0,-17); B.put(norm(S['boom'],0),Z['sel']-.02,-8); B.put(sub(110,34,1.8),Z['sel'],-9)
o1,o2=norm(fx('oeil1'),0),norm(fx('oeil2'),0); B.put(ext(o1,.55,1.5),Z['oeil']+.68,-8,0,.02,.1); B.put(ext(o2,.18,.75),Z['oeil']+1.70,-8,0,.02,.1)
r=norm(fx('route'),0); B.put(ext(r,5.0,8.25),Z['route']-.1,-7,0,.1,.2); B.put(rev(lp(ext(r,5.2,8.5),900),1.6,.6),Z['tunnel'],-7,0,.05,.3); B.put(norm(S['tunnel'],0)[:int(3.0*SR)],Z['tunnel'],-14,0,.05,.3)
B.put(norm(vent(3.1,250,1400,3),0),Z['sommet']-.05,-15,0,.25,.2); B.put(bell(1568,2.4),Z['sommet']+.1,-25,.3)
q=norm(fx('tempete'),0); B.put(ext(q,6.35,9.4),Z['tempete']-.05,-7,0,.08,.15); B.put(ext(q,11.3,12.2),Z['tempete']+2.2,-9,.2,.05,.25)
for k in range(5): B.put(clickp(),Z['ecran']+.10+k*.13,-15)
B.put(bell(1046.5,1.4),Z['ecran']+1.12,-19); B.put(bell(1568,1.8),Z['ecran']+1.22,-20)
for k in range(9): B.put(clickp()*.7,Z['ecran']+1.8+k*.4,-27,.3*(-1)**k)
B.put(bell(784,2.4),Z['jambons']+.05,-23,-.2); B.put(norm(vent(3.0,120,500,8),0),Z['jambons'],-22,0,.2,.3)
for t,f in ((.5,2637),(1.3,3136),(2.4,2349)): B.put(bell(f,.6,1,.8),Z['repas']+t,-27,.3)
B.put(norm(vent(3.1,300,2600,5),0),Z['ble']-.05,-19,0,.3,.3)
b2=norm(fx('eclate2'),0); b1=norm(fx('eclate1'),0)
E0=Z['eclate']; B.put(b2[:int(2.6*SR)],E0+.42,-6,0,.003,.6); B.put(sub(100,36,1.0),E0+.45,-11); B.put(ext(b1,.4,1.6)[::-1],E0+3.25,-9,0,.4,.02); B.put(b1[:int(.5*SR)],E0+4.43,-8,0,.003,.25); B.put(norm(S['clang'],0)[:int(.5*SR)],E0+4.45,-15,0,.002,.3); B.put(bell(3520,.9,1,.5),E0+4.62,-21,.45)
B.put(norm(fx('rouages')[SR:int(4.1*SR)],0),Z['coupe'],-9,0,.05,.12)
for n_,t in (('pelle1',.336),('pelle2',1.278),('pelle1',2.22)):              # la pelle tombe a ces instants dans l'animation
    p=norm(fx(n_),0); k=int(np.argmax(np.abs(p[:2*SR]).max(1))); B.put(p[max(0,k-int(.12*SR)):k+int(.62*SR)],Z['gobelin']+t-min(.12,k/SR),-4,0,.02,.15)
B.put(norm(vent(2.4,60,420,9),0),Z['gobelin'],-20,0,.03,.03)
n=np.random.default_rng(12).normal(0,1,(int(4.3*SR),2)); B.put(norm(lp(n,110),0),Z['orbite'],-24,0,.6,.1); B.put(riser(1.2),Z['pack']-1.2,-17)
B.put(norm(S['boom'],0),Z['pack']-.02,-9); B.put(sub(110,36,1.6),Z['pack'],-11); po=norm(S['pop'],0)
for t,pa in ((.0,-.5),(.12,.5)): B.put(po,Z['pack']+t,-13,pa)
g=np.random.default_rng(2)
for k in range(26): B.put(bell(g.uniform(3200,6200),.35,1,.4),Z['pack']+.3+k*.13+g.uniform(0,.08),-37,g.uniform(-.6,.6))
B.put(norm(cl,0),60.95,-13); B.put(sub(80,42,.5),60.95,-13)                   # le tampon HOMOLOGUE
nv=lambda x:20*np.log10(np.sqrt(np.mean(x**2)))
act=np.abs(V.x).max(1)>.03; V.x*=db(-17-nv(V.x[act])); M.x*=db(-20-nv(M.x[np.abs(M.x).max(1)>.01])); G=float(os.environ.get('GB','-1')); x=limit(V.x+M.x+B.x*db(G)*.8)
if __name__=='__main__':
    save('bande.wav',x)
    for k,s in (('voix',V.x),('musique',M.x),('bruits',B.x*db(G)*.8),('tout',x)): print(k.ljust(8),' '.join('%3d'%-max(-99,nv(s[i:i+SR]+1e-9)) for i in range(0,len(s)-SR+1,SR)))
