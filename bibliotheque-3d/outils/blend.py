"""Côté Blender (module bpy) : objets, matières, squelette, mouvements, export .glb. Le moteur a y vers le haut et regarde +z ; Blender a z vers le haut et regarde -y."""
import bpy, os, tempfile, numpy as np, maille as M
from PIL import Image
from mathutils import Matrix
TMP = tempfile.mkdtemp(); FPS = 25
B = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)      # moteur -> Blender
R_ = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)     # Blender -> moteur


def vider():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = 'METRIC'
def lier(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def maillage(nom, v, f, uv=None, n=None, lisse=True):
    """v, f, uv, n dans le repère du moteur ; uv et n par sommet."""
    me = bpy.data.meshes.new(nom); me.from_pydata(B(np.asarray(v, float)).tolist(), [], np.asarray(f).tolist()); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), lisse))
    if uv is not None:
        lay = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); lay.data.foreach_set('uv', np.asarray(uv, np.float32)[li].ravel())
    me.update()
    if n is not None: me.normals_split_custom_set_from_vertices(B(np.asarray(n, float)).tolist())
    return me


def tangentes(me):
    me.calc_tangents(); k = len(me.loops); t = np.empty(k * 3, np.float32); s = np.empty(k, np.float32); n = np.empty(k * 3, np.float32)
    me.loops.foreach_get('tangent', t); me.loops.foreach_get('bitangent_sign', s); me.loops.foreach_get('normal', n); me.free_tangents()
    return np.c_[R_(t.reshape(-1, 3)), s].reshape(-1, 3, 4).astype(np.float32), R_(n.reshape(-1, 3)).reshape(-1, 3, 3).astype(np.float32)


def image(nom, a, couleur=True, q=92, res=None):
    p = os.path.join(TMP, nom + ('.png' if a.shape[2] == 4 else '.jpg')); im = Image.fromarray(a)
    if res and res != im.width: im = im.resize((res, res), Image.LANCZOS)
    im.save(p, **({} if a.shape[2] == 4 else dict(quality=q, subsampling=0))); i = bpy.data.images.load(p); i.name = nom; i.colorspace_settings.name = 'sRGB' if couleur else 'Non-Color'; return i


def matiere_tex(nom, T, res):
    """Une matière PBR d'après les textures peintes. Le canal rouge de « matiere » dit où est la peau (lumière qui traverse) : charger.py s'en sert."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    def tex(k, coul, r):
        t = N.new('ShaderNodeTexImage'); t.image = image(f'{nom}_{k}', T[k], coul, res=r); t.name = k; return t
    L.new(tex('couleur', True, res).outputs[0], b.inputs['Base Color'])
    s = N.new('ShaderNodeSeparateColor'); L.new(tex('matiere', False, res // 2).outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs['Roughness']); L.new(s.outputs[2], b.inputs['Metallic'])
    k = N.new('ShaderNodeNormalMap'); L.new(tex('relief', False, res).outputs[0], k.inputs['Color']); L.new(k.outputs[0], b.inputs['Normal'])
    if 'lumiere' in T: L.new(tex('lumiere', True, res // 2).outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = T['force']
    return m


def matiere(nom, coul, rug=0.5, metal=0.0, trans=0.0, ior=1.5, emi=None, force=1.0, alpha=1.0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*coul, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = ior; b.inputs['Alpha'].default_value = alpha
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = force
    return m


def modele(nom, lo, hi, h, cible, res, e=None, garder=None, centrer=None):
    """Le modèle choisi dans le pont devient un objet Blender peint. centrer : fonction v -> décalage à retirer (l'objet est posé sur l'origine)."""
    e = e or h * 0.3; v, f = M.surface(lo, hi, h, garder); v, f = M.alleger(v, f, cible, e); v, f, uv = M.deplier(v, f, res); _, n, _ = M.projeter(v, e, 0)
    dec = np.zeros(3) if centrer is None else np.asarray(centrer(v), float); me = maillage(nom, v - dec, f, uv, n); me.validate(clean_customdata=False)
    if len(me.polygons) != len(f): raise ValueError('faces perdues')
    T = M.peindre(v, f, uv, res, e, tangentes(me)); me.materials.append(matiere_tex(nom, T, res)); o = lier(bpy.data.objects.new(nom, me)); return o, v, f, T


# ---------------------------------------------------------------- le squelette
def _mat(o):
    m = np.eye(4); q = B(o.astype(float)); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = q[1], q[2], q[3], q[0]
    u, _, w = np.linalg.svd(m[:3, :3]); m[:3, :3] = u @ w; return m
def squelette(nom, taille):
    O = M.os_(); arm = bpy.data.armatures.new(nom); ob = lier(bpy.data.objects.new(nom, arm)); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); rep = [_mat(x) for x in O]
    fin = {8: 9, 7: 8, 10: 11, 11: 12, 13: 14, 14: 15, 16: 17, 17: 18, 1: 2}; L = lambda i: float(np.linalg.norm(O[fin[i], 0] - O[i, 0])) if i in fin else dict(racine=0.25, buste=0.24, tete=0.5, main=0.10, pied=0.13, queue=0.12, oreille=0.26)[M.OS[i].split('.')[0]] * taille
    for i, n in enumerate(M.OS):
        eb = arm.edit_bones.new(n); eb.head = (0, 0, 0); eb.tail = (0, max(L(i), 0.02), 0); eb.matrix = Matrix(rep[i].tolist())
        if M.PARENT[i] >= 0: eb.parent = arm.edit_bones[M.OS[M.PARENT[i]]]
        eb.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
    rep = [np.array(arm.bones[n].matrix_local) for n in M.OS]; return ob, rep


def peau(o, arm, v, f):
    w = M.poids(v); u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); from scipy.sparse import coo_matrix; e = inv[f][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); n = len(u)
    A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; A = coo_matrix(A).multiply(1 / np.asarray(A.sum(1)).clip(1)).tocsr(); x = np.zeros((n, w.shape[1])); x[inv] = w; dur = x.max(1) > 0.999
    dur &= x[:, 3:7].sum(1) > 0.999      # la tête et la queue restent nettes ; ailleurs on lisse les poids le long de la peau, les plis sont plus doux
    for _ in range(14): x = np.where(dur[:, None], x, 0.5 * x + 0.5 * (A @ x))
    w = x[inv]
    k = np.argsort(-w, 1)[:, :4]; q = np.zeros_like(w); np.put_along_axis(q, k, np.take_along_axis(w, k, 1), 1); q /= q.sum(1)[:, None]      # quatre os par point, au plus
    for i, n in enumerate(M.OS):
        g = o.vertex_groups.new(name=n); ix = np.nonzero(q[:, i] > 0.004)[0]
        for x in np.unique(np.round(q[ix, i], 2)): g.add(ix[np.round(q[ix, i], 2) == x].tolist(), float(max(x, 0.01)), 'REPLACE')
    o.parent = arm; md = o.modifiers.new('Squelette', 'ARMATURE'); md.object = arm


def tout_a(o, arm, os_):
    g = o.vertex_groups.new(name=os_); g.add(range(len(o.data.vertices)), 1.0, 'REPLACE'); o.parent = arm; md = o.modifiers.new('Squelette', 'ARMATURE'); md.object = arm


def pieds(o, arm, v):
    for n, c in (('pied.L', v[:, 0] > 0), ('pied.R', v[:, 0] <= 0)): o.vertex_groups.new(name=n).add(np.nonzero(c)[0].tolist(), 1.0, 'REPLACE')
    o.parent = arm; md = o.modifiers.new('Squelette', 'ARMATURE'); md.object = arm


def _quat(R):      # matrices (n,3,3) -> quaternions (w x y z), sans saut de signe
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(R).as_quat()[:, [3, 0, 1, 2]]
    for i in range(1, len(q)):
        if (q[i] * q[i - 1]).sum() < 0: q[i] *= -1
    return q
def mouvement(arm, rep, nom, a, var, temps, pas=1):
    """Une action : les poses du moteur, image par image, écrites os par os. temps : le paramètre du moteur à chaque image."""
    act = bpy.data.actions.new(nom); arm.animation_data_create(); arm.animation_data.action = act
    P = np.stack([np.stack([_mat(x) for x in M.anim(a, var, float(t))[0]]) for t in temps]); n = len(temps); fr = np.arange(n) * pas + 1
    for i, no in enumerate(M.OS):
        pa = M.PARENT[i]; loc = np.linalg.inv(rep[i]) @ P[:, i] if pa < 0 else np.linalg.inv(np.linalg.inv(rep[pa]) @ rep[i]) @ (np.linalg.inv(P[:, pa]) @ P[:, i])
        q = _quat(loc[:, :3, :3]); arm.pose.bones[no].rotation_mode = 'QUATERNION'
        for ch, D in (('rotation_quaternion', q), ('location', loc[:, :3, 3])):
            if ch == 'location' and np.abs(D).max() < 2e-4: continue
            fixe = np.abs(D - D[0]).max() < 1e-4
            for c in range(D.shape[1]):
                fc = act.fcurve_ensure_for_datablock(arm, f'pose.bones["{no}"].{ch}', index=c, group_name=no); X, Y = (fr[:1], D[:1, c]) if fixe else (fr, D[:, c]); fc.keyframe_points.add(len(X)); fc.keyframe_points.foreach_set('co', np.c_[X, Y].astype(np.float32).ravel())
                fc.keyframe_points.foreach_set('interpolation', np.ones(len(X), np.int32)); fc.update()
    act.use_fake_user = True; act.use_frame_range = True; act.frame_start, act.frame_end = 1, int(fr[-1]); arm.animation_data.action = None; return act
def repos(arm):
    for b in arm.pose.bones: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)


# ---------------------------------------------------------------- le visage : des yeux qui tournent, des paupières, une bouche qui s'ouvre
def clef(o, nom, p):
    if not o.data.shape_keys: o.shape_key_add(name='Base')
    k = o.shape_key_add(name=nom, from_mix=False); k.value = 0; k.data.foreach_set('co', B(np.asarray(p, float)).astype(np.float32).ravel()); return k
def _tete():
    O = M.os_()[3]; return lambda p: O[0] + p[:, :1] * O[1] + p[:, 1:2] * O[2] + p[:, 2:3] * O[3]
def _grille(nu, nv, boucle=False):
    f = []
    for j in range(nv - 1):
        for i in range(nu - (0 if boucle else 1)):
            a, b, c, d = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i; f += [(a, b, c), (a, c, d)]
    return np.array(f)
TAILLE_OEIL = 512
def visage(nom, arm, danseur=False):
    c = np.empty(6, np.float32); M.C.pont_yeux(M.ptr(c)); inf = np.empty(5, np.float32); M.C.pont_info(M.ptr(inf)); C0, Ra = c[:3].astype(float), c[3:].astype(float); W = _tete(); out = []
    # les yeux : une calotte d'ellipsoïde, peinte vue de face
    nu, nv, TM = 64, 40, 2.0; th = np.linspace(.004, TM, nv)[:, None]; ph = np.linspace(0, 2 * np.pi, nu, False)[None]; S = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th) * np.ones_like(ph)], -1).reshape(-1, 3); G = _grille(nu, nv, True); uv0 = np.stack([th / TM * np.cos(ph), th / TM * np.sin(ph)], -1).reshape(-1, 2) * 0.49 + 0.5
    v, f, uv, s = [], [], [], []
    for k, cote in enumerate((1, -1)):
        v.append(C0 * [cote, 1, 1] + S * Ra); f.append(G + k * len(S)); uv.append(uv0 * [0.5, 1] + [0.5 * k, 0]); s.append(S)
    n = TAILLE_OEIL; y, x = np.mgrid[0:n, 0:n]; q = (np.stack([x, y], -1) + 0.5) / n * 2 - 1; r = np.linalg.norm(q, axis=-1).clip(1e-6); t = np.minimum(r / 0.98, 1) * TM; e = np.stack([np.sin(t) * q[..., 0] / r, np.sin(t) * q[..., 1] / r, np.cos(t)], -1).reshape(-1, 3).astype(np.float32); im = []
    for cote in (1, -1): o = np.empty_like(e); M.C.pont_oeil_tex(len(e), M.ptr(np.ascontiguousarray(e)), cote, M.ptr(o)); im.append((M.srgb(o) * 255 + 0.5).astype(np.uint8).reshape(n, n, 3)[::-1])
    v, f, uv, s = np.concatenate(v), np.concatenate(f), np.concatenate(uv), np.concatenate(s); no_ = s / Ra; no_ = W(v + 1e-3 * no_ / np.linalg.norm(no_, axis=1)[:, None]) - W(v); me = maillage(nom + '_yeux', W(v), f[:, ::-1], uv, no_ / np.linalg.norm(no_, axis=1)[:, None]); mt = matiere(nom + '_yeux', (1, 1, 1), 0.06); N, L = mt.node_tree.nodes, mt.node_tree.links; ti = N.new('ShaderNodeTexImage'); ti.image = image(nom + '_yeux', np.concatenate(im, 1)); L.new(ti.outputs[0], N['Principled BSDF'].inputs['Base Color']); me.materials.append(mt)
    o = lier(bpy.data.objects.new(nom + '_yeux', me)); cc = np.repeat([C0, C0 * [-1, 1, 1]], len(S), 0); a = 0.42; ca, sa = np.cos(a), np.sin(a)
    for no, Q in (('regard_gauche', [[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]), ('regard_droite', [[ca, 0, -sa], [0, 1, 0], [sa, 0, ca]]), ('regard_haut', [[1, 0, 0], [0, ca, sa], [0, -sa, ca]]), ('regard_bas', [[1, 0, 0], [0, ca, -sa], [0, sa, ca]])): clef(o, no, W(cc + (s @ np.array(Q).T) * Ra))
    tout_a(o, arm, 'tete'); out.append(o)
    # les paupières : une coque qui descend du front ; un liseré sombre au bord (les cils)
    nu, nv = 30, 12; u = np.linspace(-1, 1, nu); lash = inf[4] > 0
    def coque(bord, haut, ep=1.045):      # bord(x) : hauteur du bord (en rayons) selon x ; la coque part de derrière l'oeil et s'arrête au bord ; haut : +1 paupière du dessus, -1 celle du dessous
        P = []
        for j in range(nv + 2):
            for x in u * 0.985:
                r = np.sqrt(1 - x * x); fin = haut * np.arcsin(np.clip(bord(x) / max(r, 0.05), -0.995, 0.995)); k = min(j / (nv - 1), 1); an = 1.95 + (fin - 1.95) * k; g = ep
                if j == nv: g = ep + (0.045 if haut > 0 else 0.015)
                if j == nv + 1: g = ep + 0.01; an -= 0.075 if haut > 0 else 0.03
                P.append([x * g, haut * np.sin(an) * r * g, np.cos(an) * r * g])
        return np.array(P)
    lid0 = (0.050 - 0.085 * 0.35) / 0.056 if danseur else 0.90; sourire, arc = lambda x: -0.42 * (1 - 1.1 * x * x), lambda x: 0.22 * (1 - 2.6 * x * x)      # yeux fermés : la ligne en creux ; yeux contents : la ligne en arc
    formes = {'': (lambda x: lid0, lambda x: -0.97), 'mi_clos': (lambda x: 0.30 - 0.05 * x * x, lambda x: -0.97), 'fermes': (sourire, lambda x: sourire(x) + 0.03), 'contents': (arc, lambda x: arc(x) + 0.03)}
    pts = {k: np.concatenate([C0 * [c_, 1, 1] + coque(b[z], (1, -1)[z], 1.045 - 0.02 * z) * Ra for z in (0, 1) for c_ in (1, -1)]) for k, b in formes.items()}; g = _grille(nu, nv + 2); nq = nu * (nv + 2); G2 = np.concatenate([g, g + nq, g[:, ::-1] + 2 * nq, g[:, ::-1] + 3 * nq]); me = maillage(nom + '_paupieres', W(pts['']), G2)
    sk = inf[1:4].astype(float) * ([0.86, 0.77, 0.91] if danseur else [0.97, 0.92, 0.94]); me.materials.append(matiere(nom + '_paupiere', sk, 0.55)); me.materials.append(matiere(nom + '_cils', (0.06, 0.025, 0.02), 0.6)); nf = len(g); mi = np.zeros(4 * nf, np.int32); mi[:nf] = mi[nf:2 * nf] = np.arange(nf) // (2 * (nu - 1)) >= nv - 1; me.polygons.foreach_set('material_index', mi)
    o = lier(bpy.data.objects.new(nom + '_paupieres', me))
    for k in ('mi_clos', 'fermes', 'contents'): clef(o, k, W(pts[k]))
    tout_a(o, arm, 'tete'); out.append(o)
    if danseur: return out
    # la bouche ouverte : un croissant sombre avec sa langue, fermé (invisible) au repos ; la même taille douce que dans le moteur
    HS = float(Ra[0] / (0.078 * (1 + 0.25 * _oeil()))); nu, nv = 25, 12
    def bouche(op, sm, rond=0.0):
        xe = 0.098 + 0.016 * sm; y0 = 0.032 - 0.016 * sm; y1 = 0.056 + 0.030 * sm; P = []
        for j in range(nv):
            for w in np.linspace(-1, 1, nu):
                k = j / (nv - 1); yt = y0 + (y1 - y0) * w * w; yl = yt - (0.016 + 0.070 * op) * (1 - w * w); x = w * xe * 0.97; y = yt + 0.002 + (yl - yt - 0.002) * k
                if rond: a = np.pi * (1 - (w + 1) / 2); xr = np.cos(a) * 0.034; h = np.sin(a) * 0.032; x, y = xr, -0.002 + h * (1 - 2 * k) 
                P.append([x, y, 0.0])
        return np.array(P) * HS
    formes = {'': None, 'ouverte': bouche(0.42, 0.6), 'parle': bouche(0.12, 0.35), 'rond': bouche(0.3, 0, 1.0)}; pr = {}
    for k in ('ouverte', 'parle', 'rond'):
        p = np.ascontiguousarray(formes[k], np.float32); M.C.pont_tete(len(p), M.ptr(p)); p[:, 2] += 0.0025 * HS; pr[k] = p.astype(float)
    b0 = bouche(0.0, 0.6); b0[:, 1] = np.tile(b0[:nu, 1], nv) - 0.006 * HS; b0[:, 0] *= 0.9; p = np.ascontiguousarray(b0, np.float32); M.C.pont_tete(len(p), M.ptr(p)); p[:, 2] -= 0.012 * HS; g = _grille(nu, nv); uvb = np.stack([np.tile(np.linspace(0, 1, nu), nv), 1 - np.repeat(np.linspace(0, 1, nv), nu)], 1); me = maillage(nom + '_bouche', W(p.astype(float)), g, uvb)
    n = 256; y, x = np.mgrid[0:n, 0:n] / (n - 1.0); a = np.empty((n, n, 3)); a[:] = (0.26, 0.04, 0.06); lg = ((x - 0.5) / 0.30) ** 2 + ((y - 1.02) / 0.42) ** 2 < 1; a[lg] = (0.80, 0.22, 0.26); dn_ = (y < 0.17) & (abs(x - 0.5) < 0.33); a[dn_] = (0.93, 0.90, 0.84); a = (M.srgb(a) * 255).astype(np.uint8)
    mt = matiere(nom + '_bouche', (1, 1, 1), 0.5); N, L = mt.node_tree.nodes, mt.node_tree.links; ti = N.new('ShaderNodeTexImage'); ti.image = image(nom + '_bouche', a); L.new(ti.outputs[0], N['Principled BSDF'].inputs['Base Color']); me.materials.append(mt); o = lier(bpy.data.objects.new(nom + '_bouche', me))
    for k in ('parle', 'ouverte', 'rond'): clef(o, k, W(pr[k]))
    tout_a(o, arm, 'tete'); out.append(o); return out
def _oeil():
    c = np.empty(46, np.float32); e = np.empty(7, np.int32); M.C.pont_cz_lire(M.ptr(c), M.ptr(e)); return float(c[6])


def exporter(chemin, anim=True, moteur=True):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=chemin, export_format='GLB', export_image_format='AUTO', export_apply=False, export_tangents=False, export_animations=anim, export_animation_mode='ACTIONS', export_force_sampling=False, export_morph=True, export_morph_normal=False, export_skins=True, export_extras=True, export_yup=True, export_def_bones=False, export_optimize_animation_size=True, export_reset_pose_bones=True)
    if moteur: import redresser; redresser.redresser(chemin, **redresser.TABLE.get(os.path.basename(chemin)[:-4], {}))      # ce qui vient du moteur sort en miroir
    return os.path.getsize(chemin)
