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
S.pose('lampe-sodium', 7.6, -.9, 24.3, ech=1.4); lampe(S(7.4, -1.4, 24.0), 700); [lampe(S(x, .2, z), 34, (1, .46, .16)) for x in (1.6, 5) for z in (21.0, 24.3)]; tuyau('rouille', S(0, -.4, 25.2), S(8.2, -.4, 25.2), S(8.2, -.4, 18.6)); [S.pose('support-tuyaux', x, 0, 24.6) for x in (1, 5)]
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
r, h = bloc(10.4, 66, 0, 'Dp qp', 'pp pp', gauche='pp pp', ex=.9); lampe((12.4, 64.6, 4.6), 260, (1, .72, .36)); P('lampe-sodium', (12.2, 66, 4.6))
# le bâtiment rose, la maison aux tuiles et les convoyeurs inclinés
r, h = bloc(11.4, 62.5, 7, 'd p d p', 'pp pp pp pp', gauche='pp pp pp pp', ex=1.15); [r.pose('toit-de-tole', 2.3, j * 2.9 - .3, 21.1 + j * .83, ech=(1.2, 1, 1)) for j in range(2)]
r, h = bloc(17.7, 62.5, 0, 'pf fp pp df pp pp', 'pf pp fp pp pp pp', gauche='pp ' * 6, ex=.86, ez=.88); [r.pose('toit-de-tole', 1.7 + i * 3.5, j * 2.9 - .3, 18.6 + j * .83, ech=(.9, 1, 1)) for i in range(2) for j in range(2)]; tuyau('inox', r(3.4, -.3, 8), r(3.4, -.3, 16.8), r(6.6, -.3, 16.8))
for i in range(3): a = math.radians(13); o = P('galerie-inclinee', (22.8 - i * 5.96 * math.cos(a), 56.0, 7.6 + i * 5.96 * math.sin(a)), ech=(1, 1, 1)); o.rotation_euler = (0, math.radians(11), math.radians(180))
for i in range(2): o = P('galerie-inclinee', (22.6 - i * 5.55, 60.0, 8.8 + i * 2.2)); o.rotation_euler = (0, math.radians(2.4), math.radians(180))
for x, z in ((10.8, 10.2), (16.2, 9.0), (21.5, 7.8)): [P('charpente', (x, 56.6, z - 3.5 * k), ech=(.45, 1, 1)) for k in range(1, 4) if z - 3.5 * k > -3.6]
# ================================================================ à droite : les cuves éclairées au sodium
for x, y, z, e in ((13.9, 44.0, 0, 1.36), (18.2, 44.6, 0, 1.36), (13.4, 48.6, 1.6, 1.36), (17.4, 49.0, 1.6, 1.36)): P('cuve-moyenne', (x, y, z), lacet=g.uniform(0, 360), ech=(1.12, 1.12, e))
for x, y in ((13.9, 44.0), (18.2, 44.6)): P('passerelle-ronde', (x, y, 6.9), ech=(1.18, 1.18, 1))
V_ = Repere(12.4, 46.4); garde(V_, 0, 8, 0, 9.9); garde(V_, 0, 8, 0, 8.2); [V_.pose('charpente', 2 + 4 * i, 0, 8.2 - 3.5 * k) for i in range(2) for k in range(1, 3)]
for x, y, z in ((16.2, 45.2, 11.2), (17.7, 43.6, 9.7), (12.6, 46.3, 11.0)): P('lampe-sodium', (x, y, z)); lampe((x, y - .7, z - .25), 430)
lampe((16.0, 42.4, 6.6), 330); lampe((11.9, 45.6, 6.0), 120)
tuyau('inox', (12.0, 43.2, 1.2), (12.0, 43.2, 10.8), (20.4, 43.2, 10.8), (20.4, 43.2, .5), ech=1.0); tuyau('calorifuge', (15.9, 46.9, .5), (15.9, 46.9, 10.6), (21.8, 46.9, 10.6), (21.8, 57.2, 10.6), ech=.7); tuyau('rouille', (12.2, 47.6, 9.4), (21.0, 47.6, 9.4), (21.0, 47.6, 1), ech=.8)
r, h = bloc(16.0, 57.0, 0, 'ppvp qppd pppp', 'pp pp pp'); garde(r, 0, 16, 1.2, 10.6); [P(n, r(x, y, 10.5), ech=e, lacet=l) for n, x, y, e, l in (('cuve-couchee', 5.2, 4.4, 1, 10), ('cuve-a-chapeau', 9.0, 3.6, .9, 0), ('cuve-a-chapeau', 11.8, 4.2, .9, 60), ('citerne-sur-pieds', 14.4, 5.0, .8, 0), ('tremie-houblon', 2.0, 5.0, 1, 0))]; [(P('lampe-sodium', r(x, 1.4, 14.2)), lampe(r(x, .7, 13.9), 260)) for x in (4, 10.6)]; tuyau('calorifuge', r(0, -.5, 7.6), r(16, -.5, 7.6), ech=.8); tuyau('rouille', r(0, -.4, 6.6), r(16, -.4, 6.6), ech=.7); tuyau('inox', r(1, 1.8, 11.4), r(15, 1.8, 11.4), ech=1.4)
for i in range(4): [P('bac-de-ramassage', (22.4 + 1.5 * j, 47 + i * 1.5, 1.2 * k), lacet=g.uniform(-6, 6)) for j in range(2) for k in range(1 + (i + j) % 3)]
r, h = bloc(21.0, 41.0, 0, 'pp p.'.replace('.', 'p'), 'pp pp', gauche='pd pp', prof=2, toit=True); P('cuve-a-chapeau', (24.6, 43.6, 7), ech=.95); garde(r, 0, 8, .6, 7.1)
# le mur au premier plan, à droite, et son chapeau de lichens
a = Repere(12.7, 33.2, 0, 90); [a.pose('facade-pleine', 2 + 4 * i, 0, z, lacet=180) for i in range(2) for z in (4.3, .8)]; [a.pose('parapet-lichens', 2 + 4 * i, .1, 8.05) for i in range(2)]; tuyau('calorifuge', a(0, -.55, 7.9), a(8, -.55, 7.9), ech=.8)
# ================================================================ la cheminée, la vapeur
P('cheminee-usine', (W(1070, 435, 80)[0], 80, 13.4), ech=(1.35, 1.35, 1.2)); bloc(16.2, 77, 0, 'pp pp pp pp', None, toit=True, prof=2, ez=.95); lampe((19.0, 76, 15.6), 700); [P('lampe-sodium', (18 + i * 1.8, 76.6, 15.6), ech=1.4) for i in range(2)]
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
# le relief : la vallée puis deux rangs de collines ; les parcelles sont des taches de Voronoï
def bruit(x, y, g_): r_ = np.random.default_rng(g_); return sum(np.sin(x * r_.normal(0, 1) + y * r_.normal(0, 1) + r_.uniform(0, 6)) for _ in range(9)) / 3
def relief(x, y): return -6 + 10 * bruit(x / 160, y / 160, 1) * np.clip((y - 150) / 500, 0, 1) + 26 * np.clip((y - 700) / 1500, 0, 1) ** 1.2 + 34 * np.clip((y - 2200) / 1600, 0, 1) + 9 * bruit(x / 420, y / 420, 2) * np.clip((y - 900) / 900, 0, 1)
ys = np.concatenate([np.linspace(88, 600, 70), np.geomspace(610, 5200, 110)]); n = 150; V, F = [], []
for i, y in enumerate(ys): x = np.linspace(-.75, .95, n) * y; V += list(zip(x, np.full(n, y), relief(x, np.full(n, y))))
F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ys) - 1) for j in range(n - 1)]; m = matiere('campagne', (.05, .09, .03), .95); t = m.node_tree; N, L = t.nodes, t.links; ge = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.0052, .0021, 0); mp.inputs['Rotation'].default_value = (0, 0, .2); L.new(ge.outputs['Position'], mp.inputs[0]); vo = N.new('ShaderNodeTexVoronoi'); vo.distance = 'CHEBYCHEV'; vo.inputs['Scale'].default_value = 1; L.new(mp.outputs[0], vo.inputs['Vector']); se = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], se.inputs[0]); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; e = cr.color_ramp.elements
for k, (p_, c_) in enumerate(((0, (.150, .180, .090)), (.22, (.095, .130, .060)), (.42, (.38, .31, .165)), (.58, (.175, .205, .105)), (.74, (.25, .20, .12)), (.86, (.115, .150, .070)))): q = e[k] if k < 2 else e.new(p_); q.position = p_; q.color = (*c_, 1)
L.new(se.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], N['Principled BSDF'].inputs['Base Color']); maille('campagne', V, F, m, True)
# les arbres lointains : trois boules de feuillage bosselées, posées par milliers en haies et en bois
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); ico = bpy.context.object; b0 = np.array([v.co for v in ico.data.vertices]); f0 = [tuple(p.vertices) for p in ico.data.polygons]; bpy.data.objects.remove(ico); feu = [matiere(f'feuillage{i}', c_, 1, tuple(x * 1.9 for x in c_), .7, .1) for i, c_ in enumerate(((.045, .075, .030), (.062, .092, .032), (.088, .092, .036)))]; ARB = []
for k in range(3):
    v_, f_ = [], []
    for j in range(7): a = R.normal(0, .42, 3) * [1, 1, .55] + [0, 0, .95]; s_ = R.uniform(.38, .62); q = b0 * s_ * (1 + .16 * np.sin(b0 @ R.normal(0, 7, 3) + 1)[:, None] + .13 * np.sin(b0 @ R.normal(0, 13, 3))[:, None]) + a; f_ += [tuple(x + len(v_) for x in p) for p in f0]; v_ += list(q)
    h_ = bpy.data.meshes.new('arbre lointain'); h_.from_pydata([tuple(x) for x in v_], [], f_); h_.materials.append(feu[k]); ARB.append(h_)
def arbre(x, y, s): o = bpy.data.objects.new('a', ARB[int(R.integers(3))]); sc.collection.objects.link(o); o.location = (x, y, float(relief(np.array([x]), np.array([y]))[0]) - .1 * s); o.scale = (s * R.uniform(.8, 1.15), s * R.uniform(.8, 1.15), s * R.uniform(.85, 1.3)); o.rotation_euler = (0, 0, R.uniform(0, 6))
for _ in range(34):      # les haies
    y = R.uniform(330, 2100); x = R.uniform(.02, .62) * y; a = R.normal(0, .25) + (pi / 2 if R.random() < .15 else 0); l = R.uniform(40, 260); n = int(l / 9); [arbre(x + math.cos(a) * l * t + R.normal(0, 1.5), y + math.sin(a) * l * t + R.normal(0, 1.5), R.uniform(3.5, 6.5)) for t in np.linspace(0, 1, n)]
for _ in range(9):      # les bois
    y = R.uniform(700, 3600); x = R.uniform(-.02, .66) * y; s_ = R.uniform(20, 70) * (y / 1200) ** .7; [arbre(x + R.normal(0, 2.2) * s_, y + R.normal(0, .5) * s_, R.uniform(6, 10) * (1 + y / 3500)) for _ in range(45)]
VI = ['maison-rose', 'maison-grise', 'maison-geraniums', 'maison-volets-bruns', 'maison-volets-sauge', 'maison-longue']
xe, _ = W(1222, 440, 262); P('eglise-village', (xe, 262, -5.5), lacet=38); 
for i in range(46):
    y = R.uniform(150, 420); x, _ = W(R.uniform(1075, 1500), 400, y)
    if abs(x - xe) < 14 and abs(y - 262) < 24: continue
    P(VI[int(R.integers(len(VI)))], (x, y, float(relief(np.array([x]), np.array([y]))[0]) - 3.2 * (y > 200)), lacet=R.uniform(0, 360), ech=(R.uniform(.9, 1.4), R.uniform(1, 1.4), R.uniform(.68, .86)))
for i in range(95): y = R.uniform(215, 620); x, _ = W(R.uniform(1060, 1520), 400, y); arbre(x, y, R.uniform(2.4, 4.6))
# ================================================================ le ciel bas d'un soir d'octobre, la brume, la vapeur
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); no = t.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.2; no.inputs['Detail'].default_value = 7; no.inputs['Distortion'].default_value = .5; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.5); t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], no.inputs['Vector']); ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .32; ra.color_ramp.elements[0].color = (.30, .35, .45, 1); ra.color_ramp.elements[1].position = .70; ra.color_ramp.elements[1].color = (.52, .57, .66, 1); t.links.new(no.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(os.environ.get('CIEL', .80))
def fumee(p, d, dens, c=(.80, .82, .86), e=2.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p); f = bpy.context.object; f.scale = d; m = bpy.data.materials.new('fumee'); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); ou = q.nodes.new('ShaderNodeOutputMaterial'); v = q.nodes.new('ShaderNodeVolumePrincipled'); q.links.new(v.outputs[0], ou.inputs[1]); v.inputs['Color'].default_value = (*c, 1); tc = q.nodes.new('ShaderNodeTexCoord'); n_ = q.nodes.new('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value = e; n_.inputs['Detail'].default_value = 4; n_.inputs['Distortion'].default_value = 1.1; q.links.new(tc.outputs['Object'], n_.inputs['Vector']); gr = q.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mp_ = q.nodes.new('ShaderNodeMapping'); mp_.inputs['Scale'].default_value = (2, 2, 2); q.links.new(tc.outputs['Object'], mp_.inputs[0]); q.links.new(mp_.outputs[0], gr.inputs[0]); mr = q.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .40; mr.inputs[2].default_value = .70; q.links.new(n_.outputs[0], mr.inputs[0]); a = None
    for s in (mr, gr): u = q.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; q.links.new(s.outputs[0], u.inputs[0]); u.inputs[1].default_value = dens if a is None else 1; a and q.links.new(a.outputs[0], u.inputs[1]); a = u
    q.links.new(a.outputs[0], v.inputs['Density']); u = q.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; u.inputs[1].default_value = .30; q.links.new(a.outputs[0], u.inputs[0]); q.links.new(u.outputs[0], v.inputs['Emission Strength']); v.inputs['Emission Color'].default_value = (.80, .86, .95, 1); f.data.materials.append(m)
if not os.environ.get('SEC') and not BO: fumee((17.0, 75, 21.5), (8, 5, 13), 5.0); fumee((18.6, 80, 32.0), (7, 5, 6), 5.0); fumee((14.8, 82, 35.0), (13, 6, 8), 2.6); fumee((21.6, 78, 18.0), (5, 4, 6), 3.0); fumee((9.8, 60, 17.5), (3.5, 3, 4), 2.0)
# la distance bleuit : un voile très léger, seulement au loin

# un reste de jour qui tombe du ciel, côté spectateur
l = bpy.data.lights.new('jour', 'SUN'); l.energy = float(os.environ.get('JOUR', .7)); l.angle = 1.6; l.color = (.86, .91, 1); o = bpy.data.objects.new('jour', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(42), 0, math.radians(-24))
