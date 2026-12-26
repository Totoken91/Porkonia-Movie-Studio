import sys,os
from PIL import Image
L=[n for n in sys.argv[2:] if os.path.exists(f'/tmp/loupe/r/{n}.jpg')]
k=int(sys.argv[1]); w=1900//k; h=w*3//4; im=Image.new('RGB',(w*k,h*((len(L)+k-1)//k)))
for i,n in enumerate(L): im.paste(Image.open(f'/tmp/loupe/r/{n}.jpg').resize((w,h)),(i%k*w,h*(i//k)))
im.save('/tmp/p.jpg',quality=85); print(L)
