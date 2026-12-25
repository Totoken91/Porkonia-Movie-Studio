# pl.sh sortie colonnes t...
o=$1; c=$2; shift 2; rm -rf /tmp/pl; mkdir /tmp/pl; python3 cap.py /tmp/pl "$@"
python3 - $o $c <<'P'
import sys,glob,cv2,numpy as np
c=int(sys.argv[2]); w=1920//c; h=w*9//16; T=[]
for f in sorted(glob.glob('/tmp/pl/*.png')): i=cv2.resize(cv2.imread(f),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(i,f[-10:-4],(6,h-8),0,.6,(0,0,255),2); T.append(i)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]))
P
