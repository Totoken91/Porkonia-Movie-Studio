"""La salle : enfilade de colonnes, sol de marbre noir, or et neon corail. La medaille flotte a z=Z0."""
from medaille import *
Z0=3.3
def salle(M):
    mb=N('marbre'); co=mb.n('ShaderNodeTexCoord').outputs['Object']; a=mb.n('ShaderNodeTexNoise',{'Scale':.55,'Detail':10.0,'Roughness':.62,'Distortion':1.6,'Vector':co}); v=mb.math('ABSOLUTE',mb.math('SUBTRACT',a.outputs[0],.5)); ve=mb.math('SUBTRACT',1.0,mb.math('MULTIPLY',v,38.0),clamp=True)
    mb.bsdf(base=mb.mix(ve,(.010,.007,.008),(.42,.25,.12)),rough=mb.math('MULTIPLY_ADD',a.outputs[0],.07,.03),coat=.6,coatr=.02)
    iv=N('pierre'); co=iv.n('ShaderNodeTexCoord').outputs['Object']; a=iv.n('ShaderNodeTexNoise',{'Scale':1.6,'Detail':8.0,'Vector':co}); iv.bsdf(base=iv.mix(a.outputs[0],(.42,.36,.29),(.72,.65,.54)),rough=.42)
    neo=emit('neonsalle',(1,.34,.22),6); neo.cycles.emission_sampling='NONE'; bl=emit('verriere',(1.0,.74,.50),2.6)
    mu=N('murb'); co=mu.n('ShaderNodeTexCoord').outputs['Object']; a=mu.n('ShaderNodeTexNoise',{'Scale':1.2,'Detail':7.0,'Vector':co}); mu.bsdf(base=mu.mix(a.outputs[0],(.030,.004,.008),(.10,.012,.022)),rough=.30,coat=.3)
    cube('sol',(0,0,-.5),(60,120,1),mb.m)
    for i in range(-1,9): cube('filet%d'%i,(0,i*7-1,.003),(7.6,.05,.01),M['or'])
    for s in (-1,1):
        cube('fl%d'%s,(s*3.8,20,.003),(.05,90,.012),M['or']); cube('mur%d'%s,(s*11,18,7),(.6,100,16),mu.m)
        cube('nb%d'%s,(s*10.6,18,.35),(.05,90,.06),neo)
        for i in range(-4,9):
            y=i*7+2.5; n=24; aa=np.linspace(0,TAU,n*8,endpoint=False); rr=.62-.035*np.abs(np.sin(aa*n/2))**.6
            V=[];
            for z in (0.9,10.5): V+=[(q*math.cos(t),q*math.sin(t),z) for q,t in zip(rr*(1 if z<5 else .9),aa)]
            k=len(aa); o=meshvf('col%d%d'%(s,i),V,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)],iv.m); o.location=(s*5.6,y,0); o.data.set_sharp_from_angle(angle=.5)
            for zz,q in ((.0,0),(10.4,1)):
                p=[(0,0),(.95,0),(.95,.35),(.84,.42),(.86,.55),(.80,.66),(.70,.72),(.70,.92),(0,.92)]
                p=p if not q else [(r_,.92-z_) for r_,z_ in p][::-1]
                l=lathe('base%d%d%d'%(s,i,q),p,M['satin'],64); l.location=(s*5.6,y,zz)
            curve('nc%d%d'%(s,i),[np.array([(.70*math.cos(t),.70*math.sin(t),0) for t in np.linspace(0,TAU,64,endpoint=False)])],neo,.022,True).location=(s*5.6,y,1.06)
        cube('arch%d'%s,(s*5.6,18,11.7),(1.9,100,1.0),iv.m); cube('archo%d'%s,(s*4.62,18,11.35),(.06,100,.12),M['or'])
    for i in range(-3,9): cube('ver%d'%i,(0,i*7-1,13.6),(5.2,4.6,.05),bl)
    cube('plaf',(0,18,14),(24,100,.3),mu.m)
    # au bout : le grand disque lumineux
    d=cyl('disque',(0,66,5.4),4.3,.1,emit('soleilfin',(1,.50,.26),2.2),(math.pi/2,0,0),96); o=cyl('disqueb',(0,66.2,5.4),4.7,.1,M['or'],(math.pi/2,0,0),96); cube('fondm',(0,67,7),(24,.5,16),mu.m)
    cube('fondd',(0,-30,7),(24,.5,16),mu.m); cyl('disque2',(0,-29.5,5.4),4.0,.1,emit('soleildos',(1,.42,.26),1.6),(-math.pi/2,0,0),96)
def poussiere(n=420):
    r=np.random.default_rng(7); v=[];f=[]
    for i in range(n):
        p=np.array([r.uniform(-4,4),r.uniform(-4,9),r.uniform(.3,7)]); 
        if np.linalg.norm(p-[0,0,Z0])<1.5: continue
        e=r.uniform(.003,.009); k=len(v); v+=[p+[e,0,0],p-[e,0,0],p+[0,e,0],p-[0,e,0],p+[0,0,e],p-[0,0,e]]; f+=[(k+a,k+b,k+c) for a,b,c in [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]]
    return meshvf('pous',v,f,emit('poudre',(1,.70,.36),9),smooth=False)
def scene(W,H,spp,motion=True):
    s=reset(W,H,spp,motion=motion,bounces=(6,2,4,5)); O,M=build(); salle(M); O['p']=poussiere(); bpy.data.materials['poudre'].cycles.emission_sampling='NONE'; O['mat']=M; O['M'].location=(0,0,Z0)
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.05,.035,.05,1) if 'Background' in s.world.node_tree.nodes else None
    O['cle']=area('cle',(-3.2,-4.2,Z0+3.2),(0,0,Z0),1.5,330,(1,.93,.84)); O['deb']=area('deb',(3.6,-3.0,Z0-.4),(0,0,Z0),.5,120,(1,.55,.42),sizey=4); O['con']=area('con',(2.0,3.4,Z0+2.6),(0,0,Z0),1.2,260,(1,.78,.55)); O['dosl']=area('dosl',(-2.6,4.0,Z0+1.5),(0,0,Z0),1.4,220,(1,.92,.84))
    O['bal']=area('balai',(0,-2.2,Z0+2),(0,0,Z0),.12,60,(1,.96,.9),sizey=3)
    O['cam']=camera(3.0,(5,2.0)); return s,O
