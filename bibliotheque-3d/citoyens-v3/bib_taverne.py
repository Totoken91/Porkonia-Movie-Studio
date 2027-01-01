"""Une bibliothèque de travail où les pièces de la nouvelle taverne remplacent les anciennes : python bib_taverne.py dossier_des_pieces dossier_de_sortie
À supprimer quand la branche de la bibliothèque aura été fusionnée ici avec ces pièces au catalogue."""
import sys, os, json, glob, shutil
P, S = (os.path.abspath(x) for x in sys.argv[1:3]); B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(S, exist_ok=True)
C = {f['nom']: f for f in json.load(open(B + '/catalogue.json', encoding='utf-8'))}
for q in glob.glob(P + '/fiches/*.json'): f = json.load(open(q, encoding='utf-8')); C[f['nom']] = dict(C.get(f['nom'], {}), **f)
for f in C.values():
    d = f"{S}/{f['fichier']}"; n = f"{P}/{f['fichier']}"; os.makedirs(os.path.dirname(d), exist_ok=True)
    if os.path.lexists(d): os.remove(d)
    shutil.copy(n, d) if os.path.exists(n) else os.symlink(f"{B}/{f['fichier']}", d)
for n in ('charger.py', 'poils.py'): shutil.copy(f'{B}/{n}', S)
if not os.path.exists(S + '/details'): os.symlink(B + '/details', S + '/details')
json.dump(list(C.values()), open(S + '/catalogue.json', 'w', encoding='utf-8'), ensure_ascii=False); print(len(C), 'fiches', sum(not os.path.exists(f"{S}/{f['fichier']}") for f in C.values()), 'manquantes')
