"""Une vignette par objet, cadrée toute seule : python vignettes.py bibliotheque dossier_images taille échantillons [k/n] [noms ou catégories]
Puis la planche avec les noms : python vignettes.py planche sortie.png bibliotheque dossier_images colonnes [catégories]"""
import sys, os, json, glob, math
POSE = {'personnages': ('attente', 12)}
def fiches(bib, filtres):
    F = json.load(open(bib + '/catalogue.json')) if os.path.exists(bib + '/catalogue.json') else [json.load(open(p)) for p in glob.glob(bib + '/fiches/*.json')]
    return sorted([f for f in F if not filtres or f['nom'] in filtres or f['categorie'] in filtres], key=lambda f: (f['categorie'], f['nom']))
def rendre(bib, dos, taille, spp, filtres, part='0/1'):
    import bpy, studio as S; from mathutils import Vector
    k, n = map(int, part.split('/')); os.makedirs(dos, exist_ok=True)
    for f in fiches(bib, filtres)[k::n]:
        glb, img = f"{bib}/{f['fichier']}", f"{dos}/{f['nom']}.png"
        if os.path.exists(img) and os.path.getmtime(img) > os.path.getmtime(glb): continue
        bpy.ops.wm.read_factory_settings(use_empty=True); S.monde(.7); S.reglages(taille, taille, spp); ob, ac = S.charger(glb); S.nettoyer(ob); act, im = POSE.get(f['categorie'], ('', 1)); S.jouer(ob, ac, act or next((x['nom'] if isinstance(x, dict) else x for x in f['actions']), ''), im); S.peau_vivante()
        a, b = S.boite(ob); ce = (a + b) / 2; t = b - a; r = t.length / 2; plat = t.y < .3 * max(t.x, t.z); lac = math.radians(-22 if plat or f['categorie'] == 'personnages' else -38); dv = Vector((math.sin(lac), -math.cos(lac), .32 if t.z > .4 * max(t.x, t.y) else .6)).normalized()
        c = bpy.data.cameras.new('c'); c.lens = 70; co = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(co); c.clip_end = 5000; c.clip_start = r * .02; bpy.context.scene.camera = co; q = dv.to_track_quat('Z', 'Y'); co.rotation_euler = q.to_euler(); dx, dy = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        co.location = ce + dv * r * 6; bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(v) for o in ob if o.type == 'MESH' and not o.hide_render for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box]
        d = max(max(abs((p - ce).dot(dx)), abs((p - ce).dot(dy))) / (18 / 70 * .94) + (p - ce).dot(dv) for p in P); co.location = ce + dv * d
        for pos, tl, W, coul in (((-.45, -.8, .8), .5, 330, (1, 1, 1)), ((.9, -.4, .4), .5, 120, (1, .86, .76)), ((.1, .9, .8), .5, 260, (.8, .9, 1))): S.lampe(ce + Vector(pos) * r * 4, ce, tl * r * 4, W * (r * 4 / 5) ** 2, coul)
        bpy.ops.mesh.primitive_plane_add(size=r * 200, location=(0, 0, a.z)); m = bpy.data.materials.new('sol'); m.use_nodes = True; B = m.node_tree.nodes['Principled BSDF']; B.inputs['Base Color'].default_value = (.42, .40, .42, 1); B.inputs['Roughness'].default_value = .5; bpy.context.object.data.materials.append(m)
        bpy.context.scene.render.filepath = img; bpy.ops.render.render(write_still=True); print('VU', f['nom'], flush=True)
def planche(sortie, bib, dos, col, filtres):
    from PIL import Image, ImageDraw, ImageFont
    F = [f for f in fiches(bib, filtres) if os.path.exists(f"{dos}/{f['nom']}.png")]; t = Image.open(f"{dos}/{F[0]['nom']}.png").size[0]; h = t + t // 8; po = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', t // 17); im = Image.new('RGB', (col * t, math.ceil(len(F) / col) * h), (24, 20, 26)); d = ImageDraw.Draw(im)
    for i, f in enumerate(F): x, y = i % col * t, i // col * h; im.paste(Image.open(f"{dos}/{f['nom']}.png").convert('RGB'), (x, y)); d.text((x + t / 2, y + t + t // 16), f['nom'].replace('-', ' '), font=po, fill=(240, 214, 150), anchor='mm')
    im.save(sortie, quality=90); print(sortie, im.size, len(F))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'planche': planche(a[1], a[2], a[3], int(a[4]), a[5:])
    else: rendre(a[0], a[1], int(a[2]), int(a[3]), [x for x in a[4:] if '/' not in x], next((x for x in a[4:] if '/' in x), '0/1'))
