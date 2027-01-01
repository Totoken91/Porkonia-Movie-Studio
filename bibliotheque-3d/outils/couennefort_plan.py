# Le plan de Couennefort : lu par couennefort_vue.py (P, Pm, tuyau, bloc, mur, Repere, W, lampe, nappe viennent de là).
# ================================================================ la grande tour et le mur de gauche
XT, YT = -13.7, 50.5
r, h = bloc(XT, YT, 0, 'fq fp Fp dq fp Fq dp fp Fp fq pp dp pp', 'pf pf fp dF pf fd pp fF pf pp fp pp pp', gauche='pp ' * 12 + 'pp')
[P('hublot-etanche', (XT + 6.2, YT - .1, z)) for z in (13.2,)]
XG = -13.9; G = Repere(XG, 24.5, 0, 90)      # le long mur qui file vers la tour : x le long du mur, y vers la gauche
mur(G, 'pppqpdp ddpdppp', 0); mur(G, 'pqpppdp', 14); mur(G, 'pppqppp', 21)
for i in range(7): G.pose('bandeau-beton', i * 4 + 2, 0, 13.85); G.pose('bandeau-beton', i * 4 + 2, 0, 24.45); G.pose('bandeau-beton', i * 4 + 2, 0, 17.35)
# le séchoir aux porcs, puis le quai aux casiers rouges
for i in range(7):
    if i > 2: G.pose('facade-loggia', i * 4 + 2, 0, 17.5); G.pose('rail-de-porcs', i * 4 + 2, .95, 19.95, lacet=0); lampe(G(i * 4 + 2, .9, 19.7), 60, (1, .62, .28))
    else: G.pose('facade-verriere', i * 4 + 2, 0, 17.5)
    if i > 3:
        G.pose('facade-loggia', i * 4 + 2, 0, 9.5, ech=(1, 1, 1.25)); lampe(G(i * 4 + 2, .8, 12.9), 90, (1, .46, .16))
        for a in (-1.0, .2, 1.25): G.pose('bac-de-ramassage' if a < 1 else 'pile-de-caisses', i * 4 + 2 + a, 1.05, 10.2, lacet=g.uniform(-8, 8), ech=.95)
# la longue galerie vitrée allumée, sur sa charpente
for i in range(7):
    G.pose('galerie-vitree', i * 4 + 2, -1.9, 24.9, ech=(1, 1, 1.12)); lampe(G(i * 4 + 2, -.9, 27.0), 55, (1, .74, .34)); G.pose('charpente', i * 4 + 2, -1.7, 21.4, ech=(1, 1, 1)) if i % 2 else None
    if i % 2 == 0: G.pose('citerne-sur-pieds' if i == 40 else 'extracteur-toit', i * 4 + 1, 2.4, 27.9)
tuyau('calorifuge', G(3, -2.2, 6), G(3, -2.2, 24.2), G(27, -2.2, 24.2)); tuyau('rouille', G(6, -.45, 20.95), G(27.5, -.45, 20.95)); tuyau('inox', G(6, -.35, 21.5), G(27, -.35, 21.5)); tuyau('calorifuge', G(9, -.8, 14.2), G(26.2, -.8, 14.2), G(26.2, -.8, 9.0)); tuyau('inox', G(9, -.45, 13.4), G(27.2, -.45, 13.4), G(27.2, -.45, 5))
# au-dessus : le bâtiment en retrait, ses séchoirs ouverts, sa galerie
H = Repere(XG - 4.4, 24.5, 0, 90); mur(H, 'pdfpdpd LLLvdpp', 27.6)
for i in range(7): H.pose('corniche-beton', i * 4 + 2, 0, 34.6); G.pose('toit-plat', i * 4 + 2, 2.2, 27.75)
for i in range(3): H.pose('rail-de-porcs', i * 4 + 2, .95, 30.05); lampe(H(i * 4 + 2, .9, 29.8), 90, (1, .52, .2))
for i in range(5): H.pose('charpente', i * 4 + 14, -1.3, 27.7, ech=(1, .9, 1)) if i < 3 else None; H.pose('auvent-tole', i * 3 + 13, 0, 31.2)
tuyau('calorifuge', H(16, -1.6, 27.8), H(16, -1.6, 31.6), H(27, -1.6, 31.6)); tuyau('rouille', H(1, -.6, 31.4), H(12, -.6, 31.4), H(12, -.6, 27.8)); garde(H, 0, 28, -.75, 31.05)
# le bloc qui avance, avec sa grande baie noire
r, h = bloc(-20.6, 34.2, 0, 'pf pf dp pp pp pp', 'pd qp pp dp pp', ex=.98); tuyau('inox', r(7.9, -.2, 4), r(7.9, -.2, 20.4)); r.pose('bandeau-beton', 6, 0, 14)
# ================================================================ le cœur : la cuve de garde géante dans sa cage d'acier
K = Repere(-5.6, 58); mur(K, 'ppq dpp ppp ppd Fpp ppp ppp', 0)
XC, YC = -2.05, 53.6
P('cuve-garde-geante', (XC, YC, 15.9), lacet=20)
for z in (8.4, 11.9, 15.4, 18.9, 22.4, 25.9):
    for y in (YC - 2.9, YC + 2.7): [P('charpente', (XC + a, y, z - 3.5), ech=(.86, 1, 1)) for a in ((-1.75, 1.75) if z < 16 or y > YC else ())]
    [P('charpente', (XC + a, YC, z - 3.5), lacet=90, ech=(1.4, 1, 1)) for a in (-3.5, 3.5)] if z != 18.9 else None
Q_ = Repere(XC - 3.5, YC)
for z in (15.55, 26.2): garde(Q_, 0, 7, -3.3, z); garde(Repere(XC + 3.9, YC - 3, 0, 90), 0, 6, 0, z); garde(Repere(XC - 3.9, YC - 3, 0, 90), 0, 6, 0, z)
garde(Q_, 0, 9, -3.5, 11.9); garde(Q_, -8, 9, -3.6, 8.4)
for z in (15.38,): P('bandeau-beton', (XC, YC - 1.2, z - .25), ech=(1.8, 5, 1))
for x, f, k in ((-3.45, 'calorifuge', 1.0), (-2.75, 'calorifuge', .72), (-2.25, 'inox', 1.3)): tuyau(f, (XC + x, YC - 2.75, 9.2), (XC + x, YC - 2.75, 26.9), (XC + x, YC + 1.0, 26.9), ech=k)
tuyau('inox', (XC + .2, YC - 2.6, 16.6), (XC + 2.9, YC - 2.6, 16.6), (XC + 2.9, YC - 2.6, 9.5), ech=1.2); tuyau('inox', (XC - 2.0, YC - 2.7, 16.0), (XC + 2.5, YC - 2.7, 16.0), (XC + 2.5, YC - 2.7, 17.7), ech=1.1); tuyau('rouille', (XC + 3.2, YC - 2.8, 19.2), (XC + 3.2, YC - 2.8, 8.6), ech=.8)
P('vanne-a-volant', (XC + 1.2, YC - 2.7, 16.0), ech=1.1); lampe((XC, YC - 2.0, 14.8), 90); lampe((XC + 3.2, YC + 1, 22), 150); lampe((XC - 1, YC, 10.6), 90, (1, .7, .35))
[P('tube-fluorescent', (XC + a, YC - 2.0, 15.0)) for a in (-1.6, 1.6)]
# le séchoir perché, la terrasse aux garde-corps et la grande gaine de béton
r, h = bloc(XC - 2.0, 56.4, 24.5, 'p L p', 'p f p', gauche='p p p'); r.pose('rail-de-porcs', 2, .8, 30.45); r.pose('rail-de-porcs', 2, 1.5, 30.45); lampe(r(2, .5, 30.2), 32, (1, .55, .22)); garde(Repere(r(0).x, 56.3), 0, 4, 0, 35.1); [r.pose('bandeau-beton', 2, .1, z) for z in (27.8, 34.8)]
tuyau('rouille', r(-1.2, -.3, 25), r(-1.2, -.3, 33.4), r(-1.2, 3, 33.4)); tuyau('inox', r(1, .5, 35), r(1, .5, 37.4), r(3.4, .5, 37.4), r(3.4, .5, 35)); P('extracteur-toit', r(2, 2, 35))
bloc(2.35, 57.2, 0, 'p ' * 11, 'p ' * 11, gauche='p ' * 11, ex=.44, prof=1, toit=False); P('bandeau-beton', (3.23, 58.9, 38.4), ech=(.46, 7, .6))
r, h = bloc(-13.7, 58.6, 28, 'ppp ppp', 'pp pp'); garde(Repere(-5, 58.4), 0, 4, 0, 35.1)
# derrière : le grand bâtiment aux petites fenêtres et son voisin
r, h = bloc(3.6, 67, 1, 'fp vq dF pf qp pp pp pp pp pp', 'pp fp pp pp pp pp pp pp pp pp'); [r.pose('toit-de-tole', i * 4 + 2, j * 2.9 - .2, 36.3 + j * .83) for i in range(2) for j in range(2)]; tuyau('rouille', r(7.7, -.4, 20), r(7.7, -.4, 37.5)); tuyau('inox', r(4.1, -.25, 18), r(4.1, -.25, 34)); garde(r, 0, 8, -.7, 25.3)
bloc(11.7, 71, 1, 'p p p p p p p p', 'pp pp pp pp pp pp pp pp')
# ================================================================ le deuxième séchoir, ouvert sur le vide, lampes au sodium
S = Repere(3.6, 58.6)
for i in range(2):
    for k, z in enumerate((14.6, 18.1, 21.6)): S.pose('charpente', i * 4 + 2, 0, z); S.pose('charpente', i * 4 + 2, 3.6, z); S.pose('charpente', 8, 1.8, z, lacet=90) if i else None
    for y in (.5, 1.5, 2.5): S.pose('rail-de-porcs', i * 4 + 2 - .6, y, 21.45); S.pose('rail-de-porcs', i * 4 + 2 + .9, y + .5, 21.45); S.pose('rail-de-porcs', i * 4 + 2 - .2, y, 24.85)
    S.pose('toit-de-tole', i * 4 + 2, -.6, 24.95, ech=(1, 1.7, 1)); mur(S, 'p' if 0 else 'pp', 14.6, y=4.2); S.pose('auvent-tole', i * 3 + 1.6, 0, 25.0)
garde(S, 0, 8, -.6, 18.2); garde(S, 0, 8, -.6, 21.8); S.pose('bac-de-ramassage', 6.4, .3, 18.25, ech=1); [S.pose('toit-plat', i * 4 + 2, 2, 18.0) for i in range(2)]
S.pose('lampe-sodium', 7.6, -.9, 24.3, ech=1.4); feu(S(7.5, -1.5, 24.0), 760); [lampe(S(x, .2, z), 34, (1, .46, .16)) for x in (1.6, 5) for z in (21.0, 24.3)]; tuyau('rouille', S(0, -.4, 25.2), S(8.2, -.4, 25.2), S(8.2, -.4, 18.6)); [S.pose('support-tuyaux', x, 0, 24.6) for x in (1, 5)]
# les gros tuyaux en U
for i, x in enumerate((2.15, 3.0, 3.85)): tuyau('calorifuge', (x, 50.2 + i * .1, 8.6), (x, 50.2 + i * .1, 21.6 + .1 * i), (x, 55.6, 21.6 + .1 * i), (x, 55.6, 17), ech=1.15)
# ================================================================ le monte-charge
M = Repere(2.55, 46.2); mur(M, 'pq qp pp pq pp', 0, ex=.76, ez=1.06); mur(Repere(2.55 + 6.08, 46.2, 0, 90), 'pp qp pp dp pp', 0, 1, 1.06); mur(Repere(2.55, 54.2, 0, -90), 'pp pq pp pp pp', 0, 1, 1.06); hM = 18.55
for i in range(2):
    for j in range(2): M.pose('toit-plat', 1.52 + i * 3.04, 2 + 4 * j, hM, ech=(.76, 1, 1))
    M.pose('corniche-beton', 1.52 + i * 3.04, 0, hM, ech=(.76, 1, .5)); M.pose('corniche-beton', 6.08, 2 + 4 * i, hM, lacet=90, ech=(1, 1, .5)); M.pose('corniche-beton', 0, 2 + 4 * i, hM, lacet=-90, ech=(1, 1, .5))
for i in range(5): M.pose('monte-charge-rails', 4.45, -.06, 2.6 + i * 3.5)
for i in range(3): M.pose('monte-charge-rails', 1.15, -.06, .3 + i * 3.5, ech=(.85, 1, 1))
M.pose('monte-charge-treuil', 4.45, -.35, 15.6); M.pose('monte-charge-cabine', 4.45, -.25, 9.2); M.pose('monte-charge-treuil', 1.15, -.3, 9.6, ech=.85); M.pose('monte-charge-cabine', 1.15, -.25, .5, ech=.85); [M.pose('porc-suspendu', 4.45 + a, -1.05, 11.35, lacet=g.uniform(-25, 25)) for a in (-.52, 0, .52)]
tuyau('inox', (XC + 3.4, 50.9, 18.6), (XC + 3.4, 45.8, 18.6), (9.35, 45.8, 18.6), (9.35, 45.8, 1.0), ech=1.5); tuyau('inox', (XC + 3.0, 51.2, 19.2), (XC + 3.0, 46.6, 19.2), (9.0, 46.6, 19.2), (9.0, 52, 19.2), ech=1.3); lampe((9.5, 46, 13.3), 120); P('lampe-sodium', (8.7, 47.2, 13.4), lacet=90)
M.pose('echelle-crinoline', 6.12, 6.5, 14.6, lacet=90); [M.pose('escalier-metal', 7.0, 5.5, 3.5 * k, lacet=90 + 180 * (k % 2)) for k in range(3)]
# ================================================================ au pied : la cuve trapue rouillée, les petites cuves, les passerelles
P('cuve-trapue', (-1.65, 49.2, .6), lacet=-25); P('cuve-moyenne', (-2.45, 49.6, 5.6), lacet=15, ech=(1.0, 1.0, 1.12)); P('cuve-a-chapeau', (-10.6, 47.6, .8), lacet=30, ech=1.12); P('cuve-a-chapeau', (-7.2, 47.8, .4), lacet=200, ech=(1.36, 1.36, 1.14)); P('cuve-fermentation', (-13.0, 43.5, .3), ech=1.1)
F = Repere(-13.5, 45.9); garde(F, 0, 10, 0, 6.9); garde(F, 0, 9, 3.4, 8.9); garde(F, 0, 9, 3.9, 6.9)
tuyau('calorifuge', (-12.4, 49.2, 6.5), (-12.4, 49.2, 13.8), (-12.4, 51.5, 13.8), ech=1.0); tuyau('calorifuge', (-9.8, 49.3, 8.2), (-9.8, 49.3, 13.9), (-9.8, 51.5, 13.9), ech=1.1)
tuyau('calorifuge', (-13.6, 48.6, 8.0), (1.8, 48.6, 8.0), (1.8, 48.6, 3.0), ech=1.0); tuyau('inox', (-13.6, 48.0, 8.9), (-3.4, 48.0, 8.9), (-3.4, 48.0, 6.5), ech=1.4); tuyau('calorifuge', (-13.6, 49.3, 10.2), (-4.6, 49.3, 10.2), (-4.6, 52.6, 10.2), ech=.8); tuyau('rouille', (-13.6, 47.2, 7.6), (1.9, 47.2, 7.6), (1.9, 47.2, 1), ech=.7); tuyau('inox', (-9.4, 50.6, 11.1), (-9.4, 49.7, 11.1), (2.1, 49.7, 11.1), (2.1, 49.7, 5.2), ech=1.2); tuyau('inox', (-13, 45.2, 2.6), (-5.6, 45.2, 2.6), (-5.6, 45.2, .4), ech=1.2)
for x in (-11.5, -7.5): P('nappe-de-tuyaux', (x - 2, 50.0, 6.9)); lampe((x, 48.9, 10.8), 70, (1, .68, .32))
P('hublot-etanche', (-6.6, 50.3, 10.6), ech=1.4); lampe((-6.6, 49.7, 9.8), 110); P('pompe-a-biere', (-9.0, 45.3, .1), lacet=20, ech=1.3); P('pompe-a-biere', (-4.6, 44.6, .1), lacet=-60, ech=1.3); P('collecteur-robinets', (-11.8, 45.1, 1), ech=1.2); P('armoire-electrique', (-5.3, 45.1, .1)); P('tuyau-souple', (-8.2, 44.2, .05), ech=1.3)
for x, y in ((-6.6, 42.6), (-1.6, 41.4)):      # les abris à casiers, toits de tôle
    P('auvent-tole', (x, y + .7, 2.6), ech=(1.25, 1, 1)); P('auvent-tole', (x, y + .7, 2.6), lacet=180, ech=(1.25, 1, 1)); [P('pile-de-caisses', (x + a, y + b, .05), lacet=g.uniform(-6, 6)) for a in (-1.2, 0, 1.2) for b in (-.1, 1.3)]; [P('charpente', (x, y + b, 0), ech=(.92, .6, .74)) for b in (-.7, 2.0)]
garde(Repere(-14, 43.7), 0, 6, 0, 4.4); P('auvent-tole', (-11.6, 43.0, 4.4), lacet=8, ech=1.2); P('auvent-tole', (-14, 41.5, 3.6), lacet=60, ech=1.2)
# ================================================================ la ruelle aux casiers
for i in range(9):
    y = 44 + i * 2.05; P(g.choice(['pile-de-caisses', 'pile-de-caisses', 'palette-de-futs']), (12.9 + .1 * i + g.uniform(-.12, .12), y, 0), lacet=90 + g.uniform(-7, 7))
    if i > 1 or i == 0: P(g.choice(['bac-de-ramassage', 'pile-de-caisses', 'bac-de-ramassage']), (9.75 + g.uniform(-.1, .1), y + .4, 0), lacet=g.uniform(-7, 7)); i % 2 and P('bac-de-ramassage', (9.75 + g.uniform(-.1, .1), y + .4, 1.15), lacet=g.uniform(-9, 9))
[P('caisse-bleue', (11.75 + g.uniform(-.05, .05), 48.5 + j * .5, .01 + .26 * k), lacet=90 + g.uniform(-4, 4)) for j in range(7) for k in range(2 + j % 3)]; P('diable-a-futs', (10.9, 51.5, 0), lacet=150); P('palette-de-futs', (8.0, 41.8, 0), lacet=20); P('fut-inox', (11.1, 47.3, 0)); P('fut-inox', (11.6, 47.0, 0)); P('caisse-bleue', (11.0, 53.2, 0), lacet=20); P('diable-a-futs', (10.9, 58, 0), lacet=30)
r, h = bloc(10.4, 66, 0, 'Dp qp', 'pp pp', gauche='pp pp', ex=.9); feu((12.4, 65.4, 4.6), 300, (1, .66, .32), .11); P('lampe-sodium', (12.2, 66, 4.6))
# le bâtiment rose, la maison aux tuiles et les convoyeurs inclinés
avant = set(bpy.data.objects); r, h = bloc(11.4, 62.5, 7, 'd p d p', 'pp pp pp pp', gauche='pp pp pp pp', ex=1.05); [r.pose('toit-de-tole', 2.1, j * 2.9 - .3, 21.1 + j * .83, ech=(1.2, 1, 1)) for j in range(2)]; rose = [o for o in bpy.data.objects if o not in avant]
r, h = bloc(17.1, 63.4, 0, 'eb ee ee xe ee ee', 'ew ee ee we ee ee', gauche='ee ' * 6, ex=.80, ez=.94, lacet=-14, toit=False); r.pose('toit-croupe-tole', 3.2, 4, h + .06, ech=(.80, 1, .52))      # le bâtiment crème et son toit à quatre pans
q = r(3.0, -1.7); a = bloc(q.x, q.y, 0, 'n n w e e', 'e e e e e', gauche='e e e e e', ex=.95, ez=.95, prof=1, lacet=-14)[0]; tuyau('calorifuge', a(-.45, -.3, 5.2), a(-.45, -.3, 15.6), ech=.5); tuyau('calorifuge', a(-1.0, .9, 5.2), a(-1.0, .9, 14.6), ech=.42); tuyau('rouille', r(2.2, -.12, 4), r(2.2, -.12, 19.4), ech=.5)
tole = []
for i in range(3): a = math.radians(13); o = P('galerie-inclinee', (22.8 - i * 5.96 * math.cos(a), 56.0, 7.6 + i * 5.96 * math.sin(a)), ech=(1, 1, 1)); o.rotation_euler = (0, math.radians(11), math.radians(180)); tole.append(o)
for i in range(2): o = P('galerie-inclinee', (22.6 - i * 5.55, 60.0, 8.8 + i * 2.2)); o.rotation_euler = (0, math.radians(2.4), math.radians(180)); tole.append(o)
for x, z in ((10.8, 10.2), (16.2, 9.0), (21.5, 7.8)): [P('charpente', (x, 56.6, z - 3.5 * k), ech=(.45, 1, 1)) for k in range(1, 4) if z - 3.5 * k > -3.6]
# ================================================================ à droite : les cuves éclairées au sodium
for px, y, z, e in ((1175, 44.0, 0, 1.36), (1304, 44.6, 0, 1.33), (1160, 48.9, 1.7, 1.36), (1272, 49.4, 1.7, 1.36), (1147, 53.6, 3.0, 1.36), (1246, 54, 3.0, 1.36)): P('cuve-moyenne', (W(px, 900, y)[0], y, z), lacet=g.uniform(0, 360), ech=(1.10, 1.10, e))
bacs = []; fer = []      # les passerelles de fer noirci, au-dessus des cuves
for px, py, y in ((1203, 846, 46.6), (1284, 846, 46.6), (1168, 792, 50.6), (1240, 792, 50.6), (1158, 742, 54.4), (1232, 742, 54.4)): x, z = W(px, py, y); fer.append(P('passerelle-ronde', (x, y, z - .7)))
for px, py, y in ((1175, 848, 46.2), (1270, 795, 50.4)): x, z = W(px, py, y); P('charpente', (x + .9, y, z - 3.4), ech=(.9, 1, 1)); P('charpente', (x + .9, y, z - 6.9), ech=(.9, 1, 1))
for px, py, y, w_ in ((1267, 762, 48.2, 1100), (1301, 819, 44.8, 900)): x, z = W(px, py, y); P('lampe-sodium', (x, y, z), ech=1.6); feu((x, y - .9, z - .25), w_ * 1.3)
for p, w_ in (((17.4, 42.4, 9.2), 600), ((12.3, 46.2, 9.0), 420), ((16.6, 46.8, 5.0), 600)): lampe(p, w_, SODIUM)
tuyau('inox', (12.0, 43.2, .5), (12.0, 43.2, 7.4), ech=.8); 
r, h = bloc(16.0, 57.0, 0, 'eexe wewe eeee', 'ee ee ee'); garde(r, 0, 16, .9, 10.6)
for px, py, y, e in ((1387, 692, 59.4, 1.12), (1310, 690, 60.5, .8)): x, z = W(px, py, y); P('cuve-moyenne', (x, y, 10.5), ech=(e, e, .60)); P('passerelle-ronde', (x, y, 10.5 + 5.9 * .6 - 1.35), ech=(e * .84, e * .84, .9))
P('cuve-moyenne', (r(13.2, 2.2, 0).x, 59.2, 7.6), ech=(1.2, 1.2, .62)); [P('pile-de-caisses', r(x, 1.9, 10.55), lacet=g.uniform(-8, 8)) for x in (6.4, 7.6, 9.0)]; tuyau('inox', r(5.4, 1.5, 11.0), r(5.4, 1.5, 13.0), r(15.5, 1.5, 13.0), ech=.9)
for px, py, y in ((1285, 587, 62.0), (1316, 609, 58.6), (1290, 619, 58.4)): x, z = W(px, py, y); P('lampe-sodium', (x, y, z)); feu((x, y - .7, z - .2), 420, (1, .66, .32), .11)
tuyau('rouille', r(0, -.4, 5.4), r(16, -.4, 5.4), ech=.7)
q0, q1 = Vector((20.6, 55.6, 9.9)), Vector((31.5, 54.6, 6.6)); d_ = q1 - q0      # le chemin de tuyaux qui descend vers la droite
for k, f_ in enumerate(('inox', 'rouille', 'inox', 'calorifuge')): [Pm(f'tuyau-{f_}-long', q0 + d_ * (i / 4) + Vector((0, .32 * k, 0)), d_, (0, 0, 1), (d_.length / 12, .8 if k < 3 else .45, .8 if k < 3 else .45)) for i in range(4)]
x, _ = W(1452, 1000, 38.0); P('cuve-moyenne', (x, 38.6, 0), ech=(1.02, 1.02, 1.14)); fer.append(P('passerelle-ronde', (x, 38.6, 5.5)))
bloc(23.0, 46.0, 0, 'ee ee', 'ee ee', gauche='ee ee', prof=2); [bacs.append(P(n_, (24.0 + 1.45 * j, 46.9 + 1.5 * i, 7.05 + .76 * k), lacet=g.uniform(-5, 5))) for i in range(3) for j in range(4) for k, n_ in enumerate(('bac-de-ramassage',) * (3 - (i + j) % 2))]
# le mur au premier plan, à droite, et son chapeau de lichens
a = Repere(12.7, 33.2, 0, 90); [a.pose('facade-pleine', 2 + 4 * i, 0, z, lacet=180) for i in range(2) for z in (4.3, .8)]; [a.pose('parapet-lichens', 2 + 4 * i, .1, 8.05) for i in range(2)]; tuyau('calorifuge', a(0, -.55, 7.9), a(8, -.55, 7.9), ech=.8)
# ================================================================ la cheminée, la vapeur
chem = P('cheminee-usine', (W(1067, 435, 80)[0], 80, 13.4), ech=(1.05, 1.05, 1.27)); bloc(16.2, 80, 0, 'pp pp pp pp', None, toit=True, prof=2, ez=.95)
for z in (8.2, 11.7, 15.2): garde(Repere(W(1060, 440, 70)[0], 70.4), 0, 2.3, 0, z + 3.45); P('charpente', (W(1080, 440, 70)[0], 70.6, z), ech=(.52, 1, 1)); P('charpente', (W(1080, 440, 70)[0], 72.4, z), ech=(.52, 1, 1))      # la tourelle au pied de la cheminée, éclairée comme en plein jour
for px, py in ((1063, 440), (1094, 440), (1078, 441)): x, z = W(px, py, 70.0); P('lampe-sodium', (x, 70.0, z), ech=1.8); feu((x, 69.4, z - .35), 260, r=.15)
for px, py, w_ in ((1063, 446, 700), (1094, 446, 700), (1078, 500, 420), (1078, 540, 260)): x, z = W(px, py, 70.0); lampe((x, 71.2, z), w_ * 1.0, SODIUM)
# ================================================================ le toit d'où l'on regarde
A_, B_ = Vector((-2.12, 3.95)), Vector((-.30, 1.24)); d = (B_ - A_).normalized(); n = Vector((d.y, -d.x)); la = math.degrees(math.atan2(d.y, d.x))
for i in (-1, 0, 1): q = A_ + d * (1.6 + 4 * i) + n * .31; P('parapet-lichens', (q.x, q.y, 27.2 + .012), lacet=la, ech=(1, 1, 1))
q = A_ + d * 1.6 + n * 1.2; boite('toit', (q.x, q.y, 26.7), (14, 1.3, .1), la)
# ================================================================ le sol, le village, la campagne
def matiere(nom, c, rug=.9, c2=None, ech=1.0, spec=.3):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = spec
    if c2: q = t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = ech; q.inputs['Detail'].default_value = 8; o = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(o.outputs['Position'], q.inputs['Vector']); x = t.nodes.new('ShaderNodeValToRGB'); x.color_ramp.elements[0].position = .38; x.color_ramp.elements[1].position = .62; x.color_ramp.elements[0].color = (*c, 1); x.color_ramp.elements[1].color = (*c2, 1); t.links.new(q.outputs[0], x.inputs[0]); t.links.new(x.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*c, 1)
    return m
def maille(nom, v, f, m, lisse=False): h_ = bpy.data.meshes.new(nom); h_.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); h_.materials.append(m); lisse and h_.polygons.foreach_set('use_smooth', [True] * len(h_.polygons)); o = bpy.data.objects.new(nom, h_); sc.collection.objects.link(o); return o
maille('cour', [(-40, 20, 0), (45, 20, 0), (45, 90, 0), (-40, 90, 0)], [(0, 1, 2, 3)], matiere('bitume', (.040, .039, .038), .38, (.085, .078, .068), .9, .5))
exec(open(os.path.join(ICI, 'couennefort_campagne.py'), encoding='utf-8').read())
# ================================================================ le ciel bas d'un soir d'octobre, la brume, la vapeur
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 7; no.inputs['Distortion'].default_value = .5; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.5); t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .32; ra.color_ramp.elements[0].color = (.215, .285, .47, 1); ra.color_ramp.elements[1].position = .70; ra.color_ramp.elements[1].color = (.38, .465, .69, 1); t.links.new(no.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0]); lp = t.nodes.new('ShaderNodeLightPath'); mu = t.nodes.new('ShaderNodeMapRange'); mu.name = 'force'; mu.inputs[3].default_value = float(os.environ.get('CIEL', .62)); mu.inputs[4].default_value = 1.12; t.links.new(lp.outputs['Is Camera Ray'], mu.inputs[0]); t.links.new(mu.outputs[0], bg.inputs[1])
def fumee(p, d, dens, c=(.80, .82, .86), e=2.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p); f = bpy.context.object; f.scale = d; m = bpy.data.materials.new('fumee'); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); ou = q.nodes.new('ShaderNodeOutputMaterial'); v = q.nodes.new('ShaderNodeVolumePrincipled'); q.links.new(v.outputs[0], ou.inputs[1]); v.inputs['Color'].default_value = (*c, 1); tc = q.nodes.new('ShaderNodeTexCoord'); n_ = q.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = e; n_.inputs['Detail'].default_value = 4; n_.inputs['Distortion'].default_value = 1.1; q.links.new(tc.outputs['Object'], n_.inputs['Vector']); gr = q.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mp_ = q.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (2, 2, 2); q.links.new(tc.outputs['Object'], mp_.inputs[0]); q.links.new(mp_.outputs[0], gr.inputs[0]); mr = q.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .40; mr.inputs[2].default_value = .70; q.links.new(n_.outputs[0], mr.inputs[0]); a = None
    for s in (mr, gr): u = q.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; q.links.new(s.outputs[0], u.inputs[0]); u.inputs[1].default_value = dens if a is None else 1; a and q.links.new(a.outputs[0], u.inputs[1]); a = u
    q.links.new(a.outputs[0], v.inputs['Density']); u = q.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = .30; q.links.new(a.outputs[0], u.inputs[0]); q.links.new(u.outputs[0], v.inputs['Emission Strength']); v.inputs['Emission Color'].default_value = (.80, .86, .95, 1); f.data.materials.append(m)
if not os.environ.get('SEC') and not BO:      # le panache de la cheminée, puis la vapeur des cuiseurs, devant le bloc gris et derrière le bâtiment rose
    for px, py, y, d, k, e_ in ((1064, 226, 80, (2.6, 2.6, 2.6), 5, 1.4), (1050, 205, 80, (4.6, 3, 3.2), 2.6, 1.5), (1026, 184, 80, (6.5, 4, 4.2), 1.3, 1.5), (994, 158, 80, (8.5, 5, 6), .75, 1.4), (950, 130, 80, (11, 5, 7), .4, 1.3),
        (1035, 415, 68, (5.5, 4, 5), 5.5, 2.0), (1000, 385, 67.5, (6.5, 4, 7), 4.2, 1.9), (1030, 345, 68, (5.5, 4, 7), 3.0, 1.8), (985, 320, 67.5, (7, 4, 8), 2.6, 1.7), (1015, 285, 68, (7, 4, 7), 1.3, 1.6), (960, 285, 67.5, (6, 4, 8), 1.6, 1.6), (1105, 415, 74, (5, 4, 4.5), 1.6, 2.0)): x, z = W(px, py, y); fumee((x, y, z), d, k, e=e_)
# un reste de jour qui tombe du ciel, côté spectateur
l = bpy.data.lights.new('jour', 'SUN'); l.energy = float(os.environ.get('JOUR', .5)); l.angle = 1.6; l.color = (.86, .91, 1); o = bpy.data.objects.new('jour', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(42), 0, math.radians(-24))

TEINTES = [(rose, (1.32, 1.02, .90)), (fer, (.34, .27, .23)), (tole, (.44, .60, .80)), ([chem], (.30, .33, .38)), (bacs, (.34, .32, .33))]      # le bâtiment rose, le fer noirci des passerelles
