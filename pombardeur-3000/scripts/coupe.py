"""Pombardeur Turbo Ambre 3000 : version 2 fermee ou ouverte, avec son interieur."""
import sys; sys.path.insert(0,'/home/user/work/axes')
from var import *
A0,A1=math.radians(98),math.radians(206); RC=.625
n1=(-math.sin(A0),math.cos(A0)); n2=(math.sin(A1),-math.cos(A1))
def ouvert(f,t0,t1):
    """couche de viande entre les profondeurs t0 et t1, secteur avant retire"""
    def g(P):
        x,y,z=P; d=f(P); q=z-ZC; r=np.maximum(-(y*n1[0]+q*n1[1]),-(y*n2[0]+q*n2[1]))
        v=np.maximum(d+t0,-(d+t1)) if t1 else d+t0
        return np.maximum(v,-r)
    return g
def coin():
    bm=bmesh.new(); a=[A0+(A1-A0)*i/16 for i in range(17)]; pts=[(0,0)]+[(RC*math.cos(t),RC*math.sin(t)) for t in a]
    L_=[[bm.verts.new((x,y,ZC+z)) for y,z in pts] for x in (-2.6,2.02)]
    bm.faces.new(L_[0]); bm.faces.new(L_[1][::-1])
    for i in range(len(pts)): j=(i+1)%len(pts); bm.faces.new((L_[0][i],L_[1][i],L_[1][j],L_[0][j]))
    o=fin(bm,'coin','cut',smooth=False); o.hide_render=True; o.hide_viewport=False; return o
def couper(objs,cutter,propre=()):
    dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    for o in list(objs):
        if o.type not in ('MESH','CURVE') : continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); T=np.array(o.matrix_world); W_=V@T[:3,:3].T+T[:3,3]
        y,q=W_[:,1],W_[:,2]-ZC; ins=(y*n1[0]+q*n1[1]>1e-3)&(y*n2[0]+q*n2[1]>1e-3)&(y*y+q*q<RC*RC)
        k=ins.mean()
        if k>.97: bpy.data.objects.remove(o); continue
        if k<.004 and o.type=='CURVE': continue
        if k==0 and len(V)<800: continue
        if o.type=='CURVE': n=bpy.data.objects.new('c',me); bpy.context.collection.objects.link(n); n.matrix_world=o.matrix_world; bpy.data.objects.remove(o); o=n
        b=o.modifiers.new('coupe','BOOLEAN'); b.operation='DIFFERENCE'; b.solver='EXACT'; b.object=cutter; m=o.data.materials[0].name if o.data.materials else ''
        b.material_mode='INDEX' if m in ('amber','ambrecoupe','red','ivory','coeur') or o in propre else 'TRANSFER'
def nouveaux(f):
    a_=set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in a_]
def boule_int():
    c=(-1.86,0,ZC)
    def sph(r,th,m):
        N_=36; pr=[(max(.0004,r*math.sin(pi*i/N_)),-r*math.cos(pi*i/N_)) for i in range(N_+1)]; ri=r-th
        return lathe(pr+[(max(.0003,ri*math.sin(pi*i/N_)),ri*math.cos(pi*i/N_)) for i in range(N_+1)],m,c)
    tg('bou',c); L_=[sph(.43,.035,'red'),sph(.391,.045,'gras'),sph(.342,.02,'copper'),sph(.30,.025,'brass')]; tg()
    return L_
def boule_coeur():
    c=Vector((-1.86,0,ZC)); ball(c,.115,'coeur'); 
    for r,e in ((.15,(.3,.2,0)),(.185,(1.1,.5,0)),(.225,(.5,1.3,0))): torus(c,r,.010,'gold',e)
    for i in range(14):
        zf=1-2*(i+.5)/14; a_=i*2.4; d=Vector((math.sqrt(1-zf*zf)*math.cos(a_),math.sqrt(1-zf*zf)*math.sin(a_),zf))
        if d.y*n1[0]+d.z*n1[1]>.1 and d.y*n2[0]+d.z*n2[1]>.1: continue
        cyl(c+d*.25,.022,.05,'enam',quat(d)); 
    cyl((-1.50,0,ZC),.03,.75,'chrome','x')
def cables(a_,b,n,seed,sag=.05,r=.0085):
    R=random.Random(seed); a_,b=Vector(a_),Vector(b)
    for i in range(n):
        o=Vector((R.uniform(-.02,.02),R.uniform(-.02,.02),R.uniform(-.02,.02))); m=(a_+b)/2+o*2.5+Vector((0,-.02,-sag*R.uniform(.4,1.4)))
        p=a_+Vector((0,0,.018*(i-n/2))); q=b+Vector((.018*(i-n/2),0,0)); tube([p,p+(m-p)*.5+o,m,q+(m-q)*.5-o,q],r,('red','blue','enam','ivory','black','vert')[i%6])
def avant():
    # moteur, reducteur, couronne de circuits
    motor((-1.02,0,ZC),.245,.36,'x'); ring((-1.02,0,ZC),.275,.25,.04,'brass','x'); 
    for x in (-1.25,-.79): ring((x,0,ZC),.30,.07,.03,'steel','x'); bolts((x-.02,0,ZC),.26,10,ax='x',r=.013,h=.02); torus((x,0,ZC),.075,.018,'gold','x')
    tg('rot',(-1.315,0,ZC),(1,0,0),1); gear((-1.315,0,ZC),.10,.05,14,'steel','x',ph=.1)
    for i in range(4): a_=i*pi/2+.4; tg('rot',(-1.315,.185*math.cos(a_),ZC+.185*math.sin(a_)),(1,0,0),-1.08); gear((-1.315,.185*math.cos(a_),ZC+.185*math.sin(a_)),.092,.045,13,'brass','x'); cyl((-1.315,.185*math.cos(a_),ZC+.185*math.sin(a_)),.02,.09,'chrome','x')
    tg('rot',(-.715,0,ZC),(1,0,0),.4); gear((-.715,0,ZC),.20,.035,26,'brass','x'); tg('rot',(-.715,-.17,ZC+.17),(1,0,0),-1.04); gear((-.715,-.17,ZC+.17),.065,.04,10,'steel','x'); cyl((-.66,-.17,ZC+.17),.012,.14,'chrome','x')
    tg(); cyl((-.6,0,ZC),.035,.5,'chrome','x'); 
    for i in range(3):
        a_=A1+.25+i*.42; p=Vector((-1.02,.31*math.cos(a_),ZC+.31*math.sin(a_))); pcb(p,.42,.12,(a_-pi/2+pi,0,0),seed=20+i)
    cables((-1.2,-.12,ZC-.24),(-.74,-.14,ZC-.22),7,3,.02); 
    for i in range(3): cyl((-1.16+.13*i,.0,ZC+.29),.03,.07,('blue','enam','blue')[i]); 
    cyl((-.92,.03,ZC+.29),.018,.08,'steel')
def turbine():
    cyl((0,0,ZC),.045,.98,'chrome','x')
    tg('rot',(0,0,ZC),(1,0,0),1)
    for k,x in enumerate((-.27,-.09,.09,.27)):
        cyl((x,0,ZC),.085,.05,'gold','x'); r_=(.20,.24,.24,.20)[k]; torus((x,0,ZC),r_+.012,.010,'brass','x')
        for i in range(16): a_=2*pi*i/16+x*2; box((x,(r_*.5+.035)*math.cos(a_),ZC+(r_*.5+.035)*math.sin(a_)),(.045,r_-.07,.008),'chrome',.001,(a_,0,0)).rotation_euler=(Matrix.Rotation(a_,3,'X')@Matrix.Rotation(.6,3,'Y')).to_euler()
    for x in (-.18,0,.18): cyl((x,0,ZC),.10,.018,'coeur','x'); cyl((x,0,ZC),.075,.05,'dark','x')
    tg()
def arriere_int():
    # reservoir a gras ambre avec flotteur, circuits, reducteur de queue
    x0=.80; 
    for i in range(5): torus((x0-.15+i*.075,.0,ZC),.285,.008,'gold','x')
    pass
    coil((x0,.06,ZC-.13),.06,.010,.30,9,'copper','x')
    pcb((1.24,.06,ZC-.02),.42,.42,(pi/2,0,0),seed=31); pcb((1.24,-.08,ZC-.185),.40,.20,(.35,0,0),seed=33); 
    for x in (1.05,1.43):
        for z in (-.21,.17): cyl((x,.12,ZC+z),.012,.14,'brass','y')
    pcb((1.02,.05,ZC+.0),.40,.30,(pi/2,0,pi/2),seed=35,leds=False)
    box((1.24,.0,ZC+.235),(.34,.16,.10),'dark',.01); 
    for i in range(7): box((1.10+i*.046,.0,ZC+.30),(.012,.15,.06),'steel',.002)
    for i,m in enumerate(('hot','glow','green','hot','glow')): ball((1.10+i*.07,-.085,ZC+.235),.016,m)
    cables((1.02,-.05,ZC-.1),(1.36,-.10,ZC-.10),8,5,.06); cables((1.40,.02,ZC+.1),(1.56,-.02,ZC+.03),5,7,.02); cables((.52,-.1,ZC-.2),(.98,-.04,ZC-.24),6,9,.03)
    # vis sans fin vers la queue
    ring((1.58,0,ZC),.17,.04,.05,'brass','x'); bolts((1.55,0,ZC),.13,8,ax='x',r=.010,h=.016); tg('rot',(1.64,0,ZC),(1,0,0),.8); gear((1.64,0,ZC),.12,.04,16,'steel','x'); cyl((1.78,0,ZC),.022,.42,'chrome','x'); coil((1.80,0,ZC),.036,.011,.26,8,'brass','x'); tg()
def reservoir():
    x0=.80; return [lathe([(.262,-.20),(.285,-.20),(.285,.20),(.262,.20)],'brass',(x0,0,ZC),(0,pi/2,0)),cyl((x0-.205,0,ZC),.285,.025,'brass','x',.004),cyl((x0+.205,0,ZC),.285,.025,'brass','x',.004)]
def mats2():
    pork2(); mat('gras',(.90,.74,.56),0,.35,coat=.2,bump=.15,scale=25); mat('vert',(.02,.28,.06),0,.35); mat('coeur',(1,.30,.02),0,.4,emit=5); mat('ambrecoupe',(1,.40,.05),0,.12,trans=.55,emit=.25,ior=1.34,coat=.5)
    m=mat('maigre',(.42,.035,.03),0,.38,coat=.35,bump=.25,scale=40); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Scale'].default_value=.04
    co=nt.nodes.new('ShaderNodeTexCoord'); w=nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=9; w.inputs['Detail'].default_value=7; w.inputs['Distortion'].default_value=2.2; r=nt.nodes.new('ShaderNodeValToRGB')
    e=r.color_ramp.elements; e[0].position=.40; e[0].color=(.30,.018,.016,1); e[1].position=.62; e[1].color=(.80,.36,.27,1); k=e.new(.55); k.color=(.46,.045,.035,1)
    L=nt.links.new; L(co.outputs['Object'],w.inputs['Vector']); L(w.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color'])
def P5():
    """version ouverte"""
    mats2(); plinth(4.4,1.8); c=coin(); E3=((.42,-.62,.7),(2.32,.62,2.35)); E1=((-1.5,-.62,.7),(-.42,.62,1.95))
    for f,E_ in ((flesh1,E1),(flesh3,E3)):
        for t0,t1,m in ((0,.028,'pork'),(.0315,.070,'gras'),(.0735,.128,'maigre')): iso(ouvert(f,t0,t1),*E_,.0095 if not WEB[0] else .0125,m).modifiers['s'].iterations=2
    T_=[o for o in nouveaux(tete)]; r=[o for o in T_ if o.type=='MESH' and o.data.materials[0].name=='red']; [T_.remove(o) or bpy.data.objects.remove(o) for o in r]
    B_=nouveaux(boule_int)
    F=nouveaux(lambda:[tube([tuple(surf(R1,x,2*pi*i/N1+s*CX*x,.0)) for x in np.linspace(-1.4,-.52,60)],.0125,'string',poly=True) for s in (-1,1) for i in range(N1)])
    def ch():
        flange(-.47,.60,.08); flange(.47,.60,.08); knurl(-.40,.53,.05,60); knurl(.40,.53,.05,60); lathe([(.44,-.39),(.47,-.39),(.47,.39),(.44,.39)],'glass',(0,0,ZC),(0,pi/2,0))
        ring((0,0,ZC),.435,.285,.76,'ambrecoupe','x',0); coil((0,0,ZC),.36,.026,.66,6,'copper','x')
        for i in range(8):
            t=2*pi*i/8+.39; cyl((0,.535*math.cos(t),ZC+.535*math.sin(t)),.02,.96,'steel','x')
            for s in (-1,1): cyl((s*.5,.535*math.cos(t),ZC+.535*math.sin(t)),.04,.05,'gold','x',n=6,bev=.005)
    C_=nouveaux(ch); D_=nouveaux(lambda:reservoir()); Am=nouveaux(lambda:cyl((.80,0,ZC-.0),.258,.37,'ambrecoupe','x',0))
    couper(T_+B_+F+C_+D_+Am,c,B_)
    boule_coeur(); avant(); turbine(); arriere_int()
    # tout ce qui reste de la version 2 hors du secteur ouvert
    chambre_haut=nouveaux(chambre); ok=lambda o:(o.matrix_world.translation.z-ZC>.60 or o.matrix_world.translation.z-ZC<-.70)
    bpy.context.view_layer.update()
    for o in chambre_haut:
        z=(o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8)).z-ZC
        if -.60<z<.585: bpy.data.objects.remove(o)
    tuyau_g(); tuyau_d()
    for o in nouveaux(arriere):
        bpy.context.view_layer.update(); p=o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8); m=o.data.materials[0].name if o.type!='FONT' else ''
        if m=='pork' or (p.y<-.38 and p.x<1.9 and p.z>ZC-.25) : bpy.data.objects.remove(o)
    a(lambda:turbo((-.93,.62,ZC-.05),.3,(0,0,pi)),0); pupitre(); berceau((-.95,1.12))
def P6(): mats2(); P4()
VU=dict(ouvert=((.3,0,1.17),9.7,-84,17,60),avant=((-1.25,-.1,1.36),4.7,-97,20,75),centre=((-.05,-.1,1.36),3.9,-90,20,75),arriere=((1.12,-.1,1.36),4.3,-84,20,75))
LEG=[('Cœur de boule',(-1.86,-.05,1.32)),('Coques de boule',(-2.10,-.20,1.50)),('Reducteur',(-1.32,-.19,1.40)),('Moteur',(-1.02,-.24,1.32)),('Viande',(-.62,-.05,1.80)),('Bobine',(0,-.05,1.68)),('Turbine',(.09,-.2,1.32)),('Lampes',(0,0,2.2)),('Reservoir',(.80,-.15,1.25)),('Circuits',(1.24,.0,1.34)),('Vis',(1.80,-.04,1.32)),('Queue',(2.5,0,1.38))]
if __name__=='__main__':
    etat,v,w,h,spp,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    reset(); (P5 if etat=='coupe' else P6)()
    V_=VU[v] if v in VU else ((.28,0,1.15),10.6,float(v),12,60); studio(*V_)
    if len(sys.argv)>7: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[7],compress=True)
    if v=='ouvert':
        from bpy_extras.object_utils import world_to_camera_view as wc; import json
        S=bpy.context.scene; S.render.resolution_x=w; S.render.resolution_y=h; bpy.context.view_layer.update(); json.dump([[n,*[round(t,4) for t in wc(S,S.camera,Vector(p))[:2]]] for n,p in LEG],open('/home/user/work/axes/leg.json','w'))
    w0=bpy.context.scene; render.__globals__['H_']=h
    S=bpy.context.scene; render(out,w,h,spp)
