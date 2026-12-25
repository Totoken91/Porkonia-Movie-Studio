"""mix.py : bande-son finale -> mix.wav"""
import numpy as np,wave,subprocess,os
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
from temps import *
SR=48000; END=FIN+1.3; N=int(END*SR); rng=np.random.default_rng(4); db=lambda x:10**(x/20)
TF=P['frappe'][0]; TS0,TS1=TF+1.55,TF+3.35; TCUT=TS1+.95; TB=P['juges'][0]-.28; TU=P['jamais'][0]-.25; TD=P['final'][0]-.62; TX=P['final'][1]+.42
def rd(f):
    with wave.open(f) as w: x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels()).astype(np.float64)/32768
    return x if x.shape[1]==2 else np.repeat(x,2,1)
def fl(x,f,k='lowpass',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def fade(x,a=0.,b=0.):
    x=x.copy(); n=int(a*SR); m=int(b*SR)
    if n: x[:n]*=(np.linspace(0,1,n)**1.3)[:,None]
    if m: x[-m:]*=(np.linspace(1,0,m)**1.3)[:,None]
    return x
def put(bus,x,t,g=0.,pan=0.):
    i=int(round(t*SR)); x=x*db(g)*np.array([min(1,1-pan),min(1,1+pan)])
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: bus[i:i+n]+=x[:n]
def box(x,n):
    n=max(1,min(int(n),len(x))); c=np.concatenate([[0.],np.cumsum(x)]); i=np.arange(len(x)); a=np.clip(i-n//2,0,len(x)); b=np.clip(i-n//2+n,0,len(x)); return (c[b]-c[a])/n
def lev(x,win=.4):
    m=(x**2).mean(1); e=box(m,win*SR); return 10*np.log10(np.percentile(e,95)+1e-12)
def sfx(n,L=-20.,a=0,b=None):
    f=f'son/{n}.wav'
    if not os.path.exists(f): print('manque',n); return np.zeros((10,2))
    x=rd(f); x=x[int(a*SR):int(b*SR) if b else None]; return x*db(L-lev(x))
def onset(x,th=.12):
    m=np.abs(x).max(1); return int(np.argmax(m>th*m.max()))/SR
def ir(T,lp,pre=.0,seed=1):
    r=np.random.default_rng(seed); n=int(T*SR); t=np.arange(n)/SR; x=r.normal(0,1,(n,2))*np.exp(-6.9*t/T)[:,None]; x=fl(x,lp); d=fl(x,lp*.45); w=np.clip(t/T*1.6,0,1)[:,None]; x=x*(1-w)+d*w; x=np.vstack([np.zeros((int(pre*SR),2)),x]); return x/np.sqrt((x**2).sum(0))
def rev(x,I): return np.stack([fftconvolve(x[:,c],I[:,c])[:len(x)] for c in(0,1)],1)
# ---- voix
V=np.zeros((N,2)); src='voix.wav'
for k,a,b in RAW:
    a0,b0=max(0,a-.07),b+.14; r=subprocess.run(f'ffmpeg -v error -ss {a0} -t {b0-a0} -i {src} -af atempo={SP} -ar {SR} -ac 1 -f f32le -',shell=True,stdout=subprocess.PIPE,check=True).stdout
    x=np.frombuffer(r,np.float32).astype(np.float64); x=np.stack([x,x],1); put(V,fade(x,.012,.05),P[k][0]-(a-a0)/SP)
V=fl(V,72,'highpass'); V=V+.22*fl(V,3000,'highpass')+.16*fl(fl(V,240),90,'highpass')
e=np.sqrt(np.maximum(box((V**2).mean(1),960),0))+1e-6; ld=20*np.log10(e); ref=np.percentile(ld[ld>-50],80); g=np.where(ld>ref-9,-(ld-(ref-9))*.42,0); g=box(g,2400); V*=db(g)[:,None]; V*=db(-17.0-lev(V,3))
act=box((e>db(ref-26)).astype(float),.10*SR)>1e-9; act=act.astype(float)                     # voix presente
# enveloppe : descend vite, remonte lentement
def glide(x,a,r):
    y=np.zeros(len(x)//48+1); s=0.; xs=x[::48]
    for i,v in enumerate(xs): s+=(v-s)*(1-np.exp(-.001/(a if v>s else r))); y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(xs))*48,y[:len(xs)])
D=glide(act,.07,.42)
# ---- musique
M=np.zeros((N,2)); A=rd('mus.wav'); a,b=94.04,106.75                    # coupe de 36 temps, pour que l'accord final tombe apres le panier
w=int(.35*SR); ia,ib=int(a*SR),int(b*SR); r=A[ia-w:ia+w].mean(1); best=max(range(-1400,1401),key=lambda s:float((r*A[ib+s-w:ib+s+w].mean(1)).sum())); ib+=best; c=int(.030*SR); f=np.linspace(0,1,2*c)[:,None]
A=np.vstack([A[:ia-c],A[ia-c:ia+c]*np.cos(f*np.pi/2)+A[ib-c:ib+c]*np.sin(f*np.pi/2),A[ib+c:]]); print('raccord',best,'accord final',112.93-(ib-ia)/SR)
t=np.arange(len(A))/SR; auto=np.interp(t,[0,.8,13.6,14.0,21.2,22,30,36,68,95,100,101.6,105.4],[-30,3.5,3.5,-1.0,-1.0,-2.2,-1.6,-.6,-.4,.6,1.2,0,-60]); A=A*db(auto)[:,None]; put(M,A,0)
M*=db(-19.5-lev(M[int(30*SR):int(90*SR)],3)); 
exec(open('mixk.py').read())
eq=M-.45*(fl(fl(M,900,'highpass',1),3800,'lowpass',1)); M=M*(1-D)[:,None]+eq*D[:,None]*db(-7.0)                         # creuse la place de la voix
# ---- bruitages (S : secs et proches ; H : dans la grande salle)
S=np.zeros((N,2)); H=np.zeros((N,2))
put(S,fade(sfx('fil',-31),.3,1.0),.45); put(S,fade(sfx('fil',-31,0,2.2),.05,.3),TS0-.05)
put(S,fade(sfx('bataille',-24),.5,.5)[:int((P['morts'][0]-12.9)*SR)],12.9); put(S,fade(sfx('corbeaux',-27),.25,1.2),P['morts'][0]-.1)
put(S,fade(sfx('banquet',-28),.9,2.6),P['salle'][0]-.4); put(S,fade(sfx('macon',-32),.2,.8),P['piliers'][0]-.6,0,-.2); put(S,fade(sfx('corbeaux',-31),.3,1.2),P['hamelot'][0]+.2,0,.3)
put(S,fade(sfx('dragon',-24),.1,.8),P['dragon'][0]+.9); put(S,fade(sfx('wc',-24),.02,.3),P['stanley2'][0]+.55,0,.15); put(S,fade(sfx('chute',-26),.03,.6),P['john2'][0]+.35,0,.35)
put(S,fade(sfx('reacteurs',-27),.1,1.2),P['bernis'][0]+.9); put(S,fade(sfx('sousmarin',-23),.1,.7),P['fatbass2'][0]+.2); x=None   # Jox retombe sur ses pieds : choc sourd (ajoute apres boum)
x=sfx('toc',-26); o=onset(x)
for k,tt in enumerate((TF+.62,TF+.95,TF+1.28)): put(S,fade(x[max(0,int((o-.01)*SR)):],.004,.3),tt-.01,[0,-.8,1.2][k])
x=sfx('clac',-15); put(S,fade(x[max(0,int((onset(x)-.01)*SR)):],.004,.3),TS1-.01)
x=sfx('projo',-27); o=onset(x); T3=P['juges'][0]+.05
for tt,p,gg in((T3+.05,.45,0),(T3+.62,-.45,0),(P['conseil'][0]+.02,0,2.5)): put(H,fade(x[max(0,int((o-.01)*SR)):],.004,.8),tt-.01,gg,p)
x=sfx('projo',-31); put(H,fade(x[max(0,int((o-.01)*SR)):],.004,.8),TCUT+1.55,0,0)
x=sfx('fil',-30,.5,3.6)[::-1]; put(H,fade(x,.4,.6),TU+.1)
x=sfx('marteau',-15); put(H,fade(x[max(0,int((onset(x)-.01)*SR)):],.004,1.0),TX-.01)
# souffle grave de la salle, et un coup sourd a chaque projecteur et au noir
tt=np.arange(N)/SR; room=fl(rng.normal(0,1,(N,2)),160,'lowpass',2)+.12*fl(rng.normal(0,1,(N,2)),900); room*=db(-43-lev(room,1)); room*=np.interp(tt,[0,TS1+.1,TCUT+1.2,TX,END-.2],[0,0,1,1,0])[:,None]
def boum(f0,f1,d,L): u=np.arange(int(d*SR))/SR; x=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-u*18))/SR)*np.exp(-u*5/d)*np.clip(u/.004,0,1); return np.stack([x,x],1)*db(L)
for q,L in((T3+.05,-30),(T3+.62,-30),(P['conseil'][0]+.02,-27),(TX,-14)): put(H,boum(95,38,2.2 if q==TX else 1.4,L),q)
q=P['jox'][0]+.75+2.35; put(S,boum(120,42,.6,-18),q); u_=np.arange(int(.5*SR))/SR; z_=fl(rng.normal(0,1,(len(u_),2)),1400)*np.exp(-u_*16)[:,None]; put(S,z_*db(-25-lev(z_,.1)),q)
# ---- espaces
small=ir(.55,5200,.004,2); hall=ir(3.4,3600,.028,3); inh=np.interp(tt,[TS1,TCUT+.5],[0,1])[:,None]
wet=.055*rev(V*(1-inh),small)+.20*rev(V*inh,hall); B_=S+.05*rev(S,small)+H+.22*rev(H,hall)
# plafond : tant que la voix parle, un bruitage reste 9 a 10 dB sous elle (anticipe de 60 ms)
from scipy.ndimage import maximum_filter1d,minimum_filter1d,uniform_filter1d
kw=lambda x:sosfilt(butter(2,90,'highpass',fs=SR,output='sos'),x)+.6*sosfilt(butter(1,1800,'highpass',fs=SR,output='sos'),x)
h_=480; n_=N//h_; rm=lambda x:np.sqrt((kw(x.mean(1))[:n_*h_].reshape(n_,h_)**2).mean(1))+1e-7
vl=20*np.log10(uniform_filter1d(rm(V),40)+1e-7); par=maximum_filter1d((vl>-34).astype(float),25); bl=10*np.log10(maximum_filter1d(uniform_filter1d(rm(B_)**2,10),7)+1e-12); ve=10*np.log10(uniform_filter1d(rm(V)**2,50)+1e-12); vr=np.maximum(ve,-24)
gd=np.where(par>0,np.minimum(0,vr-9.5-bl),0); gd=uniform_filter1d(minimum_filter1d(gd,13),7); B_=B_*db(np.interp(np.arange(N),np.arange(n_)*h_+h_/2,gd))[:,None]; print('attenuation maxi des bruitages',round(gd.min(),1),'dB')
mix=V+wet+M+B_+room
fin=np.interp(tt,[0,.05,TX+1.6,END-.05],[0,1,1,0]); mix*=fin[:,None]; mix=fl(mix,28,'highpass')
# ---- limiteur (anticipe de 4 ms, retour 90 ms)
def limit(x,c):
    up=np.abs(resample_poly(x,2,1,axis=0)).max(1); up=up[:len(x)*2].reshape(-1,2).max(1); need=np.minimum(1,c/np.maximum(up,1e-9)); n=int(.004*SR)
    from scipy.ndimage import minimum_filter1d
    need=minimum_filter1d(need,2*n+1); rel=1-np.exp(-1/(.09*SR/48)); q=need[:len(need)//48*48].reshape(-1,48).min(1); y=np.empty(len(q)); s=1.
    for i,v in enumerate(q): s=v if v<s else s+(v-s)*rel; y[i]=s
    gg=np.interp(np.arange(len(x)),np.arange(len(q))*48+24,y); gg=np.minimum(gg,need); gg=np.convolve(gg,np.hanning(n)/np.hanning(n).sum(),'same'); return x*gg[:,None]
mix=limit(mix*db(1.5),db(-1.3))
def w16(f,x):
    with wave.open(f,'w') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
w16('mix.wav',mix); w16('st_voix.wav',V+wet); w16('st_mus.wav',M); w16('st_bruit.wav',B_+room)
def lv(x,a,b): return round(10*np.log10((x[int(a*SR):int(b*SR)]**2).mean()+1e-12),1)
for a_ in range(0,int(END),5): print(a_,'voix',lv(V,a_,a_+5),'mus',lv(M,a_,a_+5),'bruit',lv(S+H+room,a_,a_+5),'mix',lv(mix,a_,a_+5))
