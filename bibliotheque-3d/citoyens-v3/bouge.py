"""Donner une pose à un citoyen : on dit où vont les mains, les pieds, la tête ; les coudes et les genoux suivent.
Une pose est un dictionnaire (angles en degrés, mètres) :
  ou, lacet                    place et direction dans la scène
  bassin, buste, tete          (rx, ry, rz) ; rx > 0 penche en avant ; ajouter 'bassin_d', 'tete_d' pour un décalage
  main.R, main.L               dict(p=point, vers=.., dos=.., coude=direction du coude, sur='buste'|'racine')
  pied.R, pied.L               dict(p=cheville, rx=pointe, rz=..)
  ouvre, colere                paupières : 1 grand ouvert, .5 à moitié, 0 fermé ; colere en degrés. ouvre peut être (droite, gauche)
  regard                       (x, z) en degrés : x > 0 vers sa gauche, z > 0 vers le haut
  machoire, sourcils           degrés ; (hauteur en m, inclinaison)
  autres                       {os: (rotation, décalage)}
Acteur.jouer(liste de poses, pas de temps) calcule aussi ce qui ballotte : ressorts = {os: (raideur, frein, mollesse max)}."""
import bpy, numpy as np, math
def unit(a): a = np.asarray(a, float); return a / max(np.linalg.norm(a), 1e-9)
def Rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(r): return Rz(r[2]) @ Ry(r[1]) @ Rx(r[0])
def rep(u, w): u = unit(u); w = np.asarray(w, float); w = unit(w - u * (w @ u)); return np.stack([np.cross(w, u), w, u], 1)
def T4(R, p, q=None):
    """Tourne autour de p puis amène p en q."""
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = (p if q is None else np.asarray(q, float)) - R @ p; return M
def app(M, p): return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]
def vers_(a, b):
    """La plus courte rotation de a vers b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return -np.eye(3) + 2 * np.outer(rep(a, (.3, .5, .8))[:, 1], rep(a, (.3, .5, .8))[:, 1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
class Acteur:
    RESSORTS = {'oreille.R': (260, 11, 40), 'oreille.L': (260, 11, 40), 'chou': (260, 9, 15), 'jupe': (170, 10, 22), 'tablier2': (120, 8, 70), 'meche': (200, 10, 50), 'chev1': (190, 11, 16), 'chev2': (150, 9, 24), 'chev3': (120, 7, 32)}
    AXE = {'jupe': (0, 0, -.3), 'tablier2': (0, 0, -.25), 'chou': (0, 0, .35), 'meche': (0, .15, .05)}
    def __init__(s, arm):
        s.a = arm; s.P = {b.name: np.array(b.head_local) for b in arm.data.bones}; s.B = {b.name: np.array(b.tail_local) for b in arm.data.bones}; s.par = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}; s.rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}; s.ordre = [b.name for b in arm.data.bones]
        for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    def deux_os(s, D, haut, bas, bout, S1, cible, pole):
        """Deux os vers une cible ; le pli va du côté de « pole »."""
        S0, E0, W0 = s.P[haut], s.P[bas], s.P[bout]; a, b = np.linalg.norm(E0 - S0), np.linalg.norm(W0 - E0); d = cible - S1; L = np.linalg.norm(d); m = (a + b) * .998; L2 = min(max(L, abs(a - b) + .02), m); u = d / max(L, 1e-6); W1 = S1 + u * L2; x = (a * a - b * b + L2 * L2) / (2 * L2); h = math.sqrt(max(a * a - x * x, 0)); w = np.asarray(pole, float); w = unit(w - u * (w @ u)); E1 = S1 + u * x + w * h
        D[haut] = T4(vers_(E0 - S0, E1 - S1), S0, S1); D[bas] = T4(vers_(W0 - E0, W1 - E1), E0, E1); return W1
    def resoudre(s, p):
        P, D = s.P, {}; z3 = (0, 0, 0); g = lambda k, d=z3: np.asarray(p.get(k, d), float)
        D['racine'] = T4(Rz(p.get('lacet', 0)), P['racine'], g('ou')); r = D['racine']; bd = lambda par, n, R, d=z3: D[par] @ T4(R, P[n], P[n] + np.asarray(d, float))
        D['bassin'] = bd('racine', 'bassin', eul(g('bassin')), g('bassin_d')); D['buste'] = bd('bassin', 'buste', eul(g('buste'))); D['tete'] = bd('buste', 'tete', eul(g('tete')), g('tete_d'))
        for n, k in (('R', -1), ('L', 1)):
            q = p['main.' + n]; base = D[q.get('sur', 'racine')]; W = s.deux_os(D, 'bras.' + n, 'avant_bras.' + n, 'main.' + n, app(D['buste'], P['bras.' + n]), app(base, q['p']), base[:3, :3] @ np.asarray(q.get('coude', (k * .6, .5, -.6)), float))
            m0 = unit(P['main.' + n] - P['avant_bras.' + n]); E0 = rep(m0, (0, -.3, 1)); E1 = rep(base[:3, :3] @ np.asarray(q['vers'], float), base[:3, :3] @ np.asarray(q['dos'], float)) if 'vers' in q else D['avant_bras.' + n][:3, :3] @ E0; D['main.' + n] = T4(E1 @ E0.T, P['main.' + n], W)
            q = p.get('pied.' + n, {}); C = s.deux_os(D, 'cuisse.' + n, 'tibia.' + n, 'pied.' + n, app(D['bassin'], P['cuisse.' + n]), app(r, q.get('p', P['pied.' + n])), r[:3, :3] @ np.asarray(q.get('genou', (k * .12, -1, .0)), float)); D['pied.' + n] = T4(r[:3, :3] @ eul((q.get('rx', 0), 0, q.get('rz', 0))), P['pied.' + n], C)
        o = p.get('ouvre', .8); o = o if isinstance(o, (tuple, list)) else (o, o); h, inc = p.get('sourcils', (0, 0)) if not isinstance(p.get('sourcils', 0), dict) else (0, 0); gx, gz = p.get('regard', (0, 0))
        for i, (n, k) in enumerate((('R', -1), ('L', 1))):
            D['paup.' + n] = bd('tete', 'paup.' + n, Ry(-k * p.get('colere', 0)) @ Rx(56 - 108 * o[i])); D['oeil.' + n] = bd('tete', 'oeil.' + n, Rz(gx) @ Rx(-gz)); hh = p['sourcils'][n] if isinstance(p.get('sourcils'), dict) else (h, inc); D['sourc.' + n] = bd('tete', 'sourc.' + n, Ry(k * hh[1]), (0, -.002, hh[0]))
        if 'machoire' in P: D['machoire'] = bd('tete', 'machoire', Rx(p.get('machoire', 0)))
        for n in s.ordre:
            if n in D: continue
            R, d = p.get('autres', {}).get(n, (z3, z3)); D[n] = bd(s.par[n], n, eul(R), d)
            if n == 'plateau' and 'plateau' in p: q, R = p['plateau']; D[n] = T4(r[:3, :3] @ eul(R), P[n], app(r, q))
        return D
    def jouer(s, poses, dt, sans=()):
        F = [s.resoudre(p) for p in poses]; sub = 8; h = dt / sub
        for n, (k, c, lim) in s.RESSORTS.items():
            if n not in s.P or n in sans: continue
            ax = np.array(s.AXE[n], float) if n in s.AXE else s.B[n] - s.P[n]; ln = np.linalg.norm(ax); pt = [app(D[n], s.P[n] + ax) for D in F]; q, v = pt[0].copy(), np.zeros(3)
            for i, D in enumerate(F):
                a, b = pt[max(i - 1, 0)], pt[i]
                for j in range(sub): c_ = a + (b - a) * (j + 1) / sub; v += h * (k * (c_ - q) - c * v); q = q + h * v
                piv = app(D[n], s.P[n]); d0, d1 = pt[i] - piv, q - piv; R = vers_(d0, d1); an = math.degrees(math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
                if an > lim: d1 = unit(d0) * (1 - lim / an) + unit(d1) * lim / an; R = vers_(d0, d1)
                M = np.eye(4); M[:3, :3] = R; M[:3, 3] = piv - R @ piv; D[n] = M @ D[n]
        return [s.bases(D) for D in F]
    def bases(s, D): return {n: np.linalg.inv(s.rest[n]) @ (np.linalg.inv(D[s.par[n]]) if s.par[n] else np.eye(4)) @ D[n] @ s.rest[n] for n in s.ordre}
    def poser(s, b):
        from mathutils import Matrix
        for n, M in b.items(): s.a.pose.bones[n].matrix_basis = Matrix(M.tolist())
def charger(chemin, col=None):
    with bpy.data.libraries.load(chemin) as (a, b): b.objects = list(a.objects)
    for o in b.objects: (col or bpy.context.scene.collection).objects.link(o)
    return Acteur(next(o for o in b.objects if o.type == 'ARMATURE'))
