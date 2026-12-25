import sys,cv2,numpy as np
from rendu import *
out=sys.argv[1]
for a in sys.argv[2:]:
    t=float(a); im=tap(t); cv2.imwrite(f'{out}/{t:06.1f}.png',im[...,::-1])
