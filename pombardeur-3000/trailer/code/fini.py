"""python3 fini.py plan [..] : r/plan.exr -> r/plan.jpg (finition 3000)"""
import sys,os; from comp import *
EX=dict(boule=1.05)
def fini(n,W=1440,H=1080):
    if n=='orbite': c=np.loadtxt(f'r/{n}.exr.cam'); x=space(f'r/{n}.exr',(c[:3],c[3:7],c[7]),1,0,W,H,raw=True)
    else: x=np.maximum(cv2.resize(rd(f'r/{n}.exr')[...,:3],(W,H),interpolation=cv2.INTER_LANCZOS4),0)
    x=bloom(x,H,.9,1.0); y=grade(x,EX.get(n,1.04)); y=np.clip(y+.38*(y-cv2.GaussianBlur(y,(0,0),1.2)),0,1); return finish(y.astype(np.float32),7,W,H,.20,.007)
if __name__=='__main__':
    for n in sys.argv[1:]: cv2.imwrite(f'r/{n}.jpg',fini(n)[...,::-1],[1,92])
