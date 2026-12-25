"""Le jeu des Ranga Boyz : au repos, chacun attend son tour ; _danse est la pose finale, tous ensemble."""
from joue import S, C, lis, mix, bosse, clin
from joue_historiques import kevin_objets as _kevin
from ranga_mesures import BOYZ
def _repos(nom, t, ou=(0, 0, 0), lacet=0, regard=(0, 1)):
    B = BOYZ[nom]; i = list(BOYZ).index(nom); b = S(t / 2.2 + i * .17); x, y, z = B['P']; bras = {'main.' + n: dict(p=(k * (x - .010), y - .010 * k * b, z - .012 + .005 * k * b), vers=(-k * .06, -.22, -1), dos=(k, -.40, 0), coude=(k * .8, .8, 0), sur='buste') for n, k in (('R', -1), ('L', 1))}; ch = B['J'][2]; s = 1 if i % 2 else -1
    return dict(ou=ou, lacet=lacet, bassin=(0, 2 * s + b, 0), bassin_d=(.010 * s + .005 * b, 0, -.006), buste=(-1 + b, -2.5 * s - b, 2 * s), tete=(2 + b, 4 * s + 1.5 * S(t / 2.2 + i * .17 - .1), 5 * s), **bras, **{'pied.' + n: dict(p=(k * (B['pied'] - .012), -.02 * (k == s), ch[2]), rz=k * 6) for n, k in (('R', -1), ('L', 1))},
        ouvre=tuple(o * clin(t, (1.6 + i * .31, 3.5 + i * .23)) for o in B['ouvre']), regard=regard, sourcils={'R': (.0, 3), 'L': (.007, -6)})
def _danse(nom, t, ou=(0, 0, 0), lacet=0, regard=(0, 3), miroir=0):
    """Le bras levé vers les projecteurs, l'autre poing sur la hanche, le bassin de côté."""
    B = BOYZ[nom]; p = _repos(nom, t, ou, lacet, regard); k = 1 if miroir else -1; hi, lo = ('main.L', 'main.R') if miroir else ('main.R', 'main.L'); (sx, _, zs), (ex, _, ez), (px, _, pz) = B['S'], B['C'], B['P']; import math; l = math.dist(B['S'], B['C']) + math.dist(B['C'], B['P']); h = max(r[0] for _, r in B['vol'])
    p[hi] = dict(p=(k * (sx + l * .60), -.12, zs + l * .70), vers=(k * .62, -.10, .80), dos=(k * .6, .55, -.4), coude=(k * 1, .3, -.5), sur='buste'); p[lo] = dict(p=(-k * (h * .80 + .060), -.13, zs - l * .72), vers=(k * .75, -.45, -.35), dos=(-k * .45, -.80, .3), coude=(-k * 1, .55, .1), sur='buste')
    p.update(bassin=(0, -5 * k, 0), bassin_d=(-k * .030, 0, -.022), buste=(-3, 8 * k, 4 * k), tete=(-3, -7 * k, 8 * k)); a = 'RL'[k > 0]; p['pied.' + a] = dict(p=(k * (B['pied'] + .045), -.045, B['J'][2][2]), rz=k * 16); p['pied.' + 'RL'[k < 0]] = dict(p=(-k * (B['pied'] + .005), .01, B['J'][2][2]), rz=-k * 8); return p
for _n in BOYZ: globals()['ranga_' + _n] = (lambda n: lambda t, *a, **k: _repos(n, t, *a, **k))(_n); globals()[f'ranga_{_n}_danse'] = (lambda n: lambda t, *a, **k: _danse(n, t, *a, **k))(_n)
def kevin_scene(t, *a, **k):
    from joue_historiques import kevin; return kevin(t, *a, **k)
def kevin_scene_danse(t, ou=(0, 0, 0), lacet=0, regard=(0, 3), miroir=0):
    p = _kevin(t, ou, lacet, regard); p.update({'main.R': dict(p=(-.510, -.12, 1.180), vers=(-.62, -.10, .80), dos=(-.6, .55, -.4), coude=(-1, .3, -.5), sur='buste'), 'main.L': dict(p=(.285, -.14, .610), vers=(-.75, -.45, -.35), dos=(.45, -.80, .3), coude=(1, .55, .1), sur='buste')}, bassin=(0, 5, 0), bassin_d=(.030, 0, -.022), buste=(-2, -8, -4), tete=(-3, 7, -6)); p['pied.R'] = dict(p=(-.150, -.045, .11), rz=-10); p['pied.L'] = dict(p=(.110, .01, .11), rz=4); return p
