import sys; sys.path.insert(0,'/home/user/work/axes')
from kit import *
def A():  # L'Alambic
    plinth(6.2,3.0)
    shell([(1.12,.12),(1.12,.5),(1.12,.95)],.07,'iron')
    ring((0,0,.12),1.2,1.02,.1,'brass',cut=True); ring((0,0,.95),1.24,1.04,.12,'brass',cut=True); bolts((0,0,1.02),1.17,28)
    for i in range(20):
        a=i*2*pi/20; box((1.13*math.cos(a),1.13*math.sin(a),.52),(.03,.12,.42),'black',.01,(0,0,a),cut=True)
    shell([(1.06,.98),(1.38,1.2),(1.5,1.55),(1.38,1.95),(1.0,2.3),(.55,2.52),(.42,2.7),(.42,3.05)],.06,'copper')
    ring((0,0,1.56),1.535,1.44,.1,'brass',cut=True); bolts((0,0,1.56),1.53,1)
    for i in range(36):
        a=i*2*pi/36; ball((1.535*math.cos(a),1.535*math.sin(a),1.56),.022,'brass',cut=True)
    ring((0,0,2.72),.52,.38,.08,'brass',cut=True); ring((0,0,3.05),.52,.05,.1,'brass',cut=True); bolts((0,0,3.12),.44,12)
    # liquide ambre
    pr=[(.001,1.03),(1.0,1.03),(1.3,1.2),(1.42,1.5),(1.42,1.62),(.001,1.62)]; liquid(lathe(pr,'amber'))
    # interieur
    cyl((0,0,2.0),.045,2.3,'chrome')
    for z in (1.25,1.5): 
        for i in range(4): box((.32*math.cos(i*pi/2+z),.32*math.sin(i*pi/2+z),z),(.55,.05,.17),'steel',.01,(.5,0,i*pi/2+z))
    coil((0,0,1.27),.82,.045,.36,3,'hot')
    for z,R in ((1.95,1.3),(2.2,1.02),(2.42,.66)):
        cyl((0,0,z),R,.035,'brass',cut=True)
        for k in range(1,int(R/.16)):
            for i in range(6*k): a=2*pi*i/(6*k); cyl((k*.16*math.cos(a),k*.16*math.sin(a),z+.03),.036,.05,'copper',n=16,bev=.006,cut=True)
    gear((0,0,2.72),.3,.07,22,'brass'); gear((.0,0,2.9),.22,.06,16,'steel')
    motor((0,0,.53),.62,.62); gear((0,0,.9),.36,.05,26,'brass')
    for s,a in enumerate((-.45,-2.1)): pcb((.93*math.cos(a),.93*math.sin(a),.52),.62,.5,(pi/2,0,a+pi/2),seed=s+3)
    # regulateur a boules rouges
    cyl((0,0,3.45),.05,.8,'brass'); cyl((0,0,3.2),.15,.12,'brass'); cyl((0,0,3.82),.11,.1,'brass'); ball((0,0,3.92),.07,'brass'); ring((0,0,3.4),.13,.05,.08,'steel')
    for i in range(3):
        a=-1.2+i*2*pi/3; c,s=math.cos(a),math.sin(a); tube([(.08*c,.08*s,3.82),(.62*c,.62*s,3.52)],.022,'brass'); tube([(.12*c,.12*s,3.4),(.4*c,.4*s,3.62)],.016,'steel'); ball((.7*c,.7*s,3.46),.19,'red')
    # col de cygne + condenseur verre
    pipe([(.4,.1,2.88),(1.0,.1,2.88),(1.35,.1,3.2),(2.25,.1,3.2),(2.25,.1,2.42)],.13,'copper',.35)
    x=2.25; y=.1
    lathe([(.5,.35),(.54,.35),(.54,2.2),(.5,2.2)],'glass',(x,y,0)); cyl((x,y,1.0),.49,1.25,'amber'); 
    for z in (.27,2.27): cyl((x,y,z),.62,.16,'brass'); bolts((x,y,z+.09),.55,12)
    coil((x,y,1.28),.32,.05,1.7,8,'copper')
    for i in range(4): a=pi/4+i*pi/2; cyl((x+.58*math.cos(a),y+.58*math.sin(a),1.27),.025,2,'steel')
    pipe([(1.75,-.1,.6),(1.4,-.55,.6),(1.4,-1.1,.6),(1.4,-1.1,.3)],.05,'copper'); 
    # turbo a gauche
    turbo((-2.05,-.35,.95),.72); box((-2.05,.05,.2),(.6,.7,.4),'iron',.05); pipe([(-1.6,-.35,1.62),(-1.6,-.35,2.3),(-1.6,.4,2.3),(-.95,.4,2.1)],.12,'steel',.25)
    pipe([(-2.5,.2,.05),(-2.5,.2,1.9),(-2.1,.7,2.1),(-1.1,.7,1.7)],.06,'copper')
    # cadrans
    gauge((-.62,-1.42,1.85),.27,(.35,0,-.42),'OSC/MIN',.86); gauge((-1.02,-1.2,1.22),.17,(0,0,-.72),'BAR',.5)
    for i,m in enumerate(('red','brass','enam')): 
        px=-1.75+.34*i; cyl((px,-1.22,.12),.09,.24,'brass'); cyl((px,-1.22,.3),.015,.2,'steel'); torus((px,-1.22,.4),.1,.022,m); [tube([(px,-1.22,.4),(px+.1*math.cos(q),-1.22+.1*math.sin(q),.4)],.01,m) for q in (0,2.1,4.2)]
    tube([(-1.95,-1.22,.12),(-.85,-1.22,.12)],.045,'copper')
    return dict(t=(0,0,1.68),d=12.9,az=-84,el=15,cut=lambda:wedge((0,0,0),-72,half=52,zlo=.0,zhi=3.3))
def B():  # Le Gros Cube : V8
    plinth(5.6,3.0)
    L=3.5; ang=math.radians(43); zc=.95
    for sx in (-1.3,1.3):
        for sy in (-.75,.75): box((sx,sy,.2),(.35,.25,.4),'dark',.04); cyl((sx,sy,.05),.2,.1,'rubber')
    # carter creux
    o=box((0,0,.85),(L,1.35,1.1),'iron',.1,cut=True); h=box((0,0,.86),(L-.24,1.08,.95),'iron',0); h.hide_render=True
    m=o.modifiers.new('h','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; m.solver='EXACT'
    liquid(box((0,0,.5),(L-.26,1.06,.2),'amber',0))
    cyl((0,0,zc),.11,L+.7,'chrome','x')
    xs=[-1.2,-.4,.4,1.2]; ph=[0,pi/2,3*pi/2,pi]
    for k,x in enumerate(xs):
        c=ph[k]-.4; py,pz=.2*math.cos(c),.2*math.sin(c)
        for s in (-1,1):
            g=box((x+s*.2,-py*.35,zc-pz*.35),(.09,.32,.66),'steel',.04,(c-pi/2,0,0))
        cyl((x,py,zc+pz),.1,.34,'chrome','x')
        for side in (-1,1):
            u=Vector((0,side*math.sin(ang),math.cos(ang))); top=Vector((x+side*.07,0,zc))+u*1.45+u*(.18*math.sin(c+side)); crank=Vector((x+side*.07,py,zc+pz))
            d=top-crank; q=d.to_track_quat('Z','Y').to_euler(); r=(side*-ang,0,0)
            box(crank+d*.5,(.07,.12,d.length-.2),'steel',.02,tuple(q)); ring(crank,.17,.1,.1,'steel','x'); ring(top,.1,.05,.09,'brass','x')
            cyl(top+u*.12,.285,.36,'chrome',r); 
            for j in range(3): ring(top+u*(.2-.05*j),.293,.27,.018,'dark',r)
            # soupapes + ressorts, chambre incandescente
            cyl(top+u*.38,.27,.05,'glow',r)
            for s in (-1,1):
                b=Vector((x+side*.07+s*.13,0,zc))+u*2.12; cyl(b,.018,.42,'chrome',r); coil(b+u*.1,.055,.012,.2,5,'brass',r); cyl(b-u*.2,.09,.03,'chrome',r)
    for side in (-1,1):
        u=Vector((0,side*math.sin(ang),math.cos(ang))); r=(side*-ang,0,0); near=side<0
        # banc : bloc perce
        o=box(Vector((0,0,zc))+u*1.32,(L,.86,1.0),'iron',.05,r,cut=near); 
        for x in xs:
            b=cyl(Vector((x+side*.07,0,zc))+u*1.32,.3,1.3,'iron',r,bev=0); b.hide_render=True; m=o.modifiers.new('h','BOOLEAN'); m.object=b; m.operation='DIFFERENCE'; m.solver='EXACT'
            lathe([(.3,-.5),(.325,-.5),(.325,.5),(.3,.5)],'chrome',Vector((x+side*.07,0,zc))+u*1.32,r,cut=near)
        o=box(Vector((0,0,zc))+u*2.02,(L,.9,.36),'steel',.04,r,cut=near); h=box(Vector((0,0,zc))+u*2.08,(L-.2,.66,.34),'steel',0,r); h.hide_render=True; m=o.modifiers.new('h','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; m.solver='EXACT'
        o=box(Vector((0,0,zc))+u*2.36,(L-.06,.76,.36),'enam',.12,r,cut=near); h=box(Vector((0,0,zc))+u*2.3,(L-.26,.56,.34),'enam',.0,r); h.hide_render=True; m=o.modifiers.new('h','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; m.solver='EXACT'
        cyl(Vector((0,0,zc))+u*2.38,.045,L-.3,'chrome','x')
        for x in xs:
            for s in (-1,1): cyl(Vector((x+side*.07+s*.13,0,zc))+u*2.37,.09,.07,'steel','x',r2=.09)
        for i in range(7): cyl(Vector((-1.5+i*.5,side*.02,zc))+u*2.55,.03,.05,'chrome',r,n=6)
        w=Vector((0,side*math.cos(ang),-math.sin(ang)))
        for i in range(9):
            if not near: box(Vector((-1.5+i*.375,0,zc))+u*1.3+w*.44,(.06,.05,.8),'iron',.01,r)
        # collecteurs
        for i,x in enumerate(xs):
            a=Vector((x,0,zc))+u*2.0+w*.42; b=a+w*.38; e=Vector((-1.95-.0*i,side*(1.62+.06*i),1.35+.1*i))
            tube([a,b,b+Vector((-.25,side*.1,-.3)),e+Vector((.5+.1*i,0,0)),e],.085,'copper') if not near else None
    # couvre-culasse : inscription sur le cote loin et pres
    u=Vector((0,-math.sin(ang),math.cos(ang)))
    text('TURBO AMBRÉ 3000',Vector((0,0,zc))+u*2.55+Vector((0,math.cos(ang),math.sin(ang)))*.17,.24,'ivory',(ang,0,0),ex=.02)
    def near_details():
        w=Vector((0,-math.cos(ang),-math.sin(ang))); r=(ang,0,0); b0=Vector((0,0,zc))
        for i in range(12): box(b0+u*1.3+w*.44+Vector((-1.6+i*.291,0,0)),(.07,.08,.84),'iron',.015,r)
        for i,x in enumerate(xs):
            a=b0+u*2.0+w*.42+Vector((x,0,0)); q=tuple(w.to_track_quat('Z','Y').to_euler()); cyl(a+w*.03,.15,.05,'brass',q); bolts(a+w*.06,.12,6,r=.018,h=.03,ax=q)
            b=a+w*.36; e=Vector((-1.75,-1.42-.05*i,.62+.17*i)); tube([a,b,b+Vector((-.12,-.02,-.35)),e+Vector((.75+.2*i,0,.02)),e],.085,'copper')
        cyl((-1.8,-1.5,.88),.33,.16,'copper','x')
        for i in range(6): box((-1.4+i*.55,-.69,.75),(.06,.05,.7),'iron',.015)
        for i in range(9): cyl((-1.55+i*.39,-.72,.38),.035,.05,'steel','y',n=6)
    hidden(near_details)
    for x in xs:
        p=Vector((0,0,zc))+u*2.52+Vector((x,0,0))-Vector((0,-math.cos(ang),-math.sin(ang)))*.3; cyl(p,.06,.12,'red',(ang,0,0)); tube([p+u*.05,p+u*.3,Vector((x*.8,-.25,2.95)),Vector((x*.5,.0,2.9))],.022,'rubber') 
    # vallee : reservoir verre + injecteurs
    lathe([(.27,-1.45),(.30,-1.45),(.30,1.45),(.27,1.45)],'glass',(0,0,2.62),(0,pi/2,0)); cyl((0,0,2.62),.262,2.86,'amber','x',0)
    for x in (-1.47,1.47,0): cyl((x,0,2.62),.35,.12,'brass','x'); 
    for s in (-1,1): bolts((s*1.54,0,2.62),.27,8,ax='x')
    for x in xs:
        for s in (-1,1): pipe([(x,s*.25,2.5),(x,s*.42,2.35),(x,s*.72,2.1)],.045,'brass')
    box((0,0,2.18),(2.6,.5,.2),'dark',.05)
    # avant : poulies + courroie
    X=L/2+.2
    P=[(0,.95,.42),(-.62,1.75,.24),(.62,1.75,.24),(0,2.15,.18)]
    for y,z,r in P:
        cyl((X,y,z),r,.2,'steel','x'); torus((X+.1,y,z),r*.93,.03,'chrome','x'); cyl((X+.12,y,z),r*.35,.06,'brass','x'); bolts((X+.12,y,z),r*.6,6,ax='x',h=.04,r=.03)
    tube([(X,-.42,.9),(X,-.86,1.7),(X,-.6,1.99),(X,0,2.34),(X,.6,1.99),(X,.86,1.7),(X,.42,.9),(X,0,.52)],.05,'rubber',cyc=True)
    # turbos
    turbo((2.35,-1.0,.62),.55,(0,0,.5)); turbo((-2.3,-.9,1.0),.72,(0,0,-.3)); turbo((-2.3,.95,1.0),.72,(0,0,pi+.3))
    pipe([(-1.9,-1.03,1.7),(-1.9,-.9,2.95),(-1.9,0,3.1),(-1.3,0,3.1),(-1.3,0,2.9)],.13,'chrome',.3)
    for sy in (-.9,.95): cyl((-2.3,sy,.25),.09,.55,'steel'); cyl((-2.3,sy,.03),.2,.06,'brass')
    # levier boule rouge
    tube([(1.1,0,2.95),(1.15,-.05,3.25),(1.05,-.1,3.62)],.04,'chrome'); cyl((1.1,0,2.97),.14,.12,'rubber',r2=.07); ball((1.05,-.1,3.75),.22,'red')
    gauge((.35,-.2,3.15),.24,(0,0,.25),'OSC/MIN',.86); cyl((.35,-.12,2.98),.04,.2,'brass')
    pcb((-.45,0,2.98),.8,.42,(.2,0,0),seed=8)
    un=Vector((0,-math.sin(ang),math.cos(ang))); 
    def cutter():
        # enleve la moitie exterieure du banc proche et le flanc du carter
        w=Vector((0,-math.cos(ang),-math.sin(ang))); c=Vector((.0,0,zc))+un*1.6+w*2.0
        a=slab(c+Vector((.35,0,0)),(L-.35,4.0,3.0),(ang,0,0)); return a
    return dict(t=(0,0,1.48),d=13,az=-62,el=16,cut=cutter)
def C():  # Le Combi 2002 : appareil translucide
    plinth(5.0,3.0)
    W,D,H=4.1,2.1,2.3; z=.28+H/2
    for sx in (-1.5,1.5):
        for sy in (-.7,.7): cyl((sx,sy,.14),.17,.3,'rubber')
    o=box((0,0,z),(W,D,H),'jelly',.42,cut=True); h=box((0,0,z),(W-.12,D-.12,H-.12),'jelly',.36); h.hide_render=True; h.modifiers['b'].segments=10; o.modifiers['b'].segments=10
    m=o.modifiers.new('h','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; m.solver='EXACT'
    # facade ivoire
    fy=-D/2
    box((-.72,fy-.02,z+.12),(2.0,.1,1.35),'ivory',.09); box((-.72,fy-.075,z+.42),(1.62,.04,.5),'black',.03)
    text('11 400',(-.72,fy-.1,z+.44),.36,'glow',ex=.004); text('OSC / MIN',(-.72,fy-.1,z+.235),.075,'glow',ex=.002)
    for i,m_ in enumerate(('red','enam','ivory','ivory')):
        cyl((-1.45+i*.32,fy-.09,z-.2),.1,.08,'chrome','y'); cyl((-1.45+i*.32,fy-.14,z-.2),.08,.06,m_,'y',.02)
    cyl((-.02,fy-.12,z-.2),.19,.14,'chrome','y'); box((-.02,fy-.2,z-.1),(.03,.02,.14),'red',.005)
    text('TURBO AMBRÉ 3000',(-.85,fy-.072,z-.43),.12,'wine',ex=.004)
    for i in range(6): box((-1.45+.07*i,fy-.072,z-.05),(.03,.01,.012),'black',0)
    # boule rouge encastree dessus
    zt=.28+H; ring((-.95,0,zt+.03),.62,.42,.16,'chrome'); ball((-.95,0,zt+.08),.44,'red')
    # poignee + entonnoir
    tube([(.35,.55,zt-.05),(.4,.55,zt+.5),(.75,.55,zt+.62),(1.5,.55,zt+.62),(1.8,.55,zt+.5),(1.85,.55,zt-.05)],.09,'ivory'); 
    for x in (.35,1.85): cyl((x,.55,zt+.03),.17,.1,'chrome')
    lathe([(.1,0),(.1,.12),(.36,.36),(.4,.36),(.14,.1),(.14,0)],'chrome',(1.1,-.3,zt))
    # antenne + flanc
    tube([(1.95,.75,zt-.2),(2.3,.8,zt+1.0)],.022,'chrome'); ball((2.3,.8,zt+1.0),.05,'chrome')
    cyl((W/2+.02,0,z+.2),.5,.1,'ivory','x'); 
    for k in range(4): torus((W/2+.075,0,z+.2),.1+.1*k,.016,'chrome','x')
    # dedans : etages
    box((0,0,.55),(3.6,1.6,.05),'steel',.01)
    pcb((-.9,.25,.62),1.6,1.0,seed=3); pcb((-.9,-.62,1.35),1.7,1.2,(pi/2,0,0),seed=5)
    pcb((1.05,.72,1.45),1.5,1.4,(pi/2,0,0),seed=11)
    for i,x in enumerate((.62,1.42)):
        lathe([(.27,-.5),(.3,-.5),(.3,.5),(.27,.5)],'glass',(x,-.25,1.35)); cyl((x,-.25,1.35-.1*(1+i)),.265,.98-.2*(1+i),'amber'); coil((x,-.25,1.35),.16,.018,.9,9,'copper')
        for zz in (.82,1.88): cyl((x,-.25,zz),.33,.1,'brass'); bolts((x,-.25,zz+.06),.27,8,r=.02)
    pipe([(1.1,-.3,zt-.02),(1.1,-.3,2.25),(1.42,-.25,2.25),(1.42,-.25,1.93)],.05,'brass',.1); pipe([(.62,-.25,1.93),(.62,-.25,2.2),(.0,-.1,2.2),(-.35,0,2.1)],.045,'copper',.1)
    turbo((1.02,-.62,.92),.3); motor((-.95,.05,1.95),.42,.55); gear((-.95,.05,2.28),.42,.05,26,'brass')
    # transfo, ventilateur, nappes
    box((-1.6,.1,.82),(.4,.55,.42),'dark',.02); coil((-1.6,.1,.82),.25,.03,.3,6,'copper','x')
    for i in range(10): tube([(-.3+.025*i,-.55,1.0),(-.1+.025*i,-.4,.85),(.15+.025*i,.2,.75),(.4+.02*i,.6,1.0)],.011,('red','blue','enam','ivory','black')[i%5])
    for i in range(3): cyl((-.25+.17*i,.55,.86),.075,.4,'blue'); 
    return dict(t=(0,0,1.5),d=11.6,az=-60,el=17,cut=lambda:(lambda a:a)(slab((1.62,-1.6,2.19),(2.7,3.5,3.4),(0,0,0))))
def D_():  # Le Noyau an 3000
    plinth(4.4,3.2)
    C0=(0,0,2.3); R=1.45
    def sph(r,th,m,cut=True,squash=1):
        pr=[(r*math.cos(a),r*math.sin(a)) for a in [-pi/2+pi*i/40 for i in range(41)]]; q=[((r-th)*math.cos(a),(r-th)*math.sin(a)) for a in [pi/2-pi*i/40 for i in range(41)]]
        pr[0]=(.0005,-r);pr[-1]=(.0005,r);q[0]=(.0004,r-th);q[-1]=(.0004,-r+th); return lathe(pr+q,m,C0,cut=cut)
    sph(R,.09,'ivory'); sph(R-.13,.06,'lead'); sph(.94,.05,'copper')
    # bandes et rivets
    ring(C0,R+.05,R-.07,.24,'brass',cut=True)
    for i in range(40):
        a=i*pi/20
        if 243<math.degrees(a)<325: continue
        ball((C0[0]+(R+.05)*math.cos(a),(R+.05)*math.sin(a),C0[2]+.075),.02,'steel',cut=True); ball(((R+.05)*math.cos(a),(R+.05)*math.sin(a),C0[2]-.075),.02,'steel',cut=True)
    for s in (-1,1):
        zz=C0[2]+s*R*.8; ring((0,0,zz),R*.64,R*.5,.07,'brass',cut=True)
    # hublots
    for a in (-168,-146,-6,20):
        for el in (28,-28):
            A_=math.radians(a);E=math.radians(el); n=Vector((math.cos(A_)*math.cos(E),math.sin(A_)*math.cos(E),math.sin(E))); p=Vector(C0)+n*(R+.0); e=tuple(n.to_track_quat('Z','Y').to_euler())
            cyl(p,.17,.1,'brass',e); cyl(p+n*.045,.125,.03,'glow',e); bolts(p+n*.055,.148,8,r=.012,h=.02,ax=e)
    def front():
        for a in (-104,-76,-48):
            for el in (28,-28):
                A_=math.radians(a);E=math.radians(el); n=Vector((math.cos(A_)*math.cos(E),math.sin(A_)*math.cos(E),math.sin(E))); p=Vector(C0)+n*R; e=tuple(n.to_track_quat('Z','Y').to_euler())
                cyl(p,.19,.1,'brass',e); cyl(p+n*.045,.14,.03,'glow',e); bolts(p+n*.055,.165,8,r=.012,h=.02,ax=e)
        for i,c in enumerate('PORKONIA'):
            a=math.radians(-76+(i-3.5)*7.5); text(c,((R+.05)*math.cos(a),(R+.05)*math.sin(a),C0[2]),.2,'black',(pi/2,0,a+pi/2),ex=.014)
    hidden(front)
    for i in range(12):
        a=math.radians(i*30-91); tube([(C0[0]+(R+.004)*math.cos(a)*math.cos(E),(R+.004)*math.sin(a)*math.cos(E),C0[2]+(R+.004)*math.sin(E)) for E in [math.radians(-50+100*j/30) for j in range(31)]],.012,'brass',poly=True)
        if -125<(-91+i*30)<-20: HIDE.append(bpy.context.collection.objects[-1])
    # noyau
    ball(C0,.33,'red'); 
    for i in range(3): torus(C0,.47+.035*i,.016,'gold',(.5+i*.9,.4*i,0))
    M['glow2']=mat('glow2',(1,.4,.05),0,.3,emit=1.6)
    for i in range(26):
        zf=1-2*(i+.5)/26; a=i*2.39996; n=Vector((math.sqrt(1-zf*zf)*math.cos(a),math.sqrt(1-zf*zf)*math.sin(a),zf)); e=tuple(n.to_track_quat('Z','Y').to_euler()); (-125<math.degrees(math.atan2(n.y,n.x))<-30) or cyl(Vector(C0)+n*.62,.05,.16,'glow2',e,n=6); cyl(Vector(C0)+n*.40,.03,.14,'brass',e)
    # entre coques : bobines toriques et bonbonnes
    for i in range(22):
        a=i*2*pi/22
        if -118<(math.degrees(a)+180)%360-180<-34: continue
        torus((.0,0,0),.1,.02,'copper'); o=bpy.context.collection.objects[-1]; o.location=(1.12*math.cos(a),1.12*math.sin(a),C0[2]); o.rotation_euler=(pi/2,0,a); 
    for k,elv in enumerate((-42,-22,22,42)):
        for i in range(16):
            a=i*2*pi/16+k*.2
            if -118<(math.degrees(a)+180)%360-180<-34: continue
            E=math.radians(elv); n=Vector((math.cos(a)*math.cos(E),math.sin(a)*math.cos(E),math.sin(E))); e=tuple(n.to_track_quat('Z','Y').to_euler()); p=Vector(C0)+n*1.11
            if k%2: cyl(p,.09,.2,'amber',e); cyl(p-n*.1,.1,.03,'brass',e); cyl(p+n*.1,.1,.03,'brass',e)
            else: box(p,(.2,.2,.03),'pcb',.004,e); box(p+n*.03,(.1,.1,.04),'black',.005,e); ball(p+n*.03+Vector(e and (0,0,.08)),.014,'green')
    # anneaux gyroscopiques
    for r,t,m in ((1.85,.06,'brass'),(2.05,.05,'steel')):
        e=(math.radians(68),math.radians(22),0) if m=='brass' else (math.radians(80),math.radians(-38),0); torus(C0,r,t,m,e)
        X=Euler(e).to_matrix()
        for i in range(8): a=i*pi/4+.2; v=X@Vector((math.cos(a),math.sin(a),0)); cyl(Vector(C0)+v*r,t*1.9,.16,'enam' if i%2 else 'dark',tuple((X@Vector((-math.sin(a),math.cos(a),0))).to_track_quat('Z','Y').to_euler()))
        for s in (0,): v=X@Vector((math.cos(-1.1),math.sin(-1.1),0)); ball(Vector(C0)+v*r,.15,'red')
    # berceau
    for i in range(3):
        a=math.radians(-90+60+i*120); c,s=math.cos(a),math.sin(a); tube([(1.35*c,1.35*s,.05),(1.2*c,1.2*s,.45),(.75*c,.75*s,.9)],.09,'steel'); cyl((1.35*c,1.35*s,.06),.2,.12,'brass'); bolts((1.35*c,1.35*s,.13),.15,6,r=.02)
    ring((0,0,.72),.95,.7,.1,'brass'); cyl((0,0,.36),.42,.72,'dark'); 
    for i in range(6): torus((0,0,.1+.11*i),.44,.025,'copper')
    turbo((-1.6,-.95,.5),.42,(0,0,-.25)); turbo((1.6,-.95,.5),.42,(0,0,.25))
    for s in (-1,1): pipe([(s*1.35,-.6,.4),(s*.8,-.4,.4),(s*.45,-.2,.4)],.06,'copper')
    # console
    box((0,-1.2,.2),(.95,.35,.4),'ivory',.05,(-.35,0,0)); box((0,-1.37,.27),(.7,.02,.2),'black',.01,(-.35,0,0)); text('11 400',(0,-1.385,.275),.16,'glow',(pi/2-.35,0,0),ex=.003)
    return dict(t=(0,0,1.9),d=13.2,az=-78,el=12,cut=lambda:wedge(C0,-76,half=46,zlo=-.85,zhi=5))
N={'A':A,'B':B,'C':C,'D':D_}
if __name__=='__main__':
    k,mode,w,spp,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    reset(); c=N[k]()
    if mode=='coupe': apply_cut(c['cut']())
    studio(c['t'],c['d'],c['az'],c['el']); render(out,w,w*3//4,spp)
