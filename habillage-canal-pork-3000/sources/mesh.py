import subprocess,numpy as np
from skimage.measure import marching_cubes
def go(w,h,b,out):
    raw=subprocess.run(['./sdf',str(w),str(h)]+[str(x) for x in b],stdout=subprocess.PIPE).stdout
    n=np.frombuffer(raw[:12],np.int32); a=np.frombuffer(raw[12:],np.float32).reshape(n).copy()
    v,f,nn,_=marching_cubes(a,0.0,spacing=(h,)*3); v+=np.array([b[0],b[2],b[4]])
    np.savez(out,v=v.astype(np.float32),f=f.astype(np.int32)); print(out,len(v),len(f),v.min(0),v.max(0))
go(0,.017,(-3.4,3.4,-3.0,2.6,-2.4,4.0),'head.npz')
go(1,.0125,(-1.3,1.3,-2.7,-1.0,-1.2,1.0),'snout.npz')
