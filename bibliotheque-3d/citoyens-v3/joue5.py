"""Le jeu des neutres : ils sont là, ils respirent, ils regardent ailleurs. Chaque fonction donne la pose à l'instant t (secondes)."""
from joue import S, C, lis, mix, bosse, clin
from joue2 import cuisinier, pepe, punk
from joue3 import enfant, chevelue, notable
from joue4 import salopette, sportif, chapka
def calme(t, ou, lacet, regard, cote=1, pas=2.6, bras=None, tete=(0, 0, 0), ouvre=(.96, .84), w=1.):
    b = S(t / pas); r = .5 + .5 * S(t / pas * 1.5); f = {}
    for n, k in (('R', -1), ('L', 1)): f['main.' + n] = dict(p=(k * .285 * w, -.055 + .006 * b, .475 + .004 * r), vers=(k * .10, -.18, -1), dos=(k, -.25, .1), coude=(k * .6, 1, .1), sur='buste'); f['pied.' + n] = dict(p=(k * .105 * w, -.02 if k == cote else .015, .105), rz=k * 9)
    f.update(bras or {})
    return dict(ou=ou, lacet=lacet, bassin=(0, 2.5 * cote + .6 * b, 0), bassin_d=(.014 * cote + .004 * b, 0, -.004), buste=(-1 + .8 * r, -2.5 * cote - .5 * b, 0), tete=(tete[0] + 1.2 * b, tete[1] + 1.0 * b, tete[2]), ouvre=tuple(o * clin(t, (1.7, 4.6)) for o in ouvre), regard=regard, sourcils=(.003, -2), **f)
def voisin(t, ou=(0, 0, 0), lacet=0, regard=(8, 0)): return calme(t, ou, lacet, regard, 1, tete=(0, -2, 6))
def voisine(t, ou=(0, 0, 0), lacet=0, regard=(-8, 0)):
    k = .004 * S(t / 1.4); return calme(t, ou, lacet, regard, -1, 2.3, {'main.R': dict(p=(-.120, -.255 + k, .530), vers=(.50, -.30, -.75), dos=(-.6, -1, .1), coude=(-1, .3, -.2), sur='buste'), 'main.L': dict(p=(.120, -.255 + k, .530), vers=(-.50, -.30, -.75), dos=(.6, -1, .1), coude=(1, .3, -.2), sur='buste')}, (1, 3, -6), (.90, 1.0), .94)
def passant(t, ou=(0, 0, 0), lacet=0, regard=(4, 2)): return calme(t, ou, lacet, regard, -1, 2.9, None, (-1, 2, -3), (.86, .97), 1.08)

def retraite(t, ou=(0, 0, 0), lacet=0, regard=(-6, -2)):
    """Les mains dans le dos, comme devant un chantier."""
    return calme(t, ou, lacet, regard, 1, 3.1, {'main.' + n: dict(p=(k * .125, .215, .515 - .012 * k), vers=(-k * .62, .04 + .10 * k, -.72), dos=(k * .5, -1, -.2), coude=(k * 1, .35, .1), sur='buste') for n, k in (('R', -1), ('L', 1))}, (2, -2, -5), (.80, .94), 1.04)
def mamie(t, ou=(0, 0, 0), lacet=0, regard=(6, 3)):
    k = .004 * S(t / 1.6); return calme(t, ou, lacet, regard, 1, 2.7, {'main.R': dict(p=(-.125, -.275 + k, .555), vers=(.60, -.30, -.60), dos=(-.6, -1, .1), coude=(-1, .3, -.2), sur='buste'), 'main.L': dict(p=(.125, -.275 + k, .555), vers=(-.60, -.30, -.60), dos=(.6, -1, .1), coude=(1, .3, -.2), sur='buste')}, (0, 4, 5), (.95, .84), 1.02)
def lyceen(t, ou=(0, 0, 0), lacet=0, regard=(-12, 3)):
    """Un peu avachi, il attend que ça passe."""
    p = calme(t, ou, lacet, regard, -1, 2.4, None, (-3, 5, -7), (.76, .92), .92); return dict(p, bassin=(-4, -3.5, 0), buste=(6, 3, 2))
def etudiante(t, ou=(0, 0, 0), lacet=0, regard=(9, -1)):
    b = .004 * S(t / 1.5); return calme(t, ou, lacet, regard, 1, 2.2, {'main.R': dict(p=(-.215, -.075, .515 + b), vers=(.70, -.45, -.50), dos=(-.6, -.8, .2), coude=(-1, .5, .1), sur='buste')}, (0, -4, 7), (1.0, .90), .92)
def employe(t, ou=(0, 0, 0), lacet=0, regard=(5, 1)): return calme(t, ou, lacet, regard, 1, 2.8, None, (0, 1, 3), (.90, .98), 1.0)
def cliente(t, ou=(0, 0, 0), lacet=0, regard=(-9, 0)): return calme(t, ou, lacet, regard, -1, 2.5, None, (0, 3, -8), (.97, .86), 1.13)

def barbu(t, ou=(0, 0, 0), lacet=0, regard=(7, -1)): return calme(t, ou, lacet, regard, -1, 3.0, None, (1, 2, 5), (.86, .96), 1.08)
def institutrice(t, ou=(0, 0, 0), lacet=0, regard=(-5, -3)):
    k = .004 * S(t / 1.5); return calme(t, ou, lacet, regard, 1, 2.5, {'main.R': dict(p=(-.115, -.255 + k, .540), vers=(.55, -.30, -.68), dos=(-.6, -1, .1), coude=(-1, .3, -.2), sur='buste'), 'main.L': dict(p=(.115, -.255 + k, .540), vers=(-.55, -.30, -.68), dos=(.6, -1, .1), coude=(1, .3, -.2), sur='buste')}, (3, -3, 5), (.97, .88), .93)
def papa(t, ou=(0, 0, 0), lacet=0, regard=(-7, -4)):
    """Une main sur la hanche, il surveille les petits."""
    b = .004 * S(t / 1.7); return calme(t, ou, lacet, regard, 1, 2.8, {'main.L': dict(p=(.262, -.085, .530 + b), vers=(-.70, -.45, -.50), dos=(.6, -.8, .2), coude=(1, .5, .1), sur='buste')}, (2, 2, -4), (.88, .98), 1.12)
def gardienne(t, ou=(0, 0, 0), lacet=0, regard=(9, 0)):
    b = .004 * S(t / 1.6); return calme(t, ou, lacet, regard, -1, 2.6, {'main.' + n: dict(p=(k * .262, -.090, .530 + b), vers=(-k * .70, -.45, -.50), dos=(k * .6, -.8, .2), coude=(k, .5, .1), sur='buste') for n, k in (('R', -1), ('L', 1))}, (0, -2, 7), (.82, .95), 1.12)
def ecoliere(t, ou=(0, 0, 0), lacet=0, regard=(5, 7)): return dict(calme(t, ou, lacet, regard, 1, 1.7, None, (-5, 4, 5), (1.0, .92), 1.02), tete_k=1.22)
def ecolier(t, ou=(0, 0, 0), lacet=0, regard=(-6, 6)): return dict(calme(t, ou, lacet, regard, -1, 1.6, None, (-5, -4, -5), (.90, 1.0), 1.0), tete_k=1.22)
