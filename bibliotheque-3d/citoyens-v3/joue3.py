"""Le jeu du troisième lot. Chaque fonction donne la pose à l'instant t (secondes)."""
from joue import S, C, lis, mix, bosse, clin
def enfant(t, ou=(0, 0, 0), lacet=0, regard=(-6, 4)):
    """Il se dandine sur la pointe des pieds, la sucette bien en vue ; l'hélice tourne toute seule."""
    b = S(t / .9); h = .5 + .5 * S(t / .45)
    return dict(ou=ou, lacet=lacet, bassin=(-4, 4 * b, 0), bassin_d=(.010 * b, 0, .008 * h), buste=(-3, 3 * b, 0), tete=(-3, -7 + 4 * S(t / .9 - .1), -6),
        **{'main.R': dict(p=(-.345, -.17, .235 + .02 * h), vers=(.10, -1, .1), dos=(-1, -.10, -.32), coude=(-1, .4, -.5), sur='buste'), 'main.L': dict(p=(.29, .01, .27), vers=(.75, -.2, -.35), dos=(.4, .1, 1), coude=(.5, 1, -.2), sur='buste'), 'pied.L': dict(p=(.085, -.01, .075), rz=8), 'pied.R': dict(p=(-.085, .0, .075), rz=-8)},
        ouvre=(1.02 * clin(t, (1.4, 3.3)), 1.08 * clin(t, (1.4, 3.3))), regard=regard, sourcils=(.010, -10), autres={'helice': ((0, 0, t * 420 % 360), (0, 0, 0))})
def chevelue(t, ou=(0, 0, 0), lacet=0, regard=(4, 2)):
    """Elle ondule lentement, deux doigts levés : la paix."""
    b = S(t / 2.8)
    return dict(ou=ou, lacet=lacet, bassin=(0, 3 * b, 0), bassin_d=(.02 * b, 0, 0), buste=(-2, 3 * S(t / 2.8 - .08), 0), tete=(-3, 5 * S(t / 2.8 - .16) + 5, 0),
        **{'main.R': dict(p=(-.20, -.36, .74), vers=(.55, -.65, .25), dos=(-.5, -.3, 1), coude=(-1, .1, -.7), sur='buste'), 'main.L': dict(p=(.33, -.36, 1.02 + .01 * b), vers=(.12, -.12, 1), dos=(.1, 1, .1), coude=(.8, .3, -1), sur='buste')},
        ouvre=(.55 * clin(t, (2.0,), .3), .62 * clin(t, (2.0,), .3)), regard=regard, sourcils=(.004, -8))
def notable(t, ou=(0, 0, 0), lacet=0, regard=(6, -12)):
    """Une main sur la bedaine, l'autre en l'air : il a quelque chose à déclarer."""
    b = S(t / 1.7); k = .5 + .5 * S(t / .85)
    return dict(ou=ou, lacet=lacet, bassin=(-7, 1.5 * b, 0), bassin_d=(.008 * b, -.01, .004 * b), buste=(-4 + b, 1.5 * b, 0), tete=(-3 + 3 * S(t / 1.7 - .1), 4, 6),
        **{'main.R': dict(p=mix((-.44, -.22, 1.10), (-.43, -.28, 1.04), k), vers=mix((-.10, -.15, 1), (.05, -.6, 1), k), dos=(-.35, .9, .2), coude=(-1, .2, -.8), sur='buste'), 'main.L': dict(p=(.245, -.355, .70), vers=(-.92, -.12, -.10), dos=(.10, -1, .15), coude=(1, .3, -.25), sur='buste')},
        ouvre=(.50 * clin(t, (1.5, 3.8)), .72 * clin(t, (1.5, 3.8))), colere=-5, regard=regard, sourcils={'R': (.0, -4), 'L': (.010, -14)}, autres={'basque.R': ((3 * b, 0, 0), (0, 0, 0)), 'basque.L': ((3 * b, 0, 0), (0, 0, 0))})
