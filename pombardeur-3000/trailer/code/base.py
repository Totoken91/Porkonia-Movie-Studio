"""Le Pombardeur (ferme ou coupe) pose dans un decor : outils communs. Sol des roulettes : z=G."""
import sys
from lib import *
G=-1.28; TAU=2*math.pi; FIN='/tmp/fin/pombardeur-3000-'
def empty(n,parent=None):
    e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); e.parent=parent; return e
def ouvrir(et='ferme',W=720,H=540,spp=40,transp=False,bounces=(7,3,4,7)):
    bpy.ops.wm.open_mainfile(filepath=FIN+et+'.blend'); s=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA') and not o.name.startswith('m') or o.name.startswith('floor'): bpy.data.objects.remove(o)
    P=empty('POMB')
    for o in list(bpy.data.objects):
        if o.parent is None and o is not P: o.parent=P
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='ACCURATE'
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces=bounces; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=5; c.blur_glossy=.5
    r=s.render; r.resolution_x=W; r.resolution_y=H; r.fps=25; r.film_transparent=transp; r.use_motion_blur=False; r.motion_blur_shutter=.5; r.use_persistent_data=False
    s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'
    w=bpy.data.worlds.new('ciel'); s.world=w; w.use_nodes=True; return s,P
def monde(col=(0,0,0),k=1.0):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=k
def soleil(d,force,col,angle=1.2):
    l=bpy.data.lights.new('soleil','SUN'); l.energy=force; l.color=col; l.angle=math.radians(angle); o=obj('soleil',l); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); return o
class NW(N):
    def __init__(s): s.t=bpy.context.scene.world.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputWorld')
def vm(s,op,a,b=(0,0,0),val=False):
    x=s.n('ShaderNodeVectorMath',operation=op)
    for i,v in ((0,a),(1,b)):
        if hasattr(v,'is_output'): s.t.links.new(v,x.inputs[i])
        elif op=='SCALE' and i==1: s.set(x.inputs[3],v)
        else: x.inputs[i].default_value=v
    if op=='SCALE' and hasattr(b,'is_output'): 
        for l in list(x.inputs[1].links): s.t.links.remove(l)
        s.t.links.new(b,x.inputs[3])
    return x.outputs[1 if val else 0]
def ciel(sun,bandes,halo,hk=(1.0,4,.5,60),nuages=None,force=1.0,disque=0):
    """bandes : [(hauteur 0..1, couleur)], halo : couleur autour du soleil, nuages : dict(ech,seuil,doux,clair,ombre,graine,etir)"""
    s=NW(); d=s.n('ShaderNodeTexCoord').outputs['Generated']; d=vm(s,'NORMALIZE',d); z=s.n('ShaderNodeSeparateXYZ',{0:d}).outputs[2]; zz=s.math('MAXIMUM',z,0)
    c=s.ramp(s.math('POWER',zz,.6),bandes); sd=Vector(sun).normalized(); mu=s.math('MAXIMUM',vm(s,'DOT_PRODUCT',d,tuple(sd),True),0)
    if nuages:
        n=nuages; k=s.math('DIVIDE',n['ech'],s.math('ADD',zz,n.get('bas',.10))); p=vm(s,'MULTIPLY',vm(s,'SCALE',d,k),(1,n.get('etir',1),0)); p=vm(s,'ADD',p,(n.get('graine',0),0,0))
        f=lambda q:s.n('ShaderNodeTexNoise',{'Scale':1.0,'Detail':11.0,'Roughness':.58,'Distortion':.35,'Vector':q}).outputs[0]
        a=f(p); b=f(vm(s,'ADD',p,(sd.x*.14,sd.y*.14*n.get('etir',1),0)))
        q=s.n('ShaderNodeMapRange',{0:a,1:n['seuil'],2:n['seuil']+n['doux'],3:0.0,4:1.0},interpolation_type='SMOOTHSTEP').outputs[0]
        li=s.math('MULTIPLY_ADD',s.math('SUBTRACT',a,b),5.0,.42,clamp=True); li=s.math('MULTIPLY',li,s.math('MULTIPLY_ADD',mu,.6,.55),clamp=True)
        nc=s.mix(li,n['ombre'],n['clair']); q=s.math('MULTIPLY',q,s.n('ShaderNodeMapRange',{0:z,1:.0,2:n.get('fondu',.10),3:n.get('hz',.25),4:1.0}).outputs[0]); c=s.mix(q,c,nc)
        occ=s.math('MULTIPLY_ADD',q,-.7,1.0)
    else: occ=1.0
    g=s.math('ADD',s.math('MULTIPLY',s.math('POWER',mu,hk[1]),hk[0]),s.math('MULTIPLY',s.math('POWER',mu,hk[3]*8),hk[2]*8)); g=s.math('MULTIPLY',g,occ)
    if disque: g=s.math('ADD',g,s.math('MULTIPLY',s.math('GREATER_THAN',mu,.99985),disque))
    c=vm(s,'ADD',c,vm(s,'SCALE',tuple(halo) if 0 else s.n('ShaderNodeRGB').outputs[0],g)); s.t.nodes['RGB' if 'RGB' in s.t.nodes else [x.name for x in s.t.nodes if x.type=='RGB'][0]].outputs[0].default_value=(*halo,1)
    b=s.n('ShaderNodeBackground',{'Color':c,'Strength':force}); s.t.links.new(b.outputs[0],s.out.inputs[0]); return s
def brume(mats,sun,froid,chaud,dens,hz=None):
    """perspective aerienne : ajoutee dans les materiaux (gratuit en calcul). hz=(z0,echelle) : plus dense en bas"""
    sd=tuple(Vector(sun).normalized())
    for m in mats:
        s=N.__new__(N); s.m=m; s.t=m.node_tree; s.out=[x for x in s.t.nodes if x.type=='OUTPUT_MATERIAL'][0]; old=s.out.inputs[0].links[0].from_socket
        L=s.n('ShaderNodeLightPath').outputs['Ray Length']; ge=s.n('ShaderNodeNewGeometry'); mu=s.math('MAXIMUM',s.math('MULTIPLY',vm(s,'DOT_PRODUCT',ge.outputs['Incoming'],sd,True),-1.0),0); k=dens
        if hz: k=s.math('MULTIPLY',dens,s.math('EXPONENT',s.math('MINIMUM',s.math('DIVIDE',s.math('SUBTRACT',hz[0],s.n('ShaderNodeSeparateXYZ',{0:ge.outputs['Position']}).outputs[2]),hz[1]),3.0)))
        f=s.math('SUBTRACT',1.0,s.math('EXPONENT',s.math('MULTIPLY',s.math('MULTIPLY',L,k),-1.0)),clamp=True); e=s.n('ShaderNodeEmission',{'Color':s.mix(s.math('POWER',mu,3.0),froid,chaud),'Strength':1.0}); mx=s.n('ShaderNodeMixShader',{0:f}); s.t.links.new(old,mx.inputs[1]); s.t.links.new(e.outputs[0],mx.inputs[2]); s.t.links.new(mx.outputs[0],s.out.inputs[0]); m.cycles.emission_sampling='NONE'
_h=np.random.default_rng(3).permutation(512); _h=np.r_[_h,_h]
def bruit(x,y,g=0):
    """bruit de gradient + derivees"""
    x=x+g*17.3; y=y-g*9.7; i=np.floor(x).astype(np.int64); j=np.floor(y).astype(np.int64); u=x-i; v=y-j
    def gr(a,b): t=_h[(_h[(a&511)]+b)&511]*TAU/512; return np.cos(t),np.sin(t)
    ga,gb,gc,gd=gr(i,j),gr(i+1,j),gr(i,j+1),gr(i+1,j+1); a=ga[0]*u+ga[1]*v; b=gb[0]*(u-1)+gb[1]*v; c=gc[0]*u+gc[1]*(v-1); d=gd[0]*(u-1)+gd[1]*(v-1)
    U=u*u*u*(u*(u*6-15)+10); V=v*v*v*(v*(v*6-15)+10); dU=30*u*u*(u*(u-2)+1); dV=30*v*v*(v*(v-2)+1)
    n=a+U*(b-a)+V*(c-a)+U*V*(a-b-c+d); dx=ga[0]+U*(gb[0]-ga[0])+V*(gc[0]-ga[0])+U*V*(ga[0]-gb[0]-gc[0]+gd[0])+dU*(V*(a-b-c+d)+b-a); dy=ga[1]+U*(gb[1]-ga[1])+V*(gc[1]-ga[1])+U*V*(ga[1]-gb[1]-gc[1]+gd[1])+dV*(U*(a-b-c+d)+c-a); return n*1.5,dx*1.5,dy*1.5
def relief(x,y,o=11,crete=.5,erosion=1.0,g=0):
    """montagnes erodees : fbm amorti par la pente + cretes"""
    h=np.zeros_like(x); dx=np.zeros_like(x); dy=np.zeros_like(x); a=1.0; X,Y=x.copy(),y.copy(); f=1.0
    for k in range(o):
        n,nx,ny=bruit(X,Y,g+k); r=(1-2*np.abs(n))*crete+n*(1-crete)*1.2; s=-2*np.sign(n)*crete+1.2*(1-crete); dx+=nx*s*a*.9; dy+=ny*s*a*.9; h+=a*r/(1+erosion*(dx*dx+dy*dy)*.35); a*=.49; X,Y=(1.6*X+1.2*Y)*1.0,(-1.2*X+1.6*Y)*1.0
    return h
def nappe(name,X,Y,Z,mat):
    n,m=X.shape; I=np.arange(n*m).reshape(n,m); return meshvf(name,np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)[:, ::1],mat)
def poudre(n,boite,taille,col,force,graine=1,evite=None,etir=None):
    r=np.random.default_rng(graine); lo,hi=np.array(boite,float); p=r.uniform(lo,hi,(n,3)); 
    if evite is not None: c,ra=evite; p=p[np.linalg.norm(p-c,axis=1)>ra]
    e=r.uniform(taille*.4,taille,(len(p),1,1)); D=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float)[None]*e
    if etir is not None: t=np.array(etir,float); D=D*.5; D[:,4]=t*r.uniform(.5,1,(len(p),1)); D[:,5]=0
    v=(p[:,None]+D).reshape(-1,3); T=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); f=(np.arange(len(p))[:,None,None]*6+T[None]).reshape(-1,3); m=emit('poudre%d'%graine,col,force); m.cycles.emission_sampling='NONE'; return meshvf('poudre',v,f,m,smooth=False)
CAM={}
def cam(loc,tgt,f,net=None,fs=0,roll=0,scale=1.0):
    CAM.update(loc=np.array(loc,float),tgt=np.array(tgt,float),f=f,net=np.array(net if net is not None else tgt,float),fs=fs,roll=roll)
    c=camera(f); look(c,loc,tgt,roll)
    if net is not None: c.data.dof.use_dof=True; c.data.dof.focus_distance=(Vector(net)-Vector(loc)).length; c.data.dof.aperture_fstop=fs; c.data.dof.aperture_blades=0
    return c
def tir(sortie):
    s=bpy.context.scene; s.render.filepath=sortie; bpy.ops.render.render(write_still=True)
