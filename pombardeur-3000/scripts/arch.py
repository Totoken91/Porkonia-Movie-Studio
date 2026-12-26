"""Mobilier et architecture a l'echelle des gobelins (1 unite = un gobelin debout)."""
from gob import *
from fou import *
import kit
G=.17
def pl(f,p,rz=0,s=G,rot=None):
    a_=len(LISTE); SC[0]*=s; ens(f); SC[0]/=s; T=Matrix.Translation(p)@(Euler(rot) if rot else Euler((0,0,rz))).to_matrix().to_4x4()@Matrix.Scale(s,4)
    for q in LISTE[a_:]:
        q.matrix_basis=T@q.matrix_basis
        if 'a' in q: q['pv']=tuple(T@Vector(q['pv'])); q['ax']=tuple((T.to_3x3()@Vector(q['ax'])).normalized())
def tex(n,c1,c2,kind,sc,rough=.6,mortier=(.25,.22,.18)):
    m=mat(n,c1,0,rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); L=nt.links.new; L(co.outputs['Object'],mp.inputs['Vector'])
    if kind=='brique': mp.inputs['Rotation'].default_value=(pi/2,0,0); t=nt.nodes.new('ShaderNodeTexBrick'); t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Mortar'].default_value=(*mortier,1); t.inputs['Scale'].default_value=sc; t.inputs['Mortar Size'].default_value=.03
    else: t=nt.nodes.new('ShaderNodeTexChecker'); t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Scale'].default_value=sc
    L(mp.outputs['Vector'],t.inputs['Vector']); L(t.outputs['Color'],b.inputs['Base Color'])
def mats_arch():
    mats_gob(); tex('m_brique',(.30,.075,.04),(.20,.045,.028),'brique',14); tex('m_damier',(.62,.55,.42),(.10,.022,.022),'damier',14,.25); tex('m_carreau',(.70,.68,.58),(.62,.62,.54),'brique',16,.18,(.20,.24,.22)); mat('m_tole',(.16,.17,.175),1,.45); mat('m_planche',(.26,.12,.05),0,.55); tex('m_papier',(.18,.30,.22),(.22,.35,.25),'damier',22,.7)
def garde(L,h=.55,n=None,m='enam'):
    n=n or max(2,int(L/.7)+1)
    for i in range(n): x=-L/2+L*i/(n-1); cyl((x,0,h/2),.018,h,m,n=10); ball((x,0,h+.01),.028,'gold'); cyl((x,0,.015),.035,.03,'steel',n=8)
    for z in (h,h*.55): cyl((0,0,z),.014,L,m,'x',n=8)
    box((0,0,.05),(L,.012,.08),m,.004)
def passerelle(L,w,garde_=True,arr=False):
    for s in (-1,1): box((0,s*w/2,-.05),(L,.035,.09),'iron',.006)
    n=int(L/.10)
    for i in range(n): box((-L/2+L*(i+.5)/n,0,-.012),(.055,w,.022),'steel',0)
    for i in range(3): box((0,(i-1)*w*.33,-.03),(L,.015,.02),'iron',0)
    if garde_: a_=len(LISTE); garde(L); [setattr(o,'location',o.location+Vector((0,-w/2,0))) for o in LISTE[a_:]]
    if arr: a_=len(LISTE); garde(L); [setattr(o,'location',o.location+Vector((0,w/2,0))) for o in LISTE[a_:]]
def escalier(h,l,w=.42):
    """monte vers +x"""
    n=max(4,int(h/.17)); a=math.atan2(h,l); c=math.hypot(h,l)
    for s in (-1,1): box((l/2,s*w/2,h/2-.03),(c,.03,.12),'enam',.006,(0,-a,0)); tube([(0,s*w/2,.5),(l,s*w/2,h+.5)],.016,'gold'); [cyl((l*t,s*w/2,h*t+.25),.012,.5,'steel',n=8) for t in (.04,.35,.66,.97)]
    for i in range(n): t=(i+.7)/n; box((l*t,0,h*t),(l/n*1.05,w,.025),'steel',.004); box((l*t-l/n*.45,0,h*t+.013),(.03,w,.006),'gold',0)
def echelon(h,w=.30):
    for s in (-1,1): cyl((s*w/2,0,h/2),.018,h,'enam',n=8)
    for i in range(int(h/.17)): cyl((0,0,.12+.17*i),.014,w,'steel','x',n=8)
def lampe(c=.4,m='enam'):
    """suspendue : crochet en z=0"""
    cyl((0,0,-c/2),.007,c,'black',n=6); lathe([(.03,0),(.05,-.02),(.16,-.13),(.17,-.15),(.155,-.15),(.04,-.03)],m,(0,0,-c),n=28); ball((0,0,-c-.12),.05,'ampoule'); cyl((0,0,-c+.02),.03,.06,'gold',n=12)
def lampadaire():
    lathe([(.001,0),(.13,0),(.13,.04),(.06,.10),(.03,.18),(.025,1.7),(.001,1.7)],'iron',n=16); ring((0,0,.7),.05,.02,.05,'gold'); tube([(0,0,1.68),(0,0,1.95),(.18,0,2.05),(.34,0,1.95)],.022,'iron'); lathe([(.02,.10),(.05,.08),(.13,0),(.12,0),(.02,.07)],'iron',(.34,0,1.83),n=16); ball((.34,0,1.82),.075,'ampoule')
def porte(t='',m='wine',ou=0):
    for s in (-1,1): box((s*.29,0,.62),(.07,.09,1.24),'wood',.01)
    box((0,0,1.27),(.65,.09,.08),'wood',.01); box((0,-.01,.61),(.52,.05,1.20),m,.008)
    for z in (.32,.88): box((0,-.038,z),(.36,.012,.40),m,.02); box((0,-.045,z),(.28,.010,.32),m,.02)
    ball((.20,-.07,.60),.032,'gold'); cyl((.20,-.04,.52),.014,.012,'black','y',n=10); [cyl((-.255,-.04,z),.016,.11,'gold',n=8) for z in (.2,1.0)]; box((0,-.02,-.0),(.62,.16,.03),'pierre',.005)
    if t: box((0,-.06,1.37),(.10+.075*len(t),.02,.13),'ivory',.01); text(t,(0,-.072,1.37),.085,'wine',ex=.001)
def bureau(ordi=True):
    box((0,0,.40),(.80,.42,.035),'wood',.008); [box((s*.32,0,.20),(.16,.38,.38),'wood',.008) for s in (-1,1)]
    for s in (-1,1):
        for i in range(3): box((s*.32,-.192,.08+.115*i),(.13,.012,.095),'wood',.006); ball((s*.32,-.205,.08+.115*i),.012,'gold')
    if ordi: box((-.10,.06,.56),(.25,.22,.21),'ivory',.02); box((-.10,-.055,.57),(.19,.012,.14),'green',.01); box((-.10,-.14,.427),(.26,.10,.02),'ivory',.004); [box((-.21+.022*i,-.17+.022*j,.440),(.016,.016,.010),'grayure',0) for i in range(11) for j in range(3)]; box((-.10,.06,.67),(.12,.14,.012),'black',0)
    box((.16,-.08,.424),(.13,.17,.010),'paper',0,(0,0,.2)); box((.20,-.05,.432),(.13,.17,.006),'white',0,(0,0,-.1)); [box((.20,-.10+.024*i,.436),(.09,.005,.002),'black',0,(0,0,-.1)) for i in range(5)]; tasse((.33,-.12,.418)); 
    cyl((.32,.12,.428),.05,.02,'gold',n=16); tube([(.32,.12,.43),(.36,.12,.62),(.26,.10,.70)],.009,'gold'); lathe([(.02,.05),(.07,-.02),(.062,-.02),(.012,.04)],'vert',(.24,.10,.68),(.3,.4,0),n=18); ball((.235,.095,.665),.028,'ampoule')
def tasse(p): lathe([(.026,0),(.030,0),(.032,.07),(.028,.07),(.024,.01)],'ivory',p,n=14); cyl((p[0],p[1],p[2]+.055),.027,.006,'gcuir',n=12); torus((p[0]+.038,p[1],p[2]+.036),.018,.005,'ivory','y')
def chaise():
    box((0,0,.25),(.26,.26,.03),'wood',.008); [cyl((sx*.11,sy*.11,.12),.013,.25,'wood',n=8) for sx in (-1,1) for sy in (-1,1)]; [cyl((s*.11,.115,.42),.013,.36,'wood',n=8) for s in (-1,1)]; [box((0,.115,z),(.24,.016,.05),'wood',.005) for z in (.42,.53)]
def tabouret(): cyl((0,0,.26),.12,.05,'grouge',n=20); ring((0,0,.235),.122,.09,.02,'gold'); [tube([(.07*math.cos(t),.07*math.sin(t),.24),(.12*math.cos(t),.12*math.sin(t),0)],.012,'steel') for t in (.5,2.07,3.64,5.2)]; torus((0,0,.10),.10,.007,'steel')
def tonneau(d='z',m='wood'):
    pr=[(.001,-.22),(.13,-.22),(.165,-.10),(.175,0),(.165,.10),(.13,.22),(.12,.20),(.001,.20)]; r=rotof(d); lathe(pr,m,(0,0,.22 if d=='z' else .175),r,n=20); E_=Euler(r).to_matrix()
    for z,q in ((-.17,.150),(-.07,.172),(.07,.172),(.17,.150)): ring(Vector((0,0,.22 if d=='z' else .175))+E_@Vector((0,0,z)),q+.008,q-.01,.03,'iron',r,.002)
def caisse(m='wood',t=''):
    box((0,0,.15),(.32,.26,.28),m,.004); [box((0,s*.136,z),(.34,.018,.05),m,.004) for s in (-1,1) for z in (.03,.27)]; [box((sx*.15,-.146,.15),(.04,.012,.28),m,.003) for sx in (-1,1)]; [cyl((sx*.15,-.154,z),.008,.006,'steel','y',0,6) for sx in (-1,1) for z in (.04,.26)]
    if t: text(t,(0,-.134,.15),.075,'black',ex=.001)
def outils():
    box((0,0,.06),(.34,.16,.11),'red',.012); box((0,0,.13),(.35,.17,.03),'red',.008); tube([(-.10,0,.14),(-.10,0,.21),(.10,0,.21),(.10,0,.14)],.010,'steel'); [box((s*.09,-.085,.11),(.03,.012,.04),'chrome',.003) for s in (-1,1)]
    cyl((.27,.02,.015),.012,.22,'chrome','y',.002,8); cyl((.33,.0,.015),.014,.13,'enam','y',.002,8); cyl((.33,.10,.015),.005,.10,'chrome','y',0,6); torus((-.26,.03,.012),.05,.010,'black'); ball((.21,-.12,.014),.014,'steel'); ball((.25,-.13,.012),.012,'gold')
def seau(): lathe([(.001,0),(.07,0),(.10,.16),(.105,.165),(.09,.16),(.062,.012),(.001,.012)],'steel',n=20); torus((0,0,.17),.10,.005,'chrome',(1.2,0,0)); cyl((0,0,.12),.088,.01,'bleute',n=16)
def extincteur(): lathe([(.001,0),(.055,0),(.06,.02),(.06,.22),(.03,.27),(.02,.30),(.001,.30)],'red',n=18); cyl((0,0,.31),.018,.04,'black',n=10); box((.03,0,.335),(.09,.02,.012),'black',.003); tube([(-.02,0,.31),(-.08,0,.27),(-.085,0,.12)],.009,'black'); box((0,-.06,.13),(.06,.006,.08),'white',.001)
def armoire(seed=0):
    R=random.Random(seed); box((0,0,.55),(.52,.18,1.06),'patine',.015); box((0,-.095,.55),(.46,.012,.98),'dark',.01)
    for i in range(3): x=-.14+.14*i; cyl((x,-.105,.92),.052,.02,'brass','y',.003,18); cyl((x,-.117,.92),.043,.006,'white','y',0,18); box((x+.008,-.122,.93),(.006,.004,.05),'red',0,(0,R.uniform(-1,1),0))
    for j in range(3):
        for i in range(6): ball((-.17+.068*i,-.104,.78-.055*j),.014,R.choice(('green','hot','glow','green')))
    for i in range(5): box((-.16+.08*i,-.105,.52),(.045,.012,.13),'black',.004); box((-.16+.08*i,-.125,.52+R.choice((-.03,.03))),(.026,.035,.03),R.choice(('red','ivory','enam')),.004)
    for i in range(4): cyl((-.15+.10*i,-.115,.34),.026,.03,'ivory','y',.004,16)
    box((0,-.105,.20),(.38,.012,.12),'brass',.004); text('NE PAS',(0,-.113,.215),.055,'black',ex=.001); text('toucher là',(0,-.113,.165),.040,'black',ex=.001); [tube([(-.18+.09*i,0,1.07),(-.18+.09*i,.02,1.35)],.014,('red','blue','black','enam','vert')[i]) for i in range(5)]
def etagere(L=1.0,n=3,seed=0,quoi='mix'):
    R=random.Random(seed); [box((s*L/2,0,.18*n+.05),(.03,.24,.36*n+.1),'wood',.004) for s in (-1,1)]
    for j in range(n+1): box((0,0,.03+.36*j),(L,.24,.025),'wood',.003)
    for j in range(n):
        x=-L/2+.08
        while x<L/2-.07:
            z=.043+.36*j; k=R.choice(('bout','boite','bocal','livre','pot')) if quoi=='mix' else quoi
            if k=='bout': c=R.choice(('vert','amber','gcuir','bleute')); lathe([(.001,0),(.032,0),(.032,.13),(.012,.18),(.012,.23),(.001,.23)],c,(x,0,z),n=12); cyl((x,0,z+.235),.014,.02,'gcuir',n=8); box((x,-.033,z+.07),(.04,.004,.05),'paper',0); x+=.085
            elif k=='boite': w=R.uniform(.10,.17); box((x+w/2-.04,0,z+.06),(w,.17,.12),R.choice(('gcuir','grouge','gkaki','gbleu')),.006); box((x+w/2-.04,-.087,z+.06),(w*.5,.004,.05),'paper',0); x+=w+.03
            elif k=='bocal': lathe([(.045,0),(.05,0),(.05,.13),(.045,.13)],'verre',(x,0,z),n=14); cyl((x,0,z+.05),.044,.09,R.choice(('amber','corn','peau')),n=12); cyl((x,0,z+.14),.052,.02,'gold',n=14); x+=.12
            elif k=='livre': 
                for i in range(R.randint(2,5)): h=R.uniform(.15,.22); box((x,0,z+h/2),(.026,.14,h),R.choice(('wine','gbleu','gkaki','vert','grouge')),.003); x+=.029
                x+=.03
            else: lathe([(.001,0),(.03,0),(.045,.09),(.038,.09),(.001,.02)],'enam',(x,0,z),n=12); [tube([(x,0,z+.08),(x+R.uniform(-.05,.05),R.uniform(-.05,.05),z+.20)],.006,'vert') for _ in range(5)]; x+=.11
def lits():
    for s in (-1,1):
        for y in (-.24,.24): cyl((s*.52,y,.60),.020,1.2,'iron',n=8); ball((s*.52,y,1.21),.03,'gold')
    for z,c in ((.24,'grouge'),(.84,'gbleu')):
        box((0,0,z-.05),(1.04,.48,.03),'iron',.004); box((0,0,z),(1.0,.44,.08),'gblanc',.03); box((.10,0,z+.045),(.74,.47,.05),c,.02); box((-.40,0,z+.065),(.17,.34,.07),'white',.03); box((-.24,0,z+.066),(.10,.475,.03),'gblanc',.01)
    echelle_=[cyl((.30,-.26,.28+.17*i),.010,.22,'steel','x',n=6) for i in range(4)]; [cyl((.30+s*.11,-.26,.5),.012,.85,'steel',n=6) for s in (-1,1)]
def bar(L=2.0):
    box((0,0,.25),(L,.24,.50),'wood',.01); box((0,-.03,.52),(L+.08,.34,.04),'wood',.012); [box((-L/2+L*(i+.5)/6,-.126,.26),(L/6-.05,.012,.38),'wine',.012) for i in range(6)]; cyl((0,-.17,.08),.014,L,'gold','x',n=8)
    for i in range(3): x=-.12+.12*i; cyl((x,.02,.62),.02,.17,'gold',n=12); tube([(x,.02,.68),(x,-.05,.69),(x,-.06,.64)],.010,'gold'); box((x,.02,.76),(.03,.02,.10),('red','ivory','vert')[i],.008)
    for i in range(5): chope((-L/2+.2+.13*i if i<3 else L/2-.35+.13*(i-3),-.04,.54),.55)
def table(): cyl((0,0,.36),.27,.035,'wood',n=28); cyl((0,0,.18),.03,.34,'iron',n=10); lathe([(.001,0),(.15,0),(.14,.03),(.03,.06),(.001,.06)],'iron',n=16); chope((-.10,-.06,.378),.55); chope((.12,.05,.378),.55); cyl((.04,-.14,.383),.06,.01,'ivory',n=16); saucisson((.04,-.14,.40),.10,.018)
def wagonnet(ch='ambre'):
    box((0,0,.10),(.38,.24,.03),'iron',.004)
    for sx in (-1,1):
        cyl((sx*.12,0,.055),.012,.28,'steel','y',n=6)
        for sy in (-1,1): cyl((sx*.12,sy*.125,.055),.055,.025,'iron','y',.004,16); cyl((sx*.12,sy*.142,.055),.02,.012,'gold','y',0,8)
    v=[(-.16,-.10,.12),(.16,-.10,.12),(.16,.10,.12),(-.16,.10,.12),(-.22,-.15,.32),(.22,-.15,.32),(.22,.15,.32),(-.22,.15,.32)]
    for a,b,c,d in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        bm=bmesh.new(); A=[Vector(v[i]) for i in (a,b,c,d)]; n=(A[1]-A[0]).cross(A[3]-A[0]).normalized()*.012; q=[bm.verts.new(x) for x in A]+[bm.verts.new(x-n) for x in A]; [bm.faces.new([q[i] for i in f]) for f in ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))]; fin(bm,'cuve','enam',smooth=False)
    R=random.Random(5)
    for i in range(14):
        p=(R.uniform(-.15,.15),R.uniform(-.09,.09),.29+R.uniform(0,.06))
        if ch=='ambre': ball(p,R.uniform(.035,.06),'pepite',s=(1,.8,.75))
        else: o=ball(p,.03,'peau',s=(1,1,2.6)); o.rotation_euler=(R.uniform(1,2),R.uniform(0,3),R.uniform(0,3))
def rails(L,e=.25):
    [box((0,s*e/2,.022),(L,.018,.022),'steel',0) for s in (-1,1)]; [box((-L/2+.09+.18*i,0,.006),(.05,e+.12,.014),'wood',0) for i in range(int(L/.18))]
def panneau(t,m='ivory',c='wine',w=None,h=.16):
    w=w or .12+.082*len(t); box((0,0,0),(w,.018,h),m,.008); text(t,(0,-.011,0),h*.62,c,ex=.001); [cyl((s*(w/2-.03),-.011,0),.010,.006,'steel','y',0,6) for s in (-1,1)]
def affiche(l,m='paper',c='wine'):
    box((0,0,0),(.36,.006,.50),m,0); [text(t,(0,-.0045,.17-.11*i),min(.10,.52/len(t)),c,ex=.0006) for i,t in enumerate(l)]; [cyl((sx*.16,-.005,sz*.23),.010,.006,'red','y',0,8) for sx in (-1,1) for sz in (-1,1)]
def tableau():
    box((0,0,0),(1.0,.03,.62),'wood',.008); box((0,-.012,0),(.92,.02,.54),'black',.002); text('PARIS',(0,-.024,.19),.11,'white',ex=.0006); [text(t,(0,-.024,.06-.10*i),.075,'white',ex=.0006) for i,t in enumerate(('GRINCHU 3 / 1','MOLLET 12 / 1','LE SAUCISSON 1 / 1'))]; box((0,-.04,-.29),(.5,.05,.02),'wood',.003); cyl((.1,-.04,-.272),.009,.06,'white','x',n=6)
def horloge(): cyl((0,0,0),.15,.05,'wood','y',.006,28); cyl((0,-.027,0),.13,.006,'white','y',0,28); [box((.108*math.sin(t),-.032,.108*math.cos(t)),(.008,.004,.026),'black',0,(0,t,0)) for t in np.arange(12)*pi/6]; tg('rot',(0,-.036,0),(0,1,0),.03); box((0,-.036,.04),(.010,.004,.085),'black',0); tg('rot',(0,-.04,0),(0,1,0),.4); box((0,-.040,.05),(.005,.004,.105),'red',0); tg()
def ventilo():
    tg(); cyl((0,.05,0),.03,.10,'iron','y',n=10); ring((0,0,0),.24,.225,.05,'gold','y'); [torus((0,-.028,0),r,.004,'gold','y') for r in (.08,.15,.21)]; tg('rot',(0,0,0),(0,1,0),2.2)
    for i in range(4): t=i*pi/2; o=box((.10*math.cos(t),0,.10*math.sin(t)),(.17,.012,.10),'brass',.01); o.rotation_euler=(Matrix.Rotation(-t,3,'Y')@Matrix.Rotation(.45,3,'X')).to_euler()
    ball((0,-.01,0),.035,'red'); tg()
def linge(L=1.2):
    tube([(-L/2,0,0),(0,0,-.05),(L/2,0,0)],.005,'string')
    for i,c in enumerate(('grouge','gblanc','gkaki','gbleu','gorange')): x=-L/2+L*(i+.6)/5.2; box((x,0,-.13),(.07,.02,.16),c,.012); box((x-.03,0,-.21),(.12,.022,.05),c,.015); box((x,0,-.045),(.015,.03,.05),'wood',.002)
def tuyaux(L,seed=0,n=4):
    R=random.Random(seed)
    for i in range(n): z=-.09*i; r=R.uniform(.018,.034); m=('copper','brass','red','steel','enam')[(i+seed)%5]; cyl((0,0,z),r,L,m,'x',n=12); [ring((x,0,z),r*1.7,r*.9,.03,'brass','x',.002) for x in np.linspace(-L/2+.05,L/2-.05,max(2,int(L/.6)))]
    x=R.uniform(-L*.3,L*.3); cyl((x,-.05,0),.010,.09,'steel','y',n=6); torus((x,-.10,0),.055,.011,'red','y'); [cyl((x+.05*math.cos(t)/2,-.10,.05*math.sin(t)/2),.006,.05,'red',(0,pi/2-t,0),0,6) for t in (0,2.1,4.2)]
def treuil(c=.7):
    box((0,0,0),(.22,.12,.12),'enam',.012); cyl((0,-.0,-.05),.05,.15,'steel','y',n=14); n=int(c/.055)
    for i in range(n): torus((0,0,-.10-.055*i),.020,.007,'chrome','y' if i%2 else 'x')
    tube([(0,0,-.10-c),(0,0,-.17-c),(.045,0,-.21-c),(.02,0,-.26-c),(-.03,0,-.23-c)],.014,'gold')
def chaise_haute():
    [tube([(sx*.20,sy*.18,0),(sx*.12,sy*.11,1.0)],.022,'wood') for sx in (-1,1) for sy in (-1,1)]; [cyl((0,-.18+.02*i,.14+.17*i),.013,.36-.03*i,'wood','x',n=8) for i in range(5)]; box((0,0,1.01),(.32,.30,.03),'red',.008); box((0,.14,1.20),(.30,.025,.30),'red',.01); lathe([(.001,.10),(.30,.0),(.30,-.012),(.001,.085)],'grouge',(0,.10,1.95),n=12); cyl((0,.14,1.5),.012,1.0,'white',n=8)
def cordon(n,e=.45):
    for i in range(n): x=(i-(n-1)/2)*e; cyl((x,0,.02),.07,.03,'gold',n=16); cyl((x,0,.22),.014,.42,'gold',n=8); ball((x,0,.44),.028,'gold')
    for i in range(n-1): x=(i-(n-1)/2)*e; tube([(x,0,.40),(x+e/2,0,.29),(x+e,0,.40)],.014,'grouge')
def kiosque():
    box((0,0,.40),(.85,.55,.80),'wine',.012); box((0,-.02,.83),(.95,.68,.04),'wood',.01); [box((sx*.40,sy*.25,1.12),(.05,.05,.60),'wood',.005) for sx in (-1,1) for sy in (-1,1)]; box((0,.25,1.12),(.78,.02,.58),'m_planche',0)
    for i in range(8): box((-.42+.12*i,-.04,1.50),(.12,.86,.03),('ivory','red')[i%2],.004,(.12,0,0))
    a_=len(LISTE); panneau('GUICHET','gold','black'); [setattr(o,'location',o.location+Vector((0,-.44,1.40))) for o in LISTE[a_:]]; box((.22,-.22,.90),(.14,.10,.10),'steel',.01); ball((-.2,-.25,.87),.035,'gold'); [box((-.05+.02*i,-.2,.856+.004*i),(.10,.06,.003),'paper',0) for i in range(4)]
def tas(n,m,r,R0,seed=1):
    R=random.Random(seed)
    for i in range(n): t=R.uniform(0,6.28); q=R0*math.sqrt(R.random()); o=ball((q*math.cos(t),q*math.sin(t),r*.7+(1-q/R0)*R0*.7*R.random()),r*R.uniform(.6,1.1),m,s=(1,.85,.8)); o.rotation_euler=(R.random()*3,R.random()*3,0)
def loco():
    box((0,0,.12),(.52,.22,.05),'iron',.006); cyl((-.08,0,.24),.10,.34,'vert','x',.008,24); [ring((x,0,.24),.107,.09,.02,'gold','x',.002) for x in (-.22,-.08,.06)]; box((.17,0,.29),(.18,.24,.30),'red',.012); box((.17,0,.455),(.24,.29,.025),'black',.008); [box((.17,s*.121,.34),(.10,.006,.10),'glow',.002) for s in (-1,1)]; lathe([(.02,0),(.03,0),(.028,.10),(.05,.15),(.04,.15),(.018,.10)],'gold',(-.18,0,.33),n=16); ball((-.04,0,.35),.032,'gold'); cyl((-.262,0,.24),.045,.02,'gold','x',n=16); cyl((-.275,0,.24),.036,.01,'ampoule','x',0,14); box((-.29,0,.09),(.04,.22,.06),'gold',.008)
    for x in (-.17,-.03,.13):
        for s in (-1,1): cyl((x,s*.125,.07),.068,.025,'red','y',.004,20); cyl((x,s*.140,.07),.02,.012,'gold','y',0,8)
    [box((-.02,s*.150,.07),(.34,.012,.018),'chrome',.003) for s in (-1,1)]
TX,TY,TR=2.215,.90,.14
def voie(s):
    """circuit du petit train : position et cap a l'abscisse s (0 a 1), sens antihoraire depuis l'avant gauche"""
    a,b=2*(TX-TR),2*(TY-TR); q=pi/2*TR; L=2*a+2*b+4*q; d=(s%1)*L
    for (x,y,c,l,arc) in ((-TX+TR,-TY,0,a,0),(TX-TR,-TY+TR,0,q,1),(TX,-TY+TR,pi/2,b,0),(TX-TR,TY-TR,pi/2,q,1),(TX-TR,TY,pi,a,0),(-TX+TR,TY-TR,pi,q,1),(-TX,TY-TR,3*pi/2,b,0),(-TX+TR,-TY+TR,3*pi/2,q,1)):
        if d<=l: 
            if arc: t=c-pi/2+d/TR; return x+TR*math.cos(t),y+TR*math.sin(t),t+pi/2
            return x+d*math.cos(c),y+d*math.sin(c),c
        d-=l
    return -TX+TR,-TY,0
