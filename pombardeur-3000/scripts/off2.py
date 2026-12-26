import sys; sys.path.insert(0,'/home/user/work/axes')
from org import *
from scipy.interpolate import PchipInterpolator as Pi
ZC=1.32
def pork2():
    pork(); nt=M['pork'].node_tree
    for n in nt.nodes:
        if n.type=='TEX_VORONOI': n.inputs['Scale'].default_value=9
        if n.type=='VALTORGB' and n.color_ramp.elements[0].color[2]>.9: n.color_ramp.elements[0].position=.10; n.color_ramp.elements[1].position=.20
        if n.type=='MIX' and n.data_type=='VECTOR': n.inputs[0].default_value=.35
        if n.type=='BUMP': n.inputs['Strength'].default_value=.4
        if n.type=='MIX' and n.data_type=='RGBA': n.inputs[7].default_value=(.84,.50,.37,1)
    mat('ink',(.12,.02,.20),0,.6); mat('patine',(.30,.17,.05),1,.42)
def flange(x,R,w,n=12):
    ring((x,0,ZC),R,.30,w,'brass','x',.012); torus((x-w/2,0,ZC),R-.03,.014,'gold','x'); torus((x+w/2,0,ZC),R-.03,.014,'gold','x')
    for i in range(n):
        a=2*pi*(i+.5)/n
        for s in (-1,1): cyl((x+s*(w/2+.01),(R-.075)*math.cos(a),ZC+(R-.075)*math.sin(a)),.024,.03,'steel','x',n=6,bev=.004)
def knurl(x,R,w,n=72):
    ring((x,0,ZC),R,.3,w,'brass','x',.01)
    for i in range(n): a=2*pi*i/n; box((x,R*math.cos(a),ZC+R*math.sin(a)),(w*.8,.022,.018),'gold',.004,(a-pi/2,0,0))
N1,CX=7,2.6
R1=Pi([-1.42,-1.3,-.95,-.6,-.5],[.45,.49,.525,.50,.46]); R3=Pi([.5,.62,1.0,1.4,1.68,1.86,1.94,2.02,2.14,2.24],[.46,.50,.525,.47,.34,.17,.125,.125,.25,.34])
def flesh1(P):
    x,y,z=P; q=z-ZC; rho=np.sqrt(y*y+q*q); th=np.arctan2(q,y); X=np.clip(x,-1.42,-.5)
    g=sum(np.exp(-(np.sin(N1/2*(th-s*CX*X))/.2)**2) for s in (-1,1))
    d=(rho-R1(X)+.03*np.clip(g,0,1.2))*.75; return smax(smax(d,x+.5,.03),-1.42-x,.03)
def ear(P,s):
    q=ell(P,(.78,s*.40,ZC+.62),(.17,.075,.27)); q=smax(q,-ell(P,(.70,s*.43,ZC+.67),(.13,.065,.22)),.02); return q
def flesh3(P):
    x,y,z=P; q=z-ZC; rho=np.sqrt(y*y+q*q); th=np.arctan2(q,y); X=np.clip(x,.5,2.24); R=R3(X)
    w=np.clip((x-1.25)/.6,0,1); r=R*(1-.16*w*np.abs(np.cos(th*8)))
    # couenne quadrillee sur le dessus
    k=np.clip((q-.12)/.15,0,1)*np.clip((1.45-x)/.15,0,1)*np.clip((x-.95)/.08,0,1); u=np.abs(((x+th*.42)*7)%1-.5); v=np.abs(((x-th*.42)*7)%1-.5)
    r=r-.030*k*(np.exp(-(u/.09)**2)+np.exp(-(v/.09)**2))
    r=r-.028*np.exp(-((th+2.35)/.045)**2)*np.clip((1.7-x)/.2,0,1)
    d=(rho-r)*.75; d=smax(d,x-2.22+.04*np.cos(th*8),.03); d=smax(d,.5-x,.03)
    d=np.where(x>2.03,smax(d,-(rho-r+.045),.02),d)
    for s in (-1,1): d=smin(d,ear(P,s),.05)
    return d
def surf(R,x,th,o=0): r=float(R(x))+o; return Vector((x,r*math.cos(th),ZC+r*math.sin(th)))
def P4():
    plinth(4.4,1.8)
    iso(flesh1,(-1.5,-.62,.7),(-.42,.62,1.95),.012); iso(flesh3,(.42,-.62,.7),(2.32,.62,2.35),.012)
    # filet a roti
    for s in (-1,1):
        for i in range(N1):
            tube([tuple(surf(R1,x,2*pi*i/N1+s*CX*x,.0)) for x in np.linspace(-1.4,-.52,34)],.0125,'string',poly=True)
    # boule rouge + griffes
    knurl(-1.52,.54,.15); torus((-1.62,0,ZC),.47,.04,'gold','x'); flange(-1.42,.56,.05,14); tg('bou',(-1.86,0,ZC)); ball((-1.86,0,ZC),.43,'red'); tg()
    for i in range(5):
        a=i*2*pi/5+.3; c,s=math.cos(a),math.sin(a); tube([(-1.58,.50*c,ZC+.50*s),(-1.78,.50*c,ZC+.50*s),(-2.0,.45*c,ZC+.45*s),(-2.13,.34*c,ZC+.34*s)],.026,'brass'); ball((-2.13,.34*c,ZC+.34*s),.04,'gold'); cyl((-1.60,.51*c,ZC+.51*s),.045,.08,'patine','x')
    # chambre d'ambre
    flange(-.47,.60,.08); flange(.47,.60,.08); knurl(-.40,.53,.05,60); knurl(.40,.53,.05,60)
    lathe([(.44,-.39),(.47,-.39),(.47,.39),(.44,.39)],'glass',(0,0,ZC),(0,pi/2,0)); cyl((0,0,ZC),.435,.76,'amber','x',0)
    coil((0,0,ZC),.33,.026,.66,6,'copper','x'); cyl((0,0,ZC),.05,.8,'chrome','x'); mat('coeur',(1,.30,.02),0,.4,emit=5); [cyl((x,0,ZC),.13,.05,'coeur','x') for x in (-.3,-.1,.1,.3)]
    tg('rot',(0,0,ZC),(1,0,0),1)
    for x in (-.2,0,.2):
        cyl((x,0,ZC),.09,.06,'gold','x')
        for i in range(9): a=2*pi*i/9+x*3; box((x,.17*math.cos(a),ZC+.17*math.sin(a)),(.06,.2,.012),'chrome',.002,(a,.0,.5))
    tg()
    for i in range(8):
        a=2*pi*i/8+.39; cyl((0,.535*math.cos(a),ZC+.535*math.sin(a)),.02,.96,'steel','x'); 
        for s in (-1,1): cyl((s*.5,.535*math.cos(a),ZC+.535*math.sin(a)),.04,.05,'gold','x',n=6,bev=.005)
    # couture de l'etage arriere
    th=-2.35
    for i in range(13):
        x=.66+i*.075; tube([surf(R3,x-.02,th-.11,.004),surf(R3,x,th,.022),surf(R3,x+.02,th+.11,.004)],.0085,'string')
    # plaque rivetee, cadran, manivelle, graisseurs
    a=-pi/2-.02
    def plate():
        box((0,0,0),(.52,.02,.2),'brass',.03); text('N° 3000',(0,-.014,.022),.095,'black',ex=.002); text('ne pas secouer',(0,-.014,-.055),.045,'black',ex=.001)
        for s in (-1,1):
            for t in (-1,1): ball((s*.225,-.012,t*.068),.013,'steel')
    group(plate,(1.05,-.545,ZC+.02),(0,0,0))
    gauge((-.02,-.62,ZC-.0),.15,(0,0,0),'OSC/MIN',.93); cyl((-.02,-.54,ZC),.05,.1,'brass','y')
    crank((1.42,-.42,ZC-.02),(.12,-1,0))
    for x,R in ((-1.15,R1),(-.75,R1)): 
        p=surf(R,x,pi/2+.55,0); cyl(p,.04,.07,'brass',(-.0,0,0)); ball(p+Vector((0,0,.05)),.028,'steel')
    # tubes electroniques sur le dessus + tuyauterie
    box((0,0,ZC+.62),(1.06,.26,.05),'patine',.015); [cyl((sx*.47,sy*.09,ZC+.65),.025,.03,'steel',n=6,bev=.004) for sx in (-1,1) for sy in (-1,1)]; 
    for x,h in ((-.2,.26),(0,.34),(.2,.26)):
        cyl((x,0,ZC+.67),.082,.06,'black'); cyl((x,0,ZC+.71),.075,.03,'brass'); 
        prof=[(.066,0),(.07,h*.6),(.045,h*.85),(.012,h)]; lathe(prof+[(.008,h-.01),(.040,h*.84),(.064,h*.6),(.060,0)],'glass',(x,0,ZC+.72)); cyl((x,0,ZC+.72+h*.35),.03,h*.5,'dark'); coil((x,0,ZC+.72+h*.35),.042,.006,h*.45,6,'glow')
    pipe([(-.95,-.12,ZC+.5),(-.95,-.12,ZC+.72),(-.95,.16,ZC+.86),(-.36,.16,ZC+.86),(-.36,.10,ZC+.62)],.03,'copper',.09)
    pipe([(.47,.2,ZC+.52),(.47,.2,ZC+.98),(1.25,.2,ZC+.98),(1.25,.1,ZC+.5)],.03,'copper',.12)
    pipe([(-.47,-.3,ZC-.5),(-.47,-.3,ZC-.72),(.47,-.3,ZC-.72),(.47,-.3,ZC-.5)],.035,'copper',.1); cyl((0,-.3,ZC-.72),.075,.2,'brass','x'); cyl((0,-.42,ZC-.72),.02,.16,'steel','y'); torus((0,-.5,ZC-.72),.08,.018,'red','y')
    turbo((-.93,.62,ZC-.05),.3,(0,0,pi))
    # attache, ruche, queue
    for i in range(6): torus((1.94+i*.019,0,ZC),.133,.0125,'string','x')
    tube([(1.99,-.13,ZC),(2.05,-.28,ZC-.16),(2.0,-.34,ZC-.42)],.011,'string'); tag((1.98,-.36,ZC-.58),('HOMOLOGUÉ',))
    tg('rot',(2.1,0,ZC),(.968,0,.25),.8); n=110; tube([(2.1+.62*i/n,.12*math.sin(i/n*19)*(1-.45*i/n),ZC+.12*math.cos(i/n*19)*(1-.45*i/n)+.16*i/n) for i in range(n+1)],.026,'copper',poly=True); ball((2.72,.12*math.sin(19)*.55,ZC+.16+.066*math.cos(19)),.045,'enam'); tg()
    # boucle d'oreille et entaille
    torus((.74,-.47,ZC+.80),.055,.011,'gold','y')
    [tube([surf(R3,1.5+.022*i,1.35+.05*((i*5)%7),-.01),surf(R3,1.51+.022*i,1.35+.05*((i*5)%7),.06),surf(R3,1.54+.024*i,1.33+.055*((i*5)%7),.13+.01*(i%3))],.004,'croute') for i in range(11)]; 
    # berceau
    for x in (-.95,1.12):
        yoke(x,0,ZC,.51); cyl((x,0,.12),.24,.05,'patine'); bolts((x,0,.15),.2,8,r=.018,h=.03)
        for s in (-1,1): cyl((x,s*.62,ZC-.18),.03,.14,'steel','y'); cyl((x,s*.70,ZC-.18),.06,.04,'gold','y',n=8)
    # pupitre sur le socle
    box((.1,-.62,.06),(.85,.3,.12),'iron',.03)
    for i,m in enumerate(('hot','glow','green')): cyl((-.18+i*.13,-.62,.13),.036,.03,'chrome'); ball((-.18+i*.13,-.62,.145),.028,m)
    for i in range(2): cyl((.26+i*.14,-.62,.13),.03,.03,'steel',n=6); tube([(.26+i*.14,-.62,.14),(.26+i*.14+(.03 if i else -.03),-.64,.24)],.013,'chrome')
    tube([(.1,-.47,.06),(.3,-.2,.03),(.0,.1,.03),(-.3,.0,.3),(-.42,-.1,ZC-.58)],.022,'rubber')
VUES=dict(face=((.3,0,1.1),10.4,-80,13,60),dos=((.28,0,1.02),10.8,62,18,60),boule=((-1.25,-.1,1.35),5.2,-118,12,75),ambre=((.05,-.2,1.45),4.6,-84,17,75),queue=((1.45,-.1,1.38),5.0,-62,17,75))
if __name__=='__main__':
    v,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    reset(); pork2(); P4(); studio(*VUES[v]); 
    if len(sys.argv)>5: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[5],compress=True)
    render(out,w,w*3//4,spp)
