"""La place d'Arpagnon, deuxième dessin, d'après la photo de référence de Kenny : une vieille place de bourg par temps couvert.
Sol de pavés usés noyés dans leurs joints, grande halle basse au toit qui ondule, chêne clair crevassé, maisons enduites aux toits bruns."""
import math, numpy as np, bpy
import atelier as A, loupe as Q, arpagnon as Z, arpagnon2 as Y, bourg as B
from arpagnon import N, TAU, une, axes, lueur
from atelier import place, courbe
PI = math.pi; F_ = Q.famille
def planche(*a, **k): return Z.planche(*a, **k)

# ---------------------------------------------------------------- les matières
def lisse(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def onde(x, y, k, g): return A._bruit(np.stack([np.ravel(x), np.ravel(y), np.zeros(np.size(x))], 1), k, g).reshape(np.shape(x))
def monde(m, e=1.0): g = m.n('ShaderNodeNewGeometry').outputs['Position']; return m.n('ShaderNodeVectorMath', {0: g, 1: (e, e, e)}, operation='MULTIPLY').outputs[0]
@une
def pave_use():      # grès gris mauve poli par les pas ; la poussière du joint remonte sur les bords
    m = N('pave use'); p = m.rep(); w = monde(m); al = m.alea(); z = m.bruit(p, 14, 6, .62); f = m.bruit(p, 190, 4, .72); G = m.bruit(w, .55, 4, .6); T = m.math('ADD', m.math('MULTIPLY', al, .62), m.math('MULTIPLY_ADD', z, .5, m.math('MULTIPLY_ADD', G, .5, -.33)))
    col = m.rampe(T, [(.10, (.125, .110, .110)), (.35, (.185, .165, .161)), (.60, (.238, .213, .204)), (.85, (.300, .270, .252))]); col = m.mix(m.math('MULTIPLY', m.seuil(m.math('FRACT', m.math('MULTIPLY', al, 5.7)), .86, .94), .45), col, (.30, .235, .200)); col = m.mix(m.math('MULTIPLY', m.seuil(f, .55, .68), .50), col, (.42, .395, .37)); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(p, 150, 4, .7), .56, .68), .45), col, (.115, .102, .102))
    cr = m.creux(.05); col = m.mix(m.math('MULTIPLY', cr, .45), col, (.165, .146, .124)); eau = m.math('MULTIPLY', m.seuil(m.bruit(w, .85, 5, .62), .50, .66), .8); col = m.mix(m.math('MULTIPLY', eau, .30), col, (.110, .100, .100)); return F_(m.fin(col, m.math('ADD', m.math('MULTIPLY_ADD', eau, -.26, .74), m.math('MULTIPLY', f, .10)), 0, m.relief(m.math('ADD', m.math('MULTIPLY', f, .60), m.math('ADD', m.math('MULTIPLY', z, .8), m.math('MULTIPLY', m.bruit(p, 48, 6, .7), .7))), .0075, .95)), 'pierre', 1.1)
@une
def terre_joint():      # sable tassé, mousse par endroits
    m = N('joint use'); w = monde(m); z = m.bruit(w, 5, 6, .6); f = m.bruit(w, 160, 5, .7); col = m.mix(z, (.130, .114, .094), (.215, .193, .163)); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(w, 1.3, 6, .65), .56, .68), .40), col, (.105, .108, .058)); return F_(m.fin(col, .93, 0, m.relief(m.math('MULTIPLY_ADD', f, .6, z), .006, .8)), 'pierre', 1.2)
@une
def vieille_tuile(t='halle'):
    """Tuile plate de Bourgogne : du brun fumé au rouge orangé, par taches ; lichen blond, coulées noires, mousse vers l'égout."""
    m = N('vieille tuile ' + t); p = m.rep(); w = monde(m); al = m.alea(); z = m.bruit(p, 10, 6, .65); f = m.bruit(p, 95, 5, .7); G = m.bruit(w, .38, 5, .62); g2 = m.bruit(w, 2.2, 5, .65)
    P = {'halle': [(.06, (.042, .029, .024)), (.28, (.100, .056, .040)), (.48, (.200, .090, .050)), (.68, (.295, .138, .070)), (.88, (.350, .205, .120))], 'maison': [(.06, (.036, .028, .024)), (.30, (.078, .052, .040)), (.55, (.125, .078, .056)), (.80, (.180, .118, .083)), (.95, (.23, .18, .135))]}[t]
    T = m.math('ADD', m.math('MULTIPLY', al, .52), m.math('ADD', m.math('MULTIPLY', z, .22), m.math('ADD', m.math('MULTIPLY', G, .55), m.math('MULTIPLY_ADD', g2, .30, -.30)))); col = m.rampe(T, P); a2 = m.math('FRACT', m.math('MULTIPLY', al, 7.31))
    li = m.math('MULTIPLY', m.seuil(m.bruit(p, 46, 5, .72), .52, .66), m.math('MULTIPLY', m.seuil(a2, .25, .95), m.seuil(m.math('ADD', g2, m.math('MULTIPLY', G, .4)), .55, .85))); col = m.mix(m.math('MULTIPLY', li, .75), col, (.36, .33, .235)); mo = m.math('MULTIPLY', m.seuil(m.bruit(w, 3.6, 7, .7), .58, .68), m.seuil(z, .40, .62)); col = m.mix(m.math('MULTIPLY', mo, .7), col, (.078, .080, .030)); col = m.mix(m.math('MULTIPLY', m.creux(.05), .72), col, (.020, .016, .012))
    return F_(m.fin(col, m.math('MULTIPLY_ADD', f, .22, .70), 0, m.relief(m.math('ADD', z, m.math('ADD', m.math('MULTIPLY', f, .6), m.math('MULTIPLY', mo, .9))), .0045, .8)), 'pierre', 1.2)
@une
def poutre(t='clair'):
    """Chêne resté dehors trois siècles : miel gris au soleil, brun sous le toit, fentes de séchage dans le fil."""
    m = N('poutre ' + t); p = m.rep(); w = monde(m); al = m.alea(); k = {'clair': 1.40, 'sombre': .50}[t]; g = m.bruit(m.rep((.9, 7, 7)), 1, 4, .6); fi = m.bruit(m.rep((5, 120, 120)), 1, 4, .68); ff = m.bruit(m.rep((18, 520, 520)), 1, 2, .6); ta = m.bruit(m.rep((1.6, 5, 5)), 1, 6, .64); T = m.math('ADD', m.math('MULTIPLY', g, .50), m.math('ADD', m.math('MULTIPLY', fi, .62), m.math('MULTIPLY_ADD', al, .22, -.20)))
    c = lambda *x: tuple(v * k for v in x); col = m.rampe(T, [(.24, c(.125, .085, .052)), (.44, c(.245, .162, .092)), (.62, c(.345, .244, .146)), (.80, c(.420, .326, .215))]); col = m.mix(m.math('MULTIPLY', m.seuil(ta, .46, .68), .62), col, c(.200, .172, .140)); fe = m.math('MULTIPLY', m.seuil(m.math('ABSOLUTE', m.math('SUBTRACT', m.bruit(m.rep((.85, 17, 17)), 1, 3, .55), .5)), .013, .003), m.seuil(m.bruit(m.rep((1.3, 4, 4)), 1, 2, .5), .42, .54)); col = m.mix(m.math('MULTIPLY', fe, .92), col, (.012, .008, .005))
    no = m.n('ShaderNodeTexVoronoi', {'Vector': m.rep((1.5, 4.2, 4.2)), 'Scale': 1.0}, feature='F1').outputs['Distance']; no = m.math('SUBTRACT', 1.0, m.seuil(no, .04, .15)); col = m.mix(m.math('MULTIPLY', no, .72), col, c(.070, .042, .024)); s = m.n('ShaderNodeSeparateXYZ', {0: w}); haut = m.seuil(s.outputs[2], 2.35, 3.2); col = m.mix(m.math('MULTIPLY', haut, .35), col, c(.110, .080, .058)); col = m.mix(m.math('MULTIPLY', m.arete(.012), .45), col, c(.50, .40, .28)); col = m.mix(m.math('MULTIPLY', m.creux(.10), .75), col, (.022, .015, .010))
    h = m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', fi, .8), m.math('ADD', m.math('MULTIPLY', ff, .25), m.math('MULTIPLY', g, .8))), m.math('MULTIPLY', fe, 2.6)); return F_(m.fin(col, m.math('MULTIPLY_ADD', fi, .2, .68), 0, m.relief(h, .0065, .9)), 'bois')
@une
def calcaire():
    m = N('calcaire use'); p = m.rep(); w = monde(m); z = m.bruit(p, 3.5, 8, .66); f = m.bruit(p, 70, 6, .72); t = m.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 32.0}, feature='F1').outputs['Distance']; s = m.n('ShaderNodeSeparateXYZ', {0: w}); col = m.rampe(m.math('MULTIPLY_ADD', f, .30, m.math('MULTIPLY', z, .72)), [(.30, (.300, .262, .205)), (.50, (.460, .410, .325)), (.70, (.580, .530, .430))]); tr = m.math('MULTIPLY', m.seuil(t, .20, .10), m.seuil(m.bruit(p, 7, 4, .6), .50, .60)); col = m.mix(m.math('MULTIPLY', tr, .7), col, (.085, .070, .052)); pied = m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z, .55, s.outputs[2]), .28, .80)); col = m.mix(m.math('MULTIPLY', pied, .50), col, (.185, .162, .125)); mo = m.math('MULTIPLY', pied, m.seuil(m.bruit(p, 9, 7, .7), .50, .62)); col = m.mix(m.math('MULTIPLY', mo, .7), col, (.080, .088, .035)); li = m.seuil(m.bruit(p, 13, 6, .7), .61, .68); col = m.mix(m.math('MULTIPLY', li, .55), col, (.40, .355, .20)); col = m.mix(m.math('MULTIPLY', m.creux(.06), .6), col, (.050, .042, .032))
    return F_(m.fin(col, .92, 0, m.relief(m.math('SUBTRACT', m.math('MULTIPLY_ADD', f, .55, z), m.math('MULTIPLY', tr, .5)), .013, .9)), 'pierre', 1.5)
def etage_doux(o, f):      # déplace les points d'une pièce
    q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); o.data.vertices.foreach_set('co', f(q).astype(np.float32).ravel()); o.data.update(); return o

# ---------------------------------------------------------------- le sol
def terrain(x, y): return .035 * onde(x, y, .55, 3) + .016 * onde(x, y, 1.9, 4) - .045 * np.exp(-((x - CANIVEAU(y)) / .28) ** 2)
def CANIVEAU(y): return 1.20 - .069 * (np.asarray(y, float) - 4.86)      # la ligne du caniveau, au pied du trottoir
def paves(x0, x1, y0, y1, garde=None, fin=True, mat=None):
    """Des rangs en travers de la rue, jamais droits : largeurs et longueurs tirées au sort, coins arrondis, pierres enfoncées."""
    g = A.R; C, D, W_ = [], [], []; y = y0; e_ = 1.0 if fin else 1.45      # au loin, moins de pierres
    while y < y1:
        l = g.uniform(.098, .140) * e_; x = x0 - g.uniform(0, .2); n = int((x1 - x0) / .15 / e_) + 4; L = g.uniform(.10, .20, n) * e_; X = x + np.cumsum(L) - L / 2; C.append(np.c_[X, np.full(n, y + l / 2)]); D.append(np.c_[L - g.uniform(.010, .022, n), np.full(n, l) - g.uniform(.010, .024, n)]); y += l
    C, D = np.concatenate(C), np.concatenate(D); X, Y_ = C.T; Y2 = Y_ + .11 * onde(X, Y_, .9, 11) + .035 * onde(X, Y_, 3.2, 12); X2 = X + .06 * onde(X, Y_, 1.1, 13); e = .05; pente = ((.11 * onde(X + e, Y_, .9, 11) + .035 * onde(X + e, Y_, 3.2, 12)) - (Y2 - Y_)) / e
    k = (X2 > x0) & (X2 < x1) & (Y2 > y0) & (Y2 < y1); k &= garde(X2, Y2) if garde is not None else True; X2, Y2, D, pente = X2[k], Y2[k], D[k], pente[k]; n = len(X2); z = terrain(X2, Y2); nx = -(terrain(X2 + .1, Y2) - z) / .1 + g.normal(0, .020, n); ny = -(terrain(X2, Y2 + .1) - z) / .1 + g.normal(0, .020, n); a = pente + g.normal(0, .030, n); R_ = axes(np.c_[np.cos(a), np.sin(a), -nx], np.c_[nx, ny, np.ones(n)])
    ep = .10; B.LOIN[0] = not fin; z = z - ep / 2 + g.normal(0, .0035, n) - .012 * (g.random(n) < .05)
    o = B.doux('paves', np.c_[X2, Y2, z], np.c_[D, np.full(n, ep)], mat or pave_use(), R_, .010, .0034, 5 if fin else 1, 4 if fin else 1, False); B.LOIN[0] = False; return o
def lit(x0, x1, y0, y1, pas, bas=.0075):      # le sable des joints, presque à fleur
    x, y = np.arange(x0, x1 + pas, pas), np.arange(y0, y1 + pas, pas); X, Y_ = np.meshgrid(x, y); z = terrain(X, Y_) - bas + .0045 * onde(X, Y_, 6, 21) + .0025 * onde(X, Y_, 19, 22); n, m = len(x), len(y); i = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)).ravel(); return A.maille('joint', np.stack([X, Y_, z], -1).reshape(-1, 3), np.stack([i, i + 1, i + n + 1, i + n], 1), terre_joint(), angle=180)
def bordure(y0, y1):      # la bordure de pierre du trottoir, usée, et ses pavés
    g = A.R; y = y0; C, D, X = [], [], []; p = pave_use()
    while y < y1: l = g.uniform(.75, 1.25); C.append((CANIVEAU(y + l / 2) - .36, y + l / 2, .015)); D.append((l - .035, .19, .20)); X.append((-.069, 1, 0)); y += l
    n = len(C); return B.doux('bordure', C, D, p, axes(X + np.c_[g.normal(0, .012, n), np.zeros(n), g.normal(0, .008, n)], np.tile([0, 0, 1.0], (n, 1))), .014, .0045, 16, 4, False)

# ---------------------------------------------------------------- la halle
X0, X1, Y0, Y1, ZE, ZF, E = 4.90, 18.90, 5.95, 25.90, 2.92, 9.65, 3.1      # l'égout, le faîte, le recul des croupes (plus raides que les longs pans)
PX = (5.75, 9.85, 13.95, 18.05); PY = tuple(np.linspace(6.85, 25.0, 6)); XF = (X0 + X1) / 2
def fatigue(p):      # trois siècles de poids : le toit creuse entre les fermes, le faîte s'affaisse au milieu
    x, y, z = p.T; f = np.clip((z - ZE) / (ZF - ZE), 0, 1); t = (y - PY[0]) / (PY[1] - PY[0]); d = -.060 * (1 - np.cos(TAU * t)) / 2 * (.35 + .65 * np.sin(PI * f)) - .13 * f * np.sin(PI * np.clip((y - Y0) / (Y1 - Y0), 0, 1)) + .042 * onde(x + z, y, .75, 31) + .016 * onde(x + z * .7, y, 2.6, 32); q = p.copy(); q[:, 2] += d; return q
def pan(nom, P0, P1, P2, P3, mat, w=.150, e=.092, manque=0.0):
    """Un pan de tuiles plates, égout P0 P1, faîte P3 P2 : pureau court, tuiles qui bâillent, quelques-unes glissées."""
    P0, P1, P2, P3 = (np.array(p, float) for p in (P0, P1, P2, P3)); u = P1 - P0; l = np.linalg.norm(u); u /= l; v = P3 - P0; v = v - u * (v @ u); h = np.linalg.norm(v); v /= h; zz = np.cross(u, v); a, b = (P3 - P0) @ u, (P2 - P0) @ u; g = A.R; ns, nt = int(l / w) + 1, int(h / e); s, t = np.meshgrid(np.arange(ns) * w, (np.arange(nt) + .5) * e); s = s + (np.arange(nt)[:, None] % 2) * w / 2 + g.normal(0, .007, s.shape); s, t = s.ravel(), t.ravel(); k = (s > a * t / h) & (s < l + (b - l) * t / h) & (g.random(len(s)) >= manque); s, t = s[k], t[k]; n = len(s)
    gl = g.random(n); t = t + g.normal(0, .006, n) - .035 * (gl < .012); C = P0 + s[:, None] * u + t[:, None] * v; C2 = fatigue(C + v * .1); C = fatigue(C); V = C2 - C; V /= np.linalg.norm(V, axis=1)[:, None]; an = .135 + g.normal(0, .026, n) + .05 * (gl > .985); U = u + np.outer(g.normal(0, .030, n) + .10 * (gl < .012), v) + np.outer(g.normal(0, .020, n), zz); ZZ = np.cross(U, V); ZZ /= np.linalg.norm(ZZ, axis=1)[:, None]; V2 = V * np.cos(an)[:, None] - ZZ * np.sin(an)[:, None]; ZZ = np.cross(U, V2)
    return B.doux(nom, C + ZZ * (.034 + g.normal(0, .003, n))[:, None], np.c_[w - g.uniform(.004, .012, n), np.full(n, e * 2.05), np.full(n, .017)], mat, axes(np.cross(V2, ZZ), ZZ), .006, .0030, 2, 2, False, .004)
def aretier(a, b, r=.098):      # tuiles creuses scellées au mortier blond, mangées de lichen
    a, b = np.array(a, float), np.array(b, float); n = max(2, int(np.linalg.norm(b - a) / .34)); t = np.linspace(0, 1, n + 1); P = fatigue(a + (b - a) * t[:, None]); g = A.R; m = tuile_grise(); mo = mortier(); Q_ = np.linspace(0, 1, n * 6 + 1); L = np.stack([np.interp(Q_, t, P[:, i]) for i in range(3)], 1); L += np.c_[onde(Q_ * 60, Q_, 2, 5) * .010, onde(Q_ * 60, Q_, 2, 6) * .010, onde(Q_ * 60, Q_, 2, 7) * .012 - .030]; A.tube('mortier', L, .092 + .013 * onde(Q_ * 60, Q_ * 0, 3, 9), mo, 18)
    for i in range(n):
        p, q = P[i], P[i + 1]; d = q - p; l = np.linalg.norm(d); d /= l; s = np.cross(d, [0, 0, 1.0]); s /= np.linalg.norm(s); h = np.cross(s, d); th = np.linspace(.12, PI - .12, 13); dx = g.normal(0, .008, 2); V = [p + d * l * (x * 1.10 - .02) + s * dx[0] + h * (dx[1] + .008) + (math.cos(w) * s + math.sin(w) * h) * (k * (r + .012 * (1 - x))) for k in (1, .86) for x in (0, .5, 1) for w in th]; m_ = 13; F = [(o + j, o + j + 1, o + m_ + j + 1, o + m_ + j) for o in (0, m_) for j in range(12)] + [(o + m_ + j, o + m_ + j + 1, o + j + 1, o + j) for o in (3 * m_, 4 * m_) for j in range(12)] + [(3 * m_ + j, 3 * m_ + j + 1, j + 1, j) for j in range(12)] + [(2 * m_ + j, 2 * m_ + j + 1, 5 * m_ + j + 1, 5 * m_ + j) for j in range(12)]; A.maille('faitiere', V, F, m, angle=40)
@une
def tuile_grise(): m = N('faitiere grise'); p = m.rep(); al = m.alea(); z = m.bruit(p, 9, 7, .68); f = m.bruit(p, 90, 5, .7); col = m.rampe(m.math('MULTIPLY_ADD', al, .4, m.math('MULTIPLY', z, .75)), [(.25, (.085, .062, .046)), (.50, (.190, .145, .105)), (.75, (.300, .265, .195))]); col = m.mix(m.math('MULTIPLY', m.seuil(m.bruit(p, 22, 6, .7), .50, .62), .75), col, (.37, .345, .245)); return F_(m.fin(col, .9, 0, m.relief(m.math('MULTIPLY_ADD', f, .6, z), .006, .9)), 'pierre', 1.3)
@une
def mortier(): return Q.famille(A.uni('mortier vieux', (.27, .245, .195), .95, .12, 60, .006, c2=(.120, .110, .075)), 'pierre', 1.4)
def poteau(x, y, liens):
    """Un chêne à peine équarri sur sa pile de calcaire ; liens : les côtés (radians) où part une jambe de force."""
    g = A.R; s = int(g.integers(9999)); h = g.uniform(.88, 1.02); w = g.uniform(.66, .72); ca = calcaire(); po = poutre()
    for k, (z0, z1, l) in enumerate(((-.12, h * .74, w), (h * .743, h, w - .05))): o = Z.planche('pile', (l, l, z1 - z0), ca, (0, 0, (z0 + z1) / 2), ar=.045, jeu=.010, coupes=14, seg=4); etage_doux(o, lambda q: q * np.c_[1 - .035 * q[:, 2], 1 - .035 * q[:, 2], np.ones(len(q))] + .011 * np.stack([A._bruit(q, 5, s + k + i) for i in range(3)], 1) * [1, 1, .5]); place(o, (x, y, 0), (0, 0, g.normal(0, .02)))
    c = g.uniform(.38, .44); H = ZE + .10; tors = g.normal(0, .020, 4); o = planche('poteau', (H - h, c, c), po, (0, 0, h + (H - h) / 2), (0, PI / 2, 0), .020, .007, coupes=30, seg=4); etage_doux(o, lambda q: q + np.c_[tors[0] * np.sin(q[:, 2] * 2.1 + s) + .005 * A._bruit(q * [1, 1, .4], 9, s), tors[1] * np.sin(q[:, 2] * 1.8 + 2 * s) + .005 * A._bruit(q * [1, 1, .4], 9, s + 1), np.zeros(len(q))]); place(o, (x, y, 0))
    for r in liens:
        t = np.linspace(0, 1, 17); a, b = g.uniform(1.0, 1.18), g.uniform(1.05, 1.25); q = [(.13 + a * u, H - b + (b - .02) * u ** .90) for u in t]; e = g.uniform(.17, .21); d = np.gradient(np.array(q), axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; ha = [(px - dz * e, pz + dx * e) for (px, pz), (dx, dz) in zip(q, d)][::-1]; o = Z.contour('jambe', q + ha, .17, po, ar=.016, fil='z'); al = float(o.data.attributes['alea'].data[0].value); an = math.atan2(b, a); c_ = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c_); c_ = c_.reshape(-1, 3); lo = np.stack([c_[:, 0] * math.cos(an) + c_[:, 2] * math.sin(an), c_[:, 1], c_[:, 2] * math.cos(an) - c_[:, 0] * math.sin(an)], 1) + [al * 37, al * 5, al * 3]; o.data.attributes['repere'].data.foreach_set('vector', lo.astype(np.float32).ravel()); etage_doux(o, lambda q: q + .007 * np.stack([A._bruit(q, 7, s + 5 + i) for i in range(3)], 1)); place(o, (x, y, 0), (0, 0, r))
def halle():
    g = A.R; so = poutre('sombre'); cl = poutre(); tu = vieille_tuile('halle')
    for i, x in enumerate(PX):
        for j, y in enumerate(PY): poteau(x, y, [r for r, ok in ((0, i < 3), (PI, i > 0), (PI / 2, j < 5), (-PI / 2, j > 0)) if ok])
    vieux = lambda o, k=.012: etage_doux(o, lambda q, s=int(g.integers(9999)): q + k * np.stack([A._bruit(q, 2.2, s + i) for i in range(3)], 1))
    for x in PX: ext = x in (PX[0], PX[-1]); [vieux(planche('sabliere', (PY[j + 1] - PY[j] - .01, .30, .30), cl if ext else so, (x, (PY[j] + PY[j + 1]) / 2, ZE + .22), (0, 0, PI / 2), .022, .012, coupes=30, seg=3)) for j in range(5)]
    for j, y in enumerate(PY): [vieux(planche('entrait', (PX[i + 1] - PX[i] - .01, .28, .32), cl if j in (0, 5) else so, ((PX[i] + PX[i + 1]) / 2, y, ZE + .30), ar=.022, jeu=.012, coupes=30, seg=3)) for i in range(3)]
    for y in PY[1:-1]:
        planche('poincon', (ZF - ZE - .9, .24, .24), so, (XF, y, (ZF + ZE) / 2 - .1), (0, PI / 2, 0), .02, .01)
        for s in (-1, 1): a = math.atan2(ZF - ZE, X1 - XF); L = math.hypot(ZF - ZE, X1 - XF) - 1.5; planche('arbaletrier', (L, .20, .24), so, (XF + s * (X1 - XF) * .47, y, (ZF + ZE) / 2 + .02), (0, s * a, 0), .02, .01)
    coins = np.array([(X0, Y0, ZE), (X1, Y0, ZE), (X1, Y1, ZE), (X0, Y1, ZE), (XF, Y0 + E, ZF), (XF, Y1 - E, ZF)]); pans = [(coins[3], coins[0], coins[4], coins[5]), (coins[0], coins[1], coins[4], coins[4]), (coins[1], coins[2], coins[5], coins[4]), (coins[2], coins[3], coins[5], coins[5])]; bas = np.array([0, 0, -.065])
    for P0, P1, P2, P3 in pans:
        pan('vieilles tuiles', P0, P1, P2, P3, tu); n = 40; U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); q = (P0 * (1 - U[..., None]) + P1 * U[..., None]) * (1 - V[..., None]) + (P3 * (1 - U[..., None]) + P2 * U[..., None]) * V[..., None]; i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); A.maille('voliges', fatigue(q.reshape(-1, 3)) + bas * .5, np.stack([i + n, i + n + 1, i + 1, i], 1), so, angle=180)
        l = np.linalg.norm(P1 - P0); u = (P1 - P0) / l; m = int(l / .42); s = (np.arange(m) + .5) * l / m; v = P3 - P0; v = v - u * (v @ u); h = np.linalg.norm(v); v /= h; a, b = (P3 - P0) @ u, (P2 - P0) @ u; ht = np.minimum(np.where(s < a, s / max(a, 1e-6), 1), np.where(s > b, (l - s) / max(l - b, 1e-6), 1)) * h; z = np.cross(u, v); C = P0 + s[:, None] * u + (ht / 2 - .05)[:, None] * v - z * .13; Z.blocs('chevrons', C, np.c_[ht + .1, np.full(m, .09), np.full(m, .11)], so, axes(np.tile(v, (m, 1)), np.tile(-z, (m, 1))), ch=.008, bas=True, jeu=.007); planche('chanlatte', (l, .10, .05), cl, tuple((P0 + P1) / 2 - [0, 0, .075] + v * .05), (0, 0, math.atan2(u[1], u[0])), .008, .010, coupes=40)
    for a, b in ((coins[0], coins[4]), (coins[1], coins[4]), (coins[2], coins[5]), (coins[3], coins[5]), (coins[4], coins[5])): aretier(a + [0, 0, .06], b + [0, 0, .06])

# ---------------------------------------------------------------- les maisons du fond
def crepi(c): return B.crepi(c, .75)
