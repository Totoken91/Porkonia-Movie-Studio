"""Le jeu du deuxième lot. Chaque fonction donne la pose à l'instant t (secondes)."""
from joue import au_repos, S, C, lis, mix, bosse, clin
def cuisinier_objets(t, ou=(0, 0, 0), lacet=0, regard=(-4, -11)):
    """Le menton levé, il bat la mesure avec sa louche ; la toque suit avec un temps de retard."""
    b = S(t / 1.8); k = .5 + .5 * S(t / .9)
    return dict(ou=ou, lacet=lacet, bassin=(-6, 3 * b, 0), bassin_d=(.012 * b, -.01, .004 * abs(b)), buste=(-5, 2 * b, 6), tete=(-7 + 2 * b, -6 + 3 * S(t / 1.8 - .1), 8),
        **{'main.R': dict(p=(-.315, -.09, .30), vers=(.85, -.45, -.25), dos=(-.45, -.8, .3), coude=(-1, .3, .1), sur='buste'), 'main.L': dict(p=mix((.44, -.18, .62), (.47, -.23, .57), k), vers=mix((.15, -1, .10), (.25, -1, -.35), k), dos=(1, .2, .05), coude=(.8, .2, -.8), sur='buste')},
        ouvre=(.74 * clin(t, (1.2, 4)), .98 * clin(t, (1.2, 4))), colere=-3, regard=regard, sourcils={'R': (.001, -6), 'L': (.009, -14)}, autres={'mou': ((2 * b, 3 * b, 0), (0, 0, 0)), 'toque2': ((-4, 9 - 5 * S(t / 1.8 - .2), 0), (0, 0, 0))})
def pepe_objets(t, ou=(0, 0, 0), lacet=0, regard=(14, 6)):
    """Deux mains sur la canne, il tremblote et lorgne par-dessus ses loupes."""
    b = S(t / 2.6); r = S(t * 5.5); p = (0, -.435, .585)
    return dict(ou=ou, lacet=lacet, bassin=(6 + b, 0, 0), bassin_d=(0, .02, -.03), buste=(5 + 1.2 * b, 2 * S(t / 3.1), 0), tete=(-8 + 1.5 * b + .5 * r, 5 + 3 * S(t / 3.1), 12), tete_d=(0, -.045, .035),
        **{'main.R': dict(p=(p[0] - .055, p[1] + .075, p[2] + .035), vers=(.45, -.55, .10), dos=(-.1, -.1, 1), coude=(-1, .5, -.2)), 'main.L': dict(p=(p[0] + .055, p[1] + .125, p[2] + .070), vers=(-.45, -.6, .05), dos=(.1, -.1, 1), coude=(1, .5, -.2))},
        ouvre=(.80 * clin(t, (1.6, 1.85, 4.4)), 1.04 * clin(t, (1.6, 1.85, 4.4))), regard=regard, sourcils={'R': (.0, 5), 'L': (.008, -5)}, autres={'barbe': ((3 * S(t * 2.4), 3 * b, 0), (0, 0, .002 * r))})
def punk(t, ou=(0, 0, 0), lacet=0, regard=(-8, 0)):
    """Avachi sur une hanche, il hoche la tête et lève ses deux doigts : ça fait des cornes sans effort."""
    b = S(t / .75); c = abs(C(t / 1.5))
    return dict(ou=ou, lacet=lacet, bassin=(-6, -5, 0), bassin_d=(-.035, -.03, -.022 - .006 * c), buste=(10 + 1.5 * b, 9, -6), tete=(1 + 6 * c, -9, 10), tete_d=(0, -.03, -.01),
        **{'main.R': dict(p=(-.42, -.14, .53), vers=(.35, -.25, -1), dos=(-.9, -.3, .1), coude=(-1, .4, .0)), 'main.L': dict(p=(.46, -.30, 1.16 + .02 * c), vers=(.12, -.10, 1), dos=(.15, 1, .1), coude=(.8, .2, -1)), 'pied.L': dict(p=(.185, -.06, .13), rz=22), 'pied.R': dict(p=(-.120, .02, .13), rz=-14)},
        ouvre=(.68 * clin(t, (2.1,)), .90 * clin(t, (2.1,))), colere=9, regard=regard, sourcils={'R': (-.004, 8), 'L': (.018, -14)})
def cuisinier(t, **k): return au_repos(cuisinier_objets(t, **k), t, 'L', x=.42, y=-.10, z=.27)
def pepe(t, **k): return au_repos(pepe_objets(t, **k), t, 'R', 'L', x=.30, y=-.10, z=.42)
