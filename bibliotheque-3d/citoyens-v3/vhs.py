"""Le passage en VHS Canal Pork, sans rien changer à l'effet : python vhs.py entree.png sortie.jpg [entree sortie ...]"""
import sys, os, numpy as np, cv2
from PIL import Image
HV = os.path.dirname(os.path.abspath(__file__)) + '/../../habillage-canal-pork'; sys.path.insert(0, HV)
import pork_look, pork_vhs2, pork_vhs3, star_filter
W, H = 768, 576; pork_look.LOGO_PATH = HV + '/logo_canal.png'; pork_vhs2.TRACKING = []; pork_vhs2.CREASE = []; G = np.array(pork_look.logo_layer((W, H), 176, 'corner')).astype(np.float32); A = G[..., 3:] / 255
for e, s in zip(sys.argv[1::2], sys.argv[2::2]): x = cv2.resize(np.array(Image.open(e).convert('RGB')), (W, H), interpolation=cv2.INTER_AREA); x = np.asarray(star_filter.star(x, n_max=6, thr=.3, gain=.8, L=20)).astype(np.float32); x = np.clip(x * (1 - A) + G[..., :3] * A, 0, 255).astype(np.uint8); pork_vhs3._get(H, W)['prev'] = None; cv2.imwrite(s, pork_vhs3.vhs3(x, 7., 350, out_wh=(1440, 1080))[..., ::-1], [1, 92])
