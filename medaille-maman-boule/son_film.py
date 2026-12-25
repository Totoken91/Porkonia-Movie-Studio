import sys; sys.path.insert(0,'/home/user/w3000/habillage-canal-pork-3000')
from son_3000 import *
D=38.0; m=Mix(D+.2); v=lire('voix.mp3'); v=v/np.abs(v).max()*.86
vx=Mix(D+.2)
SEG=((0.0,6.3,.85),(6.92,14.05,7.55),(14.66,17.1,15.05),(17.62,19.45,18.45),(19.66,20.5,22.18),(20.95,23.8,24.25),(24.3,26.1,27.75),(26.28,28.02,29.75))
for a,b,t in SEG: vx.put(v[int(a*SR):int(b*SR)],t,0,fi=.02,fo=.06)
mu=lire('musique.mp3'); n=len(m.x); M=np.zeros((n,2))
def pose(a,t0,t1,g0,g1,fi,fo):
    q=mu[int(a*SR):int(a*SR)+int((t1-t0)*SR)].copy(); k=len(q); e=np.linspace(db(g0),db(g1),k); e[:int(fi*SR)]*=np.linspace(0,1,int(fi*SR)); e[-int(fo*SR):]*=np.linspace(1,0,int(fo*SR)); i=int(t0*SR); M[i:i+k]+=q*e[:,None]
pose(0.0,0,21.05,-1,-1,.05,.03)                       # la musique s'arrete net avant « aucun »
pose(1.0,24.0,27.45,-9,-5,.6,.05)                     # l'enquete : le debut, tres bas
pose(27.0,27.3,D+.2,-1,-1,.01,.05)
q=np.zeros((int(2.6*SR),2)); q[:int(.5*SR)]=mu[int(20.55*SR):int(21.05*SR)]; w=rev(q,2.4,1.0,4500)[int(.5*SR):]; i=int(21.05*SR); M[i:i+len(w)]+=w*db(-11)    # la salle resonne
env=np.abs(vx.x).max(1); from scipy.ndimage import maximum_filter1d,uniform_filter1d
e=uniform_filter1d(maximum_filter1d(env[::480],25),22); e=np.interp(np.arange(n),np.arange(len(e))*480,e); duck=1-np.clip(e*2.4,0,.60)
M*=duck[:,None]
C,Bm,Wh=S['clang'],S['boom'],S['whoosh']; st=lambda y:np.repeat(y[:,None],2,1)
m.put(Bm,4.0-.04,-7)
for t,g,p in ((8.0,2,-.3),(9.05,3,.2),(10.25,-1,.4),(11.35,4,-.2),(13.45,8,0)):
    m.put(Wh,t-.45,-8,p); m.put(C,t-.22,g,p); m.put(sub(120,38,.9),t,-8)
for i in range(12): m.put(rev(st(bell(1046.5*2**([0,2,4,7,9,12][i%6]/12),.7,1,1.0)),1.2,.4,9000),10.0+i*.045,-25,(-1)**i*.5)
m.put(sub(90,32,2.4),13.45,-4); m.put(rev(st(bell(523.25,2.0)),2,.4),13.5,-16)
m.put(Bm,14.56,-9); m.put(Wh,18.4,-9)
m.put(C,22.16-.22,9); m.put(sub(110,30,2.2),22.16,-2); m.put(rev(np.concatenate([C[int(.2*SR):],np.zeros((SR,2))]),2.6,.9,5000),22.2,-3)
m.put(Bm,27.26,1); m.put(sub(95,30,2.4),27.3,-4)
m.put(riser(1.0,400,9000),26.35,-20,fo=.02)
y=M*db(-7.5)+m.x*db(-6)+vx.x*1.0
y=y[:int(D*SR)]; save('film.wav',limit(y)); print(20*np.log10(np.sqrt((vx.x[vx.x!=0]**2).mean())),20*np.log10(np.sqrt((M[int(28*SR):int(33*SR)]**2).mean())))
