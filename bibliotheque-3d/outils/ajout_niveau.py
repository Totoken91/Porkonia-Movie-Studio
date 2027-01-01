"""Ajoute les pièces d'un niveau de l'Arrière-Service à la page et au dépôt (après serie.py).   python ajout_niveau.py"""
import json, os, subprocess; from concurrent.futures import ThreadPoolExecutor
import ajout_arriere as J
P, F = J.P, J.F; T = [x.split('|') for x in '''halle-repliee-pilier|Pilier de la Halle repliée|Pilier de pierre
halle-repliee-poteau|Poteau et jambes de force|Poteau
halle-repliee-entrait|Entrait de châtaignier|Entrait
halle-repliee-panne|Panne basse|Panne
halle-repliee-toit|Travée du toit replié|Toit replié
tomettes-cirees|Tomettes cirées|Tomettes
tomettes-cirees-2|Tomettes cirées, autres carreaux|Tomettes 2
table-nappee|Table nappée de blanc|Table nappée
chaise-de-cantine|Chaise de cantine|Chaise
couvert-dresse|Couvert dressé pour un|Couvert
assiette-plate-blanche|Assiette plate blanche|Assiette
assiette-blanche-dessert|Petite assiette blanche|Petite assiette
serviette-en-chapeau|Serviette en chapeau|Serviette
verre-a-pied|Verre à pied|Verre à pied
verre-a-cotes|Verre à côtes|Verre à côtes
verre-renverse|Verre renversé|Verre renversé
assiette-ebrechee|Assiette ébréchée|Ébréchée
fourchette-de-cantine|Fourchette de cantine|Fourchette
couteau-de-table|Couteau de table|Couteau
fluo-etanche-allume|Réglette étanche allumée|Réglette
fluo-etanche-eteint|Réglette étanche éteinte|Réglette éteinte
fut-de-poutre|Fût posé sur la poutre|Fût de poutre
conduite-de-biere|Conduite de bière|Conduite
vanne-de-fut|Vannes de fût|Vannes
bec-de-tirage|Bec de tirage|Robinet'''.split('\n')]
VUE = {'halle-repliee-toit': [28, -38], 'tomettes-cirees': [28, 42], 'tomettes-cirees-2': [28, 42], 'assiette-plate-blanche': [28, 42], 'assiette-blanche-dessert': [28, 42], 'assiette-ebrechee': [28, 42], 'fourchette-de-cantine': [28, 48], 'couteau-de-table': [28, 48], 'couvert-dresse': [20, 34], 'fluo-etanche-allume': [28, -30], 'fluo-etanche-eteint': [28, -30]}
def un(n):
    s = F + json.load(open(f'{F}fiches/{n}.json'))['fichier']; o = P + f'modeles/{n}.glb'
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s): subprocess.run(['node', ICI + '/alleger.mjs', s, o, '4096', '2048'], check=True, stdout=subprocess.DEVNULL)
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as X: list(X.map(un, [t[0] for t in T]))
    noms = {t[0] for t in T}; L = [e for e in json.load(open(P + 'liste.json')) if e['nom'] not in noms]
    for n, t, c in T:
        f = json.load(open(f'{F}fiches/{n}.json')); v = VUE.get(n); e = dict(nom=n, titre=t, court=c, groupe='Arrière-Service', quoi=f['quoi'], tri=f['triangles'], taille=f['dimensions'], points=J.points(F + f['fichier'], bool(v and v[1] < 0)), **({'vue': v} if v else {})); L.append(e)
    json.dump(L, open(P + 'liste.json', 'w'), ensure_ascii=False); print(len(L), 'pièces')
