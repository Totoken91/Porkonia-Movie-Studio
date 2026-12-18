set -eu
export OPENBLAS_NUM_THREADS=1
pids=()
for j in 0 1 2 3;do
 python - "$j" <<'PY' &
from polish10 import *
import time
def complete(n):
 try:
  with open('raw10/%03d.png'%n,'rb') as f:
   f.seek(-8,2)
   return f.read(4)==b'IEND'
 except OSError:return False
for i in range(int(sys.argv[1]),480,4):
 for attempt in range(600):
  if all(complete(n) for n in range(max(0,i-1),min(480,i+2))):break
  time.sleep(1)
 else:raise IOError('Missing frame near %d'%i)
 assert cv2.imwrite('v10/%03d.png'%i,frame(i),[16,1])
PY
 pids+=("$!")
done
for p in "${pids[@]}";do wait "$p";done
