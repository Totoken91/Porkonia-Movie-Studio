"""Range dans la bibliothèque les pièces qui sortent de cuisson : copie légère, fiche à jour.   python recolter.py <dossier cuit> <bibliotheque>"""
import json, glob, os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
cuit, bib = sys.argv[1:3]; NM = os.environ.get('ALLEGER', '/tmp/n/alleger.mjs')
def un(p):
    f = json.load(open(p)); a, b = f"{cuit}/{f['fichier']}", f"{bib}/{f['fichier']}"
    if os.path.exists(b) and os.path.getmtime(b) > os.path.getmtime(a): return
    os.makedirs(os.path.dirname(b), exist_ok=True); subprocess.run(['node', NM, a, b + '.tmp.glb', '4096', '2048'], check=True, stdout=subprocess.DEVNULL); os.replace(b + '.tmp.glb', b); f['octets'] = os.path.getsize(b); json.dump(f, open(f"{bib}/fiches/{f['nom']}.json", 'w'), ensure_ascii=False, indent=1); return f['nom'], round(f['octets'] / 1e6, 1)
with ThreadPoolExecutor(2) as X: print([r for r in X.map(un, sorted(glob.glob(cuit + '/fiches/*.json'))) if r])
