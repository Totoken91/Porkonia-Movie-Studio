"""Met les fiches du catalogue à jour après fabriquer.py : python fiches.py   (les anciens .glb restent : ils portent le squelette et les mouvements)"""
import json, os, re, sys, bpy
ICI = os.path.dirname(os.path.abspath(__file__)); BIB = os.path.dirname(ICI)
for n in re.findall(r"^ '([\w-]+)': (?:dict|RG)\(", open(ICI + '/casting.py', encoding='utf-8').read(), re.M):
    p, q = f'{BIB}/personnages/{n}.blend', f'{BIB}/fiches/{n}.json'
    if not os.path.exists(p): print('MANQUE', n); continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(p) as (a, b): b.objects = list(a.objects)
    M = [o.data for o in b.objects if o.type == 'MESH']; f = json.load(open(q, encoding='utf-8')); f.update(fichier=f'personnages/{n}.blend', triangles=sum(len(m.polygons) for m in M), hauteur=round(max(v.co.z for m in M for v in m.vertices), 2), octets=os.path.getsize(p)); json.dump(f, open(q, 'w', encoding='utf-8'), ensure_ascii=False)
