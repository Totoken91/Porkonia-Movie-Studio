"""Monter un bourg avec les modules de la bibliothèque : la halle, le sol, les rangs de maisons.

    import sys; sys.path.append('bibliotheque-3d'); import monter as M
    M.halle((12, 16), lacet=90, travees=3)
    M.sol(-4, 20, -8, 32); M.rang(['maison-cafe', 'maison-tabac'], 0, 40)
Mètres, z en haut ; façades vers -y quand lacet = 0."""
import math, random, bpy, numpy as np
import charger as B
PAS, RANGS, EGOUT, FAITE, BOUT = 3.63, (-6.15, -2.05, 2.05, 6.15), 2.92, 9.65, .90      # la halle : pas des fermes, rangs de poteaux, hauteurs, débord de la croupe
LARGEUR = {'maison-des-commerces': 9.8, 'maison-cremerie': 10.8, 'maison-volets-bruns': 8.4, 'maison-longue': 12, 'maison-cafe': 9, 'maison-mercerie': 9, 'maison-tabac': 9, 'maison-volets-sauge': 9, 'maison-volets-bleus': 9, 'maison-boucherie': 7.0, 'maison-boulangerie': 6.2, 'maison-geraniums': 6.6, 'maison-colombage': 5.0, 'maison-rose': 7.4, 'maison-grise': 4.8, 'depot-douzibuild': 12.0}
def _affaisser(racines, demi, creux):
    """Le faîte s'affaisse au milieu de la halle : chaque module du toit reçoit sa propre copie, déplacée selon sa place."""
    for r, x0, s in racines:
        for o in r.children_recursive:
            if o.type != 'MESH': continue
            m = o.data = o.data.copy(); n = len(m.vertices); v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); W = np.array(o.matrix_local); w = v @ W[:3, :3].T + W[:3, 3]; x, y = x0 + s * w[:, 0], s * w[:, 1]; f = np.clip((w[:, 2] - EGOUT) / (FAITE - EGOUT), 0, 1); u = np.clip((x + demi) / (2 * demi), 0, 1); w[:, 2] += creux * (-.13 * f * np.sin(np.pi * u) + .030 * np.sin(x * .61 + y * .25 + .7) + .020 * np.sin(x * 1.07 - y * .33 + 2.1)); v = (w - W[:3, 3]) @ np.linalg.inv(W[:3, :3]).T; m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.update()
def halle(ou=(0, 0), lacet=0, travees=3, affaissement=1.0):
    """La vieille halle : deux croupes, autant de travées qu'on veut, et ses poteaux ; le faîte suit x. Rend la racine (longueur : (travees + 2) * 3,63 + 1,80 m ; largeur : 14 m)."""
    c = bpy.data.objects.new('halle', None); bpy.context.scene.collection.objects.link(c); demi = travees * PAS / 2; toit = []
    def P(n, x, y=0, l=0): r = B.poser(n, (x, y), lacet=l); r.parent = c; return r
    for i in range(travees): l = 180 * (i % 2); toit.append((P('halle-travee', -demi + (i + .5) * PAS, 0, l), -demi + (i + .5) * PAS, -1 if l else 1))
    for x, l in ((-demi, 0), (demi, 180)): toit.append((P('halle-croupe', x, 0, l), x, -1 if l else 1))
    for i in range(travees + 1): toit.append((P('halle-ferme', -demi + i * PAS, 0, 180 * (i % 2)), -demi + i * PAS, -1 if i % 2 else 1))
    bouts = (0, travees + 2)
    for i in range(travees + 3):
        x = -demi + (i - 1) * PAS
        for j, y in enumerate(RANGS):
            if i in bouts and j in (0, 3): P('halle-poteau-angle', x, y, {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[int(i > 0), int(j > 0)])
            elif j in (0, 3): P('halle-poteau-rive', x, y, 0 if j == 0 else 180)
            elif i in bouts: P('halle-poteau-rive', x, y, -90 if i == 0 else 90)
            else: P('halle-poteau', x, y, 90 * ((i * 3 + j) % 4))
    if affaissement: bpy.context.view_layer.update(); _affaisser(toit, demi + PAS + BOUT, affaissement)
    c.location = (*ou, 0)[:3]; c.rotation_euler = (0, 0, math.radians(lacet)); return c
def sol(x0, x1, y0, y1, ou=(0, 0), lacet=0, caniveau=False, graine=3, saut=None):
    """Des dalles de vieux pavés de 4 m sur un rectangle (arrondi à la dalle) ; ou et lacet déplacent l'ensemble. caniveau : la première colonne est creusée. saut(x, y) vrai : pas de dalle là."""
    g = random.Random(graine); c = bpy.data.objects.new('sol', None); bpy.context.scene.collection.objects.link(c); c.location = (*ou, 0)[:3]; c.rotation_euler = (0, 0, math.radians(lacet))
    for i in range(max(1, math.ceil((x1 - x0) / 4 - .01))):
        for j in range(max(1, math.ceil((y1 - y0) / 4 - .01))):
            p = x0 + 2 + 4 * i, y0 + 2 + 4 * j
            if not (saut and saut(*p)): B.poser('paves-caniveau' if caniveau and i == 0 else g.choice(('paves-uses', 'paves-uses-2')), p).parent = c
    return c
def bordure(y0, y1, ou=(0, 0), lacet=0, largeur=4):
    """La bordure de grès le long de y (x = 0), et derrière elle, côté x négatif, le trottoir en vieux pavés."""
    c = sol(-.10 - largeur, -.10, y0, y1, (*ou, .085), lacet, graine=8)
    for j in range(max(1, math.ceil((y1 - y0) / 4 - .01))): B.poser('bordure-usee', (0, y0 + 2 + 4 * j, -.085)).parent = c
    return c
def rang(noms, x, y, lac=0):
    """Des maisons collées, la première commence en (x, y) ; vues de face, les suivantes vont vers la droite. Rend la longueur."""
    c, s = math.cos(math.radians(lac)), math.sin(math.radians(lac)); t = 0
    for n in noms: w = LARGEUR[n]; B.poser(n, (x + c * (t + w / 2), y + s * (t + w / 2)), lacet=lac); t += w
    return t
def alleger(cameras, pres=4.0, mini=.12, seuil=60000, garder={'halle-': .7}):
    """Avant un grand rendu : les pièces vues de loin perdent des triangles. Jusqu'à `pres` mètres d'une des caméras, tout est gardé ; au-delà, la part gardée baisse avec la distance, jamais sous `mini` (`garder` : un minimum plus haut pour certains noms ; un toit de tuiles grésille s'il est trop allégé). Rend le nombre de triangles avant et après."""
    bpy.context.view_layer.update(); proche, qui = {}, {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or len(o.data.polygons) < seuil: continue
        M_ = np.array(o.matrix_world); b = np.array(o.bound_box); a, z = b.min(0), b.max(0); d = 1e9
        for c in cameras: p = np.linalg.inv(M_) @ [*c, 1]; d = min(d, float(np.linalg.norm(M_[:3, :3] @ (np.clip(p[:3], a, z) - p[:3]))))
        if d < proche.get(o.data, 1e9): proche[o.data] = d; qui[o.data] = o
    avant = sum(len(m.polygons) for m in bpy.data.meshes)
    for m, d in proche.items():
        r = max([mini] + [v for k, v in garder.items() if m.name.startswith(k)] + [min(1.0, pres / max(d, .01))])
        if r > .9: continue
        o = qui[m]; k = o.modifiers.new('loin', 'DECIMATE'); k.ratio = r; n = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(k); m.user_remap(n); nom = m.name; bpy.data.meshes.remove(m); n.name = nom
    return avant, sum(len(m.polygons) for m in bpy.data.meshes)
