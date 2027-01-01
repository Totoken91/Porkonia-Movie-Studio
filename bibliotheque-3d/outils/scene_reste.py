"""Ce qu'une scène contient en plus des pièces (terrain, appareils, feuilles) : une pièce de plus, « reste ».   python scene_reste.py <nom>"""
import bpy, json, sys
D = '/tmp/loupe/scn/' + sys.argv[1] + '/'; bpy.ops.wm.open_mainfile(filepath=D + 'reste.blend'); sc = bpy.context.scene
bpy.ops.object.select_all(action='DESELECT')
for o in list(sc.objects):
    if o.instance_type == 'COLLECTION': o.select_set(True); bpy.context.view_layer.objects.active = o
if bpy.context.selected_objects: bpy.ops.object.duplicates_make_real()
for o in list(sc.objects):
    if o.type not in ('MESH', 'CURVE') or o.hide_render or (o.type == 'MESH' and (any(m and m.name.startswith('fumee') for m in o.data.materials) or o.data.name.startswith('jeton:'))): bpy.data.objects.remove(o)
# les couleurs calculées par Blender (campagne, cour) deviennent des images
for o in list(sc.objects):
    if o.name not in ('campagne', 'cour'): continue
    n = 4096 if o.name == 'campagne' else 2048; im = bpy.data.images.new('carte-' + o.name, n, n); d = o.data; u0 = d.uv_layers[0].name if d.uv_layers else None
    if not d.uv_layers: u = d.uv_layers.new(name='carte'); P = [v.co for v in d.vertices]; a, b = (min(p[i] for p in P) for i in (0, 1)); A, B = (max(p[i] for p in P) for i in (0, 1)); [setattr(u.data[i], 'uv', ((P[l.vertex_index].x - a) / (A - a), (P[l.vertex_index].y - b) / (B - b))) for i, l in enumerate(d.loops)]
    print(o.name, 'uv', [[round(f([l.uv[k] for l in d.uv_layers[0].data]), 2) for k in (0, 1)] for f in (min, max)])
    for u_ in d.uv_layers[0].data: u_.uv = min(.9995, max(.0005, u_.uv[0])), min(.9995, max(.0005, u_.uv[1]))
    m = d.materials[0]; T = m.node_tree; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED'); ou = next(x for x in T.nodes if x.type == 'OUTPUT_MATERIAL'); e = T.nodes.new('ShaderNodeEmission'); T.links.new(b.inputs['Base Color'].links[0].from_socket, e.inputs[0]); T.links.new(e.outputs[0], ou.inputs[0]); i = T.nodes.new('ShaderNodeTexImage'); i.image = im; T.nodes.active = i
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; bpy.ops.object.bake(type='EMIT', margin=8); T.links.new(b.outputs[0], ou.inputs[0]); T.links.new(i.outputs[0], b.inputs['Base Color']); im.pack()
gravier = bpy.data.materials.new('gravier'); gravier.use_nodes = True; gravier.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .095, .085, 1); gravier.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95
for o in sc.objects:
    if o.type == 'MESH' and not o.data.materials: o.data.materials.append(gravier)
for m in bpy.data.materials:
    if not m.node_tree: continue
    T = m.node_tree; b = next((n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'), None); print('  ', m.name, [round(x, 2) for x in b.inputs['Base Color'].default_value[:3]] if b else None, [q.name + '<' + q.links[0].from_node.type for q in b.inputs if q.is_linked] if b else None)
    for q in b.inputs if b else ():
        if q.is_linked and q.links[0].from_node.type != 'TEX_IMAGE': T.links.remove(q.links[0])
if sys.argv[1] in ('couennefort', 'ville'): __import__('sys').path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'scene_plaine.py'), encoding='utf-8').read())
bpy.context.view_layer.update(); n = len(sc.objects); print(n, 'objets', sum(len(o.data.polygons) for o in sc.objects if o.type == 'MESH'), 'faces')
if n:
    bpy.ops.export_scene.gltf(filepath=D + 'reste.glb', export_format='GLB', export_apply=True, export_lights=False, export_cameras=False, export_animations=False)
    S = json.load(open(D + 'scene.json'))
    if 'reste' not in S['pieces']: S['pieces'].append('reste')
    nr = S['pieces'].index('reste')
    if not any(i[0] == nr for i in S['inst']): S['inst'].append([nr, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]); json.dump(S, open(D + 'scene.json', 'w'))
