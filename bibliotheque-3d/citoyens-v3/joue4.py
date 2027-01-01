"""Le jeu du quatrième lot. Chaque fonction donne la pose à l'instant t (secondes)."""
from joue import S, C, lis, mix, bosse, clin
def salopette(t, ou=(0, 0, 0), lacet=0, regard=(26, 4)):
    """Il ne bouge presque pas : il ne faudrait pas réveiller le poussin."""
    b = S(t / 2.2)
    return dict(ou=ou, lacet=lacet, bassin=(0, 1.2 * b, 0), bassin_d=(.006 * b, 0, -.004 * abs(b)), buste=(2, 1.0 * b, -3), tete=(4 + 1.5 * b, 5, 13),
        **{'main.R': dict(p=(-.565, -.10, .40 + .006 * b), vers=(.10, -.18, -1), dos=(-1, -.35, .0), coude=(-1, .5, .1), sur='buste'), 'main.L': dict(p=(.545, -.31, .86 + .006 * b), vers=(-.30, .30, 1), dos=(.7, -1, .2), coude=(1, .3, -.7), sur='buste'), 'pied.L': dict(p=(.20, -.01, .10), rz=10), 'pied.R': dict(p=(-.19, .01, .10), rz=-6)},
        ouvre=(.90 * clin(t, (1.9,)), 1.0 * clin(t, (1.9,))), regard=regard, sourcils={'R': (.010, 12), 'L': (.016, 10)})
def sportif(t, ou=(0, 0, 0), lacet=0, regard=(3, 3)):
    """Il court sur place depuis ce matin."""
    p = t * 1.7; f = {}; h = .030 * abs(S(p))
    for n, k, d in (('R', -1, 0), ('L', 1, .5)): m = max(S(p + d), 0); f['pied.' + n] = dict(p=(k * (.095 + .035 * m), -.10 * m + .02, .115 + .42 * m), rx=26 * m, rz=k * 10, genou=(k * .16, -1, .1))
    a = C(p); g = S(p)
    return dict(ou=ou, lacet=lacet, bassin=(2, 3 * g, -6 * g), bassin_d=(.014 * -g, 0, h - .03), buste=(6, -4 * g, 10 * g), tete=(-6 + 3 * S(2 * p), 3 * g, -4 * g), **f,
        **{'main.R': dict(p=(-.225, -.16 - .13 * -g, 1.10 + .09 * -g), vers=(.18, -.65, .7), dos=(-1, -.1, .2), coude=(-.7, 1, -.5), sur='buste'), 'main.L': dict(p=(.225, -.16 - .13 * g, 1.10 + .09 * g), vers=(-.18, -.65, .7), dos=(1, -.1, .2), coude=(.7, 1, -.5), sur='buste')},
        ouvre=(1.04 * clin(t, (1.3, 2.9)), .86 * clin(t, (1.3, 2.9))), regard=regard, sourcils={'R': (.014, -14), 'L': (.006, -8)})
def chapka(t, ou=(0, 0, 0), lacet=0, regard=(-8, 1)):
    """Il se dandine d'un pied sur l'autre et tape dans ses moufles."""
    b = S(t / 1.3); k = .5 + .5 * C(t / .65)
    return dict(ou=ou, lacet=lacet, bassin=(0, 4 * b, 3 * b), bassin_d=(.016 * b, 0, .004), buste=(0, 2 * b, 0), tete=(2, -4 - 3 * S(t / 1.3 - .1), -7),
        **{'main.R': dict(p=(-.155 - .10 * k, -.375 + .03 * k, .43), vers=(.62, -.75, .25), dos=(-.5, -.3, .8), coude=(-1, .1, -.5), sur='buste'), 'main.L': dict(p=(.165 + .10 * k, -.365 + .03 * k, .45), vers=(-.62, -.75, .25), dos=(.5, -.3, .8), coude=(1, .1, -.5), sur='buste'), 'pied.L': dict(p=(.11, -.03, .085 + .03 * max(-b, 0)), rz=10), 'pied.R': dict(p=(-.11, -.02, .085 + .03 * max(b, 0)), rz=-8)},
        ouvre=(1.0 * clin(t, (1.0, 3.2)), .84 * clin(t, (1.0, 3.2))), regard=regard, sourcils={'R': (.006, -6), 'L': (.0, 2)})
