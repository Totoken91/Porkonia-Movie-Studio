"""Arpagnon à la finition « loupe ». Les dessins viennent d'arpagnon.py et arpagnon2.py ; ici, ce qui ne tenait pas le gros plan est refait :
pavés, tuiles et briques arrondis et cabossés, feuilles nervurées, peinture qui s'écaille, fonte, cageots agrafés, fruits. serie.py importe ce fichier en dernier."""
import math, numpy as np, bpy
import atelier as A, loupe as Q, arpagnon as Z, arpagnon2 as Y, temoins2 as T2
from arpagnon import N, TAU, une, axes, _tour, lueur, courbe
from atelier import planche, tour, tube, sphere, contour, texte, place, bois, metal, uni, pierre, verre
PI = math.pi; LISTE = {}
def asset(nom, cat=None, quoi=None):
    def d(f): v = Z.LISTE.get(nom, (None, cat, quoi, None)); LISTE[nom] = (f, cat or v[1], quoi or v[2], None); return f
    return d
def patch(**k):
    for n, f in k.items():
        for m in (Z, Y): setattr(m, n, f)

# ---------------------------------------------------------------- les blocs, taillés et non plus moulés
_blocs = Z.blocs
DOUX = {'paves': (.016, .0045, 5, 4), 'tuiles': (.005, .0016, 3, 3), 'briques': (.005, .0014, 3, 2), 'moellons': (.030, .012, 7, 5), 'voussoirs': (.030, .009, 8, 7), 'voute': (.020, .006, 10, 4), 'bandeau': (.030, .008, 10, 6), 'carreaux': (.004, .0003, 2, 2)}
LOIN = [False]      # vrai pour les toits des monuments : quatre fois moins de points par ardoise, sans dessous
def doux(nom, C, D, mat, rot, r, rel, kx, ky, bas, bombe=0.0):
    """Des blocs au dessus arrondi et cabossé, tous dans un seul maillage. r : rayon des bords ; rel : creux et bosses, en mètres."""
    C = np.asarray(C, float); n = len(C); D = np.broadcast_to(np.asarray(D, float), (n, 3)); al = A.R.random(n); r = np.minimum(r, D[:, :2].min(1) * .42); r = np.minimum(r, D[:, 2] * .9)
    fin = n < 900 and not LOIN[0]; kx, ky = (kx, ky) if fin else (1, 1) if LOIN[0] else (max(1, kx - 2), max(1, ky - 2))      # un toit entier : moins de points par tuile
    def axe(L, k): b = np.array([0, .13, .42, 1.0] if fin else [0, 1.0] if LOIN[0] else [0, .35, 1.0]); return np.concatenate([-L[:, None] / 2 + r[:, None] * b, -L[:, None] / 2 + r[:, None] + (L - 2 * r)[:, None] * (np.arange(1, k + 1) / (k + 1)), L[:, None] / 2 - r[:, None] * b[::-1]], 1)
    X, V_ = axe(D[:, 0], kx), axe(D[:, 1], ky); nx, ny = X.shape[1], V_.shape[1]; x = np.repeat(X[:, None], ny, 1); y = np.repeat(V_[:, :, None], nx, 2); R_ = r[:, None, None]
    a = np.clip(1 - (D[:, 0, None, None] / 2 - np.abs(x)) / R_, 0, 1); b = np.clip(1 - (D[:, 1, None, None] / 2 - np.abs(y)) / R_, 0, 1); h = np.hypot(a, b); k = np.where(h > 1, 1 / np.maximum(h, 1e-9), 1); x = x - np.sign(x) * R_ * a * (1 - k); y = y - np.sign(y) * R_ * b * (1 - k); h = np.minimum(h, 1); z = D[:, 2, None, None] / 2 - R_ * (1 - np.sqrt(1 - h * h)) * .85; z = z + bombe * (1 - (2 * x / D[:, 0, None, None]) ** 2)
    dec = np.stack([al * 37, al * 11 % 3, al * 23 % 5], 1); P = np.stack([x, y, z], -1).reshape(n, -1, 3); G = (P + dec[:, None]).reshape(-1, 3); g = int(A.R.integers(9999)); gr = .35 / max(.03, float(np.median(D[:, 0]))); e = (A._bruit(G, 6 * gr, g) * .6 + A._bruit(G, 22 * gr, g + 1) * .3 + A._bruit(G, 75 * gr, g + 2) * .14).reshape(n, -1) * rel; P[..., 2] += e; bo = (h > .5).reshape(n, -1); P[..., :2] += (A._bruit(G + 9, 9 * gr, g + 3).reshape(n, -1) * rel * bo)[..., None] * np.sign(P[..., :2])
    per = [j for j in range(nx)] + [i * nx + nx - 1 for i in range(1, ny)] + [(ny - 1) * nx + j for j in range(nx - 2, -1, -1)] + [i * nx for i in range(ny - 2, 0, -1)]; J = P[:, per].copy(); J[..., 2] = -D[:, 2, None] / 2; T = np.concatenate([P, J], 1); m = T.shape[1]; q0 = nx * ny; c = len(per)
    f = [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(ny - 1) for j in range(nx - 1)] + [(per[(i + 1) % c], per[i], q0 + i, q0 + (i + 1) % c) for i in range(c)]; v = T if rot is None else np.einsum('nij,nkj->nki', np.asarray(rot, float), T); v = (v + C[:, None]).reshape(-1, 3); F = (np.array(f)[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 4); F = [tuple(t) for t in F.tolist()]
    if bas and not LOIN[0]: F += [tuple(int(i * m + q0 + j) for j in range(c - 1, -1, -1)) for i in range(n)]
    o = A.maille(nom, v, F, mat, repere=(T + dec[:, None]).reshape(-1, 3), angle=62, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, m).astype(np.float32)); return o
def blocs(nom, C, D, mat, rot=None, ch=0.0, bas=False, jeu=0.0, angle=25):
    if nom not in DOUX: return _blocs(nom, C, D, mat, rot, ch, bas, jeu, angle)
    r, rel, kx, ky = DOUX[nom]; C = np.asarray(C, float); return doux(nom, C, D, mat, rot, r, rel, kx, ky, bas or nom == 'tuiles', .0035 if nom == 'tuiles' else 0)

# ---------------------------------------------------------------- les feuilles
FORMES = {'feuilles': lambda t: np.sin(PI * t ** .72) ** .75, 'lierre': lambda t: np.sin(PI * t ** .62) ** .8 * (1 + .34 * np.cos(t * 13.5 + .4)), 'fleur': lambda t: np.sin(PI * np.clip(t, 0, .96) ** 1.5) ** .6, 'salade': lambda t: np.sin(PI * np.clip(t, 0, .93) ** 1.3) ** .5 * (1 + .12 * np.cos(t * 40)), 'fane': lambda t: np.sin(PI * t ** .8) * (.80 + .35 * np.cos(t * 16))}
NERVURES = [.22]      # la dentelle des petites nervures ; zéro pour un arbre entier, dont les points de texture sont trop gros pour elle
def feuillage(nom, P, D, t, mat, l=.45, pli=.25, sorte=None):
    P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); D = D / np.linalg.norm(D, axis=1)[:, None]; t = np.broadcast_to(t, (n,))[:, None]; S = np.cross(D, A.R.normal(0, 1, (n, 3))); S /= np.linalg.norm(S, axis=1)[:, None]; H = np.cross(S, D); al = A.R.random(n); w = FORMES[sorte or (nom if nom in FORMES else 'feuilles')]; k, B = (10, (-1, 0, 1)) if NERVURES[0] == 0 else (5, (-1, 0, 1)) if n > 5000 else (6, (-1, 0, 1)) if n > 2500 else (8, (-1, -.55, 0, .55, 1)) if n > 1200 and sorte is None else (23 if sorte == 'lierre' else 13, (-1, -.55, 0, .55, 1)); u = np.linspace(0, 1, k); la = np.maximum(w(u), 0) * l / 2; ro = A.R.normal(.18, .16, (n, 1)); on = A.R.uniform(0, 6, (n, 1)); V, R_ = [], []
    for i in range(k):
        for b in B: y = b * la[i]; z = pli * l * .5 * abs(b) ** 1.5 * (la[i] / l * 2) - ro * u[i] ** 2 * .55 + .045 * np.sin(on + u[i] * 9 + b * 2) * abs(b) * l; V.append(P + t * (u[i] * D + y * S + z * H)); R_.append(np.c_[u[i] * t, y * t, 0 * t] + al[:, None] * [7, 3, 5])
    q = len(B); f = [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(k - 1) for j in range(q - 1)]; v = np.stack(V, 1).reshape(-1, 3); m = k * q; F = (np.array(f)[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 4); o = A.maille(nom, v, [tuple(x) for x in F.tolist()], mat, repere=np.stack(R_, 1).reshape(-1, 3), angle=80, alea=.5); o.data.attributes['alea'].data.foreach_set('value', np.repeat(al, m).astype(np.float32)); return o
def tiges_de_feuilles(nom, P, porteurs, mat, rayons, voisins=3):
    """Une fine tige courbe entre chaque feuille et la branche la plus proche : aucune feuille ne flotte."""
    from scipy.spatial import cKDTree
    C = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in porteurs]); g = np.random.default_rng(8); n = len(P)
    _, i = cKDTree(C).query(P, k=voisins); B = C[i[np.arange(n), g.integers(0, voisins, n)]]; d = P - B; l = np.linalg.norm(d, axis=1)[:, None]; u = d / (l + 1e-9)
    x = np.cross(u, g.normal(0, 1, u.shape)); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(u, x); M = (P + B) / 2 + np.array([0, 0, 1.0]) * l * .12
    r0, r1, r2 = rayons; V = np.stack([c + r * (math.cos(a) * x + math.sin(a) * y) for c, r in ((B - u * r0, r0), (M, r1), (P + u * r2 * 3, r2)) for a in (0, TAU / 3, 2 * TAU / 3)], 1)
    F = np.array([(3 * k + j, 3 * k + (j + 1) % 3, 3 * k + 3 + (j + 1) % 3, 3 * k + 3 + j) for k in range(2) for j in range(3)])
    A.maille(nom, V.reshape(-1, 3), [tuple(q) for q in (F[None] + np.arange(n)[:, None, None] * 9).reshape(-1, 4).tolist()], mat, angle=80)
@une
def feuille(c=(.075, .165, .030), c2=(.030, .080, .016)):
    """Limbe nervuré : la nervure du milieu et ses branches se lisent dans le repère de la feuille (x : longueur, y : largeur)."""
    m = N('feuille'); al = m.alea(); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); x = m.math('SUBTRACT', s.outputs[0], m.math('MULTIPLY', al, 7.0)); y = m.math('ABSOLUTE', m.math('SUBTRACT', s.outputs[1], m.math('MULTIPLY', al, 3.0))); mi = m.seuil(y, .0011, .0004); q = m.math('FRACT', m.math('MULTIPLY', m.math('MULTIPLY_ADD', y, -.85, x), 95.0)); br = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', q, .5)), .03, .10)), .75); fi = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 420.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']; ne = m.math('ADD', mi, m.math('ADD', br, m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(fi, 0, .12)), NERVURES[0])), clamp=True)
    z = m.bruit(p, 45, 5, .62); col = m.mix(m.math('MULTIPLY_ADD', al, .75, m.math('MULTIPLY', z, .25)), c2, c); col = m.mix(m.math('MULTIPLY', m.seuil(al, .90, .97), .6), col, (.26, .22, .040)); col = m.mix(m.math('MULTIPLY', ne, .42), col, tuple(min(1, v * 1.9 + .035) for v in c)); col = m.mix(m.math('MULTIPLY', m.seuil(z, .66, .74), .55), col, (.17, .115, .030)); col = m.mix(m.math('MULTIPLY', m.creux(.05), .50), col, tuple(v * .3 for v in c2)); return Q.famille(m.fin(col, m.math('MULTIPLY_ADD', z, .22, .30), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', z, .5), ne), .0007, .7), sss=.25), 'plante')

# ---------------------------------------------------------------- les matières de la ville
F_ = Q.famille
_granit, _terre, _toile = Z.granit, Z.terre, Z.toile
def granit(*a, **k): return F_(_granit(*a, **k), 'pierre', 1.3)
def terre(*a, **k): return F_(_terre(*a, **k), 'pierre', 1.2)
def toile(*a, **k): return F_(_toile(*a, **k), 'tissu', 1.3)
def joint(): return uni('sable', (.115, .098, .076), .92, .1, 90, .004, c2=(.050, .046, .034))
@une
def crepi(c=(.66, .57, .43), sale=.6):
    """Enduit à la chaux : grain de sable, nuages, coulures, pied mouillé, faïençage et plaques tombées qui montrent le mortier."""
    m = N('crepi'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); z = m.bruit(p, 1.6, 6, .62); f = m.bruit(p, 75, 6, .72); g = m.bruit(p, 260, 3, .6); co = m.bruit(m.rep((9, 9, .55)), 1.0, 5, .65); d = tuple(x * .66 for x in c); col = m.mix(m.seuil(z, .34, .68), c, tuple(x * y for x, y in zip(c, (.86, .82, .74)))); col = m.mix(m.math('MULTIPLY', m.seuil(g, .42, .62), .20), col, tuple(x * .72 for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(co, .50, .74), .5 * sale), col, tuple(x * y for x, y in zip(d, (.8, .78, .74)))); pied = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z, .7, s.outputs[2]), .35, .95)); col = m.mix(m.math('MULTIPLY', pied, .62 * sale), col, tuple(x * .38 for x in c))
    t = m.n('ShaderNodeTexVoronoi', {'Vector': m.n('ShaderNodeVectorMath', {0: p, 1: m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 7.0, 'Detail': 6.0}).outputs[1], 'Scale': .16}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0], 'Scale': 1.5}, feature='DISTANCE_TO_EDGE').outputs['Distance']; fi = m.math('MULTIPLY', m.seuil(t, .0045, .0008), m.seuil(m.bruit(p, .9, 3, .5), .53, .60)); col = m.mix(m.math('MULTIPLY', fi, .6), col, tuple(x * .22 for x in c)); pq = m.bruit(p, 2.3, 9, .66); tr = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', pied, .10, pq), .665, .672), min(1, sale * 1.5)); col = m.mix(tr, col, m.mix(f, (.20, .17, .13), (.36, .31, .24))); col = m.mix(m.math('MULTIPLY', m.creux(.09), .60), col, tuple(x * .28 for x in c))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY_ADD', f, .8, z), m.math('MULTIPLY', g, .35)), m.math('ADD', m.math('MULTIPLY', tr, 1.8), m.math('MULTIPLY', fi, 1.2))); return F_(m.fin(col, .90, 0, m.relief(h, .0050, .8)), 'pierre', 1.5)
@une
def peint(c, us=.8):
    """Bois ou fer peint au pinceau : coups de brosse, poussière dans les creux, écailles aux arêtes et quelques-unes en plein milieu, avec leur épaisseur."""
    m = N('peint'); p = m.rep(); z = m.bruit(p, 12, 5, .6); br = m.bruit(m.rep((5, 260, 260)), 1, 4, .65); g = m.bruit(p, 30, 7, .70); g2 = m.bruit(p, 130, 5, .7); col = m.mix(z, tuple(x * .72 for x in c), tuple(min(1, x * 1.14) for x in c)); col = m.mix(m.math('MULTIPLY', m.seuil(br, .52, .70), .22), col, tuple(min(1, x * 1.35 + .01) for x in c)); ar = m.arete(.006)
    e = m.math('MULTIPLY', m.seuil(m.math('ADD', g, m.math('MULTIPLY_ADD', ar, .20, m.math('MULTIPLY', g2, .10))), .735 - .045 * us, .745 - .045 * us), min(1.0, us)); bord = m.math('MULTIPLY', m.seuil(m.math('ADD', g, m.math('MULTIPLY_ADD', ar, .20, m.math('MULTIPLY', g2, .10))), .715 - .045 * us, .735 - .045 * us), m.math('SUBTRACT', 1.0, e)); col = m.mix(m.math('MULTIPLY', bord, .55), col, tuple(min(1, x * 1.5 + .06) for x in c)); col = m.mix(e, col, m.mix(br, (.085, .030, .012), (.27, .105, .036)) if tuple(c) == Z.VERT or (tuple(c) == Z.BORDEAUX and us >= 1) else m.mix(br, (.13, .088, .052), (.32, .24, .155))); sl = m.math('MULTIPLY', m.seuil(m.bruit(p, 7, 7, .66), .50, .72), .30); col = m.mix(sl, col, tuple(x * .45 + .012 for x in c)); cr = m.creux(.025); col = m.mix(m.math('MULTIPLY', cr, .65), col, tuple(x * .22 for x in c))
    return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', br, .18, .34), m.math('ADD', m.math('MULTIPLY', e, .32), m.math('MULTIPLY', sl, .5))), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', br, .35), m.math('MULTIPLY', e, .9)), .0007, .8)), 'bois', .8)
@une
def fonte(rouille=.5):      # fonte moulée : peau granuleuse, arêtes polies par les pas, rouille au fond
    m = N('fonte'); p = m.rep(); z = m.bruit(p, 14, 7, .65); f = m.bruit(p, 340, 4, .65); g = m.bruit(p, 30, 8, .72); ar = m.arete(.004); cr = m.creux(.012); q = m.math('MULTIPLY', m.math('ADD', m.seuil(g, .50, .64), m.math('MULTIPLY', cr, .8), clamp=True), rouille); q = m.math('MULTIPLY', q, m.math('MULTIPLY_ADD', ar, -.9, 1.0)); col = m.mix(z, (.050, .047, .044), (.110, .103, .096)); col = m.mix(m.math('MULTIPLY', ar, .75), col, (.36, .345, .325)); col = m.mix(q, col, m.rampe(f, [(.3, (.075, .022, .009)), (.5, (.170, .058, .020)), (.7, (.30, .125, .045))])); col = m.mix(m.math('MULTIPLY', cr, .5), col, (.020, .016, .012)); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .22, .36), m.math('MULTIPLY', q, .35)), m.math('MULTIPLY_ADD', q, -.85, .85), m.relief(m.math('MULTIPLY_ADD', f, .9, z), .0011, .85)), 'metal', .7)
patch(blocs=blocs, feuillage=feuillage, feuille=feuille, granit=granit, terre=terre, toile=toile, crepi=crepi, peint=peint, joint=joint)

# ---------------------------------------------------------------- le sol
@asset('grille-egout')
def _():
    fe = fonte(.75); W, D = .52, .38
    tr = [[(x - .0105, y0 + .0105 * math.sin(t)) if False else (x + .0105 * math.cos(t), (y0 if math.sin(t) < 0 else y1) + .0105 * math.sin(t)) for t in np.linspace(0, TAU, 20, endpoint=False)] for x in np.linspace(-.19, .19, 10) for y0, y1 in ((-.125, -.020), (.020, .125))]; r = .022
    o = contour('grille', [(s * (W / 2 - .02 - r) + r * math.cos(a), u * (D / 2 - .02 - r) + r * math.sin(a)) for s, u, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in a0 * PI / 2 + np.linspace(0, PI / 2, 7)], .036, fe, ar=.0045, trous=tr); place(o, (0, 0, -.014), (-PI / 2, 0, 0)) if np.ptp([v.co.z for v in o.data.vertices]) > .1 else place(o, (0, 0, -.014))
    for s in (-1, 1): planche('cadre', (W + .05, .034, .06), fe, (0, s * D / 2, -.024), ar=.005); planche('cadre', (D - .036, .034, .06), fe, (s * W / 2, 0, -.024), (0, 0, PI / 2), .005)
    planche('fond', (W, D, .012), uni('eau-noire', (.008, .009, .009), .06, .02, 8, .0006), (0, 0, -.075), ar=.001, jeu=0); planche('puits', (W, .02, .07), fe, (0, D / 2 - .010, -.045), ar=.002); planche('puits', (W, .02, .07), fe, (0, -D / 2 + .010, -.045), ar=.002); texte('nom', 'VILLE D’ARPAGNON', .017, .0022, fe, (0, -D / 2 + .024, .0042), (-PI / 2, 0, 0), ar=.0005)
@asset('plaque-egout')
def _():
    fe = fonte(.6); tour('plaque', [(0, .004), (.235, .004, 'v'), (.238, .0085), (.262, .0085), (.265, .004), (.279, .004, 'v'), (.281, 0), (.281, -.03, 'v'), (0, -.03)], fe, n=144, lis=4, fil=False); A.PIECES[-1]; tour('cadre', [(.2835, -.03), (.2835, .002), (.2850, .005), (.318, .005), (.321, .002), (.322, -.03)], fe, n=144, lis=3, fil=False)
    for a in np.arange(0, TAU, TAU / 24):
        for r in (.045, .078, .111, .140): x, y = r * math.cos(a + (r > .07) * TAU / 48 * (int(r * 30) % 2)), r * math.sin(a + (r > .07) * TAU / 48 * (int(r * 30) % 2)); k = int(round(a / (TAU / 24))); (k % (4 if r < .05 else 2 if r < .1 else 1) == 0) and place(planche('picot', (.024, .011, .009), fe, ar=.003, jeu=0), (x, y, .0065), (0, 0, a + (PI / 4 if k % 2 else -PI / 4)))
    for i, l in enumerate('ARPAGNON · SERVICE DES EAUX · '):
        a = -i * TAU / 30 + PI / 2
        if l != ' ': texte('t', l, .044, .005, fe, (math.cos(a) * .172, math.sin(a) * .172, .006), (-PI / 2, 0, a - PI / 2), ar=.0008)
    [place(planche('prise', (.040, .016, .004), uni('noir', (.010, .009, .008), .9), (0, 0, .0036), ar=.0015, jeu=0), (.250 * s, 0, .0035), (0, 0, PI / 2)) for s in ()]; tour('oeil', [(.012, .006), (.016, .0125), (.030, .0125), (.035, .004)], fe, n=48); tour('trou', [(0, .0045), (.013, .0045)], uni('noir', (.010, .009, .008), .9), n=24, lis=1)

# ---------------------------------------------------------------- la halle
@asset('guirlande-ampoules')
def _():
    n = uni('fil', (.018, .018, .019), .62, .12, 90, .0005); la = metal('laiton'); f = lambda x: -.26 * (1 - (x / 2.3) ** 2); x = np.linspace(-2.3, 2.3, 200); tube('fil', np.stack([x, .0028 * np.cos(x * 90), f(x) + .0028 * np.sin(x * 90)], 1), .0034, n, 8); tube('fil', np.stack([x, -.0028 * np.cos(x * 90), f(x) - .0028 * np.sin(x * 90)], 1), .0034, n, 8); ve = verre('ampoule-claire', (1, .93, .78), .02)
    for s in (-1, 1): tube('crochet', [(s * 2.3 + s * .014 * math.sin(t), 0, f(2.3) + .014 * math.cos(t) + .008) for t in np.linspace(0, 5.2, 24)], .0022, metal('acier'), 8)
    for x in np.linspace(-1.95, 1.95, 7):
        z = f(x); d = len(A.PIECES); tour('douille', [(0, .010), (.009, .009), (.013, .002), (.0165, -.004, 'v'), (.0170, -.008), (.0170, -.040), (.0185, -.043), (.0185, -.049, 'v'), (.0150, -.050), (.0145, -.046), (0, -.046)], n, n=36, lis=4); [planche('nervure', (.024, .0025, .0022), n, (.0172 * math.cos(a), .0172 * math.sin(a), -.024), (0, PI / 2, a), .0008, 0) for a in np.arange(12) * TAU / 12]; [tour('filet', [(.0128, -.050 - k * .0035), (.0142, -.0515 - k * .0035), (.0128, -.053 - k * .0035)], la, n=32, lis=3) for k in range(3)]
        tour('verre', [(.0128, -.056), (.0140, -.064), (.0230, -.082), (.0300, -.100), (.0310, -.112), (.0250, -.130), (.0120, -.1405), (0, -.1425)], ve, n=48, lis=6); tour('pied', [(0, -.056), (.0045, -.058), (.0030, -.080), (.0042, -.084), (0, -.086)], verre('pied-verre', (.95, .93, .88), .1), n=20, lis=4); lu = lueur('filament', (1, .60, .22), 26); a = np.linspace(0, TAU, 90); tube('filament', np.stack([.0145 * np.cos(a * .92), .0145 * np.sin(a * .92), -.101 + .0095 * np.cos(a * 9)], 1), .00065, lu, 6); [tube('fil-fin', [(.002 * s, 0, -.084), (.010 * s, 0, -.092), (.0145 * s, 0, -.098)], .0004, metal('acier'), 6) for s in (-1, 1)]; sphere('halo', .0075, lueur('coeur-ampoule', (1, .66, .28), 7), (0, 0, -.101), n=20)
        [place(o, (x, 0, z)) for o in A.PIECES[d:]]

# ---------------------------------------------------------------- les cageots du marché
_tas = Z._tas
def tas(n, r, faire, l=.455, w=.315, z0=.028, zt=.152): return _tas(n, r, faire, l, w, z0, zt)
def cageot(t):
    def f(l=None, w=None, h=None, plein=True): T2.cageot([(t, 128, 128, 0)] if t else None, *((l, w) if l else ()))
    return f
Z._tas = tas
def fruit(nom, c, c2, f=None, rug=.2, sss=.4, **k): return Q.matiere(nom, c, c2, rug, 'lisse', 90, .0002, sss=sss, creux=.5, **k)
def garni(nom, t):
    f0 = Z.LISTE[nom][0]
    def f(): Z._cagette = Y._cagette = cageot(t); f0()
    LISTE[nom] = (f, *Z.LISTE[nom][1:3], None)
for nom, t in (('cagette', 'MARCHÉ D’ARPAGNON'), ('cagette-poireaux', 'POIREAUX · ARPAGNON')): garni(nom, t)
def pose(o, p, t, al):      # le repère suit le fruit, pas le monde : les rayures partent du pédoncule
    from mathutils import Matrix
    v, _ = Q.tableau(o.data); M_ = np.array(Matrix.Rotation(t[2], 3, 'Z') @ Matrix.Rotation(t[1], 3, 'Y') @ Matrix.Rotation(t[0], 3, 'X')); o.data.attributes['repere'].data.foreach_set('vector', ((v - np.array(p)) @ M_).astype(np.float32).ravel()); o.data.attributes['alea'].data.foreach_set('value', np.full(len(v), al, np.float32)); return M_
@asset('cagette-pommes')
def _():
    cageot('POMMES · ARPAGNON')(); g = A.R; m = N('pomme2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); lo = m.math('ARCTAN2', s.outputs[1], s.outputs[0]); q = m.n('ShaderNodeCombineXYZ', {0: m.math('MULTIPLY', m.math('COSINE', lo), 1.0), 1: m.math('SINE', lo), 2: m.math('MULTIPLY_ADD', s.outputs[2], 9.0, m.math('MULTIPLY', al, 30.0))}).outputs[0]; st = m.bruit(q, 11, 6, .72); z = m.bruit(p, 24, 5, .6); face = m.math('MULTIPLY_ADD', m.math('SINE', m.math('MULTIPLY_ADD', al, 40.0, lo)), .11, m.math('MULTIPLY_ADD', z, .30, -.15)); k = m.math('ADD', m.math('MULTIPLY_ADD', al, .30, -.15), m.math('ADD', st, face)); col = m.rampe(k, [(.30, (.60, .52, .110)), (.44, (.62, .34, .070)), (.53, (.50, .080, .026)), (.72, (.33, .016, .014))]); ped = m.math('MULTIPLY', m.seuil(m.math('SQRT', m.math('ADD', m.math('POWER', s.outputs[0], 2), m.math('POWER', s.outputs[1], 2))), .014, .004), m.seuil(m.math('MULTIPLY_ADD', st, .02, s.outputs[2]), .018, .026)); col = m.mix(m.math('MULTIPLY', ped, .8), col, (.33, .25, .085)); le = m.math('MULTIPLY', m.seuil(m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 190.0}, feature='F1').outputs['Distance'], .15, .06), .55); col = m.mix(le, col, (.74, .60, .33)); col = m.mix(m.math('MULTIPLY', m.creux(.012), .55), col, (.05, .012, .008)); m = F_(m.fin(col, m.math('MULTIPLY_ADD', z, .16, .14), 0, m.relief(m.math('ADD', z, le), .0003, .7), sss=.3), 'lisse', .8); qe = Q.matiere('queue-pomme', (.17, .095, .040), (.070, .038, .018), .75, 'bois', 300, .0006); fe = Q.matiere('oeil-pomme', (.10, .065, .030), (.035, .022, .012), .9, 'plante', 300, .0006)
    def f(p):
        t = tuple(g.uniform(-.9, .9, 2)) + (g.uniform(0, TAU),); r = g.uniform(.0325, .0360); s0 = int(g.integers(9999)); h = g.uniform(.86, .98)
        def d(v): u = v / r; c = np.hypot(u[:, 0], u[:, 1]); a = np.arctan2(u[:, 1], u[:, 0]); w = v * [1, 1, h]; w[:, :2] *= (1 + .035 * u[:, 2] + .03 * np.cos(a * 5 + s0) * np.clip(-u[:, 2] - .3, 0, 1))[:, None]; w[:, 2] -= r * .40 * np.exp(-(c / .26) ** 2) * (u[:, 2] > 0); w[:, 2] += r * .26 * np.exp(-(c / .24) ** 2) * (u[:, 2] < 0); return w + u * (r * .018 * A._bruit(u, 1.4, s0))[:, None]
        sphere('pomme', r, m, p, t, 28, d); M_ = pose(A.PIECES[-1], p, t, float(g.random())); w = lambda q: np.array(p) + M_ @ np.array(q); b = g.uniform(-.006, .006, 2); tube('queue', [w((0, 0, r * h * .56)), w((b[0] * .2, b[1] * .2, r * h * .85)), w((b[0] * .6, b[1] * .6, r * h * 1.12)), w((b[0], b[1], r * h * 1.32))], [.0011, .0009, .0010, .0016], qe, 8)
        for a in np.arange(5) * TAU / 5: tube('sepale', [w((.001 * math.cos(a), .001 * math.sin(a), -r * h * .74)), w((.0030 * math.cos(a), .0030 * math.sin(a), -r * h * .77)), w((.0045 * math.cos(a), .0045 * math.sin(a), -r * h * .735))], [.0011, .0009, .0003], fe, 5)
    tas(40, .0348, f)
@asset('cagette-pommes-de-terre')
def _():
    cageot('POMMES DE TERRE')(); g = A.R; m = N('patate2'); p = m.rep(); al = m.alea(); z = m.bruit(p, 30, 7, .66); f = m.bruit(p, 220, 5, .7); pe = m.bruit(p, 75, 6, .75); col = m.mix(m.math('MULTIPLY_ADD', al, .4, m.math('MULTIPLY', z, .7)), (.52, .345, .160), (.33, .205, .092)); col = m.mix(m.math('MULTIPLY', m.seuil(pe, .55, .60), .7), col, (.62, .46, .245)); te = m.seuil(m.math('ADD', m.bruit(p, 17, 7, .7), m.math('MULTIPLY', m.creux(.006), .25)), .52, .66); col = m.mix(m.math('MULTIPLY', te, .75), col, (.115, .078, .046)); le = m.seuil(m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 260.0}, feature='F1').outputs['Distance'], .14, .05); col = m.mix(m.math('MULTIPLY', le, .6), col, (.20, .12, .055)); col = m.mix(m.math('MULTIPLY', m.creux(.014), .6), col, (.05, .032, .020)); m = F_(m.fin(col, m.math('MULTIPLY_ADD', te, .22, .60), 0, m.relief(m.math('ADD', m.math('ADD', f, m.math('MULTIPLY', pe, .8)), le), .0009, .8), sss=.1), 'peau', .9)
    def h(p):
        a = g.uniform(.034, .050); s0 = int(g.integers(9999)); t = (g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, TAU)); e = g.normal(0, 1, (int(g.integers(6, 10)), 3)); e /= np.linalg.norm(e, axis=1)[:, None]
        def d(v):
            w = v * [a, .0295, .026]; w[:, 2] += .006 * v[:, 0] ** 2 * (1 if s0 % 2 else -1); w = w * (1 + .10 * A._bruit(v, 1.6, s0) + .03 * A._bruit(v, 5, s0 + 1))[:, None]
            for q in e: b = np.linalg.norm(v - q, axis=1); w -= v * (.0024 * np.exp(-(b / .10) ** 2) - .0010 * np.exp(-((b - .17) / .06) ** 2) * (v[:, 2] > q[2]))[:, None]
            return w
        sphere('patate', 1, m, p, t, 28, d); pose(A.PIECES[-1], p, t, float(g.random()))
    tas(40, .0335, h)
@asset('cagette-oignons')
def _():
    cageot('OIGNONS · ARPAGNON')(); g = A.R; m = N('oignon2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); lo = m.math('ARCTAN2', s.outputs[1], s.outputs[0]); fi = m.bruit(m.n('ShaderNodeCombineXYZ', {0: m.math('COSINE', lo), 1: m.math('SINE', lo), 2: m.math('MULTIPLY', s.outputs[2], 5.0)}).outputs[0], 26, 4, .7); z = m.bruit(p, 26, 5, .6); pe = m.seuil(m.math('MULTIPLY_ADD', fi, .25, m.bruit(p, 21, 7, .7)), .655, .675); col = m.mix(m.math('ADD', m.math('MULTIPLY', z, .55), m.math('MULTIPLY', fi, .45)), (.23, .070, .016), (.60, .280, .070)); col = m.mix(m.math('MULTIPLY', al, .35), col, (.42, .13, .030)); col = m.mix(m.math('MULTIPLY', pe, .85), col, (.74, .55, .27)); haut = m.seuil(s.outputs[2], .024, .034); col = m.mix(m.math('MULTIPLY', haut, .7), col, (.40, .27, .12)); col = m.mix(m.math('MULTIPLY', m.creux(.013), .55), col, (.05, .018, .008)); m = F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', fi, .20, .14), m.math('MULTIPLY', pe, -.05)), 0, m.relief(m.math('MULTIPLY_ADD', fi, 1.0, m.math('MULTIPLY', pe, -1.6)), .0006, .8), sss=.25), 'plante', .7); ra = Q.matiere('racine', (.46, .37, .23), (.25, .18, .10), .85, 'bois', 300, .0005); pl = Q.matiere('pelure', (.62, .33, .10), (.36, .15, .040), .40, 'plante', 260, .0006, sss=.5)
    def f(p):
        t = tuple(g.uniform(-.8, .8, 2)) + (g.uniform(0, TAU),); r = g.uniform(.0315, .0360); s0 = int(g.integers(9999)); h = g.uniform(.80, .95)
        def d(v): a = np.arctan2(v[:, 1], v[:, 0]); k = v[:, 2]; w = np.stack([v[:, 0] * r, v[:, 1] * r, k * r * h], 1) * (1 + .012 * np.cos(a * 9 + s0) + .02 * A._bruit(v, 1.5, s0))[:, None]; w[:, 2] += .017 * np.clip(k, 0, 1) ** 30 + .006 * np.clip(k, 0, 1) ** 6; return w
        sphere('oignon', 1, m, p, t, 28, d); M_ = pose(A.PIECES[-1], p, t, float(g.random())); w = lambda q: np.array(p) + M_ @ np.array(q); tube('col', [w((0, 0, r * h + .006)), w((.001, 0, r * h + .018)), w((.004 * g.normal(), .004 * g.normal(), r * h + .028))], [.0060, .0040, .0012], pl, 10, tors=1.5); [tube('racine', [w((.002 * math.cos(a), .002 * math.sin(a), -r * h * .97)), w((.005 * math.cos(a), .005 * math.sin(a), -r * h - .004)), w((.009 * math.cos(a + .5), .009 * math.sin(a + .5), -r * h - g.uniform(.002, .009)))], [.0006, .0005, .0002], ra, 4) for a in g.uniform(0, TAU, 14)]
    tas(40, .0342, f)

@asset('cagette-carottes')
def _():
    cageot('CAROTTES · ARPAGNON')(); g = A.R; m = N('carotte2'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); al = m.alea(); an = m.bruit(m.n('ShaderNodeCombineXYZ', {0: m.math('MULTIPLY', s.outputs[0], 9.0), 1: m.math('MULTIPLY', s.outputs[1], 9.0), 2: m.math('MULTIPLY', s.outputs[2], 210.0)}).outputs[0], 1, 3, .6); cer = m.seuil(an, .60, .66); z = m.bruit(p, 28, 6, .65); te = m.seuil(m.bruit(p, 40, 7, .72), .60, .68); col = m.mix(m.math('MULTIPLY_ADD', al, .4, m.math('MULTIPLY', z, .6)), (.80, .230, .020), (.62, .130, .010)); col = m.mix(m.math('MULTIPLY', cer, .50), col, (.42, .100, .018)); col = m.mix(m.math('MULTIPLY', te, .55), col, (.16, .085, .040)); col = m.mix(m.math('MULTIPLY', m.creux(.012), .6), col, (.10, .025, .006)); m = F_(m.fin(col, m.math('MULTIPLY_ADD', te, .25, .34), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', z, .4), cer), .0010, .8), sss=.3), 'peau', .8)
    rad = Q.matiere('radicelle', (.62, .30, .10), (.35, .16, .05), .8, 'bois', 300, .0004); ti = Q.matiere('tige-fane', (.12, .26, .050), (.06, .15, .028), .5, 'plante', 200, .0005, sss=.3); P, D, T = [], [], []
    for q in range(3):
        for i in range(13):
            x = -.205 + i * .034 + g.normal(0, .003); y = g.normal(0, .010) + .012; z = .046 + q * .036 + .010 * math.cos(x * 8); l = g.uniform(.17, .205); r = g.uniform(.0135, .0180); s0 = int(g.integers(9999)); ro = (PI / 2 + g.normal(0, .05), 0, g.normal(0, .07)); c = g.normal(0, .010, 2)
            def d(v, l=l, s0=s0, c=c, r=r): t = v[:, 2] / l; a = np.arctan2(v[:, 1], v[:, 0]); k = 1 + .07 * A._bruit(np.c_[np.cos(a), np.sin(a), v[:, 2] * 28], 1.5, s0) + .030 * A._bruit(np.c_[0 * a, 0 * a + 1, v[:, 2] * 170], 1.4, s0 + 1); w = v * np.c_[k, k, np.ones(len(v))]; b = np.sin(PI * np.clip(t, 0, 1)); w[:, 0] += c[0] * b; w[:, 1] += c[1] * b; return w
            o = tour('carotte', [(0, 0), (.0010, .002), (.0018, .012), (.0045, .032), (.0080, .065), (r * .82, l * .66), (r, l * .92), (r * .86, l * .985), (r * .45, l + .001), (0, l - .003)], m, n=30, lis=5, fil=False, deforme=d); w = tube('radicelle', [(0, 0, .002), (.002, 0, -.012), (g.normal(0, .006), g.normal(0, .006), -.030)], [.0011, .0006, .0002], rad, 5); [tube('radicelle', [(math.cos(a) * r * .7, math.sin(a) * r * .7, h), (math.cos(a) * r * 1.5, math.sin(a) * r * 1.5, h - .006)], [.0005, .0002], rad, 4) for a, h in zip(g.uniform(0, TAU, 5), g.uniform(.05, l * .8, 5))]
            for o_ in A.PIECES[-7:]: place(o_, (x, y + .105, z), ro)
            e = np.array([x - math.sin(ro[2]) * -l, y + .105 - l, z])
            for k in range(6):      # chaque fane : une tige arquée, des folioles de chaque côté, de plus en plus courtes
                b = np.array([g.normal(0, .42), -1.0, g.uniform(.05, .85)]); b /= np.linalg.norm(b); L_ = g.uniform(.10, .155); u = np.linspace(0, 1, 12); C = e + np.outer(u * L_, b) - np.array([0, 0, 1.0]) * (L_ * .55 * u ** 2.2)[:, None]; tube('tige', C, np.interp(u, [0, 1], [.0016, .0005]), ti, 6); lat = np.cross(b, [0, 0, 1.0]); lat /= np.linalg.norm(lat)
                for j in range(4, 12):
                    for sg in (-1, 1): P.append(C[j]); D.append(b * .75 + lat * sg + g.normal(0, .25, 3)); T.append(.034 * (1.15 - .75 * (j - 4) / 8))
                P.append(C[-1]); D.append(b); T.append(.026)
    feuillage('fane', np.array(P), np.array(D), np.array(T), feuille((.095, .27, .040), (.040, .130, .020)), .34, .15)
@asset('cagette-choux')
def _():
    cageot('CHOUX · ARPAGNON')(.56, .40); g = A.R; m = N('chou2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); u, w = s.outputs[0], s.outputs[1]; aw = m.math('ABSOLUTE', w); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 95.0}, feature='DISTANCE_TO_EDGE').outputs['Distance']; ne = m.math('SUBTRACT', 1.0, m.seuil(v, 0, .13)); mi = m.seuil(aw, .0042, .0016); q = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('MULTIPLY', m.math('MULTIPLY_ADD', aw, -.95, m.math('MULTIPLY_ADD', m.bruit(p, 16, 3, .5), .030, u)), 46.0)), .5)); br = m.math('SUBTRACT', 1.0, m.seuil(q, .03, .11)); to = m.math('ADD', mi, m.math('ADD', m.math('MULTIPLY', br, .75), m.math('MULTIPLY', ne, .38)), clamp=True); z = m.bruit(p, 30, 5, .6); col = m.mix(m.math('MULTIPLY_ADD', al, .65, m.math('MULTIPLY', z, .35)), (.060, .165, .040), (.165, .320, .085)); col = m.mix(m.math('MULTIPLY', to, .62), col, (.46, .58, .27)); col = m.mix(m.math('MULTIPLY', m.seuil(z, .68, .75), .4), col, (.30, .27, .10)); col = m.mix(m.math('MULTIPLY', m.creux(.022), .60), col, (.020, .055, .014)); m = F_(m.fin(col, m.math('MULTIPLY_ADD', z, .2, .36), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', m.seuil(v, 0, .35), .9), m.math('MULTIPLY', to, .5)), .0016, .8), sss=.25), 'plante')
    def feuille_(R_, la0, la1, ou, fr, al_, s0):      # une feuille cloquée : nervure au milieu, bord froncé, elle s'ouvre d'autant plus qu'elle est vieille
        n, k = 26, 23; t, h = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k), indexing='ij'); la = la0 + (la1 - la0) * t; e = R_ * (1 + ou * t ** 2.4); lo = h * 1.25 * np.sin(np.clip(.28 + t * 1.75, 0, PI - .55)) ** .6; loc = np.stack([t * R_ * 1.9, h * R_ * 1.1 * np.sin(np.clip(.28 + t * 1.75, 0, PI - .5)), 0 * t], -1).reshape(-1, 3); cl = np.abs(A._bruit(loc, 62, s0)).reshape(n, k); mid = np.exp(-(h / .07) ** 2); e = e + R_ * (.040 * cl * (1 - mid) - .025 * mid) + R_ * fr * np.sin(h * 17 + s0 + 3 * np.sin(h * 5)) * t ** 5 + R_ * fr * .8 * np.sin(t * 13 + s0) * np.abs(h) ** 6; c = np.cos(la) * e; V = np.stack([c * np.cos(lo), c * np.sin(lo), np.sin(la) * e], -1).reshape(-1, 3); f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n - 1) for j in range(k - 1)]; o = A.maille('feuille', V, f, m, repere=loc, angle=85); x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = .0016; Z._cuit(o); o.data.attributes['alea'].data.foreach_set('value', np.full(len(o.data.vertices), al_, np.float32)); return o
    for x, y in ((-.185, -.095), (0, -.095), (.185, -.09), (-.18, .095), (.005, .095), (.185, .095), (-.09, 0), (.095, .002)):
        z = .108 if abs(y) > .02 else .205; R_ = g.uniform(.072, .080); t = tuple(g.uniform(-.35, .35, 2)) + (g.uniform(0, TAU),); d = len(A.PIECES); sphere('coeur', R_ * .90, m, n=20)
        for i in range(12):
            k = i / 11; r = R_ * (.93 + .16 * k); o = feuille_(r, -1.35, 1.95 - 1.35 * k, .02 + .42 * max(0, k - .35) ** 1.5, .010 + .055 * k ** 2, float(np.clip(.95 - .9 * k + g.normal(0, .08), 0, 1)), int(g.integers(9999))); place(o, rot=(0, 0, i * 2.4 + g.uniform(0, .4)))
        [place(o, (x, y, z), t) for o in A.PIECES[d:]]

# ---------------------------------------------------------------- les étals et le grec
def _treteaux(W, H, D, mat, plateau):
    n = 5; l = D / n; [planche('plateau', (W, l - .003, .030), plateau, (0, -D / 2 + (i + .5) * l, H - .015 + A.R.normal(0, .0008)), ar=.004, jeu=.002, coupes=18) for i in range(n)]
    for x in (-W * .36, W * .36):
        for s in (-1, 1): [planche('pied', (H * 1.0, .042, .032), mat, (x + u * .10, s * D * .36, (H - .03) / 2), (0, PI / 2 + u * .20, 0), .004) for u in (-1, 1)]; tour('boulon', [(.011, 0), (.011, .005, 'v'), (.006, .007), (0, .008)], metal('acier'), (x + s * .0, s * (D * .36 + .016), H - .10), (-s * PI / 2, 0, 0), n=6, lis=2)
        planche('barre', (D * .9, .05, .05), mat, (x, 0, H - .055), (0, 0, PI / 2), .005); planche('barre', (D * .72, .034, .024), mat, (x - .055, 0, H * .38), (0, 0, PI / 2), .004); y = np.linspace(-1, 1, 30); [tube('chaine', np.stack([x + (.045 * np.cos(np.arange(30) * PI)) * 0 + y * .085, 0 * y + s * D * .30, H * .30 - .05 * (1 - y ** 2)], 1), .003, metal('acier'), 6) for s in (-1, 1)]
patch(_treteaux=_treteaux)
@une
def rotie():      # la viande de la broche : croûte brune et grillée dehors, rose là où le couteau vient de passer, gras qui perle
    m = N('rotie'); p = m.rep(); al = m.alea(); z = m.bruit(p, 11, 6, .65); f = m.bruit(m.rep((55, 55, 210)), 1, 5, .7); g = m.bruit(p, 70, 6, .72); k = m.math('MULTIPLY_ADD', z, .70, m.math('MULTIPLY_ADD', al, .30, m.math('MULTIPLY', f, .24))); col = m.rampe(k, [(.36, (.060, .018, .007)), (.46, (.230, .070, .022)), (.56, (.430, .165, .062)), (.66, (.60, .315, .175)), (.80, (.72, .48, .345))]); gr = m.math('MULTIPLY', m.seuil(g, .60, .66), .60); col = m.mix(gr, col, (.72, .50, .28)); br = m.math('MULTIPLY', m.seuil(g, .40, .33), .75); col = m.mix(br, col, (.040, .013, .006)); col = m.mix(m.math('MULTIPLY', m.creux(.010), .70), col, (.075, .020, .008)); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', f, .26, .14), m.math('MULTIPLY', br, .25)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', f, .8), m.math('MULTIPLY', g, .9)), .0032, .9), sss=.3), 'peau', 1.2)
Y.rotie = rotie
@asset('broche-grec')
def _():
    d0 = len(A.PIECES); Z.LISTE['broche-grec'][0](); vieux = [o for o in A.PIECES if o.name.startswith('tranche')]; v = rotie(); g = A.R
    for o in vieux: A.PIECES.remove(o); bpy.data.objects.remove(o)
    n = 54; H = .62; E = H / n
    for i in range(n):
        t = i / (n - 1); r = np.interp(t, [0, .10, .45, .85, 1], [.085, .116, .127, .148, .118]); s0 = int(g.integers(1 << 30)); co = g.normal(0, .004, 2)
        def d(p, r=r, s0=s0, co=co):
            a = np.arctan2(p[:, 1], p[:, 0]); h = np.hypot(p[:, 0], p[:, 1]); c = np.c_[np.cos(a), np.sin(a), 0 * a]; q = r * (1 + .050 * A._bruit(c, 2.0, s0) + .034 * A._bruit(c, 8, s0 + 1) + .018 * A._bruit(np.c_[c[:, :2], p[:, 2] * 40], 26, s0 + 2)); q = np.minimum(q, r * (1.02 + .02 * np.sin(a * 2 + t * 5))); return np.c_[p[:, 0] * q + co[0], p[:, 1] * q + co[1], p[:, 2] * (1 + .35 * A._bruit(c, 5, s0 + 4) * h) + .011 * h ** 2 * A._bruit(c, 2, s0 + 3) + .004 * h ** 6 * A._bruit(c, 11, s0 + 5)]
        tour('tranche', [(0, -E * .3), (.90, -E * .3), (.97, 0), (1.0, E * .5), (.975, E * 1.05), (.91, E * 1.35), (0, E * 1.35)], v, (0, -.12, .185 + t * H), n=100, lis=3, deforme=d, fil=False, angle=75)
    for i in range(26): a = g.uniform(PI, TAU); z = g.uniform(.03, .032); tube('lamelle', [(.10 * math.cos(a) * u + g.normal(0, .004) + .05 * math.cos(a), -.12 + .10 * math.sin(a) * u - .03 + g.normal(0, .004), z + .004 * math.sin(u * 5 + i)) for u in np.linspace(.8, 1.25, 7)], .008, v, section=[(-1, -.2), (0, -.3), (1, -.2), (1, .2), (0, .3), (-1, .2)], angle=70, tors=g.uniform(-.5, .5))
@asset('caisse-enregistreuse')
def _():
    Z.LISTE['caisse-enregistreuse'][0]()
    for o in A.PIECES:
        n = o.name.split('.')[0]; z = np.mean([v.co.z for v in o.data.vertices])
        if n in ('vitre', 'cadre', 'prix', 'marque'): place(o, (0, -.0125, 0))
    laque = Q.matiere('laque-beige', (.40, .345, .215), (.34, .29, .175), .34, 'metal', 70, .00015, force=.45, creux=.45, tache=.12)      # de la tôle laquée, pas du bois peint
    for o in A.PIECES:
        if o.name.split('.')[0] == 'corps': o.data.materials.clear(); o.data.materials.append(laque)
    p0 = lambda i, j: np.array([-.145 + i * .034, -.158, .270]) + np.array([0, .547, .837]) * (j - 2) * .027 + np.array([0, -.837, .547]) * .0162; cl, no = Q.matiere('blanc-touche', (.75, .70, .58), (.6, .55, .42), .5), Q.matiere('noir-touche', (.02, .02, .02), (.03, .03, .03), .5)
    for i in range(8):
        for j in range(5): k = 2 if i == 7 else (3 if i == 6 else (j + i) % 2); t = '+-×%='[j] if i == 7 else ('CTSRV'[j] if i == 6 else str((j * 2 + i) % 10)); texte('chiffre', t, .0135, .0005, cl if k in (0, 2) else no, tuple(p0(i, j) - np.array([0, .547, .837]) * .0040), (-math.asin(.547), 0, 0), ar=.0001)
from loupe import famille
from arpagnon import Matrix, Vector
maille = A.maille
@une
def viande():
    m = N('porc2'); p = m.rep(); al = m.alea(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); fi = m.bruit(m.rep((60, 520, 520)), 1, 4, .65); z = m.bruit(p, 55, 5, .6); f = m.bruit(p, 420, 3, .6); bo = m.seuil(m.math('ABSOLUTE', s.outputs[1]), .0050, .0092); k = m.math('ADD', m.math('MULTIPLY', z, .62), m.math('ADD', m.math('MULTIPLY', fi, .30), m.math('MULTIPLY_ADD', al, .22, m.math('MULTIPLY', bo, -.24)))); col = m.rampe(k, [(.24, (.050, .014, .006)), (.38, (.24, .070, .022)), (.52, (.50, .215, .095)), (.66, (.66, .385, .235)), (.80, (.80, .600, .440))]); gras = m.seuil(m.bruit(m.rep((40, 210, 210)), 1, 3, .5), .60, .68); col = m.mix(m.math('MULTIPLY', gras, .60), col, (.86, .70, .50)); epi = m.seuil(m.bruit(p, 620, 1, .5), .715, .74); col = m.mix(m.math('MULTIPLY', epi, .8), col, (.10, .045, .012)); cr = m.creux(.008); col = m.mix(m.math('MULTIPLY', cr, .55), col, (.10, .024, .008)); return famille(m.fin(col, m.math('MULTIPLY_ADD', f, .34, m.math('MULTIPLY_ADD', gras, -.10, .17)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', fi, .9), m.math('ADD', m.math('MULTIPLY', z, .5), m.math('MULTIPLY', epi, .3))), .0011, .9), sss=.4), 'peau', .5)
def bande(nom, P, W_, larg, ep, mat, na=9, ond=0., gr=0):      # une lamelle : axe P, normales W_, bords déchirés
    P = np.asarray(P); n = len(P); Tg = np.gradient(P, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]; S = np.cross(Tg, W_); S /= np.linalg.norm(S, axis=1)[:, None]; H_ = np.cross(S, Tg); s = np.linspace(-1, 1, na); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, rp = [], []
    for face in (1, -1):
        for i in range(n):
            bo = np.array([1 + .22 * math.sin(L_[i] * 260 + gr) + .13 * math.sin(L_[i] * 700 + gr * 3), 1 + .22 * math.sin(L_[i] * 230 + gr * 2) + .13 * math.sin(L_[i] * 610 + gr)]) * math.sin(math.pi * (.10 + .80 * i / (n - 1))) ** .5
            for c in s: l_ = larg * c * bo[int(c > 0)]; e = ep * (1 - .75 * abs(c) ** 3) * (.55 + .45 * math.sin(math.pi * (.08 + .84 * i / (n - 1)))); hh = ond * math.sin(L_[i] * 330 + gr) * c * c * np.sign(c) + .0006 * math.sin(L_[i] * 480 + c * 4 + gr); V.append(P[i] + S[i] * l_ + H_[i] * (face * e + hh)); rp.append((L_[i], l_, face * ep))
    K = n * na; F1 = [(i * na + c, i * na + c + 1, (i + 1) * na + c + 1, (i + 1) * na + c) for i in range(n - 1) for c in range(na - 1)]; F_ = F1 + [tuple(K + x for x in f[::-1]) for f in F1] + [(i * na, (i + 1) * na, K + (i + 1) * na, K + i * na) for i in range(n - 1)] + [(K + i * na + na - 1, K + (i + 1) * na + na - 1, (i + 1) * na + na - 1, i * na + na - 1) for i in range(n - 1)] + [tuple(c for c in range(na))[::-1] + tuple(K + c for c in range(na)), tuple((n - 1) * na + c for c in range(na)) + tuple(K + (n - 1) * na + c for c in range(na))[::-1]]; o = maille(nom, V, F_, mat, repere=np.array(rp), angle=75); bm = Q.bmesh.new(); bm.from_mesh(o.data); Q.bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
@asset('bac-porc-tranche')
def _():
    a = metal('acier', rel=.0002); g = A.R; n = 160; k = 5.0      # la cuve : un seul flan d'inox embouti, coins ronds, bord roulé
    def rc(L_, W_, r, m=n): t = np.arange(m) * TAU / m; c, s = np.cos(t), np.sin(t); e = 2 / 7.0; x = np.sign(c) * np.abs(c) ** e; y = np.sign(s) * np.abs(s) ** e; return np.stack([x * L_ / 2, y * W_ / 2], 1)
    pr = [(.02, .02, .0025), (.36, .24, .0025), (.375, .255, .0035), (.385, .265, .0080), (.402, .282, .066), (.406, .286, .0705), (.412, .292, .0725), (.445, .325, .0725), (.4505, .3305, .0710), (.4515, .3315, .0680), (.4495, .3295, .0655), (.446, .326, .0665)]; fin = []
    for (a0, b0, z0), (a1, b1, z1) in zip(pr, pr[1:]): m = max(2, int(math.dist((a0 / 2, z0), (a1 / 2, z1)) / .006)); fin += [(a0 + (a1 - a0) * i / m, b0 + (b1 - b0) * i / m, z0 + (z1 - z0) * i / m) for i in range(m)]
    fin.append(pr[-1]); V = np.concatenate([np.c_[rc(x, y, .02), np.full(n, z)] for x, y, z in fin]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(fin) - 1) for j in range(n)] + [tuple(range(n))[::-1]]; o = maille('cuve', V, [q[::-1] for q in f], a, angle=80); x = o.modifiers.new('e', 'SOLIDIFY'); x.thickness = .0012; x.offset = -1; Z._cuit(o)
    mv = viande(); jus = Q.matiere('jus-viande', (.16, .062, .014), (.075, .024, .006), .10, 'lisse', 30, .0003, sss=.2); maille('jus', np.r_[np.c_[rc(.376, .256, .02, 80), np.full(80, .0050)], [[0, 0, .0052]]], [(i, (i + 1) % 80, 80) for i in range(80)], jus)
    for i in range(330):
        x, y = g.uniform(-.165, .165), g.uniform(-.105, .105); h = (1 - (abs(x) / .19) ** 2.5) * (1 - (abs(y) / .13) ** 2.5); z = .006 + (.078 * h) * (i / 330) ** .55 + g.uniform(0, .006); l = g.uniform(.035, .072); a_ = g.uniform(0, TAU); t = np.linspace(-1, 1, 24); cb = g.uniform(-.012, .014); pe = g.uniform(-.25, .25); P = np.stack([x + math.cos(a_) * t * l / 2, y + math.sin(a_) * t * l / 2, z + .004 + cb * (1 - t * t) * .6 + pe * t * l * .25 + .0022 * np.sin(t * 5 + i)], 1); P[:, 0] = np.clip(P[:, 0], -.183, .183); P[:, 1] = np.clip(P[:, 1], -.123, .123); P[:, 2] = np.maximum(P[:, 2], .0060); W_ = np.array([g.normal(0, .35), g.normal(0, .35), 1.0]); bande('lamelle', P, np.tile(W_ / np.linalg.norm(W_), (24, 1)), g.uniform(.0070, .0125), g.uniform(.0012, .0021), mv, 7, .0018, i)

FORMES['mousse'] = lambda t: np.sin(PI * np.clip(t, .12, 1) ** .7)
NORMALE = [2]      # le côté mince de la mousse : 2 sur un toit, 1 au mur du canal, 0 au flanc du pont
def _mousse_sur(P, r, k=5):
    """De la mousse : des coussins bas, hérissés de brins, qui se touchent."""
    g = A.R; mo = Q.matiere('mousse-fond', (.050, .078, .016), (.020, .034, .008), .95, 'plante', 160, .0012); br = Q.matiere('mousse-brin', (.105, .165, .030), (.045, .085, .014), .8, 'plante', 200, .0003, sss=.3); X, D = [], []
    for p in P:
        p = np.array(p, float); a, b, c = r * g.uniform(.6, 1.6), r * g.uniform(.5, 1.0), r * .16; N_ = NORMALE[0]; a, b, c = {2: (a, b, c), 1: (a, c, b * .8), 0: (c, a, b * .8)}[N_]; aire = a * b * c / (r * .16); s0 = int(g.integers(9999)); f = lambda v: 1 + .30 * A._bruit(v, 2.2, s0) + .16 * A._bruit(v, 7, s0 + 1); sphere('mousse', 1, mo, p, n=14, deforme=lambda v: v * [a, b, c] * f(v)[:, None]); e = g.normal(0, 1, (int(1500 * aire / r / r * r / .055), 3)); e /= np.linalg.norm(e, axis=1)[:, None]; e[:, N_] = np.abs(e[:, N_]) if N_ == 2 else -np.sign(p[1]) * np.abs(e[:, 1]) if N_ == 1 else np.sign(p[0]) * np.abs(e[:, 0]); X.append(p + e * [a, b, c] * f(e)[:, None] * .97); D.append(e * [1, 1, .6] + g.normal(0, .45, e.shape) + [0, 0, .35])
    if X: X, D = np.concatenate(X), np.concatenate(D); q = min(len(X), 14000 if len(P) < 40 else 22000); i = g.permutation(len(X))[:q]; feuillage('mousse', X[i], D[i], g.uniform(.005, .011, q) * (1 if len(P) < 40 else 1.5), br, .16, .3)
patch(_mousse_sur=_mousse_sur)

def oriente(nom, n):
    f0 = Z.LISTE[nom][0]
    def f(): NORMALE[0] = n; f0(); NORMALE[0] = 2
    LISTE[nom] = (f, *Z.LISTE[nom][1:3], None)
oriente('canal', 1); oriente('pont-pierre', 0)
@une
def carreau():      # vitre vue du dehors : la pièce sombre, un voilage aux plis inégaux qui tombe des deux côtés
    m = N('carreau'); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}); x = m.math('ABSOLUTE', s.outputs[0]); on = m.bruit(m.rep((7, 7, 1.2)), 1, 3, .55); ph = m.math('MULTIPLY_ADD', on, 26.0, m.math('MULTIPLY', s.outputs[0], 95)); pl = m.math('MULTIPLY_ADD', m.math('SINE', ph), .5, .5); z = m.bruit(p, 3, 4, .6); bord = m.math('MULTIPLY_ADD', s.outputs[2], .16, m.math('MULTIPLY_ADD', on, .10, .05)); r = m.seuil(m.math('SUBTRACT', x, bord), 0.0, .006); fil = m.math('MULTIPLY_ADD', m.bruit(m.rep((420, 420, 60)), 1, 2, .5), .30, .85); vo = m.mix(m.math('MULTIPLY', pl, fil), (.250, .235, .205), (.58, .55, .48)); col = m.mix(r, m.mix(z, (.010, .013, .018), (.045, .053, .064)), vo); sale = m.math('MULTIPLY', m.creux(.05), .6); col = m.mix(sale, col, (.20, .185, .155)); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', r, .10, .05), m.math('MULTIPLY', sale, .4)), 0, m.relief(m.math('MULTIPLY', pl, r), .004, .6)), 'lisse', .5)
patch(carreau=carreau)

# ---------------------------------------------------------------- la fourgonnette : tout ce qui n'était que peint devient une pièce posée sur la tôle
import bmesh
from mathutils import Vector as V3
def arrondi(P, r, n=8):
    P = np.asarray(P, float); o = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); th = math.acos(np.clip(u @ v, -1, 1)); d = min(r / math.tan(th / 2), .45 * min(np.linalg.norm(a - b), np.linalg.norm(c - b))); rr = d * math.tan(th / 2); m = (u + v) / np.linalg.norm(u + v); ce = b + m * rr / math.sin(th / 2); p, q = b + u * d - ce, b + v * d - ce; a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + PI) % TAU - PI; o += [ce + rr * np.array([math.cos(a0 + da * t), math.sin(a0 + da * t)]) for t in np.linspace(0, 1, n)]
    return np.array(o)
def rentre(P, d):      # le même contour convexe, d mètres plus petit
    P = np.asarray(P, float); s = np.sign(sum(P[i - 1][0] * P[i][1] - P[i - 1][1] * P[i][0] for i in range(len(P)))); L_ = []
    for i in range(len(P)): a, b = P[i], P[(i + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]) * s; L_.append((a + n * d, t))
    o = []
    for i in range(len(P)): (a, t), (b, u) = L_[i - 1], L_[i]; k = np.linalg.solve(np.array([t, -u]).T, b - a)[0]; o.append(a + t * k)
    return np.array(o)
class Tole:
    """La coque : on y pose des pièces dessinées à plat, vues de côté (x, z), de face ou de derrière (y, z)."""
    def __init__(s, o):
        from mathutils.bvhtree import BVHTree
        from scipy.spatial import cKDTree
        v, f = Q.tableau(o.data); s.v = v; s.n = Q.normales(v, f); s.t = cKDTree(v); s.b = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
    def point(s, vue, u, z):
        o, d = {'g': ((u, -2, z), (0, 1, 0)), 'd': ((u, 2, z), (0, -1, 0)), 'av': ((-1.5, u, z), (1, 0, 0)), 'ar': ((6, u, z), (-1, 0, 0))}[vue]; h = s.b.ray_cast(V3(o), V3(d))[0]
        if h is None: q = s.v[s.t.query(np.array(o) + np.array(d) * (1.2 if vue in 'gd' else 2.5))[1]]; h = V3(q)
        w, i = s.t.query(np.array(h), k=14); k = np.exp(-(w / .03) ** 2); n = (s.n[i] * k[:, None]).sum(0); return np.array(h), n / np.linalg.norm(n)
    def pose(s, nom, vue, P, ep, mat, h=0.0, trous=(), ar=None, pas=.05):
        o = contour(nom, [tuple(p) for p in P], ep, mat, ar=ep * .4 if ar is None else ar, trous=[[tuple(p) for p in q] for q in trous]); bm = bmesh.new(); bm.from_mesh(o.data); P = np.asarray(P)
        for k, ax in ((0, (1, 0, 0)), (1, (0, 0, 1))):
            for c in np.arange(P[:, k].min() + pas, P[:, k].max() - pas * .3, pas): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(c, 0, 0) if k == 0 else (0, 0, c), plane_no=ax)
        plat = {}
        for v in bm.verts:
            x, y, z = v.co; c = (round(x, 4), round(z, 4)); p, n = plat.setdefault(c, s.point(vue, x, z)); v.co = V3(p + n * (h - y))
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); f = max(bm.faces, key=lambda f: f.calc_area()); c = f.calc_center_median(); bm.free(); w, n = Q.tableau(o.data), None; N_ = Q.normales(*w); m = np.mean([a @ s.n[i] for a, i in zip(N_[::7], s.t.query(w[0][::7])[1])])
        if m < 0: o.data.flip_normals()
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40)); return o
    def vitre(s, vue, P, r=.05, joint=.018):
        noir = Q.matiere('joint-vitre', (.016, .016, .017), (.030, .029, .028), .62, 'lisse', 160, .0003); ve = vitrage(); e = rentre(P, -joint * .8); s.pose('joint', vue, arrondi(e, r + joint * .6), .011, noir, .003, [arrondi(rentre(P, joint * .5), r)]); s.pose('vitre', vue, arrondi(P, r + .004), .005, ve, .0025, ar=.001)
@une
def vitrage():      # verre trempé un peu fumé : très lisse, une poussière qui s'arrête où passe l'essuie-glace, quelques traces
    m = N('vitrage'); p = m.rep(); z = m.bruit(p, 6, 6, .65); f = m.bruit(p, 130, 4, .7); po = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', f, .25, z), .50, .95), .10); po = m.math('ADD', po, m.math('MULTIPLY', m.creux(.04), .5), clamp=True); col = m.mix(z, (.008, .011, .012), (.017, .023, .025)); col = m.mix(po, col, (.15, .135, .11)); return F_(m.fin(col, m.math('MULTIPLY_ADD', po, .5, .035), 0), 'lisse', .25)
def disque(x, z, r, n=48): return [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, TAU, n, endpoint=False)]
rect = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def van(nom):
    f0 = Z.LISTE[nom][0]
    def f():
        f0(); g = A.R; [place(o, (0, 2.05, 0)) for o in A.PIECES]; [place(o, rot=(0, 0, -PI / 2)) for o in A.PIECES]; coque = next(o for o in A.PIECES if o.name.startswith('coque')); t = Tole(coque); deb = len(A.PIECES)
        pl = uni('plastique', (.028, .029, .031), .55, .1, 90, .0008); ch = metal('acier', rel=.0002); no = Q.matiere('trou-noir', (.006, .006, .006), (.010, .010, .010), .9); caisse = Q.matiere('laque', (.33, .34, .345) if nom == 'fourgonnette' else (.70, .69, .65), (.27, .28, .285) if nom == 'fourgonnette' else (.60, .585, .54), .28, 'metal', 60, .00012, force=.35); og = uni('cligno', (.75, .26, .02), .12)
        for c in 'gd':
            t.vitre(c, [(1.33, 1.17), (1.78, 1.62), (2.22, 1.64), (2.22, 1.17)], .035); t.pose('montant', c, arrondi(rect(1.52, 1.165, 1.545, 1.40), .004), .010, pl, .004)      # le petit triangle de glace fixe
            t.pose('baguette', c, arrondi(rect(1.20, .595, 2.27, .705), .025), .022, pl, .008, ar=.009); t.pose('baguette', c, arrondi(rect(2.315, .595, 2.84, .705), .025), .022, pl, .008, ar=.009); t.pose('bas', c, arrondi(rect(1.22, .245, 2.84, .335), .02), .026, pl, .008, ar=.010)
            for x in (2.135, 3.40): t.pose('creux', c, arrondi(rect(x - .088, .950, x + .088, 1.022), .028), .004, no, .000); p, n = t.point(c, x, .990); o = sphere('poignee', 1, pl, n=30, deforme=lambda v: np.sign(v) * np.abs(v) ** .62 * [.080, .0085, .0165] + np.c_[0 * v[:, 0], -.010 * (1 - np.abs(v[:, 0]) ** 2.5) * 0, 0 * v[:, 0]]); place(o, tuple(p + n * .024)); [place(planche('patte', (.018, .030, .020), pl, ar=.004, jeu=0), tuple(p + n * .012 + np.array([k * .066, 0, 0]))) for k in (-1, 1)]
            p, n = t.point(c, 2.26, .992); tour('serrure', [(0, .004), (.0035, .004, 'v'), (.004, .006), (.011, .006), (.013, .003), (.013, -.004)], ch, tuple(p), tuple(V3(n).to_track_quat('Z', 'Y').to_euler()), 40, 4); t.pose('cligno', c, arrondi(rect(1.045, .845, 1.105, .885), .012), .016, og, .004, ar=.006)
            t.pose('rail', c, arrondi(rect(2.95, 1.128, 3.97, 1.152), .006), .012, pl, .003); [t.pose('charniere', c, arrondi(rect(1.150, z, 1.185, z + .07), .006), .016, caisse, .004) for z in (.52, .88)]
        gomme = uni('pneu', (.018, .018, .019), .8, .1, 80, .002)
        for x in (.80, 3.26):
            for s, c in ((-1, 'g'), (1, 'd')):
                P = []
                for a in np.linspace(math.radians(-14), math.radians(194), 60): p, n = t.point(c, x + .412 * math.cos(a), .33 + .412 * math.sin(a)); P.append([x + .397 * math.cos(a), p[1] + s * .001, max(.33 + .397 * math.sin(a), .20)])
                P = np.array(P); P[:, 1] = np.convolve(np.pad(P[:, 1], 4, 'edge'), np.ones(9) / 9, 'valid'); tube('aile', P, .021, pl, 14)
                k = np.arange(64) * TAU / 64; y0 = s * .745      # la bande de roulement : trois rangs de pavés décalés
                for r, (dy, l) in enumerate(((-.062, .046), (0, .052), (.062, .046))): q = k + r * TAU / 128 * (r % 2); _blocs('sculptures', np.c_[x + .3245 * np.cos(q), np.full(64, y0 + dy), .324 + .3245 * np.sin(q)], (l, .0235, .010), gomme, axes(np.c_[np.sin(q) * -.25, np.ones(64), np.cos(q) * .25], np.c_[np.cos(q), 0 * q, np.sin(q)]), ch=.0018, bas=False)
                for i, l in enumerate('DOUZI RADIAL · 165 R13 · '):
                    if l == ' ': continue
                    a = -i * TAU / 40 + 2.2; o = texte('marque', l, .028, .0024, gomme, ar=.0004); place(o, (0, 0, .262), (0, 0, 0)); place(o, rot=(0, -a + PI / 2, 0)); place(o, (0, 0, 0), (0, 0, 0 if s < 0 else PI)); place(o, (x, y0 + s * .1032, .324))
                for a in np.arange(4) * TAU / 4 + .4: o = tour('ecrou', [(.010, 0), (.010, .010), (.008, .013), (0, .014)], ch, n=6, lis=2, angle=25); place(o, (x + .040 * math.cos(a), y0 + s * .062, .324 + .040 * math.sin(a)), (-s * PI / 2, 0, 0))
                tube('valve', [(x + .188 * .8, y0 + s * .070, .324 - .188 * .6), (x + .180 * .8, y0 + s * .092, .324 - .180 * .6)], .0035, pl, 10)
        t.pose('trappe', 'd', disque(3.66, .93, .082), .006, no, .000); t.pose('trappe', 'd', disque(3.66, .93, .077), .008, caisse, .0025); t.pose('trappe-prise', 'd', arrondi(rect(3.715, .915, 3.731, .945), .006), .004, no, .0065)
        t.vitre('av', [(-.61, 1.14), (.61, 1.14), (.53, 1.66), (-.53, 1.66)], .06, .022); t.pose('vignette', 'av', arrondi(rect(.40, 1.19, .47, 1.26), .008), .001, Q.matiere('vignette', (.12, .34, .16), (.16, .40, .20), .5, 'papier'), .0056, ar=.0002); t.pose('retro-int', 'av', arrondi(rect(-.055, 1.575, .055, 1.625), .015), .001, no, .0054, ar=.0002)
        t.pose('calandre', 'av', arrondi(rect(-.355, .652, .355, .788), .03), .020, pl, .006, [arrondi(rect(-.335, .670, .335, .770), .018)], ar=.007); t.pose('calandre-fond', 'av', arrondi(rect(-.34, .665, .34, .775), .02), .003, no, .002, ar=.001); [t.pose('lame', 'av', arrondi(rect(-.338, z, .338, z + .011), .003), .014, pl, .008, ar=.004) for z in (.683, .705, .727, .749)]; t.pose('ecusson', 'av', [(.048 * math.cos(a), .720 + .030 * math.sin(a)) for a in np.arange(60) * TAU / 60], .012, ch, .018, ar=.005)
        for s in (-1, 1): t.vitre('ar', [(s * .07, 1.12), (s * .66, 1.12), (s * .60, 1.62), (s * .07, 1.62)][::s], .035); [t.pose('charniere', 'ar', arrondi(rect(min(s * .700, s * .755), z, max(s * .700, s * .755), z + .055), .008), .022, caisse, .006, ar=.007) for z in (.62, 1.02, 1.58) if z != 1.02]
        t.pose('creux', 'ar', arrondi(rect(.05, .905, .27, .995), .03), .004, no, .000); p, n = t.point('ar', .16, .955); o = sphere('poignee', 1, pl, n=30, deforme=lambda v: np.sign(v) * np.abs(v) ** .62 * [.0085, .095, .018]); place(o, tuple(p + n * .024)); t.pose('eclairage', 'ar', arrondi(rect(-.17, .585, .17, .625), .012), .026, pl, .008, ar=.008)
        tube('echappement', courbe([(3.4, -.42, .22), (3.9, -.44, .215), (4.12, -.44, .20)], 30), .024, metal('acier', rouille=.5), 20); tube('antenne', [(1.72, .0, 1.72), (1.86, .0, 1.99), (2.02, 0, 2.28)], [.0045, .003, .0016], pl, 10); tour('pied-antenne', [(0, 0), (.020, 0, 'v'), (.019, .008), (.010, .020), (0, .024)], pl, (1.725, 0, 1.722), (0, .4, 0), 30, 4)
        ve = verre('glace-phare', (.97, .985, 1.0), .015); ch = Q.matiere('parabole', (.82, .83, .85), (.70, .71, .73), .10, 'lisse', 40, .00005, met=1.0, force=.2)
        for o in [o for o in A.PIECES[:deb] if o.name.split('.')[0] == 'pneu']:      # tour() ferme les profils ouverts : on rouvre le pneu, sinon il cache l'enjoliveur
            v, _ = Q.tableau(o.data); c = (v.min(0) + v.max(0)) / 2; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if np.hypot(f.calc_center_median().x - c[0], f.calc_center_median().z - c[2]) < .195], context='FACES'); bm.to_mesh(o.data); bm.free()
        for o in [o for o in A.PIECES[:deb] if o.name.split('.')[0] == 'phare']:
            v, _ = Q.tableau(o.data); c = v.mean(0); s = 1 if c[1] > 0 else -1; o.data.materials.clear(); o.data.materials.append(ch); o.data.vertices.foreach_set('co', (c + (v - c) * [.80, .955, .94] + [.012, 0, 0]).astype(np.float32).ravel()); q = o.copy(); q.data = o.data.copy(); q.name = 'glace'; bpy.context.scene.collection.objects.link(q); q.data.materials.clear(); q.data.materials.append(ve); w = c + (v - c) * 1.012; w[:, 0] += .0014 * np.sin(v[:, 1] * 420) * (v[:, 0] < c[0]); q.data.vertices.foreach_set('co', w.astype(np.float32).ravel()); A.PIECES.append(q); tour('bol', [(0, .0), (.020, .004), (.052, .024), (.066, .046), (.070, .047)], ch, (c[0] - .030, c[1], c[2]), (0, -PI / 2, s * -.2), 56, 6); sphere('ampoule', .013, verre('ampoule-phare', (1, .97, .9), .2), (c[0] - .052, c[1], c[2]), n=20)
        [bpy.data.objects.remove(o) for o in [o for o in A.PIECES if o.name.split('.')[0] == 'reflecteur'] if A.PIECES.remove(o) is None]
        [place(o, rot=(0, 0, PI / 2)) for o in A.PIECES]; [place(o, (0, -2.05, 0)) for o in A.PIECES]
    LISTE[nom] = (f, *Z.LISTE[nom][1:3], None)
van('fourgonnette'); van('fourgonnette-boucherie')
@asset('lierre')
def _():
    f1 = Z.feuillage; vu = {}
    def noter(nom, P, D, t, mat, l=.45, pli=.25): vu['P'] = np.asarray(P); return feuillage(nom, P, D, t, mat, 1.0, .3, 'lierre')
    Z.feuillage = Y.feuillage = noter
    try: Z.LISTE['lierre'][0]()
    finally: Z.feuillage = Y.feuillage = f1
    ti = [o for o in A.PIECES if o.name.startswith('tige')]; tiges_de_feuilles('petioles', vu['P'], ti, ti[0].data.materials[0], (.0016, .0012, .0009))

@asset('applique-lanterne')
def _():
    Z.LISTE['applique-lanterne'][0](); o = next(o for o in A.PIECES if o.name.startswith('ampoule')); v, _ = Q.tableau(o.data); c = v.mean(0); A.PIECES.remove(o); bpy.data.objects.remove(o); d = len(A.PIECES); no = uni('douille', (.018, .018, .019), .5); la = metal('laiton'); k = 1.75
    tour('douille', [(0, -.012), (.016, -.012), (.0170, -.008), (.0170, .040), (.0185, .043), (.0185, .049, 'v'), (.0150, .050), (0, .050)], no, n=36, lis=4); [tour('filet', [(.0128, .050 + j * .0035), (.0142, .0515 + j * .0035), (.0128, .053 + j * .0035)], la, n=32, lis=3) for j in range(3)]
    tour('verre', [(.0128, .056), (.0140, .064), (.0230, .082), (.0300, .100), (.0310, .112), (.0250, .130), (.0120, .1405), (0, .1425)], verre('ampoule-claire', (1, .93, .78), .02), n=48, lis=6); a = np.linspace(0, TAU, 90); tube('filament', np.stack([.0145 * np.cos(a * .92), .0145 * np.sin(a * .92), .101 + .0095 * np.cos(a * 9)], 1), .00065, lueur('filament', (1, .60, .22), 26), 6); sphere('halo', .0075, lueur('coeur-ampoule', (1, .66, .28), 7), (0, 0, .101), n=20)
    [place(o, (c[0], c[1], c[2] - .175), ech=k) for o in A.PIECES[d:]]
    tube('anneau', [(.022 * math.cos(t), -.62, .128 + .022 * math.sin(t)) for t in np.linspace(0, TAU, 40, endpoint=False)], .0045, metal('fer', martele=.3), 12, True)
def fourche(L, axes_, pas=.014, tours=45):
    """Le tronc, ses grosses branches et ses racines fondus en un seul volume. L'écorce suit l'axe de chaque branche (axes_ : points, rayons, longueur au départ, sens) et se mélange d'une branche à l'autre."""
    V, F, d = [], [], 0
    for o in L: V.append(np.array([o.matrix_world @ x.co for x in o.data.vertices])); F += [tuple(i + d for i in p.vertices) for p in o.data.polygons]; d += len(V[-1])
    mat = L[0].data.materials[0]; me = bpy.data.meshes.new('t'); me.from_pydata(np.concatenate(V).tolist(), [], F); t = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(t)
    m = t.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = pas; m = t.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = tours
    n = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); v = np.array([x.co[:] for x in n.vertices]); f = [tuple(p.vertices) for p in n.polygons]; bpy.data.objects.remove(t); D, R_ = [], []
    for P, r, s0, sens in axes_:
        a, b = P[:-1], P[1:]; ab = b - a; l = np.linalg.norm(ab, axis=1); u = np.clip(((v[:, None] - a) * ab).sum(2) / l ** 2, 0, 1); c = a + u[..., None] * ab; e = np.linalg.norm(v[:, None] - c, axis=2) - (r[:-1] + u * (r[1:] - r[:-1])); k = e.argmin(1); q = np.arange(len(v)); o = v - c[q, k]
        D.append(e[q, k]); R_.append(np.c_[s0 + sens * (np.r_[0, np.cumsum(l)][k] + u[q, k] * l[k]), o[:, 0], o[:, 1]])
    D = np.array(D); w = np.exp(-(D - D.min(0)) / .02); w /= w.sum(0); rep = (w[..., None] * np.array(R_)).sum(0)
    for o in L: A.PIECES.remove(o); bpy.data.objects.remove(o)
    A.maille('branche', v, f, mat, repere=rep, angle=80)
@asset('arbre')
def _():
    """Le tilleul : des feuilles dentelées, et une brindille qui relie chacune à sa branche (aucune ne flotte)."""
    NERVURES[0] = 0.0; f1 = Z.feuillage; vu = {}
    def noter(nom, P, *a, **k): vu['P'] = np.asarray(P); return f1(nom, P, *a, **k)
    f2 = Y.tube; gros = []
    def suivre(nom, q, r, *a, **k):
        o = f2(nom, q, r, *a, **k); q = np.asarray(q, float); r = np.broadcast_to(np.asarray(r, float), (len(q),))
        if nom == 'racine' or r[0] > .09:
            t = gros[0][1][0] if gros else q; i = np.linalg.norm(t - q[0], axis=1).argmin(); gros.append((o, (q, r, *((.30, -1) if nom == 'racine' else (np.linalg.norm(np.diff(t[:i + 1], axis=0), axis=1).sum(), 1)))))
        return o
    Z.feuillage = Y.feuillage = noter; Y.tube = suivre
    try: Z.LISTE['arbre'][0]()
    finally: NERVURES[0] = .22; Z.feuillage = Y.feuillage = f1; Y.tube = f2
    fourche([o for o, _ in gros], [x for _, x in gros])
    br = [o for o in A.PIECES if o.name.startswith('branche')]
    tiges_de_feuilles('brindilles', vu['P'], [o for o in br if len(o.data.vertices) < 400], br[0].data.materials[0], (.0030, .0020, .0010), 6)
