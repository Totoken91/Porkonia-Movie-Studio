"""La refonte en série : les objets déjà dessinés (pilote, refaits, Arpagnon) repassent dans l'atelier à la finition « loupe ».
python serie.py dossier_sortie nom...        (BROUILLON=1 : textures de 2048, deux échantillons)
Les fonctions de l'atelier sont remplacées par des versions plus denses et les matières par celles de loupe.py ; puis polir() sculpte les pièces de bois et de pierre."""
import sys, os, math, numpy as np, bpy, bmesh
import atelier as A, blend as L, loupe as Q
TAU = 2 * math.pi; BR = bool(os.environ.get('BROUILLON'))

# ---------------------------------------------------------------- la famille de détail d'une matière, d'après son nom
FAM = {'metal': 'etain bac-rouge jante enjoliveur email tole boutique façade fonte laque tôle caddie plaque', 'tissu': 'ficelle tolex toile vichy lin corde meche ecossais drap', 'pierre': 'pierre chaux craie ardoise marbre mortier sable enduit crepi paves pave granit gres suie terre tuile beton brique calcaire neige bitume', 'croute': 'croute mie pain', 'papier': 'papier carton pochette étiquette etiquette', 'plante': 'persil chou feuille petale poireau queue lierre herbe geranium lait pomme laurier', 'peau': 'saucisse jambon chair couenne porc saucisson lard cornichon gras viande', 'bois': 'osier liege racine ecorce brule bois rayures', 'lisse': 'cire faience porcelaine bakelite plastique caoutchouc pneu oignon carotte patate tomate moutarde sauce ivoire os vinyle feu phare eau jus'}
def famille_de(nom):
    n = nom.lower().replace('caoutchouc', 'pneu').replace('porcelaine', 'faience')      # « chou » et « porc » s'y cachent
    for f, mots in FAM.items():
        if any(m in n for m in mots.split()): return f
    return 'lisse'

# ---------------------------------------------------------------- les matières
for k, v in A.BOIS.items():
    if k not in Q.BOIS2: Q.BOIS2[k] = tuple(tuple(x * q for x in c) for c, q in zip(v, (.62, .82, .95)))
def bois(t='chene', usure=1.0, cire=0.0):
    if t not in Q.BOIS2: Q.BOIS2[t] = tuple(tuple(x * q for x in c) for c, q in zip(A.BOIS[t], (.62, .82, .95)))
    return Q.bois(t, cire=max(.25, cire), usure=min(1.0, usure))
def metal(t='laiton', martele=0.0, rouille=0.0, rel=None): return Q.metal(t, martele=martele, rouille=rouille, vert=.35 if t in ('laiton', 'cuivre') else 0.0, raie=.18 if rel is not None and t == 'acier' else 1.0)
def uni(nom, c, rug=0.5, var=0.12, grain=60.0, rel=0.0006, sss=0.0, c2=None, usure=None):
    if rel == .0006 and rug < .45 and famille_de(nom) == 'lisse': rel = .00022      # plastique, émail, faïence : une peau tendue
    c2 = c2 or tuple(x * max(.35, 1 - var * 2.4) for x in c)
    ex = (lambda m, col, r, h: (m.mix(m.math('MULTIPLY', m.arete(.0035), m.seuil(m.bruit(m.rep(), 24, 4, .6), .40, .58)), col, usure), r, h)) if usure else None
    return Q.matiere(nom, c, c2, rug, famille_de(nom), max(grain, 60), min(rel, .0012), sss * .6, var, 1.0, .55, extra=ex)
_pierre = A.pierre
def pierre(*a, **k): return Q.famille(_pierre(*a, **k), 'pierre', 1.1)
_peinte = A.peinte
def peinte(nom, *a, **k): return Q.famille(_peinte(nom, *a, **k), famille_de(nom), .7)

# ---------------------------------------------------------------- les formes, plus denses
def raffiner(P, ferme=False, k=3, vif=28):
    """Arrondit une ligne brisée sans toucher à ses vrais coins : un segment dont les deux bouts tournent peu est repris par une courbe."""
    P = np.asarray(P, float); n = len(P)
    if n < 5: return P
    d = np.roll(P, -1, 0) - P; l = np.linalg.norm(d, axis=1); d = d / (l[:, None] + 1e-12); an = np.degrees(np.arccos(np.clip((np.roll(d, 1, 0) * d).sum(1), -1, 1)))      # l'angle à chaque point
    if not ferme: an[0] = an[-1] = 0
    o = []
    for i in range(n if ferme else n - 1):
        o.append(P[i]); j = (i + 1) % n; a, b = an[i], an[j]
        if l[i] < 1e-9 or a > vif or b > vif or max(a, b) < 1.5: continue
        p0, p3 = P[(i - 1) % n] if ferme or i else P[i], P[(i + 2) % n] if ferme or i + 2 < n else P[j]; p1, p2 = P[i], P[j]; t1 = (p2 - p0) / (np.linalg.norm(p2 - p0) + 1e-12) * l[i]; t2 = (p3 - p1) / (np.linalg.norm(p3 - p1) + 1e-12) * l[i]
        for u in np.arange(1, k) / k: o.append((2 * u ** 3 - 3 * u * u + 1) * p1 + (u ** 3 - 2 * u * u + u) * t1 + (3 * u * u - 2 * u ** 3) * p2 + (u ** 3 - u * u) * t2)
    if not ferme: o.append(P[-1])
    return np.array(o)
_pl, _to, _tu, _sp, _fo, _co = A.planche, A.tour, A.tube, A.sphere, A.forme, A.contour
def marque(o, s):
    if o is not None and 'sorte' not in o: o['sorte'] = s
    return o
def dense(n, k, m): return n if n <= 8 else max(n, min(m, int(round(n * k / 4) * 4)))
FIN = 1.0      # moins de 1 : objets faits de centaines de pièces
def planche(nom, dim, mat, pos=(0, 0, 0), rot=(0, 0, 0), ar=0.004, jeu=0.0012, courbe=None, coupes=None, seg=2): return marque(_pl(nom, dim, mat, pos, rot, ar, jeu, courbe, coupes, max(seg, 4 if FIN >= 1 else seg)), 'planche')
def tour(nom, pts, mat, pos=(0, 0, 0), rot=(0, 0, 0), n=40, lis=6, deforme=None, fil=True, angle=40, alea=None): return marque(_to(nom, pts, mat, pos, rot, dense(n, 2.4 * FIN, 144), lis if lis <= 2 and n <= 8 else max(lis, min(10, int(lis * 1.7 * FIN + .5))), deforme, fil, angle, alea), 'tour')
def tube(nom, pts, r, mat, n=12, ferme=False, section=None, angle=50, bouts=True, tors=0.0):
    P = np.asarray(pts, float); m = len(P); r = np.asarray(r, float)
    if m >= 5 and FIN >= 1 and not tors:
        k = 2 if m > 40 else 3; q = raffiner(np.c_[P, np.broadcast_to(r, (m,)) * 0 + np.arange(m) * 0], ferme, k); t = np.interp(np.arange(len(q)) / max(1, len(q) - 1), np.arange(m) / max(1, m - 1), np.broadcast_to(r, (m,))) if r.ndim else r
        if len(q) != m and (not r.ndim or np.ptp(r) >= 0): P, r = q[:, :3], t
    return marque(_tu(nom, P, r, mat, n if section is not None else max(n, min(40, int(n * 2 * FIN))), ferme, section, angle, bouts, tors), 'tube')
def sphere(nom, r, mat, pos=(0, 0, 0), rot=(0, 0, 0), n=20, deforme=None, fil=False):
    r = r if hasattr(r, '__len__') else (r, r, r); n = dense(n, 2.2 * FIN, 80); th = np.linspace(-math.pi / 2, math.pi / 2, n // 2 + 1); return marque(_to(nom, [(math.cos(t), math.sin(t)) for t in th], mat, pos, rot, n, 1, lambda v: (deforme(v * r) if deforme else v * r), fil, 80), 'tour')
def forme(nom, sdf, lo, hi, h, mat, cible=6000, angle=60):
    k = 1.7; v = np.prod((np.array(hi) - lo) / h); k = min(k, (9e6 / v) ** (1 / 3)) if v > 0 else k; return marque(_fo(nom, sdf, lo, hi, h / max(1, k), mat, int(cible * 4 * FIN), angle), 'forme')
def contour(nom, pts, e, mat, pos=(0, 0, 0), rot=(0, 0, 0), ar=0.0, trous=(), seg=2, angle=30, fil='x'): return marque(_co(nom, raffiner(pts, True), e, mat, pos, rot, ar, [raffiner(q, True) for q in trous], max(seg, 3), angle, fil), 'contour')
A.TEXTE = (10, 3)
NOMS = dict(planche=planche, tour=tour, tube=tube, sphere=sphere, forme=forme, contour=contour, bois=bois, metal=metal, uni=uni, pierre=pierre, peinte=peinte)
def installer(*mods):
    for m in (A, *mods):
        for k, f in NOMS.items():
            if hasattr(m, k) and callable(getattr(m, k)): setattr(m, k, f)

# ---------------------------------------------------------------- la sculpture des pièces
def mesures(o):
    bm = bmesh.new(); bm.from_mesh(o.data); a = sum(f.calc_area() for f in bm.faces); v = abs(bm.calc_volume()); ok = all(e.is_manifold for e in bm.edges); bm.free(); return a, v, ok
def polir(budget=360000, usure=1.0):
    """Les pièces de bois et de pierre deviennent de vraies pièces travaillées : arêtes fondues, éclats, veines en creux. Le nombre de triangles est partagé selon la surface."""
    if not budget: return      # les bâtiments : trop de pièces, et le relief y vient de la matière
    L_ = []
    for o in list(A.PIECES):
        m = o.data.materials[0]
        if m.get('vif'): continue
        if 'famille' not in m: Q.famille(m, famille_de(m.name))
        if m['famille'] not in ('bois', 'pierre', 'croute') or o.get('sorte') not in ('planche', 'contour', None) or len(o.data.uv_layers) or o.name.startswith(('tuile', 'blocs', 'sepale')): continue
        a, v, ok = mesures(o)
        if ok and v > 0 and a > 6e-4: L_.append((o, a, 2 * v / a, m['famille']))
    if not L_: return
    P = np.array([a for _, a, _, _ in L_]) ** .7; P /= P.sum(); n = 0
    for i, ((o, a, ep, fam), p) in enumerate(zip(L_, P)):
        t = int(np.clip(budget * p, 1500, 60000)); vox = max(.0009, min(math.sqrt(a / 90000), ep / 3.2))
        if a / vox ** 2 > 420000 or ep < .0022: continue
        k = float(np.clip(vox / .0015, .8, 3.5)); g = 100 + i; ampl = min(.0016 * k, ep * .10) * usure; gr = 45 / k
        if fam == 'bois': f = lambda v, n, r: (.00022 * k * A._bruit(r * [.05, 1.4, 1.4], 330 / k, g) + .00030 * k * A._bruit(r * [.25, 1, 1], 48 / k, g + 1)) * min(1, ep / .012)
        else: f = lambda v, n, r: (.0007 * k * A._bruit(v, 60 / k, g) + .0005 * k * A._bruit(v, 170 / k, g + 1)) * min(1, ep / .02)
        try: Q.sculpter(o, vox, t, lis=2, use=ampl, grain=gr, f=f, graine=g); n += 1
        except Exception as x: print('   pas sculptée :', o.name, repr(x)[:120], flush=True)
    print('   sculptées :', n, 'pièces sur', len(A.PIECES), flush=True)

# ---------------------------------------------------------------- la liste
def liste():
    import pilote, refaits; mods = [pilote, refaits]; o = {k: v[:3] for k, v in pilote.LISTE.items()}; o.update({k: v[:3] for k, v in refaits.REFAITS.items()})
    try: import arpagnon, arpagnon2; mods += [arpagnon, arpagnon2]; o.update({k: v[:3] for k, v in arpagnon.LISTE.items()})
    except ImportError as e: print(e)
    try: import neufs; mods.append(neufs); installer(*mods); o.update({k: v[:3] for k, v in neufs.LISTE.items()})      # ce qui est redessiné pour de bon
    except ImportError: installer(*mods)
    import bourg; mods.append(bourg); installer(*mods); o.update({k: v[:3] for k, v in bourg.LISTE.items()})      # Arpagnon à la loupe
    import arpagnon4; o.update({k: v[:3] for k, v in arpagnon4.LISTE.items()})      # le deuxième dessin d'Arpagnon
    import campagne; o.update({k: v[:3] for k, v in campagne.LISTE.items()})      # la campagne et le bourg
    import brasserie; o.update({k: v[:3] for k, v in brasserie.LISTE.items()})      # la brasserie de Couennefort
    import couennefort; o.update({k: v[:3] for k, v in couennefort.LISTE.items()})
    import arriere; o.update({k: v[:3] for k, v in arriere.LISTE.items()})      # l'Arrière-Service
    import ruche, ruche_toits; o.update({k: v[:3] for m in (ruche, ruche_toits) for k, v in m.LISTE.items()})      # la ville entière de Couennefort
    import repliee; o.update({k: v[:3] for k, v in repliee.LISTE.items()})      # l'Arrière-Service, la Halle repliée
    return o
GRAINES = {}
def en_fer(nom):
    """La peinture écaillée est réglée pour le bois : ces pièces-là sont en fer."""
    if nom in ('garde-corps', 'garde-corps-pont', 'borne-boule'):
        for o in A.PIECES:
            m = o.data.materials[0]
            if m.name.startswith('peint'): m['famille'] = 'metal'; m['force_detail'] = .7
def faire(dos, nom, f, cat, quoi, reglages={}):
    global FIN
    r = dict(reglages); FIN = r.pop('fin', 1.0); b = r.pop('budget', 360000); us = r.pop('usure', 1.0); A.neuf(r.pop('graine', 7)); f(); en_fer(nom); polir(b, us); bpy.context.view_layer.update(); __import__('envers').redresser(); print('   décollés :', __import__('decoller').pieces([o for o in A.PIECES if o.type == 'MESH']), 'pans', flush=True); res = r.pop('res', None); Q.ranger(dos, nom, cat, quoi, 2048 if BR else res, ech=1 if BR else r.pop('ech', 0), **r)
def _gros(*n, **k): return {x: dict(budget=0, **k) for x in n}
REGLAGES = {**{k: dict(budget=0) for m in ('brasserie', 'couennefort', 'campagne', 'arriere', 'ruche', 'ruche_toits', 'repliee') for k in __import__(m).LISTE}, **{k: dict(budget=0, fin=.5) for k in ('cuve-garde-geante', 'cuve-moyenne', 'cuve-trapue', 'cuve-fermentation', 'cuve-a-chapeau', 'chaudiere-cuivre', 'cuve-couchee', 'foudre-debout', 'citerne-sur-pieds', 'tremie-houblon', 'nappe-de-tuyaux')}, **_gros('maison-boucherie', 'maison-boulangerie', 'maison-geraniums', 'maison-colombage', 'maison-rose', 'maison-grise', 'depot-douzibuild', 'halle-travee', 'halle-croupe', 'maison-des-commerces', 'maison-cremerie', 'maison-cafe', 'maison-mercerie', 'maison-tabac', 'maison-volets-bruns', 'maison-volets-sauge', 'maison-volets-bleus', 'maison-longue', 'comptoir-grec', 'fourgonnette', 'fourgonnette-boucherie', fin=.5), 'lavoir': dict(budget=200000, fin=.6), **_gros('halles', 'ministere-du-porc', 'senat-des-taverniers', 'bal-des-neiges', 'tribune-officielle', 'arc-toujours-plus', fin=.5), **_gros('tram', 'gras-fond-2', 'enseigne-geante', fin=.6), **_gros('halle-ferme', 'halle-poteau', 'halle-poteau-rive', 'halle-poteau-angle', 'paves-uses', 'paves-uses-2', 'paves-caniveau', 'bordure-usee', 'porc-couronne', 'statue-du-porc', 'porte-des-pelerins', 'lettres-porkonia', 'lettres-douzi-city', 'cube-de-porc', 'mat-drapeau', fin=1.0)}
if __name__ == '__main__':
    import time; LI = liste(); dos = sys.argv[1]
    for nom in sys.argv[2:]:
        t = time.time()
        try: faire(dos, nom, *LI[nom], REGLAGES.get(nom, {})); print('   total', nom, round(time.time() - t), 's', flush=True)
        except Exception as x: import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
