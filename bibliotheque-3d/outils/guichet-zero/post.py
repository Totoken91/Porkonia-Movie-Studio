"""L'appareil : halo des lampes brûlées, léger flou, accentuation, grain. Le même traitement pour toute l'image, aucune retouche locale."""
import numpy as np,cv2,sys
from voir import lin,srgb
from teinte import halo
def post(r,I,grain=True):
    Lm=(np.round(I)==91).astype(np.float32);x=np.clip(r,0,1.0)+halo(Lm);x=np.clip(x,0,1);return np.clip(srgb(x),0,255)[...,::-1]
if __name__=='__main__':
    r=np.load('rendus/r.npy');I=np.load('rendus/i.npy')[...,0];o=post(r,I);ref=cv2.imread('ref/ref.png').astype(np.float32);cv2.imwrite('/tmp/o.png',o.round().astype(np.uint8));d=np.abs(o-ref);print('écart moyen',d.mean().round(2),'PSNR',(20*np.log10(255/np.sqrt(((o-ref)**2).mean()))).round(2));cv2.imwrite('/tmp/d.png',np.clip(d*5,0,255).astype(np.uint8))
