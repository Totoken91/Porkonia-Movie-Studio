"""Les images du bistrot : papier peint, damier, vichy, écrans, affiches (python dessins.py)."""
import os, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img'); os.makedirs(D, exist_ok=True)
import subprocess
def F(t, fam='Inter:bold'): return ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', fam], capture_output=True, text=True).stdout, t)
def cochon(d, x, y, r, c, fond):
    for s in (-1, 1): d.polygon([(x + s * r * .35, y - r * .75), (x + s * r * 1.05, y - r * 1.15), (x + s * r * .92, y - r * .25)], fill=c)
    d.ellipse([x - r, y - r * .9, x + r, y + r * .9], fill=c); d.ellipse([x - r * .48, y - r * .05, x + r * .48, y + r * .58], fill=fond)
    for s in (-1, 1): d.ellipse([x + s * r * .2 - r * .1, y + r * .12, x + s * r * .2 + r * .1, y + r * .42], fill=c); d.ellipse([x + s * r * .42 - r * .1, y - r * .42, x + s * r * .42 + r * .1, y - r * .22], fill=fond)
def chope(d, x, y, r, c, m):
    d.rounded_rectangle([x + r * .5, y - r * .45, x + r * 1.05, y + r * .5], r * .25, outline=c, width=int(r * .2)); d.rounded_rectangle([x - r * .7, y - r * .7, x + r * .65, y + r * .9], r * .12, fill=c)
    for a in (-.45, -.05, .35): d.ellipse([x + a * r - r * .36, y - r * 1.05, x + a * r + r * .36, y - r * .4], fill=m)
def bruit(im, k, g=1):
    a = np.asarray(im.convert('RGB'), float); r = np.random.default_rng(3); n = np.zeros(a.shape[:2])
    for q in (8, 32, 128): n += np.asarray(Image.fromarray((r.random((q, q)) * 255).astype('uint8')).resize((a.shape[1], a.shape[0]), Image.BICUBIC), float) / 255 - .5
    return Image.fromarray(np.clip(a * (1 + k * n[..., None] * np.array([.6, 1, 1.5])), 0, 255).astype('uint8'))
# papier peint des années 70 : ronds orange et bruns, têtes de cochon et chopes (motif de 0,52 m)
N = 1024; im = Image.new('RGB', (N, N), '#ead9ae'); d = ImageDraw.Draw(im)
for i in range(-1, 3):
    for j in range(-1, 5):
        x = i * 512 + (256 if j % 2 else 0) + 128; y = j * 256 + 128
        for r, c in ((168, '#d9882f'), (140, '#ead9ae'), (122, '#8a4a22'), (96, '#efc56a')): d.ellipse([x - r * .93, y - r * .74, x + r * .93, y + r * .74], fill=c)
        (cochon(d, x, y + 4, 46, '#a8452c', '#f3dcb0') if (i + j) % 2 else chope(d, x - 6, y + 6, 42, '#a8452c', '#fbf0d6'))
im = Image.blend(im, Image.new('RGB', im.size, '#dcc48e'), .30); bruit(im, .20).save(D + '/papier.png')
# damier : carreaux de ciment de 20 cm, crème et sang-de-bœuf, usés
n = 8; c = 256; im = Image.new('RGB', (n * c, n * c), '#4a4038'); d = ImageDraw.Draw(im); R = random.Random(4)
for i in range(n):
    for j in range(n):
        b = (226, 208, 170) if (i + j) % 2 else (128, 42, 34); k = R.uniform(.86, 1.08); d.rounded_rectangle([i * c + 3, j * c + 3, i * c + c - 4, j * c + c - 4], 5, fill=tuple(int(min(255, v * k)) for v in b))
        if R.random() < .13: q = [(i * c + R.uniform(0, c), j * c + 3)]; [q.append((q[-1][0] + R.uniform(-40, 40), j * c + 3 + (h + 1) * c / 6)) for h in range(6)]; d.line(q, fill=(70, 56, 46), width=3)
bruit(im, .28).save(D + '/damier.png')
im = Image.new('RGB', (512, 512), '#f6efe2'); a = np.asarray(im, float).copy(); y, x = np.mgrid[0:512, 0:512]; k = ((x // 64) % 2) * .5 + ((y // 64) % 2) * .5; f = 1 - .10 * ((x + y) // 4 % 2); a = a * (1 - k[..., None]) + np.array([196, 26, 34.]) * k[..., None]; Image.fromarray((a * f[..., None]).clip(0, 255).astype('uint8')).save(D + '/vichy.png')
# écrans
def balayage(im): a = np.asarray(im, float).copy(); a[::4] *= .55; a[1::4] *= .85; return Image.fromarray(a.astype('uint8'))
im = Image.new('RGB', (640, 480), '#1c4fa0'); d = ImageDraw.Draw(im)
for i in range(480): d.line([(0, i), (640, i)], fill=(20 + i // 6, 70 + i // 5, 170 - i // 8))
d.ellipse([190, 60, 450, 320], fill='#f2c53a'); cochon(d, 320, 200, 88, '#e88b94', '#f9c4c6'); d.rectangle([0, 350, 640, 430], fill='#b01f2b'); d.text((320, 390), 'CANAL PORK', font=F(62), fill='white', anchor='mm'); d.text((24, 22), '20:47', font=F(34), fill='white'); balayage(im).save(D + '/tele.png')
im = Image.new('RGB', (640, 480), '#021a08'); d = ImageDraw.Draw(im); m = F(25, 'DejaVu Sans Mono:bold')
for i, t in enumerate(('PRESSION CUVE 1 ...... 2,4 BAR', 'SAUCISSES EN VOL ........... 7', 'JAMBON ............ TRÈS CALME', 'TABLE 3 ........... A ENCORE SOIF', '', '> SERVIR ? (O/O) _')): d.text((26, 44 + i * 62), t, font=m, fill='#5dff82')
balayage(im).save(D + '/ecran.png')
im = Image.new('RGB', (900, 200), '#120203'); d = ImageDraw.Draw(im); d.text((450, 100), 'CLIENT 047', font=F(128, 'DejaVu Sans Mono:bold'), fill='#ff2d1c', anchor='mm'); a = np.asarray(im, float).copy(); y, x = np.mgrid[0:200, 0:900]; g = ((x % 8 - 3.5) ** 2 + (y % 8 - 3.5) ** 2 < 11); a = a * g[..., None] + 6; Image.fromarray(a.clip(0, 255).astype('uint8')).save(D + '/led.png')
# affiches
def affiche(nom, fond, titre, l, enc, dessin):
    im = Image.new('RGB', (600, 840), fond); d = ImageDraw.Draw(im); d.rectangle([18, 18, 581, 821], outline=enc, width=8); t = 100
    while d.textlength(titre, font=F(t)) > 520: t -= 4
    d.text((300, 110), titre, font=F(t), fill=enc, anchor='mm'); dessin(d)
    for i, q in enumerate(l): d.text((300, 640 + i * 62), q, font=F(44), fill=enc, anchor='mm')
    bruit(im, .22).save(f'{D}/{nom}.png')
affiche('loto', '#f7d233', 'LOTO DU COCHON', ('Samedi 20 h 30', 'Salle des fêtes', '1er lot : un jambon'), '#b3202a', lambda d: cochon(d, 300, 380, 150, '#d9606c', '#f7c4c2'))
affiche('bal', '#e8452f', 'GRAND BAL', ('Buvette et saucisses', 'Orchestre et robot', 'Entrée : 1 chope'), '#fff3d8', lambda d: chope(d, 290, 390, 150, '#f0b53a', '#fff8e6'))
im = Image.new('RGB', (600, 840), '#f5efe0'); d = ImageDraw.Draw(im); d.rectangle([0, 0, 600, 400], fill='#7fb2d8'); d.ellipse([-200, 230, 500, 700], fill='#6f9a45'); d.ellipse([200, 260, 900, 800], fill='#86ad50'); cochon(d, 330, 290, 90, '#e9959c', '#fad0cd'); d.rectangle([0, 400, 600, 840], fill='#f5efe0'); d.text((300, 445), 'CALENDRIER 2004', font=F(46), fill='#a3262a', anchor='mm')
for i in range(31): d.text((60 + i % 7 * 80, 520 + i // 7 * 62), str(i + 1), font=F(30), fill='#a3262a' if i % 7 == 6 else '#333', anchor='mm')
d.ellipse([335, 615, 425, 675], outline='#c81e1e', width=6); im.save(D + '/calendrier.png')
# la campagne derrière la vitre : prés, clocher, et une cuve sur pattes
im = Image.new('RGB', (1200, 900)); d = ImageDraw.Draw(im)
for i in range(900): k = min(1, i / 520); d.line([(0, i), (1200, i)], fill=(int(120 + 110 * k), int(170 + 60 * k), int(220 + 5 * k)))
for (x, y, w, h, c) in ((-200, 470, 1000, 500, '#8fae72'), (500, 440, 1100, 600, '#7ba05c'), (-100, 580, 900, 600, '#a9b85c'), (400, 620, 1200, 600, '#5f8a42')): d.ellipse([x, y, x + w, y + h], fill=c)
d.rectangle([250, 420, 300, 560], fill='#cbbd9f'); d.polygon([(240, 420), (275, 320), (310, 420)], fill='#59606b')
for i in range(7): x = 170 + i * 48; d.rectangle([x, 540, x + 44, 590], fill=('#dfd2b4', '#cdb592', '#e6dcc4')[i % 3]); d.polygon([(x - 6, 540), (x + 22, 508), (x + 50, 540)], fill='#a9573d')
for q in (-60, -20, 20, 60): d.line([(850 + q, 600), (850 + q * .8, 420)], fill='#6d7680', width=8)
d.rounded_rectangle([760, 270, 940, 440], 60, fill='#c3ccd3'); d.ellipse([800, 310, 900, 410], fill='#f0a92c'); d.line([(850, 270), (850, 190)], fill='#8b949c', width=7); d.ellipse([838, 172, 862, 196], fill='#e02424'); im.filter(ImageFilter.GaussianBlur(3)).save(D + '/campagne.png')
