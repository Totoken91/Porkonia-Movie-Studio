"""Un portrait en pied et un visage par citoyen : python portraits.py dossier numéro/total [noms]      (VUES=pied pour ne faire que celle-là)"""
import sys, re; from voir import *
d = os.path.abspath(sys.argv[1]); k, n = map(int, sys.argv[2].split('/')); os.makedirs(d, exist_ok=True); Q = os.environ.get('VUES', 'pied,visage').split(','); T = sys.argv[3:] or re.findall(r"^ '([\w-]+)': (?:dict|RG)\(", open(ICI + '/casting.py', encoding='utf-8').read(), re.M)
for nm in T[k::n]:
    if all(os.path.exists(f'{d}/{nm}_{q}.png') and os.path.getmtime(f'{d}/{nm}_{q}.png') > os.path.getmtime(f'{BIB}/personnages/{nm}.blend') for q in Q): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 25; O, A = charger(nm, .8); studio(); arm = next(o for o in O if o.type == 'ARMATURE'); arm.animation_data_create(); arm.animation_data.action = A['attente']; arm.animation_data.action_slot = A['attente'].slots[0]; bpy.context.scene.frame_set(12); e = arm.data.bones['tete'].head_local.z / .903
    [photo(f'{d}/{nm}_{q}.png', q, 440, 16, e) for q in Q]; print('VU', nm, flush=True)
