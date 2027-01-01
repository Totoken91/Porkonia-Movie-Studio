"""L'allègement de chaque pièce pour la ville entière : des façades à dix triangles au loin, et le reste d'autant plus léger qu'il revient souvent.
python ville_liste.py noms          -> les pièces à photographier, pour imposteur.py
python ville_liste.py <triangles proches> [absent]   -> paquet-1.json, paquet-2.json (absent : laisse de côté les pièces pas encore cuites)"""
import json, sys, os, collections, glob
W = '/tmp/loupe/scn/ville/'; B = '/tmp/bibliotheque-3d/'; S = json.load(open(W + 'scene.json')); C = {f['nom']: f for f in (json.load(open(p)) for p in glob.glob(B + 'fiches/*.json'))}; R = json.load(open(W + 'reglages.json'))
PAN = {'toit-zinc-pan', 'toit-tuiles-pan'}; DESSUS = {'toit-plat', 'sol-de-quai', 'sol-de-cave', 'sol-carrele'}; FACE = ('facade-', 'crepi-', 'brique-', 'enduit-')
def mode(n): return 'pan' if n in PAN else 'dessus' if n in DESSUS else 'face' if n.startswith(FACE) or n == 'mur-de-soutenement' else None
k = collections.Counter(S['pieces'][i[0]].split('#')[0] for i in S['inst']); P = [p for p in S['pieces'] if k[p.split('#')[0]]]
if sys.argv[1] == 'noms': print(' '.join(f'{n}:{mode(n)}' for n in sorted({p.split('#')[0] for p in P}) if mode(n) and n in C)); sys.exit()
f = float(sys.argv[1]); L = []; manque = []
for p in P:
    n = p.split('#')[0]
    if p == 'reste': L.append((R['reste'].get('tri', 3e5) / 20, dict(nom=p, fichier=W + 'reste.glb', tri=300000, px=4096, seul_=1))); continue
    if n not in C or not os.path.exists(B + C[n]['fichier']): manque.append(n); continue
    t = C[n]['triangles']; r = {x: v for x, v in R.get(n, {}).items() if x in ('feuilles', 'tout', 'errLoin', 'seul', 'err', 'bord')}; d = C[n].get('dimensions') or [9]; g = max(d); md = mode(n)
    tri = min(t, 9000 if md else max(900, min(16000, f * t ** .5 / k[n] ** .35))); q = dict(nom=p, fichier=B + C[n]['fichier'], tri=R.get(n, {}).get('tri', round(tri)) if 'feuilles' in r or 'seul' in r else round(tri), px=(768 if md else 1024) if g > 2.2 else 512, rel=.5, **r)
    if md: q['photo'] = '/tmp/loin/loin.glb'; q.pop('seul', 0)
    elif 'seul' in r: q['loin'] = 3500
    else: q['loin'] = R.get(n, {}).get('loin') if 'feuilles' in r else max(60, min(round(tri * .25), round(9000 / k[n] ** .5)))
    if 'errLoin' not in q and not md: q['errLoin'] = [.01, .03, .08, .2]
    if k[n] > 100 and not md and 'feuilles' not in r: q['loin'] = min(q['loin'], 220); q['errLoin'] = [.02, .06, .15, .35]
    if p in S['variantes']: q['affaisse'] = S['variantes'][p]
    L.append((q['tri'] * k[n], q))
if manque and 'absent' not in sys.argv: sys.exit('pas encore cuites : ' + ' '.join(manque))
Q = [q for _, q in L]; M = len(Q) // 2 + 8; ph = [q for q in Q if 'photo' in q]; au = [q for q in Q if 'photo' not in q]; A = (ph + au)[:M], (ph + au)[M:]
for i, a in enumerate(A): json.dump(a, open(W + f'paquet-{i + 1}.json', 'w'), indent=0)
print(len(Q), 'pièces ; photos', len(ph), '; au loin', round(sum((q.get('loin') or (10 if 'photo' in q else q['tri'])) * k[q['nom'].split('#')[0]] for q in Q) / 1e6, 2), 'M ; manquent', len(manque))
