"""L'Arrière-Service, deuxième lot : ce qui manquait au jeu d'exploration (jeux/arriere-service). Porte de bureau crème, téléphone débranché, potelet et sangle de file, bordereau.
Mêmes règles que arriere.py : mètres, face vers -y. La huisserie se glisse dans cloison-groins-passage (jour de 1,20 m sur 2,10 m) ; la porte a ses gonds à x = 0 et tourne autour de z."""
import math, os, numpy as np
import atelier as A, loupe as Q, brasserie as B
from arriere import une, N, F_
PI, TAU = math.pi, 2 * math.pi; LISTE = {}; CAT = 'arriere-service'
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d
@une
def creme():
    """La laque crème de la porte du Guichet Zéro : jaunie par nuages, cernes de main, éclats sur les arêtes, coulures en bas."""
    m = N('laque_creme'); p = m.rep(); z = m.bruit(p, 2.2, 6, .62); f = m.bruit(p, 210, 4, .62); co = m.bruit(m.rep((16, 16, 1.1)), 1, 5, .66); ar = m.math('MULTIPLY', m.arete(.0035), m.seuil(m.bruit(p, 34, 6, .7), .46, .60)); cr = m.creux(.012); pt = m.seuil(m.bruit(p, 60, 3, .6), .69, .73)
    c = m.mix(m.seuil(z, .34, .70), (.66, .575, .365), (.54, .445, .235)); c = m.mix(m.math('MULTIPLY', m.seuil(co, .52, .70), .42), c, (.37, .265, .095)); c = m.mix(m.math('MULTIPLY', pt, .6), c, (.24, .15, .055)); c = m.mix(m.math('MULTIPLY', cr, .60), c, (.15, .10, .035)); c = m.mix(ar, c, (.27, .19, .105))
    return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', f, .14, .33), m.math('MULTIPLY', ar, .3)), 0.0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', f, .35), m.math('MULTIPLY', ar, 1.0)), .0007, .8)), 'lisse', .6)
@une
def alu(): return Q.matiere('alu_seuil', (.50, .49, .44), (.34, .32, .26), .34, 'metal', 150, .0004, met=.9)
def plastique(): return Q.matiere('bakelite_creme', (.68, .60, .42), (.55, .455, .27), .34, 'lisse', 90, .0003)
def rond(l, h, r, n=8, cx=0, cz=0):
    return [(cx + sx * (l / 2 - r) + r * math.cos(a0 + t), cz + sz * (h / 2 - r) + r * math.sin(a0 + t)) for sx, sz, a0 in ((1, -1, -PI / 2), (1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI)) for t in np.linspace(0, PI / 2, n)]

@asset('huisserie-de-bureau', CAT, 'huisserie laquée crème et seuil d’aluminium : se glisse dans la cloison à passage de 1,20 m')
def _():
    c = creme(); W, H, e, d = 1.198, 2.098, .058, .236
    for s in (-1, 1):
        A.planche('montant', (H, d, e), c, (s * (W / 2 - e / 2), 0, H / 2), (0, PI / 2, 0), .004, .0004, seg=3); A.planche('butee', (H - .07, .030, .014), c, (s * (W / 2 - e - .0068), .030, (H - .07) / 2 + .006), (0, PI / 2, 0), .003, .0003)
        for y in (-d / 2, d / 2): A.planche('couvre-joint', (H + .05, .012, .070), c, (s * (W / 2 + .012), y * 1.0, (H + .05) / 2), (0, PI / 2, 0), .004, .0004, seg=3)
    A.planche('traverse', (W - 2 * e + .004, d - .002, e), c, (0, 0, H - e / 2), ar=.004, jeu=.0004); A.planche('butee', (W - 2 * e, .030, .014), c, (0, .030, H - e - .0068), ar=.003, jeu=.0003)
    for y in (-d / 2, d / 2): A.planche('couvre-joint', (W + .092, .0125, .070), c, (0, y, H + .012), (0, 0, 0), .004, .0004, seg=3)
    a = alu(); A.planche('seuil', (W - 2 * e + .002, d + .03, .007), a, (0, 0, .0035), ar=.0025, jeu=.0002)
    for y in np.linspace(-.10, .10, 11): A.planche('strie', (W - 2 * e - .02, .0055, .003), a, (0, y, .0078), ar=.0012, jeu=0, coupes=1)
    B.boulons([(x, y, .0072) for x in (-.48, 0, .48) for y in (-.125, .125)], [(0, 0, 1)] * 6, .005); A.planche('gache', (.16, .024, .002), B.piece(), (W / 2 - e - .0005, .002, 1.03), (0, PI / 2, 0), .0006, 0)
@asset('porte-de-bureau', CAT, 'porte crème du Guichet Zéro, béquille d’acier ; gonds à x = 0, à faire tourner autour de z')
def _():
    c = creme(); L, H, e = 1.070, 2.022, .040; A.contour('vantail', [(.004, .012), (L, .012), (L, H), (.004, H)], e, c, (0, 0, 0), ar=.0025, seg=4, fil='z'); i = B.piece(); xb = L - .070
    A.planche('tetiere', (.20, .022, .0022), i, (L + .0004, 0, 1.03), (0, PI / 2, 0), .0007, 0); A.planche('pene', (.030, .012, .012), i, (L + .005, 0, 1.045), (0, PI / 2, 0), .002, 0)
    for s in (-1, 1):
        y = s * e / 2; r = (PI / 2, 0, 0) if s < 0 else (-PI / 2, 0, 0)
        A.tour('rosace', [(0, 0), (.027, 0), (.027, .006), (.0255, .0082), (.014, .009), (.0125, .0095), (0, .0095)], i, (xb, y, 1.045), r, n=56, lis=3); A.tour('rosace', [(0, 0), (.026, 0), (.026, .006), (.0245, .008), (0, .0082)], i, (xb, y, .965), r, n=56, lis=3); A.planche('fente', (.018, .0030, .0024), B.noir(), (xb, y + s * .0083, .963), (0, PI / 2, 0), .0008, 0, coupes=1)
        A.tube('bequille', A.courbe([(xb, y + s * .006, 1.045), (xb, y + s * .034, 1.045), (xb - .006, y + s * .050, 1.045), (xb - .024, y + s * .057, 1.045), (xb - .085, y + s * .057, 1.045), (xb - .118, y + s * .056, 1.0445), (xb - .131, y + s * .048, 1.044), (xb - .134, y + s * .034, 1.044)], 54), .0098, i, 20)
    for z in (.22, 1.01, 1.80):
        for k in range(3): A.tour('gond', [(0, 0), (.0078, 0), (.0084, .0007), (.0084, .0305), (.0078, .0312), (0, .0312)], i, (-.002, -e / 2 - .006, z + k * .0322), n=28, lis=2)
        A.planche('paumelle', (.096, .034, .0022), i, (.0195, -e / 2 - .0009, z + .048), (0, PI / 2, PI / 2), .0006, 0)
@asset('telephone-debranche', CAT, 'téléphone mural crème à cordon torsadé, sa prise pend dessous')
def _():
    b = plastique(); n = B.noir(); g = Q.matiere('bakelite_touche', (.50, .47, .39), (.34, .31, .24), .4, 'lisse', 90, .0003); z0 = .145
    A.contour('fond', rond(.150, .232, .020), .016, Q.matiere('bakelite_brune', (.10, .07, .045), (.06, .04, .025), .4, 'lisse', 90, .0003), (0, -.008, z0), ar=.003, seg=4); A.contour('coque', rond(.160, .245, .026, 10), .050, b, (0, -.040, z0), ar=.012, seg=7)
    for s in (-1, 1): A.contour('berceau', rond(.060, .034, .008), .026, b, (-.024, -.076, z0 + .082 * s + .004), ar=.006, seg=5)
    # le combiné, tenu debout dans ses deux creux
    def sdf(p):
        q = p - [-.024, -.118, z0 + .004]; t = np.clip(q[:, 2], -.082, .082); y = .020 - .030 * (1 - (t / .082) ** 2) * 1.0 - .006; d = np.sqrt((q[:, 0] / 1.15) ** 2 + (q[:, 1] - y) ** 2 + (q[:, 2] - t) ** 2) - .0148
        for s in (-1, 1): c = q - [0, .006, s * .088]; r = np.hypot(c[:, 0], c[:, 2]); k = np.hypot(np.maximum(r - .0215, 0), np.maximum(np.abs(c[:, 1]) - .0125, 0)) - .0068; d = A.smin(d, k, .014)
        return d
    A.forme('combine', sdf, (-.060, -.170, z0 - .125), (.012, -.080, z0 + .130), .0012, b, 26000, 50)
    for i in range(12): A.contour('touche', rond(.0092, .0092, .002, 5), .007, g, (.041 + (i % 3) * .0118, -.0655, z0 + .030 - (i // 3) * .0135), ar=.0014, seg=3)
    A.contour('etiquette', rond(.040, .018, .002, 4), .0016, Q.matiere('papier_jauni', (.62, .55, .36), (.48, .38, .19), .8, 'papier', 130, .0003), (.048, -.0658, z0 - .070), ar=.0003)
    # le cordon torsadé, puis le fil et sa fiche qui pend dans le vide
    t = np.linspace(0, 1, 900); ax = A.courbe([(-.024, -.108, z0 - .098), (-.026, -.108, z0 - .150), (-.045, -.090, z0 - .250), (-.082, -.060, z0 - .245), (-.090, -.040, z0 - .150), (-.066, -.034, z0 - .112)], 900); a = t * TAU * 44; d = np.gradient(ax, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, [0, 1, .01]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u); k = np.minimum(1, np.minimum(t, 1 - t) * 25)[:, None]; A.tube('cordon', ax + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * .0062 * k, .0017, b, 7)
    f = A.courbe([(.040, -.020, z0 - .112), (.041, -.021, z0 - .170), (.047, -.019, z0 - .300), (.040, -.018, z0 - .440), (.046, -.019, z0 - .560), (.044, -.020, z0 - .640)], 90); A.tube('fil', f, .0022, b, 10)
    A.contour('fiche', rond(.030, .046, .006, 6), .022, b, (.044, -.020, z0 - .664), ar=.004, seg=4); [A.planche('lame', (.016, .0045, .0012), B.laiton_(), (.044 + x, -.020, z0 - .694), (0, PI / 2, 0), .0003, 0, coupes=1) for x in (-.008, -.0025, .003, .0085)]
@asset('potelet-de-file', CAT, 'potelet de file d’attente en laiton terni, tête à sangle ; on ne sait pas qui fait la queue')
def _():
    la = B.laiton_(); n = B.noir(); ro = Q.matiere('velours_bordeaux', (.17, .022, .026), (.10, .012, .015), .85, 'tissu', 160, .0006)
    A.tour('semelle', [(0, 0), (.168, 0), (.172, .003), (.172, .010), (.169, .012)], n, n=96, lis=2); A.tour('socle', [(0, .0125), (.166, .0125), (.168, .016), (.160, .026), (.120, .036), (.060, .046), (.036, .056), (.031, .064), (.0285, .070), (0, .070)], la, n=96, lis=5); A.tour('fut', [(0, .068), (.0252, .068), (.0252, .30), (.0252, .60), (.0252, .872), (0, .872)], la, n=64, lis=2)
    A.tour('bague', [(0, .866), (.0300, .866), (.0315, .868), (.0315, .880), (.0300, .882), (0, .882)], la, n=64, lis=2); A.tour('tete', [(0, .8825), (.0330, .8825), (.0340, .884), (.0340, .944), (.0330, .946), (0, .946)], n, n=64, lis=2); A.tour('chapeau', [(0, .9465), (.0345, .9465), (.0355, .949), (.0330, .957), (.020, .964), (0, .966)], la, n=64, lis=5)
    for k in range(4):
        a = k * PI / 2; c, s = math.cos(a), math.sin(a); A.planche('fente', (.052, .020, .006), n, (c * .0335, s * .0335, .914), (0, PI / 2, a), .0015, 0, coupes=1)
    A.planche('embout', (.056, .024, .012), la, (.0415, 0, .914), (0, PI / 2, 0), .003, 0, coupes=1)
@asset('sangle-de-file', CAT, 'sangle bordeaux tendue entre deux potelets espacés de 2 m, un peu molle')
def _():
    ro = Q.matiere('sangle_bordeaux', (.20, .022, .028), (.11, .012, .016), .78, 'tissu', 190, .0007); L_ = 1.918; n, m_ = 73, 7; x = np.linspace(-L_ / 2, L_ / 2, n); V, r = [], []
    for s in (-1, 1):
        for a in x:
            for b in np.linspace(-1, 1, m_): q = 1 - (2 * a / L_) ** 2; V.append((a, s * .0008 + .010 * b * math.sin(a * 3.1) * q, .914 - .070 * q + b * .024)); r.append((a, b * .024, s))
    f = [((k * n + i) * m_ + j, (k * n + i) * m_ + j + 1, (k * n + i + 1) * m_ + j + 1, (k * n + i + 1) * m_ + j)[::(-1 if k == 0 else 1)] for k in range(2) for i in range(n - 1) for j in range(m_ - 1)]
    for i in range(n - 1):
        for j, o in ((0, 1), (m_ - 1, -1)): a, b = i * m_ + j, (i + 1) * m_ + j; c, d = (n + i) * m_ + j, (n + i + 1) * m_ + j; f.append((a, c, d, b)[::o])
    A.maille('sangle', V, f, ro, repere=np.array(r), angle=60); i = B.laiton_(); [A.planche('agrafe', (.052, .010, .006), i, (s * (L_ / 2 - .002), 0, .914), (0, PI / 2, 0), .0015, 0, coupes=1) for s in (-1, 1)]
def _papier(p):
    from PIL import Image, ImageDraw, ImageFont; W, H = 1448, 2048; im = Image.new('RGB', (W, H), (222, 205, 150)); d = ImageDraw.Draw(im); M = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'; f = lambda s: ImageFont.truetype(M, s); enc, bleu = (70, 62, 52), (48, 52, 104); d.rectangle((70, 70, W - 70, H - 70), outline=enc, width=6); d.text((110, 110), 'BORDEREAU', font=f(120), fill=enc); d.text((110, 250), 'Double carbone · passe-plat', font=f(52), fill=enc); d.line((70, 350, W - 70, 350), fill=enc, width=5)
    for i, (a, b) in enumerate((('Désignation', 'sandwichs au porc'), ('Départ', 'douze'), ('Reçus', 'TREIZE'), ('Heure', '6 h 04'), ('À encaisser', ''), ('À qui', ''))): y = 420 + i * 190; d.text((110, y), a, font=f(50), fill=enc); d.text((560, y - 14), b, font=f(74), fill=bleu); d.line((70, y + 110, W - 70, y + 110), fill=enc, width=3)
    d.text((110, 1610), 'Signature', font=f(50), fill=enc); x = np.linspace(0, 1, 90); P = [(600 + 560 * t, 1740 + 74 * math.sin(t * 23) * (1 - t * .6) + 30 * math.sin(t * 7)) for t in x]; d.line(P, fill=bleu, width=9, joint='curve'); im.save(p)
@asset('bordereau', CAT, 'double carbone du sandwich arrivé trop tôt : treize reçus, 6 h 04 ; coin plié, format A5, à plat')
def _():
    p = '/tmp/bordereau.png'; _papier(p); m = A.peinte('papier_bordereau', p, .82, vieux=.55); W, H = .148, .210; n, k = 30, 42; V, u = [], []
    for j in range(k):
        for i in range(n):
            a, b = i / (n - 1), j / (k - 1); x, y = (a - .5) * W, (b - .5) * H; z = .0012 + .0035 * (abs(a - .5) * 2) ** 3 + .0014 * math.sin(b * 7 + a * 3); q = (x + y) - (W / 2 + H / 2 - .032); z += max(0, q) * .75; V.append((x - max(0, q) * .25, y - max(0, q) * .25, z)); u.append((a, b))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]; o = A.maille('feuille', V, f, m, angle=60); l = o.data.uv_layers.new(name='image'); l.data.foreach_set('uv', np.float32([u[i] for q in f for i in q]).ravel())
