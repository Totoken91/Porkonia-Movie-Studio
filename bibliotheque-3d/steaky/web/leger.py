"""Steaky léger pour la 3D en direct : maillages réduits, détails cuits dans les textures, squelette gardé.
usage : leger.py <steaky.blend> <peintures> <dossier de sortie>      donne steaky.glb"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI))
import bpy, numpy as np
from PIL import Image
import scene as S, steaky as K
from forme import *
Image.MAX_IMAGE_PIXELS = None
blend, D, OU = map(os.path.abspath, sys.argv[1:4]); os.makedirs(OU, exist_ok=True)
s, cam, r = S.monter(blend, D, 400, 300, 1); s.cycles.use_denoising = False; s.cycles.samples = 1; s.cycles.use_adaptive_sampling = False; O = bpy.data.objects; col = s.collection.objects
def seul(*L, actif=None):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = actif or L[0]
def reduire(o, ratio):
    q = o.copy(); q.data = o.data.copy(); col.link(q); [q.modifiers.remove(m) for m in list(q.modifiers) if m.type == 'ARMATURE']; seul(q); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; bpy.ops.object.modifier_move_to_index(modifier='d', index=len(q.modifiers) - 1); [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(q.modifiers)]; return q
def os_sur(o): o.parent = r; o.modifiers.new('os', 'ARMATURE').object = r
def poser_uv(o, U, nom='cuit'):
    [o.data.uv_layers.remove(l) for l in list(o.data.uv_layers)]; o.data.uv_layers.new(name=nom).data.foreach_set('uv', np.asarray(U, np.float32).ravel())
def coins(o):
    m = o.data; v = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', v); i = np.empty(len(m.loops), 'i'); m.loops.foreach_get('vertex_index', i); return v.reshape(-1, 3), i.reshape(-1, 3)
def image(nom, n, brut): im = bpy.data.images.new(nom, n[0], n[1], float_buffer=False); im.colorspace_settings.name = 'Non-Color' if brut else 'sRGB'; return im
def emettre(mats, quoi):
    """Remplace un instant la matière par la valeur à cuire ; rend de quoi la remettre."""
    A = []
    for m in mats:
        T = m.node_tree; b = next(n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'); so = next(n for n in T.nodes if n.type == 'OUTPUT_MATERIAL'); av = so.inputs[0].links[0].from_socket; e = T.nodes.new('ShaderNodeEmission')
        def brancher(nom, dest, coul=False):
            p = b.inputs[nom]
            if p.links: T.links.new(p.links[0].from_socket, dest)
            else: dest.default_value = p.default_value
        if quoi == 'couleur': brancher('Base Color', e.inputs[0])
        else: c = T.nodes.new('ShaderNodeCombineColor'); brancher('Roughness', c.inputs[1]); brancher('Metallic', c.inputs[2]); T.links.new(c.outputs[0], e.inputs[0])
        T.links.new(e.outputs[0], so.inputs[0]); A.append((T, av, so))
    return A
def cuire(haut, bas, nom, n, extr=.0016, rayon=.005):
    """Couleur, rugosité et relief du modèle détaillé, posés sur le modèle léger."""
    m = bpy.data.materials.new(nom); T = m.node_tree; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED'); bas.data.materials.clear(); bas.data.materials.append(m); bas.data.polygons.foreach_set('material_index', np.zeros(len(bas.data.polygons), 'i')); mats = {x for o in haut for x in o.data.materials}; sorties = {}
    for quoi, taille in (('couleur', n), ('orm', [k // 2 for k in n]), ('relief', n)):
        im = image(nom + '_' + quoi, taille, quoi != 'couleur'); t = T.nodes.new('ShaderNodeTexImage'); t.image = im; T.nodes.active = t; A = emettre(mats, quoi) if quoi != 'relief' else []; seul(*haut, bas, actif=bas)
        bpy.ops.object.bake(type='NORMAL' if quoi == 'relief' else 'EMIT', use_selected_to_active=True, cage_extrusion=extr, max_ray_distance=rayon, margin=12, use_clear=True)
        for Q, av, so in A: Q.links.new(av, so.inputs[0])
        if quoi == 'relief' and nom == 'langue':      # à l'extrême pointe, les facettes trop fines donnent des creux qui n'existent pas
            p = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(p); p = p.reshape(-1, 4); f = p[:, 2] < .88; p[f, :3] = .5, .5, 1; im.pixels.foreach_set(p.ravel()); print('creux effacés', f.mean().round(5))
        im.filepath_raw = f'{OU}/{im.name}.png'; im.file_format = 'PNG'; im.save(); sorties[quoi] = t; print('cuit', im.name, flush=True)
    relier(T, b, sorties); return m
def relier(T, b, t):
    if 'couleur' in t: T.links.new(t['couleur'].outputs[0], b.inputs['Base Color'])
    if 'orm' in t: c = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(t['orm'].outputs[0], c.inputs[0]); T.links.new(c.outputs[1], b.inputs['Roughness']); T.links.new(c.outputs[2], b.inputs['Metallic'])
    if 'relief' in t: q = T.nodes.new('ShaderNodeNormalMap'); T.links.new(t['relief'].outputs[0], q.inputs[1]); T.links.new(q.outputs[0], b.inputs['Normal'])
def simple(nom, coul=(1, 1, 1), rug=.5, met=0., **imgs):
    m = bpy.data.materials.new(nom); T = m.node_tree; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*coul, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; t = {}
    for k, p in imgs.items(): x = T.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(p); x.image.colorspace_settings.name = 'sRGB' if k == 'couleur' else 'Non-Color'; t[k] = x
    relier(T, b, t); return m
def habiller(o, m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), 'i'))
def converties(nom, n, echelle):
    """Peintures déjà posées à plat : on les réduit et on change le relief en carte de normales. echelle : mètres par côté d'image."""
    p = f'{OU}/{nom}_'; Image.open(f'{D}/{nom}_couleur.png').convert('RGB').resize((n, n), 3).save(p + 'couleur.png'); R = np.asarray(Image.open(f'{D}/{nom}_reglages.png').convert('RGB').resize((n // 2, n // 2), 3)).copy(); R[..., 0] = 255; R[..., 2] = 0; Image.fromarray(R).save(p + 'orm.png')
    h = np.asarray(Image.open(f'{D}/{nom}_relief.png')).astype('f') / 65535; k = len(h) // n; h = h[:n * k, :n * k].reshape(n, k, n, k).mean((1, 3)) * .004; g = echelle / n; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * g); dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * g); N = np.stack([-dx, -dy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); Image.fromarray(((N * .5 + .5) * 255).round().astype(np.uint8)).save(p + 'relief.png'); return {q: p + q + '.png' for q in ('couleur', 'orm', 'relief')}
GARDE = []; K.regard(r, (0, 0)); [setattr(b, 'rotation_euler', (0, 0, 0)) for b in r.pose.bones]; bpy.context.view_layer.update()      # yeux fermés : la pose de repos des paupières
# --- la viande : devant, dos et tranche de gras, chacun à sa place dans la même image ---
h = O['steaky_chair']; q = reduire(h, .034); v, t = coins(q); print('viande', len(t)); w = (v - np.array(K.monde(np.zeros((1, 3)))[0])) @ np.linalg.inv(np.array([K.monde(e_) - K.monde(np.zeros(3)) for e_ in np.eye(3)])); P = w[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
c = P.mean(1); cc = boucle(CONTOUR, 60); from scipy.spatial import cKDTree
d, i = cKDTree(cc).query(c[:, [0, 2]]); avant = (n[:, 1] < -.55) | ((d > .016) & (c[:, 1] < .055)); dos = ~avant & ((n[:, 1] > .55) | (d > .016)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([cc, cc[:1]]), axis=0), axis=1))]
_, j = cKDTree(cc).query(P[..., [0, 2]].reshape(-1, 2)); a = (L[j] / L[-1]).reshape(-1, 3); a += a.max(1, keepdims=True) - a > .5; x0, x1, z0, z1 = v[:, 0].min() , v[:, 0].max(), w[:, 2].min(), w[:, 2].max(); g = max(x1 - x0, z1 - z0) * 1.01; U = np.zeros((len(t), 3, 2)); plan = np.stack([(P[..., 0] - x0) / g, (P[..., 2] - z0) / g], -1)
U[avant] = plan[avant] * .70 + [.004, .296]; U[dos] = plan[dos] * [-.33, .33] + [.985, .66]; bd = ~avant & ~dos; y = np.clip((P[..., 1] + .03) / .13, 0, 1); U[bd] = np.stack([a[bd] * .80 + .004, y[bd] * .27 + .006], -1); poser_uv(q, U); cuire([h], q, 'viande', (3072, 3072)); os_sur(q); GARDE.append(q); print('devant', avant.sum(), 'dos', dos.sum(), 'tranche', bd.sum())
# --- la langue : la même grille, une ligne sur quatre ---
h = O['steaky_langue']; m = h.data; nq = len(m.polygons); f0 = np.empty(8, 'i'); m.loops.foreach_get; e = np.empty(len(m.loops), 'i'); m.loops.foreach_get('vertex_index', e); e = e.reshape(-1, 4); pas = np.abs(np.diff(e[0], append=e[0][0])); lg = int(pas.max()); nl = len(m.vertices) // lg; print('langue', nl, lg, len(m.vertices), e[0])
q = reduire(h, .13); print('langue', len(q.data.polygons)); cuire([h], q, 'langue', (2048, 2048)); os_sur(q); GARDE.append(q)
# --- les yeux ---
blanc = simple('blanc', rug=.3, couleur=f'{D}/blanc_couleur.png'); iris = simple('iris', rug=.6, couleur=f'{D}/iris_couleur.png'); corn = simple('cornee', rug=.03)
for c_ in 'gd':
    for nm, m_, k in (('blanc_', blanc, .2), ('iris_', iris, .3), ('cornee_', corn, .2)): q = reduire(O[nm + c_], k); habiller(q, m_); os_sur(q); GARDE.append(q)
P_ = []
for i, nm in enumerate(('paup_haut_g', 'paup_haut_d', 'paup_bas_g', 'paup_bas_d')):
    q = reduire(O[nm], .22); l = q.data.uv_layers[0].data; u = np.empty(len(l) * 2, 'f'); l.foreach_get('uv', u); u = u.reshape(-1, 2); u = (u - u.min(0)) / (u.max(0) - u.min(0)) * .47 + .015 + np.array([i % 2, i // 2]) * .5; poser_uv(q, u); P_.append(q)
seul(*P_); bpy.ops.object.join(); q = bpy.context.object; cuire([O[x] for x in ('paup_haut_g', 'paup_haut_d', 'paup_bas_g', 'paup_bas_d')], q, 'paupieres', (1024, 1024), .0006, .0015); os_sur(q); GARDE.append(q)
# --- le décor ---
q = reduire(O['assiette'], .16); habiller(q, simple('assiette', **converties('assiette', 2048, .44))); GARDE.append(q)
V, Q = S.lathe(S.arrondi([(1e-4, 0), (.62, 0), (.625, -.004), (.625, -.05), (.60, -.056), (1e-4, -.056)], .006), 160); c, s_ = math.cos(.10), math.sin(.10); q = K.objet('table', V, Q, [simple('bois', **converties('bois', 2048, 1.6))], {'plan': np.stack([V[:, 0] * c - V[:, 1] * s_, V[:, 0] * s_ + V[:, 1] * c + V[:, 2] * 1.], 1) / 1.6 + .37}); GARDE.append(q)
q = reduire(O['jus'], .25); habiller(q, simple('jus', (.3, .01, .01), .05)); GARDE.append(q)
fers = [o for o in O if o.type == 'MESH' and o.name.split('.')[0] in ('socle', 'corps_balance', 'pied', 'lunette', 'axe', 'plateau', 'tige')]; L = [reduire(o, 1. if len(o.data.polygons) < 700 else .5) for o in fers]
for o in L: o.location = 0, 0, 0; o.rotation_euler = 0, 0, 0; [o.data.uv_layers.remove(l) for l in list(o.data.uv_layers)]
for o in fers: o.location = 0, 0, 0; o.rotation_euler = 0, 0, 0
seul(*L); bpy.ops.object.join(); q = bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.update(); cuire(fers, q, 'balance', (2048, 2048), .0008, .002); q.location = .305, .30, 0; q.rotation_euler.z = -.32; GARDE.append(q)
for nm, m_ in (('cadran', simple('cadran', rug=.5, couleur=f'{D}/cadran_couleur.png')), ('aiguille', simple('noir', (.012, .011, .012), .4))): q = O[nm]; habiller(q, m_); GARDE.append(q)
L = [reduire(O[x], k) for x, k in (('chope', .5), ('anse', .6))]; seul(*L); bpy.ops.object.join(); q = bpy.context.object; habiller(q, simple('verre', rug=.02)); GARDE.append(q)
for nm, m_ in (('biere', simple('biere', (.80, .34, .04), .05)), ('mousse', simple('mousse', (.93, .88, .76), .6))): q = reduire(O[nm], .5); habiller(q, m_); GARDE.append(q)
for o in GARDE:
    for a in [a.name for a in o.data.attributes if a.name in ('avant', 'arriere', 'gorge', 'lisere')]: o.data.attributes.remove(o.data.attributes[a])
    o.name = 'w_' + o.data.materials[0].name; print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
K.regard(r, (0, 0)); [setattr(b, 'rotation_euler', (0, 0, 0)) for b in r.pose.bones]; seul(*GARDE, r)
bpy.ops.export_scene.gltf(filepath=f'{OU}/steaky.glb', export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=88, export_animations=False, export_skins=True, export_rest_position_armature=True, export_tangents=False, export_yup=True, export_all_influences=False, export_def_bones=False); print('glb', os.path.getsize(f'{OU}/steaky.glb') / 1e6)
