"""Sort les objets et les décors du moteur maison : python objets.py dossier_sortie numéro/total [noms]"""
import sys, os, json, math, ctypes, bpy, numpy as np, maille as M, blend as L
from mathutils import Matrix, Vector
M.C.pont_tram.restype = ctypes.c_float
F, I = np.float32, np.int32
SOL = [300, 400, 420, 52]      # W_GROUND, W_CFLOOR, W_CSNOW, M_GROUND : les sols du moteur, jamais gardés
# nom : catégorie, temps du décor, boîte, pas de la grille, triangles, texture, matières ôtées, seules matières gardées, ce que c'est
DECORS = {
    'porc-couronne': ('monuments', 300, (-5.8, -0.05, -5.8, 5.8, 11.2, 5.8), 0.032, 26000, 2048, SOL, [], 'le Porc couronné, en or sur sa colonne de marbre (film « 24 heures »)'),
    'mat-drapeau': ('rue', 300, (6.0, -0.05, 15.0, 11.6, 7.6, 19.4), 0.020, 12000, 1024, SOL, [], "un mât de l'esplanade et son drapeau"),
    'guerite': ('rue', 300, (-14.8, -0.05, 7.7, -12.2, 3.7, 10.3), 0.014, 6000, 1024, SOL, [], 'la guérite des gardes'),
    'lettres-porkonia': ('monuments', 300, None, 0.10, 14000, 1024, SOL, [], 'PORKONIA en lettres géantes'),
    'tribune-officielle': ('rue', 400, (14.9, -0.05, -8.8, 23.6, 5.9, 8.8), 0.035, 12000, 2048, SOL, [323, 308], 'la tribune de la Grande Parade'),
    'arc-toujours-plus': ('monuments', 400, (-19, -0.05, 115.5, 19, 28, 124.5), 0.09, 16000, 2048, SOL, [], "l'arc TOUJOURS PLUS"),
    'cube-de-porc': ('monuments', 500, (-63, 8.9, -63, 63, 131, 63), 0.70, 40000, 2048, SOL, [326], 'le Cube de Porc, 120 mètres'),
    'porte-des-pelerins': ('monuments', 500, (-10.2, -0.05, -115, 10.2, 12.4, -111.2), 0.05, 14000, 2048, SOL, [], "la porte au pied de l'escalier du Cube"),
    'gras-fond-2': ('vehicules', 700, (-5.2, -3.45, -21.2, 5.2, 8.6, 16.8), 0.045, 40000, 2048, SOL, [], 'le Gras-Fond II, sous-marin'),
    'capsule-de-biere': ('taverne', 700, (6.6, -7.5, -12.4, 15.4, 0.5, -3.6), 0.035, 8000, 1024, SOL, [354], 'la capsule de Douzi Ambrée'),
    'platines-dj': ('scene', 900, (-1.7, None, 8.15, 1.7, None, 9.6), 0.0065, 26000, 2048, SOL, [403, 404, 405, 418], 'la console et les deux platines du Bal des Neiges'),
    'enceinte-bal': ('scene', 900, (2.9, None, 10.05, 4.5, None, 11.3), 0.011, 6000, 1024, SOL, [406], 'une enceinte du Bal des Neiges'),
    'boule-a-facettes': ('scene', 900, (-0.7, 4.3, -0.7, 0.7, 6.1, 0.7), 0.012, 6000, 1024, SOL, [408, 418], 'la boule à facettes'),
    'grill-a-saucisses': ('taverne', 900, (-8.0, -0.02, 6.0, -6.0, 1.05, 7.2), 0.0075, 14000, 2048, SOL, [415, 416], 'le grill du Bal et ses cinq saucisses'),
    'bonhomme-de-neige': ('rue', 2900, (-4.2, -0.02, -2.5, -2.2, 2.55, -0.5), 0.011, 12000, 1024, SOL, [], 'le bonhomme de neige, un porc'),
    'reverbere-neige': ('rue', 2900, (4.85, -0.02, 5.15, 5.55, 4.95, 5.85), 0.010, 3000, 512, SOL, [423, 424], 'un réverbère de la rue enneigée'),
    'bal-des-neiges': ('batiments', 2900, (3.6, -0.05, -17.4, 30.6, 18.6, 17.4), 0.075, 40000, 2048, SOL, [422, 303, 304], "le Bal des Neiges, son dôme et son porc d'or"),
    'tram': ('vehicules', 200, 'tram', 0.030, 20000, 2048, SOL, [], 'le tram de Douzi City'),
    'lampadaire-douzi': ('rue', 200, (5.5, -0.02, 5.4, 7.0, 5.9, 6.6), 0.010, 5000, 512, SOL, [], "un lampadaire de l'avenue"),
    'statue-du-porc': ('monuments', 200, (-3.7, -0.02, 79.9, 3.7, 8.2, 90.1), 0.030, 26000, 2048, SOL, [], 'la statue chromée de la Place du Porc'),
    'candelabre': ('rue', 200, (19.0, -0.02, 99.0, 21.0, 7.7, 101.0), 0.013, 6000, 1024, SOL, [], 'un candélabre de la Place du Porc'),
    'ministere-du-porc': ('batiments', 200, (-31, -0.02, 107, 31, 30.4, 134), 0.11, 50000, 2048, SOL, [], 'le Ministère du Porc'),
    'senat-des-taverniers': ('batiments', 200, (-54, -0.02, 62.5, -32.5, 22.5, 107.5), 0.10, 40000, 2048, SOL, [], 'le Sénat des taverniers'),
    'halles': ('batiments', 200, (31.8, -0.02, 63, 53, 22.5, 107), 0.085, 50000, 2048, SOL, [], 'les Halles, fer et verre'),
    'enseigne-geante': ('rue', 200, (-13, -0.02, 54.6, 13, 28, 57.2), 0.045, 40000, 2048, SOL, [], "l'enseigne sur ses deux pylônes"),
    'lettres-douzi-city': ('monuments', 200, None, 0.09, 16000, 1024, SOL, [], 'DOUZI CITY en lettres géantes'),
}
pose = lambda v: (0.5 * (v[:, 0].min() + v[:, 0].max()), v[:, 1].min(), 0.5 * (v[:, 2].min() + v[:, 2].max()))      # l'origine au sol, au milieu
def fiche(dos, nom, cat, quoi, v, n, actions=(), **k):
    p = f'{dos}/{cat}/{nom}.glb'; ko = L.exporter(p, bool(actions)); d = np.ptp(v, 0); fi = dict(nom=nom, categorie=cat, fichier=f'{cat}/{nom}.glb', quoi=quoi, triangles=n, dimensions=[round(float(d[0]), 3), round(float(d[2]), 3), round(float(d[1]), 3)], octets=ko, actions=list(actions), **k)
    json.dump(fi, open(f'{dos}/fiches/{nom}.json', 'w'), ensure_ascii=False); print('FAIT', nom, n, fi['dimensions'], round(ko / 1e6, 2), flush=True)


def scene(tb, bo, non, seul):
    a, b = np.array(bo, F), np.array(non or [0], I); c = np.array(seul or [0], I); M.C.pont_scene(tb, M.ptr(a), len(non), M.ptr(b), len(seul), M.ptr(c))
def decor(nom, dos):
    cat, tb, bo, h, cible, res, non, seul, quoi = DECORS[nom]
    if bo is None or bo == 'tram' or None in bo: bo = boite(nom)
    scene(tb, bo, non, seul); L.vider(); garde = np.vectorize(lambda m: bool(M.C.pont_garde(int(m))), otypes=[bool])
    o, v, f, _ = L.modele(nom, bo[:3], bo[3:], h, cible, res, garder=garde, centrer=pose); fiche(dos, nom, cat, quoi, v, len(f), source='moteur-3d')
def boite(nom):
    if nom == 'tram': scene(200, (0,) * 6, [], []); z = M.C.pont_tram(); return (-1.6, 0.02, z - 7.2, 1.6, 5.85, z + 7.2)
    if nom == 'platines-dj': return (-1.7, 0.51, 8.15, 1.7, 1.30, 9.6)
    if nom == 'enceinte-bal': return (2.9, 0.505, 10.05, 4.5, 3.25, 11.3)
    if nom == 'lettres-porkonia': return (-45, 4.6, 56.4, 45, 22.6, 59.6)
    return (-20, 31.5, -71.6, 68, 50, -68.4)      # DOUZI CITY


def porc(nom, k, dos):
    """Le porc de marche, sans rien changer à sa forme ; un petit squelette pour qu'il marche au pas."""
    M.C.pont_porc(k); L.vider(); o, v, f, _ = L.modele(nom, (-0.75, -0.03, -1.25), (0.75, 1.85, 1.68), 0.011, 14000, 2048)
    arm = bpy.data.armatures.new(nom); a = L.lier(bpy.data.objects.new(nom + '_os', arm)); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT'); os_ = {'corps': ((0, 0.9, -0.5), (0, 0.9, 0.5), None)}
    for n, x, z in (('avant.L', 1, 1), ('avant.R', -1, 1), ('arriere.L', 1, -1), ('arriere.R', -1, -1)): os_[n] = ((0.32 * x, 0.6, 0.55 * z), (0.32 * x, 0.05, 0.55 * z), 'corps')
    for n, (h, t, p) in os_.items(): b = arm.edit_bones.new(n); b.head, b.tail = L.B(np.array(h, float)), L.B(np.array(t, float)); b.parent = arm.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); w = np.clip((0.60 - v[:, 1]) / 0.16, 0, 1); w = w * w * (3 - 2 * w); r = {n: w * ((v[:, 0] > 0) == (h[0] > 0)) * ((v[:, 2] > 0) == (h[2] > 0)) for n, (h, _, p) in os_.items() if p}; r['corps'] = 1 - w
    for n, q in r.items():
        g = o.vertex_groups.new(name=n)
        for i in np.nonzero(q > 0.003)[0]: g.add([int(i)], float(q[i]), 'REPLACE')
    o.parent = a; o.modifiers.new('Squelette', 'ARMATURE').object = a
    N = 28; act = bpy.data.actions.new('marche'); a.animation_data_create(); a.animation_data.action = act      # deux pas en 1,125 s, le pas de la parade
    for n in os_: a.pose.bones[n].rotation_mode = 'QUATERNION'
    for i in range(N + 1):
        ph = 2 * math.pi * i / N; a.pose.bones['corps'].location = a.pose.bones['corps'].bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, 0.06 * abs(math.sin(ph)))); a.pose.bones['corps'].keyframe_insert('location', frame=i + 1)
        for n, x, z in (('avant.L', 1, 1), ('avant.R', -1, 1), ('arriere.L', 1, -1), ('arriere.R', -1, -1)):
            an = math.atan2(0.2 * math.sin(ph) * x * z, 0.46); pb = a.pose.bones[n]; R = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (R.inverted() @ Matrix.Rotation(-an, 3, 'X') @ R).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=i + 1)
    act.use_fake_user = True; a.animation_data.action = None
    for b in a.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
    fiche(dos, nom, 'animaux', 'le porc de marche de la Grande Parade, modèle figé', v, len(f), [dict(nom='marche', images=N + 1)], source='moteur-3d')


def gravure(res=(1536, 192)):
    """DOUZI AMBRÉE, doré, pour le bandeau de la chope : le même texte que dans le moteur."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGBA', res, (232, 184, 84, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', int(res[1] * 0.86)); w = f.getlength('DOUZI AMBRÉE'); t = Image.new('RGBA', (int(w) + 20, res[1]), (232, 184, 84, 0)); ImageDraw.Draw(t).text((10, res[1] * 0.93), 'DOUZI AMBRÉE', font=f, fill=(232, 184, 84, 255), anchor='ls'); return np.asarray(t.resize(res, Image.LANCZOS)).copy()
def chope(nom, fill, foam, lace, drip, dos, quoi, sousbock=True):
    L.vider(); tous, nt = [], 0; e = 0.00012
    def piece(part, h, cible, res, lo, hi):
        M.C.pont_chope(part, fill, foam, lace, drip); return M.surface(lo, hi, h)
    def pose_(n, v, f, m):
        nonlocal nt; v, f = M.alleger(v, f, {'_verre': 16000, '_mousse': 5000}.get(n, 2500), e); _, nn, _ = M.projeter(v, e, 0); me = L.maillage(nom + n, v, f, None, nn); me.materials.append(m); L.lier(bpy.data.objects.new(nom + n, me)); tous.append(v); nt += len(f)
    lo, hi = (-0.062, -0.002, -0.062), (0.105, 0.172, 0.062)
    v, f = piece(0, 0.0011, 0, 0, lo, hi); pose_('_verre', v, f, L.matiere('verre', (0.985, 0.995, 0.99), 0.03, 0, 1.0, 1.5))
    if fill > 0.02:
        v, f = piece(1, 0.0014, 0, 0, (-0.05, 0.010, -0.05), (0.05, 0.172, 0.05)); v2 = v * [1.004, 1, 1.004]; m = L.matiere('douzi-ambree', (0.93, 0.42, 0.055), 0.02, 0, 1.0, 1.34)      # la bière mord un peu dans le verre : pas de lame d'air entre les deux
        pose_('_biere', v, f, m)
    if fill > 0.02 and foam > 0:
        M.C.pont_chope(2, fill, foam, lace, drip); o, v, f, _ = L.modele(nom + '_mousse', (-0.062, 0.010, -0.062), (0.062, 0.235, 0.062), 0.0012, 6000, 1024, e=e); tous.append(v); nt += len(f)
    if sousbock: M.C.pont_chope(3, fill, foam, lace, drip); o, v, f, _ = L.modele(nom + '_sousbock', (-0.063, -0.006, -0.063), (0.063, 0.002, 0.063), 0.0009, 1500, 512, e=e); tous.append(v); nt += len(f)
    # la marque en or, sur le bandeau lisse du haut, du côté opposé à l'objectif du moteur (-z)
    n = 48; a = np.linspace(-1.02, 1.02, n); y0, y1 = 0.1335, 0.1485; r = 0.04775; vv = np.array([[-r * math.sin(x), y, -r * math.cos(x)] for y in (y0, y1) for x in a]); ff = np.array([q for i in range(n - 1) for q in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]); uv = np.array([[i / (n - 1), j] for j in (0, 1) for i in range(n)])
    me = L.maillage(nom + '_marque', vv, ff[:, ::-1], uv); m = L.matiere('or-imprime', (1, 1, 1), 0.28, 1.0); N, K = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = L.image(nom + '_marque', gravure()); K.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); K.new(t.outputs[1], N['Principled BSDF'].inputs['Alpha']); me.materials.append(m); L.lier(bpy.data.objects.new(nom + '_marque', me))
    e_ = bpy.data.objects.new(nom, None); L.lier(e_)
    for o in list(bpy.data.objects):
        if o is not e_: o.parent = e_
    fiche(dos, nom, 'taverne', quoi, np.concatenate(tous), nt, source='moteur-3d/chope.h', note="taille réelle 16,5 cm ; échelle 1,5 à 2,4 près d'un citoyen")


AUTRES = {'porc-de-marche': lambda d: porc('porc-de-marche', 0, d), 'porc-de-marche-or': lambda d: porc('porc-de-marche-or', 1, d), 'porc-de-marche-chrome': lambda d: porc('porc-de-marche-chrome', 2, d),
          'chope-douzi-pleine': lambda d: chope('chope-douzi-pleine', 1.0, 0.8, 0, 1.0, d, 'la Douzi Ambrée, pleine, la mousse qui déborde'), 'chope-douzi-entamee': lambda d: chope('chope-douzi-entamee', 0.62, 0.35, 0.8, 0, d, 'la Douzi Ambrée, entamée'),
          'chope-douzi-vide': lambda d: chope('chope-douzi-vide', 0, 0, 0, 0, d, 'la chope vide', False)}
if __name__ == '__main__':
    dos = sys.argv[1]; k, n = map(int, sys.argv[2].split('/')); os.makedirs(dos + '/fiches', exist_ok=True); seuls = sys.argv[3:]
    for j, nom in enumerate(x for x in [*AUTRES, *DECORS] if not seuls or x in seuls):
        if j % n != k: continue
        try: AUTRES[nom](dos) if nom in AUTRES else decor(nom, dos)
        except Exception as x: print('RATÉ', nom, repr(x), flush=True)
