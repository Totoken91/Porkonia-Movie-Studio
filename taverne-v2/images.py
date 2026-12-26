"""Les petites images de la taverne : affiche, carte jaunie, dentelle, toile d'araignée, traits à la craie, étiquettes."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img') + '/'
R = np.random.default_rng(5)
def police(t, gras=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf' % ('-Bold' if gras else ''), '/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf' % ('Bold' if gras else 'Regular')):
        if os.path.exists(p): return ImageFont.truetype(p, t)
    return ImageFont.load_default(t)
def nuage(w, h, n, g=0):
    r = np.random.default_rng(g); return np.asarray(Image.fromarray((r.uniform(0, 255, (max(2, h // n), max(2, w // n)))).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255
def vieillir(im, g, force=.5, bord=.35):
    w, h = im.size; a = np.asarray(im.convert('RGB'), float) / 255; n = .5 * nuage(w, h, 90, g) + .3 * nuage(w, h, 25, g + 1) + .2 * nuage(w, h, 6, g + 2)
    y, x = np.mgrid[:h, :w]; b = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / min(w, h); k = 1 - force * np.clip(n - .35, 0, 1) - bord * np.exp(-b / .05)
    a = a * np.array([1, .90, .70]) * k[..., None]; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def centre(d, y, t, f, c, w): b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] + b[0]) / 2 - b[0], y), t, font=f, fill=c)
# affiche
w, h = 700, 1000; im = Image.new('RGB', (w, h), '#d9c79c'); d = ImageDraw.Draw(im); r = '#6d1c17'; n = '#241710'
d.rectangle((24, 24, w - 24, h - 24), outline=r, width=9); d.rectangle((42, 42, w - 42, h - 42), outline=n, width=3)
centre(d, 80, 'NUIT', police(120), r, w); centre(d, 205, 'DES MILLE', police(84), n, w); centre(d, 295, 'CHOPES', police(128), r, w)
x, y = 350, 610; d.rounded_rectangle((x - 105, y - 110, x + 85, y + 140), 18, fill='#b7741d', outline=n, width=8); d.arc((x + 15, y - 60, x + 150, y + 90), -90, 90, fill=n, width=20)
for i in range(7): d.ellipse((x - 130 + i * 32, y - 165 + (i % 2) * 14, x - 60 + i * 32, y - 90 + (i % 2) * 14), fill='#efe4c6', outline=n, width=4)
for i in range(3): d.line((x - 60 + i * 50, y - 60, x - 60 + i * 50, y + 110), fill='#d99a3a', width=12)
centre(d, 800, 'une chope cassée', police(40, False), n, w); centre(d, 850, 'est une chope comptée', police(40, False), n, w)
vieillir(im, 3).save(D + 'affiche.jpg', quality=90)
# carte et gravure de Brassefort, passées au jus
c = Image.open(D + 'carte0.png').convert('RGB'); c.thumbnail((1100, 1100)); vieillir(Image.blend(c, c.convert('L').convert('RGB'), .55), 8, .6).save(D + 'carte.jpg', quality=90)
c = Image.open(D + 'brassefort0.jpg').convert('L').convert('RGB'); c.thumbnail((900, 900)); vieillir(c, 9, .6).save(D + 'brassefort.jpg', quality=90)
# dentelle (fond transparent)
w, h = 900, 760; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); p = 18
for i in range(0, w + 1, p): d.line((i, 0, i, h), fill=120, width=3)
for j in range(0, h + 1, p): d.line((0, j, w, j), fill=120, width=3)
for cx in range(75, w, 150):
    for cy, q in ((170, 55), (400, 40), (610, 62)):
        for k in range(8):
            a = k * math.pi / 4; X, Y = cx + q * .62 * math.cos(a), cy + q * .62 * math.sin(a); d.ellipse((X - q * .3, Y - q * .3, X + q * .3, Y + q * .3), fill=235)
        d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=250)
for cx in range(0, w, 60): d.pieslice((cx, h - 75, cx + 60, h - 15), 0, 180, fill=235); d.rectangle((cx, h - 60, cx + 60, h - 44), fill=240)
d.rectangle((0, 0, w, 26), fill=245)
z = np.asarray(m).copy(); z[h - 44:] = np.where(z[h - 44:] < 200, 0, z[h - 44:]); col = Image.new('RGB', (w, h), '#d8cbb0'); col.putalpha(Image.fromarray(z)); col.save(D + 'dentelle.png')
# toile d'araignée d'angle (fils depuis le coin haut gauche)
s = 900; m = Image.new('L', (s, s), 0); d = ImageDraw.Draw(m); A = [i / 9 * math.pi / 2 + R.normal(0, .03) for i in range(10)]; A[0], A[-1] = 0, math.pi / 2; L_ = [R.uniform(.62, .98) * s for _ in A]
for a, l in zip(A, L_): d.line((0, 0, l * math.cos(a), l * math.sin(a)), fill=150, width=2)
for k in range(5, 40):
    q = (k / 40) ** 1.2
    for i in range(9):
        if R.uniform() < .16: continue
        pt = [((1 - t) * np.array([math.cos(A[i]), math.sin(A[i])]) * L_[i] + t * np.array([math.cos(A[i + 1]), math.sin(A[i + 1])]) * L_[i + 1]) * q * (1 - .22 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]; d.line([tuple(x) for x in pt], fill=int(R.uniform(60, 130)), width=2)
col = Image.new('RGB', (s, s), '#b9ab97'); col.putalpha(m.filter(ImageFilter.GaussianBlur(.6))); col.save(D + 'toile.png')
# comptes à la craie
w, h = 420, 900; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); y = 40
for l in range(9):
    x = 30
    for b in range(int(R.integers(2, 4))):
        for k in range(4): d.line((x + k * 22 + R.normal(0, 3), y + R.normal(0, 4), x + k * 22 + R.normal(0, 3), y + 62 + R.normal(0, 5)), fill=230, width=6)
        d.line((x - 12, y + 52, x + 80, y + 10), fill=230, width=6); x += 125
    y += 92
z = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), float) * np.clip(.25 + 1.1 * R.uniform(size=(h, w)), 0, 1); col = Image.new('RGB', (w, h), '#d9d2c2'); col.putalpha(Image.fromarray(z.astype(np.uint8))); col.save(D + 'craie.png')
# carton du fût
w, h = 420, 280; im = Image.new('RGB', (w, h), '#cdb98c'); d = ImageDraw.Draw(im); d.rectangle((12, 12, w - 12, h - 12), outline=n, width=3); d.ellipse((190, 22, 230, 62), fill='#3a2a1a'); centre(d, 78, 'FÛT PERPÉTUEL', police(40), r, w)
f = police(30, False); d.text((36, 140), 'brassin : le même', font=f, fill=n); d.text((36, 180), 'depuis : toujours', font=f, fill=n); d.line((36, 172, 250, 160), fill='#26324f', width=4); d.text((36, 222), 'NE PAS VIDER', font=police(28), fill=r); vieillir(im, 12).save(D + 'carton.jpg', quality=92)
# marque au fer
w = 700; e = Image.open(D + 'embleme0.webp').convert('RGBA'); f0 = Image.new('RGBA', e.size, 'white'); f0.alpha_composite(e); g = f0.convert('L'); g.thumbnail((w, w)); k = Image.new('L', (w, w), 255); k.paste(g, ((w - g.width) // 2, (w - g.height) // 2)); z = 255 - np.asarray(k, float)
z = np.where(z > 70, 225, 0) * np.clip(.55 + .7 * nuage(w, w, 40, 4), 0, 1); y, x = np.mgrid[:w, :w]; z *= np.hypot(x - w / 2, y - w / 2) < w * .49; col = Image.new('RGB', (w, w), '#130a05'); col.putalpha(Image.fromarray(z.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))); col.save(D + 'marque.png')
# les mêmes images en grand, pour les cadres de la bibliothèque qu'on regarde de près
c = Image.open(D + 'carte0.png').convert('RGB'); vieillir(Image.blend(c, c.convert('L').convert('RGB'), .55), 8, .6).save(D + 'carte-g.jpg', quality=92)
c = Image.open(D + 'brassefort0.jpg').convert('L').convert('RGB'); vieillir(c, 9, .6).save(D + 'brassefort-g.jpg', quality=92)
