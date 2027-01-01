. /home/user/venv/bin/activate; export PONT=/home/user/w/m; cd /home/user/w/bib
PC=${PC:-50} ECH=${ECH:-12} python salle_quais.py ${SRC:-proc} /tmp/v/$1.png ${2:-ref} 2>&1 | grep -i "error\|Trace\|poses\|line"
python - $1 <<'P'
import sys; from PIL import Image
a=Image.open(f'/tmp/v/{sys.argv[1]}.png').convert('RGB'); b=Image.open('/home/user/w/niv/quais.png').convert('RGB').resize(a.size); P=Image.new('RGB',(a.width,a.height*2)); P.paste(b,(0,0)); P.paste(a,(0,a.height)); P.save('/tmp/v/cmp.jpg',quality=90)
import numpy as np
for n,i in (('ref',b),('moi',a)):
    q=np.asarray(i.resize((1448,1086))).astype(float)
    print(n,{k:tuple(int(v) for v in q[y0:y1,x0:x1].reshape(-1,3).mean(0)) for k,(x0,y0,x1,y1) in dict(mur=(100,340,190,480),porte=(220,500,290,580),rive=(450,640,600,700),rivehaut=(560,60,700,110),rampe=(300,860,420,890),sol=(440,575,560,590),plafond=(420,110,520,140),fond=(1230,150,1330,250),loin=(1100,520,1200,600),droite=(1380,300,1440,500)).items()})
P
