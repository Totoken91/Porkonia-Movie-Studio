"""Les pièces de l'habillage 3000 et la médaille, cuites en .glb. À lancer depuis un dossier qui contient lib, ship, counter, tunnel, letters, mesh, greeble, alphabet_3000 et medaille.py, après mesh.py et greeble.py.
python pieces3000.py dossier_sortie [noms]"""
import sys, os, math; sys.path[:0] = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
import bpy, atelier as A
def vaisseau():
    import ship; ob = ship.build(); jeter = [x for e, *r in ob['L'] for x in (e, *e.children)] + [x for e, *_ in ob['fl'] for x in (e, *e.children)]; [bpy.data.objects.remove(o, do_unlink=True) for o in jeter]
def compteur():
    import counter; counter.build()
def medaille(revers=True):
    import medaille as Me; Me.build()
PIECES = {'vaisseau-cochon-3000': (vaisseau, 'vehicules', "le vaisseau-cochon de l'habillage 3000", 110000, 4096), 'compteur-des-annees': (compteur, 'objets', "le compteur officiel de l'année, 1999 à 3000", 60000, 2048), 'medaille-rien-du-tout': (medaille, 'objets', 'la médaille « Rien du tout », niveau 12, au nom de Maman Boule', 130000, 4096)}
if __name__ == '__main__':
    dos = sys.argv[1]
    for nom in sys.argv[2:] or PIECES:
        f, cat, quoi, cible, res = PIECES[nom]; A.neuf(3); bpy.context.scene.world = bpy.data.worlds.new('w'); bpy.context.scene.world.use_nodes = True
        try: f(); bpy.context.view_layer.update(); A.adopter([o for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT')]); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.context.scene.objects) if o not in A.PIECES]; A.alleger_pieces(cible); A.ranger(dos, nom, cat, quoi, res, 1, origine='habillage 3000')
        except Exception as x:
            import traceback; traceback.print_exc(); print('RATÉ', nom, repr(x), flush=True)
