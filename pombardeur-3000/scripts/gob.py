"""Gobelins ouvriers : 1 unite = un gobelin debout, regard vers -y, pieds en z=0. gobelin(p,s,rz,...) les pose."""
import sys,os,hashlib; sys.path.insert(0,'/home/user/work/axes')
from org import *
import kit
CG='/tmp/gob'; os.makedirs(CG,exist_ok=True); GOBS=[]
def mats_gob():
    for i,c in enumerate(((.16,.33,.055),(.27,.36,.07),(.10,.26,.11),(.33,.33,.10),(.15,.30,.17))): 
        m=mat('gpeau%d'%i,c,0,.42,coat=.25,bump=.35,scale=55); b=m.node_tree.nodes['Principled BSDF'].inputs; b['Subsurface Weight'].default_value=.18; b['Subsurface Radius'].default_value=(.5,.9,.2); b['Subsurface Scale'].default_value=.02
    for n,c in dict(gbleu=(.045,.10,.24),grouge=(.36,.045,.025),gkaki=(.20,.17,.07),gorange=(.62,.17,.015),gviolet=(.16,.06,.20),gblanc=(.72,.68,.58),grayure=(.55,.50,.40),gmarine=(.03,.05,.10)).items(): mat(n,c,0,.82,bump=.35,scale=90)
    mat('gcuir',(.12,.045,.018),0,.5,bump=.4,scale=60); mat('gsemelle',(.02,.018,.016),0,.8); mat('gdent',(.80,.72,.45),0,.3,coat=.5); mat('goeil',(.93,.86,.55),0,.08,coat=1); mat('giris',(.75,.12,.01),0,.15,coat=1); mat('gpoil',(.05,.028,.015),0,.7); mat('gongle',(.10,.085,.05),0,.4)
def isoc(cle,f,lo,hi,h,m):
    k=f'{CG}/{hashlib.md5(repr((cle,lo,hi,h)).encode()).hexdigest()}.npz'
    if os.path.exists(k): z=np.load(k); v,t=z['v'],z['t']
    else:
        g=[np.arange(a,b,h,dtype=np.float32) for a,b in zip(lo,hi)]; P=np.meshgrid(*g,indexing='ij'); v,t,_,_=marching_cubes(f(P).astype(np.float32),0,spacing=(h,)*3); v=v+np.array(lo); np.savez(k,v=v.astype('f4'),t=t)
    me=bpy.data.meshes.new('gob'+str(len(LISTE))); me.from_pydata(v.tolist(),[],t[:,::-1].tolist()); me.update(); me.shade_smooth(); o=marque(bpy.data.objects.new('gob_'+str(len(LISTE)),me)); bpy.context.collection.objects.link(o); me.materials.append(M[m]); s=o.modifiers.new('s','SMOOTH'); s.iterations=2; s.factor=.5; return o
def bruit(P,k,s=1.7): x,y,z=P; return (np.sin(x*k+s)*np.sin(y*k*1.13+s*2)*np.sin(z*k*.93+s*3)+.5*np.sin(x*k*2.3+1)*np.sin(y*k*2.1+s)*np.sin(z*k*2.7))
def oreille(P,s,L,dr,croc):
    a=np.array((s*.13,.0,.02)); b=np.array((s*(.13+L),.09,.02+dr)); d=b-a; n=np.linalg.norm(d); d/=n; q=[p-c for p,c in zip(P,a)]; t=sum(p*c for p,c in zip(q,d)); u=np.array((0,1.,0)); u-=d*(u@d); u/=np.linalg.norm(u); w=np.cross(d,u); y=sum(p*c for p,c in zip(q,u)); z=sum(p*c for p,c in zip(q,w)); k=np.clip(t/n,0,1)
    r=.105*np.sin(pi*np.clip(k*.86+.14,0,1))**.75*(1-.25*k)+.004; e=(np.sqrt((y/.32)**2+z**2)-r)*.32; e=np.maximum(e,np.maximum(-t-.03,t-n)); i=(np.sqrt(((y+.028)/.30)**2+z**2)-r*.72)*.30; e=smax(e,-np.maximum(i,.02-t),.008)
    for c in croc: e=smax(e,-(np.sqrt((t-c*n)**2+(z-r*1.02)**2)-.024),.006)
    return e
def tete(R,peau,o):
    nl,nd,el,ed,mj=R.uniform(.11,.23),R.uniform(-.10,.02),R.uniform(.20,.34),R.uniform(-.03,.15),R.uniform(.85,1.2); w=[(R.uniform(-.13,.13),R.uniform(-.10,.12)) for _ in range(5)]; cr=[R.uniform(.35,.8) for _ in range(R.randint(0,2))]; se=R.random()*9; sm=R.uniform(-.02,.03)
    E=[(s*.066,-.135,.045+R.uniform(-.008,.008),R.uniform(.040,.056)) for s in (-1,1)]
    def f(P):
        x,y,z=P; X=np.abs(x); d=smin(ell(P,(0,0,.03),(.165,.17,.155)),ell(P,(0,-.055,-.10),(.125*mj,.115,.085)),.05)
        d=smin(d,ell((X,y,z),(.085,-.11,-.03),(.062,.055,.045)),.035); d=smin(d,cap(P,(0,-.13,-.145),(0,-.165,-.16),.045,.03),.03)
        for (ex,ey,ez,er) in E: d=smax(d,-(np.sqrt((x-ex)**2+(y-ey-.0)**2+(z-ez)**2)-er*1.02),.012)
        for s,(ex,ey,ez,er) in zip((-1,1),E): d=smin(d,cap(P,(s*.018,-.165,ez+.045-sm*s),(s*.125,-.13,ez+.062+sm*s),.020,.017),.018); d=smin(d,cap(P,(ex-s*.04,-.17,ez-er-.006),(ex+s*.04,-.15,ez-er-.002),.011,.009),.014)
        nx=(0,-.155,.02); nm=(0,-.17-nl*.55,.015+nd*.1); nt=(0,-.17-nl,-.02+nd); n=smin(cap(P,nx,nm,.030,.036),cap(P,nm,nt,.038,.030),.03); n=smin(n,ell((X,y,z),(.026,-.15-nl*.92,-.022+nd),(.022,.024,.019)),.014); n=smax(n,-(np.sqrt((X-.020)**2+(y+.155+nl*.97)**2+(z+.043-nd)**2)-.0095),.006)
        n=n-.0025*np.sin(y*150)*np.exp(-((y+.19)/.05)**2); d=smin(d,n,.03)
        bz=-.093+.55*x*x*4*.4+sm*x*3; m=np.maximum(np.maximum(np.abs(z-bz)-.020*(1-(X/.11)**2).clip(.05),X-.108),y+.05); d=smax(d,-m,.010)
        d=smin(d,np.maximum(np.maximum(np.abs(z-bz+.030)-.010,X-.10),np.abs(d+.0)-.010),.012)
        for i in range(3): d=d+.0055*np.exp(-((z-.105-.021*i-.012*np.cos(x*22+i))/.0045)**2)*(y<-.05)
        d=d+.006*np.exp(-(((X-.118)-.10*(z+.02)**2*8)/.005)**2)*np.exp(-((z+.05)/.05)**2)*(y<-.05)
        for (a,b) in w: d=smin(d,np.sqrt((x-a)**2+(y+.150-.5*a*a*4)**2+(z-b)**2)-.013,.010)
        for s in (-1,1): d=smin(d,oreille(P,s,el,ed*(1 if s>0 else .6),cr if s>0 else []),.022)
        d=smin(d,cap(P,(0,.03,-.08),(0,.06,-.22),.062,.066),.03); return d+.0018*bruit(P,60,se)
    hx=.17+el; isoc(('tete',nl,nd,el,ed,mj,w,cr,se,sm,E),f,(-hx,-.45,-.24),(hx,.22,.26),.0085 if not WEB[0] else .0105,peau)
    for k,(ex,ey,ez,er) in enumerate(E):
        ball((ex,ey+.004,ez),er*.96,'goeil'); g=Vector((R.uniform(-.25,.25)*.5,-1,R.uniform(-.2,.15))).normalized(); c=Vector((ex,ey+.004,ez)); q=quat(g); cyl(c+g*er*.90,er*.42,er*.12,'giris',q,.002,24); cyl(c+g*er*.955,er*.18,er*.07,'black',q,.001,16); ball(c+g*er*.98+Vector((er*.14,0,er*.16)),er*.07,'white')
        # paupiere
        L=R.uniform(.25,.62); pr=[(er*1.06*math.sin(a),er*1.06*math.cos(a)) for a in np.linspace(.02,pi/2*L*1.35,7)]; pr=pr+[(max(.0005,r*.93),z*.93) for r,z in pr[::-1]]; lathe(pr,peau,c,(.55+R.uniform(-.1,.1),R.uniform(-.25,.25),0),28)
        for i in range(4): t=(i-1.5)*.35; tube([(ex+.045*t*1.6,-.158,ez+.060),(ex+.055*t*1.7,-.186,ez+.074+.004*i)],.0035,'gpoil')
    for i in range(9):
        x=-.085+.0212*i; bz=-.093+.88*x*x+sm*x*3; y=-.158+x*x*4.2
        if R.random()<.8: cyl((x,y-.002,bz+.009),.0085,.024,'gdent' if R.random()<.88 else 'gold',(pi+R.uniform(-.2,.2),R.uniform(-.2,.2),0),0,8,r2=.0035)
        if i%2 and R.random()<.8: cyl((x+.010,y,bz-.010),.0085,.026,'gdent',(R.uniform(-.2,.2),R.uniform(-.25,.25),0),0,8,r2=.003)
    if R.random()<.55: s=R.choice((-1,1)); torus((s*(.15+el*.55),.03,-.035+ed*.45),.024,.0045,'gold','y')
    if R.random()<.35: torus((0,-.158-nl,-.05+nd),.017,.0038,'gold','x')
    if o.get('barbe'):
        for i in range(46): x=R.uniform(-.09,.09); y=-.15+x*x*4; tube([(x,y,-.145),(x*1.1,y-.025,-.20-R.random()*.03),(x*.7+R.uniform(-.02,.02),y-.01,-.26-R.random()*.07)],.0055,'gpoil' if o['barbe']==1 else 'gblanc')
def coiffe(R,c):
    if c=='casque':
        lathe([(.001,.150),(.07,.140),(.13,.10),(.168,.03),(.178,-.02),(.215,-.035),(.215,-.046),(.172,-.036),(.160,.02),(.001,.13)],'casque',(0,.012,.07),(-.12,0,0),40); [tube([(q,.012+.17*math.cos(t),.075+.150*math.sin(t)) for t in np.linspace(.25,2.8,9)],.009,'casque') for q in (-.045,0,.045)]
        cyl((0,-.185,.135),.034,.045,'steel','y',.004); cyl((0,-.210,.135),.027,.010,'glow','y',0); torus((0,-.21,.135),.029,.005,'chrome','y'); box((0,-.165,.10),(.05,.03,.02),'gcuir',.004); tube([(.02,-.17,.16),(.09,-.05,.225),(.06,.12,.19)],.005,'black'); [tube([(s*.165,-.01,.04),(s*.145,-.06,-.08),(s*.05,-.12,-.175)],.006,'gcuir') for s in (-1,1)]
    elif c=='bonnet':
        lathe([(.001,.33),(.03,.30),(.08,.20),(.14,.09),(.172,.0),(.180,-.03),(.180,-.05),(.160,-.05),(.15,.0),(.001,.25)],'grouge',(0,.03,.09),(-.28,0,0),36); torus((0,.018,.055),.176,.024,'gblanc',(-.28,0,0)); ball((0,.125,.40),.035,'gblanc')
    elif c=='toque':
        cyl((0,.02,.16),.135,.13,'white',(-.12,0,0),.01); [ball((.075*math.cos(t),.03+.075*math.sin(t),.27),.075,'white') for t in np.arange(6)*pi/3]; ball((0,.03,.30),.09,'white')
    elif c=='soudeur':
        torus((0,.01,.09),.165,.012,'gcuir',(-.15,0,0)); box((0,-.13,.235),(.26,.03,.24),'dark',.03,(-.95,0,0)); box((0,-.165,.262),(.15,.02,.06),'green',.006,(-.95,0,0)); [cyl((s*.165,-.01,.09),.022,.02,'steel','x') for s in (-1,1)]
    elif c=='lunettes' or c=='meche':
        for i in range(26): a=R.uniform(-.9,.9); x=.07*a; tube([(x,.02,.17),(x*1.4,.05,.24+R.random()*.04),(x*1.9+R.uniform(-.03,.03),.11+R.random()*.05,.29+R.random()*.06)],.005,'gpoil' if c=='meche' else 'gorange')
        if c=='lunettes': torus((0,.0,.095),.168,.011,'gcuir',(.1,0,0)); [(torus((s*.055,-.165,.115),.040,.011,'brass',(pi/2-.35,0,0)),cyl((s*.055,-.163,.115),.036,.008,'verre',(pi/2-.35,0,0),0)) for s in (-1,1)]
    elif c=='marin':
        lathe([(.001,.10),(.17,.09),(.175,.07),(.14,.05),(.145,.0),(.135,.0),(.001,.02)],'white',(0,.02,.13),(-.1,0,0),40); torus((0,.02,.145),.143,.012,'gmarine',(-.1,0,0)); ball((0,.03,.245),.022,'red')
    elif c=='haut':
        lathe([(.001,.30),(.125,.30),(.115,.02),(.20,.0),(.20,-.012),(.10,-.01),(.001,.0)],'black',(0,.02,.15),(-.1,0,.0),40); torus((0,.016,.19),.121,.012,'grouge',(-.1,0,0))
def main_(R,p,d,peau,gant,ouverte=False):
    """main a quatre doigts au bout de l'avant-bras, direction d"""
    p,d=Vector(p),Vector(d).normalized(); e=Matrix.Translation(p)@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4(); m=gant or peau; Q=lambda x,y,z: tuple(e@Vector((x,y,z)))
    def f(P):
        x=cap(P,Q(0,0,-.03),Q(0,0,.03),.026,.033)
        for i in range(4):
            u=-.026+.0175*i; b=.045 if not ouverte else 0
            x=smin(x,cap(P,Q(u,0,.045),Q(u*1.25,-.012-b*.3,.080),.0115,.0105),.008); x=smin(x,cap(P,Q(u*1.25,-.012-b*.3,.080),Q(u*(1.0 if b else 1.5),-.02-b,.095 if b else .125),.0105,.0085),.004)
        x=smin(x,cap(P,Q(-.03,-.01,.01),Q(-.050,-.030,.050),.012,.010),.010); return x
    lo=[c-.16 for c in p]; hi=[c+.16 for c in p]; isoc(('main',tuple(p),tuple(d),ouverte),f,tuple(lo),tuple(hi),.0065 if not WEB[0] else .008,m)
    if not gant:
        for i in range(4): u=(-.026+.0175*i)*(1.0 if not ouverte else 1.5); b=.045 if not ouverte else 0; ball(Q(u,-.02-b-.004,.100 if b else .131),.0065,'gongle')
    else: torus(Q(0,0,-.035),.031,.007,m,quat(d))
def outil(t,p,d,R):
    p=Vector(p); d=Vector(d).normalized(); e=quat(d); up=Vector((0,0,1)); X=Euler(e).to_matrix()
    A=lambda x,y,z: p+X@Vector((x,y,z))
    if t=='marteau': cyl(A(0,-.03,.08),.012,.34,'wood',tuple((Vector(d).to_track_quat('Z','Y').to_euler())),.003,14); cyl(A(0,-.03,.25),.032,.11,'steel',tuple((X@Matrix.Rotation(pi/2,3,'X')).to_euler()),.006,16)
    elif t=='cle': cyl(A(0,-.03,.09),.013,.32,'chrome',e,.003,10); ring(A(0,-.03,.26),.042,.022,.02,'chrome',tuple((X@Matrix.Rotation(pi/2,3,'Y')).to_euler())); ring(A(0,-.03,-.07),.030,.016,.018,'chrome',tuple((X@Matrix.Rotation(pi/2,3,'Y')).to_euler()))
    elif t=='pioche': cyl(A(0,-.03,.12),.014,.52,'wood',e,.003,12); tube([A(0,-.23,.30),A(0,-.13,.36),A(0,-.03,.375),A(0,.07,.36),A(0,.17,.30)],.017,'steel'); ring(A(0,-.03,.37),.026,.010,.05,'iron',e)
    elif t=='pelle': cyl(A(0,-.03,.06),.013,.60,'wood',e,.003,12); q=box(A(0,-.03,.42),(.15,.02,.19),'steel',.02); q.rotation_euler=X.to_euler()
    elif t=='balai': cyl(A(0,-.03,.05),.012,.75,'wood',e,.003,12); q=box(A(0,-.03,.44),(.20,.05,.04),'wood',.008); q.rotation_euler=X.to_euler(); [tube([A(-.09+.0095*i,-.03+.012*((i*7)%3-1),.45),A(-.10+.0105*i,-.03+.02*((i*5)%3-1),.54)],.005,'croute') for i in range(20)]
    elif t=='burette': lathe([(.001,0),(.05,0),(.05,.07),(.02,.10),(.008,.12),(.004,.22),(.001,.22)],'copper',A(0,-.03,.05),e,24); torus(A(0,.02,.09),.03,.006,'copper',tuple((X@Matrix.Rotation(pi/2,3,'Y')).to_euler()))
    elif t=='chope': q=A(0,-.05,.05); lathe([(.045,-.06),(.055,-.06),(.055,.07),(.045,.07)],'verre',q,(0,0,0),20); cyl(q,.044,.10,'amber',n=20); [ball(q+Vector((.025*math.cos(i),.025*math.sin(i),.065)),.022,'mousse') for i in range(6)]
    elif t=='plan': q=box(A(0,-.05,.05),(.24,.012,.17),'bleute',.002,(-.5,0,0)); [box(A(-.07+.05*i,-.062,.05+.02*(i%2)),(.035,.004,.05),'white',0,(-.5,0,0)) for i in range(4)]
    elif t=='lampe': cyl(A(0,-.03,.06),.018,.12,'red',e,.004,16); cyl(A(0,-.03,.135),.03,.04,'chrome',e,.004,20); cyl(A(0,-.03,.158),.025,.008,'glow',e,0,16)
    elif t=='pinceau': cyl(A(0,-.02,.08),.010,.22,'wood',e,.002,10); box(A(0,-.02,.205),(.05,.018,.05),'steel',.003,e); box(A(0,-.02,.25),(.048,.016,.05),'red',.004,e)
    elif t=='fer': cyl(A(0,-.02,.04),.016,.10,'enam',e,.004,14); cyl(A(0,-.02,.15),.005,.14,'copper',e,0,8); ball(A(0,-.02,.225),.011,'coeur')
    elif t=='chapelet':
        for i in range(5): s_=ball(A(0,-.03,.0)+Vector((0,-.01*i,-.045-.075*i)),.026,'peau',s=(1,1,1.6))
    elif t=='sifflet': cyl(A(0,-.02,.05),.02,.03,'red','x',.004,16)
    elif t=='chiffon': box(A(0,-.04,.05),(.13,.03,.10),'grayure',.012,(.4,.2,0))
POSES=dict(debout=dict(g=((-.075,0,.27),(-.095,-.015,.14),(-.10,0,.0)),d=((.075,0,.27),(.095,-.02,.14),(.10,-.02,.0)),bg=((-.155,.01,.50),(-.235,.02,.37),(-.215,-.09,.27)),bd=((.155,.01,.50),(.235,-.01,.37),(.215,-.15,.36))),
 travail=dict(g=((-.075,0,.26),(-.12,-.05,.14),(-.12,.02,.0)),d=((.075,0,.26),(.12,-.06,.15),(.13,-.09,.0)),bg=((-.155,.0,.49),(-.22,-.10,.40),(-.10,-.23,.40)),bd=((.155,.0,.50),(.24,-.04,.44),(.19,-.17,.52))),
 assis=dict(g=((-.075,0,.25),(-.09,-.17,.24),(-.09,-.18,.05)),d=((.075,0,.25),(.095,-.17,.25),(.11,-.19,.05)),bg=((-.155,.01,.49),(-.22,-.05,.37),(-.11,-.20,.35)),bd=((.155,.01,.49),(.235,-.05,.38),(.17,-.19,.42))),
 salut=dict(g=((-.075,0,.27),(-.095,-.015,.14),(-.10,0,.0)),d=((.075,0,.27),(.095,-.02,.14),(.12,.0,.0)),bg=((-.155,.01,.50),(-.24,.0,.38),(-.14,-.06,.31)),bd=((.155,.01,.51),(.265,-.02,.56),(.30,-.06,.70))),
 pousse=dict(g=((-.075,.0,.26),(-.085,-.07,.14),(-.09,.02,.0)),d=((.075,.0,.26),(.085,.03,.14),(.09,.16,.01)),bg=((-.15,-.03,.49),(-.20,-.14,.42),(-.13,-.26,.44)),bd=((.15,-.03,.49),(.20,-.14,.42),(.13,-.26,.44))),
 course=dict(g=((-.07,0,.27),(-.075,-.12,.17),(-.075,-.05,.05)),d=((.07,0,.27),(.075,.04,.15),(.075,.17,.10)),bg=((-.15,0,.50),(-.21,.09,.40),(-.17,.0,.33)),bd=((.15,0,.50),(.21,-.08,.42),(.14,-.16,.52))),
 couche=dict(g=((-.075,0,.27),(-.09,-.03,.14),(-.09,0,.0)),d=((.075,0,.27),(.09,-.03,.14),(.10,0,.0)),bg=((-.155,.01,.50),(-.19,-.09,.42),(-.05,-.15,.41)),bd=((.155,.01,.50),(.19,-.09,.42),(.04,-.16,.38))))
def corps(R,pose,peau,hab,che,gant,ventre,o):
    K=POSES[pose]; h=.0095 if not WEB[0] else .0125; vb=ventre; se=R.random()*9
    tors=lambda P: smin(ell(P,(0,-.02,.35),(.135+.03*vb,.115+.05*vb,.155)),ell(P,(0,.015,.485),(.135,.10,.10)),.07)
    def chem(P):
        d=ell(P,(0,.015,.485),(.142,.105,.115))
        for k in ('bg','bd'):
            if k=='bg': a,b,c=K[k]; d=smin(d,cap(P,a,b,.052,.047),.035)
        d=smin(d,cap(P,(0,.03,.55),(0,.02,.60),.068,.064),.02); return d+.0028*bruit(P,46,se)
    def salo(P):
        x,y,z=P; d=tors(P)-.012; d=np.maximum(d,z-.455+.10*(y>0)); 
        for k in ('g','d'): a,b,c=K[k]; c2=tuple(np.array(b)+(np.array(c)-np.array(b))*.62); q=smin(cap(P,a,b,.072,.058),cap(P,b,c2,.057,.054),.02); r=np.sqrt(sum((p-w)**2 for p,w in zip(P,c2)))-.060; d=smin(d,smin(q,r,.012),.035)
        return d+.0042*bruit(P,38,se+2)+.002*np.sin(z*130+3*x*20)*np.exp(-((z-.10)/.07)**2)
    g=.30; tg('gco',(0,0,0),(1,0,0),o['ph']); isoc(('chem',pose,se),chem,(-.33,-.32,.28),(.22,.20,.67),h,che); isoc(('salo',pose,vb,se),salo,(-.26,-.36,.0),(.26,.30,.50),h,hab)
    # avant-bras gauche et main
    a,b,c=K['bg']; d=Vector(c)-Vector(b); isoc(('av',b,c),lambda P:smin(cap(P,b,c,.034,.026),np.sqrt(sum((p-w)**2 for p,w in zip(P,b)))-.036,.01),tuple(min(p,q)-.05 for p,q in zip(b,c)),tuple(max(p,q)+.05 for p,q in zip(b,c)),h*.8,peau); torus(Vector(b)+d*.12,.044,.010,che,quat(d)); main_(R,Vector(c)+d.normalized()*.02,d,peau,gant,pose in('salut',))
    # bottes
    for k in ('g','d'):
        a,b,c=K[k]; c=Vector(c); v=(c-Vector(b)).normalized(); f=Vector((.0+(.25 if k=='d' else -.25),-1,0)).normalized() if pose!='course' else Vector((0,-1,-.4 if k=='d' else .15)).normalized()
        t=c+Vector((0,0,.035)); bt=t+f*.115
        def bot(P): return smin(cap(P,tuple(t+Vector((0,0,.055))),tuple(t),.050,.044),smin(cap(P,tuple(t),tuple(bt),.040,.046),np.sqrt(sum((p-w)**2 for p,w in zip(P,tuple(bt+f*.01))))-.048,.02),.02)+.0016*bruit(P,75,3)
        isoc(('bot',tuple(t),tuple(bt)),lambda P:np.maximum(bot(P),-(P[2]-c.z-.012)) if pose!='course' else bot(P),tuple(min(p,q)-.08 for p,q in zip(t,bt)),tuple(max(p,q)+.11 for p,q in zip(t,bt)),h,'gcuir')
        if pose!='course':
            m_=(t+bt)/2; az=math.atan2(f.y,f.x)+pi/2; box((m_.x,m_.y,c.z+.009),(.092,.215,.018),'gsemelle',.006,(0,0,az)); [box((m_.x+f.x*(-.09+.03*i),m_.y+f.y*(-.09+.03*i),c.z+.004),(.096,.012,.010),'gsemelle',0,(0,0,az)) for i in range(7)]
            for i in range(4): q=t+f*(.045+.022*i)+Vector((0,0,.040-.004*i)); w=Vector((-f.y,f.x,0)); tube([q-w*.028,q+Vector((0,0,.008)),q+w*.028+f*.012],.0042,'string')
            ball(bt+f*.022+Vector((0,0,.004)),.040,'steel',s=(1,1,.82))
        torus(t+Vector((0,0,.095)),.050,.009,'gcuir')
    # bavette, bretelles, poche, ceinture
    fy=-.02-(.115+.05*vb)-.012
    box((0,-.100-.01*vb,.475),(.155,.016,.115),hab,.012,(-.22,0,0)); box((0,-.116-.01*vb,.470),(.085,.012,.060),hab,.006,(-.22,0,0)); tube([(-.040,-.124-.01*vb,.492),(.040,-.124-.01*vb,.492)],.0025,'string'); cyl((.018,-.128-.01*vb,.505),.005,.09,'enam','z',0,8); cyl((.030,-.128-.01*vb,.500),.0045,.08,'blue','z',0,8)
    for s in (-1,1): tube([(s*.062,-.098-.01*vb,.525),(s*.082,-.05,.590),(s*.075,.05,.595),(s*.035,.118,.50),(s*.02,.122,.40)],.013,hab); cyl((s*.062,-.112-.01*vb,.520),.014,.010,'gold','y',.002,16)
    rx,ry=.140+.03*vb,.122+.05*vb; tube([((rx+.006)*math.cos(t),-.015+(ry+.006)*math.sin(t),.300+.008*math.sin(t)) for t in np.linspace(0,2*pi,25)[:-1]],.013,'gcuir',cyc=True); box((0,-.022-ry,.292),(.045,.014,.036),'gold',.005)
    for t,w in ((-.55,'sac'),(-2.5,'sac'),(-.15,'t1'),(-2.95,'t2'),(.7,'t3')):
        x,y=(rx+.026)*math.cos(t),-.015+(ry+.026)*math.sin(t); z=t+pi/2
        if w=='sac': box((x,y,.262),(.060,.034,.066),'gcuir',.010,(0,0,z)); box((x*1.03,y*1.03,.282),(.064,.036,.026),'gcuir',.008,(0,0,z)); ball((x*1.10,y*1.10,.276),.006,'gold')
        elif w=='t1': cyl((x,y,.235),.008,.13,'enam',bev=.002,n=10); cyl((x,y,.150),.004,.06,'chrome',n=8)
        elif w=='t2': cyl((x,y,.230),.008,.14,'wood',n=10); cyl((x,y,.300),.018,.055,'steel','y',.003,12)
        else: torus((x,y,.245),.032,.007,'string','x'); torus((x,y,.240),.026,.007,'string','x')
    # pieces cousues
    for i in range(2): x=R.uniform(-.05,.05); box((x,fy+.030*abs(x)*8-.002,.36-.05*i),(.045,.008,.04),R.choice(('grouge','gkaki','gcuir')),.003,(0,R.uniform(-.3,.3),0))
    if o.get('echarpe'): torus((0,.02,.585),.075,.022,o['echarpe']); tube([(.04,-.06,.58),(.06,-.115,.52),(.055,-.125,.42)],.016,o['echarpe'])
    if o.get('sac'): box((0,.165,.47),(.19,.11,.22),'gcuir',.03); box((0,.175,.585),(.20,.12,.04),'gcuir',.015); cyl((0,.165,.625),.035,.21,'grouge','x',.01); [box((s*.055,.224,.45),(.02,.008,.12),'croute',.002) for s in (-1,1)]
    tg()
def bras_droit(R,pose,peau,che,gant,ou,kind,o):
    a,b,c=K_=POSES[pose]['bd']; d=Vector(c)-Vector(b); h=.0095 if not WEB[0] else .0125; tg(kind,a,(1,0,0),o['ph'])
    isoc(('brd',a,b),lambda P:smin(cap(P,a,b,.053,.047),np.sqrt(sum((p-w)**2 for p,w in zip(P,a)))-.056,.01)+.0025*bruit(P,46,4),tuple(min(p,q)-.07 for p,q in zip(a,b)),tuple(max(p,q)+.07 for p,q in zip(a,b)),h,che)
    isoc(('av',b,c),lambda P:smin(cap(P,b,c,.034,.026),np.sqrt(sum((p-w)**2 for p,w in zip(P,b)))-.036,.01),tuple(min(p,q)-.05 for p,q in zip(b,c)),tuple(max(p,q)+.05 for p,q in zip(b,c)),h*.8,peau); torus(Vector(b)+d*.12,.044,.010,che,quat(d)); q=Vector(c)+d.normalized()*.02; main_(R,q,d,peau,gant,pose=='salut' and not ou)
    if ou: outil(ou,q+d.normalized()*.03,(d.normalized()+Vector((0,-.1,.5))) if ou in('marteau','cle','pioche','burette','pinceau') else (Vector((0,-.45,-1)) if ou in ('balai','pelle') else Vector((0,0,1)) if ou in('chope','plan','chapelet') else d),R)
    tg()
def gobelin(p,s=.17,rz=0,seed=1,pose='debout',ou=None,coif=None,act=0,hab=None,che=None,dit='',rot=None,**o):
    """act : geste du bras droit (0 repos, 1 frappe, 2 salue, 3 frotte, 4 tourne)"""
    R=random.Random(seed*7+3); peau='gpeau%d'%(seed%5); hab=hab or R.choice(('gbleu','grouge','gkaki','gorange','gviolet','gmarine')); che=che or R.choice(('gblanc','grayure','grouge','gkaki')); gant=R.choice((None,None,'gcuir','gkaki')); o['ph']=round(R.random()*6.28,3)
    old=TAG[0]; a_=len(LISTE); SC[0]*=s
    corps(R,pose,peau,hab,che,gant,R.uniform(0,1),o); bras_droit(R,pose,peau,che,gant,ou,'gb%d'%act,o)
    b_=len(LISTE); tg('gte',(0,.02,-.17),(0,0,1),o['ph']); o.setdefault('barbe',R.choice((0,0,0,1,2))); tete(R,peau,o); coiffe(R,coif or R.choice(('casque','casque','bonnet','lunettes','meche','soudeur'))); tg()
    hd=Matrix.Translation((0,-.035,.735))@Euler((o.get('nez',0)*1.,0,R.uniform(-.3,.3)*(0 if 'tourne' in o else 1)+o.get('tourne',0))).to_matrix().to_4x4()@Matrix.Scale(1.12,4)
    T=Matrix.Translation(p)@(Euler(rot) if rot else Euler((0,0,rz))).to_matrix().to_4x4()@Matrix.Scale(s,4)
    for i_,q in enumerate(LISTE[a_:]):
        m=T@hd if i_+a_>=b_ else T; q.matrix_basis=m@q.matrix_basis
        if 'a' in q: q['pv']=tuple(m@Vector(q['pv'])); q['ax']=tuple((m.to_3x3()@Vector(q['ax'])).normalized())
    SC[0]/=s; TAG[0]=old; c=T@Vector((0,0,.55)); GOBS.append((tuple(round(v,3) for v in c),round(s*.55,3),dit))
if __name__=='__main__':
    reset(); 
    from div import clair
    pork(); mat('casque',(.95,.55,.02),0,.25,coat=.8); mat('mousse',(.95,.90,.78),0,.7); mat('bleute',(.10,.30,.42),0,.3); mat('coeur',(1,.3,.02),0,.4,emit=5); mat('peau',(.86,.42,.36),0,.35); clair('verre',(.97,.98,.96),.35); mats_gob(); WEB[0]=len(sys.argv)>2
    L=[('debout','plan','casque',0),('travail','marteau','casque',1),('salut',None,'bonnet',2),('assis','chope','lunettes',0),('course',None,'meche',0),('travail','pioche','soudeur',1),('pousse',None,'marin',0),('debout','balai','toque',3)]
    for i,(a,b,c,d) in enumerate(L): gobelin(((i%4-1.5)*.82,-(i//4)*1.1,0),1,.25*math.sin(i*2),i+1,a,b,c,d)
    box((0,0,-.03),(9,9,.06),'ivory',0); SOL[0]=-.02; studio((0,-.5,.42),5.6,-88,16,70); render(sys.argv[1],1600,1100,24); print(sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
