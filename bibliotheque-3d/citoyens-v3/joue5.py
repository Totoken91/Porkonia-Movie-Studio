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
