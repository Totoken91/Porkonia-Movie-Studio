"""Ajoute l'Arrière-Service à la page et au dépôt : copies légères, vignettes, points à voir, entrées de liste.json."""
import json, os, shutil, subprocess, sys, math, numpy as np
from concurrent.futures import ThreadPoolExecutor
P = '/tmp/loupe/page/'; D = '/tmp/loupe/arriere/'; F = '/tmp/loupe/final/'
T = [x.split('|') for x in '''guichet-zero|Le Guichet Zéro|Guichet
machine-a-jetons|Machine à jetons|Machine
machine-a-jetons-vide|Machine à jetons, levier baissé|Machine vide
pile-de-jetons|Pile de trois jetons|Trois jetons
jeton-de-consigne|Jeton de consigne|Jeton
comptoir-de-guichet|Tablette de guichet|Tablette
cloison-groins|Cloison à groins|Cloison
cloison-groins-humide|Cloison à groins, coulures|Cloison humide
cloison-groins-courte|Cloison à groins, 1 m|Cloison 1 m
cloison-groins-bout|Bout de cloison à groins|Bout de cloison
cloison-groins-angle|Angle de cloison à groins|Angle
cloison-groins-passage|Cloison à groins, passage|Passage
pilier-groins|Pilier à groins|Pilier
faux-plafond|Faux plafond|Plafond
faux-plafond-taches|Faux plafond taché d’eau|Plafond taché
faux-plafond-vide-neon|Faux plafond, case pour néon|Plafond à case
dalle-blanche|Dalle de plafond, la blanche|Dalle blanche
dalle-jaunie|Dalle de plafond, la jaunie|Dalle jaunie
dalle-coin-mouille|Dalle de plafond, le coin mouillé|Dalle mouillée
neon-allume|Néon encastré allumé|Néon allumé
neon-eteint|Néon encastré éteint|Néon éteint
neon-ouvert|Néon sans diffuseur|Néon ouvert
moquette|Moquette de bureau|Moquette
moquette-humide|Moquette humide|Moquette humide
moquette-trempee|Moquette trempée|Moquette trempée'''.split('\n')]
DESSOUS = ('faux', 'dalle', 'neon')
def points(glb, bas):
    import bpy, studio as S; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); o, _ = S.charger(glb); S.nettoyer(o); a, b = S.boite(o); c = (a + b) / 2; t = (b - a).length; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); g = np.random.default_rng(5); pres = max(.09, min(.16 * t, .7)); C = []; sg = -1 if bas else 1
    for _ in range(500):
        la, el = g.uniform(-.75, .75), sg * g.uniform(.12, .75); d = Vector((math.sin(la) * math.cos(el), -math.cos(la) * math.cos(el), math.sin(el))); r = c + Vector([g.uniform(-.47, .47) * (b - a)[j] for j in range(3)]); ok, p, n, *_ = sc.ray_cast(dg, r + d * t * 2, -d)
        if not ok or n.dot(d) < .3: continue
        x = Vector((d.y, -d.x, 0)).normalized(); y = d.cross(x); N, Z, vide = [], [], 0
        for i in range(-3, 4):
            for j in range(-2, 3):
                ok, q, m, *_ = sc.ray_cast(dg, p + d * pres, (x * i * .09 + y * j * .09 - d).normalized())
                if ok: N.append(m[:]); Z.append(max(-1, min(1, (q - p).dot(d) / pres)))
                else: vide += 1
        if vide > 10 or max(Z) > .55: continue
        C.append((float(np.std(N, 0).sum() + 1.2 * np.std(Z)) - vide * .02, p.copy(), la, el))
    C.sort(key=lambda v: -v[0]); R = []
    for s, p, la, el in C:
        if all((p - q[0]).length > t * .16 for q in R): R.append((p, la, el))
        if len(R) == 4: break
    return [dict(p=[round(v, 4) for v in p], d=round(pres * 1.25, 4), l=round(math.degrees(la)), h=round(math.degrees(el))) for p, la, el in R]
def un(n):
    f = json.load(open(f'{D}fiches/{n}.json')); s = D + f['fichier']; q = F + f['fichier']; os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy2(s, q); shutil.copy2(f'{D}fiches/{n}.json', F + 'fiches/')
    subprocess.run(['node', ICI + '/alleger.mjs', s, P + f'modeles/{n}.glb', '4096', '2048'], check=True, stdout=subprocess.DEVNULL); return n
if __name__ == '__main__':
    L = [e for e in json.load(open(P + 'liste.json')) if e['groupe'] != 'Arrière-Service']
    with ThreadPoolExecutor(3) as X: list(X.map(un, [n for n, *_ in T if not os.path.exists(P + f'modeles/{n}.glb') or os.path.getmtime(P + f'modeles/{n}.glb') < os.path.getmtime(D + f'arriere-service/{n}.glb')]))
    for n, t, c in T:
        f = json.load(open(f'{D}fiches/{n}.json')); bas = n.startswith(DESSOUS); e = dict(nom=n, titre=t, court=c, groupe='Arrière-Service', quoi=f['quoi'], tri=f['triangles'], taille=f['dimensions'], points=points(D + f['fichier'], bas))
        v = [28, -38] if bas else {'cloison-groins-angle': [-38, 14], 'moquette': [28, 42], 'moquette-humide': [28, 42], 'moquette-trempee': [28, 42]}.get(n)
        if v: e['vue'] = v
        L.append(e)
    json.dump(L, open(P + 'liste.json', 'w'), ensure_ascii=False); print(len(L), 'pièces')
