"""Fabrique un citoyen complet : sculpture, habits, poids des os, expressions, poils, et l'enregistre en .blend.
python fabriquer.py nom[,nom...] [finesse]        (finesse .4 pour un essai rapide)"""
import bpy, sys, os, json, math, time, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.dirname(ICI); sys.path[:0] = [ICI, BIB]
from formes import *; import matieres as X, poils as PL
from corps import *; from corps import B1, B2, C, melc, sym
from garde_robe import Tenue, nom, N_; from coiffes import Coiffe; from casting import CASTING
T0 = time.time()
def dit(*a): print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)
def tuber(lignes, r, k=5, fin=1.):
    """Des tubes en maillage : r au départ, r * fin au bout."""
    V_, F_, n0 = [], [], 0; an = np.linspace(0, 2 * np.pi, k + 1)[:-1]
    for L in lignes:
        L = np.asarray(L, F); m = len(L); T = np.gradient(L, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); a = np.cross(T[0], V(.3, .5, .81)); A = []
        for q in T: a = a - q * (a @ q); a = a / max(np.linalg.norm(a), 1e-9); A.append(a)
        A = np.array(A); B = np.cross(T, A); R = (r * np.linspace(1, fin, m))[:, None, None]; P = L[:, None] + R * (A[:, None] * np.cos(an)[None, :, None] + B[:, None] * np.sin(an)[None, :, None]); i = np.arange((m - 1) * k).reshape(m - 1, k); j = np.roll(i, -1, 1); f = np.concatenate([np.stack([i, j, j + k], -1).reshape(-1, 3), np.stack([i, j + k, i + k], -1).reshape(-1, 3)]); b = [[0, q + 1, q] for q in range(1, k - 1)] + [[(m - 1) * k, (m - 1) * k + q, (m - 1) * k + q + 1] for q in range(1, k - 1)]; V_.append(P.reshape(-1, 3)); F_.append(np.r_[f, np.array(b)] + n0); n0 += m * k
    return np.concatenate(V_).astype(F), np.concatenate(F_)
def chaine(P, r):
    P = reechant(P, r * 1.25); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); L = []; th = np.linspace(0, 2 * np.pi, 13)
    for i, (p, t) in enumerate(zip(P, T)): a = np.cross(t, V(0, 1, 0)); a /= max(np.linalg.norm(a), 1e-6); b = np.cross(t, a); s = (a + b if i % 2 else a - b) / 1.4142; L.append(p + r * (np.cos(th)[:, None] * t * 1. + np.sin(th)[:, None] * s * .62))
    return tuber(L, r * .19, 5)
def tris(f): return f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
RAYONS = np.array([.06, .09, .115, .12, .13, .14, .16, .17, .22, .25])
def coins(p):
    """Les coordonnées de tissage par coin de face : corps et manches gardent chacun les leurs, et la couture du dos ne bave pas."""
    f = tris(np.asarray(p['t'])); a = p['attr']; q = np.asarray(a.get('q', np.zeros((len(p['v']), 3))), F)[f]
    if '_qb' in a: b = a['_bras'][f].mean(1) < 0; q[b] = a['_qb'][f][b]
    x = q[..., 0]; g = x.max(1) - x.min(1); s = g > .20
    if s.any(): r = RAYONS[np.abs(g[s][:, None] / 6.2832 - RAYONS).argmin(1)]; y = x[s]; x[s] = y + (y < 0) * (6.2832 * r)[:, None]
    return q.reshape(-1, 3)
def assembler(nm, P):
    """Plusieurs pièces en un seul objet, chacune avec sa matière et ses attributs."""
    mats, idx, n0, vs, fs, at = [], [], 0, [], [], {}; clef = {a: np.ndim(x) if np.ndim(x) == 1 else np.shape(x)[1] for p in P for a, x in p['attr'].items() if a != 'q' and a[0] != '_'}
    for p in P:
        if p['mat'] not in mats: mats.append(p['mat'])
        f = tris(np.asarray(p['t'])); vs.append(p['v']); fs.append(f + n0); idx.append(np.full(len(f), mats.index(p['mat']))); n0 += len(p['v'])
        for a, d in clef.items(): at.setdefault(a, []).append(np.asarray(p['attr'].get(a, np.zeros((len(p['v']), d) if d > 1 else len(p['v']), F)), F))
    o = objet(nm, np.concatenate(vs), np.concatenate(fs), mats[0], {a: np.concatenate(x) for a, x in at.items()}); [o.data.materials.append(m) for m in mats[1:]]; o.data.polygons.foreach_set('material_index', np.concatenate(idx).astype(np.int32)); o.data.attributes.new('q', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', np.concatenate([coins(p) for p in P]).ravel()); return o
def lier(o, arm, W):
    for k, w in W.items():
        g = o.vertex_groups.new(name=k); q = np.round(w * 40).astype(int)
        for j in np.unique(q):
            if j > 0: g.add(np.flatnonzero(q == j).tolist(), j / 40, 'REPLACE')
    o.parent = arm; m = o.modifiers.new('squelette', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True
def cumul(L):
    """Fusionne les poids de plusieurs pièces mises bout à bout."""
    n = sum(m for _, m in L); R = {}; a = 0
    for W, m in L:
        for k, w in W.items(): R.setdefault(k, np.zeros(n, F))[a:a + m] = w
        a += m
    return R
def cles(o, base, D):
    o.shape_key_add(name='repos', from_mix=False)
    for k, v in D.items(): q = o.shape_key_add(name=k, from_mix=False); q.value = 0; q.data.foreach_set('co', v.astype(F).ravel())
FORMES = ['regard_gauche', 'regard_droite', 'regard_haut', 'regard_bas', 'mi_clos', 'fermes', 'contents', 'parle', 'ouverte', 'rond']
def cils(T, forme, long, serres):
    """Les cils du haut, posés au bord de la paupière : ils la suivent quand elle se ferme."""
    h = {'ouvert': T.haut, 'mi_clos': T.haut * .15 - 4, 'fermes': -17, 'contents': T.haut * .80}[forme]; g = np.random.default_rng(2); L = []; R = T.ro + .0040 * T.ro / .0525; f = np.linspace(0, 1, 6)[:, None]; th = np.radians(h)
    for c in (1, -1):
        for a in np.linspace(-1.15, 1.2, serres): a += g.normal(0, .02); d = V(math.sin(a), -math.cos(a) * math.cos(th), math.cos(a) * math.sin(th)); p = d * R; p[2] += T.biais * math.sin(a) * R; l = T.ro * long * g.uniform(.85, 1.1) * (.5 + .5 * lisse(-1, .9, a)); up = V(.40 * math.sin(a), -.35, math.cos(th * .5) * .8 - .35 * (forme == 'fermes')); q = p + (d * .75 + V(0, -.3, -.12)) * l * f + up * l * .75 * f ** 2; L.append((q + T.oeil) * V(c, 1, 1))
    return tuber(L, .00075 if not T.vr else .0004, 4, .12)
def squelette(nm):
    """Le squelette et les mouvements de l'ancien modèle."""
    avant = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{BIB}/personnages/{nm}.glb'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); act = [a for a in bpy.data.actions if a not in avant]
    for o in [o for o in bpy.data.objects if o != arm]: bpy.data.objects.remove(o, do_unlink=True)
    for a in list(act):
        if any(k in a.name.lower() for k in ('key', 'shape')): act.remove(a)
    if arm.animation_data: arm.animation_data.action = None; [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
    for b in arm.pose.bones: b.matrix_basis.identity(); b.custom_shape = None
    ech = arm.data.bones['tete'].head_local.z / .903; return arm, act, ech
def construire(nm, fe=1.):
    s = CASTING[nm]; arm, act, ech = squelette(nm); N_[0] = 0; vr = s['tete'].get('look') == 'vrai'; T = Tete(**s['tete']); corps = Corps(s.get('gros', 0)); peau = C(s['peau']); h = .0022 / fe ** .4; O = []
    MP = X.peau('peau', 1.9 if vr else 1., .6 if vr else 0., .25 if vr else .40)
    # --- la tête
    v, t = mailler(T, (-.50, -.47, .885), (.50, .30, 1.66), h * .8); v, t = alleger(v, t, int(120000 * fe), T); col = T.couleurs(v, peau); w = T.poids_oreilles(v); M0 = v + T.machoire(v, 0.); hors = lisse(.070, .100, np.linalg.norm(v - T.groin, axis=1)) * (np.linalg.norm(sym(v) - T.oeil, axis=1) > T.ro + .009) * (v[:, 2] > .955); lev = T.fente(v); hors = hors * (1 - (np.abs(lev[0]) < .016) * (np.abs(v[:, 0]) < T.wb) * (lev[2] < .02) * (lev[2] > -.03)); cf = Coiffe(T, v, t, h)
    if s.get('chapeau'): cf.chapeau(*s['chapeau'])
    if s.get('cheveux') and s['cheveux'][0]: cf.cheveux(*s['cheveux'])
    ch = s.get('cheveux', ('', '#6A3C1A'))[1]; so = s.get('sourcils', {}); cf.sourcils(so.get('coul', X_sombre(ch)), so.get('force', 1.), so.get('forme', 0.))
    if s.get('moustache'): cf.moustache(*s['moustache'])
    if s.get('lunettes') is not None: cf.lunettes(**s['lunettes'])
    if s.get('anneaux'): cf.boucles_oreilles(s['anneaux'])
    ca = (cf.cache(v) > 0) if cf.cache else np.ones(len(v)); hors = hors * ca; ps = MP
    tete = objet('tete', monde(M0), t, ps, {'c_peau': col, 'corne': np.zeros(len(v)), 'duvet': hors * (w[0] < .5) * (w[1] < .5), 'duvet_g': hors * (w[0] >= .5), 'duvet_d': hors * (w[1] >= .5), 'racine': cf.racine})
    cles(tete, M0, {'parle': monde(v + T.machoire(v, .020)), 'ouverte': monde(v + T.machoire(v, .044, -.04)), 'rond': monde(v + T.machoire(v, .030, -.24)), 'contents': monde(v + T.machoire(v, 0., .05, .010))}); z = monde(M0)[:, 2]; k = lisse(.875, .945, z); lier(tete, arm, {'buste': 1 - k, 'oreille.L': w[0] * k, 'oreille.R': w[1] * k, 'tete': k * (1 - w[0]) * (1 - w[1])}); O.append(tete); dit('tête', len(t))
    # --- yeux, paupières et cils, langue
    MO = X.oeil('oeil', s.get('iris', '#7A4A24'), s.get('bord', '#24130A'), '#F4EEE6' if not vr else '#E9DCCB', pup=.47 if not vr else .40, ir=.86 if not vr else .95, rose=.04 if not vr else .9); a, f, an, q = T.globe(); y = objet('yeux', monde(a), f, MO, {'a': an, 'q': q}); g = lambda x, z: monde(T.globe(x, z)[0]); cles(y, a, {'regard_gauche': g(.55, 0), 'regard_droite': g(-.55, 0), 'regard_haut': g(0, .42), 'regard_bas': g(0, -.42)}); lier(y, arm, {'tete': np.ones(len(a), F)}); O.append(y)
    def pp(fo): a, f, _ = T.paupieres(fo); b, k = cils(T, fo, s.get('cils', .24 if not vr else .5), s.get('ncils', 34 if not vr else 50)); return a, f, b, k
    a, f, b, k = pp('ouvert'); cr = melc(np.repeat(peau[None], len(a), 0), peau * V(.90, .60, .58), np.full(len(a), .45 if not s.get('fard') else 0.)); cr = cr if not s.get('fard') else melc(cr, C(s['fard']), np.full(len(a), .75)); pa = assembler('paupieres', [dict(v=monde(a), t=f, mat=MP, attr={'c_peau': cr, 'corne': np.zeros(len(a), F)}), dict(v=monde(b), t=k, mat=X.M('cils', Base_Color=lin('#2A160E' if not vr else '#E9D3B0'), Roughness=.4).m, attr={})])
    cles(pa, a, {fo: monde(np.r_[pp(fo)[0], pp(fo)[2]]) for fo in ('mi_clos', 'fermes', 'contents')}); lier(pa, arm, {'tete': np.ones(len(a) + len(b), F)}); O.append(pa)
    # --- mains, pieds, queue
    P = []; rouge = peau * V(.94, .74, .72); f = lambda q: main(q)[0]; v, t = mailler(f, (-.80, -.18, .42), (.80, .08, .82), h); v, t = alleger(v, t, int(26000 * fe), f); k = main(v)[1]; P.append(dict(v=v, t=t, mat=MP, attr={'c_peau': melc(np.repeat(peau[None], len(v), 0), rouge, .5 * lisse(0, 1, B1(v, 20))), 'corne': k, 'duvet': (k < .1) * 1.}, W=poids(v, 'bras')))
    if not s.get('baskets'): v, t = mailler(sabot, (-.23, -.16, 0), (.23, .10, .22), h); v, t = alleger(v, t, int(20000 * fe), sabot); k = 1 - lisse(.072, .078, v[:, 2] - .15 * (v[:, 1] + .03)); P.append(dict(v=v, t=t, mat=MP, attr={'c_peau': np.repeat(peau[None], len(v), 0), 'corne': k}, W=poids(v, 'jambe')))
    if s.get('jambes'): f = lambda q: corps.jambes(q, (.085, .062, .055)); v, t = mailler(f, (-.26, -.16, .09), (.26, .14, .42), h * 1.4); v, t = alleger(v, t, int(9000 * fe), f); P.append(dict(v=v, t=t, mat=MP, attr={'c_peau': np.repeat(peau[None], len(v), 0)}, W=poids(v, 'jambe')))
    if s.get('bras_nus'): f = lambda q: np.maximum(corps.bras(q, (.060, .050, .040)), .20 - np.abs(q[:, 0])); v, t = mailler(f, (-.60, -.14, .58), (.60, .12, .90), h * 1.3); v, t = alleger(v, t, int(12000 * fe), f); P.append(dict(v=v, t=t, mat=MP, attr={'c_peau': np.repeat(peau[None], len(v), 0), 'duvet': np.ones(len(v))}, W=poids(v, 'bras')))
    Q = queue(); v, t = mailler(Q, (-.06, .16, .38), (.06, .36, .58), h); v, t = alleger(v, t, int(4000 * fe), Q); P.append(dict(v=v, t=t, mat=MP, attr={'c_peau': np.repeat(peau[None], len(v), 0)}, W={'queue': np.ones(len(v), F)}))
    m = assembler('membres', P); lier(m, arm, cumul([(p['W'], len(p['v'])) for p in P])); O.append(m); dit('membres')
    # --- les habits
    te = Tenue(corps, .0030 / fe ** .4, fe); s['habits'](te)
    if s.get('baskets'): te.baskets(*s['baskets'])
    if te.fils: L = [np.stack([l[0], l[len(l) // 2], l[-1]]) for l in te.fils]; te.P.append(dict(nom='coutures', tubes=L, r=.00085, k=4, mat=X.coton('fil', te.fil_c), sorte='habit'))
    dit('habits', len(te.P)); P, seuls = [], []; fo = {p['sur'] for p in cf.poils if p.get('sur')}
    for p in te.P + [dict(p, tete=1) for p in cf.N.P]:
        if 'tubes' in p: p['v'], p['t'] = tuber(p['tubes'], p['r'], p.get('k', 7)); p['attr'] = {}
        if 'maillons' in p: p['v'], p['t'] = chaine(p['maillons'], p['r']); p['attr'] = {}
        if p.get('tete'): p['v'] = monde(p['v']); p['W'] = {'tete': np.ones(len(p['v']), F)}
        else:
            W = poids(p['v'], p['sorte'])
            if p.get('rigide'): W = {k: np.full(len(p['v']), w.mean(), F) for k, w in W.items()}
            p['W'] = W
        (seuls if p['nom'] in fo else P).append(p)
    m = assembler('habits', P); lier(m, arm, cumul([(p['W'], len(p['v'])) for p in P])); O.append(m)
    v = np.concatenate([p['v'] for p in P]); q = np.round(20 * np.exp(-(np.linalg.norm((sym(v) - V(.215, 0, .70)) * V(1, .6, 1), axis=1) / .075) ** 2)).astype(int); g = m.vertex_groups.new(name='aisselle'); [g.add(np.flatnonzero(q == j).tolist(), j / 20, 'REPLACE') for j in range(1, 21)]; cs = m.modifiers.new('plis', 'CORRECTIVE_SMOOTH'); cs.vertex_group = 'aisselle'; cs.iterations = 16; cs.factor = .6; cs.smooth_type = 'LENGTH_WEIGHTED'      # le tissu se plie sous le bras au lieu de se froisser
    for p in seuls: o = assembler(p['nom'], [p]); lier(o, arm, p['W']); O.append(o)
    # --- les poils : seulement les mèches guides, le reste pousse au chargement
    R = []; D = X.poil('duvet', s.get('duvet') or ('#FFE3D0' if not vr else '#F4DDBF'), .5 if not vr else .35, .1, transp=.35 if not vr else 0.); mats = dict(cf.mats, duvet=D); n, lo, r = (150000, .0092, .000055) if not vr else (60000, .021, .000105); base = dict(type='duvet', nom='duvet', mat='duvet', sur='tete', couche=.75 if not vr else .82, long=lo, r=r)
    for a, os_n, k in (('duvet', 'tete', .62), ('duvet_g', 'oreille.L', .19), ('duvet_d', 'oreille.R', .19)): R.append(dict(base, poids=a, os=os_n, n=int(n * k)))
    for p in cf.poils:
        q = dict(p, mat=p['mat'])
        if 'guides' in q: q['guides'] = [round(float(x), 5) for x in monde(np.asarray(q['guides'], F).reshape(-1, 3)).ravel()]; q['libre'] = round(q['libre'] * KT, 5) if q.get('libre') else 0; q['r'] = p['r'] * 1.15; q['fou'] = p.get('fou', .0014) * KT; q['frise'] = p.get('frise', 0) * KT
        R.append(q)
    arm['poils'] = json.dumps(R); port = bpy.data.meshes.new('porte_poils'); port.from_pydata([(0, 0, .5)], [], []); [port.materials.append(m) for m in mats.values()]
    for n_, m in mats.items(): m.name = n_
    # le nom des matières peut être suivi de .001 : on garde celui qui est réellement donné
    po = bpy.data.objects.new('x_poils', port); bpy.context.scene.collection.objects.link(po); po.parent = arm; O.append(po)
    # --- l'os de l'oreille part de la nouvelle oreille
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for c, o in zip('LR', T.or_): e = arm.data.edit_bones['oreille.' + c]; i = np.argmin(np.abs(o.uv[:, 0] - .08) + np.abs(o.uv[:, 1])); p = monde(o.t.data[i][None].astype(F))[0] * ech; d = e.tail - e.head; e.use_connect = False; e.head = p; e.tail = e.head + d
    bpy.ops.object.mode_set(mode='OBJECT')
    if abs(ech - 1) > .004:
        for o in O:
            m = o.data; n = len(m.vertices); q = np.empty(n * 3, F); m.vertices.foreach_get('co', q); m.vertices.foreach_set('co', q * ech)
            for kb in (m.shape_keys.key_blocks if m.shape_keys else []): kb.data.foreach_get('co', q); kb.data.foreach_set('co', q * ech)
        for q in R:
            for a in ('long', 'r', 'libre', 'fou', 'frise'):
                if q['type'] == 'meches' and a in q or a in ('long', 'r') and a in q: q[a] *= ech
            if 'guides' in q: q['guides'] = [round(x * ech, 5) for x in q['guides']]
        arm['poils'] = json.dumps(R)
    arm['porkonia'] = nm; arm.name = nm; dit('assemblé'); return arm, O, act
def X_sombre(c): from garde_robe import assombrir; return assombrir(c, .62)
def enregistrer(nm, arm, O, act):
    def arrondi(d, champ, k, pas): q = np.empty(len(d) * k, F); d.foreach_get(champ, q); d.foreach_set(champ, np.round(q * pas) / pas)      # des nombres ronds se compriment bien mieux
    for o in O:
        m = o.data; a = m.attributes.get('repos')
        if a: m.attributes.remove(a)
        arrondi(m.vertices, 'co', 3, 2 ** 15); [arrondi(b.data, 'co', 3, 2 ** 15) for b in (m.shape_keys.key_blocks if m.shape_keys else [])]
        for a in m.attributes:
            c = {'FLOAT': ('value', 1), 'FLOAT_VECTOR': ('vector', 3), 'FLOAT_COLOR': ('color', 4)}.get(a.data_type)
            if c and a.name != 'position': arrondi(a.data, *c, 2 ** (13 if a.name in ('q', 'qb', 'raie', 'raieb', 'bras') else 8))
    d = f'{BIB}/personnages/{nm}.blend'; bpy.data.libraries.write(d, {arm, *O, *act}, compress=True, fake_user=True); return os.path.getsize(d)
if __name__ == '__main__':
    fe = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
    for nm in (CASTING if sys.argv[1] == 'tous' else sys.argv[1].split(',')): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 25; arm, O, act = construire(nm, fe); print('FAIT', nm, sum(len(o.data.polygons) for o in O), round(enregistrer(nm, arm, O, act) / 1e6, 2), 'Mo', flush=True)
