"""Planche des trois looks et leur passage en VHS : python comparer.py dossier_images sortie.jpg sortie_vhs.jpg"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D, S, SV = sys.argv[1:]; HV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'habillage-canal-pork'); sys.path.insert(0, HV)
L = [('avant', 'AVANT'), ('cinema', '1  CINÉMA'), ('marionnette', '2  MARIONNETTE'), ('vrai', '3  VRAI COCHON')]; w = 720; h1, h2, b = 900, 720, 84
try: f = ImageFont.truetype(os.popen("fc-list | grep -i -E 'Poppins-Bold|DejaVuSans-Bold|LiberationSans-Bold' | sort -r | head -1 | cut -d: -f1").read().strip(), 46)
except OSError: f = ImageFont.load_default(46)
p = Image.new('RGB', (w * 4 + 18, h1 + h2 + b + 6), '#1B141B'); d = ImageDraw.Draw(p)
for i, (n, t) in enumerate(L): x = i * (w + 6); d.text((x + w / 2, b / 2), t, 'white' if i else '#B8A9A9', f, 'mm'); p.paste(Image.open(f'{D}/{n}_pied.png').convert('RGB').resize((w, h1), 1), (x, b)); p.paste(Image.open(f'{D}/{n}_visage.png').convert('RGB').resize((w, h2), 1), (x, b + h1 + 6))
p.save(S, quality=93)
import pork_look, pork_vhs2, pork_vhs3, star_filter
W, H = 768, 576; pork_look.LOGO_PATH = HV + '/logo_canal.png'; pork_vhs2.TRACKING = []; pork_vhs2.CREASE = []; G = np.array(pork_look.logo_layer((W, H), 176, 'corner')).astype(np.float32); A = G[..., 3:] / 255; R = []
for n, _ in L[1:]:
    im = np.array(Image.open(f'{D}/{n}_visage.png').convert('RGB')); k = im.shape[0]; y = int(k * .20); im = cv2.resize(im[y:y + k * 3 // 4], (W, H), interpolation=cv2.INTER_AREA); im = np.asarray(star_filter.star(im, n_max=6, thr=.3, gain=.8, L=20)).astype(np.float32); im = np.clip(im * (1 - A) + G[..., :3] * A, 0, 255).astype(np.uint8)
    pork_vhs3._get(H, W)['prev'] = None; R.append(pork_vhs3.vhs3(im, 7., 350, out_wh=(1440, 1080)))
cv2.imwrite(SV, np.vstack([cv2.resize(r, (1080, 810), interpolation=cv2.INTER_AREA) for r in R])[..., ::-1], [1, 92])
