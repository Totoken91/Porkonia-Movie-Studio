"""Bande-son de Canal Pork 3000. python3 son_3000.py -> intro_3000.wav et outro_3000.wav
intro() ; outro(prog) : prog = fin de la bande-son de la video (stereo 48 kHz), sinon la musique de l'intro."""
import os,subprocess,numpy as np,wave
ICI=os.path.dirname(os.path.abspath(__file__))
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; db=lambda x:10**(x/20)
def lire(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','s16le','-ar','48000','-ac','2','-'],stdout=subprocess.PIPE,check=True).stdout,np.int16).reshape(-1,2)/32768.
def rd(n): return lire(ICI+'/sons/'+n+'.mp3')
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
def rev(x,sec,mix,damp=5000,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); ir=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*6.9/sec)[:,None]; ir=lp(ir,damp); ir/=np.sqrt((ir**2).sum(0)); return x*(1-mix)+np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1)*mix
class Mix:
    def __init__(s,d): s.x=np.zeros((int(d*SR),2))
    def put(s,y,t,g=0,pan=0,fi=.003,fo=.02):
        y=np.array(y,float); y=np.stack([y,y],1) if y.ndim==1 else y.copy(); n=len(y); a=max(1,int(fi*SR)); b=max(1,int(fo*SR)); y[:a]*=np.linspace(0,1,a)[:,None]; y[-b:]*=np.linspace(1,0,b)[:,None]
        y*=db(g)*np.array([min(1,1-pan),min(1,1+pan)]); i=int(t*SR)
        if i<0: y=y[-i:]; i=0
        y=y[:max(0,len(s.x)-i)]; s.x[i:i+len(y)]+=y
T=lambda d:np.arange(int(d*SR))/SR
def bell(f,d,a=1,ix=1.6): t=T(d); return np.sin(2*np.pi*f*t+ix*np.exp(-t*2.5)*np.sin(2*np.pi*f*3.5*t))*np.minimum(t/.004,1)*np.exp(-t*2.2)*a
def sub(f0,f1,d,k=6): t=T(d); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*18))/SR)*np.exp(-t*k/d)*np.minimum(t/.003,1)
def riser(d,a=300,b=9000,seed=3):
    r=np.random.default_rng(seed); n=int(d*SR); x=r.normal(0,1,(n,2)); o=np.zeros_like(x); k=24
    for i in range(k):
        f=a*(b/a)**(i/k); i0,i1=n*i//k,n*(i+1)//k; p=max(0,i0-4800); o[i0:i1]=bp(x[p:i1],f*.6,min(f*1.7,20000))[i0-p:]
    return o*np.linspace(0,1,n)[:,None]**2.2
def limit(x,c=.93):
    x=np.tanh(x*1.0/1.25)*1.25; p=np.abs(x).max(1); w=int(.004*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d; g=np.minimum(1,c/np.maximum(maximum_filter1d(p,w*2+1),1e-9)); g=uniform_filter1d(g,w*2+1); return np.clip(x*g[:,None],-c,c)
def save(n,x): 
    w=wave.open(n,'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
mus=rd('music'); S={n:rd(n) for n in ('wheel','tunnel','horn','clang','fan','pop','coffee','whoosh','boom')}
def intro():
    D=12.4; m=Mix(D); W=S['wheel']; r=np.random.default_rng(9)
    m.put(W[int((2.147-1.36)*SR):],0,2.5); clk=W[int(1.9*SR):int(2.5*SR)]
    for t,g in ((1.00,-9),(1.12,-7.5),(1.24,-6)): m.put(clk[int(.22*SR):],t-.02,g)
    m.put(sub(70,34,1.0),1.36,-7)
    t=T(2.0); m.put(lp((np.sin(2*np.pi*41*t)+.5*np.sin(2*np.pi*61.7*t)*np.sin(2*np.pi*.4*t)),300)*np.linspace(.2,1,len(t)),0,-21,fi=.4,fo=.1)
    m.put(rev(np.concatenate([riser(.52,500,9000),np.zeros((4800,2))]),.5,.3),1.38,-15)
    M=mus.copy(); m.put(M[int(7.0*SR):],1.9,-1.5,fi=.012)
    m.put(S['boom'],1.88,-7); m.put(S['tunnel'][int(.4*SR):],2.2,9)
    for tt,p in ((2.9,-.5),(3.45,.5)): m.put(S['whoosh'],tt,-4,p)
    for i in range(14):                                   # anneaux qui defilent
        u=.18+.80*(i/13)**.62; m.put(S['whoosh'][int(.25*SR):int(.62*SR)],1.9+2.6*u-.12,-17+6*u,(-1)**i*.6,fi=.03,fo=.1)
    m.put(riser(1.6,250,11000,5),2.9,-15,fo=.01)
    m.put(S['boom'],4.46,1.5); m.put(sub(95,30,2.4),4.5,-3)
    m.put(S['horn'],5.55,-9.5,fi=.05); 
    for tt,p in ((7.5,-.55),(8.1,.55)):
        m.put(S['whoosh'],tt-.42,-1,p*1.2); m.put(S['clang'],tt-.22,9,p); m.put(sub(120,38,.9),tt,-5); m.put(rev(np.repeat(bell(130.8,1.6,1,3.0)[:,None],2,1),1.8,.4),tt,-15,p)
    for i,f in enumerate([523.25,587.33,659.26,783.99,880,1046.5,1174.66,1318.5,1567.98]):
        tt=8.42+.11*i; p=-.8+1.6*i/8; m.put(rev(np.repeat(bell(f,.9,1,1.2)[:,None],2,1),1.2,.35,8000),tt,-18,p); m.put(sub(210,70,.16),tt,-15,p*.5)
    m.put(S['boom'],9.27,1); m.put(sub(90,32.7,2.5),9.3,-4)
    for i,f in enumerate([783.99,987.77,1174.66]): m.put(rev(np.repeat(bell(f,2.2)[:,None],2,1),2.2,.4,7000),9.48+.16*i,-14.5)
    for i,f in enumerate([1567.98,2093.0]): m.put(rev(np.repeat(bell(f,1.3)[:,None],2,1),1.2,.3,9000),10.70+.09*i,-13,.25)
    x=m.x; n=int(.45*SR); x[-n:]*=(0.5+.5*np.cos(np.linspace(0,np.pi,n)))[:,None]
    return limit(x*db(1.0))
# --- outro
POP,DARK,END,Z0,Z1=6.2,9.0,11.8,1.0,4.4          # NO SIGNAL, ampoule grillee, fin, debut et fin du recul
def room(x):                                    # petit haut-parleur du retroprojecteur dans une salle vide
    y=x.mean(1); y=bp(y,420,3400,2); y=np.tanh(y*3.2)/2.2; y=np.stack([y,y],1); return rev(y,.55,.34,4200,4)
def outro(prog=None):
    """prog : fin de la bande-son de la video (stereo 48 kHz), avec au moins 7.4 s ; par defaut la musique de l'intro"""
    m=Mix(END); P=mus[int(9.6*SR):] if prog is None else prog; P=np.concatenate([P,np.zeros((SR*3,2))]); n=int(END*SR); t=np.arange(n)/SR
    # vitesse de lecture : normale, qui flanche avant la surchauffe, puis disque qui s'arrete
    u=np.clip((t-POP)/2.7,0,1); v=np.where(t<POP,1,(1-u)**1.5); v=v*(1-.035*np.clip((t-5.1)/1.0,0,1)*np.sin(2*np.pi*5.5*t)*(t<POP)); pos=np.clip(np.cumsum(v)/SR*SR,0,len(P)-2)
    X=np.stack([np.interp(pos,np.arange(len(P)),P[:,c]) for c in (0,1)],1); R=room(X); k=np.clip((t-Z0)/(Z1-Z0-.7),0,1); k=k*k*(3-2*k); k=k[:,None]
    sl=(1-.5*u)[:,None]; m.x+=X*np.cos(k*np.pi/2)*db(-1)*(1-k**3)+R*np.sin(k*np.pi/2)*db(-3.0)*sl*(t<POP+2.7)[:,None]
    F=S['fan'][int(1.2*SR):int(7.0*SR)]; F=np.concatenate([F,F[::-1],F]); sp=1+.10*np.clip((t-3)/2,0,1)+.55*np.clip((t-4.9)/1.6,0,1)**1.5+.25*np.clip((t-7)/2,0,1); sp=sp*(1+.02*np.sin(2*np.pi*9*t)*np.clip((t-4.9),0,1)); q=np.clip(np.cumsum(sp),0,len(F)-2)
    f=np.stack([np.interp(q,np.arange(len(F)),F[:,c]) for c in (0,1)],1); ra=1+.7*np.clip(t-5,0,1)*(np.sin(2*np.pi*(13+3*np.sin(t*3))*t)>0.2); g=np.clip((t-Z0-.2)/2.6,0,1)**1.4*db(12+7*np.clip((t-4.8)/2,0,1)); f=f*(g*ra)[:,None]*(t<DARK)[:,None]; m.x+=f
    # la bobine qui grince et l'image qui lache
    b=np.tanh(np.sin(2*np.pi*100*t)*4+np.sin(2*np.pi*50*t)*2)*np.random.default_rng(2).random(n).round(0); z=((t>5.55)&(t<5.62))|((t>5.86)&(t<5.98))|((t>6.12)&(t<POP+.05)); m.x+=bp(b*z,200,5000)[:,None]*.13
    m.put(S['pop'][int(.38*SR):int(.62*SR)],POP-.02,-8); m.put(sub(160,50,.35),POP,-13)
    t2=T(DARK-POP); m.put(lp(np.sign(np.sin(2*np.pi*100*t2)),900)*.5,POP,-37)
    m.put(S['pop'][int(.36*SR):],DARK-.03,3); dn=S['fan'][int(1.5*SR):int(6*SR)]; e=T(1.9); vv=1.9*(1-e/1.9)**1.3; q=np.cumsum(vv); m.put(np.stack([np.interp(q,np.arange(len(dn)),dn[:,c]) for c in (0,1)],1)*((1-e/1.9)**.8)[:,None],DARK,17)
    C=S['coffee']; C=C/np.abs(C[:int(3.3*SR)]).max(); m.put(C[int(.25*SR):int(3.2*SR)],DARK+.95,-13,-.5,fo=.05)
    m.put(clickp(),DARK+.80,-14,-.5)
    r=np.random.default_rng(5).normal(0,1,(n,2)); m.x+=lp(r,500)*db(-50)*np.clip((t-2)/2,0,1)[:,None]
    x=m.x; k=int(.35*SR); x[-k:]*=np.linspace(1,0,k)[:,None]**2; return limit(x)
def clickp(): t=T(.09); r=np.random.default_rng(1); return bp(r.normal(0,1,len(t)),900,6000)*(np.exp(-t*260)+.6*np.exp(-np.maximum(t-.035,0)*300)*(t>.035))
if __name__=='__main__':
    a=intro(); b=outro(); save('intro_3000.wav',a); save('outro_3000.wav',b)
    for n,x in (('intro',a),('outro',b)): print(n,len(x)/SR,round(float(np.abs(x).max()),2),[int(20*np.log10(np.sqrt(np.mean(x[i:i+24000]**2))+1e-6)) for i in range(0,len(x)-23999,24000)])
