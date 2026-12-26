import bpy, numpy as np, math, os
from mathutils import Vector, Matrix
D=os.path.dirname(os.path.abspath(__file__))+'/'
def reset(W=1440,H=1080,spp=32,motion=True,transp=False,bounces=(6,2,4,4)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=8
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='FAST'
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces=bounces; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6; c.blur_glossy=.5
    s.render.resolution_x=W; s.render.resolution_y=H; s.render.fps=25; s.render.film_transparent=transp; s.render.use_motion_blur=motion; s.render.motion_blur_shutter=.5
    s.render.use_persistent_data=True; s.render.threads_mode='AUTO'
    s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def obj(name,me,mat=None):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def meshvf(name,v,f,mat=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([],[],[]) 
    v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); k=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[f.ravel()].ravel())
    me.update(calc_edges=True); me.validate()
    if smooth: me.shade_smooth()
    return obj(name,me,mat)
class N:
    """petit constructeur de materiaux"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,typ,ins={},**kw):
        x=s.t.nodes.new(typ)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in ins.items(): s.set(x.inputs[k],v)
        return x
    def set(s,i,v):
        if hasattr(v,'is_output') : s.t.links.new(v,i)
        else:
            if i.type=='RGBA' and len(v)==3: v=(*v,1)
            i.default_value=v
    def math(s,op,a,b=0.0,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b)
        if c is not None: s.set(x.inputs[2],c)
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMix',data_type='RGBA'); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def ramp(s,f,pts,interp='LINEAR'):
        x=s.n('ShaderNodeValToRGB'); e=x.color_ramp; e.interpolation=interp
        while len(e.elements)<len(pts): e.elements.new(.5)
        for q,(p,c) in zip(e.elements,pts): q.position=p; q.color=(*c,1) if len(c)==3 else c
        s.set(x.inputs[0],f); return x.outputs[0]
    def img(s,path,vec=None,noncolor=True,interp='Linear'):
        x=s.n('ShaderNodeTexImage',interpolation=interp); x.image=bpy.data.images.load(D+path if path[0]!='/' else path,check_existing=True)
        if noncolor: x.image.colorspace_settings.name='Non-Color'
        if vec is not None: s.set(x.inputs[0],vec)
        return x
    def bsdf(s,**k):
        names=dict(base='Base Color',metal='Metallic',rough='Roughness',emi='Emission Color',emis='Emission Strength',coat='Coat Weight',coatr='Coat Roughness',trans='Transmission Weight',ior='IOR',normal='Normal',aniso='Anisotropic',spec='Specular IOR Level',film='Thin Film Thickness',sss='Subsurface Weight',alpha='Alpha',coattint='Coat Tint',sheen='Sheen Weight')
        x=s.n('ShaderNodeBsdfPrincipled')
        for a,v in k.items(): s.set(x.inputs[names[a]],v)
        s.t.links.new(x.outputs[0],s.out.inputs[0]); return x
def simple(name,**k):
    m=N(name); m.bsdf(**k); return m.m
def emit(name,col,st):
    m=N(name); e=m.n('ShaderNodeEmission',{'Color':col,'Strength':st}); m.t.links.new(e.outputs[0],m.out.inputs[0]); m.m.cycles.emission_sampling='FRONT_BACK' if st>0 else 'NONE'; return m.m
def curve(name,paths,mat,bevel=.05,closed=False,extrude=0,res=6,dim='3D'):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions=dim; c.bevel_depth=bevel; c.bevel_resolution=res; c.extrude=extrude; c.use_fill_caps=True
    if dim=='2D': c.fill_mode='BOTH'
    cl=closed if isinstance(closed,(list,tuple)) else [closed]*len(paths)
    for p,k in zip(paths,cl):
        sp=c.splines.new('POLY'); sp.points.add(len(p)-1); q=np.ones((len(p),4),np.float32); q[:,:len(p[0])]=p
        if len(p[0])==2: q[:,2]=0
        sp.points.foreach_set('co',q.ravel()); sp.use_cyclic_u=k; sp.use_smooth=True
    return obj(name,c,mat)
def cube(name,c,sz,mat,bev=0,rot=(0,0,0),seg=3):
    x,y,z=[a/2 for a in sz]; v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=meshvf(name,v,f,mat,smooth=False); o.location=c; o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='NONE'; o.data.shade_smooth(); w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def lathe(name,prof,mat,n=96,loc=(0,0,0),rot=(0,0,0)):
    """profil [(r,z)...] autour de z"""
    p=np.array(prof,float); a=np.arange(n)*2*np.pi/n; v=np.stack([np.outer(np.cos(a),p[:,0]),np.outer(np.sin(a),p[:,0]),np.tile(p[:,1],(n,1))],-1).reshape(-1,3); m=len(p)
    f=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1) for i in range(n) for j in range(m-1)]
    o=meshvf(name,v,f,mat); o.location=loc; o.rotation_euler=rot; o.data.set_sharp_from_angle(angle=.6); return o
def cyl(name,c,r,h,mat,rot=(0,0,0),n=48,bev=.0):
    b=bev or r*.03; return lathe(name,[(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(0,h/2)],mat,n,c,rot)
def area(name,loc,target,size,power,col,sizey=None,spread=None,cam=False):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.size=size
    if sizey: l.shape='RECTANGLE'; l.size_y=sizey
    if spread: l.spread=spread
    o=obj(name,l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; return o
def camera(lens_f,dof=None):
    """lens_f : focale normalisee (demi-hauteur = 1)"""
    c=bpy.data.cameras.new('cam'); c.sensor_fit='VERTICAL'; c.sensor_height=24; c.lens=12*lens_f; c.clip_start=.002; c.clip_end=500
    o=obj('cam',c); bpy.context.scene.camera=o
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof[0]; c.dof.aperture_fstop=dof[1]
    return o
def look(cam,loc,tgt,roll=0):
    q=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y'); cam.rotation_mode='QUATERNION'; cam.location=loc; cam.rotation_quaternion=q@Matrix.Rotation(roll,4,'Z').to_quaternion()
def sm(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def mixf(a,b,t): return a+(b-a)*t

def ball(name,mat,n=72,m=40):
    a=np.arange(n)*2*np.pi/n; b=np.linspace(0,np.pi,m); v=np.stack([np.outer(np.sin(b),np.cos(a)),np.outer(np.sin(b),np.sin(a)),np.outer(np.cos(b),np.ones(n))],-1).reshape(-1,3)
    f=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m-1) for j in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f); me.shade_smooth(); return obj(name,me,mat)
