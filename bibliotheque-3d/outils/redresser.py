"""Le moteur maison a l'axe x à l'envers de Blender : sans correction, tout sort en miroir (textes à l'envers, salut de la main gauche).
Ce fichier retourne un .glb sur lui-même, au même endroit : maillages, normales, squelette, clés de forme, animations. Une marque dans le fichier évite de le faire deux fois.
python redresser.py fichier.glb [lacet en degrés ; sinon, les réglages de TABLE]"""
import sys, json, struct, math, numpy as np
TY = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NB = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
# façade vers l'avant et restes à ôter, objet par objet
TABLE = {'halles': dict(lacet=-90), 'bal-des-neiges': dict(lacet=-90), 'senat-des-taverniers': dict(lacet=90), 'bonhomme-de-neige': dict(lacet=180), 'tribune-officielle': dict(lacet=90, miroir=False), 'ministere-du-porc': dict(lacet=180), 'statue-du-porc': dict(lacet=180), 'porc-couronne': dict(lacet=180, miettes=600),
         'lettres-porkonia': dict(lacet=180), 'lettres-douzi-city': dict(lacet=180), 'platines-dj': dict(lacet=180), 'grill-a-saucisses': dict(lacet=180), 'porte-des-pelerins': dict(miettes=45), 'enseigne-geante': dict(miettes=45), 'arc-toujours-plus': dict(miettes=9, bas=2.5, hors=(12, -17.27, 17.85, -3.24, 2.88)),
         'chope-douzi-pleine': dict(lacet=180, texte=('or-imprime',)), 'chope-douzi-entamee': dict(lacet=180, texte=('or-imprime',)), 'chope-douzi-vide': dict(lacet=180, texte=('or-imprime',))}
def lire(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def ecrire(p, g, b):
    j = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); b += b'\0' * (-len(b) % 4)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b)
def vue(g, b, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t, n = TY[a['componentType']], NB[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); pas = v.get('byteStride') or n * t().nbytes
    return np.ndarray((a['count'], n), t, b, o, (pas, t().nbytes))
def bornes(g, b, i):
    a = g['accessors'][i]
    if 'min' in a: x = vue(g, b, i); a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist()
def morceaux(P, I):
    """Numéro de morceau de chaque triangle, les sommets confondus étant soudés."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, k = np.unique(np.round(P / 1e-4).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); F = k[I]; n = k.max() + 1
    c = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), False)[1]; return c[F[:, 0]]
def redresser(p, lacet=0, miettes=0, bas=0, hors=0, texte=(), miroir=True):
    """lacet : tour en degrés pour mettre la façade vers l'avant. miettes : ôte les morceaux isolés de moins de tant de triangles (restes de voisins coupés par la boîte) ; bas : ôte ceux qui restent sous cette hauteur ; hors : (hauteur, x min, x max, z min, z max), sous cette hauteur, ôte ce qui dépasse.
    texte : noms de matières déjà écrites à l'endroit, dont l'image est retournée en même temps que la forme."""
    g, b = lire(p); ex = g['asset'].setdefault('extras', {})
    if ex.get('redresse'): return False
    vus = set()
    def fois(i, s):
        if not miroir: return
        if i in vus: return
        vus.add(i); a = g['accessors'][i]
        if 'sparse' in a:      # clé de forme rangée en creux : seules les valeurs qui bougent sont dans le fichier
            e = a['sparse']; v = g['bufferViews'][e['values']['bufferView']]; n = NB[a['type']]; x = np.ndarray((e['count'], n), TY[a['componentType']], b, v.get('byteOffset', 0) + e['values'].get('byteOffset', 0)); x[:] = x * np.array(s, x.dtype)
            if 'min' in a: q = np.array([a['min'], a['max']]) * s; a['min'], a['max'] = q.min(0).tolist(), q.max(0).tolist()
        if 'bufferView' not in a: return
        x = vue(g, b, i); x[:] = x * np.array(s, x.dtype); bornes(g, b, i)
    for m in g['meshes']:
        for q in m['primitives']:
            A = q['attributes']; fois(A['POSITION'], (-1, 1, 1)); fois(A['NORMAL'], (-1, 1, 1))
            if 'TANGENT' in A: fois(A['TANGENT'], (-1, 1, 1, -1))
            for t in q.get('targets', []):
                for i in t.values(): fois(i, (-1, 1, 1))
            if q['indices'] not in vus:
                vus.add(q['indices']); x = vue(g, b, q['indices']); t = x.reshape(-1, 3).copy()
                if miettes or bas or hors:
                    P = vue(g, b, A['POSITION']); c = morceaux(P, t); K = np.unique(c); ok = {k for k in K if (c == k).sum() >= miettes and P[t[c == k].ravel(), 1].max() > bas}; t = t[[k in ok for k in c]]
                    if hors: y, x0, x1, z0, z1 = hors; d = ((P[:, 0] < x0) | (P[:, 0] > x1) | (P[:, 2] < z0) | (P[:, 2] > z1)) & (P[:, 1] < y); t = t[~d[t].any(1)]
                    g['accessors'][q['indices']]['count'] = t.size; x = vue(g, b, q['indices'])
                x[:, 0] = (t[:, [0, 2, 1]] if miroir else t).ravel(); bornes(g, b, q['indices'])
            if g['materials'][q.get('material', 0)].get('name', '').split('.')[0] in texte: x = vue(g, b, A['TEXCOORD_0']); x[:, 0] = 1 - x[:, 0]
            if lacet:
                c, s = math.cos(math.radians(lacet)), math.sin(math.radians(lacet))
                for n in ('POSITION', 'NORMAL'):
                    if (A[n], 'l') not in vus: vus.add((A[n], 'l')); x = vue(g, b, A[n]); x[:, 0], x[:, 2] = c * x[:, 0] + s * x[:, 2], c * x[:, 2] - s * x[:, 0]; bornes(g, b, A[n])
        T = m.get('extras', {}).get('targetNames')
        if T: m['extras']['targetNames'] = [autre(n) for n in T]
    for k in g.get('skins', []):
        x = vue(g, b, k['inverseBindMatrices'])
        if k['inverseBindMatrices'] not in vus: vus.add(k['inverseBindMatrices']); D = np.diag([-1, 1, 1, 1]).astype(np.float32); x[:] = (D @ x.reshape(-1, 4, 4) @ D).reshape(-1, 16)
    for n in g['nodes']:
        if 'translation' in n: n['translation'][0] *= -1
        if 'rotation' in n: n['rotation'][1] *= -1; n['rotation'][2] *= -1
        if 'name' in n: n['name'] = autre(n['name'])
    for a in g.get('animations', []):
        for c in a['channels']:
            o = a['samplers'][c['sampler']]['output']
            if c['target']['path'] == 'translation': fois(o, (-1, 1, 1))
            if c['target']['path'] == 'rotation': fois(o, (1, -1, -1, 1))
    for m in g['materials']:
        if m.get('name') == 'douzi-ambree': m['emissiveFactor'] = [.12, .040, .003]      # la bière garde sa couleur ambrée même devant un décor sombre
    ex['redresse'] = True; ecrire(p, g, b); return True
def autre(n):
    for x, y in (('.L', '.R'), ('_gauche', '_droite')):
        if x in n: return n.replace(x, y)
        if y in n: return n.replace(y, x)
    return n
if __name__ == '__main__': import os; nom = os.path.basename(sys.argv[1])[:-4]; print(nom, redresser(sys.argv[1], **(dict(lacet=float(sys.argv[2])) if len(sys.argv) > 2 else TABLE.get(nom, {}))))
