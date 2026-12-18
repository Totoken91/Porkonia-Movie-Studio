"""Instrumental adaptations for the 9.6 s Canal Pork 2004 ident.
Grieg, Peer Gynt Suite I, op.46, 1, opening, Peters 7188 (1888).
Opening theme and its short echo, carried over from V8 A.
No samples or third party music services.
"""
import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt,fftconvolve
R=48000
T=np.arange(460800)/R
F=2*np.pi
def ease(x):
 x=np.clip(x,0,1)
 return x*x*(3-2*x)
def band(x,lo,hi):return sosfilt(butter(2,[lo,hi],fs=R,btype='band',output='sos'),x,axis=0)
rate,fx=read('mechanics10.wav')
assert rate==R
fx=fx.astype(float)/32768
def render(title):
 rng=np.random.default_rng(1976)
 dry=np.zeros_like(fx);bed=dry.copy()
 def play(n,s,d,v,pan,inst):
  i=round(s*R);t=T[:min(len(T)-i,round((d+1.6)*R))]
  f=440*2**((n-69+rng.normal(0,.012))/12)
  decay=np.exp(-np.maximum(t-d,0)/(.33 if inst=='air' else .17))
  phase=F*f*t
  if inst=='air':
   for j in range(6):
    p=(-1)**j*(.24+j*.096)
    a=phase*(1+.0017*(j-2.5))+.17*np.sin(F*(.35+.06*j)*t+j)+j
    y=(np.sin(a)+.21*np.sin(2*a)+.125*np.sin(3*a)+.035*np.sin(4*a))*ease(t/.54)*decay*.28
    bed[i:i+len(t)]+=v*y[:,None]*np.sqrt([.5-.44*p,.5+.44*p])
   return
  if inst=='felt':
   a=phase+.026*np.sin(F*4.4*t)
   y=0
   for k,g in enumerate([1,.47,.20,.085,.065,.044,.02,.018],1):
    y+=g*np.cos(a*k*np.sqrt(1+.00017*k*k)+.33*k)*np.exp(-t*(.64+.57*k))
   y=y*.74+np.sin(phase*1.0019+.52)*np.exp(-t*1.08)*.33
   y*=ease(t/.008)
  elif inst=='glass':
   y=np.sin(phase)*np.exp(-t*2.85)+.32*np.sin(2.003*phase)*np.exp(-t*4.4)+.17*np.sin(3.993*phase)*np.exp(-t*8)+.06*np.sin(6.43*phase)*np.exp(-t*14)
   y*=ease(t/.005)
  else:
   a=phase+.026*np.sin(4.12*F*t)+.18*(1-np.exp(-t*65))
   mod=(.21+.50*np.exp(-7*t)+.61*np.exp(-32*t))*np.sin(2.002*a+.35)
   y=np.sin(a+mod)*np.exp(-1.22*t)+.18*np.sin(a*2.001)*np.exp(-2.44*t)+.075*np.sin(a*5.03)*np.exp(-t*24)
   # High partials at the strike, fading before the sustained tone
   y+=.076*np.sin(3.008*a+.18)*np.exp(-t*5.2)+.052*np.sin(4.98*a+.24)*np.exp(-t*12.7)
   y+=.038*np.sin(6.91*a)*np.exp(-t*21)
   y*=ease(t/.0075)*(.96+.04*np.cos(4.12*F*t))
  y+=.035*band(rng.standard_normal(len(t)),400,5300)*np.exp(-t*95)*ease(t/.001)
  dry[i:i+len(t)]+=v*(decay*y)[:,None]*np.sqrt([.5-.47*pan,.5+.47*pan])
 if title=='Grieg':
  # First statement shortened to the first ten notes, then an echo of the descent.
  for n,s,d,v in zip([71,68,66,64,66,68,71,68,66,64],[1.94,2.284,2.61,2.953,3.257,3.56,3.908,4.271,4.643,5.095],[.42,.37,.36,.48,.38,.43,.48,.42,.49,1.96],[.785,.645,.59,.78,.655,.705,.97,.78,.67,.975]):
   play(n,s,d,v,-.07,'tine')
   play(n+12,s+.013,d,.164*v,.24,'glass')
   play(n,s+.010,d,.395*v,.08,'felt')
  for j,n in enumerate([40,47,56,59,64]):
   play(n,1.66+j*.034,3.63,.18 if j else .29,.1,'air')
   play(n,3.89+j*.037,1.54,.34 if j else .52,-.4+j*.17,'felt')
  for j,n in enumerate([40,47,52,56,59,64]):
   play(n,5.13+j*.033,2.91,.215 if j else .36,0,'air')
   play(n,5.15+j*.061,1.84,.51 if j==0 else .30,-.45+j*.17,'tine')
  for j,(n,s) in enumerate(zip([83,80,78,76],[6.218,6.574,6.921,7.355])):
   play(n,s,1.3,[.38,.29,.26,.45][j],.24-.1*j,'glass')
   play(n-12,s+.018,1.24,[.46,.38,.32,.56][j],-.15,'tine')
  for j,n in enumerate([40,47,56,59]):
   play(n,7.345+.023*j,1.05,.41 if j==0 else .25,.18,'felt')
 # Stereo room with discrete early reflections and an increasingly dark tail
 music=dry+bed*.69
 for c in range(2):
  t=T[:R*3]
  ir=band(rng.standard_normal(len(t)),170,7100)*np.exp(-t*3.1)+band(rng.standard_normal(len(t)),220,2600)*np.exp(-t*2.43)
  ir*=ease((t-.023)/.049)
  ir*=.272/np.linalg.norm(ir)
  for n,v in zip([.023,.037,.063,.091],[.14,-.098,.084,.063]):ir[int(R*(n+.004*c))]+=v
  music[:,c]+=fftconvolve(.64*dry[:,c]+.36*dry[:,1-c]+bed[:,c]*.52,ir)[:len(T)]
 # Gentle presence boost and tighter lower mids for small speakers
 music=band(music,44,15400)
 from scipy.signal import sosfiltfilt as filt
 def split(a,l,h):return filt(butter(2,[l,h],fs=R,btype='band',output='sos'),a,axis=0)
 music+=.21*split(music,1150,4800)-.083*split(music,280,600)
 music*=(1-ease((T-8.47)/.80))[:,None]
 music*=.093/np.sqrt((music[int(2*R):int(8.35*R)]**2).mean())
 # Lift the last answering phrase slightly, leaving space for the shutter
 music*=(1+.141*ease((T-5.8)/.55)*(1-ease((T-8.21)/.65)))[:,None]
 layer=fx-.17*split(fx,1400,5400)-.08*split(fx,70,260)
 layer*=(.73-.43*ease((T-1.6)/.84)+.44*ease((T-8.42)/.73))[:,None]
 for tm,w,g in [(1.96,.14,.15),(3.35,.27,-.11),(4.20,.32,.11),(5.23,.093,.13),(6.22,.079,.26),(7.5,.45,.10)]:
  layer*=1+g*np.exp(-((T-tm)/w)**2)[:,None]
 # Shared transparent gain curve preserves the sum of the stems
 a=music+layer
 gain=np.minimum(1.48,.834/(np.abs(a).max(axis=1)+.0001))
 from scipy.ndimage import minimum_filter1d, gaussian_filter1d
 gain=gaussian_filter1d(minimum_filter1d(gain,2400),240)
 for name,a in [('Grieg',music),('FX',layer),('Mix',music+layer)]:
  write('Canal-Pork-V10-'+name+'.wav',R,np.int16(np.rint(np.clip(a*gain[:,None],-.95,.95)*32767)))
render('Grieg')
