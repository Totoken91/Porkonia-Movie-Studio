import sys; sys.path.insert(0,'/home/user/work/axes')
from axes import *
import os
o='/mnt/project-files/pombardeur-3000/machines/'; os.makedirs(o,exist_ok=True)
for k,n in dict(A='alambic',B='gros-v8',C='combi-2002',D='noyau').items():
    reset(); c=N[k](); studio(c['t'],c['d'],c['az'],c['el']); S=bpy.context.scene; S.render.engine='CYCLES'; S.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/'+n+'.blend',compress=True); os.system(f'cp /tmp/{n}.blend {o}')
