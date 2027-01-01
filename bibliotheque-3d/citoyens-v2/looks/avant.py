"""L'ancien citoyen dans le même studio, pour comparer : python avant.py sortie.png vues [largeur] [échantillons]"""
import bpy, sys, os; import citoyen as C
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); import charger as B
bpy.ops.wm.read_factory_settings(use_empty=True); B.poser('citoyen-salopette', action='salut', depart=30); bpy.context.scene.frame_set(0); C.studio(); a = sys.argv
for v in a[2].split(','): C.photo(a[1].replace('.png', f'_{v}.png'), v, int(a[3]), int(a[4]))
