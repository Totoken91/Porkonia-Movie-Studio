# ecart voix / bruitages, par fenetres de 100 ms ou la voix parle, avec ponderation K
import numpy as np,wave,sys
from scipy.signal import butter,sosfilt
from temps import P
SR=48000
def rd(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(float).mean(1)/32768
k=lambda x:sosfilt(butter(2,90,'highpass',fs=SR,output='sos'),x)+.6*sosfilt(butter(1,1800,'highpass',fs=SR,output='sos'),x)
v,b=k(rd('st_voix.wav')),k(rd('st_bruit.wav')); n=SR//10; N=min(len(v),len(b))//n; L=lambda x:10*np.log10((x[:N*n].reshape(N,n)**2).mean(1)+1e-9)
V,B=L(v),L(b); sm=np.convolve(10**(V/10),np.ones(5)/5,'same'); V5=10*np.log10(sm)
for q,(a,c) in P.items():
    i=slice(int(a*10),int(c*10)); d=np.where(V5[i]>-28,V5[i]-B[i],99); j=int(np.argmin(d)); print(f'{q:12s} voix {V5[i].mean():6.1f}  bruit max {B[i].max():6.1f}  ecart mini {d.min():6.1f} dB a {a+j/10:.1f}s')
