"""Les pièces de l'habillage 3000 et la médaille, cuites en .glb. À lancer depuis un dossier qui contient lib, ship, counter, tunnel, letters, mesh, greeble, alphabet_3000 et medaille.py, après mesh.py et greeble.py.
python pieces3000.py dossier_sortie [noms]"""
import sys, os, math; sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
import bpy, atelier as A
from mathutils import Matrix
ECH = {'medaille-rien-du-tout': .1, 'compteur-des-annees': .5}      # les scènes d'origine n'étaient pas en mètres
def vaisseau():
    import ship; ob = ship.build(); jeter = [x for e, *r in ob['L'] for x in (e, *e.children)] + [x for e, *_ in ob['fl'] for x in (e, *e.children)]; [bpy.data.objects.remove(o, do_unlink=True) for o in jeter]
def compteur():
    import counter as K; ob = K.build(); f = bpy.data.objects['facade']; lac = f.data.materials[0]; bpy.data.objects.remove(f, do_unlink=True); rr = lambda w, h, r, z=0: K.np.array([(x + r * math.cos(math.radians(a + i * 9)), z + y + r * math.sin(math.radians(a + i * 9))) for x, y, a in ((w - r, h - r, 0), (r - w, h - r, 90), (r - w, r - h, 180), (w - r, r - h, 270)) for i in range(11)])
    for i, o in enumerate(ob['r']): o.rotation_euler = (-K.ang(i, 3.0) * 2 * math.pi / 10, 0, 0)      # arrêté sur 3000
    g = K.curve('facade', [rr(2.05, 1.42, .22, -.25), rr(1.60, .66, .12)], lac, .03, True, .10, 4, '2D'); g.rotation_euler = (math.pi / 2, 0, 0); g.location = (0, -.80, 0); K.cube('coffre', (0, .20, -.25), (4.02, 1.86, 2.76), lac, .12)
    t = bpy.data.materials['grav'].node_tree; im = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = (.80, .74, .62, 1), (.03, .012, .01, 1)      # la gravure était une feuille transparente
    t.links.new(im.outputs[0], x.inputs[0]); t.links.new(x.outputs[2], b.inputs['Base Color']); t.links.new(b.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
def medaille(revers=True):
    import medaille as Me; Me.build()
PIECES = {'vaisseau-cochon-3000': (vaisseau, 'vehicules', "le vaisseau-cochon de l'habillage 3000", 170000, 4096), 'compteur-des-annees': (compteur, 'objets', "le compteur officiel de l'année, 1999 à 3000", 60000, 2048), 'medaille-rien-du-tout': (medaille, 'objets', 'la médaille « Rien du tout », niveau 12, au nom de Maman Boule', 160000, 4096)}
if __name__ == '__main__':
    dos = sys.argv[1]
    for nom in sys.argv[2:] or PIECES:
        f, cat, quoi, cible, res = PIECES[nom]; A.neuf(3); bpy.context.scene.world = bpy.data.worlds.new('w'); bpy.context.scene.world.use_nodes = True
        try: f(); bpy.context.view_layer.update(); A.adopter([o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT')]); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.context.scene.objects) if o not in A.PIECES]; A.alleger_pieces(cible); e = ECH.get(nom, 1); [o.data.transform(Matrix.Scale(e, 4)) for o in A.PIECES if e != 1]; A.ranger(dos, nom, cat, quoi, res, 1, origine='habillage 3000')
        except Exception as x:
            import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
