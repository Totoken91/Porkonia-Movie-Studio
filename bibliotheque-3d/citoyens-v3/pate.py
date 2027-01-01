"""Pâte à modeler : les volumes communs aux nouveaux citoyens. Chaque personnage est sculpté dans sa pose, pièce par pièce.
Mètres, z en haut. Une tête se sculpte dans son repère (le visage vers -y) puis se tourne avec R, t."""
import sys, os, numpy as np, bpy
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.dirname(ICI); sys.path[:0] = [ICI, BIB, BIB + '/citoyens-v2']
from formes import *; import matieres as X
from matieres import M, lin
FIN = float(os.environ.get('FIN', 1)); PIECES = []; LIEN = ['racine']; OS = {}
def lier(q): LIEN[0] = q      # l'os (ou la règle v -> {os: poids}) des prochaines pièces
def os_neuf(nom, parent, tete, bout=None): OS[nom] = (parent, [float(x) for x in tete], [float(x) for x in (bout if bout is not None else np.asarray(tete, float) + (0, 0, .06))])
def membre(a, b, S, E, W, k=.055):
    """Un membre à deux os : le pli se fait en douceur autour du coude ou du genou."""
    S, E, W = (np.asarray(x, float) for x in (S, E, W)); n = unit(unit(E - S) + unit(W - E)); return lambda v: (lambda w: {a: 1 - w, b: w})(lisse(-k, k, (v - V(*E)) @ V(*n)))
def fondu(a, b, z0, z1, axe=2): return lambda v: (lambda w: {a: 1 - w, b: w})(lisse(z0, z1, v[:, axe]))
def attacher(o, v):
    w = LIEN[0](np.asarray(v, F)) if callable(LIEN[0]) else {LIEN[0]: None}
    for n, x in w.items():
        g = o.vertex_groups.new(name=n)
        if x is None: g.add(range(len(v)), 1., 'REPLACE'); continue
        q = np.round(np.clip(x, 0, 1) * 40).astype(int)
        for k in range(1, 41):
            i = np.nonzero(q == k)[0]
            if len(i): g.add(i.tolist(), k / 40, 'REPLACE')
def squelette(nom):
    A = bpy.data.armatures.new(nom); a = bpy.data.objects.new(nom, A); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, t, b) in OS.items(): e = A.edit_bones.new(n); e.head, e.tail = t, b; e.parent = A.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in PIECES:
        o.parent = a
        if o.type == 'MESH': o.modifiers.new('os', 'ARMATURE').object = a
    return a
def unit(a): a = np.asarray(a, float); return a / np.linalg.norm(a)
def repere(u, w):
    """Matrice (v, w, u) en colonnes : u l'axe long, w la face."""
    u = unit(u); w = np.asarray(w, float); w = unit(w - u * (w @ u)); return np.stack([np.cross(w, u), w, u], 1).astype(F)
def courbe(pts, rs, n=8):
    p = np.asarray(pts, float); r = np.asarray(rs, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); s = np.linspace(0, len(p) - 1, (len(p) - 1) * n + 1); i = np.minimum(s.astype(int), len(p) - 2); t = (s - i)[:, None]; a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), np.interp(s, np.arange(len(p)), r)
def boudin(P, pts, rs, n=8, plat=None):
    """Un tube souple. plat = (direction, facteur) l'aplatit."""
    p, r = courbe(pts, rs, n)
    if plat: w, k = unit(plat[0]), plat[1]; A = (np.eye(3) + (1 / k - 1) * np.outer(w, w)).astype(F); P = P @ A; p = p @ A
    d = np.full(len(P), 9., F)
    for i in range(len(p) - 1): d = np.minimum(d, os_(P, p[i], p[i + 1], r[i], r[i + 1]))
    return d * (plat[1] ** .5 if plat else 1)
def abscisse(P, pts, n=40):
    """Position (en m) le long du tube, pour les plis et les raies."""
    p, _ = courbe(pts, np.ones(len(pts)), n); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = cKDTree(p); _, i = t.query(P); i = np.clip(i, 1, len(p) - 2); d = p[i + 1] - p[i - 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); return (s[i] + ((P - p[i]) * d).sum(1)).astype(F)
def plis(P, pts, ou, large, amp=.006, pas=.045):
    s = abscisse(P, pts); return amp * np.sin(6.283 * s / pas + 9 * P[:, 0] + 14 * P[:, 1]) * np.exp(-((s - ou) / large) ** 2)
def piece(nom, f, lo, hi, h, mat, attr=None, cible=26000, R=None, t=(0, 0, 0)):
    v, q = mailler(f, lo, hi, h * FIN); v, q = alleger(v, q, cible); a = attr(v) if attr else {}; a = dict(a); a['repos'] = v
    if R is not None: v = v @ np.asarray(R, F).T
    o = objet(nom, v + V(*t), q, mat, a); attacher(o, v + V(*t)); PIECES.append(o); return o
def tube(nom, pts, rs, mat, h=.005, plat=None, col=None, f2=None, **k):
    p, r = courbe(pts, rs); m = r.max() + .02; g = (lambda P: f2(P, boudin(P, pts, rs, 8, plat))) if f2 else (lambda P: boudin(P, pts, rs, 8, plat)); return piece(nom, g, p.min(0) - m, p.max(0) + m, h, mat, col, **k)
def pate(nom, coul=None, attr=None, rug=.62, sss=0., grain=1., pois=None, raies=None, coat=0.):
    """Pâte mate et colorée, avec de vagues traces de doigts."""
    m = M(nom); c = m.attr(attr) if attr else m.mel(1, lin(coul), lin(coul)); g = m.bruit(9, 3); c = m.mel(m.math('MULTIPLY', m.math('SUBTRACT', g, .4), .5), c, m.mel(1, c, (.78, .70, .72), 'MULTIPLY'))
    if pois or raies: q = m.attr('q', True); x, y, _ = m.sep(q)
    if pois: v = m.n('TexVoronoi', 0, Vector=q, Scale=1 / pois[1], Randomness=0.); c = m.mel(m.rampe(v, (.29, 1.), (.31, 0.)), c, lin(pois[0]))
    if raies: c = m.mel(m.math('LESS_THAN', m.math('FRACT', m.math('DIVIDE', x, raies[1])), .5), c, lin(raies[0]))
    e = m.n('TexNoise', 0, Vector=m.objet(), Scale=24., Detail=2., Distortion=.6); d = m.n('TexWave', 1, {'wave_type': 'RINGS'}, Vector=m.objet(), Scale=95., Distortion=5., Detail=1.)
    n = m.bosse(e, .004, .30 * grain); m.bosse(m.math('MULTIPLY', d, m.rampe(m.bruit(13, 2), (.55, 0.), (.66, 1.))), .0005, .30 * grain, n)
    m.met(m.b, Base_Color=c, Roughness=rug, Specular_IOR_Level=.35, Subsurface_Weight=sss, Subsurface_Radius=(1, .4, .3), Subsurface_Scale=.008, Coat_Weight=coat, Coat_Roughness=.15); return m.m
def uni(nom, coul, rug=.5, metal=0., coat=0.): return M(nom, Base_Color=lin(coul), Roughness=rug, Metallic=metal, Coat_Weight=coat, Coat_Roughness=.05).m
def blend(c, k, d): return c * (1 - k[:, None]) + np.asarray(lin(d) if isinstance(d, str) else d, F) * k[:, None]
def oreille(base, u, w, L, W, bend=.25, creux=2.2, pointe=.45, ep=.02):
    E = repere(u, w); base = V(*base)
    def loc(P): q = (P - base) @ E; s = q[:, 2] / L; return q[:, 0], q[:, 1] - bend * L * np.sign(s) * s * s + 0 * s, s
    def f(P):
        v, y, s = loc(P); ww = W * (1 - pointe * np.clip(s, 0, 1)); y = y - creux * v * v / max(W, .01) * .5; return ell(np.stack([v * W / ww, s * L, y], 1).astype(F), (0, L * .5, 0), (W, L * .56, ep)) * .75
    def dedans(P): v, y, s = loc(P); ww = W * (1 - pointe * np.clip(s, 0, 1)); y = y - creux * v * v / W * .5; return lisse(.004, .012, y) * lisse(1, .72, np.sqrt((v / ww / .84) ** 2 + ((s - .5) / .50) ** 2))
    return f, dedans
# un nom de sortie en _objets.blend : le personnage tient son objet ; sinon c'est le modèle de base, les mains libres
OBJETS = any(a.endswith('_objets.blend') for a in sys.argv)
def main(nom, poignet, vers, dos, peau, corne, ouvert=.5, plie=.3, t=1., cote=1, poing=False):
    """Deux gros doigts et leur onglon. vers : direction de la main ; dos : où regarde le dos de la main ; ouvert : écart ; plie : flexion vers la paume.
    poing : les doigts se referment autour d'un manche fin, posé en travers de la paume en (·, -.046, .079) * t."""
    E = repere(vers, dos); p = V(*poignet); g = lambda a, y, z: p + E @ V(a, y, z) * t; D = []
    for s in (-1, 1): a = s * (.020 + .030 * ouvert); D.append(([g(s * .012, 0, .035), g(a * 1.25, -.012 * plie, .075), g(a * 1.45, -.055 * plie, .112), g(a * (1.45 - .5 * plie), -.11 * plie, .142 - .03 * plie)], [.027 * t, .027 * t, .025 * t, .021 * t]))
    if poing: D = [([g(s * .014, 0, .035), g(s * .029, -.004, .092), g(s * .030, -.046, .117), g(s * .030, -.083, .088), g(s * .028, -.076, .052)], [.027 * t, .027 * t, .026 * t, .025 * t, .021 * t]) for s in (-1, 1)]
    P0 = [g(0, 0, -.02), g(0, 0, .02), g(0, -.002, .05)]
    def f(P):
        d = boudin(P, P0, [.025 * t, .031 * t, .033 * t]); 
        for q, r in D: d = smin(d, boudin(P, q, r), .018 * t)
        return d
    tip = [q[-1] for q, _ in D]
    def col(P): k = np.zeros(len(P), F); [np.maximum(k, lisse(.036 * t, .031 * t, np.linalg.norm(P - (b + unit(b - a) * .012 * t), axis=1)), out=k) for a, b in ((q[-2], q[-1]) for q, _ in D)]; return {'c_peau': blend(np.tile(np.asarray(lin(corne[0]) if isinstance(corne, tuple) else peau[0], F), (len(P), 1)), k, corne[1])}
    a = np.array([p] + [x for q, _ in D for x in q]); return piece(nom, f, a.min(0) - .06, a.max(0) + .06, .0035, peau[1], col, 9000)
def sabot(nom, p, avant, mat, L=.17, W=.075, H=.075, semelle=None, haut=(0, 0, 1)):
    """Un sabot fendu, posé en p (dessous du talon), tourné vers avant."""
    E = repere(avant, haut); p = V(*p)
    def f(P):
        q = (P - p) @ E; d = smin(ell(q, (0, H * .62, L * .16), (W * .86, H * .95, L * .42)), ell(q, (0, H * .42, L * .5), (W, H * .66, L * .52)), .03); d = smax(d, -q[:, 1], .012); return smax(d, -np.maximum(np.abs(q[:, 0]) - .006 - .10 * np.clip(q[:, 2] - L * .62, 0, 1), (L * .56 - q[:, 2])), .010)
    c = p + E @ V(0, H * .5, L * .4); return piece(nom, f, c - .18, c + .18, .0045, mat, None, 9000)
def yeux(S, t, noir='#120C0C'):
    """Deux billes blanches qui roulent, une paupière en demi-coque qui bascule. Chaque œil : c, r, regard, pup, paup (couleur), mat, bas (paupière du bas, facultative)."""
    mo = X.M('bille'); a = mo.attr('a'); mo.met(mo.b, Base_Color=mo.mel(mo.rampe(a, (.495, 1.), (.505, 0.)), lin('#F7F3E8'), lin(noir)), Roughness=.22, Coat_Weight=1., Coat_Roughness=.03); ecl = X.M('eclat'); ecl.met(ecl.b, Base_Color=(1, 1, 1), Emission_Color=(1, 1, 1), Emission_Strength=1.4)
    for i, s in enumerate(S):
        c, r = V(*s['c']), s['r']; g = V(0, -1, 0); n = 'RL'[i]; os_neuf('oeil.' + n, 'tete', c + V(*t)); os_neuf('paup.' + n, 'tete', c + V(*t)); lier('oeil.' + n); k = dict(R=np.eye(3), t=t)
        def att(v, c=c, s=s): u = v - c; u /= np.linalg.norm(u, axis=1, keepdims=True); return {'a': np.arccos(np.clip(u @ g, -1, 1)) / s['pup'] * .5}
        piece('oeil' + n, lambda P: boule(P, c, r), c - r - .01, c + r + .01, .0022, mo.m, att, 20000, **k)
        e = unit(g + np.array([-.34, 0, .40]) * s['pup'] * 1.25); q = c + e * r; z = r * s['pup'] * .26; piece('eclat' + n, lambda P: boule(P, q, z), q - z * 1.4, q + z * 1.4, z / 7, ecl.m, None, 1500, **k)
        peau = lambda v, s=s: {'c_peau': np.tile(np.asarray(lin(s['paup']), F), (len(v), 1))}
        lier('paup.' + n); piece('paup' + n, lambda P: smax(smax(boule(P, c, r + .008), -boule(P, c, r - .002), .002), -.14 * r - (P[:, 2] - c[2]), .007), c - r - .02, c + r + .02, .0028, s['mat'], peau, 12000, **k)
        if 'bas' in s: lier('tete'); piece('bas' + n, lambda P: smax(smax(boule(P, c, r + .007), -boule(P, c, r - .002), .002), (P[:, 2] - c[2]) + s['bas'] * r, .007), c - r - .02, c + r + .02, .0028, s['mat'], peau, 9000, **k)
    lier('tete')
