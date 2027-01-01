"""Photo de studio d'un ou plusieurs .glb, pour contrôler et pour la planche : python studio.py sortie.png taille échantillons fichier.glb[:action[:image]] ..."""
import bpy, sys, os, math
from mathutils import Vector
def monde(force=0.55):
    s = bpy.context.scene; w = bpy.data.worlds.new('studio'); s.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = N['Background']; t = N.new('ShaderNodeTexGradient'); c = N.new('ShaderNodeTexCoord'); r = N.new('ShaderNodeValToRGB'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); mp.inputs['Location'].default_value = (0.5, 0, 0); mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
    L.new(c.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); r.color_ramp.elements[0].color = (0.16, 0.13, 0.15, 1); r.color_ramp.elements[1].color = (0.95, 0.93, 0.98, 1); bg.inputs[1].default_value = force
def lampe(pos, vers, taille, W, coul=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.size = taille; l.energy = W; l.color = coul; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(vers) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
def reglages(w, h, spp):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transmission_bounces = 8; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'PNG'
def peau_vivante():
    for m in bpy.data.materials:      # le canal rouge de la texture « matiere » : la peau laisse passer un peu de lumière
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == 'SEPARATE_COLOR':
                b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b and not b.inputs['Subsurface Weight'].is_linked:
                    k = m.node_tree.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 0.35; m.node_tree.links.new(n.outputs[0], k.inputs[0]); m.node_tree.links.new(k.outputs[0], b.inputs['Subsurface Weight']); b.inputs['Subsurface Scale'].default_value = 0.03
def charger(p):
    a = set(bpy.data.objects); k = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in a], [x for x in bpy.data.actions if x not in k]
def jouer(objs, actes, nom, image):
    ar = next((o for o in objs if o.type == 'ARMATURE'), None)
    if not ar: return
    ar.animation_data_create()
    for t in list(ar.animation_data.nla_tracks): ar.animation_data.nla_tracks.remove(t)
    ar.animation_data.action = None
    ac = next((x for x in actes if nom and x.name.split('.')[0].startswith(nom)), None)
    if ac: ar.animation_data.action = ac; ar.animation_data.action_slot = ac.slots[0]
    bpy.context.scene.frame_set(image); bpy.context.view_layer.update()
def boite(objs):
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in objs:
        if o.type == 'MESH' and not o.hide_render: e = o.evaluated_get(dg); P += [e.matrix_world @ Vector(c) for c in e.bound_box]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
def nettoyer(objs):
    for o in objs:
        if o.name.startswith('Icosphere'): o.hide_render = True
