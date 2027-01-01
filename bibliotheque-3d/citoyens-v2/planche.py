"""Planche des citoyens, gros plans et passage en VHS : python planche.py portraits gros_plans scene.png dossier_sortie"""
import sys, os, re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PO, GP, SC, OUT = sys.argv[1:]; ICI = os.path.dirname(os.path.abspath(__file__)); HV = ICI + '/../../habillage-canal-pork'; sys.path.insert(0, HV); os.makedirs(OUT, exist_ok=True)
src = open(ICI + '/casting.py', encoding='utf-8').read(); src = src[src.index('CASTING = {'):]; L = [(m[1], "look='vrai'" in m[0]) for m in re.finditer(r"^ '([\w-]+)': (?:dict|RG)\(.*", src, re.M)]
P = os.popen("fc-list | grep -i -E 'Poppins-Bold|DejaVuSans-Bold|LiberationSans-Bold' | sort -r | head -1 | cut -d: -f1").read().strip(); po = lambda t: ImageFont.truetype(P, t)
def grille(noms, dos, suf, c, w, r, sortie, titre):
    h = int(w * r); b, e = 44, 96; o = Image.new('RGB', (c * w + (c - 1) * 6, e + -(-len(noms) // c) * (h + b + 6)), '#1B141B'); d = ImageDraw.Draw(o); d.text((o.width / 2, e / 2), titre, '#F0D696', po(44), 'mm')
    for i, (n, v) in enumerate(noms): x, y = i % c * (w + 6), e + i // c * (h + b + 6); o.paste(Image.open(f'{dos}/{n}_{suf}.png').convert('RGB').resize((w, h), 1), (x, y)); d.text((x + w / 2, y + h + b / 2), n.replace('-', ' ').replace('ranga ', 'ranga ').replace('beret', 'béret').replace('kepi', 'képi').replace('fetard', 'fêtard').replace('crete', 'crête').replace('rayee', 'rayée').replace('electrique', 'électrique'), '#FF7FA8' if v else '#EDE6D6', po(20), 'mm')
    o.save(sortie, quality=92); print(sortie, o.size)
L.sort(key=lambda a: a[1]); grille(L, PO, 'pied', 8, 360, 1.25, OUT + '/planche-citoyens.jpg', 'LES PORKO-CITOYENS   (en rose : les Vrai cochon)')
V = dict(L); grille([(n, V[n]) for n in sorted({f[:-11] for f in os.listdir(GP) if f.endswith('_visage.png')}, key=lambda n: (V[n], n))], GP, 'visage', 4, 480, 1., OUT + '/gros-plans.jpg', 'DE PRÈS')
im = Image.open(SC).convert('RGB'); im.save(OUT + '/scene.jpg', quality=93)
import pork_look, pork_vhs2, pork_vhs3, star_filter
W, H = 768, 576; pork_look.LOGO_PATH = HV + '/logo_canal.png'; pork_vhs2.TRACKING = []; pork_vhs2.CREASE = []; G = np.array(pork_look.logo_layer((W, H), 176, 'corner')).astype(np.float32); A = G[..., 3:] / 255
x = cv2.resize(np.array(im), (W, H), interpolation=cv2.INTER_AREA); x = np.asarray(star_filter.star(x, n_max=6, thr=.3, gain=.8, L=20)).astype(np.float32); x = np.clip(x * (1 - A) + G[..., :3] * A, 0, 255).astype(np.uint8); pork_vhs3._get(H, W)['prev'] = None; cv2.imwrite(OUT + '/scene-vhs.jpg', pork_vhs3.vhs3(x, 7., 350, out_wh=(1440, 1080))[..., ::-1], [1, 92])
