import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
R=48000
rng=np.random.default_rng(1284)
def time(d):return np.arange(round(R*d))/R
def smooth(u):
 u=np.clip(u,0,1)
 return u*u*(3-2*u)
def band(a,l,h):
 return sosfilt(butter(2,[l,h],fs=R,btype='band',output='sos'),a)
def fuzz(t,l,h):
 a=band(rng.standard_normal(len(t)),l,h)
 return a/(a.std()+1.e-7)
buf=np.zeros((round(9.6*R),2))
def put(s,a,pan=0):
 i=round(s*R)
 for ch in range(2):
  p=pan*(ch*2-1)
  p=np.broadcast_to(p,a.shape)
  j=i+round((1-p.mean())*12)
  n=min(len(a),len(buf)-j)
  buf[j:j+n,ch]+=a[:n]*np.sqrt(.5+.47*p[:n])
def mech(s,g,scale=1,pan=-.12):
 t=time(.119)
 # short impulse response of the camera housing
 x=np.zeros_like(t)
 for fc,tau,k in [(371,.017,.31),(605,.009,.15),(1243,.005,.23),(2369,.013,.105),(3591,.004,.12),(5270,.002,.07)]:
  x+=np.sin(2*np.pi*t*fc*scale*rng.uniform(.96,1.04))*np.exp(-t/tau)*k
 x+=fuzz(t,520,7600)*np.exp(-t/.003)*.44
 x+=fuzz(t,90,580)*np.exp(-t/.018)*.16
 put(s,x*smooth(t/.00065)*g,pan)
def servo(s,d,g,up):
 t=time(d)
 v=smooth(t/.085)*smooth((d-t)/.048)
 speed=(.44+.56*v)*(1+up*.18*(t/d-.5)+.022*fuzz(t,9,38))
 pos=np.cumsum(speed*83)/R
 w=np.mod(pos,1)
 grit=fuzz(t,780,5200)*(.11+np.exp(-w*13)*.38)
 whirr=band(np.sin(2*np.pi*pos*8.15)*.096+np.sin(2*np.pi*pos*16.3)*.035+np.sin(2*np.pi*pos*2)*.14,110,4000)
 put(s,g*(grit+whirr+.08*fuzz(t,125,470))*v*(1+.14*np.sin(pos*.96)),.05)
def air(s,d,g,l,h,pan,peak):
 t=time(d);u=t/d
 env=smooth(u/peak)*smooth((1-u)/(1-peak))
 x=fuzz(t,l,h)*(.83+.11*fuzz(t,1.2,9))
 put(s,g*x*env,pan*(2*env*.0+2*smooth(u)-1))
# Close microphone noise floor and camera handling
for pan in [-.84,.85]:
 air(0,9.6,.005,88,5400,pan,.35)
 air(.02,.53,.038,70,330,pan,.4)
mech(.196,.52,.79);mech(.218,.23,1.14)
servo(.241,.56,.47,1)
for s,g in [(.537,.44),(.94,.38),(1.302,.48),(1.678,.35)]:
 mech(s,g,1.08);mech(s+.012,g*.45,.91);mech(s+.036,g*.23,1.21)
servo(.926,.215,.21,-1)
servo(1.295,.285,.23,1)
mech(1.556,.23,.75)
# Opening into moving air
for p in [-.95,.89]:
 air(1.42,3.8,.058,65,307,p,.33)
 air(1.59,2.1,.053,220,1830,p,.38)
 air(2.04,7.46,.019,210,3100,p,.32)
 air(2.26,6.8,.021,57,458,p,.48)
air(2.43,1.83,.032,700,7800,-.8,.53)
air(3.65,1.7,.067,80,540,.7,.42)
# Turbulence from the spinning emblem, then a soft metal catch
for s,d,g,pan in [(4.02,.47,.057,-.72),(4.44,.43,.05,.6),(4.88,.59,.041,-.38),(5.15,.88,.056,.94)]:
 air(s,d,g,330,2800,pan,.48)
def settle(s,g,pan):
 t=time(.42)
 x=fuzz(t,80,280)*np.exp(-t/.068)+.38*fuzz(t,820,3300)*np.exp(-t/.017)
 put(s,g*smooth(t/.007)*x,pan)
 mech(s+.005,g*1.25,1.35,pan)
settle(5.23,.161,-.29)
settle(5.80,.116,.52)
air(5.75,.71,.043,490,4500,-.7,.46)
settle(6.245,.124,.57)
mech(6.266,.213,1.98,.56)
mech(6.321,.083,1.56,.52)
air(6.74,1.53,.022,2700,10300,.88,.52)
air(6.71,1.66,.038,430,2100,.84,.49)
# Silent AF events retain the random seed for the leaf shutter and spring
servo(8.707,.228,0,-1)
mech(8.952,0,1.02)
mech(9.181,.54,.91);mech(9.205,.70,1.1);mech(9.221,.33,.79)
settle(9.226,.124,.12)
mech(9.301,.5,.75);mech(9.313,.31,1.31)
air(9.16,.386,.034,2400,8200,.48,.28)
# Pressure wave at the exit, a very short pause then the chrome flies up.
tt=time(9.6)
buf*=1-.47*np.exp(-((tt[:,None]-3.46)/.34)**2)
air(1.73,1.31,.063,48,167,-.38,.29)
air(1.79,1.50,.033,480,3300,.76,.35)
air(3.74,.90,.049,52,244,-.18,.39)
air(3.90,.52,.039,230,1210,-.7,.33)
# Light gear contact under the rotating piece and the crown
for s,g,p in [(4.25,.04,-.2),(4.77,.061,-.19),(5.48,.06,-.53),(5.62,.043,.34),(6.22,.065,.63)]:
 mech(s,g,1.34,p)
# Reflect the clicks off the body. Roll off the upper end of the wind.
buf[886:]+=band(buf[:-886].T,320,4500).T[:,::-1]*.061
for j in range(2):
 t=time(.36)
 ir=fuzz(t,320,5300)*np.exp(-t/.052)*smooth((t-.01)/.011)
 ir*=.136/np.linalg.norm(ir)
 buf[:,j]+=fftconvolve(buf[:,j],ir)[:len(buf)]
buf=band(buf.T,46,14900).T
buf=np.tanh(buf*1.64)
buf*=.84/np.max(abs(buf))
buf*=smooth((9.6-time(9.6))/.081)[:,None]
write('mechanics10.wav',R,np.int16(buf*32767))
