"""Fabrique les personnages : python personnages.py dossier_sortie numéro/total   (chaque processus en prend une part)"""
import sys, os, json, numpy as np, maille as M, blend as L
F = np.float32
CZA = ['citoyen-beret', 'citoyenne-pois', 'citoyen-salopette', 'notable-haut-de-forme', 'citoyen-court', 'enfant-1', 'garde-kepi', 'cuisinier-toque', 'citoyenne-longs-cheveux', 'serveur-canotier', 'citoyen-tablier', 'enfant-2']
JEUNE = ['bombers-noir', 'robe-fluo', 'tshirt-jaune', 'satin-violet', 'lunettes-rouge', 'tshirt-turquoise', 'robe-electrique', 'veste-jean', 'robe-violette', 'satin-argent', 'treillis-afro', 'robe-soleil']
RB = ['kevin-ranga', 'ranga-rose', 'ranga-bleu-ciel', 'ranga-canard', 'ranga-violet', 'ranga-rouge', 'ranga-nacre']
CLV = ['hiver-chapka', 'hiver-robe-bleue', 'hiver-bonnet-vert', 'hiver-moustache', 'hiver-enfant', 'hiver-beret-gris', 'crete-rose', 'hiver-grande-chapka', 'robe-rayee-violette', 'sportif-bandeau']
CORPS = ['compact', 'grosse-tete', 'boule-a-tuyaux', 'bedaine', 'armoire', 'mini', 'poire', 'teckel']
# (nom, table, numéro) ; tables du pont : 0 CZA, 1 CZC, 2 RBZ, 3 CLZ, 4 CLV ; 5 : les corps du Danseur
LISTE = [(n, 0, i) for i, n in enumerate(CZA)] + [('fetard-' + n, 1, 12 + i) for i, n in enumerate(JEUNE)] + [(n, 2, i) for i, n in enumerate(RB)] + [('dj-viteau', 3, 0), ('chanteuse', 3, 1), ('danseur-canotier', 3, 2), ('gobelin-rouge', 3, 5), ('gobelin-ocre', 3, 6), ('gobelin-bleu', 3, 7)] + [(n, 4, i) for i, n in enumerate(CLV)] + [('martin-plaisir', 5, -1)] + [('corps-' + n, 5, i) for i, n in enumerate(CORPS)]
PEAU = [(0.92, 0.37, 0.38), (0.95, 0.70, 0.68), (0.42, 0.23, 0.14), (0.93, 0.42, 0.44), (0.92, 0.37, 0.38), (0.96, 0.80, 0.72), (0.60, 0.29, 0.21), (0.82, 0.50, 0.50)]


def faire(nom, tab, i, dos, res=2048):
    L.vider(); d = tab == 5
    if d:
        a = lambda c: M.ptr(np.array(c, F)); M.C.pont_dn(i, a(PEAU[i]), a((0.15, 0.155, 0.175)), a((0.15, 0.075, 0.035)), 0)
    else: M.C.pont_cz(tab, i, int(tab == 2))
    inf = np.empty(5, F); M.C.pont_info(M.ptr(inf)); s = float(inf[0]); arm, rep = L.squelette(nom, s); bo = (-1.2, -0.03, -0.75, 1.2, 2.85, 0.75) if d else (-0.80, -0.03, -0.62, 0.80, 1.90, 0.62); bo = np.array(bo) * s; bo[1] = -0.03
    if d: M.C.pont_bottines(1); o, v, f, _ = L.modele(nom + '_bottines', (bo[0], -0.03, bo[2]), (bo[3], 0.35 * s, bo[5]), 0.004 * s, 2600, 512); L.pieds(o, arm, v); M.C.pont_bottines(2)
    o, v, f, T = L.modele(nom + '_corps', bo[:3], bo[3:], 0.0056 * s if not d else 0.0068 * s, 18000, res); L.peau(o, arm, v, f); L.visage(nom, arm, d); t = lambda n: np.arange(n + 1) / n; act = []
    def mv(*a): act.append(dict(nom=a[0], images=len(a[3]))); L.mouvement(arm, rep, *a)
    if d:
        mv('attente', 11, 0, t(100)); mv('danse', 10, 0, np.arange(0, 32.001, 1 / (0.6602 * 25)))      # la danse de 32 temps de Martin Plaisir, au tempo du clip
    else:
        mv('attente', 0, i % 5, t(100)); mv('marche', 1, 0, t(25)); mv('salut', 2, 0, t(75)); mv('garde_a_vous', 3, 0, t(60)); mv('trinque', 4, 0, t(60)); mv('danse', 5, i % 8, t(66))
        if tab == 2: mv('ranga_style', 12, i, np.arange(0, 32.001, 1 / (0.6602 * 25)))
    L.repos(arm); arm['porkonia'] = nom; p = f'{dos}/personnages/{nom}.glb'; ko = L.exporter(p)
    return dict(nom=nom, categorie='personnages', fichier=f'personnages/{nom}.glb', triangles=len(f), hauteur=round(float(v[:, 1].max()), 2), octets=ko, actions=act, visage=['regard_gauche', 'regard_droite', 'regard_haut', 'regard_bas', 'mi_clos', 'fermes', 'contents'] + ([] if d else ['parle', 'ouverte', 'rond']))


if __name__ == '__main__':
    dos = sys.argv[1]; k, n = map(int, sys.argv[2].split('/')); os.makedirs(dos + '/fiches', exist_ok=True); seuls = sys.argv[3:]
    for j, (nom, tab, i) in enumerate(x for x in LISTE if not seuls or x[0] in seuls):
        if j % n != k: continue
        fi = faire(nom, tab, i, dos); json.dump(fi, open(f'{dos}/fiches/{nom}.json', 'w'), ensure_ascii=False); print('FAIT', nom, fi['triangles'], fi['hauteur'], round(fi['octets'] / 1e6, 2), flush=True)
