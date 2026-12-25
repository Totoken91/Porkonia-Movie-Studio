"""Le jeu des figures historiques. Chaque fonction donne la pose à l'instant t (secondes)."""
import bouge
from joue import S, C, lis, mix, bosse, clin
bouge.Acteur.RESSORTS.update({'afro': (320, 10, 9), 'papier': (150, 7, 24), 'papier2': (110, 6, 30), 'locks1': (170, 9, 18), 'locks2': (130, 8, 26), 'mouchoir': (140, 7, 30)}); bouge.Acteur.AXE = dict(bouge.Acteur.AXE, afro=(0, 0, .3), papier=(0, 0, -.2), papier2=(0, 0, -.2), mouchoir=(0, 0, -.1))
def kenny_objets(t, ou=(0, 0, 0), lacet=0, regard=(2, 0)):
    """Rien ne l'étonne : il écoute la panne, la chope à la main, et a déjà compris."""
    b = S(t / 2.4); k = .5 + .5 * S(t / 1.2)
    return dict(ou=ou, lacet=lacet, bassin=(-2, 3 + b, 0), bassin_d=(.014 + .006 * b, 0, -.004), buste=(-1 + b, -4 - b, 3), tete=(3 + 1.5 * b, 6 + 2 * S(t / 2.4 - .1), 4),
        **{'main.R': dict(p=mix((-.250, -.235, .660), (-.245, -.245, .685), k), vers=(.74, -.66, .06), dos=(-.66, -.74, .0), coude=(-1, .35, -.6), sur='buste'), 'main.L': dict(p=(.268, -.045, .455 + .004 * b), vers=(-.10, -.22, -1), dos=(1, -.35, .0), coude=(.8, .8, 0), sur='buste'), 'pied.L': dict(p=(.135, -.035, .11), rz=8), 'pied.R': dict(p=(-.105, .02, .11), rz=-4)},
        ouvre=(.76 * clin(t, (1.7, 4.1)), .95 * clin(t, (1.7, 4.1))), regard=regard, sourcils={'R': (.0, 3), 'L': (.006, -7)})
def fatbass_objets(t, ou=(0, 0, 0), lacet=0, regard=(-4, 0)):
    """Il hoche la tête, lentement, sur une basse que lui seul entend ; le vinyle tourne."""
    b = S(t / 1.8); h = abs(C(t / 1.8))
    return dict(ou=ou, lacet=lacet, bassin=(1, 2.5 * b, 0), bassin_d=(.014 * b, 0, -.010 * h), buste=(-2 + 1.5 * h, 2 * S(t / 1.8 - .08), 2), tete=(1 + 5 * h, 4 + 3 * S(t / 1.8 - .14), -3),
        **{'main.R': dict(p=(-.560, -.230, .720), vers=(.0, .22, -1), dos=(-.68, .74, .03), coude=(-1, .7, .0), sur='buste'), 'main.L': dict(p=mix((.545, -.235, .960), (.555, -.245, .985), h), vers=(.10, -.06, 1), dos=(1, .10, -.10), coude=(1, .25, -.8), sur='buste'), 'pied.L': dict(p=(.215, -.03, .11), rz=8), 'pied.R': dict(p=(-.200, .02, .11), rz=-6)},
        ouvre=(.70 * clin(t, (2.0,), .2), .93 * clin(t, (2.0,), .2)), regard=regard, sourcils={'R': (.0, 2), 'L': (.007, -8)}, autres={'vinyle': ((0, 0, 0), (0, 0, 0))})
def martin(t, ou=(0, 0, 0), lacet=0, regard=(-8, 1)):
    """Le zouk mené par les hanches : elles partent d'un côté, le buste revient de l'autre, les poignets finissent la phrase."""
    b = S(t / 2.2); d = S(t / 2.2 - .12)
    return dict(ou=ou, lacet=lacet, bassin=(-5, -9 * b, 8 * C(t / 2.2)), bassin_d=(.075 * b, -.015, -.030 - .008 * abs(b)), buste=(4, 15 * b, -8 * C(t / 2.2)), tete=(-3, -11 * d, -6 * b),
        **{'main.R': dict(p=(-.430, -.150, 1.205 + .045 * d), vers=(-.70, -.45, -.62), dos=(-.45, -.35, .80), coude=(-.5, .5, 1), sur='buste'), 'main.L': dict(p=(.405, -.190, 1.130 - .05 * d), vers=(.35, -.25, 1), dos=(.45, 1, .10), coude=(.7, .4, -1), sur='buste'), 'pied.L': dict(p=(.150, -.05, .13 + .046 * max(-b, 0)), rx=16 * max(-b, 0), rz=14, genou=(.1 - .45 * max(-b, 0), -1, 0)), 'pied.R': dict(p=(-.135, .02, .13 + .046 * max(b, 0)), rx=16 * max(b, 0), rz=-14, genou=(-.1 + .45 * max(b, 0), -1, 0))},
        ouvre=(.86 * clin(t, (2.9,), .2), .62 * clin(t, (2.9,), .2)), regard=regard, sourcils={'R': (.008, -8), 'L': (.0, 2)})
def kevin_objets(t, ou=(0, 0, 0), lacet=0, regard=(-3, 2)):
    """Il montre l'épisode quarante-huit à quelqu'un qui n'a rien demandé, la spatule encore pleine de curry."""
    b = S(t / 2.6); h = .35 * S(t / .31) * bosse(1.2, 1.5, 2.2, 2.6, t % 4)
    return dict(ou=ou, lacet=lacet, bassin=(3, -2 + b, 0), bassin_d=(-.010 + .006 * b, 0, -.006), buste=(5 + b, 3 - b, -3), tete=(-4 + 1.5 * b, 8 + 1.5 * S(t / 2.6 - .1), 3 + 3 * h),
        **{'main.R': dict(p=(-.290, -.235, .655 + .006 * b), vers=(.70, -.70, .06), dos=(-.70, -.70, .10), coude=(-1, .35, -.6), sur='buste'), 'main.L': dict(p=(.335, -.250, .770 + .006 * b), vers=(.10, -.10, 1), dos=(1, .16, -.10), coude=(1, .25, -.8), sur='buste'), 'pied.L': dict(p=(.105, -.01, .11), rz=-22), 'pied.R': dict(p=(-.105, -.01, .11), rz=18)},
        ouvre=(.80 * clin(t, (1.9, 3.7)), 1.08 * clin(t, (1.9, 3.7))), regard=regard, sourcils={'R': (-.002, 12), 'L': (.007, 16)})
# --- les mêmes, les mains libres : c'est le modèle de base
def _bras(x, y, z, b, av=.20, tourne=.35):
    """Les bras pendent, chacun à sa hauteur. x, y, z : la main gauche, dans le repère du buste."""
    return {'main.' + n: dict(p=(k * x, y - .012 * k * b, z + .006 * k * b + (.008 if k < 0 else 0)), vers=(-k * .08, -av, -1), dos=(k, -tourne, 0), coude=(k * .8, .8, 0), sur='buste') for n, k in (('R', -1), ('L', 1))}
def kenny(t, *a, **k): return {**kenny_objets(t, *a, **k), **_bras(.272, -.045, .458, S(t / 2.4))}
def fatbass(t, *a, **k): return {**fatbass_objets(t, *a, **k), **_bras(.520, -.090, .575, S(t / 1.8)), 'autres': {}}
def kevin(t, *a, **k): return {**kevin_objets(t, *a, **k), **_bras(.372, -.105, .510, S(t / 2.6), .30, .55)}
