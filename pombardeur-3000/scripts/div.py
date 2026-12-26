"""Cinq pombardeurs de formes differentes, meme famille : viande, laiton, ambre, boule rouge."""
import sys; sys.path.insert(0,'/home/user/work/axes')
from var import *
from scipy.spatial import cKDTree
def griffe(p,d,s=1):
    """boule rouge dans ses griffes, posee en p et tournee vers d"""
    q=Vector(d).normalized().to_track_quat('X','Z')@Euler((0,0,pi)).to_quaternion()
    old=set(bpy.data.objects); tete(); T=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Scale(s,4)@Matrix.Translation((1.42,0,-ZC))
    for o in set(bpy.data.objects)-old: o.matrix_basis=T@o.matrix_basis
def boyaux(C,h=.016,extra=None,k=.06):
    """C : liste de (points Nx3, rayons N) -> une seule peau"""
    P_=np.concatenate([c for c,_ in C]); R_=np.concatenate([r for _,r in C]); T=cKDTree(P_); lo=P_.min(0)-.42; hi=P_.max(0)+.42
    def f(P):
        Q=np.stack([p.ravel() for p in P],1); d,i=T.query(Q,k=4,workers=4); v=(d-R_[i]).min(1).reshape(P[0].shape)
        for e in extra or []: v=smin(v,e(P),k)
        return v
    return iso(f,lo,hi,h)
def saucisses(n,L,r,m): t=(np.arange(m)+.5)/m*n%1; return r*(.28+.72*np.clip(1-np.abs(2*t-1)**5,0,1)**.6)
def cornet(p,d,L,r,m='brass'):
    d=Vector(d).normalized(); e=quat(d); o=shell([(r,0),(r,L*.55),(r*1.25,L*.75),(r*1.9,L*.9),(r*3.1,L)],.022,m,cut=False); o.location=p; o.rotation_euler=e
    for t,k in ((.02,1.5),(.3,1.3),(.55,1.35)): ring(Vector(p)+d*L*t,r*k,r*.9,.07,'gold',e)
    torus(Vector(p)+d*L,r*3.1,.022,'gold',e)
    n=max(2,int(L*3))
    for i in range(n): q=Vector(p)+d*L*(.12+.4*i/n)+Vector((0,-r,0)); cyl(q,.032,.03,'black','y'); 
def cornemuse():
    pork2(); plinth(3.8,1.9); z0=1.5
    S=[((-.55,.05,z0+.45),(-.55,.05,1),1.15,.10),((-.12,.0,z0+.62),(-.16,.0,1),1.75,.115),((.34,.05,z0+.56),(.28,.08,1),1.3,.10),((.78,.0,z0+.32),(.85,-.05,.75),.95,.09)]
    def f(P):
        x,y,z=P; d=smin(ell(P,(-.1,0,z0),(1.08,.66,.70)),ell(P,(.62,0,z0-.06),(.62,.5,.5)),.3)
        d=d+.02*np.sin(9*x+3*z)*np.clip((z0-z)*2,0,1)
        for p,dd,L,r in S:
            q=np.array(p); u=np.array(dd)/np.linalg.norm(dd); d=smin(d,cap(P,tuple(q-u*.3),tuple(q+u*.10),r*2.4,r*1.35),.13)
        d=smin(d,cap(P,(-.8,-.1,z0-.02),(-1.28,-.16,z0+.02),.40,.36),.12)
        th=np.arctan2(z-z0,x+.1); d=d+.028*np.exp(-(y/.03)**2)
        return d
    iso(f,(-1.6,-.95,.6),(1.6,.95,2.7),.017)
    for p,dd,L,r in S:
        u=Vector(dd).normalized(); q=Vector(p)+u*.1
        for i in range(5): torus(q-u*(.01+.026*i),r*1.42,.014,'string',quat(u))
        cornet(q,dd,L,r)
    griffe((-1.30,-.16,z0+.02),(-1,-.12,.05),.72)
    # chalumeau d'ambre
    lathe([(.14,0),(.17,0),(.17,.85),(.14,.85)],'glass',(1.12,-.12,z0-.12),quat((1,-.15,-.42))); 
    d=Vector((1,-.15,-.42)).normalized(); b=Vector((1.12,-.12,z0-.12)); e=quat(d); cyl(b+d*.42,.137,.83,'amber',e,0); coil(b+d*.42,.09,.012,.74,9,'copper',e)
    for t in (0,.85): ring(b+d*t,.22,.05,.1,'brass',e); bolts(b+d*(t+.055),.185,8,ax=e,r=.015,h=.02)
    pipe([b+d*.9,b+d*1.1,Vector((1.75,-.28,.6)),Vector((1.75,-.28,.03))],.05,'copper',.15)
    for i in range(17):
        x=-.85+i*.1; q=(x+.1)/1.1; yy=-.66*math.sqrt(max(.02,1-q*q-.42**2))-.0; zz=z0-.30
        tube([(x-.02,yy-.01,zz+.06),(x,yy-.035,zz),(x+.02,yy+.02,zz-.06)],.010,'string')
    # filet, cadran, plaque
    gauge((-.05,-.72,z0-.05),.19,(-.1,0,0),'SOUFFLE',.8); crank((.55,-.52,z0-.12),(.1,-1,0)); 
    for x,y in ((-.6,-.35),(-.6,.35),(.55,-.3),(.55,.3)): tube([(x*.8,y*.8,z0-.5),(x*1.1,y*1.3,.5),(x*1.15,y*1.4,.05)],.045,'brass'); cyl((x*1.15,y*1.4,.04),.12,.08,'gold')
    tube([(-.3,-.62,z0-.3),(-.34,-.85,.85)],.011,'string'); tag((-.34,-.87,.70),('SOUFFLER','(jamais)'))
    return dict(t=(.1,0,1.72),d=12.2,az=-82,el=10)
def meduse():
    pork2(); plinth(4.2,2.0)
    for s in (-1,1):
        cyl((s*1.75,0,1.75),.075,3.5,'brass'); cyl((s*1.75,0,.06),.24,.12,'gold'); bolts((s*1.75,0,.13),.18,6); ball((s*1.75,0,3.68),.12,'gold'); cyl((s*1.75,0,1.2),.11,.08,'gold')
        tube([(s*1.75,0,2.9),(s*1.5,0,3.2),(s*1.2,0,3.45)],.04,'brass')
    cyl((0,0,3.47),.09,3.7,'wood','x'); cyl((0,0,3.47),.15,.3,'brass','x')
    for i in range(3): torus((0,0,3.26-i*.12),.06,.016,'steel','x' if i%2 else 'y')
    zt=1.98
    dome=[(.86,0),(.86,.25),(.78,.6),(.52,.87),(.2,.98),(.1,1.0)]; pr=smooth(dome); lathe(pr+[(max(.02,r-.03),z-.02) for r,z in pr[::-1]],'glass',(0,0,zt+.05)); lathe([(.001,.02)]+[(r*.945,z*.93+.01) for r,z in smooth(dome)[:-9]]+[(.001,.62)],'amber',(0,0,zt+.05)) if 0 else cyl((0,0,zt+.26),.81,.38,'amber')
    ring((0,0,zt+1.05),.16,.03,.14,'brass'); ring((0,0,zt),1.0,.3,.14,'brass'); torus((0,0,zt+.07),.98,.02,'gold'); torus((0,0,zt-.07),.98,.02,'gold'); bolts((0,0,zt+.08),.93,24)
    coil((0,0,zt+.28),.55,.035,.34,4,'copper'); mat('coeur',(1,.22,.01),0,.4,emit=1.6)
    for i in range(5): a=i*2*pi/5; cyl((.3*math.cos(a),.3*math.sin(a),zt+.55),.05,.35,'coeur'); cyl((.3*math.cos(a),.3*math.sin(a),zt+.34),.07,.08,'brass')
    # tentacules de saucisses
    R=random.Random(4); C=[]; T_=[]
    for i in range(13):
        a=i*2*pi/13+.12
        if abs((a+pi/2+pi)%(2*pi)-pi)<.62: continue
        n=R.choice((2,3,3,4)); L=n*.40; m=n*60; t=np.linspace(0,1,m); sw=R.uniform(.05,.14); ph=R.uniform(0,6)
        x=(.78+.10*np.sin(t*3+ph)+sw*t)*np.cos(a+.25*np.sin(t*4+ph)); y=(.78+.10*np.sin(t*3+ph)+sw*t)*np.sin(a+.25*np.sin(t*4+ph)); z=zt-.1-L*t
        c=np.stack([x,y,z],1); C.append((c,saucisses(n,L,.115,m)))
        for k in range(0,n): j=min(m-3,k*60+1); T_.append((c[j],c[j+2]-c[j]))
    def jupe(P):
        x,y,z=P; rr=np.sqrt(x*x+y*y); th=np.arctan2(y,x); d=np.abs(z-(zt-.14-(rr-.7)*.8+.07*np.sin(th*13)*np.clip((rr-.7)*3,0,1)))-.035; return smax(d,smax(rr-1.16,.55-rr,.04),.04)*.6
    boyaux(C,.016,[jupe],.04)
    for c,d in T_:
        for s in (-1,0,1): torus(Vector(c)+Vector((0,0,s*.018)),.045,.012,'string')
    # boule rouge
    coil((0,0,1.38),.10,.02,.95,11,'steel'); cyl((0,0,.93),.16,.07,'brass'); ball((0,0,.62),.32,'red'); torus((0,0,.62),.325,.025,'gold')
    lathe([(.12,0),(.5,.04),(.72,.17),(.75,.17),(.52,.0),(.12,-.04)],'brass',(0,0,.05))
    gauge((0,-1.03,zt),.17,(0,0,0),'GOUTTES',.4); tube([(1.75,-.08,1.2),(1.72,-.25,1.0)],.011,'string'); tag((1.62,-.27,.86),('NE PAS','CARESSER'))
    pipe([(-1.05,0,zt),(-1.4,0,zt),(-1.4,0,.75),(-1.4,-.0,.03)],.045,'copper',.16); torus((-1.4,-.12,1.3),.11,.02,'red','y'); cyl((-1.4,0,1.3),.08,.16,'brass')
    return dict(t=(0,0,1.75),d=12.6,az=-84,el=8)
def marcheuse():
    pork2(); group(lambda:plinth(4.1,1.9),(.12,0,0),(0,0,0)); c0=Vector((-.1,0,1.86)); R=1.12; n=9; m=n*70
    t=2*pi*np.arange(m)/m; c=np.stack([c0.x+R*np.cos(t),0*t,c0.z+R*np.sin(t)],1); ex=[]; nails=[]
    off=-pi/2
    for i in range(n):
        an=off+i*2*pi/n; a_=an; u=np.array([math.cos(an),0,math.sin(an)]); p=np.array(c0)+u*(R+.1); q=np.array(c0)+u*(R+.56); ex.append(lambda P,p=p,q=q: cap(P,p,q,.15,.10)); nails.append((q,u))
    rr=saucisses(n,1,.235,m); rr=np.roll(rr,int((off+pi/n)/(2*pi)*m))  # etranglements entre les pattes
    boyaux([(c,rr)],.017,ex,.08)
    for q,u in nails:
        u=Vector(u); w=Vector((u.z,0,-u.x)); ring(Vector(q)-u*.09,.145,.09,.07,'brass',quat(u))
        for s in (-1,1): o=ball(Vector(q)+u*.06+w*s*.05,.08,'nail',s=(.75,1.1,1.25)); o.rotation_euler=quat(u)
    for i in range(n):
        a=off+(i+.5)*2*pi/n; p=c0+Vector((math.cos(a),0,math.sin(a)))*R; d=Vector((-math.sin(a),0,math.cos(a)))
        for s in (-1,0,1): torus(p+d*s*.022,.078,.014,'string',quat(d))
        # rayon : ampoule d'ambre
        u=Vector((math.cos(a),0,math.sin(a))); e=quat(u); cyl(c0+u*.62,.022,.5,'steel',e); 
        if i%3==0: cyl(c0+u*.64,.085,.3,'amber',e); 
        else: cyl(c0+u*.64,.06,.3,'copper',e)
        for s in (-1,1): cyl(c0+u*(.64+s*.17),.1,.04,'brass',e)
    for y in (-.15,.15): torus(c0+Vector((0,y,0)),.84,.028,'brass','y'); torus(c0+Vector((0,y,0)),.42,.03,'gold','y')
    gear(tuple(c0+Vector((0,.24,0))),.62,.07,36,'brass','y')
    ball(c0,.34,'red'); torus(c0+Vector((0,-.14,0)),.33,.035,'gold','y')
    # chevalet arriere et transmission
    cyl(c0+Vector((0,.5,0)),.06,.9,'steel','y')
    for s in (-1,1): tube([tuple(c0+Vector((0,.75,0))),(c0.x+s*.55,.75,.9),(c0.x+s*.85,.75,.05)],.06,'brass'); cyl((c0.x+s*.85,.75,.04),.16,.08,'gold')
    gear((.72,.24,1.55),.27,.07,16,'steel','y',ph=.1); cyl((.72,.5,1.55),.04,.7,'steel','y'); tube([(.72,.78,1.80),(1.55,.78,.95),(1.78,.78,.62),(1.55,.78,.45),(.62,.78,1.32),(.50,.78,1.62)],.028,'rubber',cyc=True); cyl((1.58,.78,.68),.2,.08,'steel','y'); box((1.55,.45,.38),(.75,.55,.76),'iron',.06); None
    gauge((1.4,.12,.5),.17,(0,0,0),'PAS/MIN',.6); box((1.75,.16,.5),(.22,.03,.3),'black',.01); [ball((1.75,.14,.4+.1*i),.028,m_) for i,m_ in enumerate(('green','glow','hot'))]
    turbo((1.72,.35,1.03),.34); crank((1.55,.16,.2),(0,-1,0))
    tube([(-1.05,-.2,.95),(-1.25,-.55,.75)],.011,'string'); tag((-1.4,-.58,.62),('TENIR','EN LAISSE'))
    return dict(t=(.05,0,1.68),d=12.0,az=-80,el=10)
def clair(n,c,f):
    m=mat(n,c); nt=m.node_tree; o=nt.nodes['Material Output']; t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*c,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03
    w=nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=f; x=nt.nodes.new('ShaderNodeMixShader'); L=nt.links.new; p=nt.nodes.new('ShaderNodeMath'); p.operation='MULTIPLY'; p.inputs[1].default_value=.3; L(w.outputs['Facing'],p.inputs[0]); L(p.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs['Surface']); return m
def bocal():
    pork2(); clair('verre',(.97,.98,.97),.18); clair('bain',(1,.74,.40),.06)
    l=bpy.data.lights.new('b','POINT'); l.energy=60; l.color=(1,.7,.35); l.shadow_soft_size=.3; lo=bpy.data.objects.new('b',l); bpy.context.collection.objects.link(lo); lo.location=(.0,-.7,1.95)
    plinth(3.6,2.2); r0=.98; H=2.25
    ring((0,0,.12),1.14,.2,.24,'brass'); bolts((0,0,.25),1.07,20); torus((0,0,.25),1.12,.02,'gold')
    lathe([(r0-.05,.22),(r0,.22),(r0,H),(r0-.05,H)],'verre'); cyl((0,0,1.14),r0-.06,1.78,'bain',bev=0)
    zc=1.18
    def f(P):
        x,y,z=P; d=smin(ell(P,(.02,.05,zc),(.52,.42,.52)),ell(P,(.2,.0,zc+.32),(.34,.32,.32)),.18); d=smin(d,ell(P,(-.22,.05,zc+.3),(.3,.3,.28)),.14)
        d=d+.02*np.sin(8*x+5*z)*np.sin(7*y+4*z)
        c=np.array([-.1,-.52,zc-.02]); q=np.sqrt(((x-c[0])/1.15)**2+(z-c[2])**2); d=smin(d,smax(q-.2,np.abs(y+.42)-.14,.05),.09)
        for k in (-1,1): d=smax(d,-(np.sqrt(((x-c[0]-k*.085)/.75)**2+((z-c[2])/1.3)**2+np.clip(y+.48,0,None)**2)-.045),.02)
        for p,k in (((.45,-.1,zc+.05),.17),((-.42,-.15,zc+.12),.15),((.28,-.32,zc+.42),.13)): d=smin(d,ell(P,p,(k,k,k)),.1)
        for a,b in (((.3,0,zc+.5),(.35,.1,zc+.86)),((-.2,.05,zc+.45),(-.3,.1,zc+.8)),((.1,0,zc-.4),(.18,-.05,zc-.68))): d=smin(d,cap(P,a,b,.12,.085),.08)
        return d
    iso(f,(-.75,-.75,.35),(.85,.65,2.15),.011)
    for p,d,r in (((.34,.09,zc+.82),(.05,.1,.36),.11),((-.295,.1,zc+.76),(-.1,.05,.35),.11),((.175,-.045,zc-.62),(.08,-.05,-.28),.10)): ring(p,r+.02,r-.05,.08,'brass',quat(d))
    tube([(.35,.1,zc+.84),(.4,.12,zc+1.0),(.38,.1,H)],.05,'copper'); tube([(-.3,.1,zc+.78),(-.4,.1,zc+.95),(-.38,.1,H)],.05,'enam'); tube([(.18,-.05,zc-.66),(.25,-.05,.38),(.45,0,.25)],.05,'copper')
    for i in range(7): torus((.02,.05,zc-.12+i*.012),.50,.008,'string')
    R=random.Random(3)
    for i in range(34): a,q=R.uniform(0,6.28),R.uniform(.55,.86); ball((q*math.cos(a),q*math.sin(a),R.uniform(.4,1.95)),R.uniform(.014,.04),'verre')
    # couvercle
    ring((0,0,H+.03),1.12,.1,.2,'brass'); bolts((0,0,H+.14),1.04,20); torus((0,0,H+.13),1.10,.02,'gold'); cyl((0,0,H+.12),.7,.12,'brass')
    for i in range(6): a=i*pi/3+.3; cyl((1.07*math.cos(a),1.07*math.sin(a),1.2),.03,2.1,'steel')
    griffe((0,.05,H+.2),(0,0,1),.68)
    gauge((-.68,-.62,H+.3),.16,(-.3,0,-.3),'HUMEUR',.2); cyl((-.68,-.56,H+.18),.03,.2,'brass')
    for i,(x,y) in enumerate(((.62,-.5),(.8,-.2))): cyl((x,y,H+.2),.06,.14,'brass'); torus((x,y,H+.32),.1,.02,('red','enam')[i]); cyl((x,y,H+.28),.015,.1,'steel')
    pipe([(.9,.1,H+.13),(.9,.1,H+.5),(1.45,.1,H+.5),(1.45,.1,.9),(1.45,.1,.35)],.06,'copper',.18); turbo((1.35,-.25,.42),.36); pipe([(-1.0,.1,H+.13),(-1.0,.1,H+.4),(-1.42,.1,H+.4),(-1.42,.1,.3)],.045,'copper',.15); cyl((-1.42,.1,.95),.14,.7,'amber'); 
    for z in (.58,1.32): cyl((-1.42,.1,z),.18,.08,'brass')
    box((0,-1.13,.13),(.55,.04,.17),'gold',.01); text('CONTENU : OUI',(0,-1.155,.13),.062,'black',ex=.001)
    crank((-1.12,-.35,.14),(-.5,-1,0)); tube([(1.45,.04,1.75),(1.5,-.1,1.55)],.011,'string'); tag((1.55,-.14,1.4),('NE PAS','NOURRIR'))
    return dict(t=(0,0,1.62),d=11.6,az=-86,el=9)
def soufflet():
    pork2(); plinth(4.4,2.0); c0=(0,0,1.02); R=1.12; k=17; N_=k*16; pts=[];rad=[]
    for i in range(N_+1):
        a=pi-pi*i/N_; pts.append((R*math.cos(a),0,c0[2]+R*1.02*math.sin(a))); u=(i/16)%1; z=1-abs(2*u-1); rad.append(.37+.13*z**.8)
    tube(pts,1,'pork',poly=True,radii=rad,res=24)
    for j in (4,9,13): i=j*16; d=Vector(pts[i+1])-Vector(pts[i-1]); ring(pts[i],.43,.3,.05,'brass',quat(d)); 
    for s in (-1,1):
        x=s*R; box((x,0,.5),(1.12,1.12,.80),'wood',.06); ring((x,0,.97),.56,.2,.12,'brass'); bolts((x,0,1.04),.50,16); box((x,0,.09),(1.2,1.2,.06),'brass',.015); box((x,0,.89),(1.16,1.16,.04),'brass',.012)
        for sx in (-1,1):
            for sy in (-1,1): ball((x+sx*.5,sy*.5,.05),.075,'gold')
    # touches a gauche, boutons a droite
    for i in range(8): box((-1.12-.43+i*.123,-.60,.42),(.115,.16,.42),'ivory',.012); 
    for i in (0,1,3,4,5): box((-1.12-.368+i*.123,-.66,.52),(.06,.14,.24),'black',.01)
    for i in range(5):
        for j in range(3): cyl((1.12-.36+i*.18+.04*(j%2),-.58,.28+j*.16),.055,.05,'chrome','y'); ball((1.12-.36+i*.18+.04*(j%2),-.605,.28+j*.16),.045,('red','enam','ivory')[(i+j)%3])
    # boule rouge sous l'arche
    cyl((0,0,.05),.3,.1,'brass'); coil((0,0,.33),.15,.028,.45,5,'steel'); cyl((0,0,.57),.2,.05,'brass'); ball((0,0,.84),.30,'red'); torus((0,0,.84),.305,.022,'gold')
    # reservoirs d'ambre et cornets
    for s in (-1,1):
        x=s*1.86; cyl((x,.2,.95),.15,.85,'amber'); coil((x,.2,.95),.09,.014,.75,8,'copper')
        for z in (.5,1.4): cyl((x,.2,z),.2,.1,'brass')
        cyl((x,.2,.24),.07,.42,'brass'); pipe([(x,.2,1.44),(x,.2,1.7),(s*1.5,.2,1.7)],.04,'copper',.12)
    cornet((-.30,.1,2.5),(-.35,-.15,1),.75,.075); cornet((.32,.1,2.5),(.4,-.15,1),.55,.065)
    def oreilles(P):
        d=9+0*P[0]
        return d
    gauge((0,-.52,2.14),.18,(-.0,0,0),'PLIS',.7); 
    tube([(1.45,-.5,1.0),(1.62,-.75,.95)],.011,'string'); tag((1.78,-.78,.82),('EN LA','MINEUR'),(pi/2,0,.1)); crank((-1.72,-.35,.62),(-1,-.3,0))
    return dict(t=(0,0,1.45),d=12.0,az=-83,el=11)
W=dict(cornemuse=cornemuse,meduse=meduse,marcheuse=marcheuse,bocal=bocal,soufflet=soufflet)
if __name__=='__main__':
    v,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    reset(); c=W[v](); studio(c['t'],c['d'],c['az'],c['el'])
    if len(sys.argv)>5: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[5],compress=True)
    render(out,w,w*3//4,spp)
