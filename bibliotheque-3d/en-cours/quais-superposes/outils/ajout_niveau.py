"""Ajoute les pièces d'un niveau de l'Arrière-Service à la page et au dépôt (après serie.py).   python ajout_niveau.py"""
import json, os, subprocess; from concurrent.futures import ThreadPoolExecutor
import ajout_arriere as J
P, F = J.P, J.F; T = [x.split('|') for x in '''quai-mur-porte|Mur de quai, travée de porte|Mur à porte
quai-mur-baie|Mur de quai, travée de baie|Mur à baie
quai-mur-porte-etroit|Mur de quai étroit, porte|Mur étroit, porte
quai-mur-baie-etroit|Mur de quai étroit, baie|Mur étroit, baie
quai-dalle|Dalle de quai|Dalle
quai-dalle-2|Dalle de quai, autre coulée|Dalle 2
quai-console|Pilier et console de quai|Pilier
quai-porte|Porte de livraison|Porte
quai-porte-simple|Porte de service simple|Porte simple
quai-plaque-blanche|Plaque blanche sans numéro|Plaque blanche
quai-veilleuse|Veilleuse orange allumée|Veilleuse
quai-veilleuse-eteinte|Veilleuse orange éteinte|Veilleuse éteinte
quai-garde-corps|Garde-corps galvanisé|Garde-corps
quai-garde-corps-court|Garde-corps galvanisé court|Garde-corps court
quai-garde-corps-retour|Retour de garde-corps|Retour
quai-butoir|Butoir de quai|Butoir
quai-tuyau-biere|Tuyau de bière suspendu|Tuyau de bière
quai-tuyau-coude|Lyre de dilatation|Lyre
quai-tuyau-montant|Départ de tuyau vers l'étage|Tuyau montant
quai-suspente|Suspente de tuyau|Suspente
quai-conduits|Nappe de conduits|Conduits
quai-descente|Descente de conduits|Descente
quai-casier|Casier vide de livraison|Casier
quai-casiers|Piles de casiers|Casiers
quai-casiers-hauts|Haute pile de casiers|Casiers hauts
quai-chaine|Palan à chaîne|Chaîne
quai-passerelle|Tablier de passerelle|Passerelle
quai-rampe|Rampe de passerelle|Rampe'''.split('\n')]
VUE = {'quai-dalle': [28, -22], 'quai-dalle-2': [28, -22], 'quai-passerelle': [28, 30], 'quai-conduits': [20, 8]}
def un(n):
    s = F + json.load(open(f'{F}fiches/{n}.json'))['fichier']; o = P + f'modeles/{n}.glb'
    if not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(s): subprocess.run(['node', '/tmp/t3/alleger.mjs', s, o, '4096', '2048'], check=True, stdout=subprocess.DEVNULL)
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as X: list(X.map(un, [t[0] for t in T]))
    noms = {t[0] for t in T}; L = [e for e in json.load(open(P + 'liste.json')) if e['nom'] not in noms]
    for n, t, c in T:
        f = json.load(open(f'{F}fiches/{n}.json')); v = VUE.get(n); e = dict(nom=n, titre=t, court=c, groupe='Arrière-Service', quoi=f['quoi'], tri=f['triangles'], taille=f['dimensions'], points=J.points(F + f['fichier'], bool(v and v[1] < 0)), **({'vue': v} if v else {})); L.append(e)
    json.dump(L, open(P + 'liste.json', 'w'), ensure_ascii=False); print(len(L), 'pièces')
