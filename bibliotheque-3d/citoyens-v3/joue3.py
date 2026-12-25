"""Le jeu du troisième lot. Chaque fonction donne la pose à l'instant t (secondes)."""
from joue import S, C, lis, mix, bosse, clin
def enfant(t, ou=(0, 0, 0), lacet=0, regard=(-6, 4)):
    """Il se dandine sur la pointe des pieds, la sucette bien en vue ; l'hélice tourne toute seule."""
    b = S(t / .9); h = .5 + .5 * S(t / .45)
    return dict(ou=ou, lacet=lacet, bassin=(-4, 4 * b, 0), bassin_d=(.010 * b, 0, .008 * h), buste=(-3, 3 * b, 0), tete=(-3, -7 + 4 * S(t / .9 - .1), -6),
        **{'main.R': dict(p=(-.345, -.17, .235 + .02 * h), vers=(.10, -1, .1), dos=(-1, -.10, -.32), coude=(-1, .4, -.5), sur='buste'), 'main.L': dict(p=(.29, .01, .27), vers=(.75, -.2, -.35), dos=(.4, .1, 1), coude=(.5, 1, -.2), sur='buste'), 'pied.L': dict(p=(.085, -.01, .075), rz=8), 'pied.R': dict(p=(-.085, .0, .075), rz=-8)},
        ouvre=(1.02 * clin(t, (1.4, 3.3)), 1.08 * clin(t, (1.4, 3.3))), regard=regard, sourcils=(.010, -10), autres={'helice': ((0, 0, t * 420 % 360), (0, 0, 0))})
def chevelue(t, ou=(0, 0, 0), lacet=0, regard=(-10, 2)):
    """Déhanchée, une main sur la hanche, elle rejette ses cheveux ; la vague arrive après."""
    b = S(t / 1.6)
    return dict(ou=ou, lacet=lacet, bassin=(0, -7 + 2 * b, 6), bassin_d=(-.030 + .008 * b, 0, -.012), buste=(-3, 9 - 2 * b, -4), tete=(-4 + 2 * b, -9 + 3 * S(t / 1.6 - .1), -8),
        **{'main.R': dict(p=(-.165, -.075, .60), vers=(.75, -.45, -.45), dos=(-.5, -.8, .2), coude=(-1, .35, .15), sur='buste'), 'main.L': dict(p=(.30, -.11, .985 + .012 * b), vers=(.10, .30, 1), dos=(.6, -1, .1), coude=(1, .1, -.7), sur='buste'), 'pied.L': dict(p=(.165, -.045, .13), rz=16), 'pied.R': dict(p=(-.110, .01, .13), rz=-6)},
        ouvre=(1.02 * clin(t, (2.2,), .16), .88 * clin(t, (2.2,), .16)), regard=regard, sourcils={'R': (.007, -8), 'L': (.002, -4)})
def notable(t, ou=(0, 0, 0), lacet=0, regard=(4, -5)):
    """Cambré, le ventre en avant, la main levée : il a quelque chose à déclarer."""
    b = S(t / 1.7); k = .5 + .5 * S(t / .85)
    return dict(ou=ou, lacet=lacet, bassin=(4, 2 * b, 3), bassin_d=(.010 * b, -.01, -.008), buste=(-10 + b, 1.5 * b, 2), tete=(4 + 3 * S(t / 1.7 - .1), 5, 5),
        **{'main.R': dict(p=mix((-.40, -.22, 1.13), (-.39, -.28, 1.07), k), vers=mix((-.10, -.15, 1), (.05, -.6, 1), k), dos=(-.35, .9, .2), coude=(-1, .2, -.8), sur='buste'), 'main.L': dict(p=(.225, -.305, .74), vers=(-.80, -.45, -.10), dos=(.45, -1, .15), coude=(1, .3, -.25), sur='buste'), 'pied.L': dict(p=(.165, -.045, .11), rz=6), 'pied.R': dict(p=(-.135, .035, .11), rz=-4)},
        ouvre=(.74 * clin(t, (1.5, 3.8)), 1.02 * clin(t, (1.5, 3.8))), colere=-3, regard=regard, sourcils={'R': (.0, 3), 'L': (.012, -12)})
