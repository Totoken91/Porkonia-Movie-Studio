import cv2,numpy as np
from voir import lin
o=lin(cv2.imread('/tmp/o.png')[...,::-1]);r=lin(cv2.imread('ref/ref.png')[...,::-1])
for n,(x0,x1,y0,y1) in dict(front=(805,832,525,560),haut=(812,836,494,499),ray=(805,832,510,516),cote=(841,846,520,560),arete=(836,840,520,560),jet1=(915,945,565,571),jet2=(915,945,554,560),jet3=(915,945,544,550),poi=(855,860,455,470),axe=(852,864,496,500),tige=(858,861,479,490),bas=(800,835,567,570)).items():
    f=lambda a:np.mean(a[y0:y1,x0:x1].reshape(-1,3),0);print(n,(f(r)/f(o)).round(2),end=' | ')
