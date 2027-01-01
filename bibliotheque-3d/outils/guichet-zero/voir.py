import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys
def lin(a): a=a.astype(np.float32)/255;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)*255
if __name__=='__main__':
    r=np.load('rendus/r.npy')[...,::-1];i=np.load('rendus/i.npy')[...,0];print(r.shape,np.unique(i.round(2))[:60])
    cv2.imwrite('/tmp/r.png',srgb(r));ref=cv2.imread('ref/ref.png');cv2.imwrite('/tmp/mix.png',(srgb(r)*.5+ref*.5).astype(np.uint8))
    e=cv2.Canny((i*20%255).astype(np.uint8),1,2);o=ref.copy();o[e>0]=(255,0,255);cv2.imwrite('/tmp/bord.png',o)
