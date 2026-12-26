"""Quatre variations de l'Officiel, assemblees par modules le long de l'axe x."""
import sys; sys.path.insert(0,'/home/user/work/axes')
from off2 import *
U=1.92  # longueur d'un etage viande + chambre
def tete():
    knurl(-1.52,.54,.15); torus((-1.62,0,ZC),.47,.04,'gold','x'); flange(-1.42,.56,.05,14); ball((-1.86,0,ZC),.43,'red')
    for i in range(5):
        a=i*2*pi/5+.3; c,s=math.cos(a),math.sin(a); tube([(-1.58,.50*c,ZC+.50*s),(-1.78,.50*c,ZC+.50*s),(-2.0,.45*c,ZC+.45*s),(-2.13,.34*c,ZC+.34*s)],.026,'brass'); ball((-2.13,.34*c,ZC+.34*s),.04,'gold'); cyl((-1.60,.51*c,ZC+.51*s),.045,.08,'patine','x')
def viande():
    iso(flesh1,(-1.5,-.62,.7),(-.42,.62,1.95),.012)
    for s in (-1,1):
        for i in range(N1):
            tube([tuple(surf(R1,x,2*pi*i/N1+s*CX*x,.0)) for x in np.linspace(-1.4,-.52,34)],.0125,'string',poly=True)
    for x,R in ((-1.15,R1),(-.75,R1)): 
        p=surf(R,x,pi/2+.55,0); cyl(p,.04,.07,'brass',(-.0,0,0)); ball(p+Vector((0,0,.05)),.028,'steel')
    turbo((-.93,.62,ZC-.05),.3,(0,0,pi))
def chambre():
    flange(-.47,.60,.08); flange(.47,.60,.08); knurl(-.40,.53,.05,60); knurl(.40,.53,.05,60)
    lathe([(.44,-.39),(.47,-.39),(.47,.39),(.44,.39)],'glass',(0,0,ZC),(0,pi/2,0)); cyl((0,0,ZC),.435,.76,'amber','x',0)
    coil((0,0,ZC),.33,.026,.66,6,'copper','x'); cyl((0,0,ZC),.05,.8,'chrome','x'); mat('coeur',(1,.30,.02),0,.4,emit=5); [cyl((x,0,ZC),.13,.05,'coeur','x') for x in (-.3,-.1,.1,.3)]
    for x in (-.2,0,.2):
        cyl((x,0,ZC),.09,.06,'gold','x')
        for i in range(9): a=2*pi*i/9+x*3; box((x,.17*math.cos(a),ZC+.17*math.sin(a)),(.06,.2,.012),'chrome',.002,(a,.0,.5))
    for i in range(8):
        a=2*pi*i/8+.39; cyl((0,.535*math.cos(a),ZC+.535*math.sin(a)),.02,.96,'steel','x'); 
        for s in (-1,1): cyl((s*.5,.535*math.cos(a),ZC+.535*math.sin(a)),.04,.05,'gold','x',n=6,bev=.005)
    gauge((-.02,-.62,ZC-.0),.15,(0,0,0),'OSC/MIN',.93); cyl((-.02,-.54,ZC),.05,.1,'brass','y')
    box((0,0,ZC+.62),(1.06,.26,.05),'patine',.015); [cyl((sx*.47,sy*.09,ZC+.65),.025,.03,'steel',n=6,bev=.004) for sx in (-1,1) for sy in (-1,1)]; 
    for x,h in ((-.2,.26),(0,.34),(.2,.26)):
        cyl((x,0,ZC+.67),.082,.06,'black'); cyl((x,0,ZC+.71),.075,.03,'brass'); 
        prof=[(.066,0),(.07,h*.6),(.045,h*.85),(.012,h)]; lathe(prof+[(.008,h-.01),(.040,h*.84),(.064,h*.6),(.060,0)],'glass',(x,0,ZC+.72)); cyl((x,0,ZC+.72+h*.35),.03,h*.5,'dark'); coil((x,0,ZC+.72+h*.35),.042,.006,h*.45,6,'glow')
    pipe([(-.47,-.3,ZC-.5),(-.47,-.3,ZC-.72),(.47,-.3,ZC-.72),(.47,-.3,ZC-.5)],.035,'copper',.1); cyl((0,-.3,ZC-.72),.075,.2,'brass','x'); cyl((0,-.42,ZC-.72),.02,.16,'steel','y'); torus((0,-.5,ZC-.72),.08,.018,'red','y')
def tuyau_g():
    pipe([(-.95,-.12,ZC+.5),(-.95,-.12,ZC+.72),(-.95,.16,ZC+.86),(-.36,.16,ZC+.86),(-.36,.10,ZC+.62)],.03,'copper',.09)
def tuyau_d():
    pipe([(.47,.2,ZC+.52),(.47,.2,ZC+.98),(1.25,.2,ZC+.98),(1.25,.1,ZC+.5)],.03,'copper',.12)
def arriere():
    iso(flesh3,(.42,-.62,.7),(2.32,.62,2.35),.012)
    th=-2.35
    for i in range(13):
        x=.66+i*.075; tube([surf(R3,x-.02,th-.11,.004),surf(R3,x,th,.022),surf(R3,x+.02,th+.11,.004)],.0085,'string')
    def plate():
        box((0,0,0),(.52,.02,.2),'brass',.03); text('N° 3000',(0,-.014,.022),.095,'black',ex=.002); text('ne pas secouer',(0,-.014,-.055),.045,'black',ex=.001)
        for s in (-1,1):
            for t in (-1,1): ball((s*.225,-.012,t*.068),.013,'steel')
    group(plate,(1.05,-.545,ZC+.02),(0,0,0))
    crank((1.42,-.42,ZC-.02),(.12,-1,0))
    for i in range(6): torus((1.94+i*.019,0,ZC),.133,.0125,'string','x')
    tube([(1.99,-.13,ZC),(2.05,-.28,ZC-.16),(2.0,-.34,ZC-.42)],.011,'string'); tag((1.98,-.36,ZC-.58),('HOMOLOGUÉ',))
    n=110; tube([(2.1+.62*i/n,.12*math.sin(i/n*19)*(1-.45*i/n),ZC+.12*math.cos(i/n*19)*(1-.45*i/n)+.16*i/n) for i in range(n+1)],.026,'copper',poly=True); ball((2.72,.12*math.sin(19)*.55,ZC+.16+.066*math.cos(19)),.045,'enam')
    torus((.74,-.47,ZC+.80),.055,.011,'gold','y')
    [tube([surf(R3,1.5+.022*i,1.35+.05*((i*5)%7),-.01),surf(R3,1.51+.022*i,1.35+.05*((i*5)%7),.06),surf(R3,1.54+.024*i,1.33+.055*((i*5)%7),.13+.01*(i%3))],.004,'croute') for i in range(11)]; 
def pupitre():
    box((.1,-.62,.06),(.85,.3,.12),'iron',.03)
    for i,m in enumerate(('hot','glow','green')): cyl((-.18+i*.13,-.62,.13),.036,.03,'chrome'); ball((-.18+i*.13,-.62,.145),.028,m)
    for i in range(2): cyl((.26+i*.14,-.62,.13),.03,.03,'steel',n=6); tube([(.26+i*.14,-.62,.14),(.26+i*.14+(.03 if i else -.03),-.64,.24)],.013,'chrome')
    tube([(.1,-.47,.06),(.3,-.2,.03),(.0,.1,.03),(-.3,.0,.3),(-.42,-.1,ZC-.58)],.022,'rubber')
def a(f,dx): group(f,(dx,0,0),(0,0,0))
def berceau(xs):
    for x in xs:
        yoke(x,0,ZC,.51); cyl((x,0,.12),.24,.05,'patine'); bolts((x,0,.15),.2,8,r=.018,h=.03)
        for s in (-1,1): cyl((x,s*.62,ZC-.18),.03,.14,'steel','y'); cyl((x,s*.70,ZC-.18),.06,.04,'gold','y',n=8)
def court():
    pork2(); a(lambda:plinth(3.7,1.8),.35)
    a(tete,.92); a(chambre,0); a(tuyau_d,0); a(arriere,0); a(pupitre,0); berceau((1.12,)); 
    # l'avant repose sur une bequille a roulette
    cyl((-.47,0,.42),.05,.66,'brass'); ring((-.47,0,.74),.13,.04,.08,'gold'); cyl((-.47,0,.13),.13,.09,'rubber','y'); cyl((-.47,0,.13),.06,.13,'brass','y')
    return dict(t=(.45,0,1.12),d=9.4,az=-80,el=13)
def long():
    pork2(); a(lambda:plinth(6.2,1.8),-.8)
    a(tete,-U)
    for d in (-U,0): a(viande,d); a(chambre,d); a(tuyau_g,d); a(tuyau_d,d)
    a(arriere,0); a(pupitre,-.9); berceau((-U-.95,-.95,1.12))
    return dict(t=(-.75,0,.95),d=14.6,az=-76,el=13)
def affine():
    pork2(); nt=M['pork'].node_tree; b=nt.nodes['Principled BSDF']
    for n in nt.nodes:
        if n.type=='VALTORGB' and n.color_ramp.elements[0].color[2]<.5: n.color_ramp.elements[0].color=(.055,.010,.008,1); n.color_ramp.elements[1].color=(.27,.045,.022,1)
        if n.type=='BUMP': n.inputs['Strength'].default_value=.9
    # fleur blanche du sechage
    co=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.7
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.50; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(.05,.05,.05,1); r.color_ramp.elements[1].color=(.75,.75,.75,1)
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L=nt.links.new; old=b.inputs['Base Color'].links[0].from_socket
    L(co.outputs['Object'],nz.inputs['Vector']); L(nz.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],mx.inputs[0]); L(old,mx.inputs[6]); mx.inputs[7].default_value=(.72,.66,.56,1); L(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Coat Weight'].default_value=0; b.inputs['Roughness'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.08
    M['brass']=mat('canon',(.13,.12,.115),1,.36); M['gold']=mat('vieuxlaiton',(.52,.33,.12),1,.36); M['copper']=mat('cuivrebrun',(.36,.15,.08),1,.36); M['red']=mat('sang',(.23,.004,.008),0,.12,coat=1)
    M['string']=mat('chanvre',(.42,.27,.13),0,.9); M['wood'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55
    plinth(4.4,1.8); 
    for f in (tete,viande,chambre,tuyau_g,tuyau_d,arriere,pupitre): a(f,0)
    for o in bpy.data.objects:
        if o.type=='FONT' and o.data.body in ('POMBARDEUR TURBO AMBRÉ 3000','N° 3000','ne pas secouer'): o.data.materials[0]=M['gold']
    berceau((-.95,1.12)); return dict(t=(.3,0,1.1),d=10.4,az=-80,el=13)
def coque():
    """remplace la viande avant par une coque de plastique ivoire a ecran"""
    lathe([(.40,-1.42),(.50,-1.42),(.535,-1.36),(.535,-.56),(.50,-.5),(.40,-.5)],'ivory',(0,0,ZC),(0,pi/2,0),bev=.01)
    for x,m in ((-1.30,'red'),(-1.25,'enam'),(-1.20,'jaune')): ring((x,0,ZC),.541,.5,.035,m,'x',.003)
    box((-.86,-.50,ZC+.05),(.52,.12,.27),'black',.03); text('11 400',(-.86,-.566,ZC+.075),.15,'glow',ex=.002); text('OSC / MIN',(-.86,-.566,ZC-.035),.045,'glow',ex=.001)
    for i,m in enumerate(('red','enam','ivory','ivory')): cyl((-1.04+i*.12,-.50,ZC-.19),.04,.08,'chrome','y'); cyl((-1.04+i*.12,-.545,ZC-.19),.032,.03,m,'y',.008)
    for i in range(9): box((-1.1+i*.065,0,ZC+.535),(.025,.34,.02),'black',.004)
def teleachat():
    pork2(); mat('jaune',(.95,.55,.03),0,.25,coat=.6)
    M['brass']=M['chrome']; M['gold']=mat('satin',(.72,.73,.76),1,.22); M['copper']=mat('tuyau',(.80,.17,.0),0,.2,coat=1); M['wood']=M['ivory']; M['patine']=M['ivory']; M['string']=M['white']
    plinth(4.4,1.8); 
    for f in (tete,coque,chambre,tuyau_d,arriere,pupitre): a(f,0)
    berceau((-1.24,1.12)); return dict(t=(.3,0,1.1),d=10.4,az=-80,el=13)
V=dict(court=court,long=long,affine=affine,teleachat=teleachat)
if __name__=='__main__':
    v,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    reset(); c=V[v](); studio(c['t'],c['d'],c['az'],c['el'])
    if len(sys.argv)>5: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[5],compress=True)
    render(out,w,w*3//4,spp)
