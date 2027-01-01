"""L'Arrière-Service, secteur de la Halle repliée (Porkopédia) : piliers de calcaire, charpente, toit en dents de scie, sol de tomettes, tables dressées pour une personne, tirage sur la poutre.
Trame de 8 m sur 8. Le pilier est à l'origine d'une travée ; chapiteau à 2,40 m. Tomettes de 20 cm, dalles de 4 m. Tables tous les 2 m selon x, tous les 4 m selon y. Le client est du côté -y."""
import math, os, numpy as np, bpy
import atelier as A, loupe as Q, blend as L, arpagnon as Z, bourg as B
from arpagnon import N, TAU, une, axes
PI = math.pi; LISTE = {}; F_ = Q.famille; CAT = 'arriere-service'; HC = 2.40; T8 = 8.0
def asset(nom, quoi):
    def d(f): LISTE[nom] = (f, CAT, quoi, None); return f
    return d
def bouge(o, f): q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3).astype(float); o.data.vertices.foreach_set('co', np.asarray(f(q), np.float32).ravel()); o.data.update(); return o
def rep_(o, v): o.data.attributes['repere'].data.foreach_set('vector', np.asarray(v, np.float32).ravel()); return o

# ---------------------------------------------------------------- les matières
@une
def calcaire():
    """Calcaire blanc cassé taillé à la pointe : trous de coquilles, traînées ocre, pied noirci par les serpillières."""
    m = N('calcaire repliee'); p = m.rep(); g = m.n('ShaderNodeNewGeometry').outputs['Position']; zz = m.n('ShaderNodeSeparateXYZ', {0: g}).outputs[2]; al = m.alea()
    z = m.bruit(p, 4.5, 8, .66); f = m.bruit(p, 85, 6, .72); G = m.bruit(p, 24, 6, .68); t = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 46.0}, feature='F1').outputs['Distance']; co = m.bruit(m.rep((13, 13, 3.0)), 1, 5, .62)
    c = m.rampe(m.math('ADD', m.math('MULTIPLY', z, .62), m.math('MULTIPLY', f, .38)), [(.34, (.400, .325, .220)), (.46, (.640, .560, .430)), (.58, (.860, .800, .690))]); c = m.mix(m.math('MULTIPLY', al, .30), c, (.56, .46, .315))
    c = m.mix(m.math('MULTIPLY', m.seuil(co, .46, .68), .55), c, (.50, .385, .235)); c = m.mix(m.math('MULTIPLY', m.seuil(G, .54, .70), .35), c, (.36, .315, .245)); tr = m.math('MULTIPLY', m.seuil(t, .19, .08), m.seuil(m.bruit(p, 9, 4, .6), .50, .60)); c = m.mix(m.math('MULTIPLY', tr, .70), c, (.150, .120, .080))
    pied = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', G, .16, zz), .075, .23)); c = m.mix(m.math('MULTIPLY', pied, .62), c, (.165, .145, .112)); haut = m.seuil(m.math('MULTIPLY_ADD', z, .9, zz), 2.2, 3.0); c = m.mix(m.math('MULTIPLY', haut, .20), c, (.34, .29, .21)); c = m.mix(m.math('MULTIPLY', m.creux(.035), .26), c, (.235, .195, .140)); c = m.mix(m.math('MULTIPLY', m.arete(.010), .30), c, (.80, .75, .64))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', f, .55), m.math('ADD', m.math('MULTIPLY', G, .9), m.math('MULTIPLY', z, .5))), m.math('MULTIPLY', tr, .7)); return F_(m.fin(c, .90, 0, m.relief(h, .0125, 1.0)), 'pierre', 1.3)
@une
def chataignier(t='clair'):
    """Vieux châtaignier huilé : brun roux, nœuds, fentes de séchage, éclats blancs. « sombre » : la face du dessous, encrassée."""
    m = N('chataignier ' + t); p = m.rep(); al = m.alea(); k = {'clair': .43, 'sombre': .33}[t]; g = m.bruit(m.rep((.8, 6, 6)), 1, 4, .6); fi = m.bruit(m.rep((3.2, 120, 120)), 1, 6, .72); ff = m.bruit(m.rep((16, 480, 480)), 1, 2, .6); ta = m.bruit(m.rep((1.3, 4, 4)), 1, 6, .64); w = m.bruit(m.rep((.55, 11, 11)), 1, 3, .5, .5); ce = m.math('FRACT', m.math('MULTIPLY', w, 24.0)); ce = m.math('MULTIPLY', m.seuil(ce, 0, .75), m.math('SUBTRACT', 1.0, m.seuil(ce, .85, 1.0)))
    T = m.math('ADD', m.math('MULTIPLY', g, .42), m.math('ADD', m.math('MULTIPLY', fi, .46), m.math('ADD', m.math('MULTIPLY', ce, .075), m.math('MULTIPLY_ADD', al, .16, -.10)))); c_ = lambda *x: tuple(v * k for v in x)
    c = m.rampe(T, [(.26, c_(.055, .027, .015)), (.42, c_(.140, .066, .033)), (.58, c_(.240, .119, .061)), (.78, c_(.345, .194, .107))]); c = m.mix(m.math('MULTIPLY', m.seuil(ta, .47, .68), .50), c, c_(.090, .042, .021))
    fe = m.math('MULTIPLY', m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', m.bruit(m.rep((.75, 15, 15)), 1, 3, .55), .5)), .011, .002), m.seuil(m.bruit(m.rep((1.2, 4, 4)), 1, 2, .5), .46, .58)); c = m.mix(m.math('MULTIPLY', fe, .92), c, (.010, .006, .004))
    d = m.n('ShaderNodeTexVoronoi', {'Vector': m.rep((1.25, 4.0, 4.0)), 'Scale': 1.0}, feature='F1').outputs['Distance']; no = m.math('SUBTRACT', 1.0, m.seuil(d, .05, .15)); ce2 = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(d, .12, .26)), m.seuil(m.math('FRACT', m.math('MULTIPLY', d, 38.0)), .35, .65)); c = m.mix(m.math('MULTIPLY', ce2, .40), c, c_(.070, .030, .013)); c = m.mix(m.math('MULTIPLY', no, .78), c, c_(.050, .021, .010))
    ec = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((26, 60, 60)), 1, 4, .7), .665, .70), m.seuil(ta, .36, .50)); c = m.mix(m.math('MULTIPLY', ec, .50), c, c_(.48, .36, .235)); c = m.mix(m.math('MULTIPLY', m.arete(.010), .42), c, c_(.40, .24, .125)); c = m.mix(m.math('MULTIPLY', m.creux(.06), .70), c, (.016, .009, .005))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', fi, .8), m.math('ADD', m.math('MULTIPLY', ff, .25), m.math('MULTIPLY', g, .7))), m.math('ADD', m.math('MULTIPLY', fe, 2.4), m.math('MULTIPLY', ec, .25))); return F_(m.fin(c, m.math('MULTIPLY_ADD', fi, .22, .50), 0, m.relief(h, .0068, 1.0)), 'bois')
@une
def tomette():
    """Terre cuite cirée : chaque carreau sa cuisson, usure au milieu du passage, éclats, voile de cire."""
    m = N('tomette ciree'); p = m.rep(); al = m.alea(); g = m.n('ShaderNodeNewGeometry').outputs['Position']; b = m.n('ShaderNodeAttribute', attribute_name='bord').outputs['Fac']; z = m.bruit(p, 9, 6, .62); f = m.bruit(p, 210, 4, .7); G = m.bruit(g, 1.1, 5, .6); ta = m.bruit(p, 30, 6, .70); T = m.math('ADD', m.math('MULTIPLY_ADD', al, .34, .09), m.math('ADD', m.math('MULTIPLY', z, .42), m.math('MULTIPLY_ADD', ta, .25, -.10)))
    c = m.rampe(T, [(.18, (.110, .046, .029)), (.40, (.170, .072, .043)), (.60, (.215, .094, .056)), (.82, (.270, .126, .078))]); c = m.mix(m.math('MULTIPLY', m.seuil(m.math('FRACT', m.math('MULTIPLY', al, 7.3)), .90, .95), .5), c, (.085, .035, .024)); c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', m.seuil(G, .44, .66), b), .35), c, (.120, .058, .034)); c = m.mix(m.math('MULTIPLY', m.seuil(f, .56, .70), .28), c, (.36, .20, .12)); pi = m.seuil(m.bruit(p, 130, 3, .6), .665, .70); c = m.mix(m.math('MULTIPLY', pi, .6), c, (.045, .020, .013))
    c = m.mix(m.math('MULTIPLY', m.creux(.012), .45), c, (.120, .085, .060)); r = m.math('ADD', m.math('MULTIPLY_ADD', m.seuil(G, .35, .70), .14, .20), m.math('ADD', m.math('MULTIPLY', ta, .16), m.math('MULTIPLY', pi, .3))); return F_(m.fin(c, r, 0, m.relief(m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', z, .9), m.math('MULTIPLY', f, .16)), m.math('MULTIPLY', pi, .6)), .0016, .9)), 'pierre', .35)
@une
def joint_(): return Q.matiere('joint de tomette', (.300, .245, .190), (.170, .135, .105), .92, 'pierre', 90, .0015)
@une
def contreplaque():
    """Hêtre moulé verni orangé des cantines : mouchetures, fil couché, vernis brillant, chants usés."""
    m = N('contreplaque verni'); p = m.rep(); g = m.bruit(m.rep((1.5, 8, 8)), 1, 5, .6); fi = m.bruit(m.rep((9, 260, 260)), 1, 4, .68); mo = m.seuil(m.bruit(m.rep((60, 420, 420)), 1, 2, .5), .58, .66); ta = m.bruit(p, 6, 6, .62); T = m.math('ADD', m.math('MULTIPLY', g, .50), m.math('MULTIPLY', fi, .50)); c = m.rampe(T, [(.30, (.085, .030, .009)), (.50, (.150, .058, .017)), (.70, (.215, .091, .030))]); c = m.mix(m.math('MULTIPLY', mo, .42), c, (.190, .068, .015)); c = m.mix(m.math('MULTIPLY', m.seuil(ta, .50, .70), .35), c, (.270, .105, .024))
    c = m.mix(m.math('MULTIPLY', m.arete(.0030), .65), c, (.150, .060, .020)); ra = m.math('MULTIPLY', m.seuil(m.bruit(m.rep((14, 800, 90)), 1, 2, .5), .68, .72), m.seuil(ta, .42, .6)); c = m.mix(m.math('MULTIPLY', ra, .35), c, (.60, .36, .15)); return F_(m.fin(c, m.math('ADD', m.math('MULTIPLY_ADD', ta, .16, .18), m.math('MULTIPLY', ra, .25)), 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY', fi, .3), ra), .0004, .8)), 'bois', .5)
@une
def tube_gris():      # le tube des chaises et des tables : laque brun-gris, usée jusqu'à l'acier
    m = N('tube laque'); p = m.rep(); z = m.bruit(p, 20, 6, .62); f = m.bruit(p, 190, 4, .6); e = m.seuil(m.bruit(m.rep((18, 60, 60)), 1, 6, .7), .58, .66); c = m.mix(z, (.155, .125, .105), (.095, .075, .062)); c = m.mix(m.math('MULTIPLY', e, .55), c, (.42, .39, .35)); c = m.mix(m.math('MULTIPLY', m.creux(.008), .6), c, (.030, .022, .017)); return F_(m.fin(c, m.math('MULTIPLY_ADD', f, .14, .20), m.math('MULTIPLY_ADD', e, .35, .55), m.relief(m.math('SUBTRACT', m.math('MULTIPLY', f, .25), m.math('MULTIPLY', e, .6)), .0003, .8)), 'metal', .4)
@une
def caoutchouc(): return Q.matiere('embout pneu', (.030, .028, .026), (.055, .050, .045), .75, 'lisse', 160, .0004)
@une
def coton(nom='nappe coton', c=(.80, .765, .675)):
    """Coton blanc cassé lavé mille fois : trame, plis de repassage, deux ou trois ombres de vin."""
    m = N(nom); p = m.rep(); s = m.n('ShaderNodeSeparateXYZ', {0: p}).outputs; ch = m.math('SINE', m.math('MULTIPLY', s[0], 2600)); tr = m.math('SINE', m.math('MULTIPLY', s[1], 2600)); t = m.math('MULTIPLY', ch, tr); fl = m.bruit(m.rep((34, 900, 1)), 1, 2, .6); fl2 = m.bruit(m.rep((900, 34, 1)), 1, 2, .6); z = m.bruit(p, 5, 6, .6); ta = m.seuil(m.bruit(p, 3.1, 6, .66), .63, .70); pl = m.math('SUBTRACT', 1.0, m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('MULTIPLY', s[0], 1 / .36), .5)), .5)), .0, .012)); pl = m.math('MAXIMUM', pl, m.math('SUBTRACT', 1.0, m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('MULTIPLY', s[1], 1 / .33), .5)), .5)), .0, .012)))
    k = m.mix(m.seuil(z, .35, .70), c, tuple(x * y for x, y in zip(c, (.95, .94, .91)))); k = m.mix(m.math('MULTIPLY', m.seuil(m.math('ADD', m.math('MULTIPLY', fl, .5), m.math('MULTIPLY', fl2, .5)), .52, .66), .20), k, tuple(x * .86 for x in c)); k = m.mix(m.math('MULTIPLY', ta, .13), k, (.62, .52, .36)); h = m.math('ADD', m.math('MULTIPLY', t, .25), m.math('ADD', m.math('MULTIPLY', m.math('ADD', fl, fl2), .35), m.math('MULTIPLY', pl, 1.3))); return F_(m.fin(k, .86, 0, m.relief(h, .0006, .8), sss=.05), 'tissu', .8)
@une
def porcelaine(): return Q.matiere('faience blanche', (.82, .825, .815), (.77, .77, .75), .09, 'lisse', 30, .00012, sss=.15)
@une
def inox(): return A.metal('acier', rel=.0003)
def verre_(): return A.verre('verre-halle', (.975, .985, .98), .015)
@une
def laque_noire(): return Q.matiere('bakelite noire', (.012, .012, .013), (.020, .019, .019), .13, 'lisse', 50, .0002)

# ---------------------------------------------------------------- la structure
def bloc(l, h, z, r=.018, graine=1, prof=None, rude=.0017, cible=9000, pas=.0066):
    """Une assise taillée : carré de côté l, arêtes épaufrées, parement piqueté. prof(z) : demi-côté en plus selon la hauteur."""
    g = np.random.default_rng(graine); s = int(g.integers(9999))
    def sdf(p):
        e = prof(p[:, 2]) if prof else 0; q = np.stack([np.abs(p[:, 0]) - l / 2 - e, np.abs(p[:, 1]) - l / 2 - e, np.abs(p[:, 2]) - h / 2], 1) + r; d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r; P = p + [0, 0, z + s]; ar = np.exp(-((np.partition(q, 1, 1)[:, 1]) / .020) ** 2)      # près d'une arête, des éclats
        return (d + rude * (A._bruit(P, 24, s) * .8 + A._bruit(P, 62, s + 1) * .55 + A._bruit(P, 140, s + 2) * .28) + ar * .0062 * np.clip(A._bruit(P, 30, s + 3) + .1, 0, 2)) * .85
    m_ = l / 2 + .10 if prof else l / 2 + .02; o = A.forme('assise', sdf, (-m_, -m_, -h / 2 - .01), (m_, m_, h / 2 + .01), pas, calcaire(), cible, 50); A.place(o, (0, 0, z)); al = float(g.random()); o.data.attributes['alea'].data.foreach_set('value', np.full(len(o.data.vertices), al, np.float32)); c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); return rep_(o, c.reshape(-1, 3) + [al * 31, al * 17, al * 7])
@asset('halle-repliee-pilier', 'pilier carré de la Halle repliée, calcaire taillé à la pointe, base et chapiteau : 2,40 m')
def _():
    lis = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); bloc(.55, .34, .17, .020, 1)
    bloc(.43, .115, .34 + .0575, .010, 2, lambda z: .050 * (1 - lis(-.05, .045, z)) + .012 * np.exp(-((z + .012) / .016) ** 2), .0014); z = .455
    for i, h in enumerate((.315, .285, .33, .29, .325, .23)): bloc(.425, h - .001, z + h / 2, .007, 10 + i, rude=.0026); z += h
    bloc(.43, .10, z + .05, .010, 31, lambda q: .058 * lis(-.045, .045, q) + .010 * np.exp(-((q - .008) / .014) ** 2), .0014); z += .10; bloc(.56, HC - z, (HC + z) / 2, .016, 32, rude=.0015)
def poutre_(l, w, h, mat, pos, rot=(0, 0, 0), g=.010, coupes=None, ar=.020, seg=3):
    s = int(A.R.integers(9999)); o = A.planche('poutre', (l, w, h), mat, ar=ar, jeu=.007, coupes=coupes or max(10, int(l * 5)), seg=seg); bouge(o, lambda q: q + g * np.stack([0 * q[:, 0], A._bruit(q * [1, .4, .4], 1.6, s), A._bruit(q * [1, .4, .4], 1.3, s + 1)], 1) + .0035 * np.stack([A._bruit(q * [.5, 1, 1], 14, s + 2 + i) for i in range(3)], 1)); return A.place(o, pos, rot)
def cheville(p, d=(PI / 2, 0, 0), r=.017): A.tour('cheville', [(0, -.02), (r * 1.04, -.02), (r, .012), (r * .82, .020), (0, .021)], chataignier(), p, d, n=7, lis=1)
HP = 3.47      # haut des poteaux, sous les chevrons
@asset('halle-repliee-poteau', 'poteau de châtaignier sur son dé, deux jambes de force chevillées vers -x et +x ; à poser sur le pilier, le pied à 2,40 m')
def _():
    c = chataignier(); o = poutre_(.155, .30, .30, chataignier('sombre'), (0, 0, .078), (0, 0, 0), .002, 4, .010); poutre_(HP - HC - .15, .33, .33, c, (0, 0, .152 + (HP - HC - .15) / 2), (0, PI / 2, 0), .006)
    for s in (-1, 1):      # les jambes : de la tête du dé jusqu'à l'entrait haut
        a, b = np.array((s * .13, 0, .16)), np.array((s * 1.00, 0, .93)); d = b - a; l = np.linalg.norm(d); poutre_(l, .17, .215, c, tuple((a + b) / 2), (0, -math.atan2(d[2], d[0]), 0), .005)
        for t, e in ((.93, .03), (.86, -.04)): p = a + d * t; cheville((p[0] + e * .4, -.088, p[2]))
    for x, z in ((-.06, .47), (.06, .36), (-.08, .33)): cheville((x, -.168, z), r=.020)
@asset('halle-repliee-entrait', 'entrait de châtaignier de la Halle repliée, 7,66 m : se loge entre deux poteaux ; dessous à z = 0')
def _(): poutre_(7.66, .25, .245, chataignier(), (0, 0, .1225), g=.012)
@asset('halle-repliee-panne', 'panne basse du toit replié, 8 m, se raccorde bout à bout ; dessous à z = 0')
def _(): o = poutre_(8.0, .22, .285, chataignier(), (0, 0, .1425), g=.0); s = 77; bouge(o, lambda q: q + np.c_[0 * q[:, 0], .010 * np.sin(q[:, 0] * TAU / 8 + 1), .008 * np.sin(q[:, 0] * TAU / 4)])
PENTE = .245; YP = 1.20; ZP = 2.865      # le toit part de la panne (y = 1,20 après la file de piliers) et monte vers -y
@asset('halle-repliee-toit', 'travée de toit replié, 8 m sur 6 : voliges, dix-huit chevrons, joue de planches au fond ; se pose sur la panne, pente vers -y')
def _():
    so, cl = chataignier('sombre'), chataignier(); r = A.R; L_ = 6.06; a = math.atan(PENTE); ca, sa = math.cos(a), math.sin(a); n = 18
    for i in range(n): x = -4 + (i + .5) * 8 / n; o = poutre_(L_ / ca, .095, .125, cl, (x + r.normal(0, .010), -L_ / 2 + .03, L_ / 2 * PENTE + .066), (0, 0, 0), .005, 24, .010, 2) if 0 else None; P = A.planche('chevron', (L_ / ca, .095 + r.normal(0, .004), .125), cl, ar=.010, jeu=.005, coupes=26, seg=2); s = int(r.integers(9999)); bouge(P, lambda q: q + .007 * np.stack([0 * q[:, 0], A._bruit(q, 1.2, s), .5 * A._bruit(q, 1.2, s + 1)], 1)); A.place(P, (0, 0, 0), (0, a, 0)); A.place(P, (x + r.normal(0, .012), -L_ / 2 + .04, L_ / 2 * PENTE + .055), (0, 0, -PI / 2)) if 0 else A.place(P, (x + r.normal(0, .012), -L_ / 2 + .04, L_ / 2 * PENTE + .055), (0, 0, PI / 2))
    u = .02; k = 0
    while u < L_ / ca:      # les voliges, en travers, deux longueurs dont le raccord change de place
        w = r.uniform(.135, .205); c = r.choice([-1.33, .44, 1.78, -2.66]) if k % 3 else None; k += 1
        for x0, x1 in (((-4, 4),) if c is None else ((-4, c), (c, 4))): y = -(u + w / 2) * ca + .04; z = (u + w / 2) * sa + .055 + .0625 / ca + .012; P = A.planche('volige', (x1 - x0 - .003, w - r.uniform(.003, .010), .022), so if r.random() < .45 else cl, ar=.003, jeu=.0025, coupes=14, seg=1); A.place(P, (0, 0, 0), (-a + r.normal(0, .010), 0, 0)); A.place(P, ((x0 + x1) / 2, y, z + r.uniform(-.001, .003)))
        u += w
    h = L_ * PENTE + .12; x = -4.0
    while x < 4 - 1e-6: w = min(r.uniform(.17, .25), 4 - x); w = 4 - x if 4 - x - w < .08 else w; P = A.planche('joue', (h, w - .006, .024), so, ar=.004, jeu=.003, coupes=10, seg=1); A.place(P, (0, 0, 0), (0, PI / 2, 0)); A.place(P, (x + w / 2, -L_ + .045 + r.uniform(-.002, .004), h / 2), (0, 0, PI / 2)); x += w
def tomettes(graine):
    g = np.random.default_rng(graine); A.R = g; n = 20; c = .2; x = -2 + (np.arange(n) + .5) * c; X, Y = (q.ravel() for q in np.meshgrid(x, x)); m = len(X); z = g.normal(0, .0011, m); an = g.normal(0, .006, m); nx, ny = g.normal(0, .0045, (2, m)); ep = .03; d = np.c_[c - g.uniform(.0060, .0095, m), c - g.uniform(.0060, .0095, m), np.full(m, ep)]
    o = B.doux('tomettes', np.c_[X + g.normal(0, .0008, m), Y + g.normal(0, .0008, m), z - ep / 2], d, tomette(), axes(np.c_[np.cos(an), np.sin(an), -nx], np.c_[nx, ny, np.ones(m)]), .0055, .0009, 5, 5, False, .0006); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a = o.data.attributes.new('bord', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip((2 - np.abs(v[:, :2]).max(1)) / .5, 0, 1).astype(np.float32))
    k = 121; u = np.linspace(-2, 2, k); U, V = np.meshgrid(u, u); q = np.stack([U, V, -.0042 + .0007 * A._bruit(np.stack([U.ravel(), V.ravel(), 0 * U.ravel()], 1), 60, 5).reshape(U.shape) * (np.maximum(abs(U), abs(V)) < 1.98)], -1).reshape(-1, 3); i = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)).ravel(); A.maille('joint', q, np.stack([i, i + 1, i + k + 1, i + k], 1), joint_(), angle=180)
@asset('tomettes-cirees', 'sol de terre cuite cirée, carreaux de 20 cm, module de 4 m sur 4 ; le dessus est à z = 0')
def _(): tomettes(3)
@asset('tomettes-cirees-2', 'le même sol, autres carreaux : à alterner')
def _(): tomettes(8)

# ---------------------------------------------------------------- la table et la chaise
TX, TY, TZ = .92, .74, .745
def pieds_table():
    t = tube_gris()
    for x in (-1, 1):
        for y in (-1, 1): A.tour('pied', [(0, .018), (.0165, .018), (.0165, TZ - .060), (0, TZ - .060)], t, (x * (TX / 2 - .055), y * (TY / 2 - .055), 0), n=28, lis=1); A.tour('patin', [(0, 0), (.0185, 0), (.0200, .004), (.0195, .030), (.0170, .032), (0, .032)], caoutchouc(), (x * (TX / 2 - .055), y * (TY / 2 - .055), 0), n=28, lis=1)
    for y in (-1, 1): A.planche('ceinture', (TX - .11, .022, .045), t, (0, y * (TY / 2 - .055), TZ - .068), ar=.003, jeu=0, coupes=1)
    for x in (-1, 1): A.planche('ceinture', (TY - .11, .022, .045), t, (x * (TX / 2 - .055), 0, TZ - .068), (0, 0, PI / 2), ar=.003, jeu=0, coupes=1)
def drape(graine=1, dx=1.72, dy=1.56, n=116, im=70, dec=(0, 0)):
    """La nappe : une vraie simulation de tissu jetée sur le plateau."""
    sc = bpy.context.scene; c = bpy.data.collections.new('drape'); sc.collection.children.link(c); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, TZ - .016)); pl = bpy.context.object; pl.scale = (TX, TY, .026); bpy.ops.object.transform_apply(scale=True, location=False); bv = pl.modifiers.new('b', 'BEVEL'); bv.width = .010; bv.segments = 3; pl.modifiers.new('c', 'COLLISION'); pl.collision.thickness_outer = .003; pl.collision.cloth_friction = 30
    m = int(n * dy / dx); x, y = np.linspace(-dx / 2, dx / 2, n), np.linspace(-dy / 2, dy / 2, m); X, Y = np.meshgrid(x, y); q0 = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); g = np.random.default_rng(graine); z = TZ + .004 + .0015 * A._bruit(q0, 7, graine); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); me = bpy.data.meshes.new('n'); me.from_pydata([tuple(p) for p in np.c_[q0[:, 0] + dec[0], q0[:, 1] + dec[1], z]], [], np.stack([i, i + 1, i + n + 1, i + n], 1).tolist()); o = bpy.data.objects.new('n', me); sc.collection.objects.link(o)
    k = o.modifiers.new('t', 'CLOTH'); s = k.settings; s.quality = 9; s.mass = .22; s.tension_stiffness = s.compression_stiffness = 30; s.shear_stiffness = float(os.environ.get('CI', 1)); s.bending_stiffness = float(os.environ.get('FL', 1.6)); s.air_damping = 3.5; s.tension_damping = s.compression_damping = 8; k.collision_settings.distance_min = .003; k.collision_settings.collision_quality = 4; k.collision_settings.use_self_collision = not os.environ.get('SC'); k.collision_settings.self_distance_min = .003; k.point_cache.frame_start = 1; k.point_cache.frame_end = im; sc.frame_end = im
    for f in range(1, im + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float).copy(); [bpy.data.objects.remove(u, do_unlink=True) for u in (o, pl)]; sc.frame_set(1); return v.reshape(m, n, 3), q0.reshape(m, n, 3)
def lisser_grille(v, k=2):      # affine la grille : une courbe entre les points, dans les deux sens
    from scipy.ndimage import zoom; m, n, _ = v.shape; return np.stack([zoom(v[..., i], ((m * k - k + 1) / m, (n * k - k + 1) / n), order=3, mode='nearest', grid_mode=False) for i in range(3)], -1)
def nappe_(graine=1, **k):
    v, r = drape(graine, **k); from scipy.ndimage import gaussian_filter as gf; v = np.stack([gf(v[..., i], 1.5, mode='nearest') for i in range(3)], -1); haut = (np.abs(v[..., 0]) < TX / 2 - .004) & (np.abs(v[..., 1]) < TY / 2 - .004) & (v[..., 2] > TZ - .02); v[..., 2] = np.where(haut, np.maximum(v[..., 2], TZ + .0005), v[..., 2]); v, r = lisser_grille(v), lisser_grille(r); m, n, _ = v.shape; du, dv = np.gradient(v, axis=1), np.gradient(v, axis=0); no = np.cross(du, dv); no /= np.linalg.norm(no, axis=2)[..., None] + 1e-12; ou = np.ones((m, n)); d = np.minimum(np.minimum(np.arange(n)[None], np.arange(n)[None, ::-1]), np.minimum(np.arange(m)[:, None], np.arange(m)[::-1, None])); e = .0006 + .0009 * (d <= 3); P = np.concatenate([(v + no * e[..., None]).reshape(-1, 3), (v - no * (e + .0045 * np.clip((d - 3) / 10, 0, 1))[..., None]).reshape(-1, 3)]); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); q = m * n; f = np.r_[np.stack([i, i + 1, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, i + 1, i], 1) + q].tolist(); per = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]; c = len(per); f += [(per[(j + 1) % c], per[j], per[j] + q, per[(j + 1) % c] + q) for j in range(c)]
    return A.maille('nappe', P, f, coton(), repere=np.r_[r.reshape(-1, 3), r.reshape(-1, 3) + [3, 0, 0]], angle=70, alea=.5)
@asset('table-nappee', 'table de la Halle repliée : piètement de tube, nappe de coton blanc cassé dont les quatre coins pendent')
def _(): pieds_table(); nappe_(1, dec=(.012, -.008))
def coque(nom, f, nu, nv, e, mat, fil='x'):
    """Une feuille moulée d'épaisseur e, aux coins ronds ; f(u, v) -> point, u et v de -1 à 1."""
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv)); k = 5.5; r = (np.abs(u) ** k + np.abs(v) ** k) ** (1 / k); mx = np.maximum(np.abs(u), np.abs(v)); s = np.where(r > 1e-9, mx / np.maximum(r, 1e-9), 1); U, V = u * s, v * s; P = f(U, V); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); no = np.cross(du, dv); no /= np.linalg.norm(no, axis=2)[..., None] + 1e-12; b = np.clip((1 - mx) / .035, 0, 1); h = e / 2 * np.sqrt(1 - (1 - b) ** 2 * .96); q = nu * nv; i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)).ravel(); F = np.r_[np.stack([i, i + 1, i + nu + 1, i + nu], 1), np.stack([i + nu, i + nu + 1, i + 1, i], 1) + q].tolist(); per = list(range(nu)) + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + j for j in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]; c = len(per); F += [(per[(j + 1) % c], per[j], per[j] + q, per[(j + 1) % c] + q) for j in range(c)]
    R = np.stack([U * .2, V * .2, 0 * U], -1).reshape(-1, 3); R = R if fil == 'x' else R[:, [1, 0, 2]]; return A.maille(nom, np.concatenate([(P + no * h[..., None]).reshape(-1, 3), (P - no * h[..., None]).reshape(-1, 3)]), F, mat, repere=np.r_[R, R + [2, 0, 0]], angle=60)
@asset('chaise-de-cantine', 'chaise de collectivité : assise et dossier de contreplaqué moulé verni, tube laqué usé ; le dossier est vers -y')
def _():
    c, t = contreplaque(), tube_gris(); r = .0112; X = .180
    coque('assise', lambda u, v: np.stack([u * (.200 - .008 * v), v * .193 + .012, .452 - .010 * (1 - u * u) * (1 - .4 * v) - .030 * np.clip(v - .62, 0, 1) ** 1.5 * 2 + .018 * np.clip(-v - .55, 0, 1)], -1), 46, 46, .0105, c)
    coque('dossier', lambda u, v: np.stack([u * .212, -.222 - .030 * (1 - u * u) - .020 * v, .765 + v * .083 + .010 * (1 - u * u) * (v > 2)], -1), 56, 34, .0095, c)
    for s in (-1, 1):
        A.tube('montant', A.courbe([(s * (X + .012), -.262, .822), (s * (X + .010), -.246, .76), (s * X, -.220, .62), (s * X, -.205, .50), (s * X, -.190, .447), (s * (X - .002), -.150, .434), (s * (X - .004), .05, .432), (s * (X - .002), .150, .430), (s * X, .178, .415), (s * (X + .006), .190, .37), (s * (X + .022), .222, .012)], 64), r, t, n=18)
        A.tube('pied arriere', A.courbe([(s * (X - .024), -.02, .430), (s * (X - .022), -.110, .428), (s * (X - .018), -.140, .410), (s * (X - .012), -.158, .36), (s * (X + .022), -.250, .012)], 40), r, t, n=18)
        for y, z in ((.222, 0), (-.250, 0)): A.tour('embout', [(0, 0), (.0140, 0), (.0150, .004), (.0146, .026), (.0125, .028), (0, .028)], caoutchouc(), (s * (X + .022), y, 0), n=26, lis=2)
        for z in (.725, .805): A.tour('rivet', [(0, 0), (.0062, 0), (.0056, .0018), (.0030, .0030), (0, .0032)], inox(), (s * .178, -.2285 - .020 * ((z - .765) / .083) + .0015, z), (-PI / 2, 0, 0), n=20, lis=3)
    for y in (-.115, .135): A.tube('traverse', [(-X + .01, y, .432), (X - .01, y, .432)], .0095, t, n=16)
# ---------------------------------------------------------------- le couvert
def assiette(r, h, z=0, pos=(0, 0)): A.tour('assiette', [(0, .0022), (r * .50, .0022), (r * .52, 0), (r * .56, .0004), (r * .60, .0040), (r * .74, h * .55), (r * .985, h * .93), (r, h * .985), (r * .992, h + .0012), (r * .965, h + .0010), (r * .745, h * .66), (r * .655, .0072), (r * .58, .0062), (0, .0062)], porcelaine(), (*pos, z), n=90, lis=5)
@asset('assiette-plate-blanche', 'assiette plate de faïence blanche, 27 cm')
def _(): assiette(.135, .020)
@asset('assiette-blanche-dessert', 'petite assiette de faïence blanche, 21 cm')
def _(): assiette(.105, .018)
def serviette(z=0, graine=4):
    """La serviette en chapeau : un cône de tissu empesé, plié en deux devant, la pointe un peu molle."""
    a = np.linspace(-.10, TAU + .55, 190); t = np.linspace(0, 1, 74); s = int(graine); H = .200; R_ = .088; Aa, Tt = np.meshgrid(a, t); ec = (Aa / TAU) * .0068; ov = 1 + .10 * np.cos(2 * Aa) + .045 * np.cos(Aa * 3 + 1); r = R_ * (1 - Tt) ** .93 * ov + ec * (1 - Tt * .6) + .0016; r = r * (1 + .05 * np.sin(Tt * PI) * np.cos(Aa - 1)); z_ = H * Tt + .007 * np.cos(Aa * 2 + .6) * (1 - Tt) * (Tt < 2); z_ = np.maximum(z_, .001); X = r * np.cos(Aa - PI / 2 + .30) + .006 * Tt ** 2; Y = r * np.sin(Aa - PI / 2 + .30) * .93 + .004 * Tt; P = np.stack([X, Y, z_ + z], -1); P += .0011 * np.stack([A._bruit(P.reshape(-1, 3), 38, s + i).reshape(Aa.shape) for i in range(3)], -1)
    m, n = Aa.shape; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); no = np.cross(du, dv); no /= np.linalg.norm(no, axis=2)[..., None] + 1e-12; e = .0009; i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); q = m * n; F = np.r_[np.stack([i, i + 1, i + n + 1, i + n], 1), np.stack([i + n, i + n + 1, i + 1, i], 1) + q].tolist(); per = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]; c = len(per); F += [(per[(j + 1) % c], per[j], per[j] + q, per[(j + 1) % c] + q) for j in range(c)]; rp = np.stack([Aa * .05, Tt * H, 0 * Aa], -1).reshape(-1, 3) + [.09, .11, 0]
    return A.maille('serviette', np.concatenate([(P + no * e).reshape(-1, 3), (P - no * e).reshape(-1, 3)]), F, coton('serviette coton', (.83, .80, .715)), repere=np.r_[rp, rp + [2, 0, 0]], angle=70, alea=.5)
@asset('serviette-en-chapeau', 'serviette de coton pliée en cône, debout')
def _(): serviette()
def verre_pied(pos=(0, 0, 0), rot=(0, 0, 0)): A.tour('verre a pied', [(0, .0012), (.0300, .0), (.0325, .0010), (.0322, .0026), (.0180, .0048), (.0065, .0085), (.0043, .0160), (.0040, .0330), (.0050, .0440), (.0085, .0480), (.0055, .0520), (.0043, .0580), (.0065, .0660), (.0200, .0760), (.0330, .0930), (.0375, .1130), (.0365, .1330), (.0322, .1530), (.0316, .1545), (.0308, .1530), (.0350, .1330), (.0359, .1130), (.0316, .0945), (.0190, .0790), (.0060, .0700), (0, .0690)], verre_(), pos, rot, n=72, lis=5)
@asset('verre-a-pied', 'verre de bistrot à pied, ballon, 15 cm')
def _(): verre_pied()
def verre_cote(pos=(0, 0, 0), rot=(0, 0, 0)):
    can = lambda v: v * np.c_[(k := 1 + .028 * np.cos(np.arctan2(v[:, 1], v[:, 0]) * 16) * np.clip((v[:, 2] - .010) / .01, 0, 1) * np.clip((.086 - v[:, 2]) / .012, 0, 1) * (np.hypot(v[:, 0], v[:, 1]) > .0292)), k, np.ones(len(v))]; A.tour('verre a cotes', [(0, 0), (.0290, 0), (.0310, .0016), (.0318, .0060), (.0345, .0880), (.0360, .1010), (.0355, .1022), (.0346, .1012), (.0325, .0880), (.0292, .0130), (.0270, .0098), (0, .0090)], verre_(), pos, rot, n=96, lis=5, deforme=can)
@asset('verre-a-cotes', 'gobelet de cantine à côtes, 10 cm')
def _(): verre_cote()
def _plat(nom, P, mat, pos, rot, n=14):
    """Un couvert forgé : suite de (y, demi-largeur, épaisseur, hauteur) ; section en lentille."""
    P = np.array(P, float); t = np.linspace(0, len(P) - 1, len(P) * 7); from_ = lambda c: np.interp(t, np.arange(len(P)), P[:, c]); from scipy.ndimage import gaussian_filter1d as gf; y, w, e, h = (gf(from_(c), 1.6, mode='nearest') for c in range(4)); a = np.arange(n * 2) * TAU / (n * 2); ca, sa = np.cos(a), np.sin(a); V = np.stack([np.outer(w, np.sign(ca) * np.abs(ca) ** .8), np.repeat(y[:, None], len(a), 1), h[:, None] + np.outer(e / 2, np.sign(sa) * np.abs(sa) ** .9)], -1).reshape(-1, 3); m = len(y); k = len(a); f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)[::-1] for i in range(m - 1) for j in range(k)] + [tuple(range(k)), tuple(range((m - 1) * k, m * k))[::-1]]; return A.place(A.maille(nom, V, f, mat, repere=V[:, [1, 0, 2]], angle=50), pos, rot)
def fourchette(pos=(0, 0, 0), rot=(0, 0, 0)):
    i = inox(); _plat('manche', [(-.095, .0085, .0026, .0030), (-.088, .0112, .0030, .0032), (-.070, .0100, .0030, .0040), (-.040, .0062, .0032, .0062), (-.010, .0040, .0036, .0090), (.020, .0036, .0038, .0092), (.036, .0052, .0032, .0070), (.046, .0105, .0024, .0042), (.056, .0122, .0020, .0030), (.060, .0120, .0019, .0030)], i, pos, rot)
    for x in (-.0098, -.0033, .0033, .0098): o = _plat('dent', [(.056, .0021, .0019, .0030), (.066, .0019, .0019, .0040), (.082, .0017, .0018, .0066), (.096, .0013, .0016, .0100), (.102, .0006, .0010, .0118)], i, (0, 0, 0), (0, 0, 0), 6); A.place(o, (x, 0, 0)); A.place(o, pos, rot)
@asset('fourchette-de-cantine', 'fourchette en inox, quatre dents')
def _(): fourchette()
def couteau(pos=(0, 0, 0), rot=(0, 0, 0)): _plat('couteau', [(-.105, .0060, .0050, .0045), (-.100, .0088, .0070, .0045), (-.060, .0080, .0074, .0045), (-.020, .0066, .0066, .0045), (-.006, .0062, .0066, .0045), (-.002, .0072, .0050, .0042), (.004, .0092, .0018, .0036), (.040, .0100, .0014, .0034), (.080, .0098, .0013, .0032), (.098, .0070, .0011, .0032), (.106, .0026, .0009, .0032)], inox(), pos, rot)
@asset('couteau-de-table', 'couteau de table en inox, bout rond')
def _(): couteau()
Z0 = TZ + .0062
def couvert(z=0, chapeau=True):
    assiette(.135, .020, z); assiette(.105, .018, z + .0075); chapeau and serviette(z + .0145); fourchette((-.190, -.020, z), (0, 0, -.06)); couteau((.190, -.045, z), (0, 0, -.05)); verre_pied((.150, .125, z)); verre_cote((.228, .085, z))
@asset('couvert-dresse', 'le couvert complet d’une seule personne : deux assiettes, serviette en chapeau, fourchette, couteau, deux verres ; à poser sur une table')
def _(): couvert()
@asset('verre-renverse', 'gobelet à côtes couché, comme celui qui roulait vers le bord de la table')
def _(): verre_cote((-.05, 0, .0350), (0, PI / 2 + .02, .3))
@asset('assiette-ebrechee', 'assiette de la trouvaille de Steaky : émail crème piqué, éclats bruns sur le bord')
def _():
    m = N('email pique'); p = m.rep(); z = m.bruit(p, 14, 6, .6); q = m.seuil(m.bruit(p, 62, 6, .7), .625, .655); ar = m.math('MULTIPLY', m.arete(.006), m.seuil(m.bruit(p, 30, 5, .7), .44, .56)); e = m.math('MAXIMUM', q, ar); c = m.mix(z, (.74, .70, .60), (.62, .56, .44)); c = m.mix(e, c, m.mix(z, (.040, .020, .012), (.115, .050, .022))); ma = F_(m.fin(c, m.math('MULTIPLY_ADD', e, .6, .14), 0, m.relief(m.math('SUBTRACT', 0.0, e), .0010, .9)), 'lisse', .6); r = .142; h = .024
    def ecl(v): a = np.arctan2(v[:, 1], v[:, 0]); R = np.hypot(v[:, 0], v[:, 1]); d = np.zeros(len(v)); [d.__iadd__(k * np.exp(-((((a - c + PI) % TAU - PI) / l) ** 2))) for c, l, k in ((-1.2, .10, .0105), (.6, .05, .0055), (2.7, .07, .007))]; R2 = np.minimum(R, r - d + .0012 * np.sin(a * 47) * (d > .001)); return v * np.c_[R2 / np.maximum(R, 1e-9), R2 / np.maximum(R, 1e-9), np.ones(len(v))]
    A.tour('assiette', [(0, .0022), (r * .50, .0022), (r * .52, 0), (r * .60, .0040), (r * .78, h * .55), (r * .985, h * .93), (r, h), (r * .965, h + .0015), (r * .76, h * .66), (r * .64, .0080), (0, .0070)], ma, n=180, lis=6, deforme=ecl)

# ---------------------------------------------------------------- la lumière et le tirage
def fluo(allume=True):
    t = Q.matiere('polyester gris', (.56, .56, .53), (.48, .475, .43), .38, 'lisse', 70, .0003); L_ = 1.50; w = .068; o = A.planche('embase', (L_, .125, .038), t, (0, 0, .081), ar=.012, jeu=0, coupes=1, seg=4)
    a = np.linspace(0, PI, 19); S = [(-.0625, .068)] + [(-w * math.cos(x) * .90, .060 - .060 * math.sin(x) ** .8) for x in a] + [(.0625, .068)]; S = np.array(S); xs = np.array([-L_ / 2 + .004, -L_ / 2 + .012, -L_ / 2 + .03, L_ / 2 - .03, L_ / 2 - .012, L_ / 2 - .004]); k = np.array([.80, .95, 1, 1, .95, .80]); c = S.mean(0); V = np.array([(x, *(c + (s - c) * q)) for x, q in zip(xs, k) for s in S]); n = len(S); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(5) for j in range(n)] + [tuple(range(n)), tuple(range(5 * n, 6 * n))[::-1]]
    va = A.verre('vitre-de-fluo', (.95, .955, .93), .10, 1.2); A.maille('vasque', V, F, va, angle=40); tu = A.lueur('tube_blanc', (1, .985, .86), 22.0) if allume else Q.matiere('tube eteint', (.66, .66, .62), (.50, .49, .45), .15, 'lisse', 20, .0001)
    for y in (-.022, .022): A.tour('tube', [(0, -.715), (.0128, -.715), (.0128, -.700), (.0128, -.3), (.0128, .3), (.0128, .700), (.0128, .715), (0, .715)], tu, (0, y, .036), (0, PI / 2, 0), n=24, lis=1); [A.tour('culot', [(0, 0), (.0136, 0), (.0136, .022), (0, .022)], inox(), (s * .715, y, .036), (0, s * PI / 2, 0), n=24, lis=1) for s in (-1, 1)]
    for x in np.linspace(-.60, .60, 6):
        for s in (-1, 1): A.planche('clip', (.022, .010, .030), inox(), (x, s * .0655, .068), ar=.002, jeu=0, coupes=1)
@asset('fluo-etanche-allume', 'réglette fluorescente étanche à deux tubes, 1,50 m, allumée ; se fixe sous une poutre, le dos à z = 10 cm')
def _(): fluo()
@asset('fluo-etanche-eteint', 'la même réglette, éteinte : là où l’éclairage de la Halle s’arrête')
def _(): fluo(False)
@asset('fut-de-poutre', 'fût de bière en inox de 30 litres, cerclé, sans marque : celui qui est posé sur une poutre de la Halle repliée')
def _():
    i = inox(); H = .365; R_ = .198; A.tour('fut', [(0, .030), (.150, .028), (.168, .030), (.172, .012), (.176, .0), (.184, .0), (.190, .006), (.192, .030), (R_ - .008, .048), (R_ - .006, .088), (R_ + .002, .096), (R_ + .006, .106), (R_ + .002, .116), (R_ - .006, .124), (R_ - .006, .176), (R_ + .002, .184), (R_ + .006, .194), (R_ + .002, .204), (R_ - .006, .212), (R_ - .006, .258), (R_ + .002, .266), (R_ + .006, .276), (R_ + .002, .286), (R_ - .006, .294), (R_ - .008, .325), (.192, .340), (.190, H - .006), (.184, H), (.176, H), (.172, H - .010), (.169, .338), (.150, .332), (.06, .342), (0, .344)], i, n=120, lis=4)
    A.tour('plongeur', [(0, .340), (.030, .340), (.031, .352), (.026, .356), (0, .356)], i, n=40, lis=2)
def collier(x, z=.0): i = inox(); A.tour('collier', [(.0118, -.009), (.0150, -.009), (.0158, -.006), (.0158, .006), (.0150, .009), (.0118, .009)], i, (x, 0, z), (0, PI / 2, 0), n=32, lis=2); A.planche('patte', (.018, .012, .034), i, (x, .012, z - .026), ar=.002, jeu=0, coupes=1); A.tour('ecrou', [(0, 0), (.0062, 0), (.0062, .006), (0, .006)], i, (x, 0, z + .0155), n=6, lis=1)
@asset('conduite-de-biere', 'conduite de bière en inox brossé, 2,60 m, trois colliers, bout coudé qui plonge dans la poutre')
def _():
    i = inox(); A.tube('conduite', [(x, 0, .045) for x in np.linspace(-1.30, 1.245, 30)] + [(1.245 + .035 * math.sin(a), 0, .010 + .035 * math.cos(a)) for a in np.linspace(.12, PI / 2, 12)] + [(1.28, 0, -.02)], .0115, i, n=28)
    for x in (-1.1, -.02, .95): collier(x, .045)
    A.tour('bague', [(.0112, -.012), (.0146, -.012), (.0146, .012), (.0112, .012)], i, (1.236, 0, .045), (0, PI / 2, 0), n=32, lis=2)
@asset('vanne-de-fut', 'les deux vannes debout au pied du fût : tige, chapeau, papillon')
def _():
    i = inox()
    for x, h, c in ((-.03, .075, 0), (.03, .095, 1)):
        A.tour('vanne', [(0, 0), (.015, 0), (.015, .006), (.0085, .009), (.0085, h * .45), (.0120, h * .48), (.0120, h * .62), (.0085, h * .66), (.0085, h), (.0110, h + .002), (.0110, h + .012), (.0070, h + .018), (0, h + .019)], i, (x, 0, 0), n=32, lis=3); c and A.planche('papillon', (.056, .014, .009), i, (x, 0, h + .016), ar=.004, jeu=0, coupes=1)
@asset('bec-de-tirage', 'robinet de tirage en inox à longue poignée noire, celui qui dépasse de la poutre ; le dos est à y = 0')
def _():
    i, n_ = inox(), laque_noire(); A.tour('rosace', [(0, 0), (.021, 0), (.021, .004), (.012, .008), (.012, .05), (0, .05)], i, (0, 0, 0), (PI / 2, 0, 0), n=48, lis=3); A.sphere('corps', .0190, i, (0, -.055, 0), n=36); A.tour('bouton', [(0, 0), (.0125, 0), (.0125, .006), (.0095, .008), (.0090, .006), (0, .006)], i, (0, -.070, 0), (PI / 2, 0, 0), n=40, lis=2)
    for s in (-1, 1): A.tour('raccord', [(0, 0), (.0098, 0), (.0098, .020), (.0138, .022), (.0138, .034), (.0108, .036), (.0108, .044), (.0140, .046), (.0140, .052), (0, .052)], i, (s * .012, -.055, 0), (0, s * PI / 2, 0), n=36, lis=2)
    A.tour('bec', [(.0062, -.108), (.0085, -.108), (.0088, -.104), (.0078, -.070), (.0100, -.040), (.0130, -.022), (.0130, -.012), (0, -.010)], i, (0, -.055, 0), n=40, lis=3); A.tour('tige', [(0, .012), (.0100, .012), (.0100, .024), (.0068, .028), (.0068, .042), (.0105, .044), (.0105, .052), (0, .052)], i, (0, -.055, 0), n=40, lis=2); A.tour('poignee', [(0, .050), (.0115, .050), (.0125, .054), (.0130, .080), (.0158, .125), (.0172, .150), (.0160, .168), (.0105, .178), (0, .180)], n_, (0, -.055, 0), (.08, 0, 0), n=56, lis=6)
