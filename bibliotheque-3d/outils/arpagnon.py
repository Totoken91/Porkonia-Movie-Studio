"""Arpagnon : la place du marché, sa halle, ses étals et ses maisons. python arpagnon.py dossier_sortie numéro/total [noms]     (BROUILLON=1 : textures légères)
D'après les trois photos de la notice « Arpagnon » de la Porkopédia. Tout est à la vraie taille (une porte fait 2 m), pour accueillir des humains plus tard ; un cochon de 1,30 m s'y pose agrandi 1,3 fois."""
import sys, os, math, numpy as np, bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
import atelier as A, blend as L
from atelier import planche, tour, tube, courbe, corde, sphere, forme, contour, texte, place, bois, metal, uni, pierre, verre, lueur, peinte, image_plane, smin, ellipse, capsule, N, TAU, une
from pilote import sauver, F, clou, saucisse, chair_saucisse, chair_jambon
PI = math.pi; LISTE = {}; A.BOIS['gris'] = ((.052, .036, .024), (.150, .102, .064), (.265, .195, .128))      # vieux chêne resté dehors
def asset(nom, cat, quoi, res=2048):
    def d(f): LISTE[nom] = (f, cat, quoi, res); return f
    return d


# ---------------------------------------------------------------- des centaines de petites pièces en un seul maillage
def blocs(nom, C, D, mat, rot=None, ch=0.0, bas=False, jeu=0.0, angle=25):
    """n blocs : centres C (n, 3), dimensions D (n, 3), axes rot (n, 3, 3) en colonnes. ch : chanfrein du dessus. Chaque bloc a sa teinte."""
    C = np.asarray(C, float); n = len(C); D = np.broadcast_to(np.asarray(D, float), (n, 3)); al = A.R.random(n); k = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) / 2
    an = [np.c_[k, np.full(4, -.5)], np.c_[k, np.full(4, .5)]]; T = np.broadcast_to(np.concatenate(an + ([an[1]] if ch else []))[None], (n, 12 if ch else 8, 3)) * D[:, None]
    if ch: T = T.copy(); T[:, 4:8, 2] -= ch; T[:, 8:12, :2] -= np.sign(T[:, 8:12, :2]) * ch
    if jeu: T = T + A.R.normal(0, jeu, T.shape) * [1, 1, .6]
    m = T.shape[1]; v = T if rot is None else np.einsum('nij,nkj->nki', np.asarray(rot, float), T); v = (v + C[:, None]).reshape(-1, 3); q = [(a + i, a + (i + 1) % 4, a + 4 + (i + 1) % 4, a + 4 + i) for a in range(0, m - 4, 4) for i in range(4)] + [tuple(range(m - 4, m))] + ([(3, 2, 1, 0)] if bas else [])
    f = (np.array(q)[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 4); rep = (T + np.stack([al * 37, al * 11 % 3, al * 23 % 5], 1)[:, None]).reshape(-1, 3); o = A.maille(nom, v, f, mat, repere=rep, angle=angle, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, m).astype(np.float32)); return o
def axes(x, z):      # repère d'un bloc : son x et son dessus
    x, z = np.asarray(x, float), np.asarray(z, float); x = x / np.linalg.norm(x, axis=-1, keepdims=True); y = np.cross(z, x); y = y / np.linalg.norm(y, axis=-1, keepdims=True); return np.stack([x, y, np.cross(x, y)], -1)
def feuillage(nom, P, D, t, mat, l=.45, pli=.25):
    """Des feuilles : points P, directions D, taille t ; chacune pliée le long de sa nervure, six triangles."""
    P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); D = D / np.linalg.norm(D, axis=1)[:, None]; t = np.broadcast_to(t, (n,))[:, None]; S = np.cross(D, A.R.normal(0, 1, (n, 3))); S /= np.linalg.norm(S, axis=1)[:, None]; H = np.cross(S, D); al = A.R.random(n)
    g = [(0, 0, 0), (.38, 1, 1), (.38, -1, 1), (.42, 0, 0), (.78, .7, .7), (.78, -.7, .7), (1, 0, -.4)]; v = np.stack([P + t * (a * D + b * l / 2 * S + c * pli * l * H) for a, b, c in g], 1).reshape(-1, 3); f = [(0, 3, 1), (0, 2, 3), (1, 3, 6, 4), (3, 2, 5, 6)]
    o = A.maille(nom, v, [tuple(i * 7 + j for j in q) for i in range(n) for q in f], mat, repere=(np.array([(a, b, 0) for a, b, _ in g])[None] * t[:, None] + al[:, None, None] * [7, 3, 5]).reshape(-1, 3), angle=80, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, 7).astype(np.float32)); return o
def tuiles(o, u, v, l, h, mat, dans=None, w=.185, e=.125, raccord=False):
    """Un pan de petites tuiles plates : origine à l'égout, u le long, v vers le faîte. dans(s, t) : les tuiles gardées. raccord : les bords s'emboîtent dans le pan voisin (la tuile de droite dépasse d'une demie, une rangée sur deux)."""
    o, u, v = (np.array(x, float) for x in (o, u, v)); u /= np.linalg.norm(u); v /= np.linalg.norm(v); z = np.cross(u, v); ns, nt = int(round(l / w)), int(round(h / e)); w, e = l / ns, h / nt; s, t = np.meshgrid(np.arange(ns + 1) * w, (np.arange(nt) + .5) * e); im = np.arange(nt)[:, None] % 2 == 1; s = np.where(im, s + w * raccord, s + w / 2); lg = np.where(im & ((s < w * .1) | (s > l - w * .1)) & (not raccord), w / 2, w); ok = np.where(im, s < l + w * .1, s < l); s = np.where(lg < w, np.where(s < w, w / 4, l - w / 4), s); s, t, lg = s[ok], t[ok], lg[ok]
    if dans is not None: k = dans(s, t); s, t, lg = s[k], t[k], lg[k]
    n = len(s); r = A.R; a = .10 + r.normal(0, .018, n); b = r.normal(0, .022, n); V = v * np.cos(a)[:, None] - z * np.sin(a)[:, None] + u * b[:, None]; Z = z * np.cos(a)[:, None] + v * np.sin(a)[:, None]; onde = .013 * np.sin(s / l * TAU) + .007 * np.sin(s / l * 2 * TAU) + .010 * np.sin(t * 2.3)
    return blocs('tuiles', o + s[:, None] * u + (t + r.normal(0, .005, n))[:, None] * v + (.030 + onde + r.normal(0, .002, n))[:, None] * z, np.c_[lg - .006, np.full(n, e * 1.75), np.full(n, .017)], mat, axes(np.cross(V, Z), Z), jeu=.0015)
def faitiere(a, b, mat, r=.085, pas=.30):
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; n = max(1, int(l / pas)); t = np.linspace(-.15, PI + .15, 9)
    for i in range(n): c = a + d * (i + .5) * l / n; s = np.cross(d, [0, 0, 1.0]); s /= np.linalg.norm(s); h = np.cross(s, d); q = [(c + d * x * l / n * .54 + (math.cos(w) * s + math.sin(w) * h) * k * (r + .006 * (x > 0))) for k in (1, .84) for x in (-1, 1) for w in t]; m = 9; f = [(j, j + 1, m + j + 1, m + j) for j in range(8)] + [(3 * m + j, 3 * m + j + 1, 2 * m + j + 1, 2 * m + j) for j in range(8)] + [(m + j, m + j + 1, 3 * m + j + 1, 3 * m + j) for j in range(8)] + [(2 * m + j, 2 * m + j + 1, j + 1, j) for j in range(8)]; A.maille('faitiere', q, f, mat, angle=40)


# ---------------------------------------------------------------- les matières de la ville
@une
def terre(t='rouge'):      # tuiles : chacune sa cuisson, un peu de lichen
    m = N('tuile_' + t); p = m.rep(); al = m.alea(); z = m.bruit(p, 9, 6, .65); f = m.bruit(p, 90, 5, .7); T = {'rouge': [(0, (.060, .026, .017)), (.30, (.150, .050, .026)), (.58, (.245, .083, .038)), (.85, (.33, .125, .058)), (1, (.40, .185, .095))], 'brune': [(0, (.034, .024, .020)), (.4, (.085, .052, .036)), (.75, (.145, .088, .058)), (1, (.21, .14, .095))], 'ardoise': [(0, (.028, .034, .045)), (.5, (.060, .070, .088)), (1, (.115, .125, .145))]}[t]
    col = m.rampe(m.math('MULTIPLY_ADD', z, .35, m.math('MULTIPLY_ADD', al, .75, -.05)), T); li = m.math('MULTIPLY', m.seuil(m.bruit(p, 34, 5, .7), .58, .68), m.seuil(m.math('FRACT', m.math('MULTIPLY', al, 7.31)), .35, .9)); col = m.mix(m.math('MULTIPLY', li, .55), col, (.30, .29, .20)); col = m.mix(m.math('MULTIPLY', m.creux(.05), .70), col, (.022, .018, .012)); return m.fin(col, m.math('MULTIPLY_ADD', f, .25, .62), 0, m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .6)), .004, .8))
@une
def granit(c=(.235, .222, .210), c2=(.125, .118, .115), humide=.6):      # pavés : gris rosé, polis par les pas, un reste d'eau
    m = N('granit'); p = m.rep(); al = m.alea(); z = m.bruit(p, 11, 5, .6); f = m.bruit(p, 210, 4, .75); col = m.mix(m.seuil(m.math('ADD', m.math('MULTIPLY', z, .55), m.math('MULTIPLY', al, .55)), .28, .80), c2, c); col = m.mix(m.math('MULTIPLY', m.seuil(al, .72, .95), .45), col, (.27, .195, .160)); col = m.mix(m.seuil(f, .58, .74), col, tuple(x * 1.7 for x in c)); cr = m.creux(.03); col = m.mix(m.math('MULTIPLY', cr, .8), col, (.030, .027, .023)); eau = m.math('MULTIPLY', m.seuil(z, .42, .60), humide); return m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', eau, -.34, .66), m.math('MULTIPLY', cr, .2)), 0, m.relief(m.math('ADD', z, m.math('MULTIPLY', f, .22)), .0050, .7))
@une
def joint(): return uni('sable', (.115, .098, .076), .92, .1, 90, .004, c2=(.050, .046, .034))
@une
def crepi(c=(.66, .57, .43), sale=.6):      # enduit à la chaux : nuages, coulures sous les appuis, pied mouillé
    m = N('crepi'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 1.6, 6, .62); f = m.bruit(p, 75, 6, .72); co = m.bruit(m.rep((9, 9, .55)), 1.0, 5, .65); d = tuple(x * .66 for x in c); col = m.mix(m.seuil(z, .34, .68), c, tuple(x * y for x, y in zip(c, (.86, .82, .74)))); col = m.mix(m.math('MULTIPLY', m.seuil(co, .50, .74), .5 * sale), col, tuple(x * y for x, y in zip(d, (.8, .78, .74)))); pied = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z, .7, s.outputs[2]), .35, .95)); col = m.mix(m.math('MULTIPLY', pied, .62 * sale), col, tuple(x * .38 for x in c)); col = m.mix(m.math('MULTIPLY', m.creux(.09), .60), col, tuple(x * .28 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(p, 3.1, 8, .7), .64, .70), .6 * sale), col, tuple(x * y for x, y in zip(c, (.72, .66, .60)))); return m.fin(col, .90, 0, m.relief(m.math('MULTIPLY_ADD', f, .8, z), .0045, .8))
@une
def peint(c, us=.8):      # bois ou fer peint, écaillé aux arêtes
    m = N('peint'); p = m.rep(); z = m.bruit(p, 12, 5, .6); fi = m.bruit(m.rep((3, 120, 120)), 1, 3, .6); col = m.mix(z, tuple(x * .78 for x in c), tuple(min(1, x * 1.12) for x in c)); e = m.math('MULTIPLY', m.arete(.005), m.seuil(m.bruit(p, 38, 5, .7), .44, .56)); col = m.mix(m.math('MULTIPLY', e, us), col, (.33, .27, .20)); col = m.mix(m.math('MULTIPLY', m.creux(.025), .65), col, tuple(x * .22 for x in c)); return m.fin(col, m.math('MULTIPLY_ADD', fi, .2, .42), 0, m.relief(fi, .0009, .7))
@une
def toile(c1, c2=None, k=5.0, axe=0, cy=None):      # store ou bâche ; c2 : l'autre raie
    m = N('toile'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 5, 5, .6); fi = m.math('ADD', m.math('SINE', m.math('MULTIPLY', s.outputs[0], 1900)), m.math('SINE', m.math('MULTIPLY', s.outputs[1], 1900))); col = c1
    if c2: q = m.math('FRACT', m.math('MULTIPLY', s.outputs[axe], k)); col = m.mix(m.math('MULTIPLY', m.seuil(q, .48, .52), m.math('SUBTRACT', 1.0, m.seuil(q, .97, 1.0))), c1, c2)
    if cy: a, b = (m.math('GREATER_THAN', m.math('FRACT', m.math('MULTIPLY', s.outputs[i], k)), .5) for i in (0, 2)); col = m.mix(m.math('MULTIPLY', m.math('ADD', a, b), .5), c1, c2)
    col = m.mix(m.math('MULTIPLY', m.seuil(z, .45, .75), .35), col, (.23, .19, .14), 'MULTIPLY'); col = m.mix(m.math('MULTIPLY', m.creux(.05), .4), col, (.05, .04, .035)); return m.fin(col, .82, 0, m.relief(fi, .0002, .4))
@une
def feuille(c=(.075, .165, .030), c2=(.030, .080, .016)):
    m = N('feuille'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); col = m.mix(al, c2, c); col = m.mix(m.math('MULTIPLY', m.seuil(al, .90, .97), .6), col, (.26, .22, .040)); col = m.mix(m.math('MULTIPLY', m.creux(.06), .55), col, tuple(x * .3 for x in c2)); return m.fin(col, .48, 0, m.relief(m.bruit(p, 60, 4, .6), .001, .5), sss=.2)
@une
def carreau():      # vitre vue du dehors : la pièce sombre, un voilage qui tombe des deux côtés
    m = N('carreau'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); x = m.math('ABSOLUTE', s.outputs[0]); pl = m.math('MULTIPLY_ADD', m.math('SINE', m.math('MULTIPLY', s.outputs[0], 150)), .5, .5); z = m.bruit(p, 3, 4, .6); bord = m.math('MULTIPLY_ADD', s.outputs[2], .16, .10); r = m.seuil(m.math('SUBTRACT', x, bord), 0.0, .02); vo = m.mix(pl, (.30, .285, .25), (.60, .57, .50)); col = m.mix(r, m.mix(z, (.012, .015, .020), (.050, .058, .070)), vo); return m.fin(col, m.math('MULTIPLY_ADD', r, .10, .06), 0)
VERT = (.030, .115, .075); BLEU = (.20, .29, .36); BORDEAUX = (.17, .014, .026)


# ---------------------------------------------------------------- le sol
def _rangs(L_, l, w, h, ch, mat, x0=0, y0=0, z=0, jeu=.004):
    C, D = [], []; ny = round(l / w); w = l / ny
    for j in range(ny):
        x = -L_ / 2; k = 0
        while x < L_ / 2 - 1e-4:
            a = A.R.uniform(1.15, 1.75) * w; a = L_ / 2 - x if L_ / 2 - x - a < w * .9 else a; C.append((x0 + x + a / 2, y0 - l / 2 + (j + .5) * w, z - h / 2 + A.R.normal(0, .0035))); D.append((a - .013, w - .013, h)); x += a
    return blocs('paves', C, D, mat, ch=ch, jeu=jeu, angle=50)
@asset('paves', 'sol', 'sol de pavés de granit (module de 2 m x 2 m), à tourner pour varier')
def _(): _rangs(2, 2, .125, .07, .014, granit()); planche('sable', (2, 2, .05), joint(), (0, 0, -.040), ar=.001, jeu=.004, coupes=16, seg=1)
@asset('trottoir', 'sol', 'trottoir : bordure de granit, caniveau, petits pavés (module de 2 m, 1,20 m de profondeur)')
def _():
    g = granit((.30, .275, .245), (.175, .160, .145), .4); [planche('bordure', (.99, .17, .20), g, (x, -.515, .02), ar=.018, jeu=.004, coupes=12, seg=3) for x in (-.5, .5)]; [planche('caniveau', (.66, .19, .09), g, (x, -.70, -.040), ar=.012, jeu=.005, coupes=8, seg=2, courbe=lambda p: p - np.c_[np.zeros((len(p), 2)), .014 * np.cos(p[:, 1] * 14)]) for x in (-.667, 0, .667)]
    _rangs(2, 1.02, .102, .06, .012, granit(), y0=.085, z=.118); planche('sable', (2, 1.02, .06), joint(), (0, .085, .072), ar=.001, jeu=.003, coupes=12, seg=1)
@asset('grille-egout', 'sol', "grille d'égout de fonte, un peu d'eau dessous", 1024)
def _():
    fe = metal('fer', rouille=.5); [planche('cadre', (.50, .045, .05), fe, (0, s * .165, -.012), ar=.005) for s in (-1, 1)]; [planche('cadre', (.375, .045, .05), fe, (s * .23, 0, -.012), (0, 0, PI / 2), .005) for s in (-1, 1)]; [planche('barreau', (.30, .022, .035), fe, (-.19 + i * .042, 0, -.012), (0, 0, PI / 2), .004) for i in range(10)]; planche('fond', (.46, .33, .01), uni('eau-noire', (.008, .009, .009), .08, .02, 8, .002), (0, 0, -.045))
@asset('plaque-egout', 'sol', "plaque d'égout ronde de la ville d'Arpagnon", 1024)
def _():
    fe = metal('fer', rouille=.6); tour('plaque', [(0, .004), (.235, .004, 'v'), (.240, .008), (.262, .008), (.264, .004), (.285, .004, 'v'), (.29, 0), (.29, -.03, 'v'), (0, -.03)], fe, n=64, lis=3, fil=False); C = [(x * .043, y * .043, .006) for x in range(-5, 6) for y in range(-5, 6) if .085 < math.hypot(x, y) * .043 < .150]; blocs('picots', C, (.026, .026, .008), fe, ch=.003)
    for i, l in enumerate('ARPAGNON · SERVICE DES EAUX · '): a = -i * TAU / 30 + PI / 2; texte('t', l, .034, .006, fe, (math.cos(a) * .186, math.sin(a) * .186, .006), (-PI / 2, 0, a - PI / 2), ar=.0008)
    A.R.random(); tour('oeil', [(0, .012), (.03, .012, 'v'), (.034, .006)], fe, n=24)


# ---------------------------------------------------------------- la halle : poteaux tous les 4,60 m, deux rangs, un toit énorme
HB, HP, HD, HZ = 4.60, 4.10, 5.70, 3.30      # travée, demi-écart des poteaux, demi-largeur du toit, hauteur sous sablière
PENTE = .98
@asset('halle-poteau', 'halle', 'poteau de la halle : chêne équarri à la hache, liens, dé de pierre')
def _():
    b = bois('gris', usure=1.2); p = pierre((.42, .375, .305), (.24, .205, .160)); tordu = lambda q: q + np.c_[np.zeros(len(q)), .010 * np.sin(q[:, 0] * 2.3 + 1), .012 * np.sin(q[:, 0] * 3.1)]
    planche('de', (.74, .74, .92), p, (0, 0, .46), ar=.05, jeu=.012, coupes=10, seg=3); planche('dessus', (.64, .64, .12), p, (0, 0, .96), ar=.055, jeu=.008, coupes=8, seg=3); planche('poteau', (HZ - 1.0, .42, .42), b, (0, 0, 1.01 + (HZ - 1.0) / 2), (0, PI / 2, 0), .022, .009, tordu, 26, 3)
    for r in (0, 1, 2):      # les liens, courbes : deux le long du toit, un vers l'intérieur (+y)
        t = np.linspace(0, 1, 15); q = [(.14 + 1.0 * u, HZ - 1.28 + 1.22 * u ** .80) for u in t]; ha = [(x - .068, z + .092) for x, z in q][::-1]; o = contour('lien', q + ha, .16, b, ar=.012, fil='z'); place(o, rot=(0, 0, r * PI / 2)); a = r * PI / 2
        for x, z in ((.25, HZ - 1.05), (.98, HZ - .16)): place(tour('cheville', [(.013, -.01), (.012, .012), (0, .014)], bois('clair'), (x, -.080, z), (PI / 2, 0, 0), 10, 2), rot=(0, 0, a))
def _charpente(x, b, demi=False):
    """Une ferme : entrait, poinçon, arbalétriers, contrefiches. L'arbalétrier passe sous les pannes, donc sous les tuiles."""
    H = HD * PENTE; an = math.atan(PENTE); axe = lambda y: HZ - .51 + H * (1 - y / HD)      # hauteur du milieu de l'arbalétrier
    planche('entrait', (10.2, .24, .30), b, (x, 0, HZ + .15), (0, 0, PI / 2), .018, .012, coupes=34); planche('poincon', (H - .45, .20, .20), b, (x, 0, HZ + H / 2 - .02), (0, PI / 2, 0), .012, .006)
    for s in (-1, 1):
        planche('arbaletrier', (4.95 / math.cos(an), .17, .20), b, (x, s * 2.52, axe(2.52)), (0, s * an, PI / 2), .012, .007); z0, z1 = HZ + 1.1, axe(2.2)
        planche('contrefiche', (math.hypot(2.12, z1 - z0), .14, .16), b, (x, s * 1.14, (z0 + z1) / 2), (0, -s * math.atan2(z1 - z0, 2.12), PI / 2), .010, .006)
@asset('halle-travee', 'halle', 'une travée du toit de la halle : ferme, pannes, chevrons, petites tuiles (4,60 m)', 4096)
def _():
    b = bois('gris', usure=1.0); H = HD * PENTE; an = math.atan(PENTE); l = HD / math.cos(an); te = terre(); _charpente(-HB / 2, b)
    for s in (-1, 1):
        planche('sabliere', (HB, .26, .26), b, (0, s * HP, HZ + .13), ar=.016, jeu=.010, coupes=26); v = np.array([0, -s * math.cos(an), math.sin(an)]); e = np.array([-HB / 2, s * HD, HZ - .02]); z = np.array([0, s * math.sin(an), math.cos(an)])
        for u in (.27, .52, .77): c = e + v * l * u - z * .22; planche('panne', (HB, .15, .17), b, (0, c[1], c[2]), (s * -an, 0, 0), .012, .007)
        xs = (np.arange(10) + .5) * HB / 10; c = np.stack([-HB / 2 + xs, np.full(10, e[1]), np.full(10, e[2])], 1) + v * l / 2 - z * .085; blocs('chevrons', c, (l + .12, .085, .10), b, axes(np.broadcast_to(v, (10, 3)), np.broadcast_to(-z, (10, 3))), ch=.006, bas=True, jeu=.004); n = 42; t = (np.arange(n) + .5) * l / n; blocs('voliges', e + [HB / 2, 0, 0] + v * t[:, None] - z * .022, (HB, l / n - .006, .022), bois('chene'), axes(np.broadcast_to([1.0, 0, 0], (n, 3)), np.broadcast_to(-z, (n, 3))), bas=True, jeu=.001)
        tuiles(e + [HB * (s > 0), 0, 0], (-s, 0, 0), v, HB, l, te, raccord=True)
    faitiere((-HB / 2, 0, HZ + H + .01), (HB / 2, 0, HZ + H + .01), te, .11, .33)
@asset('halle-croupe', 'halle', "le bout du toit de la halle, en croupe ; côté x négatif, à tourner de 180° pour l'autre bout", 4096)
def _():
    """La croupe descend sur trois côtés, de l'arête du faîte (0, 0) jusqu'à l'égout en x = -HD."""
    b = bois('gris', usure=1.0); H = HD * PENTE; an = math.atan(PENTE); l = HD / math.cos(an); te = terre(); _charpente(0, b); planche('sabliere', (2 * HP + .26, .26, .26), b, (-HP, 0, HZ + .13), (0, 0, PI / 2), .016, .010, coupes=30)
    for s in (-1, 1): planche('sabliere', (HP, .26, .26), b, (-HP / 2, s * HP, HZ + .13), ar=.016, jeu=.010, coupes=20)
    cotes = [((-HD, -HD), (1, 0), (0, 1), HD, lambda s, t: s > t * math.cos(an) * HD / HD), ((0, HD), (-1, 0), (0, -1), HD, lambda s, t: HD - s > t * math.cos(an)), ((-HD, HD), (0, -1), (1, 0), 2 * HD, lambda s, t: (s > t * math.cos(an)) & (2 * HD - s > t * math.cos(an)))]
    for (x, y), u, v, lon, g in cotes:
        u, v = np.array([*u, 0.0]), np.array([v[0] * math.cos(an), v[1] * math.cos(an), math.sin(an)]); z = np.cross(u, v); e = np.array([x, y, HZ - .02]); tuiles(e, u, v, lon, l, te, g, raccord=lon == HD); n = 42; t = (np.arange(n) + .5) * l / n; c0 = t * math.cos(an); a = c0 if lon > HD else (c0 if u[0] > 0 else 0 * c0); d = lon - c0 if lon > HD or u[0] < 0 else 0 * c0 + lon
        k = d - a > .05; blocs('voliges', (e + v * t[:, None] + u * ((a + d) / 2)[:, None] - z * .022)[k], np.c_[(d - a)[k], np.full(k.sum(), l / n - .006), np.full(k.sum(), .022)], bois('chene'), axes(np.broadcast_to(u, (k.sum(), 3)), np.broadcast_to(-z, (k.sum(), 3))), bas=True); m = int(lon / .45); xs = (np.arange(m) + .5) * lon / m; top = np.minimum(xs, lon - xs) if lon > HD else (xs if u[0] > 0 else lon - xs); L2 = (top / math.cos(an)).clip(.2); blocs('chevrons', e + u * xs[:, None] + v * (L2 / 2)[:, None] - z * .085, np.c_[L2 + .1, np.full(m, .085), np.full(m, .10)], b, axes(np.broadcast_to(v, (m, 3)), np.broadcast_to(-z, (m, 3))), ch=.006, bas=True, jeu=.004)
    for s in (-1, 1): faitiere((-HD - .02, s * (HD + .02), HZ + .02), (-.02, s * .02, HZ + H + .03), te, .10, .30); d = np.array([[HD, -s * HD, H]]); blocs('aretier', [(-HD / 2, s * HD / 2, HZ + H / 2 - .24)], (np.linalg.norm(d) - .2, .15, .18), b, axes(d, np.array([[-H, s * H, 2 * HD]])), ch=.01, bas=True)
@asset('guirlande-ampoules', 'halle', "fil d'ampoules pendu entre deux poteaux (4,60 m), déjà allumé", 512)
def _():
    n = uni('fil', (.015, .015, .016), .6); f = lambda x: -.26 * (1 - (x / 2.3) ** 2); tube('fil', [(x, 0, f(x)) for x in np.linspace(-2.3, 2.3, 50)], .006, n, 8)
    for x in np.linspace(-1.95, 1.95, 7): z = f(x); tour('douille', [(.007, .004), (.015, -.004), (.017, -.045), (.014, -.050), (0, -.050)], n, (x, 0, z), n=14, lis=3); tour('ampoule', [(.012, -.048), (.015, -.062), (.030, -.092), (.031, -.108), (.020, -.130), (0, -.136)], lueur('ampoule', (1, .72, .36), 9), (x, 0, z), n=18, lis=4)


# ---------------------------------------------------------------- le marché
def _auvent(W, y0, y1, z0, z1, mat, lam=.13, n=36):      # une toile tendue, ventrue entre les arceaux, lambrequin festonné
    xs = np.linspace(-W / 2, W / 2, n * 2 + 1); ys = np.linspace(0, 1, 9); v = [(x, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - .05 * math.sin(PI * t) * (.55 + .45 * abs(math.sin(PI * (x / W + .5) * 3)))) for t in ys for x in xs]; m = len(xs); f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(8) for j in range(m - 1)]; r = [(x, t * 1.2, 0) for t in ys for x in xs]; o = A.maille('toile', v, f, mat, repere=r, angle=80, alea=.5); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .006; _cuit(o)
    k = max(4, round(W / .20)); v, r = [], []
    for x in xs: h = lam * (.62 + .38 * abs(math.sin(PI * (x / W + .5) * k))); v += [(x, y1 - .004, z1), (x, y1 - .012 - .008 * math.sin(x * 23), z1 - h)]; r += [(x, 0, 0), (x, 0, h)]
    o = A.maille('lambrequin', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)], mat, repere=r, angle=80, alea=.5); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .005; _cuit(o)
def _cuit(o): bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); [bpy.ops.object.modifier_apply(modifier=m.name) for m in list(o.modifiers)]
def _treteaux(W, H, D, mat, plateau):
    planche('plateau', (W, D, .032), plateau, (0, 0, H - .016), ar=.006, jeu=.003, coupes=18)
    for x in (-W * .36, W * .36):
        for s in (-1, 1): [planche('pied', (H * 1.0, .042, .032), mat, (x + u * .10, s * D * .36, (H - .03) / 2), (0, PI / 2 + u * .20, 0), .004) for u in (-1, 1)]
        planche('barre', (D * .9, .05, .05), mat, (x, 0, H - .055), (0, 0, PI / 2), .005); planche('barre', (D * .72, .034, .024), mat, (x - .055, 0, H * .38), (0, 0, PI / 2), .004)
@asset('table-marche', 'marche', 'table à tréteaux du marché, plateau bleu')
def _(): _treteaux(2.1, .75, .76, metal('acier', rouille=.35), peint((.035, .16, .40)))
def _etal(c1, c2):
    b = bois('clair'); _treteaux(2.4, .75, .82, b, bois('chene')); t = toile((.36, .30, .20)); xs = np.linspace(-1.22, 1.22, 90); v, r = [], []
    for x in xs: o = .014 * math.sin(x * 31) + .008 * math.sin(x * 73); v += [(x, -.38, .812), (x, -.396 + o * .4, .74), (x, -.41 + o, .40), (x, -.42 + o * 1.5, .055 + .010 * math.sin(x * 11))]; r += [(x, 0, z) for z in (0, .08, .42, .76)]
    A.maille('jupe', v, [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(89) for k in range(3)], toile((.05, .13, .06)), repere=r, angle=80, alea=.5); s = A.PIECES[-1].modifiers.new('e', 'SOLIDIFY'); s.thickness = .005; _cuit(A.PIECES[-1]); fe = metal('acier', rouille=.2)
    for x in (-1.24, 1.24): tube('mat', [(x, .48, 0), (x, .48, 2.60)], .019, fe, 12); tube('mat', [(x, -.80, 2.12), (x, .48, 2.60)], .015, fe, 10); tube('jambe', [(x, -.15, 2.364), (x, .48, 1.90)], .011, fe, 8)
    for y, z in ((.48, 2.60), (-.80, 2.12)): tube('lisse', [(-1.28, y, z), (1.28, y, z)], .014, fe, 10)
    _auvent(2.70, .54, -.96, 2.65, 2.09, toile(c1, c2, 3.7), .16)
@asset('etal-rouge', 'marche', 'étal de marché, toile rayée rouge et crème (plateau à 82 cm, vide : on le garnit de cagettes)')
def _(): _etal((.42, .030, .030), (.72, .64, .50))
@asset('etal-vert', 'marche', 'étal de marché, toile rayée verte et crème')
def _(): _etal((.040, .190, .085), (.72, .64, .50))
def _cagette(l=.46, w=.32, h=.15, plein=True):
    b = bois('clair', usure=.4); [planche('fond', (l - .02, .052, .006), b, (0, -w / 2 + .035 + i * (w - .07) / 4, .012), ar=.001, jeu=.001, seg=1) for i in range(5)]
    for s in (-1, 1):
        for k in range(2): planche('lame', (l, .050, .006), b, (0, s * (w / 2 - .004), .045 + k * .066), (PI / 2, 0, 0), .001, .001, seg=1); planche('lame', (w - .02, .050, .006), b, (s * (l / 2 - .012), 0, .045 + k * .066), (PI / 2, 0, PI / 2), .001, .001, seg=1)
        for u in (-1, 1): contour('coin', [(0, 0), (.036, 0), (0, .036)], h + .03, b, (s * (l / 2 - .016), u * (w / 2 - .010), (h + .03) / 2), (PI / 2, 0, {(1, 1): -PI / 2, (-1, 1): 0, (-1, -1): PI / 2, (1, -1): PI}[(s, u)]), .001)
        for u in (-.18, 0, .18): [clou((u * l / .46, s * (w / 2), .045 + k * .066), .0028, (-s * PI / 2, 0, 0)) for k in range(2)]
def _tas(n, r, faire, l=.40, w=.26, z0=.03, zt=.155):      # des fruits tassés, par couches décalées, le dessus bombé
    pas = r * 1.86; k = 0; P = []
    for q in range(12):
        z = z0 + r + q * r * 1.45
        if z > zt + r * .9: break
        for i in range(-12, 13):
            for j in range(-12, 13):
                x, y = (i + .5 * (q % 2)) * pas, (j + .5 * (q % 2)) * pas
                if abs(x) > l / 2 - r * .8 or abs(y) > w / 2 - r * .8 or z > zt - .055 + .075 * (1 - (x / l * 2) ** 2) * (1 - (y / w * 2) ** 2) + r: continue
                P.append((x + A.R.normal(0, r * .07), y + A.R.normal(0, r * .07), z))
    haut = max(p[2] for p in P)
    for p in P:
        if p[2] < haut - r * 4.6: continue
        faire(p)
def _tour(): return tuple(A.R.uniform(-.7, .7, 2)) + (A.R.uniform(0, TAU),)
@asset('cagette', 'marche', 'cagette de peuplier vide', 1024)
def _(): _cagette()
@asset('cagette-tomates', 'marche', 'cagette de tomates')
def _():
    _cagette(); m = uni('tomate', (.52, .028, .012), .16, .05, 14, .0003, c2=(.42, .050, .012), sss=.5); q = uni('queue', (.045, .11, .020), .6)
    def f(p): t = _tour(); r = A.R.uniform(.030, .035); sphere('tomate', r, m, p, t, 18, lambda v: v * [1, 1, .82] * (1 + .035 * np.cos(np.arctan2(v[:, 1], v[:, 0]) * 5) * (v[:, 2] > 0))[:, None]); M_ = Matrix.Rotation(t[2], 3, 'Z') @ Matrix.Rotation(t[1], 3, 'Y') @ Matrix.Rotation(t[0], 3, 'X'); [tube('sepale', [Vector(p) + M_ @ Vector((math.cos(a) * u, math.sin(a) * u, r * .80 + h)) for u, h in ((.001, .002), (.010, .001), (.019, -.002 + .006))], [.003, .0026, .0006], q, 5) for a in np.arange(5) * TAU / 5]
    _tas(40, .034, f)
@asset('cagette-pommes', 'marche', 'cagette de pommes')
def _():
    _cagette(); m = N('pomme'); p = m.rep(); z = m.bruit(m.rep((14, 14, 3)), 1, 4, .6); al = m.alea(); col = m.mix(m.seuil(m.math('MULTIPLY_ADD', al, .35, m.math('MULTIPLY', z, .9)), .40, .72), (.50, .40, .06), (.44, .030, .020)); m = m.fin(m.mix(m.math('MULTIPLY', m.creux(.02), .5), col, (.04, .02, .01)), .22, 0, sss=.3)
    _tas(40, .035, lambda p: (sphere('pomme', A.R.uniform(.033, .036), m, p, _tour(), 18, lambda v: v * [1, 1, .92] - np.c_[np.zeros((len(v), 2)), .012 * np.sign(v[:, 2]) * np.exp(-(v[:, 0] ** 2 + v[:, 1] ** 2) / .00012)]), tube('queue', [(p[0], p[1], p[2] + .02), (p[0] + .004, p[1], p[2] + .042)], .0016, bois('fonce'), 6)))
@asset('cagette-pommes-de-terre', 'marche', 'cagette de pommes de terre')
def _(): _cagette(); m = uni('patate', (.43, .28, .13), .75, .15, 60, .0016, c2=(.27, .165, .075)); _tas(40, .033, lambda p: sphere('patate', 1, m, p, _tour(), 16, lambda v, a=A.R.uniform(.030, .044), g=int(A.R.integers(9999)): v * [a, .028, .025] * (1 + .10 * A._bruit(v, 1.8, g))[:, None]))
@asset('cagette-oignons', 'marche', "cagette d'oignons jaunes")
def _():
    _cagette(); m = N('oignon'); fi = m.bruit(m.rep((1, 1, 1)), 90, 3, .7); z = m.bruit(m.rep(), 18, 4, .6); m = m.fin(m.mix(m.math('MULTIPLY', m.creux(.02), .5), m.mix(m.math('ADD', m.math('MULTIPLY', z, .6), m.math('MULTIPLY', fi, .4)), (.24, .075, .018), (.55, .25, .060)), (.05, .025, .01)), .26, 0, m.relief(fi, .0006, .6)); _tas(40, .034, lambda p: sphere('oignon', 1, m, p, _tour(), 18, lambda v: np.stack([v[:, 0] * .034, v[:, 1] * .034, v[:, 2] * .029 + .012 * v[:, 2].clip(0) ** 24], 1)))
@asset('cagette-carottes', 'marche', 'cagette de carottes et leurs fanes')
def _():
    _cagette(); m = uni('carotte', (.74, .205, .018), .42, .10, 40, .0010, c2=(.60, .135, .012)); P, D = [], []
    for q in range(3):
        for i in range(13): x = -.175 + i * .029 + A.R.normal(0, .003); y = A.R.normal(0, .012); z = .055 + q * .036 + .012 * math.cos(x * 8); s = 1; l = A.R.uniform(.17, .20); r = A.R.uniform(.013, .017); tour('carotte', [(0, 0), (.002, .006), (.007, .05), (r * .85, l * .7), (r, l * .95), (r * .75, l), (0, l + .001)], m, (x, y + .095, z), (PI / 2 + A.R.normal(0, .04), 0, A.R.normal(0, .06)), 12, 3, fil=False); e = np.array([x, y + .095 - l, z]); k = 7; P += [e + A.R.normal(0, .003, 3) for _ in range(k)]; D += [np.array([A.R.normal(0, .35), -1, A.R.uniform(-.1, .9)]) for _ in range(k)]
    P, D = np.array(P), np.array(D); D /= np.linalg.norm(D, axis=1)[:, None]; [feuillage('fane', P + D * t * .115 - [0, 0, .06 * t * t], D + A.R.normal(0, .5, D.shape), .050, feuille((.085, .24, .035), (.035, .115, .018)), .35) for t in (0, .33, .66, 1)]
@asset('cagette-poireaux', 'marche', 'cagette de poireaux, ceux qui ne sentent rien à cinquante mètres')
def _():
    _cagette(); m = N('poireau'); s = m.n('ShaderNodeSeparateXYZ', {0: m.rep()}); x = s.outputs[0]; fi = m.bruit(m.rep((3, 160, 160)), 1, 3, .6); col = m.rampe(x, [(.05, (.80, .78, .64)), (.17, (.62, .68, .38)), (.27, (.13, .27, .07)), (.45, (.045, .125, .040))]); m = m.fin(m.mix(m.math('MULTIPLY', fi, .3), col, (.03, .08, .02)), .42, 0, m.relief(fi, .0012, .7), sss=.2); ra = uni('racine', (.50, .42, .28), .8)
    for q in range(3):
        for i in range(9):
            x = -.17 + i * .0425 + (q % 2) * .015; z = .058 + q * .040; y = .14 + A.R.normal(0, .01); a = A.R.normal(0, .05); u = np.linspace(0, 1, 16); P = np.stack([x + a * u * .3 + .01 * np.sin(u * 4 + i), y - u * .30, z + .02 * u ** 2], 1); rr = .0175 * np.interp(u, [0, .05, .15, 1], [.7, 1.15, .95, 1.05]); tube('fut', P, rr, m, 14); o = A.PIECES[-1]; _rep(o, lambda r: np.c_[r[:, 0], r[:, 1:]])
            for k in range(5): b = (k - 2) * .16 + a; w = np.linspace(0, 1, 12); Q = np.stack([P[-1, 0] + w * .20 * math.sin(b), P[-1, 1] + .03 - w * .24 * math.cos(b), P[-1, 2] + .010 * (k % 3 - 1) + .05 * w - .14 * w ** 2 * (1 + .3 * (k % 2))], 1); tube('feuille', Q, .020 * np.interp(w, [0, .5, 1], [.8, 1, .1]), m, section=[(-1, .0), (-.5, -.16), (0, -.34), (.5, -.16), (1, 0), (.5, -.04), (0, -.20), (-.5, -.04)], angle=80); _rep(A.PIECES[-1], lambda r: r + [.27, 0, 0])
            [tube('racine', [P[0], P[0] + A.R.normal(0, .008, 3) + [0, .022, 0], P[0] + A.R.normal(0, .014, 3) + [0, .034, -.006]], [.0012, .001, .0005], ra, 4) for _ in range(9)]
def _rep(o, f): a = o.data.attributes['repere']; al = o.data.attributes['alea'].data[0].value; n = len(o.data.vertices); r = np.empty(n * 3, np.float32); a.data.foreach_get('vector', r); r = r.reshape(-1, 3) - np.float32([al * 37, al * 11 % 3, al * 23 % 5]); a.data.foreach_set('vector', f(r).astype(np.float32).ravel())
@asset('cagette-choux', 'marche', 'cagette de choux verts frisés')
def _():
    _cagette(l=.56, w=.38); m = N('chou'); p = m.rep(); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 60.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']; al = m.alea(); ne = m.math('SUBTRACT', 1.0, m.seuil(v, 0, .10)); col = m.mix(al, (.085, .215, .055), (.24, .40, .115)); col = m.mix(m.math('MULTIPLY', ne, .55), col, (.52, .62, .32)); col = m.mix(m.math('MULTIPLY', m.creux(.04), .65), col, (.020, .055, .014)); m = m.fin(col, .5, 0, m.relief(m.seuil(v, 0, .3), .0035, .8), sss=.2)
    for x, y in ((-.17, -.085), (0, -.09), (.17, -.08), (-.165, .09), (.005, .085), (.17, .09), (-.07, 0), (.09, .005)):
        z = .095 if abs(y) > .02 else .19; R_ = A.R.uniform(.072, .082); sphere('coeur', R_ * .80, m, (x, y, z), _tour(), 16)
        for i in range(11):      # des feuilles en coupe, ondulées au bord
            a = i * 2.4 + A.R.uniform(0, .5); inc = .25 + .80 * (i / 10); g = 9; V = []; 
            for q in range(7):
                for w in range(g): t = q / 6; s = (w / (g - 1) - .5) * 2; la = -PI / 2 + .35 + t * (PI * .62) ; e = R_ * (.86 + .30 * inc * t ** 1.6 + .035 * math.sin(s * 9 + i) * t ** 2); lo = s * 1.05 * math.sin(.35 + t * 1.5) ** .6; V.append((e * math.cos(la) * math.cos(lo), e * math.cos(la) * math.sin(lo), e * math.sin(la)))
            o = A.maille('feuille', V, [(q * g + w, q * g + w + 1, (q + 1) * g + w + 1, (q + 1) * g + w) for q in range(6) for w in range(g - 1)], m, angle=80); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .003; _cuit(o); place(o, (x, y, z), (0, 0, a))


if __name__ == '__main__':
    import arpagnon2, arpagnon as moi; LISTE = moi.LISTE      # la suite : le comptoir à grec, les maisons, le lavoir, la rue
    dos = sys.argv[1]; k, n = map(int, sys.argv[2].split('/')); seuls = sys.argv[3:]; brouillon = os.environ.get('BROUILLON')
    for j, nom in enumerate(x for x in LISTE if not seuls or x in seuls):
        if j % n != k: continue
        f, cat, quoi, res = LISTE[nom]
        try: A.neuf(j + 70); f(); A.ranger(dos, nom, cat, quoi, min(res, 1024) if brouillon else res, 1 if brouillon else 3, lot='arpagnon')
        except Exception as x:
            import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
