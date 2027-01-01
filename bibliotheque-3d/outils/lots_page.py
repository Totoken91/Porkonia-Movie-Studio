"""Ce qui reste à envoyer sur la page, par lots de 58 Mo : python lots_page.py objets|arpagnon|monuments [ok]   (tient le compte dans /tmp/envoye.json)"""
import os, json, hashlib, sys
Q = sys.argv[1]; P = f'/tmp/loupe/page-{Q}/'; J = f'/tmp/envoye-{Q}.json'; E = json.load(open(J)) if os.path.exists(J) else {}; h = lambda f: hashlib.md5(open(P + f, 'rb').read()).hexdigest()
if len(sys.argv) > 2: E.update(json.load(open('/tmp/lot-'+Q+'.json'))); json.dump(E, open(J, 'w'))
L = json.load(open(P + 'liste.json')); F = []
A_REFAIRE = set(open('/tmp/lots/liste').read().split()) - set(open('/tmp/lots/liste.pris').read().split())
for e in L:
    if e['nom'] in A_REFAIRE: continue
    F += [f'modeles/{e["nom"]}.glb']; F.append(f'vues/{e["nom"]}.jpg')
R = [f for f in F if os.path.exists(P + f) and E.get(f) != h(f)]; lot, t = [], 0
for f in ([g for g in R if '.glb' in g] or R):
    s = os.path.getsize(P + f)
    if t + s > 60e6: continue
    lot.append(f); t += s
json.dump({f: h(f) for f in lot}, open('/tmp/lot-'+Q+'.json', 'w')); print(len(R), 'fichiers restants ;', round(t / 1e6), 'Mo'); print(json.dumps([{'as': f, 'path': os.path.realpath(P + f)} for f in lot]))
