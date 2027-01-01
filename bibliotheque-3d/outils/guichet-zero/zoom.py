import sys
from PIL import Image,ImageDraw,ImageOps
def zoom(src,b,s,out,step=10):
    r=Image.open(src).convert('RGB').crop(b);r=ImageOps.autocontrast(r,cutoff=.5).resize(((b[2]-b[0])*s,(b[3]-b[1])*s),3);d=ImageDraw.Draw(r)
    for x in range(-(-b[0]//step)*step,b[2],step): d.line([((x-b[0])*s,0),((x-b[0])*s,8 if x%50 else r.height)],fill=(255,0,0),width=1); d.text(((x-b[0])*s+2,8),str(x),fill=(255,0,0)) if x%(step*2)==0 else 0
    for y in range(-(-b[1]//step)*step,b[3],step): d.line([(0,(y-b[1])*s),(8 if y%50 else r.width,(y-b[1])*s)],fill=(0,0,255),width=1); d.text((10,(y-b[1])*s-5),str(y),fill=(0,0,255)) if y%(step*2)==0 else 0
    r.save(out)
if __name__=='__main__': a=sys.argv; zoom(a[1],tuple(map(int,a[2].split(','))),int(a[3]),a[4])
