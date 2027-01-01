"""Choisit l'allègement de chaque pièce d'une scène : plus elle est posée souvent, moins elle a droit à de triangles.   python scene_liste.py <nom> <triangles affichés en tout> [px]"""
import json, sys, os, collections
W = '/tmp/loupe/scn/'; nom, but = sys.argv[1], float(sys.argv[2]); px = int((sys.argv[3:] or [1024])[0]); S = json.load(open(W + nom + '/scene.json')); P = S['pieces']; T = {e['nom']: e for e in json.load(open('/tmp/loupe/page/liste.json'))}; C = {e['nom']: e for e in json.load(open('/tmp/bibliotheque-3d/catalogue.json'))}
R = json.load(open(W + nom + '/reglages.json')) if os.path.exists(W + nom + '/reglages.json') else {}; k = collections.Counter(i[0] for i in S['inst']); tri = [4e4 if p == 'reste' else T.get(p.split('#')[0], C.get(p.split('#')[0]))[('tri' if p.split('#')[0] in T else 'triangles')] or 1e5 for p in P]
def garde(f): return [min(t, max(1400, f * t ** .6 / k[i] ** .75) ) for i, (p, t) in enumerate(zip(P, tri))]
a, b = 0, 1e6
for _ in range(50): m = (a + b) / 2; s = sum(g * k[i] for i, g in enumerate(garde(m))); a, b = (m, b) if s < but else (a, m)
L = []
for p, g in zip(P, garde(a)):
    if p == 'reste': L.append(dict(nom=p, fichier=W + nom + '/reste.glb', tri=R.get('reste', {}).get('tri', 40000), px=R.get('reste', {}).get('px', 2048))); continue
    n = p.split('#')[0]; f = f'/tmp/loupe/page/modeles/{n}.glb'; f = f if os.path.exists(f) else '/tmp/bibliotheque-3d/' + C[n]['fichier']; r = R.get(n, {}); L.append(dict(nom=p, fichier=f, tri=r.get('tri', round(g)), px=r.get('px', px if max(C[n].get('dimensions') or [9]) > 1.1 else px // 2), **({'loin': r.get('loin') or max(150, round(r.get('tri', g) * .16))} if (r.get('loin') or r.get('tri', g) > 900) and not r.get('seul') else {}), **({'bord': 1} if r.get('bord') else {}), **{x: r[x] for x in ('photo', 'rel', 'err', 'feuilles', 'errLoin', 'tout', 'seul', 'souple') if x in r}, **({'affaisse': S['variantes'][p]} if p in S['variantes'] else {})))
json.dump(L, open(W + nom + '/paquet.json', 'w'), indent=0); print(nom, sum(k.values()), 'posées,', round(sum(t * k[i] for i, t in enumerate(tri)) / 1e6, 1), 'M triangles en entier ->', round(sum(l['tri'] * k[i] for i, l in enumerate(L)) / 1e6, 2), 'M ;', round(sum(l['tri'] for l in L) / 1e3), 'k uniques')
if len(sys.argv) > 4: [print(l['nom'], k[i], round(tri[i]), l['tri']) for i, l in enumerate(L)]
