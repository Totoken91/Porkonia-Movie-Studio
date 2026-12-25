"""Le jeu des trois : chacun a sa façon de bouger. Chaque fonction donne la pose à l'instant t (secondes)."""
import numpy as np, math
S = lambda x: math.sin(2 * math.pi * x); C = lambda x: math.cos(2 * math.pi * x)
def lis(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))
def bosse(a, b, c, d, t): return lis(a, b, t) * (1 - lis(c, d, t))
def clin(t, quand, d=.16): return min([1] + [abs(t - q) / d for q in quand if abs(t - q) < d])
def au_repos(p, t, *cotes, x=.40, y=-.05, z=.50, **q):
    """La même pose sans l'objet : les bras des côtés donnés pendent, et balancent à peine. **q remplace le reste."""
    for n in cotes: k = -1 if n == 'R' else 1; b = S(t / 1.8 + .2 * k); p['main.' + n] = dict(p=(k * (x + .004 * b), y + .014 * b, z), vers=(k * .16, -.22, -1), dos=(k, .15, .15), coude=(k * .6, 1, -.1), sur='buste')
    return dict(p, **q)
def garde_objets(t, ou=(0, 0, 0), lacet=0, regard=(0, 0), soupcon=0., tape=1., suit=0.):
    """Il se balance sur ses talons et tapote son saucisson sur l'épaule. soupcon : il plisse les yeux ; suit : la tête tourne."""
    b = S(t / 1.6); ph = (t / .8) % 1; k = tape * (1 - lis(.0, .32, ph) + lis(.42, .92, ph)); by = -.012 * b
    return dict(ou=ou, lacet=lacet, bassin=(-3 + 1.5 * b, 1.2 * S(t / 3.2), 0), bassin_d=(.012 * S(t / 3.2), by, -.004 * abs(b)), buste=(-3 + 2 * S(t / 1.6 + .1), 0, 4 * suit / 30), tete=(5 - 2 * b + 3 * soupcon, 3 * S(t / 3.2 + .1), suit), tete_d=(0, -.02 * soupcon, -.012 * abs(S(t / 1.6 + .12))),
        **{'main.R': dict(p=(-.40, -.155, .56), vers=(.92, -.30, -.25), dos=(-.35, -.9, .3), coude=(-1, .35, .1), sur='buste'), 'main.L': dict(p=mix((.43, -.27, .74), (.47, -.33, .72), k), vers=mix((-.30, -.10, 1), (-.10, -.55, 1), k), dos=mix((-.15, -1, -.1), (-.15, -1, -.45), k), coude=(.8, .3, -.8), sur='buste')},
        ouvre=(clin(t, (.5, 3.1, 6.6)) * (.72 - .08 * soupcon), clin(t, (.5, 3.1, 6.6)) * (.74 - .17 * soupcon)), colere=9 + 5 * soupcon, regard=regard, sourcils={'R': (-.004 * soupcon, 4), 'L': (.022 * soupcon, -10 * soupcon + 4)}, autres={'mou': ((3 * S(t / 1.6), 5 * S(t * 2.2) * soupcon, 0), (0, 0, .006 * soupcon * S(t * 2.2)))})
def serveur_objets(t, ou=(0, 0, 0), lacet=-90, cadence=1.55, regard=(38, 2), peur=1.):
    """Il court : quatre poses par foulée, le buste en avant, le plateau qui n'en fait qu'à sa tête."""
    p = t * cadence; haut = .060 * C(2 * p) + .02; f = {}
    for n, k, d in (('R', -1, 0), ('L', 1, .5)):
        x = (p + d) % 1      # 0 : pied devant ; .5 : pied derrière ; puis il revient genou haut
        y = -.45 * C(x); z = (.12 + .24 * C(x) ** 2) if x < .5 else (.40 + .06 * -S(x) if x < .75 else .36 + .10 * -S(x)); f['pied.' + n] = dict(p=(k * .065, y, z), rx=(-28 * C(x) + 8 if x < .5 else 60 - 75 * lis(.6, 1, x)), genou=(0, -1, .25))
    g = S(p); bal = S(2 * p + .15); pl = (-.17 + .015 * S(p), -.22, 1.85 + haut * .6 + .012 * bal); inc = (6 * bal, 9 * S(p + .2), 0); q = p % 1
    ch = {f'chope{i}': ((8 * S(2 * p + i * .3), 6 * S(p + i * .2), 0), (.022 * S(p + .1 + i * .13), .020 * S(2 * p + i * .21), .010 * max(S(2 * p + i * .1), 0))) for i in range(3)}
    return dict(ou=ou, lacet=lacet, bassin=(17, 0, 10 * C(p)), bassin_d=(0, 0, haut), buste=(15 + 4 * C(2 * p), 0, -16 * C(p)), tete=(-24 + 5 * C(2 * p + .1), 0, 16), tete_d=(0, -.04, .015 * C(2 * p + .12)), **f,
        **{'main.R': dict(p=(pl[0] + .02, pl[1] + .02, pl[2] - .222), vers=(0, 0, 1), dos=(-.3, .9, 0), coude=(-1, .4, -.3)), 'main.L': dict(p=(.34, .05 - .42 * C(p), 1.05 + .16 * abs(C(p))), vers=(.35, -.5 * C(p) + .25, .5), dos=(.6, .5, .5), coude=(.6, 1, -.3))},
        plateau=(pl, inc), ouvre=clin(t, (1.3, 3.6), .12) * 1.3, regard=(regard[0], regard[1]), machoire=8 + 7 * S(2 * p) + 4 * peur, sourcils=(.004 + .006 * S(2 * p), -12), autres=dict(ch, tablier=((-24 - 20 * abs(C(p)), 0, 8 * C(p)), (0, 0, 0)), canotier=((-22 - 8 * S(2 * p), 6, 0), (.06, .36 + .03 * S(p), .02 + .05 * C(2 * p + .25))), gouttes=((0, 0, 0), (.02 * q, .16 * (2 * p % 1), .05 * S(p % .5)))))
def chanteuse_objets(t, ou=(0, 0, 0), lacet=0, note=0., ferme=1.):
    """Elle se dandine, puis tient la note (note de 0 à 1) : bras au ciel, choucroute qui tremble."""
    p = t / 1.2; v = S(t * 6.2) * note; b = S(p); syl = .5 + .5 * S(t * 2.6) * (1 - note); m = 6 + 13 * note - 24 * (1 - note) * (1 - syl) * .8 + 3 * v
    bras = mix((.46, -.16, .60 + .05 * b), (.47, -.08, .90 + .015 * v), note)
    return dict(ou=ou, lacet=lacet, bassin=(-2 * note, 6 * b * (1 - .6 * note), 9 * S(p / 2) * (1 - note)), bassin_d=(.030 * b, 0, .014 * abs(C(p)) + .012 * note), buste=(-4 * note + 1.2 * v, 7 * S(p - .08) * (1 - .5 * note) + 5 * note, 0), tete=(-5 - 6 * note + 1.5 * v, 9 * S(p - .16) * (1 - .5 * note) + 7 * note, -6 * b * (1 - note)),
        **{'main.R': dict(p=(-.12 + .010 * b, -.425 + .015 * note, .615 + .035 * note), vers=(.93, -.25, -.18), dos=(-.19, -.91, .295), coude=(-1, -.1, -.45), sur='buste'), 'main.L': dict(p=bras, vers=mix((.7, -.5, .5), (.35, -.1, 1), note), dos=mix((0, .4, 1), (.2, 1, .1), note), coude=(.6, .4, -.7), sur='buste'), 'pied.R': dict(p=(-.13, -.02, .06 + .018 * max(b, 0)), rx=0), 'pied.L': dict(p=mix((.13, -.02, .06 + .018 * max(-b, 0)), (.21, .08, .13), note), rx=30 * note, rz=20 * note)},
        ouvre=1 - ferme * .98 if note < .02 else max(0, 1 - ferme - note), regard=(0, 4), machoire=m, sourcils=(.012 * note + .006 * syl, -10 * note - 3))
def garde(t, **k): return au_repos(garde_objets(t, tape=0, **k), t, 'L', x=.475, y=-.12, z=.56)
def chanteuse(t, **k): p = chanteuse_objets(t, **k); g = p['main.L']; m = lambda v: (-v[0], v[1], v[2]); return dict(p, **{'main.R': dict(g, p=m(g['p']), vers=m(g['vers']), dos=m(g['dos']), coude=m(g['coude']))})
def serveur(t, ou=(0, 0, 0), lacet=0, regard=(8, 2)):
    """Sans plateau, il attend la commande, planté là, déjà inquiet."""
    b = S(t / 1.5); return au_repos(dict(ou=ou, lacet=lacet, bassin=(4, 1.5 * b, 0), bassin_d=(.008 * b, 0, -.006 * abs(b)), buste=(7 + b, 1.5 * b, 0), tete=(-9 + 2 * b, 5 + 2 * S(t / 1.5 - .1), 9), tete_d=(0, -.02, 0), ouvre=clin(t, (1.3, 3.6), .12) * 1.05, regard=regard, machoire=2, sourcils=(-.020, -10), autres={'canotier': ((-17, 3, 0), (0, .034, .002))}), t, 'R', 'L', x=.215, y=-.02, z=.80)
