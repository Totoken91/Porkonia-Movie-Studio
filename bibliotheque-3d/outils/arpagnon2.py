"""Arpagnon, la suite : le comptoir à grec, les maisons, le passage du lavoir, la rue. Les pièces s'ajoutent à la liste d'arpagnon.py, qui les fabrique."""
import arpagnon as Z
from arpagnon import *
from arpagnon import _auvent, _cuit, _tour, _rep, _rangs, _cagette
from pilote import corps_jambon
inox = lambda: metal('acier', rel=.0002)
def _monde(o):      # la matière suit la position vraie (pied de mur mouillé, coulures)
    c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', c); o.data.attributes['repere'].data.foreach_set('vector', c); return o
def bouge(deb, *a): [place(o, *a) for o in A.PIECES[deb:]]


# ---------------------------------------------------------------- le grec au porc
def rotie():      # la viande de la broche : cuite dehors, rose là où le couteau vient de passer
    m = N('rotie'); p = m.rep(); z = m.bruit(p, 9, 5, .6); f = m.bruit(m.rep((40, 40, 160)), 1, 5, .7); al = m.alea(); k = m.math('MULTIPLY_ADD', z, .75, m.math('MULTIPLY_ADD', al, .28, m.math('MULTIPLY', f, .22))); col = m.rampe(k, [(.34, (.115, .034, .011)), (.46, (.36, .130, .042)), (.58, (.56, .270, .130)), (.72, (.70, .460, .325))]); col = m.mix(m.math('MULTIPLY', m.creux(.012), .60), col, (.13, .035, .012)); return m.fin(col, m.math('MULTIPLY_ADD', f, .30, .16), 0, m.relief(m.math('ADD', f, z), .0035, .9), sss=.35)
@asset('broche-grec', 'grec', 'broche de porc devant son gril vertical, bac à jus (à poser sur le comptoir)')
def _():
    a, v = inox(), rotie(); n = 42; H = .62
    for i in range(n):
        t = i / (n - 1); r = np.interp(t, [0, .10, .45, .85, 1], [.085, .118, .128, .150, .120]); g = int(A.R.integers(1 << 30)); e = H / n
        def d(p, r=r, g=g): a_ = np.arctan2(p[:, 1], p[:, 0]); q = r * (1 + .045 * A._bruit(np.c_[np.cos(a_), np.sin(a_), 0 * a_], 2.2, g) + .025 * A._bruit(np.c_[np.cos(a_), np.sin(a_), 0 * a_], 9, g + 1)); return np.c_[p[:, 0] * q, p[:, 1] * q, p[:, 2] + .012 * p[:, :2].__pow__(2).sum(1) * A._bruit(np.c_[np.cos(a_), np.sin(a_), 0 * a_], 2, g + 2)]
        tour('tranche', [(0, -e * .5), (.93, -e * .4), (1.0, e * .5), (.93, e * 1.5), (0, e * 1.6)], v, (0, -.12, .185 + t * H), n=72, lis=3, deforme=d, fil=False, angle=70)
    tour('axe', [(0, -.13), (.010, -.13, 'v'), (.010, .74), (0, .75)], a, (0, -.12, .185), n=16, lis=2); tour('plateau', [(0, 0), (.135, 0, 'v'), (.140, .012), (.133, .006), (0, .004)], a, (0, -.12, .172), n=48, lis=3); tour('oignon', [(0, 0), (.03, .008), (.034, .03), (.012, .056), (0, .058)], uni('oignon-roti', (.50, .22, .06), .3), (0, -.12, .185 + H + .008), n=20)
    planche('bac', (.46, .40, .012), a, (0, -.10, .012), ar=.003, jeu=0); [planche('bord', (.46, .010, .085), a, (0, -.10 + s * .20, .045), ar=.003, jeu=0) for s in (-1, 1)]; [planche('bord', (.40, .010, .085), a, (s * .23, -.10, .045), (0, 0, PI / 2), .003, 0) for s in (-1, 1)]; planche('jus', (.44, .38, .004), uni('jus', (.20, .085, .018), .10, .05, 12, .001, c2=(.10, .032, .008)), (0, -.10, .026), ar=.001, jeu=0)
    planche('dos', (.42, .16, .86), a, (0, .16, .43), ar=.012, jeu=0); planche('coiffe', (.46, .40, .04), a, (0, .03, .95), ar=.010, jeu=0); [planche('cote', (.86, .012, .10), a, (s * .20, .055, .45), (0, PI / 2, 0), .002, 0) for s in (-1, 1)]
    planche('foyer', (.36, .012, .70), uni('brule', (.022, .018, .016), .85, .1, 40, .002), (0, .076, .50), ar=.002); lu = lueur('resistance', (1, .23, .035), 5)
    for z in np.linspace(.20, .80, 8): tube('resistance', [(-.165, .058, z), (.165, .058, z)], .0075, lu, 8); [planche('patte', (.028, .012, .016), a, (s * .172, .062, z), ar=.002, jeu=0) for s in (-1, 1)]
    for x in (-.12, 0, .12): tour('bouton', [(.020, 0), (.019, .014), (.010, .018), (0, .018)], uni('bakelite', (.02, .02, .022), .3), (x, .078 - .16, .955), (PI / 2, 0, 0), 20, 2)
@asset('grec-au-porc', 'grec', 'le grec au porc dans son papier : pain, porc à la broche, oignons, salade, sauce')
def _():
    pain = N('pain'); z = pain.bruit(pain.rep(), 26, 5, .6); f = pain.bruit(pain.rep(), 120, 4, .7); al = pain.creux(.02); pain = pain.fin(pain.mix(pain.math('MULTIPLY', al, .4), pain.rampe(z, [(.30, (.70, .46, .22)), (.55, (.55, .28, .095)), (.75, (.30, .115, .030))]), (.12, .05, .02)), .72, 0, pain.relief(pain.math('ADD', z, f), .0022, .8), sss=.15)
    def d(p): q = np.abs(p[:, 1]) - .028 - .012 * np.clip(p[:, 2] / .07, -1, 1); r = np.linalg.norm(np.c_[p[:, 0] / 1.15, p[:, 2]], axis=1) - .082; g = np.maximum(r, np.abs(q) - .010); c = np.maximum(np.linalg.norm(np.c_[p[:, 0] / 1.15, p[:, 2]], axis=1) - .088, np.maximum(np.abs(p[:, 1]) - .040, p[:, 2] + .045)); return np.maximum(smin(g, c, .02), p[:, 2] - .052) - .004 + .0015 * A._bruit(p, 90, 5)
    forme('pain', d, (-.12, -.07, -.10), (.12, .07, .09), .0045, pain, 6000); v = rotie(); g = A.R
    for i in range(46): x = g.uniform(-.070, .070); y = g.uniform(-.020, .020); z0 = .034 + .028 * (1 - (x / .08) ** 2) * g.uniform(.3, 1.1); l = g.uniform(.030, .055); a = g.uniform(0, PI); tube('lamelle', [(x + math.cos(a) * u * l / 2, y + math.sin(a) * u * l / 2 * .5, z0 + .006 * math.sin(u * 3 + i)) for u in np.linspace(-1, 1, 8)], .0085, v, section=[(-1, -.16), (0, -.24), (1, -.14), (1, .16), (0, .22), (-1, .16)], angle=70, tors=g.uniform(-.8, .8))
    o_ = uni('oignon-cru', (.80, .70, .68), .22, .05, 30, .0003, sss=.6)
    for i in range(7): x, y = g.uniform(-.06, .06), g.uniform(-.018, .018); r = g.uniform(.012, .021); t = Matrix.Rotation(g.uniform(-.7, .7), 3, 'X') @ Matrix.Rotation(g.uniform(-.7, .7), 3, 'Y'); tube('oignon', [Vector((x, y, .068)) + t @ Vector((math.cos(b) * r, math.sin(b) * r, 0)) for b in np.linspace(.3, 5.4, 20)], .0022, o_, 7)
    P = np.c_[g.uniform(-.080, .080, 34), g.choice([-1, 1], 34) * g.uniform(.012, .024, 34), g.uniform(.030, .048, 34)]; feuillage('salade', P, np.c_[g.normal(0, .6, 34), np.sign(P[:, 1]) * .3, np.full(34, 1.0)], .040, feuille((.21, .40, .055), (.10, .26, .030)), .8, .4)
    for i in range(5): x = -.055 + i * .027; tube('sauce', courbe([(x, .015, .073), (x + .008, 0, .078), (x + .015, -.018, .070), (x + .017, -.031, .054), (x + .018, -.036, .040 - .01 * (i % 2))], 18), .0042, uni('sauce', (.84, .78, .64), .14, .04, 20, .0002, sss=.5), 8)
    n, m = 72, 14; pap = uni('papier', (.82, .80, .75), .75, .05, 40, .0006, sss=.2); V = [];
    for j in range(m):
        t = j / (m - 1); zz = -.093 + t * .125
        for i in range(n): a = i * TAU / n; bord = 1 + .05 * math.sin(a * 5 + 1) + .035 * math.sin(a * 11); r = (.20 + .80 * min(1, t * 2.6) ** .5); fl = .020 * max(0, t - .55) ** 1.2 * 4; V.append((math.cos(a) * (.104 * r + fl * bord), math.sin(a) * (.050 * r + fl * bord * .8) + .002 * math.sin(a * 17 + t * 9), zz + .030 * t * math.sin(a * 2 + .6) + .012 * t * math.sin(a * 7)))
    o = A.maille('papier', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n))[::-1]], pap, angle=80); s = o.modifiers.new('e', 'SOLIDIFY'); s.thickness = .0008; _cuit(o); bouge(0, (0, 0, .095))
@asset('comptoir-grec', 'grec', 'la baraque à grec : comptoir, store rayé, enseigne, ardoise au mur du fond (vide : on y pose la broche et la caisse)', 4096)
def _():
    a = inox(); bl = peint((.66, .63, .56), .5); bo = peint(BORDEAUX, .5); W, P, H = 3.4, 2.0, 2.55; so = uni('lino', (.20, .19, .18), .5); planche('sol', (W, P, .16), metal('acier', rouille=.3), (0, 0, .08), ar=.01, jeu=0); planche('marche', (W * .8, .32, .08), metal('acier', rouille=.3), (0, -P / 2 - .16, .04), ar=.008, jeu=0)
    planche('caisse', (W, .06, .82), bl, (0, -P / 2 + .03, .57), ar=.006); planche('bandeau', (W, .012, .14), bo, (0, -P / 2 - .004, .42), ar=.003)
    for x in np.linspace(-W / 2 + .03, W / 2 - .03, 5): planche('joint', (.80, .014, .05), a, (x, -P / 2 - .004, .57), (0, PI / 2, 0), .002, 0)
    planche('tablette', (W + .06, .52, .04), a, (0, -P / 2 + .14, 1.00), ar=.010, jeu=0, seg=3); [planche('mur', (P, .05, H - .16), bl, (s * (W / 2 - .025), 0, .16 + (H - .16) / 2), (0, 0, PI / 2), .004) for s in (-1, 1)]; planche('fond', (W, .05, H - .16), uni('carrelage', (.70, .69, .64), .16, .05, 20, .0002), (0, P / 2 - .025, .16 + (H - .16) / 2), ar=.004)
    C = [(x, P / 2 - .053, z) for x in np.arange(-W / 2 + .13, W / 2 - .06, .152) for z in np.arange(1.10, 2.45, .152)]; blocs('carreaux', C, (.148, .148, .010), uni('faience', (.74, .72, .66), .12, .05, 20, .0002), axes(np.broadcast_to([1.0, 0, 0], (len(C), 3)), np.broadcast_to([0, -1.0, 0], (len(C), 3))), ch=.003); planche('plan', (W - .12, .52, .035), a, (0, P / 2 - .31, 1.0), ar=.006, jeu=0); planche('meuble', (W - .12, .48, .80), a, (0, P / 2 - .30, .58), ar=.006, jeu=0)
    for z in (1.62,): planche('etagere', (W - .3, .24, .022), a, (0, P / 2 - .17, z), ar=.004, jeu=0)
    planche('toit', (W + .10, P + .10, .10), metal('acier', rouille=.25), (0, 0, H + .05), ar=.02, jeu=0); [planche('tringle', (P * .5, .02, .02), a, (s * (W / 2 + .05), -P / 2 - .56, 2.30), (0, -.32, PI / 2), .003, 0) for s in (-1, 1)]; planche('enseigne', (W + .04, .05, .40), bo, (0, -P / 2 - .06, H + .24), ar=.008); [planche('filet', (W + .06, .06, .025), metal('laiton'), (0, -P / 2 - .06, H + .24 + s * .20), ar=.004, jeu=0) for s in (-1, 1)]; texte('nom', 'GREC AU PORC', .20, .022, uni('email-creme', (.86, .77, .56), .25), (0, -P / 2 - .095, H + .165), ar=.003)
    _auvent(W + .16, -P / 2 - .05, -P / 2 - 1.15, 2.56, 2.18, toile((.42, .030, .030), (.72, .64, .50), 3.4), .17); tube('barre', [(-W / 2 - .06, -P / 2 - 1.13, 2.17), (W / 2 + .06, -P / 2 - 1.13, 2.17)], .014, a, 10)
    for x in (-.9, .9): tube('neon', [(x - .55, -.25, H - .06), (x + .55, -.25, H - .06)], .016, lueur('neon', (1, .90, .72), 7), 10); planche('reglette', (1.2, .07, .04), bl, (x, -.25, H - .025), ar=.004)
    im = Image.new('RGB', (900, 640), (22, 26, 24)); d = ImageDraw.Draw(im); d.text((450, 80), 'LE GREC AU PORC', font=F(84), fill=(238, 226, 190), anchor='mm'); d.line((120, 142, 780, 142), fill=(200, 170, 90), width=5)
    for i, t in enumerate(('porc coupé à la broche', 'oignons, salade, sauce', 'couenne croustillante au fond')): d.text((450, 220 + i * 78), t, font=F(48, 'Medium'), fill=(222, 214, 200), anchor='mm')
    d.text((450, 520), 'TENIR DROIT', font=F(72), fill=(220, 150, 70), anchor='mm'); planche('cadre', (.98, .022, .72), bois('fonce'), (.75, P / 2 - .070, 2.10), ar=.004); image_plane('ardoise', .92, .654, peinte('ardoise', sauver(im, 'ardoise-grec'), .8, grain=1, vieux=.3), (.75, P / 2 - .083, 2.10))
    for i, (c, x) in enumerate((((.50, .03, .02), -1.25), ((.72, .42, .04), -1.13), ((.78, .74, .64), -1.01))): tour('sauce', [(0, 0), (.034, 0, 'v'), (.036, .01), (.036, .15), (.026, .175), (.012, .19), (.004, .235), (0, .236)], uni(f'flacon{i}', c, .3, .05, 20, .0001, sss=.2), (x, P / 2 - .20, 1.632), n=24, lis=4, fil=False)
    pl = uni('bassine', (.74, .67, .42), .35); tour('bassine', [(0, 0), (.11, 0, 'v'), (.13, .02), (.18, .13), (.195, .135), (.19, .142), (.17, .13), (.12, .02), (0, .012)], pl, (.10, P / 2 - .30, 1.018), n=40, fil=False); [planche('gamelle', (.30, .24, .10), a, (x, P / 2 - .28, 1.07), ar=.02, jeu=0) for x in (.55, .90)]
@asset('bac-porc-tranche', 'grec', 'bac inox plein de porc fraîchement coupé', 1024)
def _():
    a = inox(); planche('fond', (.40, .28, .006), a, (0, 0, .004), jeu=0)
    for s in (-1, 1): planche('bord', (.42, .006, .075), a, (0, s * .147, .038), (s * -.12, 0, 0), .002, 0); planche('bord', (.30, .006, .075), a, (s * .207, 0, .038), (0, 0, PI / 2), .002, 0); planche('levre', (.45, .018, .006), a, (0, s * .157, .075), ar=.002, jeu=0); planche('levre', (.33, .018, .006), a, (s * .217, 0, .075), (0, 0, PI / 2), .002, 0)
    v = rotie(); g = A.R
    for i in range(150): x, y = g.uniform(-.17, .17), g.uniform(-.115, .115); z = .012 + .050 * g.random() * (1 - (x / .2) ** 2); l = g.uniform(.035, .070); t = g.uniform(0, PI); tube('lamelle', [(x + math.cos(t) * u * l / 2, y + math.sin(t) * u * l / 2, z + .005 * math.sin(u * 3 + i)) for u in np.linspace(-1, 1, 7)], g.uniform(.008, .012), v, section=[(-1, -.14), (0, -.2), (1, -.12), (1, .14), (0, .2), (-1, .14)], angle=70, tors=g.uniform(-.6, .6))
@asset('caisse-enregistreuse', 'grec', 'vieille caisse enregistreuse beige, touches rondes, manivelle')
def _():
    c = peint((.36, .31, .19), .9); a = inox(); ch = metal('acier'); planche('tiroir', (.44, .42, .14), a, (0, 0, .07), ar=.010, jeu=0); planche('face', (.38, .012, .09), a, (0, -.212, .07), ar=.004, jeu=0); tour('serrure', [(.012, 0), (.011, .006), (0, .007)], metal('laiton'), (0, -.219, .07), (PI / 2, 0, 0), 16, 2)
    q = [(-.20, .145), (-.20, .205), (-.115, .335), (-.06, .36), (-.06, .475), (.17, .475), (.18, .46), (.18, .145)]; o = contour('corps', q, .38, c, (0, 0, 0), (0, 0, PI / 2), .012, seg=3); n = np.array([0, -.130, .085]); n = np.array([0, -.837, .547]); u = np.array([0, .547, .837]); tch = [uni(f't{i}', k, .22) for i, k in enumerate(((.03, .03, .03), (.80, .74, .56), (.42, .03, .03), (.80, .52, .05)))]
    for i in range(8):
        for j in range(5): p = np.array([-.145 + i * .034, -.158, .270]) + u * (j - 2) * .027; k = 2 if i == 7 else (3 if i == 6 else (j + i) % 2); tour('touche', [(.007, -.004), (.007, .008), (.0125, .010, 'v'), (.0125, .015), (0, .0165)], tch[k], p, (math.atan2(.837, .547), 0, 0), 14, 2)
    planche('vitre', (.30, .004, .070), uni('ecran', (.012, .016, .014), .06), (0, -.062, .42), ar=.001, jeu=0); [planche('cadre', (.33, .016, .012), ch, (0, -.066, .42 + s * .041), ar=.003, jeu=0) for s in (-1, 1)]; texte('prix', '12.00', .040, .002, lueur('chiffres', (.35, 1, .45), 2.5), (0, -.066, .402)); tour('manivelle', [(.022, 0), (.020, .014), (0, .016)], ch, (.193, -.02, .33), (0, PI / 2, 0), 20, 2); tube('bras', courbe([(.205, -.02, .33), (.228, -.03, .345), (.232, -.10, .39)], 14), .006, ch, 10); tour('poignee', [(.006, 0), (.011, .010), (.012, .05), (0, .058)], tch[0], (.232, -.10, .385), (.5, 0, 0), 16, 3); texte('marque', 'PORKO', .026, .003, ch, (0, -.200, .160), ar=.0005)
def _viande(crue=True): m = N('viande'); p = m.rep(); z = m.bruit(p, 1.1, 5, .6, 1.2); f = m.bruit(p, 9, 4, .6); g = m.seuil(z, .50, .60); col = m.mix(g, m.mix(f, (.52, .110, .095), (.66, .205, .165)), (.80, .64, .54)); return m.fin(m.mix(m.math('MULTIPLY', m.creux(.03), .5), col, (.16, .02, .02)), m.math('MULTIPLY_ADD', g, .12, .22), 0, m.relief(z, .003, .6), sss=.5)
@asset('chariot-boucher', 'marche', 'diable du boucher : deux bacs rouges ajourés, pièces de porc', 2048)
def _():
    r = uni('bac-rouge', (.40, .024, .018), .38, .10, 40, .0008); fe = metal('fer', rouille=.5); cu = uni('pneu', (.022, .022, .023), .75, .1, 80, .002); planche('plateau', (.72, .48, .035), fe, (0, 0, .175), ar=.004)
    for x in (-.27, .27):
        for y in (-.20, .20): tour('roue', [(0, -.018), (.018, -.020), (.022, -.014, 'v'), (.050, -.016), (.062, -.014), (.066, 0), (.062, .014), (.050, .016), (.022, .014, 'v'), (.018, .020), (0, .018)], cu, (x, y, .067), (PI / 2, 0, 0), 28, 3); [planche('chape', (.13, .030, .005), fe, (x, y + s * .028, .115), (PI / 2, PI / 2, 0), .001, 0) for s in (-1, 1)]
    for z0 in (.195, .440):
        L_, W_, H_ = .66, .44, .235; planche('fond', (L_ - .02, W_ - .02, .012), r, (0, 0, z0 + .008), ar=.002)
        for s in (-1, 1):
            for (l, pos, rz) in ((L_, (0, s * W_ / 2), 0), (W_, (s * L_ / 2, 0), PI / 2)):
                n = round(l / .055); tr = [[(-l / 2 + (i + .5) * l / n + a * .018, .055 + j * .056 + b * .019) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i in range(n) for j in range(2)]; contour('flanc', [(-l / 2, 0), (l / 2, 0), (l / 2, H_), (-l / 2, H_)], .010, r, (*pos, z0), (0, 0, rz), .002, tr); planche('levre', (l + .03, .034, .018), r, (pos[0] * 1.02, pos[1] * 1.02, z0 + H_ - .008), (0, 0, rz), .005)
    v = _viande(); g = A.R
    for i in range(20): t = g.uniform(0, TAU); s = int(g.integers(9999)); sphere('piece', 1, v, (g.uniform(-.17, .17), g.uniform(-.10, .10), .63 + .09 * g.random()), (g.uniform(-.5, .5), g.uniform(-.5, .5), t), 26, lambda p: p * [.135, .080, .055] * (1 + .13 * A._bruit(p, 1.7, s))[:, None])
    tube('arceau', courbe([(-.20, .235, .19), (-.20, .27, .60), (-.20, .33, 1.00), (0, .35, 1.03), (.20, .33, 1.00), (.20, .27, .60), (.20, .235, .19)], 50), .013, metal('acier', rouille=.2), 12)


# ---------------------------------------------------------------- les maisons
TUFFEAU = lambda: pierre((.50, .435, .335), (.34, .285, .215)); zinc = lambda: metal('etain', rel=.0004)
def _geranium(x, z, w, y=-.14):
    tour_ = uni('terre-cuite', (.33, .115, .055), .75, .12, 50, .0012); planche('jardiniere', (w, .19, .17), tour_, (x, y, z + .085), ar=.012); g = A.R; n = int(w * 260); P = np.c_[g.uniform(-w / 2, w / 2, n), g.normal(0, .075, n), g.uniform(.12, .32, n)] + [x, y - .02, z]; D = np.c_[g.normal(0, .5, n), g.normal(-.35, .5, n), g.uniform(-.2, .9, n)]; feuillage('feuilles', P, D, .075, feuille(), .95, .2); rg = uni('petale', (.60, .018, .030), .45, .1, 30, .0005, sss=.4)
    for i in range(int(w * 26)): c = np.array([x + g.uniform(-w / 2, w / 2), y - .04 + g.normal(0, .075), z + g.uniform(.26, .42)]); tube('tige', [c - [0, 0, .12], c], .003, feuille(), 5); e = g.normal(0, 1, (16, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; e[:, 2] = np.abs(e[:, 2]); feuillage('fleur', c + e * .018, e, .030, rg, 1.0, .3)
def _fenetre(x, z, w, h, volet=None, fleurs=False, cadre=True):
    b = peint((.66, .62, .53), .6); t = TUFFEAU(); y = .13; [planche('dormant', (h, .06, .06), b, (x + s * (w / 2 - .03), y, z + h / 2), (0, PI / 2, 0), .006) for s in (-1, 1)]; [planche('dormant', (w, .06, .065), b, (x, y, z + k), ar=.006) for k in (.033, h - .033)]; planche('battement', (h - .1, .05, .075), b, (x, y - .008, z + h / 2), (0, PI / 2, 0), .008); [planche('petit-bois', (w - .1, .030, .026), b, (x, y, z + h * k), ar=.004) for k in ((.34, .67) if h > 1 else (.5,))]
    u, v = w / 2, h / 2; g = A.maille('carreau', [(-u, 0, -v), (u, 0, -v), (u, 0, v), (-u, 0, v)], [(0, 1, 2, 3)], carreau(), alea=.5); place(g, (x, y + .02, z + v))
    if cadre: [planche('piedroit', (h, .05, .14), t, (x + s * (w / 2 + .07), -.002, z + h / 2), (0, PI / 2, 0), .008, .003) for s in (-1, 1)]; planche('linteau', (w + .28, .05, .20), t, (x, -.002, z + h + .10), ar=.008, jeu=.003); planche('appui', (w + .34, .24, .085), t, (x, -.040, z - .042), ar=.014, jeu=.003)
    if volet:
        p = peint(volet, 1.0); l = w / 2 + .02
        for s in (-1, 1):
            cx = x + s * (w / 2 + .05 + l / 2); [planche('montant', (h, .036, .065), p, (cx + k * (l / 2 - .032), -.062, z + h / 2), (0, PI / 2, 0), .005) for k in (-1, 1)]; [planche('traverse', (l - .1, .036, .08), p, (cx, -.062, z + h * k), ar=.005) for k in (.035, .5, .965)]; zs = np.arange(z + .10, z + h - .06, .044); zs = zs[np.abs(zs - z - h / 2) > .055]; n = len(zs); blocs('lames', np.c_[np.full(n, cx), np.full(n, -.062), zs], (l - .11, .046, .009), p, axes(np.broadcast_to([1.0, 0, 0], (n, 3)), np.broadcast_to([0, -.62, .78], (n, 3))), bas=True); [planche('gond', (.14, .010, .026), metal('fer'), (cx - s * l * .30, -.083, z + h * k), ar=.002, jeu=0) for k in (.12, .88)]
    if fleurs: _geranium(x, z + .01, w * .92)
def _porte(x, w, h, c):
    p = peint(c, .9); t = TUFFEAU(); y = .10; planche('vantail', (h, .05, w - .04), p, (x, y, h / 2), (0, PI / 2, 0), .005); la = metal('laiton')
    for z0, z1 in ((.12, .72), (.84, h - .62)):
        for s in (-1, 1): planche('panneau', (z1 - z0, .030, w * .34), p, (x + s * w * .225, y - .028, (z0 + z1) / 2), (0, PI / 2, 0), .014, seg=3)
    planche('oculus', (w * .72, .02, .34), p, (x, y - .028, h - .33), ar=.006); g = A.maille('carreau', [(-w * .32, 0, -.13), (w * .32, 0, -.13), (w * .32, 0, .13), (-w * .32, 0, .13)], [(0, 1, 2, 3)], carreau(), alea=.5); place(g, (x, y - .040, h - .33)); sphere('bouton', .032, la, (x + w * .36, y - .075, 1.02), n=16); planche('plaque', (.22, .008, .05), la, (x + w * .36, y - .030, 1.02), (0, PI / 2, 0), .002, 0); planche('boite', (.24, .010, .055), la, (x, y - .046, .78), ar=.003, jeu=0)
    [planche('piedroit', (h, .07, .17), t, (x + s * (w / 2 + .085), -.006, h / 2), (0, PI / 2, 0), .010, .003) for s in (-1, 1)]; planche('linteau', (w + .34, .07, .24), t, (x, -.006, h + .12), ar=.010, jeu=.003); planche('seuil', (w + .30, .42, .15), t, (x, -.12, .075), ar=.022, jeu=.005)
def _etalage(quoi, x, w):      # ce qu'on voit derrière la vitrine
    g = A.R; b = bois('clair')
    if quoi == 'boucherie':
        from pilote import ficelle
        for k in range(int(w / .34)): deb = len(A.PIECES); forme('jambon', corps_jambon, (-.16, -.12, -.24), (.16, .12, .32), .012, chair_jambon(), 1500); tube('corde', [(0, 0, .25), (0, 0, .62)], .004, ficelle(), 6); bouge(deb, (x - w / 2 + .22 + k * .34, .45, 1.72), (0, 0, g.uniform(0, 6)))
        for k in range(int(w / .16)): sx = x - w / 2 + .12 + k * .16; saucisse(np.array([sx, .30, .98]), np.array([sx + .02, .62, .98]), .030, .004, chair_saucisse()); saucisse(np.array([sx + .05, .28, 1.04]), np.array([sx + .06, .6, 1.03]), .026, .004, chair_saucisse((.46, .16, .09), (.28, .07, .04)))
        planche('marbre', (w - .06, .55, .05), uni('marbre', (.72, .70, .66), .12, .08, 8, .0002, c2=(.45, .43, .42)), (x, .48, .92), ar=.008)
    else:
        m = uni('croute', (.50, .23, .070), .62, .14, 30, .003, c2=(.27, .095, .025)); fa = uni('mie', (.72, .50, .26), .8, .1, 40, .002)
        for z in (.92, 1.36): planche('tablette', (w - .06, .46, .03), b, (x, .48, z), ar=.004)
        for k in range(int(w / .27)): s = int(g.integers(999)); sphere('miche', 1, m, (x - w / 2 + .18 + k * .27, .46, 1.0), n=22, deforme=lambda p: p * [.125, .125, .075] * (1 + .04 * A._bruit(p, 2, s))[:, None]); sphere('brioche', .075, m, (x - w / 2 + .16 + k * .27, .36, 1.43), n=18)
        for k in range(int(w / .10)): sx = x - w / 2 + .10 + k * .10; tube('baguette', [(sx, .62, 1.38), (sx + .01, .66, 1.72), (sx + .02, .68, 2.02)], [.020, .034, .014], m, 12)
def _vitrine(x, w, c, nom, store, quoi, h=2.45, porte=None):
    """Devanture en bois : vitrine, porte vitrée à droite, bandeau avec le nom, store."""
    p = peint(c, .7); y = -.05; pd = 1.0; L_ = w + pd + .24; x0 = x - L_ / 2; planche('soubassement', (w, .10, .62), p, (x0 + .08 + w / 2, y, .31), ar=.008); n = max(2, round(w / .7)); [planche('panneau', (w / n - .16, .03, .40), p, (x0 + .08 + (i + .5) * w / n, y - .055, .31), ar=.014, seg=3) for i in range(n)]
    for X in (x0 + .04, x0 + w + .12, x0 + L_ - .04): planche('pilastre', (h, .14, .10), p, (X, y, h / 2), (0, PI / 2, 0), .010)
    planche('bandeau', (L_ + .10, .16, .44), p, (x, y, h + .22), ar=.010); planche('corniche', (L_ + .22, .26, .07), p, (x, y - .03, h + .47), ar=.018, seg=3); planche('traverse', (w, .08, .08), p, (x0 + .08 + w / 2, y, .66), ar=.008); texte('nom', nom, .23, .02, uni('email-creme', (.86, .77, .56), .25), (x, y - .092, h + .135), ar=.003)
    X = x0 + .08 + w / 2; ve = verre('vitrine', (.96, .98, .97), .02); planche('verre', (w, .008, h - .70), ve, (X, y, .70 + (h - .70) / 2), ar=.001, jeu=0, coupes=1, seg=1); X2 = x0 + L_ - .08 - pd / 2; planche('verre', (pd - .24, .008, h - 1.0), ve, (X2, y + .03, .80 + (h - 1.0) / 2), ar=.001, jeu=0, coupes=1, seg=1)
    [planche('montant', (h - .02, .05, .12), p, (X2 + s * (pd / 2 - .06), y + .03, h / 2), (0, PI / 2, 0), .008) for s in (-1, 1)]; planche('bas', (pd - .2, .05, .72), p, (X2, y + .03, .42), ar=.008); planche('haut', (pd - .2, .05, .12), p, (X2, y + .03, h - .10), ar=.008); tube('tirage', [(X2 - pd * .36, y - .03, .95), (X2 - pd * .36, y - .03, 1.35)], .011, metal('laiton'), 10)
    cl = uni('boutique', (.62, .55, .42), .8, .06, 10, .001); planche('fond', (L_, .03, h), cl, (x, 1.15, h / 2), ar=.002); [planche('joue', (1.15, .03, h), cl, (x + s * (L_ / 2 - .02), .57, h / 2), (0, 0, PI / 2), .002) for s in (-1, 1)]; planche('plafond', (L_, 1.15, .03), cl, (x, .57, h), ar=.002); planche('sol', (L_, 1.15, .03), bois('chene'), (x, .57, .02), ar=.002); [tube('neon', [(x + k - .45, .30, h - .06), (x + k + .45, .30, h - .06)], .022, lueur('neon', (1, .82, .58), 9), 10) for k in (-L_ / 4, L_ / 4)]; _etalage(quoi, X, w - .1)
    if store: deb = len(A.PIECES); _auvent(L_ + .06, 0, -1.20, 0, -.36, store, .17); bouge(deb, (x, y - .09, h + .03)); [tube('bras', [(x + s * L_ * .46, y - .08, h - .42), (x + s * L_ * .46, y - 1.27, h - .34)], .012, metal('fer'), 8) for s in (-1, 1)]
    return x0, x0 + L_
def _cheminee(x, y, z, h, c, pots=3):
    l = .34 + pots * .22; planche('souche', (l, .52, h), crepi(c), (x, y, z + h / 2), ar=.015, jeu=.006); br = terre('rouge'); k = 0
    for j in range(5):
        for s in (-1, 1): n = round(l / .22); [k := k + 1 for _ in ()]; C = [(x - l / 2 + (i + .5) * l / n, y + s * .245, z + h + .035 + j * .068) for i in range(n)]; blocs('briques', C, (l / n - .010, .11 + .03 * (j > 2), .060), br, ch=.004, bas=True, jeu=.002); blocs('briques', [(x + s * (l / 2 - .05), y + q, z + h + .035 + j * .068) for q in (-.10, .10)], (.11 + .03 * (j > 2), .19, .060), br, ch=.004, bas=True, jeu=.002)
    planche('mortier', (l - .06, .42, .30), uni('mortier', (.30, .27, .22), .95), (x, y, z + h + .16), ar=.004); po = uni('mitron', (.40, .145, .070), .8, .14, 40, .002)
    for i in range(pots): tour('mitron', [(.085, 0), (.095, .02), (.078, .05), (.070, .26), (.082, .30, 'v'), (.082, .33), (.060, .33, 'v'), (.055, .10)], po, (x + (i - (pots - 1) / 2) * .22, y, z + h + .33), n=24, lis=3, fil=False)
def _lucarne(x, y, z, volet, toit):
    w, h = 1.15, 1.25; d = 1.9; t = TUFFEAU(); b = peint((.62, .57, .46), .7); q = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + .52), (-w / 2, h)]; contour('fronton', q, .16, t, (x, y, z), trous=[[(-.36, .16), (.36, .16), (.36, 1.16), (-.36, 1.16)]], ar=.008); _fenetre(x, z + .16, .72, 1.0, None, cadre=False); [place(o, (0, y - .06, 0)) for o in A.PIECES[-9:] if o.name.split('.')[0] in ('dormant', 'battement', 'petit-bois', 'carreau')]
    for s in (-1, 1): contour('joue', [(0, 0), (d, 0), (d, h), (0, h)], .06, uni('ardoise-joue', (.10, .11, .125), .6, .1, 30, .003), (x + s * (w / 2 - .03), y + .04, z), (0, 0, PI / 2)); a = math.atan2(.52, w / 2); l = (w / 2 + .10) / math.cos(a); v = np.array([-s * math.cos(a), 0, math.sin(a)]); u = np.array([0, 1.0 if s > 0 else -1.0, 0]); e = np.array([x + s * (w / 2 + .10), y - .16 if s > 0 else y + d, z + h - .09]); tuiles(e + [0, 0, .03], u, v, d + .16, l, terre(toit), w=.16, e=.11); zz = np.cross(u, v); blocs('sous', [e + u * (d + .16) / 2 + v * l / 2], (d + .16, l, .03), bois('fonce'), axes(u[None], zz[None]), bas=True)
    faitiere((x, y - .16, z + h + .55), (x, y + d, z + h + .55), terre(toit), .075, .28)
HC = [1.05]      # la hauteur des souches
def maison(W, enduit, volet, toit='brune', H1=3.15, H2=2.75, P=7.2, xs=(), bas=(), lucarnes=(), chem=(), fleurs=(), boutique=None, colombage=False):
    Zt = H1 + H2; cr = crepi(enduit); t = TUFFEAU(); trous = []; r = lambda x, z, w, h: [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)]; seuils = []
    for i, x in enumerate(xs): trous.append(r(x, H1 + .60, .98, 1.50)); _fenetre(x, H1 + .60, .98, 1.50, volet, i in fleurs, not colombage)
    for k, x in bas:
        if k == 'porte': trous.append(r(x, .02, 1.0, 2.25)); _porte(x, 1.0, 2.25, volet or VERT); seuils.append((x - .67, x + .67))
        else: trous.append(r(x, .95, .98, 1.45)); _fenetre(x, .95, .98, 1.45, volet, k == 'fleurie')
    for bt in [boutique] if isinstance(boutique, dict) else boutique or (): a, b = _vitrine(**bt); trous.append([(a + .06, .02), (b - .06, .02), (b - .06, 2.62), (a + .06, 2.62)]); seuils.append((a, b))
    _monde(contour('facade', r(0, 0, W, Zt), .34, cr, (0, .17, 0), trous=trous)); R_ = P / 2 * 1.02
    for s in (-1, 1): _monde(contour('pignon', [(.32, 0), (P - .28, 0), (P - .28, Zt), (P, Zt), (P / 2, Zt + R_ - .05), (.02, Zt), (.32, Zt)], .30, cr, (s * (W / 2 - .15), 0, 0), (0, 0, PI / 2)))
    _monde(planche('arriere', (W, .30, Zt), cr, (0, P - .15, Zt / 2), jeu=.004)); so = sorted(seuils); g = [-W / 2] + [v for a, b in so for v in (a, b)] + [W / 2]
    for a, b in zip(g[::2], g[1::2]):
        if b - a > .15: planche('plinthe', (b - a, .07, .52), pierre((.36, .325, .27), (.21, .185, .15)), ((a + b) / 2, -.02, .26), ar=.014, jeu=.004, coupes=max(2, int((b - a) / .2)))
    planche('corniche', (W, .22, .16), t, (0, -.05, Zt - .32), ar=.040, seg=3)
    if not colombage: planche('bandeau', (W, .07, .15), t, (0, -.016, H1 + .20), ar=.014)
    else:
        b = bois('gris'); pan = lambda x, z, l, a=0: planche('pan', (l, .055, .17), b, (x, -.022, z), (0, a, 0), .008, .006); [pan(0, z, W) for z in (H1 + .10, H1 + .54, Zt - .28)]; X = sorted({-W / 2 + .09, W / 2 - .09, *[x + s * .58 for x in xs for s in (-1, 1)]}); [pan(x, (H1 + Zt) / 2 - .05, H2 - .2, PI / 2) for x in X]
        for a, c in zip(X, X[1:]):
            if not any(a < x < c for x in xs) and c - a > .45: m = H2 - 1.0; l = math.hypot(c - a, m) - .1; pan((a + c) / 2, H1 + .66 + m / 2, l, math.atan2(m, c - a)); pan((a + c) / 2, H1 + .66 + m / 2, l, -math.atan2(m, c - a))
    an = math.atan(1.02); de = .42; l = (P / 2 + de) / math.cos(an); te = terre(toit)
    for s in (-1, 1): u = np.array([-s * 1.0, 0, 0]); v = np.array([0, -s * math.cos(an), math.sin(an)]); e = np.array([s * W / 2, P / 2 + s * (P / 2 + de), Zt - de * 1.02 + .03]); tuiles(e, u, v, W, l, te, w=.19, e=.135); zz = np.cross(u, v); blocs('volige', [e + u * W / 2 + v * l / 2 - zz * .04], (W - .02, l, .06), bois('fonce'), axes(u[None], zz[None]), bas=True)
    faitiere((-W / 2, P / 2, Zt + R_ + .05), (W / 2, P / 2, Zt + R_ + .05), te, .11, .34); z = zinc(); y = -de - .05; h = Zt - de * 1.02 - .02; tube('gouttiere', [(-W / 2, y, h), (W / 2, y, h)], .068, z, section=[(math.cos(a) * k, math.sin(a) * k) for k, w in ((1, 1), (.93, -1)) for a in np.linspace(-PI / 2 - PI / 2, PI / 2 - PI / 2, 9)[::w]] if False else None); tube('descente', courbe([(W / 2 - .14, y, h), (W / 2 - .14, y + .05, h - .16), (W / 2 - .14, -.075, h - .42), (W / 2 - .14, -.075, h - .60), (W / 2 - .14, -.075, .30), (W / 2 - .14, -.075, .10)], 60), .043, z, 14); [tour('collier', [(.050, -.012), (.056, 0), (.050, .012)], z, (W / 2 - .14, -.075, k), n=18, lis=2) for k in (.9, 2.4, 3.9)]
    for x, p in chem: _cheminee(x, P / 2, Zt + R_ - .45, HC[0], tuple(c * .85 for c in enduit), p)
    for x in lucarnes: _lucarne(x, .75, Zt + .62, volet, toit)
@asset('maison-boucherie', 'maisons', 'maison de la place : boucherie au rez-de-chaussée, volets bleus, lucarne', 4096)
def _(): maison(7.0, (.62, .54, .41), BLEU, xs=(-2.2, 0, 2.2), lucarnes=(-1.1,), chem=((2.6, 4),), bas=(('porte', 2.55),), boutique=dict(x=-1.05, w=2.9, c=BORDEAUX, nom='BOUCHERIE', store=toile((.42, .030, .030), (.72, .64, .50), 2.5), quoi='boucherie'))
@asset('maison-boulangerie', 'maisons', 'maison de la place : boulangerie, store jaune, enduit clair', 4096)
def _(): maison(6.2, (.70, .63, .50), (.40, .42, .40), 'rouge', xs=(-1.95, 0, 1.95), chem=((-2.2, 3),), boutique=dict(x=-.55, w=2.9, c=(.10, .15, .22), nom='BOULANGERIE', store=toile((.62, .52, .12)), quoi='boulangerie'))
@asset('maison-geraniums', 'maisons', 'maison du passage : volets vert d’eau, géraniums, porte sur perron', 4096)
def _(): maison(6.6, (.68, .60, .46), (.24, .36, .33), xs=(-2.1, 0, 2.1), bas=(('fleurie', -2.1), ('porte', 0), ('fleurie', 2.1)), fleurs=(0, 2), chem=((-2.4, 2), (2.5, 3)))
@asset('maison-colombage', 'maisons', 'maison à pans de bois, étroite, la plus vieille de la place', 4096)
def _(): maison(5.0, (.60, .47, .31), (.27, .070, .045), 'rouge', H1=2.9, H2=2.7, xs=(-1.2, 1.2), bas=(('porte', 1.25), ('fenetre', -.9)), chem=((-1.6, 2),), colombage=True)


# ---------------------------------------------------------------- le passage du lavoir
@une
def eau_():
    m = N('eau'); p = m.rep(); z = m.bruit(m.rep((3.2, 7, 1)), 1, 4, .55, .6); f = m.bruit(m.rep((14, 30, 1)), 1, 3, .5); col = m.mix(m.bruit(p, 1.3, 4, .6), (.012, .017, .010), (.040, .042, .022)); return m.fin(col, .035, 0, m.relief(m.math('MULTIPLY_ADD', f, .25, z), .030, .55))
MOUSSE = lambda: uni('mousse', (.055, .085, .018), .95, .15, 90, .006, c2=(.025, .040, .010))
def _mur(L_, H, y, z0, mat, face=-1, h=.17):      # un parement de moellons, face tournée vers -y ou +y
    C, D = [], []; n = max(1, round(H / h)); h = H / n
    for j in range(n):
        x = -L_ / 2
        while x < L_ / 2 - 1e-4: a = A.R.uniform(.20, .46); a = L_ / 2 - x if L_ / 2 - x - a < .16 else a; C.append((x + a / 2, y, z0 + (j + .5) * h)); D.append((a - .014, h - .014, .16)); x += a
    n = len(C); return blocs('moellons', C, D, mat, axes(np.broadcast_to([1.0, 0, 0], (n, 3)), np.broadcast_to([0, float(face), 0], (n, 3))), ch=.022, jeu=.006, angle=50)
def _mousse_sur(P, r, k=5): [sphere('mousse', 1, MOUSSE(), p, n=10, deforme=lambda v: v * [r * A.R.uniform(.7, 1.5), r * A.R.uniform(.6, 1.1), r * .30]) for p in P]
CL, CE = 2.6, -.82      # largeur du canal, niveau de l'eau
@asset('canal', 'eau', "un bout du canal de la Mousse : deux quais de pierre et l'eau (module de 2 m de long, 2,60 m de large, l'eau à 82 cm sous la rue)")
def _():
    p = pierre((.33, .30, .245), (.16, .145, .115)); g = A.R
    for s in (-1, 1): _mur(2, 1.25, s * (CL / 2 + .07), -1.35, p, -s); [planche('margelle', (.66, .40, .13), pierre((.45, .405, .33), (.26, .23, .18)), (x, s * (CL / 2 + .13), -.055), ar=.022, jeu=.006, coupes=6, seg=3) for x in (-.667, 0, .667)]; planche('fond', (2, .12, 1.3), uni('mortier', (.15, .135, .10), .95), (0, s * (CL / 2 + .10), -.72), ar=.002); _mousse_sur([(g.uniform(-.95, .95), s * (CL / 2 - .015), CE + abs(g.normal(0, .09))) for _ in range(26)], .055)
    planche('eau', (2, CL + .04, .02), eau_(), (0, 0, CE), ar=.001, jeu=0, coupes=2, seg=1)
@asset('pont-pierre', 'eau', 'le petit pont de pierre en dos d’âne du passage du lavoir (franchit le canal selon y, 2 m de large)')
def _():
    p = pierre((.40, .36, .29), (.19, .17, .13)); R_ = 1.62; a0 = math.asin(CL / 2 / R_); zc = -.10 - R_ + .05; W = 2.0; dos = lambda y: .30 * (1 - (y / 2.15) ** 2)
    n = 15; a = (np.arange(n) - (n - 1) / 2) * 2 * a0 / n
    for s in (-1, 1): blocs('voussoirs', np.stack([np.full(n, s * (W / 2 - .13)), np.sin(a) * (R_ + .17), zc + np.cos(a) * (R_ + .17)], 1), (2 * a0 / n * (R_ + .10) - .008, .34, .30), p, axes(np.stack([0 * a, np.cos(a), -np.sin(a)], 1), np.tile([s * 1.0, 0, 0], (n, 1))), ch=.020, jeu=.006, angle=50)
    m = 13; b = (np.arange(m) - (m - 1) / 2) * 2 * a0 / m; blocs('voute', np.stack([0 * b, np.sin(b) * (R_ + .06), zc + np.cos(b) * (R_ + .06)], 1), (W - .3, 2 * a0 / m * R_ - .006, .12), p, axes(np.tile([1.0, 0, 0], (m, 1)), np.stack([0 * b, -np.sin(b), -np.cos(b)], 1)), ch=.012, jeu=.004)
    ys = np.linspace(-2.1, 2.1, 40); q = [(y, dos(y)) for y in ys] + [(y, min(dos(y) - .10, zc + math.sqrt(max((R_ + .30) ** 2 - y * y, 0)) if abs(y) < CL / 2 + .2 else -.9)) for y in ys[::-1]]
    contour('tympan', q, W - .10, p, (0, 0, 0), (0, 0, PI / 2), .01)
    for s in (-1, 1): k = 6; y = (np.arange(k) + .5) * 4.2 / k - 2.1; blocs('bandeau', np.stack([np.full(k, s * (W / 2 - .13)), y, dos(y) + .035], 1), (4.2 / k - .010, .30, .15), p, axes(np.stack([0 * y, 1 + 0 * y, -.60 * y / 2.15 ** 2 * 1.0], 1), np.tile([0, 0, 1.0], (k, 1))), ch=.025, bas=True, jeu=.007); _mousse_sur([(s * (W / 2 + .01), A.R.uniform(-1.9, 1.9), A.R.uniform(-.10, .16)) for _ in range(16)], .05)
    C, D, X = [], [], []; ny = 34
    for j in range(ny):
        y = (j + .5) * 4.2 / ny - 2.1; x = -W / 2 + .28
        while x < W / 2 - .28: w = A.R.uniform(.14, .22); C.append((x + w / 2, y, dos(y) + .015)); D.append((w - .012, 4.2 / ny - .012, .06)); X.append((0, 1, -.60 * y / 2.15 ** 2)); x += w
    C = np.array(C); k = C[:, 0] < W / 2 - .30; X = np.array(X)[k]; blocs('paves', C[k], np.array(D)[k], granit(), axes(np.tile([1.0, 0, 0], (k.sum(), 1)), np.c_[0 * X[:, 0], -X[:, 2], 1 + 0 * X[:, 0]]), ch=.012, jeu=.003, angle=50)
def _garde():
    v = peint(VERT, 1.0); [planche('poteau', (1.02, .045, .045), v, (x, 0, .51), (0, PI / 2, 0), .005, 0) for x in (-.98, 0, .98)]; planche('main', (2.0, .055, .030), v, (0, 0, 1.03), ar=.008, jeu=0); planche('lisse', (1.96, .030, .022), v, (0, 0, .86), ar=.004, jeu=0); planche('lisse', (1.96, .030, .022), v, (0, 0, .16), ar=.004, jeu=0)
    for x in (-.49, .49): [tube('croix', [(x + .46 * s * u, .004 * s, .51 + .34 * u) for u in np.linspace(-1, 1, 9)], .010, v, 8) for s in (-1, 1)]; tour('noeud', [(.028, -.012), (.032, 0), (.028, .012)], v, (x, 0, .51), (PI / 2, 0, 0), 18, 2)
@asset('garde-corps', 'eau', 'garde-corps de fer vert à croisillons (module de 2 m)', 1024)
def _(): _garde()
@asset('garde-corps-pont', 'eau', 'le même garde-corps, cintré pour suivre le dos d’âne du pont (4 m)', 1024)
def _():
    for x in (-1, 1): deb = len(A.PIECES); _garde(); bouge(deb, (x, 0, 0))
    for o in A.PIECES: q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); q[:, 2] += .30 * (1 - (q[:, 0] / 2.15) ** 2); o.data.vertices.foreach_set('co', q.ravel())
@asset('borne-boule', 'eau', "poteau de fer vert à boule, au bout d'un garde-corps", 512)
def _(): tour('borne', [(0, 0), (.07, 0, 'v'), (.072, .02), (.050, .05), (.046, .10), (.046, .92), (.058, .94, 'v'), (.058, .98), (.034, 1.0), (.030, 1.02), (.068, 1.05), (.078, 1.09), (.066, 1.135), (0, 1.16)], peint(VERT, 1.0), n=32)
@asset('lavoir', 'eau', 'le vieux lavoir : piliers de pierre, toit moussu, dalles à savonner ; ouvert côté canal (-y)', 4096)
def _():
    p = pierre((.50, .455, .37), (.31, .275, .215)); L_ = 6.4; P = 2.8; te = terre('brune'); b = bois('gris'); an = math.atan(.62); planche('sol', (L_, P, .20), pierre((.34, .31, .255), (.20, .18, .14)), (0, P / 2, -.08), ar=.02, jeu=.006, coupes=20)
    for x in (-L_ / 2 + .22, -L_ / 6 + .02, L_ / 6 - .02, L_ / 2 - .22): planche('pilier', (1.72, .36, .36), p, (x, .18, 1.10), (0, PI / 2, 0), .045, .008, seg=3); planche('base', (.46, .46, .26), p, (x, .20, .13), ar=.03, jeu=.006); planche('chapiteau', (.48, .48, .16), p, (x, .20, 2.03), ar=.045, jeu=.004, seg=3)
    planche('muret', (L_, .38, .34), p, (0, -.02, -.02), ar=.05, jeu=.010, coupes=26, seg=3); _mur(L_, 3.6, P - .02, 0, pierre((.40, .355, .28), (.22, .195, .155)), -1, .20); planche('fond', (L_, .16, 3.6), uni('mortier', (.24, .21, .165), .95), (0, P + .10, 1.8), ar=.01); [contour('cote', [(0, 0), (P, 0), (P, 3.7), (0, 3.7 - P * .62 + .1)], .20, crepi((.55, .48, .37), .9), (s * (L_ / 2 - .10), .62, 0), (0, 0, PI / 2)) for s in ()]
    planche('sabliere', (L_ + .1, .24, .24), b, (0, .20, 2.23), ar=.014, jeu=.010, coupes=26); l = (P + .75) / math.cos(an); v = np.array([0, math.cos(an), math.sin(an)]); e = np.array([-L_ / 2 - .20, -.48, 2.23 - .30]); u = np.array([1.0, 0, 0]); z = np.cross(u, v); n = 14; xs = (np.arange(n) + .5) * (L_ + .4) / n; blocs('chevrons', e + u * xs[:, None] + v * l / 2 + z * .10, (l + .08, .08, .11), b, axes(np.tile(v, (n, 1)), np.tile(z, (n, 1))), ch=.006, bas=True, jeu=.004); m = 26; t = (np.arange(m) + .5) * l / m; blocs('voliges', e + u * (L_ + .4) / 2 + v * t[:, None] + z * .167, (L_ + .4, l / m - .008, .022), bois('fonce'), axes(np.tile(u, (m, 1)), np.tile(z, (m, 1))), bas=True); tuiles(e + z * .18, u, v, L_ + .4, l, te, w=.19, e=.135); g = A.R
    _mousse_sur([tuple(e + u * g.uniform(.1, L_ + .3) + v * g.beta(1.2, 2.4) * l + z * .235) for _k in range(60)], .06)
    planche('bassin', (L_ - 1.1, 1.0, .02), eau_(), (0, 1.30, .10), ar=.001, jeu=0, coupes=2, seg=1)
    for y in (.80, 1.80): planche('margelle', (L_ - 1.0, .26, .34), p, (0, y, .17), ar=.04, jeu=.008, coupes=24, seg=3)
    for x in (-1.7, -.5, .7, 1.9): planche('dalle', (.62, .50, .07), p, (x, .74, .37), (.22, 0, 0), .018, .004)


# ---------------------------------------------------------------- la rue
@asset('banc-public', 'rue', "le banc que la mairie a remis un peu plus loin : lames de bois, piétements de fonte")
def _():
    v = peint(VERT, .9); b = bois('chene', usure=1.5)
    for x in (-.72, .72):
        for q, r in ((courbe([(-.24, 0), (-.20, .10), (-.235, .30), (-.22, .42), (-.05, .435), (.16, .42)], 40), .022), (courbe([(.30, 0), (.22, .12), (.17, .30), (.17, .45), (.24, .66), (.31, .86)], 40), .022), (courbe([(-.20, .18), (-.04, .27), (.10, .20), (.21, .13)], 24), .015), (courbe([(-.225, .42), (-.26, .56), (-.18, .63), (.0, .63), (.20, .62)], 30), .018)): tube('fonte', [(x, y, z) for y, z in q], r, v, 10)
        for y in (-.24, .30): planche('pied', (.10, .07, .025), v, (x, y, .012), (0, 0, PI / 2), .006, 0)
    for i in range(5): planche('lame', (1.80, .072, .032), b, (0, -.195 + i * .083, .458 - .004 * i), (-.03, 0, 0), .008)
    for i, (y, z) in enumerate(((.215, .56), (.248, .655), (.278, .75), (.306, .845))): planche('dossier', (1.80, .078, .028), b, (0, y - .028, z), (PI / 2 - .30, 0, 0), .008)
    for x in (-.72, .72): [clou((x, -.195 + i * .083, .475), .007, mat=metal('fer')) for i in range(5)]
@asset('panneau-arpagnon', 'rue', "le panneau d'entrée de la ville", 1024)
def _():
    im = Image.new('RGB', (1200, 380), (238, 236, 228)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 1192, 372), 46, outline=(176, 22, 26), width=34); d.text((600, 194), 'ARPAGNON', font=F(170), fill=(18, 18, 20), anchor='mm'); q = 1.5; a = metal('acier', rouille=.3); planche('tole', (q, .022, q * 380 / 1200), a, (0, .012, 1.72), ar=.004, jeu=0); image_plane('face', q - .004, q * 380 / 1200 - .004, peinte('arpagnon', sauver(im, 'arpagnon'), .4, vieux=.5), (0, -.0008, 1.72)); [tube('mat', [(x, .055, 0), (x, .055, 1.98)], .030, a, 16) for x in (-.52, .52)]; [planche('bride', (.10, .05, .03), a, (x, .035, z), ar=.004, jeu=0) for x in (-.52, .52) for z in (1.58, 1.86)]
@asset('applique-lanterne', 'rue', 'lanterne de façade sur sa potence de fer (dos au mur, à y = 0)', 1024)
def _():
    fe = metal('fer', martele=.3); planche('platine', (.46, .10, .014), fe, (0, -.007, 0), (PI / 2, PI / 2, 0), .003, 0); tube('bras', courbe([(0, -.01, .16), (0, -.25, .18), (0, -.52, .17), (0, -.62, .13)], 30), .013, fe, 10); tube('volute', courbe([(0, -.01, -.16), (0, -.14, -.10), (0, -.30, .06), (0, -.40, .14), (0, -.47, .10), (0, -.43, .05), (0, -.39, .08)], 40), .009, fe, 8); deb = len(A.PIECES)
    tour('chapeau', [(.175, 0, 'v'), (.18, .012), (.11, .07), (.075, .10, 'v'), (.085, .105), (.05, .15), (.018, .17), (0, .20)], fe, n=6, lis=3, angle=25); tour('verre', [(.10, -.34), (.155, 0)], verre('verre-rue', (.98, .96, .90), .08), n=6, lis=1, angle=20); tour('fond', [(0, -.37), (.05, -.36), (.108, -.345, 'v'), (.108, -.33), (0, -.33)], fe, n=6, lis=2, angle=25)
    for i in range(6): a = i * TAU / 6; tube('arete', [(math.cos(a) * .102, math.sin(a) * .102, -.34), (math.cos(a) * .158, math.sin(a) * .158, 0)], .007, fe, 6)
    sphere('ampoule', .040, lueur('ampoule-rue', (1, .70, .36), 10), (0, 0, -.13), n=16); bouge(deb, (0, -.62, -.09))
@asset('caddie-ecossais', 'rue', 'caddie de marché en tissu écossais', 1024)
def _():
    a = metal('acier'); t = toile((.30, .045, .040), (.040, .055, .075), 16, cy=1); planche('sac', (.52, .33, .20), t, (0, 0, .43), (0, PI / 2, 0), .045, .010, coupes=14, seg=4); planche('rabat', (.35, .225, .03), t, (0, 0, .70), ar=.014, jeu=.006, seg=3); n = uni('plastique-noir', (.02, .02, .022), .4)
    for s in (-1, 1): tube('cadre', courbe([(s * .12, -.06, .10), (s * .12, .115, .10), (s * .12, .125, .5), (s * .12, .135, .82), (s * .11, .20, .97)], 40), .008, a, 10); tour('roue', [(.030, -.012), (.058, -.014), (.072, 0), (.058, .014), (.030, .012), (.018, .018), (0, .018)], n, (s * .185, .10, .073), (0, PI / 2, 0), 32, 3); tour('jante', [(0, -.014), (.045, -.013), (.045, .013), (0, .014)], uni('jante', (.62, .62, .60), .35), (s * .185, .10, .073), (0, PI / 2, 0), 24, 2)
    tube('essieu', [(-.19, .10, .073), (.19, .10, .073)], .006, a, 8); tube('poignee', courbe([(-.11, .20, .97), (-.08, .225, 1.0), (.08, .225, 1.0), (.11, .20, .97)], 20), .013, n, 12); tube('pied', courbe([(-.12, -.06, .10), (-.12, -.075, .02), (.12, -.075, .02), (.12, -.06, .10)], 30), .008, a, 10)
@asset('panier-osier', 'rue', "panier de marché en osier tressé", 1024)
def _():
    o = uni('osier', (.42, .25, .095), .6, .14, 60, .0012, c2=(.27, .145, .050)); n = 28; pr = lambda z: (.150 + .065 * (z / .22) ** .8, .100 + .045 * (z / .22) ** .8)
    for i in range(n): a = i * TAU / n; tube('montant', [(math.cos(a) * pr(z)[0], math.sin(a) * pr(z)[1], z + .008) for z in np.linspace(0, .22, 6)], .0032, o, 5)
    for j in range(26): z = .008 + j * .0083; a = np.arange(112) * TAU / 112; w = .0042 * np.cos(a * n / 2 + PI * j); rx, ry = pr(z); tube('brin', np.stack([np.cos(a) * (rx + w), np.sin(a) * (ry + w), np.full(112, z + .004)], 1), .0043, o, 5, True)
    rx, ry = pr(.22); [tube('bord', [(math.cos(a) * rx + .005 * math.cos(a * 18 + k), math.sin(a) * ry + .005 * math.cos(a * 18 + k), .232 + .006 * math.sin(a * 18 + k)) for a in np.arange(160) * TAU / 160], .0065, o, 6, True) for k in (0, 2.1, 4.2)]; tour('fond', [(0, .004), (1, .004), (1, .010), (0, .012)], o, n=40, lis=3, deforme=lambda v: v * [.150, .100, 1])
    for s in (-1, 1): [tube('anse', courbe([(-.10, s * .125, .20), (-.085, s * .105, .33), (0, s * .080, .385), (.085, s * .105, .33), (.10, s * .125, .20)], 50) + np.stack([.006 * np.cos(np.arange(50) * .7 + k), .006 * np.sin(np.arange(50) * .7 + k), 0 * np.arange(50)], 1), .0052, o, 6) for k in (0, PI)]
@asset('arbre', 'vegetation', 'tilleul de la place, 7 m', 2048)
def _():
    ec = N('ecorce'); z = ec.bruit(ec.rep((2.5, 26, 26)), 1, 6, .65); f = ec.bruit(ec.rep(), 9, 5, .6); ec = ec.fin(ec.mix(ec.seuil(f, .52, .70), ec.mix(z, (.050, .040, .030), (.185, .155, .120)), (.10, .115, .045)), .9, 0, ec.relief(z, .03, 1.0)); g = np.random.default_rng(5); bouts = []
    def br(p, d, r, l, k):
        q = [p]; n = 7
        for i in range(n): d = d + g.normal(0, .10 if k else .035, 3) + [0, 0, .035 * k]; d /= np.linalg.norm(d); q.append(q[-1] + d * l / n)
        tube('branche', q, np.linspace(r, r * .62, n + 1), ec, max(6, 16 - 3 * k), angle=70); q = np.array(q)
        if k >= 2: bouts.extend(q[2:])
        if k == 3: return
        for i in range((5, 4, 3)[k]): a = g.uniform(0, TAU); e = d * .75 + np.array([math.cos(a), math.sin(a), g.uniform(-.05, .5)]) * (1.0 if k == 0 else .8); br(q[-1 - (i % 3 if k else i % 2)], e / np.linalg.norm(e), r * .55, l * (.78 if k == 0 else .68), k + 1)
    br(np.zeros(3), np.array([0, 0, 1.0]), .19, 2.3, 0); [tube('racine', [(math.cos(a) * .10, math.sin(a) * .10, .30), (math.cos(a) * .22, math.sin(a) * .22, .07), (math.cos(a) * .36, math.sin(a) * .36, -.03)], [.10, .08, .03], ec, 8) for a in (.3, 1.6, 2.9, 4.1, 5.3)]
    B = np.array(bouts); P = B[g.integers(len(B), size=11000)] + g.normal(0, .23, (11000, 3)); D = (P - P.mean(0)) * [1, 1, .4] + g.normal(0, 1.0, P.shape) - [0, 0, .5]; feuillage('feuilles', P, D, g.uniform(.09, .15, len(P)), feuille((.115, .215, .035), (.045, .105, .018)), .85, .15)
@asset('lierre', 'vegetation', 'pan de lierre à plaquer sur un mur (dos à y = 0, 2 m de haut)', 1024)
def _():
    g = A.R; T = []
    for k in range(16):
        p = np.array([g.uniform(-.5, .5), -.012, 0.0]); q = [p]; a = PI / 2 + g.normal(0, .3)
        for i in range(int(g.integers(9, 22))): a += g.normal(0, .28); a = a * .85 + PI / 2 * .15; q.append(q[-1] + np.array([math.cos(a) * .10, 0, math.sin(a) * .10]))
        q = np.array(q); tube('tige', q, np.linspace(.008, .003, len(q)), bois('fonce'), 6); T.append(q)
    B = np.concatenate(T); n = 1500; P = B[g.integers(len(B), size=n)] + np.c_[g.normal(0, .065, n), -np.abs(g.normal(.03, .03, n)), g.normal(0, .06, n)]; feuillage('feuilles', P, np.c_[g.normal(0, .8, n), g.normal(-.35, .2, n), g.normal(-.7, .4, n)], g.uniform(.05, .10, n), feuille((.050, .125, .028), (.018, .055, .014)), .95, .2)


# ---------------------------------------------------------------- deux façades de plus, le dépôt, la fourgonnette
@asset('maison-rose', 'maisons', 'maison rose passé, volets bruns, deux lucarnes', 4096)
def _(): maison(7.4, (.60, .40, .31), (.17, .095, .055), 'rouge', xs=(-2.5, 0, 2.5), lucarnes=(-1.5, 1.5), chem=((0, 4),), bas=(('fenetre', -2.5), ('porte', 0), ('fenetre', 2.5)))
@asset('maison-grise', 'maisons', "maison étroite, toit d'ardoise, volets gris-bleu", 4096)
def _(): maison(4.8, (.52, .49, .43), (.29, .34, .38), 'ardoise', H1=3.3, H2=2.9, xs=(-1.2, 1.2), chem=((1.7, 3),), bas=(('porte', -1.2), ('fleurie', 1.1)))
@asset('depot-douzibuild', 'maisons', 'le garage Douzibuild, ancien dépôt communal : deux rideaux bordeaux, une gouttière qui n’a jamais tenu droit', 4096)
def _():
    W, H, P = 12.0, 4.3, 8.0; cr = crepi((.50, .46, .39), 1.0); t = TUFFEAU(); tr = [[(x - 1.7, .02), (x + 1.7, .02), (x + 1.7, 3.2), (x - 1.7, 3.2)] for x in (-3.4, 1.0)]; tr += [[(3.75, .02), (4.75, .02), (4.75, 2.15), (3.75, 2.15)]]; _monde(contour('facade', [(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], .34, cr, (0, .17, 0), trous=tr)); deb = len(A.PIECES); _porte(0, 1.0, 2.15, (.09, .10, .11)); bouge(deb, (4.25, 0, 0)); R_ = P / 2 * .5
    for s in (-1, 1): _monde(contour('pignon', [(.32, 0), (P - .28, 0), (P - .28, H), (P, H), (P / 2, H + R_ - .05), (.02, H), (.32, H)], .30, cr, (s * (W / 2 - .15), 0, 0), (0, 0, PI / 2)))
    _monde(planche('arriere', (W, .30, H), cr, (0, P - .15, H / 2), jeu=.004)); bo = peint(BORDEAUX, 1.0); fe = metal('fer', rouille=.5)
    for x, ouv in ((-3.4, 0), (1.0, .22)):      # le second rideau reste un peu levé
        zs = np.arange(ouv + .06, 3.2, .085); n = len(zs); blocs('lames', np.c_[np.full(n, x), np.full(n, .13), zs], (3.38, .082, .030), bo, axes(np.tile([1.0, 0, 0], (n, 1)), np.tile([0, -1.0, 0], (n, 1))), ch=.014, jeu=.001); planche('barre', (3.38, .06, .09), fe, (x, .12, ouv + .05), ar=.008); [planche('glissiere', (3.2, .10, .08), fe, (x + s * 1.68, .10, 1.6), (0, PI / 2, 0), .006, 0) for s in (-1, 1)]; planche('poignee', (.18, .05, .02), fe, (x, .075, ouv + .30), ar=.004, jeu=0); planche('linteau', (3.8, .10, .30), t, (x, -.01, 3.36), ar=.016, jeu=.005); planche('interieur', (3.4, .02, 1.0), uni('noir', (.008, .008, .009), .9), (x, .30, .5), ar=.001)
    planche('enseigne', (5.2, .07, .62), uni('tole-creme', (.62, .56, .42), .4, .12, 14, .0008, c2=(.45, .36, .24)), (-1.2, -.04, 3.84), ar=.010); texte('nom', 'DOUZIBUILD', .34, .03, bo, (-1.2, -.09, 3.665), ar=.004); so = [(-W / 2, -5.3), (-1.55, -.85), (2.85, 3.55), (4.95, W / 2)]; [planche('plinthe', (b - a, .07, .55), pierre((.36, .325, .27), (.21, .185, .15)), ((a + b) / 2, -.02, .27), ar=.014, jeu=.004, coupes=max(2, int((b - a) / .2))) for a, b in so]
    an = math.atan(.5); de = .45; l = (P / 2 + de) / math.cos(an); te = terre('brune')
    for s in (-1, 1): u = np.array([-s * 1.0, 0, 0]); v = np.array([0, -s * math.cos(an), math.sin(an)]); e = np.array([s * W / 2, P / 2 + s * (P / 2 + de), H - de * .5 + .03]); tuiles(e, u, v, W, l, te, w=.22, e=.16); zz = np.cross(u, v); blocs('volige', [e + u * W / 2 + v * l / 2 - zz * .04], (W - .02, l, .06), bois('fonce'), axes(u[None], zz[None]), bas=True)
    faitiere((-W / 2, P / 2, H + R_ + .05), (W / 2, P / 2, H + R_ + .05), te, .11, .36); z = zinc(); y = -de - .05; tube('gouttiere', courbe([(-W / 2, y, H - .30), (-2, y, H - .27), (2.5, y, H - .29), (4.6, y - .02, H - .36), (W / 2, y - .06, H - .52)], 60), .070, z, 14); [planche('collier', (.05, .16, .03), fe, (x, y + .06, H - .28), ar=.004, jeu=0) for x in (-5, -3, -1, 1, 3)]; tube('descente', courbe([(W / 2 - .12, y - .06, H - .52), (W / 2 - .12, -.10, H - .85), (W / 2 - .12, -.09, 2.0), (W / 2 - .10, -.09, .15)], 50), .045, z, 14)
def _vehicule(c, textes=()):
    """Une fourgonnette des années 2000. Le dessin (vitres, joints de portes, baguettes) est peint en vue de côté, de face et d'arrière, puis projeté sur la coque."""
    PX = 420; prof = np.array([(.06, .36), (.0, .56), (.03, .80), (.14, .93), (1.02, 1.10), (1.66, 1.72), (1.95, 1.81), (3.70, 1.83), (4.0, 1.76), (4.08, 1.05), (4.10, .56), (4.05, .34), (3.9, .27), (.22, .27)]); LX, HY, HZ_ = 4.10, .85, 1.83; roues = (.80, 3.26)
    def poly(x, z):
        d = np.full(len(x), 1e9); s = np.ones(len(x)); n = len(prof)
        for i in range(n): a, b = prof[i], prof[i - 1]; e = b - a; wx, wz = x - a[0], z - a[1]; t = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wx - e[0] * t) ** 2 + (wz - e[1] * t) ** 2); c1, c2, c3 = z >= a[1], z < b[1], e[0] * wz > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d)
    smax = lambda a, b, k: -smin(-a, -b, k)
    def coque(p):
        x, y, z = p.T; y = np.abs(y); w = HY - .115 * np.clip((z - .98) / .85, 0, 1) ** 1.2 - .02 * np.clip((.6 - z) / .4, 0, 1); d = poly(x, z) + .05; av = np.hypot(np.maximum(.42 - x, 0), np.maximum(y - (w - .42), 0)) - .42; d = smax(d, y - w + .03, .13); d = smax(d, np.where((x < .42) & (y > w - .42), av, -1.0), .06) - .035
        for r in roues: d = np.maximum(d, -np.maximum(np.hypot(x - r, z - .33) - .385, .56 - y))
        return d
    o = forme('coque', coque, (-.12, -.95, .15), (4.25, .95, 1.95), .026, None or uni('tmp', c), 26000, 50); me = o.data; W1, W2 = int(4.3 * PX), int(1.9 * PX); Hh = int(1.95 * PX); TW = 2 * W1 + 2 * W2; lin = lambda q: tuple(int(255 * (12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in q); co = Image.new('RGB', (TW, Hh), lin(c)); ma = Image.new('RGB', (TW, Hh), (72, 128, 0)); dc, dm = ImageDraw.Draw(co), ImageDraw.Draw(ma); S = lambda x, z: ((x + .1) * PX, (1.95 - z) * PX); Fr = lambda k: (lambda y, z: (W1 + k * W2 + (y + .95) * PX, (1.95 - z) * PX))
    def vitre(P): dc.polygon(P, fill=(14, 15, 17)); dm.polygon(P, fill=(90, 110, 0)); q = np.array(P); m = q.mean(0); P2 = [tuple(m + (np.array(p) - m) * (1 - 16 / max(20, np.linalg.norm(np.array(p) - m)))) for p in P]; dc.polygon(P2, fill=(22, 27, 32)); dm.polygon(P2, fill=(8, 122, 0))
    def trait(P, e=5): dc.line(P, fill=tuple(int(v * .32) for v in lin(c)), width=e, joint='curve'); dm.line(P, fill=(140, 40, 0), width=e, joint='curve')
    def noir(P): dc.polygon(P, fill=(30, 31, 33)); dm.polygon(P, fill=(150, 150, 0))
    T = lambda f, l: [f(*p) for p in l]; vitre(T(S, [(1.33, 1.17), (1.78, 1.62), (2.22, 1.64), (2.22, 1.17)])); trait(T(S, [(1.16, 1.12), (1.20, .52), (1.32, .40), (2.28, .40), (2.30, 1.70), (1.80, 1.70), (1.22, 1.13)])); trait(T(S, [(2.42, 1.70), (2.42, .42), (3.0, .42), (3.52, .80), (3.52, 1.70), (2.42, 1.70)]), 4); noir(T(S, [(1.18, .60), (2.86, .60), (2.86, .70), (1.18, .70)])); noir(T(S, [(1.2, .24), (2.86, .24), (2.86, .33), (1.2, .33)])); noir(T(S, [(2.05, .96), (2.22, .96), (2.22, 1.01), (2.05, 1.01)])); trait(T(S, [(3.45, 1.14), (3.97, 1.14)]), 5); trait(T(S, [(3.97, .60), (3.97, 1.14)]), 4)
    a, b = Fr(0), Fr(1); vitre(T(a, [(-.61, 1.14), (.61, 1.14), (.53, 1.66), (-.53, 1.66)])); trait(T(a, [(-.44, .84), (.44, .84)]), 5); noir(T(a, [(-.34, .66), (.34, .66), (.30, .78), (-.30, .78)])); None; [vitre(T(b, [(s * .07, 1.12), (s * .66, 1.12), (s * .60, 1.62), (s * .07, 1.62)])) for s in (-1, 1)]; trait(T(b, [(0, .44), (0, 1.76)]), 6); trait(T(b, [(-.70, .46), (-.72, 1.05), (-.62, 1.74), (.62, 1.74), (.72, 1.05), (.70, .46), (-.70, .46)]), 5); noir(T(b, [(.05, .92), (.26, .92), (.26, .98), (.05, .98)]))
    X2 = W1 + 2 * W2; cote2 = co.crop((0, 0, W1, Hh)).transpose(Image.FLIP_LEFT_RIGHT); d2 = ImageDraw.Draw(cote2); ma.paste(ma.crop((0, 0, W1, Hh)), (X2, 0))
    for t, taille, x, z in textes: f = F(int(taille * PX * 1.4)); a_ = S(x, z); dc.text(a_, t, font=f, fill=(112, 16, 30), anchor='mm'); d2.text((W1 - a_[0], a_[1]), t, font=f, fill=(112, 16, 30), anchor='mm')
    co.paste(cote2.transpose(Image.FLIP_LEFT_RIGHT), (X2, 0))      # l'autre flanc : même dessin, texte dans le bon sens
    n = len(me.polygons); no = np.empty(n * 3, np.float32); me.polygons.foreach_get('normal', no); no = no.reshape(-1, 3); ce = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3); cote = np.abs(no[:, 1]) > .62; av = ~cote & (ce[:, 0] < 1.72); ar = ~cote & (ce[:, 0] > 3.9) & (no[:, 0] > .5); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); li = np.empty(n * 3, np.int32); me.loops.foreach_get('vertex_index', li); q = v[li]; f = np.repeat(np.arange(n), 3); uv = np.full((n * 3, 2), .5); uv[:] = np.array(S(2.62, .95)) / [TW, Hh]
    k = cote[f]; uv[k] = np.c_[((q[k, 0] + .1) * PX + X2 * (no[f[k], 1] > 0)) / TW, (1.95 - q[k, 2]) * PX / Hh]; k = av[f] & (no[f, 0] < -.25); uv[k] = np.c_[(W1 + (q[k, 1] + .95) * PX) / TW, (1.95 - q[k, 2]) * PX / Hh]; k = ar[f]; uv[k] = np.c_[(W1 + W2 + (q[k, 1] + .95) * PX) / TW, (1.95 - q[k, 2]) * PX / Hh]; uv[:, 1] = 1 - uv[:, 1]; u = me.uv_layers.new(name='image'); u.data.foreach_set('uv', uv.astype(np.float32).ravel())
    m = N('carrosserie'); U = m.n('ShaderNodeUVMap', uv_map='image').outputs[0]; im = []
    for nom, i_ in (('van-c', co), ('van-m', ma)): t = m.n('ShaderNodeTexImage', {0: U}); t.image = bpy.data.images.load(sauver(i_, nom + str(len(textes)))); t.extension = 'EXTEND'; im.append(t)
    im[1].image.colorspace_settings.name = 'Non-Color'; se = m.n('ShaderNodeSeparateColor', {0: im[1].outputs[0]}); p = m.rep(); z = m.bruit(p, 3.2, 6, .65); s3 = m.n('ShaderNodeSeparateXYZ', {0: p}); sale = m.math('MULTIPLY', m.math('SUBTRACT', 1.0, m.seuil(m.math('MULTIPLY_ADD', z, .5, s3.outputs[2]), .45, 1.05)), .55); col = m.mix(sale, im[0].outputs[0], (.115, .095, .070)); _rep(o, lambda r: r) if False else None; o.data.attributes['repere'].data.foreach_set('vector', v.ravel()); mt = m.fin(col, m.math('ADD', se.outputs[0], m.math('MULTIPLY', sale, .45)), 0, m.relief(se.outputs[1], .010, .8)); me.materials.clear(); me.materials.append(mt)
    pl = uni('plastique', (.028, .029, .031), .55, .1, 90, .0008); ch = metal('acier'); pn = uni('pneu', (.018, .018, .019), .8, .1, 80, .002); ja = uni('enjoliveur', (.50, .51, .52), .30, .1, 30, .0004)
    for x0, sx in ((-.02, -1), (4.10, 1)): y = np.linspace(-1, 1, 21); tube('parechoc', np.c_[x0 - sx * .30 * np.abs(y) ** 5 + sx * .01, y * .84, np.full(21, .47)], 1, pl, section=[(math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .055, math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * .115) for a in np.arange(20) * TAU / 20], angle=60)
    for x in roues:
        for s in (-1, 1): deb = len(A.PIECES); tour('pneu', [(.205, -.085), (.225, -.098, 'v'), (.275, -.102), (.312, -.088), (.322, -.055), (.324, .055), (.312, .088), (.275, .102), (.225, .098, 'v'), (.205, .085)], pn, n=56, lis=3, fil=False); tour('jante', [(0, .062), (.05, .064), (.06, .050), (.13, .040), (.17, .062), (.208, .088, 'v'), (.214, .080), (.200, -.08), (0, -.08)], ja, n=56, lis=4, fil=False); blocs('trous', [(math.cos(a) * .125, math.sin(a) * .125, .046) for a in np.arange(9) * TAU / 9], (.052, .030, .016), pl, axes(np.array([(math.cos(a), math.sin(a), 0) for a in np.arange(9) * TAU / 9]), np.tile([0, 0, 1.0], (9, 1))), ch=.004); bouge(deb, (0, 0, 0), (-s * PI / 2, 0, 0)); bouge(deb, (x, s * .745, .324)); tour('passage', [(.40, .16), (.40, .24), (0, .24)], pl, (x, s * .80, .33), (s * PI / 2, 0, 0), 32, 2)
    ph = uni('phare', (.62, .66, .68), .06, .04, 40, .0008); rg = uni('feu', (.42, .010, .012), .10, .05, 60, .0010); og = uni('cligno', (.75, .26, .02), .12)
    for s in (-1, 1):
        sphere('phare', 1, ph, (.085, s * .585, .775), (0, .10, s * -.20), 30, lambda v: np.sign(v) * np.abs(v) ** .55 * [.085, .170, .098]); tour('reflecteur', [(0, 0), (.03, .004), (.062, .010), (.066, .012), (.060, .014)], ch, (.000, s * .585, .775), (0, -PI / 2, s * -.20), 24, 3); sphere('cligno', 1, og, (.165, s * .755, .775), (0, 0, s * -.75), 20, lambda v: np.sign(v) * np.abs(v) ** .55 * [.050, .070, .092]); planche('feu', (.50, .10, .11), rg, (4.045, s * .775, 1.03), (0, PI / 2, 0), .030, .002, seg=4); planche('feu2', (.10, .104, .114), og, (4.047, s * .775, 1.10), (0, PI / 2, 0), .020, 0, seg=3)
        sphere('retro', 1, pl, (1.30, s * .99, 1.20), n=20, deforme=lambda v: np.sign(v) * np.abs(v) ** .75 * [.060, .095, .085]); planche('bras', (.16, .05, .045), pl, (1.33, s * .87, 1.16), (0, 0, PI / 2), .012, 0); planche('miroir', (.15, .13, .004), ch, (1.363, s * .99, 1.205), (0, PI / 2, 0), .001, 0); tube('essuie', [(.98 + .03, s * .05 + .28, 1.105), (1.30, s * .05 - .10, 1.415)], .008, pl, 6)
    pq = Image.new('RGB', (520, 112), (232, 232, 224)); d = ImageDraw.Draw(pq); d.rectangle((0, 0, 519, 111), outline=(20, 20, 20), width=5); d.text((260, 58), '2003 PRK 40', font=F(78), fill=(16, 16, 18), anchor='mm'); pm = peinte('plaque', sauver(pq, 'plaque-van'), .35, vieux=.2); image_plane('plaque', .52, .112, pm, (-.092, 0, .46), (0, 0, -PI / 2)); image_plane('plaque', .52, .112, pm, (4.172, 0, .47), (0, 0, PI / 2)); planche('dessous', (3.7, 1.2, .10), pl, (2.05, 0, .30), ar=.02)
    bouge(0, (0, 0, 0), (0, 0, PI / 2)); bouge(0, (0, -2.05, 0))      # l'avant vers -y
@asset('fourgonnette', 'vehicules', 'fourgonnette grise des années 2000, un peu crottée', 4096)
def _(): _vehicule((.33, .34, .345))
@asset('fourgonnette-boucherie', 'vehicules', "la fourgonnette blanche du boucher d'Arpagnon", 4096)
def _(): _vehicule((.70, .69, .65), (('BOUCHERIE', .130, 2.985, 1.48), ('ARPAGNON', .100, 2.985, 1.30)))
