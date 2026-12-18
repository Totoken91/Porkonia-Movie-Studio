import os,sys,cv2,numpy as np,optique as Y, y2k_aero as A
from math import *
cv2.setNumThreads(1)
W,H=1440,1080
E=Y._ease
def save(i,img):
 cv2.imwrite('raw10/%03d.png'%i,img[:,:,::-1],[16,1])
import ctypes as C
maps=np.memmap('mist7.bin','uint8','r')
lib=C.CDLL('./cloud7.so')
lib.draw.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_float]
lib.draw.restype=None
yy,xx=np.mgrid[0:H:4,0:W:4].astype('f')
def source(t):
 u=E((t-2.27)/1.62)
 w=1-exp(-max(t-2,0)*.35)
 return 210-124*u-19*w,217-119*u
def sky(t):
 u=E((t-2.27)/1.62)
 w=1-exp(-max(t-2,0)*.35)
 im=A.ciel(1.05+.06*w,0,66-28*w)
 im=cv2.GaussianBlur(im,(1,41),0,8)
 lut=np.linspace(0,1,256)
 im=cv2.LUT(im,np.uint8(255*np.stack((lut**1.8,lut**1.14,lut**.93),axis=-1)).reshape(256,1,3))
 lib.draw(maps.ctypes.data,im.ctypes.data,W,H,t)
 sunx,suny=source(t)
 r2=(xx-sunx)**2+(yy-suny)**2
 # The sun and scattered light share one source. No directional streaks.
 phase=E((t-1.6)/.98)*(1-E((t-2.7)/.96))
 g=.072*(1-u)+.038*phase
 g+=phase*.163*np.exp(-r2/(508**2))
 g+=.082*E((t-3.6)/1.72)*np.exp(-(((xx-720)/620)**2+((yy-526)/340)**2))
 halo=u*(1+.29*exp(-((t-3.46)/.48)**2))
 g+=halo*(.285*np.exp(-r2/344**2)+.32*np.exp(-r2/128**2)+.54*np.exp(-r2/55**2))
 illum=cv2.resize(np.float32(g[...,None]*np.float32([255,232,193])),(W,H),interpolation=cv2.INTER_CUBIC)
 # Roll off highlights gradually. Lift the core through the clearing mist.
 skyRGB=im.astype('f')
 a=skyRGB+illum*(1-.82*(skyRGB/255)**5)
 a=np.minimum(a,220)+35*np.tanh(np.maximum(0,a-220)/35)
 core=cv2.resize(np.exp(-r2/48**2),(W,H))*E((t-2.74)/.74)
 im=np.uint8(np.clip(a+(255-a)*core[...,None]+.5,0,255))
 return im
def camera(t,cam):
 im=sky(t)
 if t>=2.23:return im
 z=1.003+.032*E(t/1.82)+3.6*max(0,(t-1.6)/.63)**3
 a=.008+.135*E((t-.53)/.17)+.18*E((t-.935)/.2)+.184*E((t-1.29)/.22)+.765*E((t-1.66)/.49)
 # Refraction and focus in the front element
 f=1-E((t-1.42)/.71)
 if f>.001:
  scale=(1+(.63*cam.rad**2-.18)*f)
  im=cv2.remap(im,720+cam.dx*scale,540+cam.dy*scale,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  im=cv2.GaussianBlur(im,(0,0),max(.15,3.8*f))
 scene=im.astype('f')*(.41+.59*E((t-.42)/1.44))/255
 out=cam.draw(scene,z,a,-.3+.30*E((t-.19)/.81),1,E((t-.22)/.06))
 # Independent motion of the concentric zoom barrel inside the stationary metal flange
 travel=.68*E((t-.235)/.51)+.22*E((t-.929)/.19)+.10*E((t-1.28)/.245)
 if travel<1:
  u0=cam.rad/z
  hood=(.463+.037*travel)
  mix=np.clip((.501-u0)*650,0,1)
  bright=(.08+.45*(.5+.5*cam.lit)**3)*(.5+.5*np.cos((u0-hood)*470))
  tunnel=(.053+bright*.62+.035*np.sin(u0*1900))[...,None]*np.float32([.82,.91,1.08])
  tunnel+=(((.8+.2*np.sin(cam.ang*3.))*.65)*np.exp(-((u0-.497)/.0019)**2))[...,None]
  m=1-(1-hood/.5)*mix
  inside=cv2.remap(out,cam.dx/m+720,cam.dy/m+540,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  gap=(np.clip((u0-hood)*850,0,1)*mix)[...,None]
  out=inside*(1-gap)+tunnel*gap
 # Curvature of the iris leaves, machining in the barrel
 r0=cam.rad/(z*(.926+.074*travel))
 u=np.clip((.385-r0)*180,0,1)
 phi=(.34*r0+.47*r0**2-.20)*u*(1-E((t-1.57)/.5))
 co=np.cos(phi);si=np.sin(phi)
 out=cv2.remap(out,720+cam.dx*co-cam.dy*si,540+cam.dy*co+cam.dx*si,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 rings=np.clip((r0-.308)*70,0,1)*np.clip((.383-r0)*230,0,1)
 out*=1-(.26+.135*np.cos(1000*r0))[...,None]*rings[...,None]*(1-E((t-1.63)/.45))
 edge=np.clip((r0-.389)*450,0,1)*np.clip((.403-r0)*450,0,1)
 out+=(edge*(.073+.057*np.cos(r0*1550)))[...,None]
 groove=(np.cos(cam.ang*244+.19)*.028+.036)*np.clip((r0-.471)*690,0,1)*np.clip((.497-r0)*610,0,1)
 out+=groove[...,None]
 # Paired index marks engraved on both sides of the bezel
 spin=.3*(1-E((t-.19)/.81))
 for sign in (-1,1):
  for j in range(-5,6):
   angle=spin+sign*pi/2+j*.051
   inner=.421 if j==0 else .427 if j%5==0 else .433
   col=(255,118,32) if j==0 else (137,155,167)
   k=1080*z*(.926+.074*travel)
   def loc(rad):return (int(16*(720+k*rad*sin(angle))),int(16*(540+k*rad*cos(angle))))
   cv2.line(out,loc(inner),loc(.448),tuple(c/255 for c in col),3 if j==0 else 1,cv2.LINE_8,4)
 # curved glass, stacked anti-reflection coatings and a moving softbox
 x=(xx-720)/(1080*z);y=(yy-540)/(1080*z);r=np.hypot(x,y)
 th=np.arctan2(y,x)
 q=E(t/2.12)
 ang=-2.38+.72*q
 glass=np.clip((.385-r)*260,0,1)
 fade=1-E((t-1.63)/.59)
 tint=glass*(.52+.44*(r/.39)**2)*fade
 out*=1-cv2.resize(tint,(W,H))[...,None]*np.float32([.72,.56,.27])
 def band(r0,s):return np.exp(-((r-r0)/s)**2)
 def light(c):return np.float32(c)[None,None,:]
 spec=(.48*band(.364,.0035)+.2*band(.341,.009)+.26*band(.287,.002))*(.48+.52*np.cos(2*(th-ang)))**3
 shine=spec[...,None]*light([.34,.73,1])
 for j in range(3):
  radius=.273-.013*j+.021*q-.022*(1-travel)
  d=th-ang-.30*j
  rect=np.clip((.127-np.abs(d))*82,0,1)*np.clip((.038-np.abs(r-radius+.25*d*d))*220,0,1)
  shine+=rect[...,None]*light([.56,.84,1])*(.49-.125*j)
 shine+=band(.315,.045)[...,None]*np.exp(-((th-ang)/.55)**2)[...,None]*light([.13,.27,.54])
 shine+=band(.257,.024)[...,None]*np.exp(-((th-.64-q*.36)/.47)**2)[...,None]*light([.04,.46,.39])
 for b,sz in [(.134,.021),(.172,.009),(-.19,.018)]:
  shine+=np.exp(-(((x-b)/sz)**2+((y-b*(1.56-.79*q))/sz)**2))[...,None]*light([.28,.19,.41])
 shine+=band(.354,.014)[...,None]*np.exp(-((th-.23-q*.85)/.31)**2)[...,None]*light([.11,.48,.90])
 shine+=(np.clip((-.09-y-.42*x)*6,0,1)*glass)[...,None]*light([.026,.061,.092])
 shine+=band(.375,.0022)[...,None]*light([.14,.28,.39])*(.6+.4*np.cos(th*2+q))[...,None]
 shine*=fade
 shine+=(band(.514,.007)+.63*band(.494,.003)+.7*band(.402,.0025))[...,None]*light([.69,.83,1])*(.51+.49*np.cos(2*(th+2.89-q*1.35)))[...,None]**9
 out+=cv2.resize(shine,(W,H),interpolation=cv2.INTER_CUBIC)
 # Moving reflection across the brushed alloy
 metal=np.clip((r0-.477)*62,0,1)
 sweep=np.exp(-((cam.dx+.45*cam.dy+1080-1890*E(t/1.76))/151)**2)
 out+=((sweep*.19-.057)*metal)[...,None]*np.float32([.91,.96,1])
 out+=((np.cos(cam.rad*580/z)*.034+.015)*((cam.rad/z>.474)&(cam.rad/z<.5)))[...,None]
 # Brief flare during the passage through the aperture
 beam=exp(-((t-1.954)/.106)**2)
 if beam>.001:
  glow=np.exp(-(((xx-400)/419)**2+((yy-278)/288)**2))
  out+=cv2.resize(glow,(W,H))[...,None]*np.float32([.25,.25,.19])*beam
 img=np.uint8(np.clip(out*255*E(t/.32),0,255))
 return cv2.addWeighted(Y._douceur(img,.2),1-E((t-2.04)/.18),im,E((t-2.04)/.18),0)
if __name__=='__main__':
 cam=Y._Camera()
 for i in range(int(sys.argv[1]),190,4):save(i,camera(i/50,cam))
