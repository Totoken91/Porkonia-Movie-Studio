import sys; from fou import *
import time
from collections import Counter
reset(); _P.clear(); t=time.time(); (ouvre if sys.argv[1]=='coupe' else ferme)()
d=bpy.context.evaluated_depsgraph_get(); C=Counter(); n=0; big=[]
for o in bpy.data.objects:
    if o.type not in('MESH','CURVE','FONT'): continue
    m=o.evaluated_get(d).to_mesh(); k=len(m.loop_triangles) or sum(len(p.vertices)-2 for p in m.polygons); mt=o.data.materials[0].name if o.data.materials else '-'; C[mt]+=k; n+=1; big.append((k,o.name,mt,tuple(round(x,2) for x in o.location)))
print('N',n,sum(C.values()),C.most_common(20)); print(sorted(big)[-25:]); print(time.time()-t)
