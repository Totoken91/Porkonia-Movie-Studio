"""La bibliothèque dans une scène Blender, en une ligne par objet.

    import sys; sys.path.append('bibliotheque-3d'); import charger as B
    B.poser('table-taverne', (0, 2))
    k = B.poser('kevin-ranga', (1, 1), lacet=20, action='danse', depart=7)
    B.cligner(k); B.tenir(k, 'chope-douzi-pleine', ech=2)

Mètres, z en haut, façade vers -y, 25 images par seconde. Un objet déjà posé n'est lu qu'une fois : ses copies partagent maillages et textures.
Seul, il sort une scène d'essai : blender -b -P charger.py -- image.png nom [action] [image]"""
import bpy, json, os, math, random, sys
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); _lus = {}; sys.path.append(ICI); import poils
POILS = 1.      # densité des cheveux et du duvet des citoyens ; .3 suffit de loin, dans une foule
CATALOGUE = os.path.join(ICI, 'catalogue.json')
def catalogue():
    if not _lus.get('*'): _lus['*'] = {f['nom']: f for f in json.load(open(CATALOGUE, encoding='utf-8'))}
    return _lus['*']
def chercher(mot=''):
    """Les noms qui contiennent ce mot (nom, catégorie ou description)."""
    return [n for n, f in catalogue().items() if mot.lower() in (n + ' ' + f['categorie'] + ' ' + f['quoi']).lower()]
def _peau(mats):
    for m in mats:      # le canal rouge de la texture « matiere » dit où est la peau : elle laisse passer un peu de lumière
        if not m or not m.node_tree: continue
        n = next((x for x in m.node_tree.nodes if x.type == 'SEPARATE_COLOR'), None); b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if n and b and not b.inputs['Subsurface Weight'].is_linked:
            k = m.node_tree.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .35; m.node_tree.links.new(n.outputs[0], k.inputs[0]); m.node_tree.links.new(k.outputs[0], b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value = (1, .35, .25); b.inputs['Subsurface Scale'].default_value = .02
def _lire(nom):
    if nom in _lus: return _lus[nom]
    f = catalogue()[nom]; bpy.context.scene.render.fps = 25; avant, actes = set(bpy.data.objects), set(bpy.data.actions); p = os.path.join(ICI, f['fichier']); v2 = p.endswith('.blend')
    if v2:      # les citoyens refaits : leurs poils et leurs cheveux poussent au chargement
        with bpy.data.libraries.load(p) as (a, b): b.objects = list(a.objects); b.actions = list(a.actions)
        for o in b.objects: bpy.context.scene.collection.objects.link(o)
        bpy.context.scene.cycles_curves.shape = 'RIBBONS'; poils.habiller(list(b.objects), bpy.context.scene.collection, POILS)
    else: bpy.ops.import_scene.gltf(filepath=p)
    ob = [o for o in bpy.data.objects if o not in avant]
    for o in [o for o in ob if o.name.startswith('Icosphere')]: ob.remove(o); bpy.data.objects.remove(o, do_unlink=True)      # la forme que l'importateur ajoute aux os
    A = {a.name.split('.')[0]: a for a in bpy.data.actions if a not in actes}
    for a in A.values(): a.use_fake_user = True
    if f['categorie'] == 'personnages' and f.get('source') != 'la-repet' and not v2: _peau({s.material for o in ob if o.type == 'MESH' for s in o.material_slots})
    c = bpy.data.collections.get('modèles') or bpy.data.collections.new('modèles')      # hors de la scène : seules les copies se voient
    for o in ob: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
    _lus[nom] = ob, A; return _lus[nom]
def poser(nom, ou=(0, 0, 0), lacet=0, ech=1, action=None, depart=0, vitesse=1.0, rot=None, collection=None):
    """Pose une copie et rend sa racine. lacet en degrés. action en boucle, avancée de « depart » images. rot : trois angles en degrés, à la place du lacet."""
    ob, A = _lire(nom); col = collection or bpy.context.scene.collection; r = bpy.data.objects.new(nom, None); col.objects.link(r); r.empty_display_size = .1; r['asset'] = nom; r.location = (*ou, 0)[:3]; r.rotation_euler = [math.radians(a) for a in (rot or (0, 0, lacet))]; r.scale = (ech,) * 3; cp = {}
    for o in ob: q = o.copy(); q.animation_data_clear(); col.objects.link(q); cp[o] = q
    for o, q in cp.items():
        if o.parent in cp:
            i = o.matrix_parent_inverse.copy(); q.parent = cp[o.parent]
            if o.parent_type == 'BONE': q.parent_type = 'BONE'; q.parent_bone = o.parent_bone; q.matrix_parent_inverse = i      # les cheveux tiennent à l'os de la tête
        else: q.parent = r
        for m in q.modifiers:
            if m.type == 'ARMATURE' and m.object in cp: m.object = cp[m.object]
        if q.type == 'MESH' and q.data.shape_keys: q.data = q.data.copy()      # chacun ses expressions
    if action: jouer(r, action, depart, vitesse)
    return r
def os_de(r): return next((o for o in r.children_recursive if o.type == 'ARMATURE'), None)
def jouer(r, action, depart=0, vitesse=1.0, debut=None):
    """L'action tourne en boucle ; à partir de l'image « debut », elle prend la suite de la précédente avec un fondu de 8 images."""
    a = os_de(r); act = _lire(r['asset'])[1][action]; d = a.animation_data_create(); d.action = None; t = d.nla_tracks.new(); t0, t1 = act.frame_range; s = t.strips.new(action, 0, act); s.action_slot = act.slots[0]; s.scale = 1 / vitesse; s.repeat = 400; s.frame_start = (debut if debut is not None else 0) - depart
    if debut: s.use_animated_influence = True; s.influence = 0; s.keyframe_insert('influence', frame=debut); s.influence = 1; s.keyframe_insert('influence', frame=debut + 8); s.extrapolation = 'HOLD_FORWARD'
    return s
def expression(r, image=None, **formes):
    """expression(k, parle=.6, contents=1, regard_haut=.4) ; avec une image, c'est une clé d'animation."""
    for o in r.children_recursive:
        if o.type == 'MESH' and o.data.shape_keys:
            for f, v in formes.items():
                k = o.data.shape_keys.key_blocks.get(f)
                if k:
                    k.value = v
                    if image is not None: k.keyframe_insert('value', frame=image)
def cligner(r, images=1500, graine=None):
    """Des clignements espacés de 2 à 5 secondes."""
    g = random.Random(graine if graine is not None else r.name); t = g.uniform(5, 70)
    while t < images: [expression(r, int(t) + i, fermes=v) for i, v in ((0, 0), (2, 1), (3, 1), (6, 0))]; t += g.uniform(50, 125)
def tenir(r, nom, main='droite', ech=1.8, prise=(.090, 0, .083), lacet=None, penche=0):
    """Met un objet dans la main ; il la suit et reste droit. prise : le point de l'objet qui va dans la main (l'anse de la chope par défaut)."""
    a = os_de(r); o = poser(nom, ech=ech); p = bpy.data.objects.new(r.name + '_main', None); r.users_collection[0].objects.link(p); p.empty_display_size = .05; c = p.constraints.new('COPY_LOCATION'); c.target = a; c.subtarget = 'main.R' if main == 'droite' else 'main.L'; c.head_tail = .75; b = 0 if main == 'droite' else math.pi
    p.rotation_euler = (0, math.radians(penche), r.rotation_euler.z + b if lacet is None else math.radians(lacet)); o.parent = p; o.location = -Vector(prise) * ech
    for q in o.children_recursive: q.hide_render = q.hide_viewport = 'sousbock' in q.name      # le sous-bock reste sur la table
    return o
def guirlande(nom, a, b, n, **k): return [poser(nom, Vector((*a, 0)[:3]).lerp(Vector((*b, 0)[:3]), i / max(1, n - 1)), **k) for i in range(n)]
if __name__ == '__main__':
    import sys; v = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); r = poser(v[1], action=v[2] if len(v) > 2 else None); s = bpy.context.scene; s.frame_set(int(v[3]) if len(v) > 3 else 12); bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in r.children_recursive if o.type == 'MESH' for c in o.bound_box]; lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)); m, d = (lo + hi) / 2, (hi - lo).length; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .6, .65, 1)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = m + Vector((-.4, -1, .35)).normalized() * d * 1.7; c.rotation_euler = (m - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.clip_end = d * 9; s.camera = c; l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); s.collection.objects.link(l); l.data.energy = 3; l.rotation_euler = (.7, -.5, 0)
    s.render.engine = 'CYCLES'; s.cycles.samples = 32; s.cycles.use_denoising = True; s.render.resolution_x = s.render.resolution_y = 640; s.view_settings.view_transform = 'Standard'; s.render.filepath = os.path.abspath(v[0]); bpy.ops.render.render(write_still=True)
