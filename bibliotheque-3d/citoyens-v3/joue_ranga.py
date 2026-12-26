"""Le jeu des Ranga Boyz : au repos, tous la même tenue ; _danse est la pose finale, tous ensemble."""
from joue import S, C, lis, mix, bosse, clin
from ranga_mesures import BOYZ
def _repos(nom, t, ou=(0, 0, 0), lacet=0, regard=(0, 1)):
    B = BOYZ[nom]; i = list(BOYZ).index(nom); b = S(t / 2.2 + i * .17); x, y, z = B['P']; bras = {'main.' + n: dict(p=(k * (x - .010), y - .010 * k * b, z - .012 + .005 * k * b), vers=(-k * .06, -.22, -1), dos=(k, -.40, 0), coude=(k * .8, .8, 0), sur='buste') for n, k in (('R', -1), ('L', 1))}; ch = B['J'][2]; s = 1
    return dict(ou=ou, lacet=lacet, bassin=(0, 2 * s + b, 0), bassin_d=(.010 * s + .005 * b, 0, -.006), buste=(-1 + b, -2.5 * s - b, 2 * s), tete=(2 + b, 4 * s + 1.5 * S(t / 2.2 + i * .17 - .1), 5 * s), **bras, **{'pied.' + n: dict(p=(k * (B['pied'] - .012), -.02 * (k == s), ch[2]), rz=k * 6) for n, k in (('R', -1), ('L', 1))},
        ouvre=tuple(o * clin(t, (1.6 + i * .31, 3.5 + i * .23)) for o in B['ouvre']), regard=regard, sourcils={'R': (.003, -5), 'L': (.003, -5)})
def _danse(nom, t, ou=(0, 0, 0), lacet=0, regard=(0, 3), miroir=0):
    """La main près de la joue, l'autre poing sur la hanche, le bassin de côté : personne ne cache le voisin."""
    B = BOYZ[nom]; p = _repos(nom, t, ou, lacet, regard); k = 1 if miroir else -1; hi, lo = ('main.L', 'main.R') if miroir else ('main.R', 'main.L'); (sx, _, zs), (ex, _, ez), (px, _, pz) = B['S'], B['C'], B['P']; import math; l = math.dist(B['S'], B['C']) + math.dist(B['C'], B['P']); h = max(r[0] for _, r in B['vol'])
    p[hi] = dict(p=(k * (sx + .105), -.175, zs + .215), vers=(k * .10, -.12, 1), dos=(k * .75, .65, 0), coude=(k * 1, .1, -.75), sur='buste'); p[lo] = dict(p=(-k * (h * .80 + .060), -.13, zs - l * .72), vers=(k * .75, -.45, -.35), dos=(-k * .45, -.80, .3), coude=(-k * 1, .55, .1), sur='buste')
    p.update(bassin=(0, -5 * k, 0), bassin_d=(-k * .030, 0, -.022), buste=(-3, 8 * k, 4 * k), tete=(-3, -7 * k, 8 * k)); a = 'RL'[k > 0]; p['pied.' + a] = dict(p=(k * (B['pied'] + .045), -.045, B['J'][2][2]), rz=k * 16); p['pied.' + 'RL'[k < 0]] = dict(p=(-k * (B['pied'] + .005), .01, B['J'][2][2]), rz=-k * 8); return p
for _p, _n in dict(kevin_scene='kevin', **{'ranga_' + n: n for n in BOYZ if n != 'kevin'}).items(): globals()[_p] = (lambda n: lambda t, *a, **k: _repos(n, t, *a, **k))(_n); globals()[_p + '_danse'] = (lambda n: lambda t, *a, **k: _danse(n, t, *a, **k))(_n)
