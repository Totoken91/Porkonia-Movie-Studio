"""Calques de l'outro -> 4 petites videos 10 bits (codage logarithmique), rejouables sans recalcul."""
import numpy as np,cv2,subprocess,os,outro as O
os.makedirs('calques',exist_ok=True); F=np.float32
XM=dict(S=8.,P=64.,A=8.); G=256.
enc=lambda x,m:np.log2(1+np.clip(x,0,m)*G)/np.log2(1+m*G)
def w(name,W,H,gray=False,crf=9):
    return subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt {'gray16le' if gray else 'gbrp16le'} -s {W}x{H} -r 25 -i - -c:v libx265 -preset medium -x265-params log-level=error:keyint=25 -crf {crf} -pix_fmt {'gray10le' if gray else 'gbrp10le'} calques/{name}.mkv",shell=True,stdin=subprocess.PIPE)
def put(p,x): p.stdin.write((np.stack([x[...,1],x[...,2],x[...,0]]) if x.ndim==3 else x).__mul__(65535).round().astype('<u2').tobytes())
for tag,fr,W,H,crf in (('',range(85),1152,864,9),('fin_',[85],1440,1080,4)):
    ps={k:w(tag+k,W,H,k=='a',crf if k!='a' else 4) for k in 'SPAa'}
    for f in fr:
        pl=O.plate('f/'+('o_%04d.exr'%f if f<85 else 'z_0085.exr'))
        for k,x in zip('SPAa',pl): put(ps[k],enc(x,XM[k]) if k!='a' else np.clip(x,0,1))
    for p in ps.values(): p.stdin.close(); p.wait()
