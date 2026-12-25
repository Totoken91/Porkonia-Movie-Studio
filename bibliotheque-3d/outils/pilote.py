"""Le lot pilote : la taverne de Brassefort. python pilote.py dossier_sortie numéro/total [noms]
Tout est à l'échelle des citoyens (1,30 m de haut)."""
import sys, os, math, numpy as np, bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import atelier as A, blend as L, maille as M
from atelier import planche, tour, tube, courbe, corde, sphere, forme, contour, texte, place, bois, metal, uni, pierre, verre, lueur, smin, ellipse, capsule, N, TAU
PI = math.pi; POL = '/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'; LISTE = {}
def asset(nom, cat, quoi, res=2048):
    def d(f): LISTE[nom] = (f, cat, quoi, res); return f
    return d
ficelle = lambda: uni('ficelle', (.42, .30, .17), 0.85, 0.1, 300, 0.0003)
cire = lambda: uni('cire', (.86, .78, .60), 0.42, 0.06, 30, 0.0008, sss=0.8)
chaux = lambda: uni('chaux', (.70, .62, .48), 0.88, 0.08, 26, 0.0030, c2=(.56, .47, .34))
def porcelet(mat, h, pos=(0, 0, 0), rot=(0, 0, 0), faces=2600):
    """Le porc de marche, tel quel, en miniature (figurine, girouette, enseigne)."""
    M.C.pont_porc(1); v, f = M.surface((-.75, -.03, -1.25), (.75, 1.85, 1.68), .022); v, f = M.alleger(v, f, faces, .006); return place(A.maille('porc', L.B(v), f, mat, angle=60), pos, rot, h / 1.754)
def flamme(pos, h=.045): return sphere('flamme', 1, lueur('flamme', (1, .50, .13), 14), pos, n=14, deforme=lambda v: np.stack([v[:, 0] * h * .26 * (1 - .55 * v[:, 2].clip(0)), v[:, 1] * h * .26 * (1 - .55 * v[:, 2].clip(0)), (v[:, 2] + 1) * h * .5], 1))
def bougie(pos, h=.09, r=.014):
    x, y, z = pos; a = np.arange(28) * TAU / 28; tour('bougie', [(0, 0), (r, 0, 'v'), (r * 1.02, h * .5), (r, h - .003), (r * .82, h), (r * .45, h - .004), (0, h - .005)], cire(), pos, n=28, fil=False, deforme=lambda v: v * (1 + .05 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3 + v[:, 2] * 40)[:, None] * [1, 1, 0]))
    for q in (0.4, 2.3, 3.6, 5.2): l = h * A.R.uniform(.3, .8); tube('coulure', [(x + math.cos(q) * r * k, y + math.sin(q) * r * k, z + u) for k, u in ((.85, h - .001), (1.02, h - .006), (1.05, h - l * .5), (1.04, h - l))], [.002, .0026, .0024, .0036], cire(), 8)
    tube('meche', [(x, y, z + h - .006), (x + .001, y, z + h + .004), (x + .003, y, z + h + .010)], .0009, uni('meche', (.03, .02, .02), .9), 6); flamme((x + .002, y, z + h + .004))
def clou(pos, r=.006, rot=(0, 0, 0), mat=None): return tour('clou', [(r, -.001), (r * .95, r * .22), (r * .55, r * .48), (0, r * .55)], mat or metal('fer'), pos, rot, 10, 2)
def image(nom, w, h, fond): return Image.new('RGB', (w, h), fond)
def sauver(im, nom): p = os.path.join(L.TMP, nom + '.png'); im.save(p, compress_level=1); return p
F = lambda t, g='Bold': ImageFont.truetype(POL % g, t)


@asset('table-taverne', 'taverne', 'table de taverne en chêne, tréteaux chevillés')
def _():
    W, H = 1.30, .62; b, f = bois('chene'), bois('fonce'); y = -.345
    for l in (.165, .185, .155, .175): planche('plateau', (W, l - .0025, .042), b, (0, y + l / 2 + .003, H - .021), ar=.005, jeu=.002); y += l
    for s in (-1, 1):
        planche('about', (.70, .075, .044), b, (s * (W / 2 + .034), 0, H - .0215), (0, 0, PI / 2), .005)
        for k in (-.24, -.08, .09, .25): clou((s * (W / 2 - .09), k, H), .0065)
        x = s * .43; e = np.array([(-.09, .05), (-.115, .14), (-.075, .24), (-.05, .34), (-.10, .45), (-.16, .53), (.16, .53), (.10, .45), (.05, .34), (.075, .24), (.115, .14), (.09, .05)]); q = np.r_[courbe(e[:6], 28), courbe(e[6:], 28)]
        contour('joue', q[::-1], .046, b, (x, 0, 0), (0, 0, PI / 2), .004, fil='z'); planche('patin', (.56, .085, .058), b, (x, 0, .029), (0, 0, PI / 2), .010); planche('tete', (.58, .070, .046), b, (x, 0, H - .065), (0, 0, PI / 2), .009)
        planche('clavette', (.10, .020, .022), f, (s * .478, 0, .285), (0, PI / 2 - .10, 0), .004)
    planche('traverse', (1.06, .034, .078), b, (0, 0, .285), ar=.006)
@asset('tabouret', 'taverne', 'tabouret à trois pieds tournés', 1024)
def _():
    b = bois('chene'); H = .345; tour('assise', [(0, 0), (.150, 0, 'v'), (.170, .010), (.172, .022), (.160, .032), (.115, .027), (0, .023)], b, (0, 0, H - .032), n=48, fil=False)
    for i in range(3):
        a = i * TAU / 3 + .5; ca, sa = math.cos(a), math.sin(a); p0, p1 = np.array([ca * .088, sa * .088, H - .024]), np.array([ca * .165, sa * .165, 0]); d = p1 - p0; l = np.linalg.norm(d); th = math.acos(-d[2] / l)
        tour('pied', [(.011, 0), (.0125, .02), (.017, .07), (.0125, .105), (.019, .118), (.0125, .132), (.0165, .19), (.021, .25), (.015, l - .02), (.013, l)], b, p1, (0, 0, 0), 18, 4); o = A.PIECES[-1]; o.data.transform(Matrix.Translation(-Vector(p1))); place(o, (0, 0, 0), (0, -th, 0)); place(o, p1, (0, 0, a))
        a2 = a + TAU / 3; k = .62; tour('barreau', [(.007, 0), (.0115, .05), (.012, .10), (.007, .196)], b, n=14, lis=4); o = A.PIECES[-1]; r = .088 + (.165 - .088) * k; q0, q1 = np.array([ca * r, sa * r, H * (1 - k)]), np.array([math.cos(a2) * r, math.sin(a2) * r, H * (1 - k)]); L_ = np.linalg.norm(q1 - q0); place(o, (0, 0, 0), (0, PI / 2, 0), (1, 1, L_ / .196)); place(o, q0, (0, 0, math.atan2(q1[1] - q0[1], q1[0] - q0[0])))
@asset('banc', 'taverne', 'banc de taverne, assise patinée')
def _():
    b = bois('chene'); planche('assise', (1.24, .255, .038), b, (0, 0, .331), ar=.009, jeu=.002, courbe=lambda p: p - np.c_[np.zeros((len(p), 2)), .0035 * np.cos(p[:, 0] * 2.4) * np.cos(p[:, 1] * 9)])
    for s in (-1, 1):
        t = np.linspace(0, PI, 14); q = np.r_[[(-.115, 0), (-.095, .312), (.095, .312), (.115, 0), (.062, 0)], np.stack([.062 * np.cos(t), .085 * np.sin(t)], 1)[1:-1], [(-.062, 0)]]; contour('flanc', q, .034, b, (s * .47, 0, 0), (0, 0, PI / 2), .004, fil='z'); planche('coin', (.07, .016, .018), bois('fonce'), (s * .497, 0, .20), (PI / 2, PI / 2, 0), .003)
        for k in (-.05, .05): clou((s * .47, k, .3495), .006)
    planche('traverse', (1.05, .028, .062), b, (0, 0, .20), ar=.005)
@asset('comptoir', 'taverne', 'comptoir à panneaux, plateau épais et barre de pied en laiton (modules de 2,40 m)')
def _():
    b, r = bois('chene', cire=.5), bois('rouge', cire=.7); la = metal('laiton'); W = 2.40; H = .80
    for y, l in ((-.215, .205), (-.012, .195), (.185, .192)): planche('plateau', (W, l - .002, .052), b, (0, y, H - .026), ar=.012 if y < -.1 else .005, seg=3)
    planche('corniche', (W - .02, .040, .034), r, (0, -.258, H - .069), ar=.013, seg=3); planche('corniche2', (W - .04, .026, .030), r, (0, -.243, H - .100), ar=.010, seg=3); planche('plinthe', (W - .03, .03, .105), r, (0, -.246, .0525), ar=.007); planche('fond', (W - .06, .02, .66), r, (0, -.205, .43), ar=.002)
    n = 4; p = (W - .05) / n
    for i in range(n + 1): planche('montant', (.58, .034, .072), r, (-W / 2 + .025 + i * p, -.232, .395), (0, PI / 2, 0), .005); place(A.PIECES[-1], rot=(0, 0, 0))
    for i in range(n):
        x = -W / 2 + .025 + (i + .5) * p; w = p - .078
        for z, h in ((.130, .052), (.660, .052)): planche('cadre', (w, .030, h), r, (x, -.232, z), ar=.005)
        for z in (.166, .624): planche('moulure', (w, .012, .013), r, (x, -.240, z), ar=.005)
        for s in (-1, 1): planche('moulure', (.458, .013, .012), r, (x + s * (w / 2 - .007), -.240, .395), (0, PI / 2, 0), .005)
        c = w / 2 - .02; q = [(-c, -.215), (c, -.215), (c, .215), (-c, .215)]; k = .045; v = [(a, 0, z) for a, z in q] + [(a - math.copysign(k, a), -.017, z - math.copysign(k, z)) for a, z in q]; A.maille('panneau', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], r, repere=np.array(v)[:, [2, 0, 1]], angle=5); place(A.PIECES[-1], (x, -.217, .395)); contour('losange', [(0, -.075), (.055, 0), (0, .075), (-.055, 0)], .010, la, (x, -.236, .395), ar=.003)
    for s in (-1, 1): planche('cote', (.70, .42, .024), r, (s * (W / 2 - .035), .0, .39), (0, PI / 2, 0), .004)
    tube('barre', [(-W / 2 + .03, -.345, .125), (W / 2 - .03, -.345, .125)], .017, la, 20)
    for s in (-1, 1): sphere('bout', .026, la, (s * (W / 2 - .025), -.345, .125))
    for x in (-.95, 0, .95): tube('patte', courbe([(x, -.262, .175), (x, -.31, .172), (x, -.345, .150), (x, -.345, .125)], 14), .008, la, 10); tour('platine', [(.026, 0), (.024, .006), (.013, .009), (0, .009)], la, (x, -.261, .175), (PI / 2, 0, 0), 20, 3); tour('anneau', [(.0175, -.013), (.0225, -.010), (.0225, .010), (.0175, .013)], la, (x, -.345, .125), (0, PI / 2, 0), 20, 2)
@asset('tireuse', 'taverne', 'tireuse à bière en laiton, trois becs, poignées de porcelaine et porc doré')
def _():
    la, po = metal('laiton'), uni('porcelaine', (.84, .80, .72), .13, .05, 20, .0001); bo = uni('email-bordeaux', (.20, .012, .028), .16, .06, 30, .0001)
    for s in (-1, 1): tour('colonne', [(0, 0), (.064, 0, 'v'), (.066, .008), (.058, .016), (.036, .024), (.026, .045), (.024, .10), (.030, .165), (.024, .19), (.034, .20, 'v'), (.034, .212), (.022, .22), (.022, .26)], la, (s * .155, 0, 0), n=40)
    tour('traverse', [(0, -.245), (.018, -.243), (.030, -.232), (.040, -.215, 'v'), (.046, -.212), (.046, -.198), (.040, -.195, 'v'), (.041, -.10), (.041, .10), (.040, .195, 'v'), (.046, .198), (.046, .212), (.040, .215, 'v'), (.030, .232), (.018, .243), (0, .245)], la, (0, 0, .285), (0, PI / 2, 0), 40, 4)
    for x in (-.155, 0, .155):
        tour('rosace', [(.025, 0), (.025, .010), (.016, .015), (.015, .040)], la, (x, -.036, .285), (PI / 2, 0, 0), 24, 3); tube('bec', courbe([(x, -.070, .285), (x, -.112, .284), (x, -.138, .272), (x, -.144, .245), (x, -.144, .205)], 26), np.interp(np.linspace(0, 1, 26), [0, .5, .8, 1], [.0135, .013, .011, .0085]), la, 16); tour('corps', [(.0165, -.020), (.0195, -.012), (.0195, .014), (.012, .022), (.0085, .034)], la, (x, -.096, .287), n=24, lis=3)
        tour('poignee', [(.007, 0), (.0085, .010), (.0105, .025), (.0165, .055), (.019, .085), (.0165, .108), (.009, .120), (0, .1225)], po, (x, -.096, .319), (.16, 0, 0), 24, 4); tour('bague', [(.0095, .008), (.0115, .011), (.0095, .015)], la, (x, -.096, .319), (.16, 0, 0), 20, 2); sphere('bouton', .0065, la, (x, -.0965 - .0205, .319 + .121), n=12)
    tour('socle', [(0, 0), (.040, 0, 'v'), (.043, .010), (.030, .018), (.027, .034), (.050, .044, 'v'), (.050, .050), (0, .050)], la, (0, 0, .322), n=32); tour('fut', [(.018, .045), (.013, .060), (.013, .100), (.020, .112), (.048, .118, 'v'), (.050, .124), (.047, .128, 'v'), (0, .128)], la, (0, 0, .322), n=32); porcelet(metal('or'), .135, (0, .008, .450)); None
    planche('ecu', (.17, .012, .070), bo, (0, -.022, .118), ar=.005); planche('ecu2', (.186, .010, .086), la, (0, -.017, .118), ar=.004); texte('douzi', 'DOUZI', .034, .004, metal('or'), (0, -.0295, .101), ar=.0008)
    for s in (-1, 1): planche('lien', (.085, .012, .016), la, (s * .115, -.012, .118), ar=.003)
    planche('bac', (.46, .165, .014), la, (0, -.125, .007), ar=.004)
    for s in (-1, 1): planche('rebord', (.46, .010, .026), la, (0, -.125 + s * .080, .013), ar=.003); planche('rebord', (.165, .010, .026), la, (s * .228, -.125, .013), (0, 0, PI / 2), .003)
    for i in range(24): tube('grille', [(-.215 + i * .0187, -.20, .0235), (-.215 + i * .0187, -.05, .0235)], .0022, metal('acier'), 6)


def fut(pos=(0, 0, 0), rot=(0, 0, 0), H=.78, R0=.235, R1=.30):
    b, fe = bois('chene'), metal('fer', rouille=.8); deb = len(A.PIECES); n = 18; r_ = lambda z: R0 + (R1 - R0) * (1 - (2 * z / H - 1) ** 2)
    for i in range(n):
        a0, a1 = i * TAU / n + .006, (i + 1) * TAU / n - .006; zs = np.linspace(0, H, 13); an = [a0, a0 + .025, (a0 + a1) / 2, a1 - .025, a1]; v, rp = [], []
        for z in zs:
            for a in an: q = r_(z) - (.0035 if a in (a0, a1) else 0); v.append((q * math.cos(a), q * math.sin(a), z)); rp.append((z, a * R1, q))
            for a in (a1, a0): q = r_(z) - .026; v.append((q * math.cos(a), q * math.sin(a), z)); rp.append((z, a * R1, q))
        k = 7; f = [(j * k + c, j * k + (c + 1) % k, (j + 1) * k + (c + 1) % k, (j + 1) * k + c) for j in range(12) for c in range(k)] + [tuple(range(k))[::-1], tuple(12 * k + c for c in range(k))]; A.maille('douve', v, f, b, repere=rp, angle=40)
    for z, s in ((.028, -1), (H - .028, 1)):
        q = r_(z) - .024; w = [-q, -.62 * q, -.2 * q, .22 * q, .60 * q, q]
        for u0, u1 in zip(w, w[1:]): t = np.linspace(u0 + .0012, u1 - .0012, 7); h = np.sqrt(np.maximum(q * q - t * t, 1e-6)); contour('fond', np.r_[np.stack([t, -h], 1), np.stack([t, h], 1)[::-1]], .016, b, (0, 0, 0), ar=.0015, fil='z'); o = A.PIECES[-1]; o.data.transform(Matrix.Rotation(PI / 2, 4, 'X')); place(o, (0, 0, z))
    for z in (.035, .135, .255, H - .255, H - .135, H - .035):
        w = .017; rr = lambda q: r_(q) + .0005; a = np.arange(49) * TAU / 48; v = [];
        for da in a[:-1]:
            for dz, dr in ((-w, 0), (-w * .9, .0035), (w * .9, .0035), (w, 0)): v.append(((rr(z + dz) + dr) * math.cos(da), (rr(z + dz) + dr) * math.sin(da), z + dz))
        A.maille('cercle', v, [(i * 4 + c, ((i + 1) % 48) * 4 + c, ((i + 1) % 48) * 4 + c + 1, i * 4 + c + 1) for i in range(48) for c in range(3)], fe, angle=30)
        for dz in (-.007, .007): clou(((rr(z) + .003) * math.cos(.4), (rr(z) + .003) * math.sin(.4), z + dz), .005, (0, PI / 2, .4))
    tour('bonde', [(.026, 0), (.024, .012), (.019, .018), (0, .019)], bois('clair'), (R1 * math.cos(-PI / 2) , -R1 + .004, H / 2), (PI / 2, 0, 0), 20, 3)
    for o in A.PIECES[deb:]: place(o, pos, rot)
@asset('tonneau', 'taverne', 'tonneau debout, douves de chêne et cercles de fer')
def _(): fut()
@asset('tonneau-en-perce', 'taverne', 'tonneau couché sur son chantier, robinet de laiton')
def _():
    fut((0, .39, .375), (PI / 2, 0, 0)); b, la = bois('fonce'), metal('laiton')
    for y in (-.21, .21):
        t = np.linspace(-.9, .9, 14); q = np.r_[[(-.30, 0), (-.30, .165)], np.stack([.283 * np.sin(t), .375 - .283 * np.cos(t)], 1), [(.30, .165), (.30, 0)]]; contour('berceau', q[::-1], .06, b, (0, y, 0), ar=.005)
    for x in (-.22, .22): planche('longeron', (.62, .055, .05), b, (x, 0, .055), (0, 0, PI / 2), .006)
    y = -.375; z = .205; tour('nez', [(.021, 0), (.021, .010), (.013, .016), (.0125, .06), (.017, .066), (.017, .086), (.0125, .092), (.0115, .115)], la, (0, y + .012, z), (PI / 2, 0, 0), 24, 3); tube('bec', courbe([(0, y - .095, z), (0, y - .118, z - .003), (0, y - .128, z - .020), (0, y - .128, z - .050)], 16), np.linspace(.0115, .0085, 16), la, 16); tour('cle', [(.010, 0), (.0075, .012), (.0075, .034), (.010, .040)], la, (0, y - .063, z + .010), n=18, lis=3); planche('papillon', (.062, .008, .017), la, (0, y - .063, z + .055), ar=.0035)
@asset('lanterne', 'taverne', 'lanterne de fer forgé, quatre vitres, une bougie dedans')
def _():
    fe = metal('fer', martele=.35); r = .062
    tour('base', [(0, 0), (.085, 0, 'v'), (.088, .006), (.076, .014), (.070, .020, 'v'), (0, .020)], fe, n=4, lis=3, rot=(0, 0, PI / 4), angle=25); tour('toit', [(.095, 0, 'v'), (.097, .006), (.060, .036), (.030, .058), (.026, .070, 'v'), (.036, .072), (.034, .080), (.012, .092), (0, .094)], fe, (0, 0, .190), (0, 0, PI / 4), 4, 4, angle=25)
    for i in range(4):
        a = i * PI / 2 + PI / 4; x, y = math.cos(a) * .078, math.sin(a) * .078; planche('montant', (.176, .0085, .0085), fe, (x, y, .105), (0, PI / 2, a), .0015, seg=1); sphere('bouton', .0075, fe, (math.cos(a) * .094, math.sin(a) * .094, .194), n=10)
        b = i * PI / 2; c, s = math.cos(b), math.sin(b); g = planche('vitre', (.104, .0022, .160), verre('verre-lanterne', (.98, .95, .86), .06), (0, -.0545, .104), ar=.0004, jeu=0, coupes=1, seg=1); place(g, rot=(0, 0, b))
        for u in (-1, 1): place(tube('croisillon', [(-u * .050, -.0585, .028), (u * .050, -.0585, .182)], .0021, fe, 6), rot=(0, 0, b))
    tube('anneau', [(math.cos(t) * .026, 0, .305 + math.sin(t) * .026) for t in np.linspace(0, TAU, 28, endpoint=False)], .0038, fe, 10, True); tour('coupelle', [(0, 0), (.030, 0), (.032, .007), (.027, .005), (0, .004)], metal('laiton'), (0, 0, .020), n=24, lis=3); bougie((0, 0, .024), .082, .0145)


def chair_jambon():      # la couenne dorée, quadrillée de ficelle, plus sombre vers le jarret
    m = N('jambon'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 16, 6, .62); f = m.bruit(p, 95, 5, .7); col = m.rampe(m.math('MULTIPLY_ADD', z, .75, m.math('MULTIPLY_ADD', f, .3, -.06)), [(.22, (.085, .018, .008)), (.45, (.27, .070, .022)), (.62, (.43, .155, .050)), (.85, (.62, .33, .14))]); g = m.seuil(s.outputs[2], .10, .22); col = m.mix(m.math('MULTIPLY', g, .7), col, (.075, .017, .008)); col = m.mix(m.math('MULTIPLY', m.creux(.02), .6), col, (.05, .012, .006)); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 48.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']; h = m.math('ADD', z, m.math('ADD', m.math('MULTIPLY', f, .5), m.math('MULTIPLY', m.seuil(v, 0, .16), .22))); return m.fin(col, m.math('MULTIPLY_ADD', f, .3, .20), 0, m.relief(h, .0030, .8), sss=.35)
def corps_jambon(p): c = p.copy(); c[:, 0] += .05 * np.sin(c[:, 2] * 7); d = smin(ellipse(c, (0, 0, -.045), (.112, .080, .165)), ellipse(c, (.018, 0, .055), (.074, .062, .13)), .05); d = smin(d, capsule(c, (.015, 0, .12), (-.01, 0, .245), .034, .0235), .05); return smin(d, ellipse(c, (-.01, 0, .262), (.031, .028, .026)), .02)
@asset('jambon', 'charcuterie', 'jambon entier pendu à sa corde', 2048)
def _():
    forme('jambon', corps_jambon, (-.16, -.12, -.24), (.16, .12, .32), .0075, chair_jambon(), 7000); fi = ficelle(); z0 = .222
    for k in range(3): z = z0 + k * .0085; corde('tour', [(-.008 + .0315 * math.cos(t) - .05 * math.sin(z * 7) * 1.0, .0300 * math.sin(t), z) for t in np.linspace(0, TAU, 26)], .0034, fi, 2)
    x = -.008 - .05 * math.sin(.24 * 7); corde('corde', courbe([(x + .03, 0, .235), (x + .036, 0, .29), (x + .012, 0, .36), (0, 0, .43), (0, 0, .50)], 40), .0042, fi); tube('boucle', courbe([(0, 0, .49), (-.013, 0, .515), (0, 0, .54), (.013, 0, .515), (0, 0, .49)], 24), .0036, fi, 8)
    for i in range(5):      # le filet : quatre tours de ficelle et deux croisées
        z = -.17 + i * .055; t = np.linspace(0, TAU, 36, endpoint=False); d = np.stack([np.cos(t), np.sin(t), 0 * t], 1); c = np.array([-.05 * math.sin(z * 7), 0, z]); lo, hi = np.zeros(36), np.full(36, .2)
        for _k in range(22): mi = (lo + hi) / 2; s = corps_jambon(c + d * mi[:, None]) < 0; lo, hi = np.where(s, mi, lo), np.where(s, hi, mi)
        tube('filet', c + d * (lo[:, None] + .0004), .0019, fi, 6, True)
def chair_saucisse(c=(.36, .070, .028), c2=(.20, .030, .014)):
    m = N('saucisse'); p = m.rep(); z = m.bruit(p, 30, 5, .6); f = m.bruit(p, 210, 3, .6); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 130.0}, feature='F1').outputs['Distance']; g = m.math('SUBTRACT', 1.0, m.seuil(v, .18, .34)); g = m.math('MULTIPLY', g, m.seuil(z, .40, .62)); col = m.mix(m.seuil(z, .32, .70), c, c2); col = m.mix(m.math('MULTIPLY', g, .55), col, (.66, .33, .20)); col = m.mix(m.math('MULTIPLY', m.creux(.012), .6), col, (.05, .010, .005)); return m.fin(col, m.math('MULTIPLY_ADD', f, .2, .16), 0, m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .3)), .0014, .6), sss=.45)
def saucisse(a, b, r, fleche, mat, n=16):
    """Une saucisse entre deux points, courbée vers le bas, les bouts pincés."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 17); P = a + (b - a) * t[:, None] + np.array([0, 0, -1.]) * (fleche * 4 * t * (1 - t))[:, None]; q = np.abs(2 * t - 1); rr = r * np.sqrt(np.clip(1 - q ** 7, .012, 1)); return tube('saucisse', P, rr, mat, n, angle=80)
@asset('chapelet-saucisses', 'charcuterie', 'chapelet de neuf saucisses, à pendre (1,20 m)')
def _():
    n = 9; X = np.linspace(-.60, .60, n + 1); Z = -.24 * (1 - (X / .60) ** 2); m = chair_saucisse(); fi = ficelle()
    for i in range(n):
        a, b = np.array([X[i], 0, Z[i]]), np.array([X[i + 1], 0, Z[i + 1]]); d = (b - a) / np.linalg.norm(b - a); saucisse(a + d * .004, b - d * .004, .0205 + .0012 * math.sin(i * 2.3), .010, m)
        if i: tube('noeud', [a + np.array([.004 * math.cos(t) * .3, .0062 * math.sin(t), .0062 * math.cos(t)]) for t in np.linspace(0, TAU, 14, endpoint=False)], .0022, fi, 6, True); tube('brin', [a, a + [.004, -.005, -.014], a + [.002, -.008, -.026]], .0011, fi, 5)
    for s, i in ((-1, 0), (1, n)): corde('bout', [(X[i], 0, Z[i]), (X[i] + s * .012, 0, .035), (X[i] + s * .014, 0, .085)], .0022, fi, 2); tube('oeil', [(X[i] + s * .014 + .009 * math.cos(t), 0, .093 + .009 * math.sin(t)) for t in np.linspace(0, TAU, 16, endpoint=False)], .0021, fi, 6, True)
def peau_saucisson():
    m = N('saucisson'); p = m.rep(); z = m.bruit(p, 26, 7, .68); f = m.bruit(p, 150, 4, .7); col = m.mix(m.seuil(z, .38, .60), (.20, .052, .030), (.70, .63, .53)); col = m.mix(m.math('MULTIPLY', m.creux(.01), .55), col, (.10, .03, .02)); return m.fin(col, .82, 0, m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .5)), .0022, .9), sss=.1)
def tranche_saucisson():
    m = N('coupe'); p = m.rep(); v = m.n('ShaderNodeTexVoronoi', {'Vector': m.n('ShaderNodeVectorMath', {0: p, 1: m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 120.0}).outputs[1]}, operation='ADD').outputs[0], 'Scale': 1.0}, feature='F1'); q = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 210.0, 'Randomness': 1.0}, feature='F1').outputs['Distance']; m.t.nodes.remove(v.id_data.nodes[v.name]); z = m.bruit(p, 230, 3, .6); g = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z, .5, q), .50, .60)); s = m.n('ShaderNodeSeparateXYZ', {0: p}); r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', s.outputs[0], s.outputs[0]), m.math('MULTIPLY', s.outputs[1], s.outputs[1]))); col = m.mix(m.seuil(z, .3, .7), (.30, .028, .026), (.42, .060, .045)); col = m.mix(g, col, (.80, .58, .47)); col = m.mix(m.seuil(r, .0245, .0262), col, (.50, .40, .30)); return m.fin(col, .30, 0, m.relief(g, .0006, .7), sss=.5)
def saucisson_entier(L_=.24, pos=(0, 0, 0), rot=(0, 0, 0), coupe=False):
    deb = len(A.PIECES); t = np.linspace(-1, 1, 25); rr = .027 * np.sqrt(np.clip(1 - np.abs(t) ** 5, .03, 1)) * (1 + .035 * np.sin(t * 9)); P = np.stack([t * L_ / 2, .004 * np.sin(t * 2.2), .027 + 0 * t], 1); k = 16 if coupe else 25; tube('saucisson', P[:k], rr[:k], peau_saucisson(), 22, angle=70); fi = ficelle()
    for u in np.linspace(-.82, .82, 7):
        if coupe and u > P[k - 1, 0] / (L_ / 2) - .03: continue
        x = u * L_ / 2; r = np.interp(u, t, rr); tube('lien', [(x, .004 * math.sin(u * 2.2) + (r + .0006) * math.cos(a), .027 + (r + .0006) * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .0011, fi, 5, True)
    for a in np.arange(4) * TAU / 4 + .4: q = np.arange(1, k - 1); tube('fil', [(P[i, 0], P[i, 1] + (rr[i] + .0008) * math.cos(a), P[i, 2] + (rr[i] + .0008) * math.sin(a)) for i in q], .0010, fi, 5)
    if coupe: x, y, z = P[k - 1]; tour('coupe', [(0, 0), (rr[k - 1] * .985, 0)], tranche_saucisson(), (x + .0006, y, z), (0, PI / 2, 0), 28, 6, fil=False, alea=.5)
    corde('attache', courbe([(-L_ / 2, 0, .027), (-L_ / 2 - .02, .004, .020), (-L_ / 2 - .042, -.006, .003), (-L_ / 2 - .055, .008, .003)], 18), .0017, fi, 2)
    for o in A.PIECES[deb:]: place(o, pos, rot)
@asset('saucisson', 'charcuterie', 'saucisson sec, fleur blanche et filet de ficelle', 1024)
def _(): saucisson_entier()
def rondelle(pos, rot, r=.0265, e=.0042): tour('tranche', [(0, 0), (r, 0, 'v'), (r, e, 'v'), (0, e)], tranche_saucisson(), pos, rot, 24, 4, fil=False, alea=.5)
def cornichon(pos, a, l=.034): t = np.linspace(-1, 1, 11); tube('cornichon', np.stack([t * l / 2 * math.cos(a), t * l / 2 * math.sin(a), .006 + .004 * t * t], 1) + np.array(pos), .0066 * np.sqrt(np.clip(1 - t ** 4, .05, 1)) * (1 + .06 * np.sin(t * 14)), uni('cornichon', (.115, .15, .022), .28, .1, 260, .0010, sss=.4, c2=(.06, .09, .012)), 12, angle=80)
def pli_jambon(pos, a, k=0):
    n, m_ = 26, 9; u, w = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m_)); th = 1.15 * u; r = .050 + .020 * np.sin(u * 5 + k); x = u * .040 + .006 * np.sin(w * 6 + k); y = (w - .5) * .058 + .006 * np.sin(u * 7 + k); z = .004 + .017 * np.abs(np.sin(u * 5.2 + k)) * (.6 + .4 * w); v = np.stack([x, y, z], -1).reshape(-1, 3); v = np.r_[v, v - [0, 0, .0014]]; q = n * m_; f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n - 1)]; g = [tuple(c + q for c in x[::-1]) for x in f]; b = [j * n for j in range(m_)]; bo = [*range(n), *[j * n + n - 1 for j in range(1, m_)], *[(m_ - 1) * n + i for i in range(n - 2, -1, -1)], *[j * n for j in range(m_ - 2, 0, -1)]]; f += g + [(bo[i], bo[i] + q, bo[(i + 1) % len(bo)] + q, bo[(i + 1) % len(bo)]) for i in range(len(bo))]
    m = N('tranche-jambon') if 'tj' not in A._M else None
    if m:
        s = m.n('ShaderNodeSeparateXYZ', {0: m.rep()}); z_ = m.bruit(m.rep((1, .35, 1)), 90, 5, .6); gr = m.seuil(m.math('MULTIPLY_ADD', z_, .012, s.outputs[1]), .024, .027); col = m.mix(m.seuil(z_, .35, .68), (.58, .125, .095), (.78, .30, .23)); A._M['tj'] = m.fin(m.mix(gr, col, (.90, .78, .64)), .30, 0, m.relief(z_, .0008, .5), sss=.6)
    A.maille('jambon', v, f, A._M['tj'], repere=v, alea=0.5, angle=70); place(A.PIECES[-1], pos, (0, 0, a))
def couteau(pos, rot):
    deb = len(A.PIECES); q = np.r_[[(0, -.012), (.115, -.012)], courbe([(.115, -.012), (.145, -.005), (.158, .008)], 8)[1:], courbe([(.158, .008), (.12, .0105), (0, .010)], 8)[1:]]; contour('lame', q, .0018, metal('acier'), ar=.0006, seg=1); planche('manche', (.098, .018, .024), bois('fonce', cire=.6), (-.052, 0, 0), ar=.0075, seg=3); planche('garde', (.010, .021, .027), metal('laiton'), (-.001, 0, 0), ar=.003)
    for x in (-.025, -.05, -.075): [clou((x, s * .0090, 0), .0036, (s * -PI / 2 + (PI if s > 0 else 0) * 0, 0, 0), metal('laiton')) for s in (1,)]; clou((x, -.0090, 0), .0036, (PI / 2, 0, 0), metal('laiton'))
    for o in A.PIECES[deb:]: place(o, pos, rot)
@asset('planche-charcuterie', 'charcuterie', "planche d'olivier garnie : saucisson, jambon, cornichons, moutarde, couteau")
def _():
    t = np.linspace(0, TAU, 60, endpoint=False); q = [(.20 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .62, .115 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .62) for a in t]; o = contour('planche', q, .020, bois('olivier', cire=.4), ar=.005); rm = Matrix.Rotation(PI / 2, 4, 'X'); o.data.transform(rm); place(o, (0, 0, .010)); h = [(.018 * math.cos(a), .018 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)]; o = contour('manche', [(-.040, -.034), (.02, -.026), (.075, -.030), (.100, -.018), (.106, 0), (.100, .018), (.075, .030), (.02, .026), (-.040, .034)], .0196, bois('olivier', cire=.4), ar=.004, trous=[[(x * .62 + .075, y * .62) for x, y in h]]); o.data.transform(rm); place(o, (.225, 0, .010))
    z = .020; saucisson_entier(.20, (-.085, .062, z), (0, 0, .10), True)
    for i in range(8): rondelle((.022 + i * .0125, .052 - .004 * i + .002 * math.sin(i * 3), z + .0045 + .0012 * i * 0), (0, .20 + .045 * (i % 3), -.25), .0262)
    for i, (x, y, a) in enumerate(((-.135, -.030, .3), (-.090, -.050, -.2), (-.110, -.005, 1.2), (-.055, -.022, .7))): pli_jambon((x, y, z + (.006 if i == 2 else 0)), a, i * 1.7)
    for x, y, a in ((.105, .000, .4), (.118, .017, 1.3), (.092, -.018, -.5), (.127, -.010, 2.0), (.112, .006, 2.6)): cornichon((x, y, z + (.011 if a > 2.3 else 0)), a)
    tour('bol', [(0, 0), (.021, 0), (.023, .003), (.031, .016), (.034, .029), (.0325, .030), (.029, .017), (.018, .006), (0, .005)], uni('gres', (.36, .27, .18), .30, .1, 70, .0004, c2=(.24, .16, .10)), (.040, -.052, z), n=32, lis=4); sphere('moutarde', (.0285, .0285, .007), uni('moutarde', (.62, .36, .035), .35, .1, 260, .0014, sss=.3, c2=(.42, .20, .02)), (.040, -.052, z + .019), n=20)
    couteau((-.010, -.098, z + .0135 * 0 + .010), (-PI / 2 + .02, 0, .06))
@asset('choucroute-royale', 'charcuterie', 'grand plat de choucroute, saucisses, jambonneau, lard et pommes de terre')
def _():
    tour('plat', [(0, 0), (.105, 0, 'v'), (.110, .004), (.150, .020), (.182, .030), (.186, .034), (.180, .036), (.146, .027), (.108, .010), (0, .009)], uni('faience', (.80, .76, .67), .14, .05, 20, .0002), n=64, lis=5, deforme=lambda v: v * [1.18, .86, 1], fil=False); fl = uni('lisere', (.15, .02, .035), .16, .04, 20, .0001); a = np.linspace(0, TAU, 80, endpoint=False); tube('lisere', np.stack([.1825 * 1.18 * np.cos(a), .1825 * .86 * np.sin(a), 0 * a + .0353], 1), .0019, fl, 8, True)
    ch = uni('chou', (.90, .76, .50), .24, .05, 120, .0004, sss=.5, c2=(.82, .64, .36)); sphere('lit', (.142, .100, .046), ch, (0, 0, .012), n=40, deforme=lambda v: v * (1 + .06 * np.sin(v @ [70, 20, 40]) * np.cos(v @ [10, 80, 30]))[:, None]); g = np.random.default_rng(5)
    for i in range(430):      # les lanières de chou : longues, fines, bouclées
        u = g.uniform(0, TAU); k = g.uniform(.02, 1) ** .55; d = g.uniform(0, TAU); l = g.uniform(.05, .095); s = np.linspace(-.5, .5, 11); w = np.cumsum(g.normal(0, .42, 11)) + g.uniform(-2.2, 2.2) * s; x = k * .128 * math.cos(u) + np.cumsum(np.cos(d + w)) * l / 11; y = k * .088 * math.sin(u) + np.cumsum(np.sin(d + w)) * l / 11; q = np.sqrt((x / .152) ** 2 + (y / .110) ** 2); c = np.minimum(1, 1 / np.maximum(q, 1e-6)); x, y = x * c, y * c; q = np.minimum(q, 1); z = .014 + .046 * np.sqrt(1 - .98 * q * q) + g.uniform(-.001, .008) + .004 * np.sin(s * 17 + i); tube('brin', np.stack([x, y, np.maximum(z, .013)], 1), 1, ch, section=[(.0017, 0), (0, .0008), (-.0017, 0), (0, -.0008)], angle=80, tors=g.uniform(-2, 2))
    m, cl = chair_saucisse(), None
    for x, y, r in ((-.075, -.030, .5), (-.052, -.050, .35), (.010, -.062, .1)): c, s = math.cos(r) * .062, math.sin(r) * .062; saucisse((x - c, y - s, .066), (x + c, y + s, .066), .0145, -.006, m)
    A._M.clear(); m2 = chair_saucisse((.62, .33, .20), (.48, .21, .12)); m2.name = 'francfort'
    for x, y, r in ((.080, -.040, -.4), (.094, -.018, -.55)): c, s = math.cos(r) * .058, math.sin(r) * .058; saucisse((x - c, y - s, .062), (x + c, y + s, .056), .0118, -.010, m2)
    j = forme('jambonneau', lambda p: smin(ellipse(p, (0, 0, 0), (.062, .046, .042)), capsule(p, (.03, 0, .008), (.088, 0, .022), .020, .015), .03), (-.08, -.06, -.06), (.12, .06, .06), .0045, chair_jambon(), 2600); place(j, (-.010, .030, .080), (0, -.1, .3)); tube('os', [(.075, .056, .100), (.098, .063, .107), (.112, .068, .110)], [.0075, .007, .0095], uni('os', (.80, .70, .54), .45, .08, 60, .0008), 12, angle=70)
    pt = uni('patate', (.76, .54, .20), .42, .1, 50, .0016, sss=.5, c2=(.66, .42, .13))
    for x, y, r in ((-.112, .026, .026), (-.082, .056, .024), (.098, .036, .027), (.070, .058, .023), (.128, .010, .021)): sphere('patate', (r * 1.2, r * .95, r * .85), pt, (x, y, .052), (.2, .1, x * 30), 16)
    la = N('lard'); s = la.n('ShaderNodeSeparateXYZ', {0: la.rep()}); z = la.bruit(la.rep((.4, 1, 1)), 70, 4, .6); w = la.math('SINE', la.math('MULTIPLY_ADD', s.outputs[2], 330.0, la.math('MULTIPLY', z, 5.0))); col = la.mix(la.seuil(w, -.25, .25), (.50, .095, .065), (.86, .70, .55)); la = la.fin(col, .28, 0, la.relief(z, .0010, .6), sss=.6)
    for x, y, r in ((.036, .010, .9), (.060, .000, 1.0)): planche('lard', (.078, .009, .034), la, (x, y, .082), (-.5, .1, r), .003, .001)
    pe = uni('persil', (.055, .13, .018), .5, .1, 200, .0006, c2=(.03, .08, .01))
    for i in range(26): u = g.uniform(0, TAU); k = g.uniform(0, .03); sphere('persil', (.0035, .0028, .0010), pe, (-.03 + k * math.cos(u), -.018 + k * math.sin(u), .070 + g.uniform(0, .006)), tuple(g.uniform(-.8, .8, 3)), 6)
@asset('miche', 'charcuterie', 'miche de campagne farinée, grignée en croix', 1024)
def _():
    m = N('croute'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 18, 7, .66); f = m.bruit(p, 130, 4, .7); ab = lambda k: m.math('ABSOLUTE', m.math('ADD', s.outputs[k], m.math('MULTIPLY_ADD', z, .010, -.005))); e = m.math('MINIMUM', ab(0), ab(1)); gr = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(e, .007, .013)), m.seuil(s.outputs[2], .045, .062)); col = m.rampe(z, [(.28, (.105, .034, .010)), (.48, (.30, .125, .038)), (.68, (.50, .26, .095))]); fa = m.math('MULTIPLY', m.seuil(f, .40, .60), m.seuil(s.outputs[2], .025, .085)); col = m.mix(m.math('MULTIPLY', fa, .75), col, (.80, .72, .58)); col = m.mix(gr, col, m.mix(f, (.55, .30, .11), (.78, .56, .30))); m = m.fin(col, .75, 0, m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .6)), .0045, .9), sss=.15)
    def d(p): r = np.linalg.norm(p[:, :2], axis=1); b = ellipse(p, (0, 0, .032), (.130, .122, .066)); b = -smin(-b, -(-p[:, 2]), .02); e = np.minimum(np.abs(p[:, 0]), np.abs(p[:, 1])) + .02 * (r > .098) * (r - .098) * 50; return b + .011 * np.exp(-(e / .008) ** 2) * (p[:, 2] > .035) - .0045 * np.exp(-((e - .014) / .007) ** 2) * (p[:, 2] > .035)
    forme('miche', d, (-.15, -.15, -.01), (.15, .15, .12), .0048, m, 6500, 80)
@asset('fromage', 'charcuterie', 'meule de fromage entamée, un quartier à côté')
def _():
    m = N('fromage'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 30, 6, .65); f = m.bruit(p, 160, 4, .7); r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', s.outputs[0], s.outputs[0]), m.math('MULTIPLY', s.outputs[1], s.outputs[1]))); q = m.math('MAXIMUM', m.math('MULTIPLY_ADD', r, 1.0, -.1555), m.math('MULTIPLY_ADD', m.math('ABSOLUTE', m.math('SUBTRACT', s.outputs[2], .045)), 1.0, -.0400)); c = m.seuil(q, 0.0, .0014); pa = m.mix(m.seuil(z, .3, .7), (.82, .56, .20), (.88, .66, .30)); pa = m.mix(m.seuil(q, -.010, 0), pa, (.62, .36, .11)); cr = m.mix(m.seuil(z, .36, .66), (.22, .105, .038), (.46, .28, .125)); ru = m.math('MULTIPLY_ADD', c, .42, .36); h = m.math('MULTIPLY', m.math('ADD', z, m.math('MULTIPLY', f, .5)), m.math('MULTIPLY_ADD', c, .9, .12)); m = m.fin(m.mix(c, pa, cr), ru, 0, m.relief(h, .0034, .9), sss=.4)
    g = np.random.default_rng(3); T = [(a, g.uniform(.03, .135), g.uniform(.02, .07), g.uniform(.0045, .0115)) for a in g.uniform(-.2, 1.05, 34)]; T = np.array([(q * math.cos(a), q * math.sin(a), z, r) for a, q, z, r in T])
    def base(p): r = np.linalg.norm(p[:, :2], axis=1); q = np.stack([r - .150, np.abs(p[:, 2] - .045) - .037], 1); d = np.minimum(q.max(1), 0) + np.linalg.norm(np.maximum(q, 0), axis=1) - .008; return np.maximum(d, -np.min(np.linalg.norm(p[:, None] - T[None, :, :3], axis=2) - T[None, :, 3], 1))
    a0, a1 = -.02, .82; coin = lambda p, a0, a1: np.maximum(-(p[:, 1] * math.cos(a0) - p[:, 0] * math.sin(a0)), p[:, 1] * math.cos(a1) - p[:, 0] * math.sin(a1))      # dans le quartier : négatif
    forme('meule', lambda p: np.maximum(base(p), -coin(p, a0, a1)), (-.17, -.17, -.005), (.17, .17, .095), .0042, m, 9000, 32); q = forme('quartier', lambda p: np.maximum(base(p), coin(p, a0 + .02, a1 - .02)), (-.02, -.02, -.005), (.17, .17, .095), .0042, m, 4500, 32)
    for o in A.PIECES: r_ = o.data.attributes['repere']; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); r_.data.foreach_set('vector', v)
    place(q, (.095, -.135, 0), (0, 0, -.55))


def etiquette(nom, l1, l2, l3, c=(238, 226, 196), e=(110, 16, 34)):
    im = image(nom, 1200, 780, c); d = ImageDraw.Draw(im); d.rectangle((26, 26, 1174, 754), outline=e, width=12); d.rectangle((50, 50, 1150, 730), outline=(176, 132, 52), width=5); d.text((600, 185), l1, font=F(84, 'SemiBold'), fill=e, anchor='mm'); d.rectangle((90, 275, 1110, 505), fill=e)
    s = 170
    while F(s).getlength(l2) > 960: s -= 4
    d.text((600, 392), l2, font=F(s), fill=(236, 200, 110), anchor='mm'); d.text((600, 612), l3, font=F(66, 'SemiBold'), fill=(70, 42, 26), anchor='mm'); return sauver(im, nom)
def bouteille(vc, liquide, txt, niveau, k=1.0, cirec=(.25, .012, .02)):
    r, H = .036 * k, .235; ex = [(0, .006), (r * .55, .004), (r * .93, 0, 'v'), (r, .008), (r, .120), (r * .97, .134), (r * .62, .160), (r * .40, .180), (r * .37, .218), (r * .46, .221, 'v'), (r * .46, .233, 'v'), (r * .27, H, 'v')]; e = .0026; i = [(r * .27, .20, 'v'), (r * .27, .182), (r * .52, .157), (r * .92, .130), (r - e, .116), (r - e, .012), (r * .75, .009), (0, .013)]
    tour('verre', ex + i, verre('verre-bouteille', vc, .025), n=40, lis=4, angle=50); z = niveau; tour('liquide', [(0, .0125), (r * .75, .0085), (r - e + .0002, .012), (r - e + .0002, min(z, .116), 'v')] + ([(r * .92, .130), (r * .60, z, 'v')] if z > .131 else []) + [(0, z if z > .131 else min(z, .116))], L_liq(liquide), n=40, lis=3, angle=50)
    tour('bouchon', [(0, .205), (r * .265, .205), (r * .27, .238), (r * .30, .239, 'v'), (r * .30, .250), (0, .251)], uni('liege', (.42, .25, .115), .8, .1, 160, .0014, c2=(.26, .135, .055)), n=20, lis=2); tour('cire', [(r * .475, .214), (r * .49, .221), (r * .48, .235), (r * .33, .2385), (r * .29, .238)], uni('cachet', cirec, .22, .08, 40, .0008), n=28, lis=3)
    n = 26; a = np.linspace(-1.15, 1.15, n); v = [((r + .0005) * math.sin(x), -(r + .0005) * math.cos(x), z_) for z_ in (.034, .098) for x in a]; o = A.maille('etiquette', v, [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)], A.peinte('etiquette', txt, .65, vieux=.6)); u = o.data.uv_layers.new(name='image'); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', np.array([((x + 1.15) / 2.3, j) for j in (0, 1) for x in a], np.float32)[li].ravel())
def L_liq(c): m = L.matiere('liquide', c, 0, 0, 1.0, 1.36); m['vif'] = 1; return m
@asset('bouteille-eau-de-vie', 'taverne', "bouteille d'eau-de-vie de mirabelle", 1024)
def _(): bouteille((.90, .96, .88), (.96, .72, .22), etiquette('ev', 'TAVERNE DE BRASSEFORT', 'MIRABELLE', 'EAU-DE-VIE DE PORKONIA'), .128)
@asset('bouteille-ambree', 'taverne', 'bouteille de Douzi Ambrée, verre brun', 1024)
def _(): bouteille((.34, .135, .025), (.80, .30, .04), etiquette('am', 'PORKONIA', 'DOUZI', 'AMBRÉE'), .150, .95, (.52, .33, .08))
@asset('etagere', 'taverne', 'étagère murale à deux planches, consoles de fer forgé')
def _():
    b, fe = bois('chene'), metal('fer', martele=.3)
    for z in (0, .34): planche('tablette', (1.20, .17, .028), b, (0, -.085, z), ar=.005); planche('rebord', (1.20, .012, .020), b, (0, -.166, z + .022), ar=.004)
    for x in (-.44, .44):
        for z in (0, .34): tube('volute', courbe([(x, -.008, z - .016), (x, -.150, z - .018), (x, -.158, z - .030), (x, -.146, z - .038), (x, -.120, z - .034), (x, -.070, z - .070), (x, -.030, z - .118), (x, -.022, z - .135), (x, -.034, z - .140), (x, -.040, z - .128)], 60), np.interp(np.linspace(0, 1, 60), [0, .5, 1], [.0055, .0055, .0040]), fe, 8)
        planche('platine', (.54, .006, .026), fe, (x, -.003, .105), (0, PI / 2, 0), .0015); [clou((x, -.006, z), .0055, (PI / 2, 0, 0)) for z in (-.14, .10, .345)]
@asset('ardoise', 'taverne', 'ardoise du jour, cadre de bois', 2048)
def _():
    im = image('a', 1400, 1800, (31, 36, 36)); g = np.random.default_rng(2); n = np.asarray(im).astype(np.int16); s = Image.fromarray((g.random((36, 28)) * 255).astype(np.uint8)).resize((1400, 1800), Image.BICUBIC).filter(ImageFilter.GaussianBlur(20)); n = n + ((np.asarray(s).astype(np.int16) - 128) // 9)[..., None]; im = Image.fromarray(n.clip(0, 255).astype(np.uint8)); t = Image.new('L', (1400, 1800), 0); d = ImageDraw.Draw(t); y = 190; d.text((700, y), 'AUJOURD’HUI', font=F(150), fill=255, anchor='mm'); d.line((210, y + 105, 1190, y + 98), fill=230, width=10)
    for a, b in (('Douzi Ambrée', 'la chope'), ('Douzi Ambrée', 'la grande chope'), ('Jambon', 'à la coupe'), ('Choucroute', 'royale'), ('Saucisson', 'du pays')): y += 262; d.text((140, y), a, font=F(112, 'SemiBold'), fill=245, anchor='lm'); d.text((1260, y + 78), b, font=F(70, 'Medium'), fill=205, anchor='rm')
    k = np.asarray(t).astype(np.float32) / 255 * np.clip(g.random((1800, 1400)) * 1.0 + .42, 0, 1); k = np.asarray(Image.fromarray((k * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))) / 255.; n = np.asarray(im) * (1 - k[..., None]) + np.array([232, 226, 210]) * k[..., None]; p = sauver(Image.fromarray(n.astype(np.uint8)), 'ardoise'); W, H = .42, .54; A.image_plane('ardoise', W, H, A.peinte('ardoise', p, .72, grain=1), (0, -.012, H / 2 + .03)); b = bois('chene')
    for z in (.015, H + .045): planche('cadre', (W + .07, .024, .042), b, (0, -.012, z + (.004 if z < .1 else -.004)), ar=.006)
    for s in (-1, 1): planche('cadre', (H + .006, .022, .042), b, (s * (W / 2 + .013), -.012, H / 2 + .03), (0, PI / 2, PI / 2 * 0), .005); [clou((s * (W / 2 + .013), -.024, z), .005, (PI / 2, 0, 0), metal('laiton')) for z in (.018, H + .042)]
    planche('dos', (W + .03, .008, H + .03), b, (0, -.004, H / 2 + .03), ar=.001); planche('tablette', (W * .9, .040, .010), b, (0, -.040, .036), ar=.003); [tube('craie', [(x, -.045, .0455), (x + .045, -.041, .0455)], .0046, uni('craie', (.85, .83, .78), .9), 10) for x in (-.10, .04)]; tube('ficelle', courbe([(-.16, -.006, H + .055), (-.08, -.004, H + .115), (0, -.003, H + .145), (.08, -.004, H + .115), (.16, -.006, H + .055)], 30), .0024, ficelle(), 6)
@asset('horloge-coucou', 'taverne', "horloge à coucou : c'est un porc doré qui sort")
def _():
    b, c, la = bois('fonce', cire=.4), bois('rouge', cire=.4), metal('laiton'); W, H = .27, .30
    planche('caisse', (H, .13, W), c, (0, -.070, H / 2), (0, PI / 2, 0), .006); [planche('pilier', (H + .01, .026, .026), b, (s * (W / 2 - .002), -.139, H / 2), (0, PI / 2, 0), .006) for s in (-1, 1)]; planche('base', (W + .06, .165, .030), b, (0, -.080, 0), ar=.010, seg=3); contour('fronton', [(-W / 2, H), (W / 2, H), (0, H + .125)], .125, c, (0, -.070, 0), ar=.002)
    for s in (-1, 1):
        planche('pan', (.225, .195, .016), b, (s * .082, -.080, H + .066), (0, s * .745, 0), .005)
        for i in range(7): u = -.088 + i * .0295; planche('bardeau', (.200, .034, .008), b, (s * .085, -.080 - .098 + .014 + i * .0275, H + .075), (0, s * .745, 0), .003, .001)
        feuille(b, (s * .105, -.150, H - .010), s, 1.0); feuille(b, (s * .100, -.150, .040), s, .85, True)
    im = image('c', 900, 900, (232, 220, 190)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 894, 894), outline=(120, 84, 30), width=26); d.ellipse((250, 250, 650, 650), fill=(110, 16, 34)); d.ellipse((268, 268, 632, 632), outline=(214, 172, 82), width=6)
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = i * TAU / 12; q = Image.new('L', (220, 140), 0); ImageDraw.Draw(q).text((110, 70), t, font=F(92), fill=255, anchor='mm'); q = q.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC); im.paste((40, 24, 18), (int(450 + 338 * math.sin(a) - q.width / 2), int(450 - 338 * math.cos(a) - q.height / 2)), q)
    for i in range(60): a = i * TAU / 60; r = 404 if i % 5 else 396; d.line((450 + r * math.sin(a), 450 - r * math.cos(a), 450 + 416 * math.sin(a), 450 - 416 * math.cos(a)), fill=(40, 24, 18), width=5 if i % 5 else 11)
    zc = .118; o = tour('cadran', [(.079, 0), (0, .0)], A.peinte('cadran', sauver(im, 'cadran'), .30, vieux=.35), (0, 0, 0), n=48, lis=2, fil=False); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); u = me.uv_layers.new(name='image'); u.data.foreach_set('uv', (v[li, :2] / .158 + .5).astype(np.float32).ravel()); me.flip_normals() if me.polygons[0].normal.z < 0 else None; place(o, (0, -.1395, zc), (PI / 2, 0, 0)); tour('lunette', [(.076, 0), (.082, .010), (.089, .009), (.092, 0)], la, (0, -.1355, zc), (PI / 2, 0, 0), 48, 4)
    for a, l, w in ((-.95, .040, .0075), (1.05, .061, .0055)): contour('aiguille', [(-w * .4, -.010), (w * .4, -.010), (w, l * .62), (0, l), (-w, l * .62)], .0022, metal('fer'), (0, -.1445 - .0022 * (l > .05), zc), (0, a, 0), .0005, seg=1)
    sphere('axe', .0065, la, (0, -.148, zc), n=12); planche('portillon', (.075, .008, .066), b, (0, -.138, .255), ar=.003); planche('trou', (.066, .010, .056), uni('noir', (.012, .008, .006), .9), (0, -.1385, .255), ar=.001); planche('perchoir', (.05, .070, .007), b, (0, -.165, .2265), ar=.002); porcelet(metal('or'), .050, (0, -.168, .230), faces=2200); [planche('volet', (.066, .040, .006), c, (s * .051, -.150, .255), (PI / 2 * 0, PI / 2, s * 1.0), .002) for s in (-1, 1)]
    tube('tige', [(0, -.085, -.01), (0, -.085, -.30)], .0026, la, 8); tour('lentille', [(0, .007), (.030, .004), (.036, 0), (.030, -.004), (0, -.007)], la, (0, -.078, -.315), (PI / 2, 0, 0), 32, 4)
    for x, l in ((-.085, .24), (.085, .37)):
        for i in range(int(l / .0125)): tube('maillon', [(x + (.0035 * math.cos(t) if i % 2 else 0), -.100 + (0 if i % 2 else .0035 * math.cos(t)), -.018 - i * .0125 + .0085 * math.sin(t)) for t in np.linspace(0, TAU, 10, endpoint=False)], .0011, la, 5, True)
        z = -.018 - l; tour('pigne', [(0, 0), (.012, .006), (.021, .028), (.019, .062), (.009, .086), (.0045, .092), (0, .0925)], metal('fer'), (x, -.100, z - .088), n=20, lis=4); [clou((x + .0205 * math.sin((j * 1.05 + (i % 2) * .52)) * k, -.100 - .0205 * math.cos((j * 1.05 + (i % 2) * .52)) * k, z - .088 + h), .0062, (PI / 2, 0, j * 1.05 + (i % 2) * .52)) for i, (h, k) in enumerate(((.014, .80), (.026, 1.0), (.038, 1.03), (.050, .99), (.062, .92), (.073, .72))) for j in range(6)]
def feuille(mat, pos, s, k=1.0, bas=False):
    """Une feuille de chêne sculptée : le limbe bombé, les lobes, la nervure."""
    n = 40; t = np.linspace(0, 1, n); w = .030 * np.sin(np.pi * t ** .8) * (1 + .33 * np.sin(t * 25)); v, f = [], []
    for i in range(n):
        for j in (-1, -.5, 0, .5, 1): x = t[i] * .125; v.append((x, -.006 - .010 * (1 - abs(j)) * math.sin(PI * t[i]) + .003 * (j == 0) - .010 * math.sin(t[i] * 3), j * w[i] - .018 * math.sin(t[i] * 2.6)))
    f = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n - 1) for j in range(4)]; v = np.array(v) * k; v[:, 0] *= s
    if bas: v[:, 2] *= -1
    q = len(v); f2 = f if (s > 0) != bas else [x[::-1] for x in f]; vv = np.r_[v, v + [0, .006, 0]]; A.maille('feuille', vv, f2 + [tuple(c + q for c in x[::-1]) for x in f2], mat, repere=vv); a = (-.9 if not bas else .6) * s * -1; place(A.PIECES[-1], (pos[0] - s * .02, pos[1], pos[2]), (0, a * .55, 0))
@asset('enseigne-taverne', 'taverne', 'enseigne pendue à sa potence de fer forgé, le porc de marche en or')
def _():
    fe, b, o_ = metal('fer', martele=.4), bois('rouge', cire=.3), metal('or'); planche('platine', (.44, .010, .045), fe, (0, -.005, .02), (0, PI / 2, 0), .003); [clou((0, -.010, z), .009, (PI / 2, 0, 0)) for z in (-.17, .04, .20)]; tube('bras', [(0, -.008, .17), (0, -.80, .17)], .0115, fe, 12); sphere('pomme', .022, fe, (0, -.812, .17), n=16); tube('jambe', courbe([(0, -.012, -.16), (0, -.10, -.12), (0, -.26, .03), (0, -.40, .13), (0, -.52, .16)], 40), .0085, fe, 10)
    def vol(c, r, a0, tours, s, e=.0068): t = np.linspace(0, 1, 60); a = a0 + s * tours * TAU * t; q = r * (1 - .86 * t); tube('volute', np.stack([0 * t, c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1), np.linspace(e, e * .7, 60), fe, 8)
    vol((-.100, .075), .085, PI / 2, 1.35, 1); vol((-.60, .242), .062, -PI / 2, 1.3, -1); vol((-.72, .242), .062, -PI / 2, 1.3, 1); vol((-.30, .230), .050, -PI / 2, 1.2, 1)
    y, R_ = -.52, .235; e = lambda k, n=72: [(R_ * k * math.cos(t), R_ * k * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]; z = -.175; deb = len(A.PIECES)
    for i, (u0, u1) in enumerate(((-1, -.60), (-.60, -.20), (-.20, .22), (.22, .61), (.61, 1))): t = np.linspace(u0 * R_ + .001, u1 * R_ - .001, 9); h = np.sqrt(np.maximum(R_ ** 2 - t * t, 1e-6)); q = contour('disque', np.r_[np.stack([t, -h], 1), np.stack([t, h], 1)[::-1]], .034, b, ar=.003, fil='z')
    tube('cerclage', [(R_ * math.cos(t), 0, R_ * math.sin(t)) for t in np.linspace(0, TAU, 72, endpoint=False)], 1, fe, ferme=True, section=[(-.007, -.021), (.004, -.021), (.004, .021), (-.007, .021)], angle=30)
    M.C.pont_porc(1); g = np.stack(np.meshgrid(np.linspace(-1.35, 1.75, 156), np.linspace(-.08, 1.9, 100), indexing='ij'), -1).reshape(-1, 2); X = np.linspace(-.7, .7, 57); d = np.min([M.evaluer(np.c_[np.full(len(g), x), g[:, 1], g[:, 0]])[0] for x in X], 0).reshape(156, 100); from skimage.measure import find_contours, approximate_polygon
    c = [approximate_polygon(q, .25) for q in find_contours(d, .004) if len(q) > 12]; c = sorted([np.stack([q[:-1, 0] * .02 - 1.35, q[:-1, 1] * .02 - .08], 1) for q in c], key=lambda q: -np.ptp(q[:, 0])); k = .098
    for s in (-1, 1):
        o = contour('porc', [((x - .22) * k, (h - .80) * k) for x, h in c[0]], .009, o_, ar=.0025, trous=[[((x - .22) * k, (h - .80) * k) for x, h in q] for q in c[1:]]); place(o, (0, s * .0195, 0), (0, 0, 0 if s < 0 else 0)); texte('nom', 'TAVERNE DE BRASSEFORT', .030, .007, o_, (0, 0, R_ - .066), ar=.0012, arc=R_ - .066 - .0); q = A.PIECES[-1]; place(q, (0, -.0195, -.0), (0, 0, 0 if s < 0 else PI)); texte('nom', 'DOUZI AMBRÉE', .030, .007, o_, (0, -.0195, -.166), ar=.0012); place(A.PIECES[-1], rot=(0, 0, 0 if s < 0 else PI)); tube('filet', [((R_ - .020) * math.cos(t), s * .0175, (R_ - .020) * math.sin(t)) for t in np.linspace(0, TAU, 72, endpoint=False)], .0026, o_, 6, True)
    for o in A.PIECES[deb:]: place(o, (0, y, z), (0, 0, PI / 2))
    for u in (-.12, .12):
        h = math.sqrt(R_ ** 2 - u * u) + z; k_ = int((.158 - h) / .021)
        for i in range(k_): zz = h + .010 + i * (.150 - h) / max(k_ - 1, 1); tube('maillon', [((.0065 * math.cos(t) if i % 2 else 0), y + u + (0 if i % 2 else .0065 * math.cos(t)), zz + .0150 * math.sin(t)) for t in np.linspace(0, TAU, 12, endpoint=False)], .0023, fe, 6, True)
@asset('bougeoir', 'taverne', "bougeoir d'étain, bougie qui coule", 1024)
def _(): e = metal('etain'); tour('pied', [(0, 0), (.052, 0, 'v'), (.055, .004), (.050, .010), (.030, .014), (.014, .022), (.010, .035), (.015, .046), (.009, .058), (.012, .085), (.018, .092), (.030, .096), (.032, .101), (.020, .101), (.0165, .099, 'v'), (.0165, .116, 'v'), (.0145, .116, 'v'), (.0145, .102, 'v'), (0, .102)], e, n=40, lis=4); tube('anse', courbe([(.048, 0, .008), (.075, 0, .013), (.082, 0, .030), (.066, 0, .037), (.054, 0, .024), (.047, 0, .010)], 26), .0032, e, 10); bougie((0, 0, .102), .110, .0138)
@asset('fenetre', 'decor', 'fenêtre à petits carreaux de verre soufflé, cadre de chêne (1,00 x 1,20 m)')
def _():
    b, pl = bois('chene'), metal('etain'); W, H = 1.0, 1.2
    for z in (.03, H - .03): planche('dormant', (W, .11, .06), b, (0, 0, z), ar=.006)
    for s in (-1, 1): planche('dormant', (H - .12, .11, .06), b, (s * (W / 2 - .03), 0, H / 2), (0, PI / 2, 0), .006); A.PIECES[-1]
    planche('appui', (W + .10, .17, .035), b, (0, -.045, -.012), ar=.009); planche('meneau', (H - .12, .09, .045), b, (0, 0, H / 2), (0, PI / 2, 0), .006); ve = verre('verre-souffle', (.93, .96, .83), .05)
    for s in (-1, 1):
        cx = s * .2325; w = .415; h = H - .12
        for z in (.085, H - .085): planche('battant', (w, .045, .045), b, (cx, -.01, z), ar=.005)
        for u in (-1, 1): planche('battant', (h - .10, .040, .045), b, (cx + u * (w / 2 - .02), -.01, H / 2), (0, PI / 2, 0), .005)
        iw, ih = w - .062, h - .068; g = planche('vitre', (iw, .003, ih), ve, (cx, -.01, H / 2), ar=.0005, jeu=.0012, coupes=14, seg=1); st = .118
        for u in (-1, 1):
            for c in np.arange(-6, 7) * st:      # plombs en losange, coupés au cadre
                P = [(x, u * x * 1.35 + c * 1.35) for x in np.linspace(-iw / 2 - .001, iw / 2 + .001, 400)]; P = [p for p in P if abs(p[1]) <= ih / 2 + .001]
                if len(P) > 3: tube('plomb', [(cx + P[0][0], -.0125, H / 2 + P[0][1]), (cx + P[-1][0], -.0125, H / 2 + P[-1][1])], .0036, pl, 6)
        planche('cremone', (.10, .012, .016), metal('laiton'), (s * .040, -.040, H / 2), (0, PI / 2, 0), .004); sphere('bouton', .012, metal('laiton'), (s * .040, -.054, H / 2), n=14)
        for z in (.25, H - .25): planche('paumelle', (.07, .018, .012), metal('fer'), (s * .435, -.036, z), (0, PI / 2, 0), .003)
@asset('mur-colombage', 'decor', 'pan de mur : colombage, chaux, lambris (module de 2 m x 2,60 m)')
def _():
    b, f, c = bois('fonce'), bois('chene'), chaux(); W, H = 2.0, 2.6; n, m_ = 41, 53; u, w = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, H, m_)); y = -.012 * A._bruit(np.stack([u.ravel(), w.ravel(), 0 * w.ravel()], 1), 5, 4) * .45; v = np.stack([u.ravel() * W / 2, y, w.ravel()], 1); A.maille('chaux', v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n - 1)], c)
    for x in (-W / 2 + .065, W / 2 - .065): planche('poteau', (H, .10, .13), b, (x, -.025, H / 2), (0, PI / 2, 0), .012, .004)
    for z, h in ((H - .07, .14), (.925, .10)): planche('sabliere', (W, .11, h), b, (0, -.028, z), ar=.012, jeu=.004)
    for s in (-1, 1): planche('decharge', (1.70, .07, .11), b, (s * .46, -.012, 1.72), (0, s * 1.045, 0), .011, .004)
    planche('potelet', (1.50, .09, .11), b, (0, -.024, 1.72), (0, PI / 2, 0), .011, .004)
    for i in range(13): x = -W / 2 + .0769 * (2 * i + 1); planche('lambris', (.80, .018, .148), f, (x, -.042, .475), (0, PI / 2, 0), .005, .0015)
    planche('plinthe', (W, .030, .10), b, (0, -.055, .05), ar=.008); planche('cimaise', (W, .055, .035), b, (0, -.066, .890), ar=.010)
    for x in (-W / 2 + .065, 0, W / 2 - .065): [tour('cheville', [(.013, 0), (.012, .010), (0, .013)], f, (x + d, -.076, z), (PI / 2, 0, 0), 10, 2) for z in (.95, H - .10) for d in (-.03, .03)]
@asset('plancher', 'decor', 'plancher de larges lames cloutées (module de 2 m x 2 m) ; retourné, il sert de plafond')
def _():
    f = bois('chene'); y = -1.0
    for l in (.17, .21, .15, .19, .16, .20, .18, .22, .15, .17, .20):
        l = min(l, 1.0 - y); c = A.R.uniform(-.6, .6)
        for a, b_ in ((-1, c), (c, 1)): planche('lame', (b_ - a - .002, l - .003, .030), f, ((a + b_) / 2, y + l / 2, -.015), ar=.004, jeu=.0018); [clou((x, y + l / 2 + d, 0.0), .0045) for x in (a + .035, b_ - .035) for d in (-l * .28, l * .28)]
        y += l
@asset('poutre', 'decor', 'poutre de plafond (4 m)')
def _():
    planche('poutre', (4.0, .19, .21), bois('fonce'), (0, 0, -.105), ar=.018, jeu=.006, coupes=24)
@asset('aisselier', 'decor', "l'équerre de bois courbe entre un mur et une poutre", 1024)
def _():      # le mur est à x = 0, la poutre au-dessus ; il part vers +x
    b = bois('fonce'); q = [(0, 0), (.50, 0), (.50, -.05)] + [tuple(p) for p in courbe([(.48, -.07), (.29, -.13), (.15, -.28), (.09, -.52)], 18)] + [(.07, -.58), (0, -.58)]
    contour('aisselier', q[::-1], .12, b, ar=.010, fil='z'); [tour('cheville', [(0, .004), (.013, .003), (.015, -.004)], bois('clair'), (x, -.06, z), (PI / 2, 0, 0), 14, 3) for x, z in ((.05, -.10), (.05, -.46), (.36, -.05))]
@asset('poteau', 'decor', 'poteau de bois chanfreiné sur son dé de pierre (2,50 m)')
def _():
    b = bois('fonce'); planche('de', (.34, .34, .20), pierre(), (0, 0, .10), ar=.022, jeu=.004); planche('fut', (2.32, .20, .20), b, (0, 0, 1.34), (0, PI / 2, 0), .030, .004, seg=1); planche('semelle', (.27, .27, .07), b, (0, 0, .235), ar=.014); planche('chapeau', (.27, .27, .09), b, (0, 0, 2.455), ar=.014)
    fe = metal('fer', martele=.5); tube('cercle', [(x, y, 1.42) for x, y in ((-.104, -.104), (.104, -.104), (.104, .104), (-.104, .104))], .010, fe, 8, True); tube('crochet', courbe([(0, -.10, 1.62), (0, -.16, 1.62), (0, -.18, 1.66), (0, -.17, 1.70)], 16), .008, fe, 8)
@asset('cheminee', 'decor', 'cheminée de pierre, poutre en linteau, le feu dedans')
def _():
    g = np.random.default_rng(9); p = pierre(); W, D = 1.70, .55
    def rang(x0, x1, y, z, h, prof, n):
        c = np.sort(np.r_[x0, x1, x0 + (x1 - x0) * (np.arange(1, n) + g.uniform(-.22, .22, n - 1)) / n])
        for a, b in zip(c, c[1:]): planche('pierre', (b - a - .012, prof + g.uniform(-.02, .03), h - .012), p, ((a + b) / 2, y - g.uniform(0, .012), z + h / 2), (0, g.uniform(-.012, .012), g.uniform(-.02, .02)), .022, .007, coupes=5, seg=3)
    z = .12; i = 0
    while z < 1.02: h = g.uniform(.125, .175); h = h if 1.02 - z - h > .10 else 1.02 - z; [rang(a, b, -.24, z, h, .50, 1 + (i + k) % 2) for k, (a, b) in enumerate(((-W / 2 + .06, -.46), (.46, W / 2 - .06)))]; z += h; i += 1
    planche('linteau', (W + .16, .46, .19), bois('fonce'), (0, -.265, 1.115), ar=.022, jeu=.006, coupes=20, seg=3); planche('tablette', (W + .26, .56, .050), bois('chene', cire=.4), (0, -.265, 1.235), ar=.012, seg=3); z = 1.262; w = W / 2 - .10
    u = w
    for h in (.17, .16, .175, .165, .16): rang(-u, u, -.20, z, h, .36, 4 + i % 2); u -= .045; z += h; i += 1
    contour('ame', [(-w + .02, 1.25), (w - .02, 1.25), (w - .24, 2.09), (-w + .24, 2.09)], .30, uni('mortier', (.23, .19, .15), .95, .1, 40, .004), (0, -.17, 0), ar=.004); planche('ame', (.32, .40, .92), uni('mortier', (.23, .19, .15), .95, .1, 40, .004), (-.63, -.22, .56), ar=.01); planche('ame', (.32, .40, .92), uni('mortier', (.23, .19, .15), .95, .1, 40, .004), (.63, -.22, .56), ar=.01)
    su = uni('suie', (.035, .028, .024), .95, .1, 30, .006, c2=(.012, .010, .009)); planche('contrecoeur', (.98, .03, .95), su, (0, -.02, .58), ar=.004)
    for a, b, k in ((-W / 2 - .02, -.28, 0), (-.28, .30, 0), (.30, W / 2 + .02, 0)): planche('atre', (b - a - .008, .86, .115), p, ((a + b) / 2, -.42, .0575), ar=.022, jeu=.006, coupes=5, seg=3)
    fe = metal('fer', martele=.5, rouille=.4)
    for s in (-1, 1): tube('chenet', courbe([(s * .24, -.08, .165), (s * .24, -.44, .165), (s * .24, -.47, .20), (s * .24, -.475, .33), (s * .24, -.475, .38)], 26), .0115, fe, 10); sphere('pomme', .027, metal('laiton'), (s * .24, -.475, .405)); [tube('patte', courbe([(s * .24, -.44, .165), (s * .24 + u * .04, -.455, .15), (s * .24 + u * .055, -.465, .118)], 8), .009, fe, 8) for u in (-1, 1)]
    ec = N('ecorce'); q = ec.rep((1, 1, 1)); z_ = ec.bruit(ec.rep((9, 60, 60)), 1, 6, .7); br = ec.bruit(q, 24, 5, .7); col = ec.mix(z_, (.035, .020, .012), (.16, .095, .055)); bra = ec.math('MULTIPLY', ec.seuil(br, .56, .64), .9); ec = ec.fin(ec.mix(bra, col, (.9, .16, .02)), .9, 0, ec.relief(z_, .012, 1.0)); bo = bois('clair')
    for x, y, z, r, a, l in ((0, -.16, .225, .055, .04, .66), (.02, -.30, .222, .060, -.05, .70), (-.03, -.225, .318, .052, .12, .60)):
        c, s = math.cos(a) * l / 2, math.sin(a) * l / 2; t = np.linspace(-1, 1, 14); tube('buche', [(x + c * u, y + s * u, z + .006 * math.sin(u * 5 + x * 40)) for u in t], r * (1 + .05 * np.sin(t * 9 + x * 50)), ec, 16, angle=60, bouts=False)
        for u in (-1, 1): tour('bout', [(0, 0), (r * .98, 0)], bo, (x + c * u, y + s * u, z + .006 * math.sin(u * 5 + x * 40)), (0, u * PI / 2, a), 16, 5, fil=False)
    lu = lueur('braise', (1, .16, .02), 5); [sphere('braise', g.uniform(.010, .024), lu if k % 3 == 0 else su, (g.uniform(-.24, .24), g.uniform(-.36, -.10), .126), n=8) for k in range(60)]
    for x, y, h, k in ((-.17, -.22, .22, .055), (-.06, -.25, .36, .07), (.07, -.21, .30, .065), (.17, -.25, .20, .05), (.0, -.17, .26, .06)): sphere('flamme', 1, lueur('feu', (1, .36, .06), 9), (x, y, .27), n=18, deforme=lambda v: np.stack([v[:, 0] * k * (1 - .72 * v[:, 2].clip(-1, 1) ** 1) * .75 + .035 * np.sin(v[:, 2] * 3.2 + x * 30), v[:, 1] * k * .55 * (1 - .72 * v[:, 2]), (v[:, 2] + 1) * h / 2], 1))


if __name__ == '__main__':
    dos = sys.argv[1]; k, n = map(int, sys.argv[2].split('/')); seuls = sys.argv[3:]; brouillon = os.environ.get('BROUILLON')      # BROUILLON=1 : textures de 1024, pour juger vite
    for j, nom in enumerate(x for x in LISTE if not seuls or x in seuls):
        if j % n != k: continue
        f, cat, quoi, res = LISTE[nom]
        try: A.neuf(j + 7); f(); A.ranger(dos, nom, cat, quoi, 1024 if brouillon else res, 1 if brouillon else 3, lot='pilote')
        except Exception as x:
            import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
