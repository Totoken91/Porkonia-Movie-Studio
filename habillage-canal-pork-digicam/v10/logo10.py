from chrome10 import render,Image,np
a=render(4.29)
a[:,:,:3]=np.clip(a[:,:,:3].astype(float)*255/np.maximum(a[:,:,3:],1),0,255)
im=Image.fromarray(a)
im.crop(im.getbbox()).save('Canal-Pork-V10-Logo.png')
