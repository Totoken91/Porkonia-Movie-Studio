"""python3 image.py film sortie.mp4 | planche f1 f2 ..."""
import sys,os,subprocess,numpy as np,cv2; from comp import rd,bloom,grade,finish
W,H=1440,1080
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def im(f):
    t=f/25; a=np.maximum(cv2.resize(rd('f/%04d.exr'%f)[...,:3],(W,H),interpolation=cv2.INTER_LANCZOS4),0)
    x=bloom(a,H,.9,1.0)
    if t<4: x*=sm(0,1.0,t)*.55+.45*sm(1,2.6,t)
    if 27.3<=t<28: x*=1+.9*np.exp(-(t-27.3)/.10)
    y=grade(x,1.04); y=np.clip(y+.38*(y-cv2.GaussianBlur(y,(0,0),1.2)),0,1); return finish(y.astype(np.float32),f,W,H,.20,.007)
if __name__=='__main__':
    from multiprocessing import Pool; cv2.setNumThreads(1)
    if sys.argv[1]=='planche':
        F_=[int(x) for x in sys.argv[2:]]; L=[cv2.resize(im(f),(480,360),interpolation=cv2.INTER_AREA) for f in F_ if os.path.exists('f/%04d.exr'%f)]
        while len(L)%5: L.append(L[0]*0)
        cv2.imwrite('pl.jpg',np.vstack([np.hstack(L[i:i+5]) for i in range(0,len(L),5)])[...,::-1])
    else:
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 25 -i - -i film.wav -c:v libx264 -preset fast -crf 11 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a pcm_s16le {sys.argv[2]}',shell=True,stdin=subprocess.PIPE)
        with Pool(4) as P:
            for y in P.imap(im,range(950),4): p.stdin.write(y.tobytes())
        p.stdin.close(); p.wait()
