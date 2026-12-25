"""Plan 3 : le vaisseau-cochon. python3 ship.py out_prefix W H spp f0 f1 [pas]   (t = temps du film, 25 i/s, plan de 4.5 s a 12.4 s)"""
import sys,subprocess
from lib import *
import letters as LT
T0,T1=4.5,12.4
def hull(name,tex,ivory=(.80,.745,.66),bump=.035,sc=1,win=6.0):
    m=N(name); uv=m.n('ShaderNodeUVMap').outputs[0]
    if sc!=1: mp=m.n('ShaderNodeMapping',{'Vector':uv,'Scale':(sc,sc,1)}); uv=mp.outputs[0]
    t=m.img(tex,uv); sp=m.n('ShaderNodeSeparateColor',{0:t.outputs[0]}); h,g,b=sp.outputs
    tone=m.ramp(g,[(0,(.018,.018,.022)),(.16,(.05,.048,.052)),(.30,tuple(x*.72 for x in ivory)),(.6,ivory),(.93,tuple(min(x*1.12,.92) for x in ivory)),(.97,(.80,.50,.17))])
    gold=m.math('GREATER_THAN',g,.965); dark=m.math('LESS_THAN',g,.2)
    noi=m.n('ShaderNodeTexNoise',{'Scale':7.0,'Detail':6.0,'Roughness':.65}); nz=m.n('ShaderNodeTexCoord'); m.t.links.new(nz.outputs['Object'],noi.inputs['Vector'])
    dirt=m.math('MULTIPLY_ADD',noi.outputs[0],.5,.72); col=m.n('ShaderNodeMix',{},data_type='RGBA',blend_type='MULTIPLY'); m.set(col.inputs[0],1.0); m.set(col.inputs[6],tone); m.t.links.new(dirt,col.inputs[7])
    ro=m.math('MULTIPLY_ADD',g,-.35,.56); ro=m.math('ADD',ro,m.math('MULTIPLY',noi.outputs[0],.14)); ro=m.math('SUBTRACT',ro,m.math('MULTIPLY',gold,.12))
    me=m.math('MAXIMUM',gold,m.math('MULTIPLY',dark,.8))
    bu=m.n('ShaderNodeBump',{'Height':h,'Distance':bump,'Strength':.9})
    ob=m.n('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='win')
    m.bsdf(base=col.outputs[2],rough=ro,metal=me,normal=bu.outputs[0],coat=.55,coatr=.12,emi=(1.0,.60,.28),emis=m.math('MULTIPLY',b,m.math('MULTIPLY',ob.outputs['Fac'],win)))
    m.m.cycles.emission_sampling='NONE'; return m.m
def ell(cx,cz,rx,rz,y,n=128): a=np.arange(n)*2*np.pi/n; return np.stack([cx+rx*np.sin(a),np.full(n,y),cz+rz*np.cos(a)],1)
def three(rx,rz,cz=-.1,n=40):
    """un 3 : deux boucles ouvertes, meme gabarit que les narines"""
    up=rz*.52; lo=rz-up*.0; p=[]
    a=np.linspace(-62,180,n)*np.pi/180      # boucle du haut, du bout gauche en haut jusqu'au milieu
    r1=rz*.485; zc=cz+rz-r1
    p+=[(rx*.92*np.sin(t),zc+r1*np.cos(t)) for t in a if t<np.pi*.93]
    r2=rz*.555; zc2=cz-rz+r2
    a=np.linspace(0,242,n)*np.pi/180
    p+=[(rx*1.0*np.sin(t),zc2+r2*np.cos(t)) for t in a if t>np.pi*.09]
    return np.array(p)
def narine(v,uv,k):
    dx=np.abs(v[:,0])-.5; dz=v[:,2]+.1; i=((dx/.352)**2+(dz/.552)**2<1.0)&(v[:,1]>-2.36); uv[i]=np.stack([np.abs(np.arctan2(dx,dz))/np.pi*k,v[:,1]*k*.75],1)[i]; return uv
def build():
    ob={}
    H=hull('coque','g_head.png'); F=hull('groin','g_flat.png',(.86,.60,.56),.02,.42)
    gold=N('or'); nz=gold.n('ShaderNodeTexNoise',{'Scale':30.0,'Detail':3.0}); gold.bsdf(base=(1.0,.63,.22),metal=1.0,rough=gold.math('MULTIPLY_ADD',nz.outputs[0],.16,.10)); gold=gold.m
    d=np.load('head.npz'); v,f=d['v'],d['f'][:,::-1]; a=np.arctan2(np.abs(v[:,0]),v[:,2]-.1); b=np.arccos(np.clip(-(v[:,1]-.45)/np.linalg.norm(v-[0,.45,.1],axis=1),-1,1))
    uv=np.stack([a/np.pi,1-b/np.pi],1); uv=narine(v,uv,.5); ob['tete']=meshvf('tete',v,f,H,uv=uv)
    d=np.load('snout.npz'); v,f=d['v'],d['f'][:,::-1]; ang=np.arctan2(v[:,0],v[:,2]+.1); side=v[:,1]>-2.36
    uv=np.stack([v[:,0]*.45+.5,v[:,2]*.45+.5],1); uv=narine(v,uv,.9); ob['groin']=meshvf('groin',v,f,F,uv=uv)
    # interieur des narines, filets lumineux
    tube=emit('tube',(1,.42,.30),14); tubeB=emit('tubeb',(1.0,.40,.26),3.0)
    for s in (-1,1):
        curve('bague%d'%s,[ell(s*.5,-.1,.352,.552,-2.40)],gold,.040,True); curve('filet%d'%s,[ell(s*.5,-.1,.300,.500,-2.405)],tube,.020,True)
        for i in range(13): curve('int%d%d'%(s,i),[ell(s*.5,-.1,.318,.518,-2.2+i*.14)],tubeB if i%2 else gold,.012 if i%2 else .02,True)
        cube('fond%d'%s,(s*.5,-.42,-.1),(.8,.02,1.2),simple('noir%d'%s,base=(.02,.01,.01),rough=.6))
    # antennes : les poils du nez
    r=np.random.default_rng(4); P=[]; tips=[]
    for s in (-1,1):
        for i in range(34):
            t=r.uniform(0,2*np.pi); rx,rz=.325,.525; x,z=rx*np.sin(t),rz*np.cos(t); L=r.uniform(.05,.17)*(1.6 if abs(t-np.pi)<1 else 1)
            y=r.uniform(-2.36,-2.1); n=np.array([-np.sin(t)/rx,0,-np.cos(t)/rz]); n/=np.linalg.norm(n); q0=np.array([s*.5+x,y,-.1+z]); q1=q0+n*L*.45+[0,-L,0]; q2=q1+n*L*.05+[0,-L*.9,-L*.12]
            P.append(np.array([q0,q1,q2])); tips.append(q2)
    curve('antennes',P,simple('ant',base=(.25,.22,.2),metal=1.0,rough=.35),.0035,res=1)
    vs=[];fs=[]
    for q in tips[::2]:
        k=len(vs); e=.007; vs+=[q+[e,0,0],q-[e,0,0],q+[0,e,0],q-[0,e,0],q+[0,0,e],q-[0,0,e]]; fs+=[[k+a,k+b_,k+c] for a,b_,c in [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]]
    meshvf('feux',vs,fs,emit('feu',(1,.05,.03),60),smooth=False)
    # yeux
    glass=simple('oeil',base=(.045,.004,.010),rough=.04,coat=1.0,coatr=.02,spec=.8); ir=emit('iris',(1,.74,.46),2.6)
    sph=lambda n,m: ball(n,m)
    for s in (-1,1):
        e=sph('oeil%d'%s,glass); e.location=(s*.92,-1.30,1.02); e.scale=(.40,.34,.47)
        e=sph('iris%d'%s,ir); e.location=(s*.90,-1.655,1.03); e.scale=(.150,.035,.235); e.rotation_euler=(-.06,0,s*.12); ob['iris%d'%s]=e
        curve('cercle%d'%s,[ell(0,0,.425,.495,0)],gold,.032,True); c=bpy.data.objects['cercle%d'%s]; c.location=(s*.925,-1.43,1.02); c.rotation_euler=(-.10,0,s*.30)
    # couronne
    n=600; th=np.arange(n)*2*np.pi/n; w=np.abs(((th/(2*np.pi)*8+.5)%1)*2-1); top=.40+.62*np.clip(1-w,0,1)**1.15*1.0+.12*np.cos(th)*0
    def ringv(rad,z): return np.stack([rad*np.sin(th),-rad*.86*np.cos(th),z],1)
    Z0=np.zeros(n); lay=[ringv(1.16,Z0),ringv(1.20,Z0+.02),ringv(1.20,Z0+.17),ringv(1.165,Z0+.20),ringv(1.17+top*.10,top-.02),ringv(1.155+top*.10,top),ringv(1.13+top*.10,top-.02),ringv(1.10,Z0+.2),ringv(1.08,Z0)]
    V_=np.concatenate(lay); F_=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(lay)-1) for j in range(n)]
    cr=meshvf('couronne',V_,F_,gold); cr.data.set_sharp_from_angle(angle=.7); ob['cour']=cr
    root=bpy.data.objects.new('rootc',None); bpy.context.scene.collection.objects.link(root); cr.parent=root; root.location=(0,.05,2.02); root.rotation_euler=(-.05,0,0); ob['rootc']=root
    rub=simple('rubis',base=(.55,.006,.02),rough=.05,coat=1.0,coatr=.02,emi=(1,.02,.03),emis=.35); pearl=simple('perle',base=(.9,.82,.74),rough=.12,coat=1.0,film=380.0)
    for k in range(8):
        t=k*2*np.pi/8; R=1.13+.102+.03; p=sph('perle%d'%k,pearl); p.scale=(.105,)*3; p.location=(R*np.sin(t),-R*.86*np.cos(t),1.09); p.parent=root
        g=sph('gem%d'%k,rub if k%2==0 else pearl); g.scale=(.11,.055,.075) if k%2==0 else (.05,.04,.05); g.location=(1.20*np.sin(t),-1.20*.86*np.cos(t),.095); g.rotation_euler=(0,0,t); g.parent=root
        if k%2==0: g=sph('gemh%d'%k,rub); g.scale=(.075,.04,.115); g.location=(1.215*np.sin(t),-1.215*.86*np.cos(t),.50); g.rotation_euler=(.10,0,t); g.parent=root
    # chiffres 3 et 0 : memes bagues que les narines
    iv=hull('chif','g_flat.png',(.84,.78,.69),.012,.25,3)
    for nm,x,pts,cl in [('3',-1.5,three(.352,.552,0),False),('0',1.5,np.stack([ell(0,0,.352,.552,0)[:,0],ell(0,0,.352,.552,0)[:,2]],1),True)]:
        e=bpy.data.objects.new('r'+nm,None); bpy.context.scene.collection.objects.link(e); ob['c'+nm]=e
        P3=np.stack([pts[:,0],np.zeros(len(pts)),pts[:,1]],1); c=pts.mean(0) if cl else np.array([0,0.])
        dark=simple('noirc'+nm,base=(.02,.012,.012),rough=.25,metal=.6)
        for q in [curve('corps'+nm,[P3+[0,.06,0]],dark,.105,cl),curve('or'+nm,[P3],gold,.072,cl)]: q.parent=e
        if cl: Q=ell(0,0,.300,.500,-.03)
        else: Q=P3*[1,1,1]+[0,-.075,0]
        fl=curve('fil'+nm,[Q],tube,.022,cl); fl.parent=e
        if not cl: bpy.data.objects['or'+nm].data.bevel_depth=.062
        ob['f'+nm]=fl
    # CANAL PORK
    L,W=LT.line('CANAL PORK'); K=.86; face=[]; ob['L']=[]
    edge=gold
    for i,(c,g,x,w) in enumerate(L):
        m=N('face%d'%i); at=m.n('ShaderNodeAttribute',attribute_type='OBJECT',attribute_name='lum')
        m.bsdf(base=(.88,.82,.74),rough=.30,coat=.8,emi=(1,.86,.70),emis=at.outputs['Fac']); m.m.cycles.emission_sampling='NONE'
        ps=[p-[w/2,.5] for p in LT.paths(g)]
        e=bpy.data.objects.new('L%d'%i,None); bpy.context.scene.collection.objects.link(e); e.scale=(K,)*3; e.rotation_euler=(math.pi/2,0,0); e.location=((x+w/2-W/2)*K,-2.3,-2.86)
        b=curve('lc%d'%i,ps,edge,.022,True,.085,3,'2D'); b.parent=e
        g2=g.buffer(-.034); fa=curve('lf%d'%i,[p-[w/2,.5] for p in LT.paths(g2)],m.m,.006,True,.004,2,'2D'); fa.location=(0,0,.112); fa.parent=e
        fa['lum']=0.0; ob['L'].append((e,fa,b))
    eng=emit('moteur',(.55,.75,1.0),40); r=np.random.default_rng(12); ob['fl']=[]
    vb=simple('navette',base=(.75,.7,.62),rough=.35,metal=.3,coat=.4)
    for i in range(26):
        e=bpy.data.objects.new('nv%d'%i,None); bpy.context.scene.collection.objects.link(e); k=r.uniform(.026,.055)
        a=cube('nva%d'%i,(0,0,0),(k,k*3.2,k*.55),vb,k*.2,seg=2); a.parent=e; b=cube('nvb%d'%i,(0,k*.5,k*.4),(k*2.6,k*.9,k*.16),vb); b.parent=e; c=ball('nvc%d'%i,eng,10,6); c.scale=(k*.42,k*.5,k*.26); c.location=(0,k*1.7,0); c.parent=e
        s_=r.choice([-1,1]); ob['fl'].append((e,np.array([r.uniform(-4.5,4.5),r.uniform(-5.5,-2.9),r.uniform(-2.0,2.6)]),np.array([s_*r.uniform(.5,1.5),r.uniform(-1.3,-.2),r.uniform(-.12,.2)]),r.uniform(5.0,9.5)))
    return ob
SUNW=(0.166851,0.978008,0.125145)
def lights():
    w=bpy.context.scene.world; t=w.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); e=t.nodes.new('ShaderNodeTexEnvironment'); 
    if not os.path.exists('env.hdr'):
        import cv2; a=np.frombuffer(subprocess.run(['./planet','2048','1024','1','1','1','0','0','0','1','0','0','0','1'],stdout=subprocess.PIPE).stdout,np.float32).reshape(1024,2048,3); cv2.imwrite('env.hdr',np.minimum(a,12)[...,::-1])
    e.image=bpy.data.images.load(D+'env.hdr'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,-math.pi/2*0+0); c=t.nodes.new('ShaderNodeTexCoord')
    m.inputs['Rotation'].default_value=(0,0,math.pi/2); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=.8; t.links.new(b.outputs[0],o.inputs[0])
    s=bpy.data.lights.new('soleil','SUN'); s.energy=13; s.color=(1,.62,.32); s.angle=.02; q=obj('soleil',s); q.rotation_euler=(-Vector((.80,.42,.34))).to_track_quat('-Z','Y').to_euler()
    area('cle',(-11,-6,6),(0,-1,.3),2.8,1300,(1,.95,.90)); area('cote',(8,-5,1.5),(0,-1,0),1.4,520,(.40,.58,1.0),sizey=9); area('bas',(0,-7,-8),(0,-1.5,-.5),9,210,(.30,.44,.85)); area('contre',(-7,6,5),(0,0,1.5),3,1300,(1,.55,.30))
def pose(ob,cam,t):
    """camera et animations au temps t du film"""
    u=t-T0
    # sortie de la narine gauche (x=-.5) puis recul exponentiel
    k=min(max(u/3.0,0),1); g=k*k*(3-2*k)*.55+.45*k**.95      # progression en logarithme de la distance
    dist=.42*(17.6/.42)**g; y=-2.2-dist-.05*max(u-3.0,0)
    q=sm(.18,.62,k)
    sw=math.sin(math.pi*sm(.10,1,k)); L=min(dist,9.0)
    x=-.5*(1-q)-.34*L*sw; z=-.1-.22*L*sw
    tx=-.5*(1-sm(.12,.60,k)); tz=mixf(-.1,-.42,sm(.45,1,k)); roll=.24*sw
    f=mixf(1.05,4.35,sm(.30,1,k))
    dr=max(t-7.8,0); x+=.10*math.sin(dr*.35); 
    look(cam,(x,y,z),(tx,mixf(-.6,-2.0,q),tz),roll); cam.data.lens=12*f
    # chiffres : le 3 arrive de la gauche a 7.5, le 0 de la droite a 8.1
    for nm,xx,tl,s in [('c3',-1.5,7.5,-1),('c0',1.5,8.1,1)]:
        a=min(max((tl-t)/.62,0),1); a2=a**1.7; o=ob[nm]; o.location=(xx+s*a2*7.0,-2.62-a2*4.5,-.1+a2*1.2); o.rotation_euler=(0,a2*3.4*s,s*a2*2.2); o.scale=(1,)*3
        rb=max(t-tl,0); o.location.y+=.10*math.exp(-rb*9)*math.sin(rb*34)*(rb>0)
    for i,(e_,fa,b) in enumerate(ob['L']):
        tl=8.42+i*.11; a=min(max((tl-t)/.5,0),1); a2=a**2.0; e_.location.z=-2.86-a2*1.6; e_.location.y=-2.3-a2*7; e_.rotation_euler=(math.pi/2-a2*2.0,0,0)
        on=max(t-tl,0); fa['lum']=float((.62+3.2*math.exp(-on*4.5))*(on>0)+ (.9*math.exp(-max(t-9.3,0)*2.6) if t>9.3 else 0)); fa.data.update_tag(); fa.update_tag()
        hide=a>=1; 
        for o in (fa,b): o.hide_render=hide
    for nm,tl in (('3',7.5),('0',8.1)):
        for o in bpy.data.objects['r'+nm].children: o.hide_render=(tl-t)>.62
    for e,p0,v,tc in ob['fl']:
        p=p0+v*(t-tc); e.location=p; e.rotation_euler=(0,0,math.atan2(v[0],-v[1]))
    # yeux : s'allument a 9.3 ; clin d'oeil a 10.65
    op=sm(9.05,9.32,t); wk=1-.93*math.exp(-((t-10.72)/.085)**4) if abs(t-10.72)<.3 else 1
    for s in (-1,1): o=ob['iris%d'%s]; k_=max(op,.02)*(wk if s==1 else 1); o.scale=(.150*(1+.25*(1-k_)*(op>.5)),.035 if op>0.03 else .0001,.235*k_)
    W=mixf(.35,1.0,sm(4.6,6.8,t))
    for n in ('tete','groin'): ob[n]['win']=float(W); ob[n].update_tag()
if __name__=='__main__':
    out,W,H,spp,f0,f1=sys.argv[1],*map(int,sys.argv[2:7]); st=int(sys.argv[7]) if len(sys.argv)>7 and sys.argv[7][0]!='-' else 1
    s=reset(W,H,spp,motion=True,transp=True); 
    if '--nomb' in sys.argv: s.render.use_motion_blur=False
    ob=build(); lights(); cam=camera(3.0); import time
    s.render.image_settings.color_mode='RGBA'
    def upd(sc,dg=None): pose(ob,cam,sc.frame_current/25+sc.frame_subframe/25)
    bpy.app.handlers.frame_change_pre.append(upd)
    for f in range(f0,f1,st):
        p=f'{out}{f:04d}.exr'
        if os.path.exists(p): continue
        t=time.time(); s.frame_set(f); s.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t,1),flush=True)
    import json; J={}
    for f in range(f0,f1): s.frame_set(f); q=cam.rotation_quaternion; J[f]=[list(cam.location),list(q),cam.data.lens/12]
    json.dump(J,open(out+'cam%d.json'%f0,'w'))
