"""Pombardeur Turbo Ambre 3000, version finale. etat : ferme | coupe"""
import sys; sys.path.insert(0,'/home/user/work/axes')
from coupe import *
from div import cornet,clair
import off2
B0,B1=-.92,0   # bas et haut du meuble
def pose(f,x,th,R,o=0): group(f,tuple(surf(R,x,th,o)),(th-pi,0,0))
def mats3():
    mats2(); mat('corn',(.13,.24,.03),0,.3,coat=.5,bump=.5,scale=30); mat('mousse',(.95,.90,.78),0,.7); mat('oeil',(.92,.90,.86),0,.08,coat=1); mat('casque',(.95,.55,.02),0,.25,coat=.8)
    mat('tranche',(.36,.05,.035),0,.5); mat('cuir',(.16,.035,.02),0,.45,coat=.2,bump=.3); M['cut'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.42,.40,1); clair('verre',(.97,.98,.96),.35); mat('feu',(1,.20,.01),0,.5,emit=6); mat('peau',(.86,.42,.36),0,.35,coat=.3); mat('bleute',(.10,.30,.42),0,.3,coat=.5)
# ---------- petits objets ----------
_P={}
def cochonnet(p,s,rz=0,casque=True,rot=None,kind='coch'):
    tg(kind,p,(0,0,1),(p[0]*7.3+p[2]*3.1)%6.28)
    a_=set(bpy.data.objects)
    if 'me' not in _P or _P.get('r')!=id(M['peau']):
        def f(P):
            x,y,z=P; d=smin(ell(P,(0,0,.42),(.26,.23,.30)),ell(P,(0,-.03,.86),(.30,.27,.26)),.08); d=smin(d,cap(P,(0,-.26,.82),(0,-.33,.82),.115,.115),.03)
            for q in (-1,1):
                d=smax(d,-(np.sqrt(((x-q*.042)/.8)**2+(z-.82)**2+np.clip(y+.40,0,None)**2)-.022),.01)
                d=smin(d,cap(P,(q*.11,-.02,.2),(q*.13,-.05,.04),.09,.085),.03); d=smin(d,cap(P,(q*.22,-.02,.55),(q*.36,-.2,.42),.075,.06),.04)
                e=ell(P,(q*.20,0,1.10),(.11,.05,.13)); d=smin(d,e,.04)
            return d
        o=iso(f,(-.5,-.55,-.1),(.5,.4,1.35),.026,'peau'); _P['me']=o.data; _P['r']=id(M['peau'])
    else:
        o=marque(bpy.data.objects.new('cochonnet',_P['me'])); bpy.context.collection.objects.link(o)
    for q in (-1,1): ball((q*.10,-.255,.94),.052,'oeil'); ball((q*.095,-.30,.945),.022,'black')
    if casque: lathe([(.001,.20),(.12,.185),(.21,.12),(.25,.0),(.36,-.01),(.36,-.03),(.24,-.03),(.001,-.03)],'casque',(0,.0,1.03),(.08,0,0))
    box((0,-.225,.40),(.22,.03,.26),'bleute',.02); tg()
    T=Matrix.Translation(p)@(Euler(rot) if rot else Euler((0,0,rz))).to_matrix().to_4x4()@Matrix.Scale(s,4)
    for o in set(bpy.data.objects)-a_: o.matrix_basis=T@o.matrix_basis
def chope(p,s=1):
    x,y,z=p; lathe([(.055*s,0),(.065*s,0),(.065*s,.15*s),(.055*s,.15*s)],'glass',p); cyl((x,y,z+.065*s),.053*s,.125*s,'amber'); 
    for i in range(7): t=i*.9; ball((x+.03*s*math.cos(t),y+.03*s*math.sin(t),z+.145*s),.026*s,'mousse')
    torus((x+.075*s,y,z+.075*s),.04*s,.009*s,'glass','y')
def bocal_(p,r,h,quoi,seed=1):
    x,y,z=p; R=random.Random(seed); lathe([(r*.93,0),(r,0),(r,h),(r*.93,h)],'glass',p); cyl((x,y,z+h+.012),r*1.06,.03,'brass'); cyl((x,y,z+h*.42),r*.9,h*.8,'amber')
    for i in range(6):
        t=R.uniform(0,6.28); q=(x+r*.5*math.cos(t),y+r*.5*math.sin(t)-r*.2,z+h*(.15+.11*i)); o=ball(q,r*.25,quoi,s=(1,.8,1.9)); o.rotation_euler=(R.uniform(-.6,.6),R.uniform(-.9,.9),0)
def tranche(p,r,d=(0,-1,0)):
    e=quat(d); d=Vector(d).normalized(); cyl(p,r,.02,'gras',e,.004); cyl(Vector(p)+d*.004,r*.93,.02,'tranche',e,.002); R=random.Random(int(abs(p[0]*999)))
    E_=Euler(e).to_matrix()
    for i in range(9): t=R.uniform(0,6.28); q=r*.8*math.sqrt(R.random()); cyl(Vector(p)+d*.0125+E_@Vector((q*math.cos(t),q*math.sin(t),0)),r*R.uniform(.05,.12),.006,'gras',e,0,12)
def saucisson(p,L,r,ax='x'):
    pr=[(max(.001,r*math.sin(pi*i/16)**.45),-L/2+L*i/16) for i in range(17)]; lathe(pr,'maigre',p,rotof(ax)); 
    for s in (-1,1): torus(Vector(p)+Euler(rotof(ax)).to_matrix()@Vector((0,0,s*L*.46)),r*.45,r*.09,'string',ax)
def chapelet(pts,r,m='peau',n=None):
    """chaine de petites saucisses le long d'une ligne"""
    P=[Vector(p) for p in pts]; S=[0]
    for a_,b in zip(P,P[1:]): S.append(S[-1]+(b-a_).length)
    n=n or max(2,int(S[-1]/(r*4.2)))
    def at(s):
        for i in range(len(P)-1):
            if s<=S[i+1]+1e-9: return P[i].lerp(P[i+1],(s-S[i])/(S[i+1]-S[i]+1e-9))
        return P[-1]
    q=[];rr=[]
    for i in range(n*12+1): t=(i/12)%1; q.append(tuple(at(S[-1]*i/(n*12)))); rr.append(.22+.78*max(0,1-abs(2*t-1)**4)**.6 if i%12 else .2)
    tube(q,r,m,poly=True,radii=rr,res=6)
def cadran_tel():
    cyl((0,-.02,0),.145,.05,'black','y'); tg('dial',(0,0,0),(0,1,0)); ring((0,-.05,0),.135,.05,.02,'brass','y'); cyl((0,-.055,0),.045,.02,'ivory','y'); text('PORC',(0,-.068,0),.024,'wine',ex=.001)
    for i in range(10): t=.5+i*.52; cyl((.092*math.cos(t),-.062,.092*math.sin(t)),.018,.006,'black','y',0,16)
    tg()
def hublot_oeil():
    ring((0,-.02,0),.15,.10,.09,'brass','y'); bolts((0,-.07,0),.125,10,ax='y',r=.011,h=.018); ball((0,.0,0),.10,'oeil',s=(1,.8,1)); 
    tg('iris'); cyl((.018,-.075,-.012),.045,.012,'enam','y',.004); cyl((.018,-.082,-.012),.02,.012,'black','y',.003); ball((.030,-.088,.004),.007,'white'); tg('paup'); box((0,-.075,.075),(.17,.03,.05),'pork',.02); tg()
def robinet():
    cyl((0,-.05,0),.05,.12,'brass','y'); tube([(0,-.08,0),(0,-.2,.0),(0,-.24,-.03),(0,-.24,-.1)],.03,'brass'); cyl((0,-.14,.05),.018,.09,'steel'); box((0,-.14,.10),(.14,.03,.025),'red',.01); tg('gou'); o=ball((0,-.24,-.155),.018,'amber',s=(1,1,1.5)); tg()
def fermeture(L=.46):
    n=22
    for i in range(n):
        x=-L/2+L*i/n; o=max(0,(i-13)/9)**1.4*.05
        for s in (-1,1): box((x,-.012,s*(.010+o)),(.011,.018,.022),'gold',.002)
    box((-L/2+L*13.2/n,-.022,0),(.05,.02,.04),'chrome',.008); box((-L/2+L*13.2/n-.01,-.028,-.05),(.018,.008,.07),'chrome',.004)
def cire():
    o=cyl((0,-.012,0),.075,.03,'red','y',.012); torus((0,-.028,0),.052,.007,'red','y'); text('P',(0,-.032,0),.07,'red',ex=.006)
    for s in (-1,1): box((s*.035,-.004,-.11),(.045,.006,.15),'wine',.002,(0,s*.2,0))
def girouette(p):
    x,y,z=p; cyl((x,y,z+.22),.012,.46,'brass'); ball((x,y,z+.46),.02,'gold'); tg('gir',p,(0,0,1)); tube([(x-.17,y,z+.38),(x+.17,y,z+.38)],.008,'brass'); 
    cyl((x+.18,y,z+.38),.035,.06,'red','x',0,24,r2=.001); box((x-.17,y,z+.38),(.07,.006,.07),'red',.002)
    saucisson((x,y,z+.53),.2,.045); tg()
    for i,c in enumerate('NSPO'): t=i*pi/2; tube([(x,y,z+.22),(x+.09*math.cos(t),y+.09*math.sin(t),z+.22)],.005,'steel'); text(c,(x+.115*math.cos(t),y+.115*math.sin(t),z+.22),.05,'gold',ex=.004)
def echelle(p,q,w=.10):
    p,q=Vector(p),Vector(q)
    for s in (-1,1): tube([p+Vector((s*w,0,0)),q+Vector((s*w,0,0))],.012,'wood')
    n=int((q-p).length/.09)
    for i in range(1,n): c=p.lerp(q,i/n); cyl(c,.009,2*w,'brass','x')
# ---------- exterieur, toujours visible ----------
def dessus():
    # cheminee, cloche, gramophone, parabole-assiette, girouette
    lathe([(.05,0),(.07,0),(.06,.30),(.10,.34),(.10,.38),(.07,.40),(.05,.38)],'brass',(-1.30,.16,ZC+.44)); 
    for i,(r,dx) in enumerate(((.045,.0),(.06,.05),(.08,.03),(.10,.11))): tg('fum',(-1.30-dx,.16,ZC+.92+i*.115),(0,0,1),i); ball((-1.30-dx,.16,ZC+.92+i*.115),r,'mousse'); tg()
    cornet((-.72,.28,ZC+.38),(-.35,.25,1),.62,.032); 
    girouette((.98,.12,ZC+.46))
    # assiette satellite
    q=Vector((1.36,.30,ZC+.42)); d=Vector((.55,-.55,.65)).normalized(); tube([q,q+Vector((0,0,.22))],.016,'steel'); tg('rot',q,(0,0,1),.06); o=lathe([(.001,0),(.10,.008),(.17,.05),(.17,.06),(.10,.02),(.001,.012)],'ivory',q+Vector((0,0,.24)),quat(d)); torus(q+Vector((0,0,.24))+d*.055,.168,.005,'bleute',quat(d)); o=tube([q+Vector((0,0,.24)),q+Vector((0,0,.24))+d*.15],.009,'steel'); ball(q+Vector((0,0,.24))+d*.17,.03,'red'); tg()
    # faisceau de tuyaux au dos et sur l'epaule arriere
    for i,m in enumerate(('copper','brass','red','copper','steel')):
        t=math.radians(82-i*8); tube([(x,.60*math.cos(t),ZC+.60*math.sin(t)+(.012 if j%2 else 0)) for j,x in enumerate(np.linspace(-1.36,-.52,5))],.016,m); 
    # rangee de fioles sur la platine
    for i in range(4): x=-.45+i*.30; cyl((x,-.10,ZC+.685),.022,.09,'amber'); cyl((x,-.10,ZC+.735),.025,.015,'gold')
    # techniciens
    cochonnet((-1.02,-.10,ZC+.50),.30,-.4); cochonnet((1.62,.02,ZC+.34),.24,.5)
    tube([(1.56,-.09,ZC+.44),(1.50,-.15,ZC+.60)],.010,'steel'); ring((1.49,-.155,ZC+.62),.028,.014,.012,'steel','y')
    # drapeau
    cyl((-.52,.12,ZC+.86),.008,.44,'brass'); box((-.43,.12,ZC+1.02),(.17,.008,.11),'red',.002); text('3000',(-.43,.112,ZC+1.02),.055,'ivory',ex=.001)
    # helice de queue et fanion
    c=Vector((2.755,.0,ZC+.16)); 
    tg('rot',c,(1,0,0),3)
    for i in range(3): t=i*2*pi/3+.4; o=box(c+Vector((.03,.075*math.cos(t),.075*math.sin(t))),(.012,.13,.04),'brass',.006); o.rotation_euler=(Matrix.Rotation(t,3,'X')@Matrix.Rotation(.5,3,'Y')).to_euler()
    cyl(c+Vector((.02,0,0)),.028,.07,'gold','x'); tg()
def couronne_boule():
    for i in range(24): t=2*pi*i/24; cyl((-1.655,.505*math.cos(t),ZC+.505*math.sin(t)),.012,.03,'steel','x',n=6,bev=.002)
    for i in range(36): t=2*pi*i/36; box((-1.452,.565*math.cos(t),ZC+.565*math.sin(t)),(.012,.03 if i%3==0 else .016,.006),'black',0,(t,0,0))
def devant():
    """tout ce qui est pose sur la face avant du corps ferme"""
    for k in range(-8,-2):
        x=k*pi/(N1*CX)
        if -1.36<x<-.56:
            for i in range(N1):
                t=2*pi*i/N1+CX*x; p=surf(R1,x,t,.012); ball(p,.021,'gold')
    pose(hublot_oeil,-1.20,math.radians(158),R1); pose(robinet,-.70,math.radians(186),R1); pose(lambda:text('VISA PORC',(0,-.004,0),.07,'ink',(pi/2,0,0),ex=.001),-.80,math.radians(146),R1,.004)
    pose(cadran_tel,.74,math.radians(160),R3); pose(fermeture,1.16,math.radians(148),R3); pose(cire,1.62,math.radians(168),R3)
    # clef de remontoir
    p=surf(R3,.66,math.radians(196)); tg('rot',p,(0,1,0),-.12); cyl(p+Vector((0,-.05,0)),.022,.12,'gold','y'); [torus(p+Vector((s*.045,-.12,0)),.036,.010,'gold','y') for s in (-1,1)]; tg()
    # chambre : thermometre, petits cadrans, capillaires
    cyl((-.30,-.50,ZC+.0),.022,.40,'glass'); cyl((-.30,-.50,ZC-.05),.011,.28,'red'); ball((-.30,-.50,ZC-.20),.030,'red')
    for i in range(9): box((-.262,-.515,ZC-.14+i*.035),(.03 if i%2 else .02,.004,.004),'black',0)
    gauge((.27,-.55,ZC+.17),.085,(-.3,0,0),'GRAS',.3); gauge((.27,-.57,ZC-.10),.085,(.1,0,0),'SEL',.6)
    for i,m in enumerate(('copper','red','brass','copper')):
        t=math.radians(112+i*6); tube([(x,(.545+(.05 if abs(x)>.40 else .10))*math.cos(t),ZC+(.545+(.05 if abs(x)>.40 else .10))*math.sin(t)) for x in (-.62,-.47,-.3,0,.3,.47,.62)],.012,m)
    # rustine cousue et medaille
    def rust():
        box((0,-.006,0),(.20,.012,.16),'cuir',.03)
        for i in range(5):
            for s in (-1,1): tube([(-.08+i*.04,-.016,s*.065),(-.08+i*.04,-.016,s*.095)],.004,'string'); 
    pose(rust,1.42,math.radians(205),R3,.004)
    def med(): box((0,-.01,.05),(.05,.008,.08),'bleute',.002); cyl((0,-.015,-.03),.045,.014,'gold','y'); text('1er',(0,-.024,-.03),.03,'wine',ex=.001)
    pose(med,-.58,math.radians(168),R1,.01)
# ---------- meuble ----------
def meuble(ouvert_):
    W,D=4.6,1.9
    box((0,0,.0-.03),(W,D,.07),'wood',.025); box((0,0,B0-.10),(W+.25,D+.25,.24),'wood',.05); box((0,0,B0+.045),(W,D,.05),'wood',.01)
    box((0,D/2-.03,(B0-.03)/2),(W,.06,-B0-.02),'wood',.01)
    for s in (-1,1): box((s*(W/2-.03),0,(B0-.03)/2),(.06,D,-B0-.02),'wood',.01)
    y=-(D+.25)/2-.012; box((0,y,B0-.10),(2.9,.03,.17),'brass',.012); text('POMBARDEUR TURBO AMBRÉ 3000',(0,y-.018,B0-.102),.135,'black',ex=.002)
    for s in (-1,1): cyl((s*1.38,y-.018,B0-.10),.02,.014,'steel','y',n=6)
    for sx in (-1,1):
        for sy in (-1,1): ball((sx*2.15,sy*.85,B0-.26),.10,'gold')
    X=[-1.84+i*.92 for i in range(5)]; H=(B0-.03)/2+.01; f=-D/2
    for x in [X[0]-.46+.92*i for i in range(6)]: box((max(-2.26,min(2.26,x)),0 if ouvert_ else 0,H),(.05,D-.04,-B0-.05),'wood',.008); box((max(-2.26,min(2.26,x)),f-.005,H),(.06,.03,-B0-.04),'brass',.006)
    if not ouvert_: facade(X,H,f)
    else: entrailles(X,H,f)
def facade(X,H,f):
    for x in X: box((x,f+.03,H),(.88,.05,.80),'wood',.01)
    # tiroirs
    N_=('GRAS','SEL','OS','VIS','TAMPONS','POILS','CLOUS','REGRETS','?','FICELLE','DENTS','DIVERS'); k=0
    for j in range(4):
        for i in range(3):
            x=X[0]-.27+i*.27; z=H+.285-j*.19; o=.16 if k in (4,9) else 0; tg('tir',(x,f,z),(0,-1,0),k) if o else tg(); box((x,f-.01-o/2,z),(.25,.05+o,.17),'wood',.012); cyl((x,f-.055-o,z-.03),.022,.04,'gold','y'); box((x,f-.038-o,z+.045),(.17,.008,.05),'paper',.002); text(N_[k],(x,f-.044-o,z+.045),.030,'black',ex=.0005)
            if o and k==4: [saucisson((x-.07+.07*q,f-.09,z+.085),.15,.028,'y') for q in range(3)]
            if o and k==9: [torus((x-.05+.05*q,f-.09,z+.08),.035,.011,'string','x') for q in range(3)]
            k+=1
    tg()
    # tableau de mesure
    x=X[1]; box((x,f-.005,H),(.80,.03,.74),'patine',.02); box((x,f-.03,H+.22),(.66,.03,.24),'black',.015); tg('ecran',(x,f,H)); text('11 400',(x-.06,f-.05,H+.225),.19,'glow',ex=.002); text('osc',(x+.265,f-.05,H+.17),.06,'glow',ex=.001)
    for i in range(16):
        n=int(3+4*abs(math.sin(i*1.3)))
        for j in range(n): box((x-.31+i*.041,f-.028,H-.03+j*.026-.02),(.030,.012,.018),('green','green','green','glow','glow','hot','hot')[j],.002)
    tg()
    for i in range(5): cyl((x-.28+i*.14,f-.04,H-.16),.045,.06,('red','ivory','enam','ivory','bleute')[i],'y',.01); box((x-.28+i*.14,f-.075,H-.145),(.008,.01,.05),'white',.001)
    for i in range(8): box((x-.30+i*.086,f-.025,H-.29),(.012,.01,.12),'black',.002); box((x-.30+i*.086,f-.045,H-.33+.08*abs(math.sin(i*2.1))),(.05,.03,.025),'chrome',.005)
    # leviers NON / ENCORE
    x=X[2]; box((x,f-.005,H),(.80,.03,.74),'cuir',.02); text('ÉTAT DE LA CHOSE',(x,f-.03,H+.31),.055,'ivory',ex=.002)
    for i,(t_,r_) in enumerate((('NON',-.5),('ENCORE',.5),('MOU',.1))):
        q=x-.25+i*.25; box((q,f-.03,H+.10),(.07,.02,.30),'black',.02); tg('lev',(q,f-.03,H+.10),(1,0,0),i); tube([(q,f-.03,H+.10),(q,f-.18,H+.10+r_*.25)],.014,'chrome'); ball((q,f-.19,H+.10+r_*.27),.040,('red','enam','ivory')[i]); tg(); text(t_,(q,f-.03,H-.10),.05,'ivory',ex=.002)
    for i in range(12): cyl((x-.33+i*.06,f-.035,H-.19),.016,.02,'chrome','y',.002,16); ball((x-.33+i*.06,f-.045,H-.19),.011,('hot','glow','green')[i*7%3])
    for i in range(6): cyl((x-.30+i*.12,f-.03,H-.29),.032,.03,'gold','y'); cyl((x-.30+i*.12,f-.047,H-.29),.016,.004,'black','y',0,16)
    tube([(x-.30,f-.05,H-.29),(x-.24,f-.22,H-.36),(x-.12,f-.24,H-.40),(x-.06,f-.05,H-.29)],.014,'red'); tube([(x+.18,f-.05,H-.29),(x+.1,f-.2,H-.40),(x-.1,f-.25,H-.38),(x-.18,f-.05,H-.29)],.014,'ivory')
    # grille, bouche et sirene
    x=X[3]; ring((x,f-.02,H+.06),.33,.27,.06,'brass','y'); cyl((x,f-.0,H+.06),.28,.03,'black','y'); bolts((x,f-.055,H+.06),.30,16,ax='y',r=.012,h=.015)
    for i in range(1,5): torus((x,f-.025,H+.06),.055*i,.009,'gold','y')
    for i in range(8): t=i*pi/8; o=box((x,f-.03,H+.06),(.54,.012,.010),'gold',.002,(0,t,0))
    box((x,f-.03,H-.32),(.56,.02,.10),'gold',.01); text('PARLER PLUS GRAS',(x,f-.043,H-.32),.048,'black',ex=.001)
    # vitrine a fusibles
    x=X[4]; box((x,f-.005,H),(.80,.03,.74),'patine',.02); box((x,f-.02,H+.09),(.70,.02,.46),'black',.01)
    for j in range(2):
        for i in range(5):
            q=(x-.26+i*.13,f-.06,H+.19-j*.21); saucisson(q,.13,.030,'z') if (i+j)%3 else [ball(q,.032,'corn',s=(1,1,2)),0]
            for s in (-1,1): cyl((q[0],q[1],q[2]+s*.075),.034,.02,'brass')
    text('FUSIBLES',(x-.17,f-.025,H-.22),.07,'ivory',ex=.002); cyl((x+.24,f-.03,H-.22),.05,.04,'red','y',.01); text('PANIQUE',(x+.24,f-.025,H-.31),.035,'ivory',ex=.001); text('changer tous les jambons',(x-.13,f-.025,H-.31),.036,'ivory',ex=.001)
def entrailles(X,H,f):
    zb=B0+.07; back=.55
    for i,x in enumerate(X): box((x,back,H),(.87,.04,.80),('cuir','dark','bleute','cuir','ivory')[i],.004)
    # 1. chaudiere a saucissons
    x=X[0]; cyl((x-.05,-.25,H+.02),.29,.62,'iron','y',.03); ring((x-.05,-.57,H+.02),.30,.18,.05,'brass','y'); bolts((x-.05,-.60,H+.02),.25,14,ax='y',r=.012,h=.02); cyl((x-.05,-.56,H+.02),.18,.03,'black','y')
    for i in range(9): t=i*.7; o=ball((x-.05+.10*math.sin(t*3),-.60,H-.06+.035*(i%5)),.05,'feu' if i%3 else 'hot',s=(.7,.5,1.5))
    for i in range(4): saucisson((x-.16+.075*i,-.64,H-.12),.16,.028,'y')
    for i in range(3):
        for j in range(3-i): saucisson((x+.30,-.55+.0*i,zb+.035+.055*i),.0+.18,.028,'y') if j==0 else saucisson((x+.30-.058*j,-.72,zb+.03+.055*i),.18,.028,'y')
    pipe([(x-.05,-.2,H+.30),(x-.05,-.2,H+.42)],.05,'copper'); gauge((x+.30,-.45,H+.25),.08,(0,0,0),'CUIT',.8); pipe([(x+.22,-.35,H+.0),(x+.38,-.35,H+.0),(x+.38,-.35,H+.38)],.025,'copper',.06); cochonnet((x-.33,-.72,zb),.24,.7)
    # 2. orgue a pistons
    x=X[1]
    cyl((x,-.35,zb+.12),.035,.82,'chrome','x')
    for i in range(6):
        q=x-.34+i*.136; h=.11*math.sin(i*2.1); lathe([(.045,0),(.056,0),(.056,.24),(.045,.24)],'verre',(q,-.35,H+.05)); tg('pis',(0,0,0),(0,0,1),i*2.1); cyl((q,-.35,H+.13+h*.5),.044,.08,'chrome'); tube([(q,-.35,H+.10+h*.5),(q,-.35+.03,zb+.12+.05*math.cos(i))],.013,'steel'); tg(); cyl((q,-.35,zb+.12),.07,.035,'gold','x'); ring((q,-.35,H+.30),.064,.02,.03,'brass'); coil((q,-.35,H+.23),.03,.005,.10,5,'copper'); tube([(q,-.35,H+.31),(q,-.30,H+.38)],.013,'copper')
        cyl((q,.1,H+.0),.045,.35+.07*i,'brass'); box((q,.05,H-.05),(.04,.02,.03),'black',.002)
    for i in range(3): tg('rot',(x-.26+i*.235,-.62,zb+.13),(0,1,0),(.5,-.5,.5)[i]); gear((x-.26+i*.235,-.62,zb+.13),.13,.035,18,('brass','steel','copper')[i],'y',ph=i*.17)
    tg()
    chapelet([(x-.36,-.68,zb+.29),(x-.1,-.70,zb+.25),(x+.15,-.70,zb+.30),(x+.38,-.68,zb+.27)],.022,'peau')
    # 3. la roue du cochonnet : source d'energie
    x=X[2]; c=Vector((x,-.35,H-.01)); 
    tg('rot',c,(0,1,0),.6)
    for y_ in (-.14,.14): torus(c+Vector((0,y_,0)),.345,.014,'gold','y')
    for i in range(30): t=2*pi*i/30; cyl(c+Vector((.345*math.cos(t),0,.345*math.sin(t))),.009,.28,'steel','y')
    for i in range(6): t=i*pi/3; tube([c+Vector((0,.15,0)),c+Vector((.345*math.cos(t),.15,.345*math.sin(t)))],.010,'brass')
    tg()
    cochonnet((x,-.35,H-.335),.42,-1.0,True,None,'cour'); cyl(c+Vector((0,.35,0)),.02,.5,'chrome','y'); tube([(x+.0,-.55,H+.37),(x+.0,-.55,H+.24)],.006,'string') ; saucisson((x+.16,-.42,H+.10),.13,.03,'z'); tube([(x+.16,-.42,H+.16),(x+.16,-.42,H+.38)],.004,'string'); box((x-.02,.50,H+.22),(.5,.02,.12),'ivory',.004); text('COURS',(x-.02,.485,H+.22),.10,'red',ex=.002)
    # 4. la cave a ambre
    x=X[3]
    for j in range(3):
        z=zb+.0+j*.265; box((x,-.15,z-.012),(.86,.75,.022),'wood',.004)
        for i in range(5): bocal_((x-.335+i*.168,-.40,z),.065,.15,('corn','peau','oeil','corn','maigre')[(i+j*2)%5],i+7*j); 
        for i in range(4): bocal_((x-.26+i*.17,-.10,z),.06,.18,'peau',i)
    # 5. la taverne des techniciens
    x=X[4]; box((x,-.15,zb-.005),(.86,1.3,.02),'wood',.002); cyl((x-.02,-.38,zb+.17),.17,.025,'wood'); cyl((x-.02,-.38,zb+.08),.025,.17,'iron'); chope((x-.10,-.45,zb+.185),.62); chope((x+.06,-.42,zb+.185),.62); tranche((x-.02,-.35,zb+.20),.045,(0,0,1))
    cochonnet((x-.28,-.42,zb),.31,1.1,False); cochonnet((x+.25,-.44,zb),.31,-1.0); box((x+.26,.50,zb+.21),(.24,.03,.42),'wine',.01); ball((x+.18,.47,zb+.2),.016,'gold'); text('SORTIE (non)',(x+.24,.485,zb+.48),.045,'red',ex=.001)
    box((x-.18,.50,H+.10),(.30,.03,.24),'gold',.01); box((x-.18,.48,H+.10),(.25,.03,.19),'bleute',.004); saucisson((x-.18,.46,H+.10),.17,.035); cyl((x,-.35,H+.36),.004,.12,'black'); lathe([(.09,0),(.10,0),(.03,.07),(.02,.07)],'enam',(x,-.35,H+.25)); ball((x,-.35,H+.25),.035,'coeur')
    tube([(X[0]-.4,-.80,H+.375),(X[1],-.80,H+.365),(X[2],-.80,H+.375),(X[3],-.80,H+.365),(X[4]+.4,-.80,H+.375)],.012,'red'); tube([(X[0]-.4,-.77,H+.355),(X[2],-.77,H+.345),(X[4]+.4,-.77,H+.355)],.012,'copper')
    for x in X:
        l=bpy.data.lights.new('m','POINT'); l.energy=5; l.color=(1,.75,.5); l.shadow_soft_size=.12; o=bpy.data.objects.new('m',l); bpy.context.collection.objects.link(o); o.location=(x,-.85,H+.22)
def plateau(ouvert_):
    chope((-.70,-.74 if not ouvert_ else -.70,.01),1.2)
    # boule de rechange sous cloche
    cyl((1.75,-.55,.02),.20,.05,'wood'); ball((1.75,-.55,.15),.105,'red'); pr=smooth([(.18,0),(.18,.14),(.14,.27),(.05,.33),(.004,.335)]); lathe(pr+[(max(.002,r-.008),z-.006) for r,z in pr[::-1]],'verre',(1.75,-.55,.045)); ball((1.75,-.55,.39),.022,'gold'); box((1.75,-.765,.03),(.26,.01,.07),'gold',.004); text('RECHANGE',(1.75,-.772,.03),.038,'black',ex=.001)
    bocal_((-1.98,-.55,.005),.12,.26,'corn',3); text('FUSIBLES',(-1.98,-.675,.13),.04,'wine',ex=.001); bocal_((-1.98,.2,.005),.12,.26,'peau',5)
    # manuel
    box((-1.50,-.66,.03),(.30,.22,.05),'paper',.004,(0,0,.25)); box((-1.50,-.66,.06),(.31,.23,.012),'wine',.004,(0,0,.25)); text('MANUEL',(-1.505,-.63,.067),.05,'gold',(0,0,.25),ex=.001); text('tome 9',(-1.49,-.69,.067),.034,'gold',(0,0,.25),ex=.001)
    echelle((.62,-.80,.01),(.62,-.56,ZC-.28)); cochonnet((.62,-.86,.34),.27,pi-.2) ; cochonnet((1.38,-.72,.005),.29,-.3)
    # planche a decouper et tranches
    box((-.15,-.80,.02),(.44,.18,.03),'wood',.01); saucisson((-.24,-.80,.075),.22,.042); [tranche((-.06+.05*i,-.80,.045+.004*i),.042,(.25,0,1)) for i in range(4)]
    cables((-.47,.2,ZC-.6),(-.3,.5,.02),6,11,.3,.014); cables((.47,.2,ZC-.6),(.6,.5,.02),6,12,.3,.014)
# ---------- supplement d'entrailles ----------
def mini():
    old=off2.plinth; off2.plinth=lambda *a_,**k:None
    a_=set(bpy.data.objects); P4(); off2.plinth=old; bpy.context.view_layer.update()
    T=Matrix.Translation((-1.86,-.03,ZC-.0))@Matrix.Scale(.092,4)@Matrix.Translation((-.36,0,-ZC))
    for o in set(bpy.data.objects)-a_:
        p=o.matrix_world.translation
        if o.data.materials and o.data.materials[0].name in ('iron',) or (o.type=='MESH' and (o.matrix_world@Vector(o.bound_box[6])).z<.55): bpy.data.objects.remove(o); continue
        o.matrix_basis=T@o.matrix_basis
def bourrage():
    # --- moteur : relais, condensateurs, courroie en saucisses
    for i in range(8): cyl((-1.23+i*.063,-.02,ZC+.302),.020,.055,('blue','enam','black','red')[i%4]); 
    c=[]; 
    for i in range(41): t=2*pi*i/40; c.append((-.70+.0*t,-.02+.25*math.cos(t),ZC+.25*math.sin(t)))
    tg('rot',(-.70,-.02,ZC),(1,0,0),.4); chapelet(c,.020,'peau',14); tg()
    for i in range(6): x=-1.19+i*.075; cyl((x,-.262,ZC-.03),.012,.10,'glass','z'); cyl((x,-.262,ZC-.04),.008,.07,('amber','red','green','amber','hot','glow')[i]); 
    cyl((-1.0,-.262,ZC-.09),.012,.46,'brass','x'); cyl((-1.0,-.262,ZC+.03),.010,.46,'brass','x')
    # --- veines, vis et panneaux plantes dans la tranche de viande
    for t0,s in ((A1,1),(A0,-1)):
        n=Vector((0,math.sin(t0)*s*-1,math.cos(t0)*s)) if 0 else (Vector((0,-n1[0],-n1[1])) if t0==A0 else Vector((0,-n2[0],-n2[1])))
        for R_,xs in ((R1,(-1.36,-.56)),(R3,(.60,1.62))):
            for k,(dep,m) in enumerate(((.105,'red'),(.150,'bleute'))):
                P=[]
                for j in range(30): x=xs[0]+(xs[1]-xs[0])*j/29; P.append(surf(R_,x,t0,-dep*(.95)+.010*math.sin(j*1.3+k*2))-n*(.004))
                tube(P,.0075,m)
            for j in range(9 if R_ is R1 else 11): x=xs[0]+(xs[1]-xs[0])*(j+.5)/(9 if R_ is R1 else 11); p=surf(R_,x,t0,-.058); cyl(p-n*.004,.013,.02,'gold',quat(-n),n=6,bev=.002)
    def pan(p,t_): cyl(Vector(p)+Vector((0,0,.05)),.005,.11,'steel'); box(Vector(p)+Vector((0,-.004,.115)),(.03+.021*len(t_),.008,.045),'ivory',.004); text(t_,Vector(p)+Vector((0,-.010,.115)),.030,'wine',ex=.0008)
    pass
    # --- fossiles pris dans l'ambre
    n=Vector((0,-n2[0],-n2[1])); q=lambda x,r: Vector((x,r*math.cos(A1),ZC+r*math.sin(A1)))-n*.0
    tranche(q(-.30,.36)-n*.01,.055,-n); o=ball(q(-.17,.36),.03,'corn',s=(2,1,1)); o=ball(q(-.02,.36),.05,'oeil'); ball(q(-.02,.36)-n*.045,.02,'black'); torus(q(.12,.36)-n*.01,.035,.009,'gold',quat(n)); tube([q(.155,.36),q(.24,.36)],.008,'gold'); o=ball(q(.32,.36),.028,'peau',s=(1.7,1,1))
    n=Vector((0,-n1[0],-n1[1])); q=lambda x,r: Vector((x,r*math.cos(A0),ZC+r*math.sin(A0)))
    for i in range(12): ball(q(-.33+i*.06,.36+.03*math.sin(i*2)),.012+.006*(i%3),('gold','red','glass')[i%3])
    # --- turbine : electrodes, buses
    for i in range(7): x=-.33+i*.11; cyl((x,-.02,ZC+.275),.010,.06,'brass'); cyl((x,-.02,ZC+.24),.006,.05,'coeur'); cyl((x,-.05,ZC-.265),.012,.05,'copper')
    # --- circuits : cassette, minuteur, coucou, souris
    box((1.24,-.205,ZC-.10),(.22,.03,.135),'ivory',.008,(.25,0,0)); box((1.24,-.224,ZC-.080),(.18,.012,.05),'enam',.002,(.25,0,0)); text('BEST OF PORC',(1.24,-.236,ZC-.078),.021,'black',(pi/2+.25,0,0),ex=.0005)
    for s in (-1,1): ring((1.24+s*.045,-.220,ZC-.125),.020,.009,.012,'black',(pi/2+.25,0,0))
    ball((1.44,-.13,ZC-.12),.052,'red'); cyl((1.44,-.13,ZC-.115),.054,.012,'white'); cyl((1.44,-.13,ZC-.065),.012,.02,'white')
    for i in range(5): cyl((1.09+i*.07,-.09,ZC+.155),.020,.07,'glass'); cyl((1.09+i*.07,-.09,ZC+.150),.008,.05,'coeur'); cyl((1.09+i*.07,-.09,ZC+.118),.022,.012,'black')
    chapelet([(1.50,-.10,ZC-.09),(1.60,-.11,ZC-.05),(1.70,-.06,ZC-.02),(1.80,-.03,ZC)],.016,'peau')
    cochonnet((1.50,-.02,ZC-.16),.13,.2)
def bourrage2():
    q=lambda x,r,t,n,o=0: Vector((x,r*math.cos(t),ZC+r*math.sin(t)))-n*o
    for t in (A0,A1):
        n=Vector((0,-n1[0],-n1[1])) if t==A0 else Vector((0,-n2[0],-n2[1])); e=quat(-n)
        for s in (-1,1):
            for r in (.36,.43,.50): ball(q(s*.475,r,t,n),.026,'gold')
            for r in (.37,.43): ball(q(s*.405,r,t,n),.018,'red')
        for r in (.355,.475): tg('rot',q(-1.52,r,t,n),tuple(-n),1.5 if r<.4 else -1.5); gear(q(-1.52,r,t,n,.008),.060,.03,12,'gold' if r<.4 else 'copper',e); tg()
        for x in np.linspace(-1.30,-.62,7): ball(q(x,float(R1(x))-.020,t,n),.008,'enam')
        for x in np.linspace(.62,1.5,10): ball(q(x,float(R3(x))-.018,t,n),.008,'enam')
    # chambre d'ambre : capillaires, bougies, plongeur, filaments
    for i in range(6):
        x=-.36+i*.144; P=[(x+.02*math.sin(j*1.1+i),-.292+.012*math.cos(j+i),ZC-.10+j*.058) for j in range(6)]; tube(P,.006,('red','bleute','gold')[i%3]); ball(P[0],.013,'enam'); ball(P[-1],.013,'ivory')
    for i in range(5): x=-.27+i*.135; cyl((x,-.10,ZC+.262),.017,.05,'ivory'); cyl((x,-.10,ZC+.232),.010,.02,'steel'); 
    for i in range(16): t=i*2.4; r=.265; x=-.35+.7*((i*.618)%1); y,z=r*math.cos(t),r*math.sin(t); o=(cyl((x,abs(y)*.9,ZC+z*.9),.018,.02,'gold','y',n=6),0) if i%3 else ball((x,abs(y)*.9,ZC+z*.9),.024,('peau','red','corn')[i%3+i%2])
    n=Vector((0,-n2[0],-n2[1]))
    for i,(x,m) in enumerate(((-.355,'red'),(-.235,'gold'),(-.095,'enam'),(.05,'bleute'),(.275,'red'),(.375,'gold'))): cyl(q(x,.315,A1,n),.014,.02,m,quat(-n),n=6,bev=.002)
    # reservoir : le maitre-nageur et sa bouee
    for i in range(14): ball((.655+.022*i,-.10-.05*((i*3)%4)/3,ZC-.03+.02*((i*5)%7)-.03),.006+.004*(i%3),'white' if i%2 else 'enam')
    # haut de la cavite arriere
    chapelet([(.62,-.05,ZC+.36),(.80,-.10,ZC+.32),(1.0,-.05,ZC+.36),(1.2,-.08,ZC+.33)],.018,'maigre'); 
    for i in range(6): cyl((.66+i*.07,-.03,ZC+.325),.012,.05,('blue','red','enam')[i%3]); ball((.66+i*.07,-.05,ZC+.295),.014,('hot','green','glow')[i%3])
    for i in range(3): tg('rot',(1.50+.035*i,-.13+.035*i,ZC+.14-.045*i),(1,0,0),(1.4,-1.4,1.4)[i]); gear((1.50+.035*i,-.13+.035*i,ZC+.14-.045*i),.042,.02,10,('gold','copper','steel')[i],'x')
    tg(); cyl((1.32,-.16,ZC+.03),.05,.02,'white','y'); torus((1.32,-.17,ZC+.03),.05,.008,'gold','y'); tg('aig',(1.32,-.175,ZC+.03),(0,1,0),.3); box((1.32,-.175,ZC+.048),(.006,.004,.036),'black',0); tg()
    # moteur : bougies et mini marteau-pilon
    for i in range(5): cyl((-1.21+i*.095,-.13,ZC+.275),.013,.05,'ivory'); ball((-1.21+i*.095,-.15,ZC+.245),.011,('hot','green','glow')[i%3])
    cochonnet((-.655,-.20,ZC-.33),.15,.2)
def ferme():
    mats3(); SOL[0]=B0-.36; old=off2.plinth; off2.plinth=lambda *a_,**k:None; P4(); off2.plinth=old
    dessus(); couronne_boule(); devant(); meuble(False); plateau(False)
def ouvre():
    mats3(); SOL[0]=B0-.36; import coupe; coupe.mats2=lambda:None; coupe.plinth=lambda *a_,**k:None; coupe.boule_coeur=lambda:None; P5(); tg()
    cyl((-1.50,0,ZC),.03,.42,'chrome','x'); mini(); tg('rot',(-1.86,0,ZC),(0,0,1),.25); torus((-1.86,0,ZC),.25,.012,'coeur','y'); tg('rot',(-1.86,0,ZC),(0,1,0),.4); torus((-1.86,0,ZC),.262,.008,'gold',(.5,.3,0)); tg()
    dessus(); bourrage(); bourrage2(); meuble(True); plateau(True)
VF=dict(tout=((.3,0,.62),12.4,-82,13,60),face=((.3,0,.62),12.4,-82,13,60),boule=((-1.45,-.1,1.36),4.6,-104,12,75),av=((-1.05,-.1,1.40),4.6,-93,17,75),centre=((.05,-.1,1.42),4.4,-87,17,75),arr=((1.25,-.1,1.38),4.6,-78,17,75),meubleg=((-1.15,-.3,-.38),5.4,-90,6,75),meubled=((1.05,-.3,-.38),5.4,-90,6,75),dessus=((.1,0,2.0),5.6,-80,14,70),plateau=((.2,-.4,.35),5.6,-84,16,75))
LEG=[(-1.86,-.05,1.32),(-1.02,-.24,1.34),(-.70,-.28,1.20),(-.02,-.33,1.16),(.09,-.2,1.45),(.80,-.2,1.32),(1.24,-.2,1.24),(1.75,-.04,1.33),(-1.89,-.6,-.45),(-.92,-.5,-.3),(0,-.5,-.45),(.92,-.5,-.45),(1.84,-.5,-.55),(0,0,2.25),(1.02,.1,2.3)]
if __name__=="__main__":
    etat,vues,w,h,spp,pre=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
    reset(); _P.clear(); (ouvre if etat=='coupe' else ferme)(); base=set(bpy.data.objects); S=bpy.context.scene
    for i,v in enumerate(vues):
        for o in set(bpy.data.objects)-base: bpy.data.objects.remove(o)
        V_=VF[v] if v in VF else ((.3,0,.62),12.8,float(v),13,60); studio(*V_)
        if i==0 and len(sys.argv)>7: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[7],compress=True)
        S.render.use_persistent_data=True
        if v=='tout':
            from bpy_extras.object_utils import world_to_camera_view as wc; import json
            S.render.resolution_x=w; S.render.resolution_y=h; bpy.context.view_layer.update(); json.dump([[round(t,4) for t in wc(S,S.camera,Vector(p))[:2]] for p in LEG],open('/home/user/work/axes/leg.json','w'))
        render(f'{pre}{v}.png',w,h,spp)
