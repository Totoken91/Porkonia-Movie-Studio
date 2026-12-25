import os,cv2,numpy as np,sys
from math import *
cv2.setNumThreads(1)
W,H=1440,1080
def smooth(x):
 x=min(1.,max(0.,x))
 return x*x*(3-2*x)
y,x=np.mgrid[0:H:4,0:W:4].astype('f')
r2=((x-720)/920)**2+((y-540)/920)**2
L=np.linspace(0,1,256)
def frame(i):
 t=i/50
 def read(k):return cv2.imread('raw10/%03d.png'%k)
 img=read(i)
 # Shutter response only in the fast push through the lens and assembly
 blur=.095*exp(-((t-1.94)/.22)**2)+.081*smooth((t-3.85)/.34)*(1-smooth((t-5.62)/.54))
 if blur>.004:
  nb=cv2.addWeighted(read(i-1),.47,read(i+1),.53,0)
  img=cv2.addWeighted(img,1-blur*2,nb,blur*2,0)
 # Settle slowly on the wordmark
 settle=smooth((t-5.67)/2.8)
 if settle>0:
  M=cv2.getRotationMatrix2D((720,548),0,1+.027*settle)
  M[1,2]-=6*settle
  img=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC)
 # Slight warmth on the whites and deeper midtone contrast
 op=smooth((t-1.6)/.6)*(1-smooth((t-9.16)/.23))
 if op>0:
  lut=np.clip(L[:,None]+op*(L*(1-L))[:,None]*((L-.61)[:,None]*.32+np.array([-.019,.005,.024])),0,1)
  img=cv2.LUT(img,np.uint8(np.round(lut*255)).reshape(256,1,3))
 # Optical falloff across the frame and a little fine luminance grain
 strength=(1-smooth((t-9.16)/.23))*smooth(t/.36)
 if strength>.001:
  fall=cv2.resize(1-(.058+.058*exp(-((t-2.5)/.83)**2))*strength*r2**2,(W,H))
  rng=np.random.default_rng(i+1310)
  grain=rng.standard_normal((H,W),dtype='f')*(.52*strength)
  img=np.uint8(np.clip(img*fall[...,None]+grain[...,None]+.5,0,255))
 return img
if __name__=='__main__':
 for i in range(int(sys.argv[1]),480,4):
  cv2.imwrite('v10/%03d.png'%i,frame(i),[16,1])
