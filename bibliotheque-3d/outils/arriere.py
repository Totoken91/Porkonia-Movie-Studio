"""L'Arrière-Service, secteur du Guichet Zéro (Porkopédia) : cloisons au papier peint à groins, faux plafond, néons, moquette humide, guichet, machine à jetons.
Tout se pose sur une trame de 20 cm, celle des groins : le motif se raccorde d'un module à l'autre. Cloisons : longueur le long de x, face vers -y, 20 cm d'épaisseur, 2,50 m de haut.
Plafonds et néons : le dessous est à z = 0, à poser à 2,50 m. Moquettes : le dessus est à z = 0."""
import math, os, numpy as np, bpy
import atelier as A, loupe as Q, blend as L
from arpagnon import N, TAU, une
PI = math.pi; LISTE = {}; F_ = Q.famille; HM = 2.5; EP = .20
def asset(nom, cat, quoi):
    def d(f): LISTE[nom] = (f, cat, quoi, None); return f
    return d
CAT = 'arriere-service'

# ---------------------------------------------------------------- les matières
def _image_groins(n=1024):
    """Le relief du papier : deux groins par carré de 20 cm, en quinconce. Un bourrelet ovale, deux narines bombées."""
    nom = 'groins_releves'; im = bpy.data.images.get(nom)
    if im: return im
    y, x = np.mgrid[0:n, 0:n] * .2 / n; z = np.zeros((n, n))
    for cx, cy in ((.05, .05), (.15, .15)):
        u = (x - cx + .1) % .2 - .1; v = (y - cy + .1) % .2 - .1; r = (abs(u / .030) ** 2.4 + abs(v / .021) ** 2.4) ** (1 / 2.4); e = (r - 1) * .0225; g = np.exp(-(e / .0030) ** 2) + .22 * (e < 0) * (1 - np.exp(-(e / .0030) ** 2))
        for k in (-1, 1): g = np.maximum(g, .95 * np.exp(-(((u - k * .0095) / .0040) ** 2 + (v / .0044) ** 2)))
        z = np.maximum(z, g)
    a = np.ones((n, n, 4), np.float32); a[..., :3] = z[..., None]; im = bpy.data.images.new(nom, n, n, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(a.ravel()); im.pack(); return im
def _at(m, n): return m.n('ShaderNodeAttribute', attribute_name=n).outputs['Fac']
@une
def papier(sale=.5, coul=(.56, .505, .195)):
    """Papier peint jauni, groins gaufrés, grain de papier crêpé, coulures d'humidité. Repère : s le long du mur, z la hauteur. « bord » éteint les taches près des raccords."""
    m = N('papier_groins'); p = m.rep(); im = m.n('ShaderNodeTexImage', {0: m.rep((5, 5, 0))}, interpolation='Cubic'); im.image = _image_groins(); g = m.math('ADD', im.outputs[0], 0)
    b = _at(m, 'bord'); z = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs[1]; gr = m.bruit(p, 420, 3, .6); cr = m.bruit(m.rep((150, 90, 1)), 1, 5, .68); la = m.bruit(p, 1.5, 5, .6); nu = m.bruit(m.rep((11, 1.6, 1)), 1, 5, .6)
    fil = m.bruit(m.rep((9, .42, 1)), 1, 2, .5); fin = m.bruit(m.rep((46, 1.5, 1)), 1, 6, .7); ou = m.seuil(m.bruit(m.rep((1.15, .28, 1)), 1, 2, .5), .53 - (.11 if sale > .9 else 0), .63 - (.11 if sale > .9 else 0)); haut = m.seuil(z, .15, 2.6)
    co = m.math('MULTIPLY', m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', fil, .62), m.math('MULTIPLY', fin, .38)), .535, .60), ou), m.math('MULTIPLY_ADD', haut, .75, .25)); co = m.math('MULTIPLY', m.math('MULTIPLY', co, b), sale * 1.7, clamp=True)
    bas = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(m.math('ADD', z, m.math('MULTIPLY', m.math('SUBTRACT', m.bruit(m.rep((7, 2.2, 1)), 1, 6, .68), .5), .55)), .06, .34)), .25 + sale * .5)      # l'eau de la moquette remonte sous la plinthe
    c = m.mix(m.math('MULTIPLY', m.seuil(la, .34, .68), b), coul, tuple(x * y for x, y in zip(coul, (.90, .885, .80)))); c = m.mix(m.math('MULTIPLY', m.seuil(nu, .42, .70), .30), c, tuple(x * y for x, y in zip(coul, (1.10, 1.11, 1.20)))); c = m.mix(m.math('MULTIPLY', m.seuil(cr, .45, .72), .16), c, tuple(x * .62 for x in coul))
    c = m.mix(m.math('MULTIPLY', m.seuil(g, .25, .85), .24), c, tuple(min(1, x * 1.16) for x in coul)); tour = m.math('MULTIPLY', m.seuil(g, .02, .12), m.math('SUBTRACT', 1.0, m.seuil(g, .12, .45))); c = m.mix(m.math('MULTIPLY', tour, .30), c, tuple(x * y for x, y in zip(coul, (.68, .62, .45))))
    le = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('MULTIPLY', m.n('ShaderNodeSeparateXYZ', {0: p}).outputs[0], 1 / .6)), .5)); le = m.math('SUBTRACT', 1.0, m.seuil(le, .0006, .0016)); c = m.mix(m.math('MULTIPLY', le, .35), c, tuple(x * .55 for x in coul))      # le raccord des lés, tous les 60 cm
    c = m.mix(m.math('MULTIPLY', co, .80), c, (.330, .225, .040)); c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', co, m.seuil(fin, .50, .62)), .5), c, (.19, .115, .020)); c = m.mix(m.math('MULTIPLY', bas, .55), c, (.300, .215, .060))
    h = m.math('ADD', m.math('MULTIPLY', g, 1.0), m.math('ADD', m.math('MULTIPLY', cr, .34), m.math('SUBTRACT', m.math('MULTIPLY', gr, .12), m.math('MULTIPLY', le, .25))))
    return F_(m.fin(c, m.math('SUBTRACT', .80, m.math('MULTIPLY', co, .22)), 0.0, m.relief(h, .0032, .95)), 'papier', .9)
@une
def plinthe_():
    m = N('plinthe_brune'); p = m.rep(); z = m.bruit(m.rep((3, 40, 40)), 1, 6, .62); f = m.bruit(p, 9, 6, .6); ar = m.arete(.003); c = m.mix(z, (.085, .047, .020), (.150, .088, .038)); c = m.mix(m.math('MULTIPLY', m.seuil(f, .48, .70), .5), c, (.060, .036, .018)); c = m.mix(m.math('MULTIPLY', ar, .5), c, (.24, .155, .075))
    return F_(m.fin(c, m.math('MULTIPLY_ADD', z, .2, .42), 0.0, m.relief(z, .0006, .8)), 'bois', .8)
def _ronds(m, C, ech=1.0, flou=.0, dist=.17):
    """Auréoles d'eau : (x, y, rayon). Renvoie le dedans et le liseré."""
    d = m.rep(); w = m.n('ShaderNodeTexNoise', {'Vector': d, 'Scale': 5.5 * ech, 'Detail': 6.0, 'Roughness': .62}).outputs[1]; w = m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeVectorMath', {0: w, 1: (.5, .5, .5)}, operation='SUBTRACT').outputs[0], 1: (dist, dist, 0)}, operation='MULTIPLY').outputs[0]; q = m.n('ShaderNodeVectorMath', {0: d, 1: w}, operation='ADD').outputs[0]; i_, l_ = 0.0, 0.0
    for x, y, r in C:
        e = m.math('DIVIDE', m.n('ShaderNodeVectorMath', {0: m.n('ShaderNodeVectorMath', {0: q, 1: (1, 1, 0)}, operation='MULTIPLY').outputs[0], 1: (x, y, 0)}, operation='DISTANCE').outputs['Value'], r); i_ = m.math('MAXIMUM', i_, m.math('SUBTRACT', 1.0, m.seuil(e, .90 - flou, 1.0 + flou * .3)))
        for k, f in ((.93, 1.0), (.66, .55), (.40, .35)): l_ = m.math('MAXIMUM', l_, m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', e, k)), .0, .075)), f))
    return i_, l_
def dalle_(nom, c=(.60, .585, .50), C=(), jaune=0.0):
    """Dalle minérale : vermiculures, trous d'épingle, jaunissement par nuages, auréoles."""
    if nom in A._M: return A._M[nom]
    m = N(nom); p = m.rep(); al = m.alea(); f = m.bruit(p, 160, 4, .62); pi = m.seuil(m.bruit(p, 330, 1, .5), .665, .70); ve = m.seuil(m.bruit(m.n('ShaderNodeVectorMath', {0: p, 1: (1, 1, 1)}, operation='MULTIPLY').outputs[0], 62, 2, .5, 1.6), .645, .685); nu = m.bruit(p, 2.6, 6, .62); cr = m.creux(.012); tr = m.math('MAXIMUM', pi, ve)
    k = m.mix(m.seuil(nu, .34, .70), c, tuple(x * y for x, y in zip(c, (.93, .90, .80)))); k = m.mix(m.math('MULTIPLY', al, .22), k, tuple(x * y for x, y in zip(c, (.86, .84, .74)))); k = m.mix(m.math('MULTIPLY', m.seuil(f, .40, .70), .12), k, tuple(x * .7 for x in c))
    if jaune: k = m.mix(m.math('MULTIPLY', m.math('MULTIPLY_ADD', m.seuil(m.bruit(p, 1.7, 6, .6), .32, .66), .55, .45), jaune), k, (.50, .385, .165))
    if C: i, l = _ronds(m, C); k = m.mix(m.math('MULTIPLY', i, .48), k, (.46, .335, .150)); k = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', i, m.seuil(nu, .45, .62)), .40), k, (.34, .215, .080)); k = m.mix(m.math('MULTIPLY', l, .78), k, (.245, .135, .040))
    k = m.mix(m.math('MULTIPLY', tr, .62), k, tuple(x * .30 for x in c)); k = m.mix(m.math('MULTIPLY', cr, .35), k, tuple(x * .45 for x in c)); A._M[nom] = F_(m.fin(k, .88, 0.0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', f, .35), m.math('MULTIPLY', tr, 1.1)), .0020, .9)), 'pierre', .6); return A._M[nom]
@une
def barre_():
    m = N('ossature_laquee'); p = m.rep(); z = m.bruit(p, 3, 6, .62); f = m.bruit(p, 90, 4, .6); q = m.seuil(m.bruit(p, 16, 8, .72), .625, .68); c = m.mix(z, (.40, .375, .275), (.30, .275, .185)); c = m.mix(m.math('MULTIPLY', q, .8), c, (.150, .075, .030)); return F_(m.fin(c, m.math('MULTIPLY_ADD', f, .15, .42), 0.0, m.relief(m.math('MULTIPLY', q, f), .0006, .8)), 'metal', .5)
def tole_(): return Q.matiere('tole_laquee', (.70, .70, .66), (.60, .59, .53), .32, 'metal', 90, .0002, creux=.5)
def moquette_(nom='moquette', eau=0.0, tache=.6, taches=()):
    """Moquette bouclée brune : la boucle, le passage, les taches ; « eau » la noircit et la fait luire."""
    if nom in A._M: return A._M[nom]
    m = N(nom); p = m.rep(); b = _at(m, 'bord'); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 250.0}, feature='F1'); d = v.outputs['Distance']; co = m.n('ShaderNodeSeparateXYZ', {0: v.outputs['Color']}).outputs[0]; f = m.bruit(p, 300, 4, .7); ch = m.bruit(p, 26, 6, .68); gr = m.bruit(p, 1.9, 6, .60); gr2 = m.bruit(p, 5.5, 6, .64)
    c = m.mix(co, (.100, .054, .018), (.205, .116, .041)); c = m.mix(m.math('MULTIPLY', m.seuil(d, .35, .85), .60), c, (.035, .017, .006)); c = m.mix(m.math('MULTIPLY', m.seuil(ch, .46, .68), .45), c, (.220, .130, .050)); c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', m.seuil(gr2, .48, .66), .45), b), c, (.085, .042, .014))
    w = m.math('MULTIPLY', m.seuil(m.math('MULTIPLY_ADD', gr2, .30, m.math('MULTIPLY', gr, .70)), .505, .60), m.math('MULTIPLY', b, tache)); r = .93
    if taches: i, l = _ronds(m, taches, .55, .55, .42); w = m.math('MAXIMUM', w, m.math('MULTIPLY', i, .9)); c = m.mix(m.math('MULTIPLY', l, .22), c, (.24, .165, .085))
    c = m.mix(m.math('MULTIPLY', w, .66), c, (.040, .020, .008))
    if eau: e = m.math('MULTIPLY', w, eau); r = m.math('MULTIPLY_ADD', e, -.32, .93); c = m.mix(m.math('MULTIPLY', e, .45), c, (.022, .012, .006))
    h = m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', 1.0, d), .9), m.math('ADD', m.math('MULTIPLY', f, .5), m.math('MULTIPLY', ch, .6))); A._M[nom] = F_(m.fin(c, r, 0.0, m.relief(h, .0042, 1.0 if not eau else .8)), 'tissu', 1.1); return A._M[nom]
@une
def laiton_vieux():
    """Laiton patiné d'après le tirage rapproché : brun olive, doré aux arêtes, taches sombres, raies fines, piqûres."""
    m = N('laiton_guichet'); p = m.rep(); z = m.bruit(p, 9, 7, .64); t = m.seuil(m.bruit(p, 17, 5, .58), .50, .66); f = m.bruit(p, 260, 4, .6); br = m.bruit(m.rep((700, 14, 700)), 1, 3, .62); ar = m.arete(.011); cr = m.creux(.02); pq = m.seuil(m.bruit(p, 620, 2, .5), .70, .745)
    c = m.mix(m.seuil(z, .32, .70), (.400, .275, .105), (.235, .155, .055)); c = m.mix(m.math('MULTIPLY', t, .62), c, (.120, .085, .042)); c = m.mix(m.math('MULTIPLY', ar, .85), c, (.80, .60, .285)); c = m.mix(m.math('MULTIPLY', cr, .75), c, (.085, .055, .022)); c = m.mix(m.math('MULTIPLY', pq, .6), c, (.06, .04, .02))
    r = m.math('ADD', m.math('MULTIPLY_ADD', br, .16, .25), m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', t, .14), m.math('MULTIPLY', m.seuil(z, .35, .7), .10)), m.math('MULTIPLY', ar, .09))); return F_(m.fin(c, r, m.math('SUBTRACT', .97, m.math('MULTIPLY', cr, .5)), m.relief(m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', br, .22), m.math('MULTIPLY', f, .05)), m.math('MULTIPLY', pq, .7)), .0004, .7)), 'metal', .6)
@une
def nickel_use():
    m = N('acier_levier'); p = m.rep(); z = m.bruit(p, 24, 6, .62); br = m.bruit(m.rep((16, 800, 800)), 1, 3, .6); ar = m.arete(.002); cr = m.creux(.008); c = m.mix(m.seuil(z, .35, .68), (.56, .50, .42), (.36, .29, .205)); c = m.mix(m.math('MULTIPLY', ar, .7), c, (.78, .73, .64)); c = m.mix(m.math('MULTIPLY', cr, .8), c, (.06, .04, .025)); return F_(m.fin(c, m.math('MULTIPLY_ADD', br, .18, .17), .96, m.relief(br, .0003, .7)), 'metal', .5)
@une
def bois_noirci():
    """La poignée : bois laqué noir, écaillé là où la main passe."""
    m = N('bois_noirci'); p = m.rep(); z = m.bruit(m.rep((14, 60, 60)), 1, 6, .66); e = m.seuil(m.math('ADD', z, m.math('MULTIPLY', m.arete(.003), .2)), .655, .70); f = m.bruit(m.rep((30, 700, 700)), 1, 3, .6); c = m.mix(z, (.012, .0095, .0085), (.030, .022, .018)); c = m.mix(m.math('MULTIPLY', e, .75), c, (.155, .080, .036)); return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', f, .12, .20), m.math('MULTIPLY', e, .30)), 0.0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', f, .2), e), .0005, .8)), 'bois', .5)
@une
def bois_jeton():
    """Bois dense verni puis poli par les mains : chair brune mouchetée, pores noirs, arêtes éclaircies, crasse dans la gravure."""
    m = N('bois_de_jeton'); p = m.rep(); z = m.bruit(p, 30, 7, .66); g = m.bruit(p, 190, 5, .66); po = m.seuil(m.bruit(m.rep((330, 1100, 700)), 1, 2, .55), .615, .68); fi = m.bruit(m.rep((18, 260, 260)), 1, 5, .66); ar = m.arete(.0030); cr = m.creux(.0055); al = m.alea()
    c = m.mix(m.seuil(m.math('ADD', m.math('MULTIPLY', z, .55), m.math('MULTIPLY', fi, .45)), .34, .66), (.115, .052, .020), (.235, .118, .050)); c = m.mix(m.math('MULTIPLY', m.seuil(g, .46, .70), .38), c, (.310, .165, .073)); c = m.mix(m.math('MULTIPLY', al, .30), c, (.20, .092, .032)); c = m.mix(m.math('MULTIPLY', po, .75), c, (.050, .020, .008)); c = m.mix(m.math('MULTIPLY', ar, .40), c, (.40, .22, .10)); c = m.mix(m.math('MULTIPLY', cr, .85), c, (.060, .026, .010))
    return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', g, .22, .27), m.math('MULTIPLY', m.math('MAXIMUM', po, cr), .25)), 0.0, m.relief(m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', g, .4), m.math('MULTIPLY', fi, .3)), m.math('MULTIPLY', po, .9)), .0005, .8)), 'bois', .9)
@une
def bois_comptoir():
    """Le comptoir : placage brun verni, brillant, usé jusqu'au bois clair sur le chant."""
    m = N('bois_comptoir'); p = m.rep(); v = m.bruit(m.rep((1.6, 30, 30)), 1, 6, .62); fi = m.bruit(m.rep((9, 420, 420)), 1, 4, .68); po = m.seuil(m.bruit(m.rep((34, 760, 760)), 1, 2, .5), .62, .68); ta = m.bruit(p, 7, 6, .62); ar = m.math('MULTIPLY', m.arete(.010), m.seuil(m.bruit(p, 26, 7, .68), .40, .60)); cr = m.creux(.02)
    c = m.rampe(m.math('ADD', m.math('MULTIPLY', v, .62), m.math('MULTIPLY', fi, .38)), [(.30, (.072, .030, .010)), (.50, (.165, .077, .027)), (.70, (.265, .135, .052))]); c = m.mix(m.math('MULTIPLY', po, .6), c, (.035, .014, .005)); c = m.mix(m.math('MULTIPLY', m.seuil(ta, .50, .72), .35), c, (.090, .040, .015)); c = m.mix(m.math('MULTIPLY', ar, .62), c, (.42, .25, .115)); c = m.mix(m.math('MULTIPLY', cr, .6), c, (.030, .014, .006))
    return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', fi, .12, .15), m.math('ADD', m.math('MULTIPLY', ar, .30), m.math('MULTIPLY', m.seuil(ta, .45, .7), .14))), 0.0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', fi, .30), m.math('ADD', m.math('MULTIPLY', po, .5), m.math('MULTIPLY', ar, .6))), .0009, .8)), 'bois', .6)

# ---------------------------------------------------------------- les cloisons
def _attr(o, n, v): a = o.data.attributes.new(n, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32).ravel()); return o
def _chemin(P, R, S=None, ferme=True, pas=.10, n=7):
    """Ligne de coins P (le dehors à droite du sens de marche), arrondis R : points, abscisse du papier. S : abscisse au départ de chaque côté."""
    P = np.asarray(P, float); k = len(P); o, s = [], []; q = 0.0; St = []
    for i in range(k): St.append(q if S is None or S[i] is None else S[i]); q = St[-1] + np.linalg.norm(P[(i + 1) % k] - P[i])
    for i in range(k if ferme else k - 1):
        a, b = P[i], P[(i + 1) % k]; l = np.linalg.norm(b - a); u = (b - a) / l; r0, r1 = (R[i] if ferme or i else 0), (R[(i + 1) % k] if ferme or i < k - 2 else 0); t = np.linspace(r0, l - r1, max(2, int(l / pas) + 1))
        for x in t: o.append(a + u * x); s.append(St[i] + x)
        if r1 and (ferme or i < k - 2):
            c = P[(i + 2) % k] if ferme else P[i + 2]; w = (c - b) / np.linalg.norm(c - b); j = (i + 1) % k; ce = b - u * r1 + w * r1; x0, x1 = St[i] + l - r1, (St[j] + r1)
            for h in np.linspace(0, PI / 2, n + 2)[1:-1]: o.append(ce - w * r1 * math.cos(h) + u * r1 * math.sin(h)); s.append(x0 + (2 * r1) * h / (PI / 2) if h < PI / 4 or abs(x1 - x0) < .05 else x1 - 2 * r1 * (1 - h / (PI / 2)))
    return np.array(o), np.array(s)
def ruban(P, R, z0, z1, mat, S=None, ferme=True, bords=(), pz=.10, **k):
    """Le papier tendu sur une section de cloison. bords : abscisses x des raccords, où les taches s'éteignent."""
    Q_, s = _chemin(P, R, S, ferme, **k); z = np.linspace(z0, z1, max(2, int((z1 - z0) / pz) + 1)); n, m_ = len(Q_), len(z); V = np.array([(x, y, h) for h in z for x, y in Q_]); rep = np.array([(a, h, 0) for h in z for a in s])
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n if ferme else n - 1)]; o = A.maille('papier', V, f, mat, repere=rep, angle=40, alea=.5); b = np.ones(len(V))
    for x in bords: b = np.minimum(b, np.clip((np.abs(V[:, 0] - x) - .02) / .28, 0, 1))
    return _attr(o, 'bord', b)
@une
def chant_(): return Q.matiere('chant_de_cloison', (.40, .37, .28), (.27, .24, .17), .9, 'pierre', 120, .0008)
def dessus(P, z, mat, bas=False):
    """Le chant d'une cloison, en haut ou sous un linteau."""
    mat = mat if bas else chant_(); V = [(*p, z) for p in P]; f = [tuple(range(len(P)))]; o = A.maille('chant', V, f if not bas else [f[0][::-1]], mat, repere=[(x, y, 0) for x, y in P], alea=.5); return _attr(o, 'bord', np.ones(len(V)))
def plinthe(P, ferme=False, h=.066, e=.011):
    """Plinthe d'onglet le long des coins P ; le dehors est à droite."""
    P = np.asarray(P, float); k = len(P); pr = np.array([(-.001, 0), (e, 0), (e, h * .88), (e - .0012, h * .95), (e - .004, h * .995), (e - .0065, h), (-.001, h)]); no = []
    d = [(P[(i + 1) % k] - P[i]) / np.linalg.norm(P[(i + 1) % k] - P[i]) for i in range(k)]; nn = [np.array([u[1], -u[0]]) for u in d]
    for i in range(k):
        a, b = (nn[i - 1], nn[i]) if ferme or 0 < i < k - 1 else ((nn[0], nn[0]) if i == 0 else (nn[k - 2], nn[k - 2])); w = a + b; no.append(w / (w @ a))
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; l = np.linalg.norm(P[j] - P[i]); t = np.linspace(0, 1, max(2, int(l / .25) + 1)); V, rep = [], []; q = len(pr)
        for x in t:
            for o_, z in pr: p = (P[i] + no[i] * o_) * (1 - x) + (P[j] + no[j] * o_) * x; V.append((*p, z)); rep.append((x * l, o_, z))
        f = [(a * q + b, (a + 1) * q + b, (a + 1) * q + b + 1, a * q + b + 1) for a in range(len(t) - 1) for b in range(q - 1)]; f += [tuple(range(q))[::-1], tuple(range((len(t) - 1) * q, len(t) * q))]
        A.maille('plinthe', V, f, plinthe_(), repere=np.array(rep) + [i * 1.7, i * .3, 0], angle=30)
RC = .009
def cloison(x0, x1, rond=(False, False), sale=.5, bords=None):
    P = [(x0, -EP / 2), (x1, -EP / 2), (x1, EP / 2), (x0, EP / 2)]; a, b = (RC if r else 0 for r in rond); ruban(P, (a, b, b, a), 0, HM, papier(sale), (x0, None, None, None), bords=[x for x, r in ((x0, rond[0]), (x1, rond[1])) if not r] if bords is None else bords); dessus(P, HM, papier(sale))
    if rond == (True, True): plinthe(P, True)
    elif rond[1]: plinthe([P[0], P[1], P[2], P[3]])
    elif rond[0]: plinthe([P[2], P[3], P[0], P[1]])
    else: plinthe(P[:2]); plinthe(P[2:])
@asset('cloison-groins', CAT, 'cloison au papier peint à groins en relief, module droit de 2 m, 2,50 m de haut, deux faces')
def _(): cloison(-1, 1, sale=.45)
@asset('cloison-groins-humide', CAT, 'cloison à groins où l’eau a coulé du plafond, module droit de 2 m')
def _(): A.neuf(23); cloison(-1, 1, sale=1.0)
@asset('cloison-groins-courte', CAT, 'cloison à groins, module droit de 1 m')
def _(): cloison(-.5, .5, sale=.45)
@asset('cloison-groins-bout', CAT, 'cloison à groins qui s’arrête net au milieu de la pièce : 1 m, le bout à droite')
def _(): cloison(-.5, .5, (False, True), sale=.6)
@asset('cloison-groins-angle', CAT, 'angle de cloison à groins : deux bras de 1 m')
def _():
    e = EP / 2; P = [(-e, -e), (1, -e), (1, e), (e, e), (e, 1), (-e, 1)]; R = (RC, 0, 0, 0, 0, 0); ruban(P, R, 0, HM, papier(.55), (-.1, None, None, None, None, None)); dessus(P[:4] + [(-e, e)], HM, papier(.55)); dessus([(-e, e), (e, e), (e, 1), (-e, 1)], HM, papier(.55)); plinthe([P[5], P[0], P[1]]); plinthe([P[2], P[3], P[4]])
@asset('pilier-groins', CAT, 'pilier carré tapissé de groins : 60 cm de côté')
def _(): P = [(-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3)]; ruban(P, (RC,) * 4, 0, HM, papier(.6), bords=()); dessus(P, HM, papier(.6)); plinthe(P, True)
@asset('cloison-groins-passage', CAT, 'cloison à groins percée d’un passage sans porte de 1,20 m, module de 3 m')
def _():
    e = EP / 2; X, a, h = 1.5, .6, 2.1; M_ = papier(.5); t = 2 * X + EP
    def s_arr(x1): return X + X + EP - x1 - X + .0      # le dos garde la même abscisse d'une tranche à l'autre, à la trame près
    for x0, x1, r in ((-X, -a, (0, RC, RC, 0)), (a, X, (RC, 0, 0, RC))): P = [(x0, -e), (x1, -e), (x1, e), (x0, e)]; ruban(P, r, 0, h, M_, (x0, None, -x1 + .2, None), bords=(-X, X))
    P = [(-X, -e), (X, -e), (X, e), (-X, e)]; ruban(P, (0,) * 4, h, HM, M_, (-X, None, -X + .2, None), bords=(-X, X)); dessus(P, HM, M_); dessus([(-a, -e), (a, -e), (a, e), (-a, e)], h, M_, True); plinthe([(-X, -e), (-a, -e), (-a, e), (-X, e)]); plinthe([(X, e), (a, e), (a, -e), (X, -e)])
def _comptoir(l, y0, y1, z, e=.042, pos=0.0):
    """Une planche vernie aux coins ronds, chant fatigué ; dessus à z."""
    n = 14; r = .022; y = [(y0, y1)]; P = [(-l / 2 + r, y0), (l / 2 - r, y0)]; P = []
    for cx, cy, a0 in ((l / 2 - r, y0 + r, -PI / 2), (l / 2 - r, y1 - r, 0), (-l / 2 + r, y1 - r, PI / 2), (-l / 2 + r, y0 + r, PI)): P += [(cx + r * math.cos(a0 + h), cy + r * math.sin(a0 + h)) for h in np.linspace(0, PI / 2, n)]
    o = A.contour('comptoir', P, e, bois_comptoir(), ar=.009, seg=5, angle=50); A.place(o, (0, 0, 0), (-PI / 2, 0, 0)); v = np.array([q.co[:] for q in o.data.vertices]); k = v[:, 1].mean()
    if abs(k - (y0 + y1) / 2) > .01: A.place(o, (0, 0, 0), (PI, 0, 0))
    A.place(o, (pos, 0, z - e / 2)); return o
@asset('guichet-zero', CAT, 'le Guichet Zéro : cloison à groins percée à hauteur de comptoir, tablette vernie ; module de 3 m, sans la machine')
def _():
    e = EP / 2; X, a, z0, z1 = 1.5, .6, .96, 1.80; M_ = papier(.75); P = [(-X, -e), (X, -e), (X, e), (-X, e)]
    for u, v in ((0, z0), (z1, HM)): ruban(P, (0,) * 4, u, v, M_, (-X, None, -X + .2, None), bords=(-X, X))
    for x0, x1, r in ((-X, -a, (0, RC, RC, 0)), (a, X, (RC, 0, 0, RC))): ruban([(x0, -e), (x1, -e), (x1, e), (x0, e)], r, z0, z1, M_, (x0, None, -x1 + .2, None), bords=(-X, X))
    dessus(P, HM, M_); dessus([(-a, -e), (a, -e), (a, e), (-a, e)], z1, M_, True); dessus([(-a, -e), (a, -e), (a, e), (-a, e)], z0, M_); plinthe(P[:2]); plinthe(P[2:]); cp = [(-a - .055, -e - .10), (a + .055, -e - .10)]
    _tablette(a, e, z0, .042)
def _tablette(a, e, z0, ep):
    """La tablette passe dans l'ouverture et déborde des deux côtés : devant de 10 cm, derrière de 28."""
    o = []; g = .055; y0, y1 = -e - .10, e + .28; r = .024; C = [(-a - g, y0, 1), (a + g, y0, 1), (a + g, -e, 0), (a - .001, -e, 0), (a - .001, e, 0), (a + g, e, 0), (a + g, y1, 1), (-a - g, y1, 1), (-a - g, e, 0), (-a + .001, e, 0), (-a + .001, -e, 0), (-a - g, -e, 0)]; P = []
    for i, (x, y, k) in enumerate(C):
        if not k: P.append((x, y)); continue
        p = np.array((x, y)); q0 = np.array(C[i - 1][:2]); q1 = np.array(C[(i + 1) % len(C)][:2]); u = (q0 - p) / np.linalg.norm(q0 - p); w = (q1 - p) / np.linalg.norm(q1 - p); c = p + (u + w) * r; P += [tuple(c - w * r * math.cos(h) - u * r * math.sin(h)) for h in np.linspace(0, PI / 2, 12)]
    o = A.contour('tablette', P, ep, bois_comptoir(), ar=.008, seg=5, angle=50); A.place(o, (0, 0, 0), (PI / 2, 0, 0)); v = np.array([q.co[:] for q in o.data.vertices])
    if abs(v[:, 1].mean() - .09) > .09: A.place(o, (0, 0, 0), (PI, 0, 0))
    A.place(o, (0, 0, z0 + ep / 2)); return o
@asset('comptoir-de-guichet', CAT, 'tablette de guichet vernie, chant usé : 1,30 m')
def _(): _comptoir(1.30, -.24, .24, .042)

# ---------------------------------------------------------------- la machine et les jetons
def _rb(p, c, d, r):      # boîte aux coins ronds
    q = np.abs(p - np.array(c)) - np.array(d) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
RJ, EJ = .0825, .046
def _bois_use(p, g):      # petites bosses de main
    r = np.random.default_rng(g); s = 0
    for k, a in ((35, .00028), (110, .00020), (300, .00012)):
        for i in range(4): s = s + a * np.sin(p @ r.normal(0, k, 3) + r.uniform(0, TAU))
    return s
def _jeton(pos=(0, 0, 0), rot=0.0, graine=1, al=.5, h=.00085):
    def sdf(p):
        q = np.hypot(p[:, 0], p[:, 1]) - RJ; z = np.abs(p[:, 2] - EJ / 2) - EJ / 2; r = .0062; d = np.minimum(np.maximum(q, z) + r, 0) + np.hypot(np.maximum(q + r, 0), np.maximum(z + r, 0)) - r; d = d + _bois_use(p, graine) * (.22 + .55 * np.exp(-((q + .002) ** 2 + (z + .002) ** 2) / .00004))
        e = (np.hypot(p[:, 0] / .032, p[:, 1] / .0195) - 1) * .0245; zt = p[:, 2] - EJ; an = np.hypot(np.abs(e) - .0026, zt) - .0016; d = np.maximum(d, -an)      # le sillon double autour du groin
        d = A.smin(d, np.maximum(np.abs(e) - .0012, np.abs(zt) - .0009), .0009)
        for k in (-1, 1): c = np.linalg.norm(p - [k * .0105, 0, EJ - .0012], axis=1); d = np.maximum(d, -(np.hypot(np.hypot(p[:, 0] - k * .0105, p[:, 1]) - .0049, zt) - .0011)); d = A.smin(d, c - .0034, .0006)
        return d
    o = A.forme('jeton', sdf, (-.087, -.087, -.003), (.087, .087, EJ + .004), h, bois_jeton(), 42000, 50); o.data.attributes['alea'].data.foreach_set('value', np.full(len(o.data.vertices), al, np.float32)); rp = o.data.attributes['repere'].data; v = np.empty(len(rp) * 3, np.float32); rp.foreach_get('vector', v); rp.foreach_set('vector', (v.reshape(-1, 3) + np.float32([graine * .37, graine * .21, graine * .13])).ravel()); return A.place(o, pos, (0, 0, rot))
@asset('jeton-de-consigne', CAT, 'jeton de consigne en bois épais, groin gravé')
def _(): _jeton(graine=3, h=.00062)
@asset('pile-de-jetons', CAT, 'trois jetons de consigne empilés, comme sur la photo du Guichet Zéro')
def _():
    for i, (x, y, r) in enumerate(((0, 0, .3), (.0035, .002, 1.9), (.007, -.002, -.06))): _jeton((x, y, i * (EJ + .0004)), r, 11 + i, (.75, .5, .2)[i])
def _vis(x, y, z, r=.0078):
    A.tour('vis', [(0, 0), (r, 0), (r, .0012), (r * .86, .0030), (r * .45, .0042), (0, .0045)], laiton_vieux(), (x, y, z), n=32, lis=3)
def _machine(jeton=True, levier=0.0):
    W, D, H = .205, .190, .362; E = .014; la = laiton_vieux(); A.contour('embase', [(-W / 2 - .020, -D / 2 - .016), (W / 2 + .030, -D / 2 - .016), (W / 2 + .030, D / 2 + .012), (-W / 2 - .020, D / 2 + .012)], .008, la, (0, 0, .004), (-PI / 2, 0, 0), ar=.0022, seg=4)
    def prof2(p):      # le flanc : dos rond devant, petit arrondi derrière
        y, z = p[:, 1] + D / 2, p[:, 2] - .008; R1, R2 = .125, .045; d = np.maximum(np.maximum(-y, y - D), np.maximum(-z - .0, z - H)); a = (y < R1) & (z > H - R1); d = np.where(a, np.hypot(y - R1, z - H + R1) - R1, d); b = (y > D - R2) & (z > H - R2); return np.where(b, np.maximum(d, np.hypot(y - D + R2, z - H + R2) - R2), d)
    def sdf(p):
        r = .0115; q, x = prof2(p) + r, np.abs(p[:, 0]) - W / 2 + r; d = np.minimum(np.maximum(q, x), 0) + np.hypot(np.maximum(q, 0), np.maximum(x, 0)) - r; d = np.maximum(d, .0085 - p[:, 2])
        d = np.maximum(d, -_rb(p, (0, -D / 2, .008 + .0335), (.0875, .0035, .0275), .003)); return np.maximum(d, -_rb(p, (0, -D / 2 + .078, .008 + .0335), (.0915, .0755, .0315), .004)) + _bois_use(p * .25, 5) * .25
    A.forme('corps', sdf, (-W / 2 - .004, -D / 2 - .004, .006), (W / 2 + .004, D / 2 + .004, H + .013), .0019, la, 60000, 38)
    A.planche('fond de goulotte', (.176, .140, .002), la, (0, -D / 2 + .078, .0148), ar=.0004, jeu=0)
    for x in (-W / 2 - .0095, W / 2 + .0185):
        for y in (-D / 2 - .0065, D / 2 + .0025): _vis(x, y, .0078)
    ac = nickel_use(); zA, yA = .255, .012; X = W / 2
    A.tour('collet', [(0, 0), (.0265, 0), (.0275, .0015), (.0275, .006), (.0262, .0085), (.0205, .0095), (.0195, .0115), (0, .0115)], ac, (X - .003, yA, zA), (0, PI / 2, 0), n=72, lis=3)
    A.tour('axe', [(0, 0), (.0165, 0), (.0165, .018), (.0150, .0192), (.0150, .0215), (.0165, .0228), (.0165, .0285), (0, .0285)], ac, (X + .006, yA, zA), (0, PI / 2, 0), n=72, lis=3)
    A.tour('moyeu', [(0, 0), (.0195, 0), (.0213, .0018), (.0213, .0400), (.0190, .0428), (.0060, .0432), (.0052, .0418), (0, .0416)], ac, (X + .033, yA, zA), (0, PI / 2, 0), n=80, lis=4)
    d0 = len(A.PIECES); A.tour('tige', [(0, .014), (.0125, .014), (.0125, .024), (.0108, .0265), (.0108, .0950), (.0128, .0965), (.0128, .1010), (0, .1010)], ac, n=64, lis=3)
    A.tour('poignee', [(0, .0985), (.0165, .0985), (.0180, .1005), (.0188, .1100), (.0205, .1350), (.0238, .1750), (.0250, .2020), (.0245, .2180), (.0210, .2310), (.0130, .2385), (0, .2405)], bois_noirci(), n=80, lis=8); A.tour('virole', [(.0120, .0965), (.0172, .0965), (.0178, .0975), (.0178, .1030), (.0172, .1040), (.0120, .1040)], ac, n=72, lis=2)
    from mathutils import Matrix
    for o in A.PIECES[d0:]: o.data.transform(Matrix.Translation((X + .054, yA, zA)) @ Matrix.Rotation(levier, 4, 'X') @ Matrix.Rotation(.035, 4, 'Y'))
    if jeton: _jeton((0, -D / 2 - .022, .0162), .8, 7, .35)
@asset('machine-a-jetons', CAT, 'machine en laiton du Guichet Zéro qui rend des jetons de consigne, levier à poignée noire, quatrième jeton à moitié sorti')
def _(): _machine()
@asset('machine-a-jetons-vide', CAT, 'la même machine, goulotte vide et levier baissé vers le client')
def _(): _machine(False, .95)

# ---------------------------------------------------------------- le plafond
LX, LY = 4 / 3, 2 / 3
def _carton(m, *k): return m
@une
def envers_(): return Q.matiere('envers_de_dalle', (.33, .31, .25), (.24, .215, .165), .92, 'pierre', 110, .0008)
def une_dalle(pos, mat, mou=0.0, g=0.0, dx=LX, dy=LY, coin=None, casse=False):
    """Une dalle : dessous à feuillure, face vers le bas, qui pend un peu si l'eau l'a prise."""
    a, b = dx / 2 - .004, dy / 2 - .004; n, k = 41, 25; X, Y = np.meshgrid(np.linspace(-a, a, n), np.linspace(-b, b, k)); w = -mou * np.cos(X / a * PI / 2) ** 1.3 * np.cos(Y / b * PI / 2) ** 1.3
    if coin: r = np.hypot((X - coin[0] * a) / dx, (Y - coin[1] * b) / dy); w = w - coin[2] * np.exp(-(r / .26) ** 2)
    V = np.stack([X, Y, w + .0045], -1).reshape(-1, 3); H_ = V + [0, 0, .016]; f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(k - 1) for i in range(n - 1)]; rep = V + [pos[0], pos[1], 0]; A.maille('dalle', V + np.array(pos), f, mat, repere=rep * [1, 1, 0], angle=60, alea=g)
    t = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]; bo = [i for i in range(n)] + [j * n + n - 1 for j in range(1, k)] + [(k - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(k - 2, 0, -1)]; m = len(bo); W = np.concatenate([H_, V[bo], H_[bo]]) + np.array(pos); q = n * k; f2 = t + [(q + i, q + (i + 1) % m, q + m + (i + 1) % m, q + m + i) for i in range(m)]; A.maille('dos', W, f2, envers_(), angle=40, alea=g)
def barre_t(l, pos, ax, mat=None):
    """Un profilé en T renversé : semelle de 24 mm, âme, bourrelet."""
    P = [(-.012, 0), (.012, 0), (.012, .0012), (.0011, .0024), (.0011, .030), (.0032, .0312), (.0032, .037), (-.0032, .037), (-.0032, .0312), (-.0011, .030), (-.0011, .0024), (-.012, .0012)]; n = len(P); T = np.linspace(-l / 2, l / 2, max(2, int(l / .2))); V = np.array([(t, y, z) for t in T for y, z in P]); f = [(i * n + (j + 1) % n, i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n)[::-1] for i in range(len(T) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(T) - 1) * n, len(T) * n))]
    o = A.maille('profile', V, f, mat or barre_(), angle=25); import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return A.place(o, pos, (0, 0, PI / 2 if ax else 0))
def plafond(mats, mous=None, vide=()):
    for j in range(4): barre_t(4.0, (0, -4 / 3 * 1.5 + j * 4 / 3 - 0.0 + 0.0, 0), False) if False else None
    for j in range(6): barre_t(4.0, (0, -2 + j * LY, 0), False)
    for i in range(3):
        for j in range(6): barre_t(LY - .0245, (-2 + i * LX, -2 + (j + .5) * LY, .0003), True)
    for i in range(3):
        for j in range(6):
            if (i, j) in vide: continue
            k = (i, j); une_dalle((-2 + (i + .5) * LX, -2 + (j + .5) * LY, 0), mats(i, j), *(mous or {}).get(k, (0.0,)), g=float(A.R.random()), **({} if True else {}))
def _D(): return dalle_('dalle_blanche'), dalle_('dalle_jaunie', (.56, .52, .38), jaune=.75)
@asset('faux-plafond', CAT, 'faux plafond de dalles minérales sur ossature, module de 4 m sur 4 : des blanches, des jaunies')
def _(): A.neuf(5); b, j = _D(); plafond(lambda i, k: j if (i * 5 + k * 3) % 7 in (1, 4) else b)
@asset('faux-plafond-taches', CAT, 'faux plafond qui a pris l’eau : auréoles brunes et dalles gondolées, module de 4 m sur 4')
def _():
    A.neuf(6); b, j = _D(); C = ((-.55, -.35, .17), (-.18, -.28, .11), (.42, -.45, .22), (.78, -.30, .13), (.30, -.05, .08), (1.15, -.62, .15), (-.9, .9, .14)); t = dalle_('dalle_auréolee', C=C, jaune=.25); plafond(lambda i, k: t if k in (1, 2, 3, 4) else (j if (i + k) % 3 == 0 else b), {(1, 2): (.030,), (2, 2): (.014,), (0, 4): (.012,)})
@asset('faux-plafond-vide-neon', CAT, 'faux plafond, module de 4 m sur 4, une case laissée vide pour y poser un néon')
def _(): A.neuf(7); b, j = _D(); plafond(lambda i, k: j if (i * 3 + k * 5) % 8 in (2, 5) else b, vide=((1, 2),))
def _seule(mat, mou=0.0, coin=None):
    une_dalle((0, 0, 0), mat, mou, .4, coin=coin)
@asset('dalle-blanche', CAT, 'dalle de faux plafond, la blanche')
def _(): _seule(dalle_('dalle_blanche'))
@asset('dalle-jaunie', CAT, 'dalle de faux plafond, la jaunie')
def _(): _seule(dalle_('dalle_jaunie', (.56, .52, .38), jaune=.75), .004)
@asset('dalle-coin-mouille', CAT, 'dalle de faux plafond, la troisième : le coin a pris l’eau')
def _(): _seule(dalle_('dalle_coin', C=((.60, .27, .30), (.34, .20, .13), (.55, -.02, .10))), .003, (1, 1, .020))
def caisson(mat_diff, tubes=False):
    """Un pavé lumineux à la taille d'une dalle : caisson de tôle, cadre, diffuseur ou tubes."""
    a, b = LX / 2 - .006, LY / 2 - .006; t = tole_(); h = .085
    for x, y, l, r in ((0, -b + .016, 2 * a, 0), (0, b - .016, 2 * a, 0), (-a + .016, 0, 2 * b - .066, PI / 2), (a - .016, 0, 2 * b - .066, PI / 2)): A.planche('cadre', (l, .032, .010), t, (x, y, .0075), (0, 0, r), ar=.0022, jeu=0, coupes=1)
    for s in (-1, 1): A.planche('flanc', (2 * a - .02, .0015, h), t, (0, s * (b - .012), .012 + h / 2), ar=.0003, jeu=0, coupes=1); A.planche('bout', (.0015, 2 * b - .027, h), t, (s * (a - .011), 0, .012 + h / 2), ar=.0003, jeu=0, coupes=1)
    A.planche('dos', (2 * a - .02, 2 * b - .022, .0015), t, (0, 0, .012 + h), ar=.0003, jeu=0, coupes=1)
    for x in (-.3, .3): A.planche('ballast', (.24, .05, .036), Q.matiere('noir_ballast', (.05, .05, .05), (.08, .08, .078), .5, 'lisse', 90, .0003), (x, 0, .012 + h + .019), ar=.003, jeu=0, coupes=1)
    if not tubes:
        q = A.maille('diffuseur', [(-a + .030, -b + .030, .0065), (-a + .030, b - .030, .0065), (a - .030, b - .030, .0065), (a - .030, -b + .030, .0065)], [(0, 1, 2, 3)], mat_diff); return q
    for i, y in enumerate((-.225, -.075, .075, .225)):
        A.planche('reflecteur', (2 * a - .05, .060, .0012), Q.matiere('reflecteur', (.82, .82, .80), (.70, .70, .66), .16, 'metal', 60, .0001), (0, y, .012 + h - .016), ar=.0003, jeu=0, coupes=1)
        for s in (-1, 1): A.planche('douille', (.022, .030, .046), Q.matiere('douille_blanche', (.72, .71, .66), (.58, .56, .48), .42, 'lisse', 80, .0002), (s * (a - .036), y, .012 + h - .036), ar=.003, jeu=0, coupes=1); A.tour('culot', [(0, 0), (.0128, 0), (.0132, .001), (.0132, .013), (.0125, .014), (0, .014)], Q.metal('acier'), (s * (a - .048) - (.014 if s > 0 else 0), y, .055), (0, PI / 2, 0), n=32, lis=2)
        if i == 2: continue
        tu = mat_diff[0] if i != 1 else mat_diff[1]; A.tour('tube', [(.0115, 0), (.0127, .002), (.0127, .004), (.0127, .02), (.0127, a), (.0127, 2 * a - .144), (.0127, 2 * a - .128), (.0127, 2 * a - .126), (.0115, 2 * a - .124)], tu, (-a + .062, y, .055), (0, PI / 2, 0), n=40, lis=2)
@une
def prisme():
    m = N('diffuseur_eteint'); p = m.rep(); v = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 130.0}, feature='F1', voronoi_dimensions='2D').outputs['Distance']; z = m.bruit(p, 3, 6, .6); q = m.seuil(m.bruit(p, 40, 2, .5), .70, .74); c = m.mix(z, (.62, .62, .55), (.50, .47, .34)); c = m.mix(m.math('MULTIPLY', q, .8), c, (.05, .04, .03)); return F_(m.fin(c, .22, 0.0, m.relief(v, .003, .8)), 'lisse', .6)
def _lum():
    m = Q.lueur_degradee('neon_jaune_vert', [(0, (.80, .86, .52)), (.10, (.95, 1.0, .72)), (.28, (1, 1, .84)), (.5, (.97, 1.0, .78)), (.72, (1, 1, .84)), (.90, (.95, 1.0, .72)), (1, (.80, .86, .52))], 6.0); return m
@asset('neon-allume', CAT, 'pavé fluorescent encastré, allumé, lumière jaune-vert ; même taille qu’une dalle')
def _(): o = caisson(_lum()); u = o.data.uv_layers.new(name='image'); u.data.foreach_set('uv', np.float32([[0, 0], [0, 1], [1, 1], [1, 0]]).ravel())
@asset('neon-eteint', CAT, 'pavé fluorescent éteint, diffuseur jauni, quelques mouches mortes dedans')
def _(): A.neuf(3); caisson(prisme())
@asset('neon-ouvert', CAT, 'pavé fluorescent sans diffuseur : trois tubes sur quatre, un seul grillé')
def _(): caisson((A.lueur('tube_allume', (1, 1, .80), 5.0), Q.matiere('tube_grille', (.55, .54, .50), (.16, .14, .12), .18, 'lisse', 9, .0001)), True)

# ---------------------------------------------------------------- le sol
def tapis(nom, l=2.0, bosse=.0012, **k):
    n = 81; x = np.linspace(-l / 2, l / 2, n); X, Y = np.meshgrid(x, x); b = np.clip((l / 2 - np.maximum(abs(X), abs(Y))) / .28, 0, 1); V = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); V[:, 2] = -.0005 + bosse * A._bruit(V, 4, 9) * b.ravel(); f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    _attr(A.maille('moquette', V, f, moquette_(nom, **k), repere=V * [1, 1, 0], angle=70, alea=.5), 'bord', b); h = l / 2
    for a in range(4): c, s = math.cos(a * PI / 2), math.sin(a * PI / 2); W = [(c * u - s * v, s * u + c * v, z) for u, v, z in ((-h, -h, -.012), (h, -h, -.012), (h, -h, -.0005), (-h, -h, -.0005))]; A.maille('tranche', W, [(0, 1, 2, 3)], Q.matiere('dossier_de_moquette', (.16, .11, .06), (.09, .06, .03), .9, 'tissu', 300, .0008))
@asset('moquette', CAT, 'moquette de bureau brune, module de 2 m sur 2')
def _(): A.neuf(2); tapis('moquette_brune', tache=.35)
@asset('moquette-humide', CAT, 'moquette humide du Guichet Zéro : grandes traînées sombres, module de 2 m sur 2')
def _(): A.neuf(2); tapis('moquette_humide', eau=.45, tache=1.0)
@asset('moquette-trempee', CAT, 'moquette trempée, l’eau affleure et fait des auréoles, module de 2 m sur 2')
def _(): A.neuf(4); tapis('moquette_trempee', eau=1.0, tache=.8, taches=((-.2, .1, .42), (.35, -.30, .24), (.10, .55, .15)))
