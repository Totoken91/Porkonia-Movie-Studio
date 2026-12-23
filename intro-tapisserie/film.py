"""film.py : la tapisserie, scene par scene."""
from prop import *
from gens import _pg,LineString
from prop import palmette,joints,touffe
from temps import P,FIN
from scipy.interpolate import PchipInterpolator
def ea(x): x=min(max(x,0),1); return x*x*(3-2*x)
def pr(t,a,b): return min(max((t-a)/(b-a),0),1)
def lerp(a,b,u): return a+(b-a)*u
def bou(u): u=min(max(u,0),1); return 1+2.2*(u-1)**3+1.2*(u-1)**2            # pousse avec un petit rebond
def cloche(u,a=.12,b=.12): return ea(u/a)*ea((1-u)/b)                       # nait et meurt en douceur
def mini(d,x,y,s,fn,rot=0):
    if s>.06: d.push(x,y,rot,s); fn(); d.pop()
G=424; TY=80; TH=25
class Scene:
    def __init__(s,x0,x1): s.x0,s.x1=x0,x1; s.L=[]; S.append(s)
    def st(s,fn,sew=None,spread=.75): s.L.append(['st',fn,sew,spread,None]); return s
    def dy(s,fn,sew=None,spread=.7): s.L.append(['dy',fn,sew,spread,None]); return s
S=[]
def frame_list(t,view):
    tq=math.floor(t*12+1e-6)/12; out=[]
    for sc in S:
        if sc.x1<view[0]-160 or sc.x0>view[2]+160: continue
        for L in sc.L:
            p=1 if L[2] is None else pr(t,L[2][0],L[2][0]+L[2][1])
            if p<=0: continue
            if L[0]=='st':
                if L[4] is None: d=DL(); L[1](d); L[4]=(d,d.arr())
                d,a=L[4]
                if p>=1:
                    if sc.x1-sc.x0>1200: out.append(d.arr(view))
                    else: out.append(a)
                else:
                    e=DL(); e.e=[(h.copy(),q) for h,q in d.e]; e.sew(0,p,L[3]); out.append(e.arr(view))
            else:
                d=DL(); d.rng=np.random.default_rng(int(tq*12)); L[1](d,tq); 
                if p<1: d.sew(0,p,L[3])
                out.append(d.arr(view))
    return np.concatenate([o for o in out if len(o)]) if out else np.zeros(0,np.float32)
Q={}
def q(i,war=False):
    if (i,war) not in Q: Q[(i,war)]=quidam(i,war)
    return Q[(i,war)]
def titre(txt,x,t0,dur=1.6,y=TY,h=TH,col='nuit',w=3.1,anchor='m',cols=None):
    return lambda d:text(d,txt,x,y,h,col,w,anchor,cols=cols),(t0,dur)
# ================================================================= bordures (tout du long)
XMAX=17000; JOXX=14066
MORTS=(3150,3720)
for a in range(-826,XMAX,826):
    sc=Scene(a,a+826); sc.st(lambda d,a=a:bordure(d,a,a+826,6,62,1,skip=lambda x:abs(x-7484)<55 or abs(x-6850)<40 or abs(x-JOXX)<85)); sc.st(lambda d,a=a:bordure(d,a,a+826,438,494,2,skip=lambda x:MORTS[0]<x<MORTS[1]))
# ================================================================= 0. le titre
TX,TYY,THH=92,176,128
_ts=DL(); text(_ts,'PORKONIA',TX,TYY,THH,'bordeaux',8.2,sp=.2); _TS=[(h,q_) for h,q_ in _ts.e]
_len=np.array([np.hypot(*np.diff(q_,axis=0).T).sum() for h,q_ in _TS]); _cum=np.r_[0,np.cumsum(_len)]
T0A,T0B=.5,5.2
def tip(L):
    L=min(max(L,0),_cum[-1]-1e-3); i=int(np.searchsorted(_cum,L,'right')-1); p=_TS[i][1]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return np.array([np.interp(L-_cum[i],s,p[:,k]) for k in(0,1)]),i
def titleL(t): u=pr(t,T0A,T0B); return _cum[-1]*(u**1.55)
def s0(d,t_):
    t=s0.t; L=titleL(t)
    for i,(h,q_) in enumerate(_TS):
        if L<=_cum[i]: break
        h=h.copy(); h[9]=min((L-_cum[i])/_len[i],1); d.e.append((h,q_))
def aiguille(d,p,ph,prev,ang=-.95,L=74,col='bordeaux',thr=8.2,lift=16,slack=1.0):
    """ph 0..1 : cycle du point ; l'aiguille pique en p, ressort, tire le fil."""
    z=math.sin(math.pi*ph)**.8*lift; u=np.array([math.cos(ang),math.sin(ang)]); tipp=np.array(p)+u*z*.7+[0,-z*.35]; e=tipp+u*L; n=np.array([-u[1],u[0]])
    sh=np.array([.62,.66])*(2+z*.55)
    d.shadow([tipp+sh,e+sh*1.7],3.4,.42)
    m=e+u*18+n*8; mid=(m+prev)/2+np.array([26,34])*slack+n*10; c=cr([prev,(prev+mid)/2+[0,14*slack],mid,m,e-u*4],n=12)
    d.shadow(c+[5,7],thr*.8,.34); d.loose(c,col,thr*.62)
    w=1.9; b=np.vstack([[tipp],tipp+u*L*.18+n*w*.8,tipp+u*L*.8+n*w,e+n*w*.7,e+u*3.4,e-n*w*.7,tipp+u*L*.8-n*w,tipp+u*L*.18-n*w*.8]); d.metal(b,(.62,.63,.66),tuple(tipp),ang,w*1.05); d.line([e-u*8,e-u*2.4],'encre',1.1)
sc=Scene(-300,900)
sc.st(lambda d:(ground(d,-300,900,G,3),arbre(d,30,G,150,1),arbre(d,884,G,104,5,('vert','garance','sauge'))),(3.2,2.2),.85)
sc.dy(s0)
def s0b(d,t):
    x=330+t*16; pig(d,x,G,1.25,ph=t*7,crown=True); 
    for i in range(4): pig(d,x-96-62*i,G,.72,ph=t*8+i)
sc.dy(s0b,(3.6,1.8))
# ================================================================= 1. personne ne sait ou s'asseoir
A0=960
sc=Scene(900,1560); sc.st(lambda d:ground(d,900,1560,G,7)); sc.st(*titre("ICI NUL NE SAIT OÙ S'ASSEOIR",A0+300,P['commencement'][0]-.2,2.0))
def s1(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph)
    person(d,A0+38,G,q(1),1.10,near=(34,-104+3*o(1.7)),far=(-40,-96),nk='open',fk='grip',hold_far=lambda d,h,a:assiette(d,h[0]-6,h[1]-14,19,em=1),eye=(o(2.2),0),tilt=.05*o(2.2),brow=1,mouth='line')
    person(d,A0+140,G,q(9),1.08,flip=True,near=(34,-150+4*o(.9)),far=(-26,-70),nk='point',eye=(-o(1.9),0),tilt=.06*o(1.9))
    px=A0+262+max(0,t-6.0)*46; pig(d,px,G,1.12,ph=8*max(0,t-6))          # il s'assoit sur un cochon qui s'en va
    k=ea(pr(t,5.6,6.1)); f=ea(pr(t,6.85,7.4)); hip=(0,-80+24*k+f*42); person(d,A0+240,G,q(14),1.1,hip=(-6*k,hip[1]),nf=(16+20*f,0),ff=(-2+14*f,0),lean=-.12*k-.35*f,near=(38,-96+30*f),far=(-40,-74+40*f),nk='open',fk='open',mouth='open' if f>.4 else 'line',eye=(1,1))
    person(d,A0+398,G,q(22),1.1,near=(34,-88+3*o(1.4)),far=(-30,-96),hold_near=lambda d,h,a:chope(d,h[0]+4,h[1]+14,.8),nk='grip',eye=(o(2.6,1),0),tilt=.07*o(2.6,1),brow=1)
    person(d,A0+505,G,q(31),1.05,flip=True,near=(30,-118),far=(-34,-130+5*o(1.1)),fk='open',nk='open',mouth='open' if o(1.2)>0 else 'line')
sc.dy(s1,(4.3,1.7))
# ================================================================= 2. les escaliers
B0=1600; ST=[(B0+i*84,G-i*29) for i in range(7)]
def stairs(d):
    ground(d,1560,2330,G,9)
    for i,(x,y) in enumerate(ST[1:]):
        c_=['paille','sauge','or_','ciel','brique','creme'][i%6]; b_=rect(x-42,y,84,G-y+4); d.fill(b_,c_,pi/2,2.1,-1); joints(d,x-42,y+9,84,G-y-5,{'paille':'cuivre','sauge':'olive','or_':'cuivre','ciel':'bleu','brique':'garance','creme':'gris'}[c_],13.5,21,1.05,ox=i); d.line(close(b_),'encre',2.3); d.shape(rect(x-46,y-1,91,9.6),'creme' if c_!='creme' else 'paille',0,'encre',2,1.7,-1)
    tour(d,B0+7*84-4,G,86,236,'or_','garance',3)
sc=Scene(1560,2330); sc.st(stairs,(7.0,1.8)); sc.st(*titre("ICI ON MANGE DEBOUT",B0+210,P['debout'][0]-.1,1.7))
def s2(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph); K=.92
    person(d,*ST[0],q(41),K,near=(32,-120+18*max(0,o(1.1))),nk='fist',hold_near=lambda d,h,a:jambon(d,h[0]+12,h[1]-8,.8,-.6),mouth='open' if o(1.1)>0 else 'line')
    # celui qui coupe est trois marches plus haut
    person(d,ST[1][0],ST[1][1],q(43),K,near=(40,-126),far=(-20,-100),nk='open',hold_far=lambda d,h,a:assiette(d,h[0]-4,h[1]-12,17),eye=(1,-1.4),tilt=-.12)
    s=6*o(.32) ; u=o(1.3)*.5+.5                                          # on se bat pour une marche
    person(d,ST[2][0]+16+s,ST[2][1],q(47),K,near=(44,-116),far=(40,-100),nk='open',fk='open',lean=.24,mouth='open',brow=-2.4,ff=(-24,0),nf=(6,0))
    person(d,ST[3][0]+14+s,ST[3][1],q(52),K,flip=True,near=(46,-104),far=(42,-90),nk='open',fk='open',lean=.2,mouth='open',brow=-2.4,ff=(-22,0),nf=(6,0))
    person(d,ST[4][0]+2,ST[4][1],q(57),K,flip=True,near=(30,-116+14*max(0,o(1.4,2))),nk='grip',hold_near=lambda d,h,a:chope(d,h[0]+4,h[1]+13,.72,tilt=.3*max(0,o(1.4,2))),mouth='open' if o(1.4,2)>0 else 'line')
    person(d,ST[5][0]+22,ST[5][1],q(63),K,flip=True,near=(34,-92),far=(20,-88),nk='open',na=-.1,fk='open',lean=.04,hold_near=lambda d,h,a:(roti(d,h[0]+12,h[1]-6,.62),fumee(d,h[0]+10,h[1]-32,34,t*4,w=2.6,amp=4)))
sc.dy(s2,(7.6,1.8))
# ================================================================= 3. les douze guerres
W0=2340
sc=Scene(2330,3700); sc.st(lambda d:(ground(d,2330,3700,G-31,12,('olive','sauge'),h=40),ground(d,2330,3700,G,11,('sauge','olive','or_'))),(11.6,1.6)); sc.st(*titre("ICI DOUZE GUERRES",W0+330,P['guerres'][0]-.1,1.4)); sc.st(*titre("ICI LES MORTS SE RELÈVENT",3430,P['morts'][0]+.5,1.9,col='bordeaux'))
def cav(d,x,y,i,t,flip=False,wp='fork',an=-.10):
    ph=t*13+i*1.9; lk=q(200+i,True)
    def rider(d,b):
        y0=-52+b; d.shape(cr([(-24,y0-6),(0,y0-3),(20,y0-7),(16,y0+7),(-20,y0+8)],True,4),'garance',0,'encre',1.6,1.6,-1)
        person(d,0,y0+30,lk,.86,hip=(0,-40),noleg=True,near=(46,-86+3*math.sin(ph)),far=(24,-60),nk='grip',lean=.16,mouth='open',brow=-2,hold_near=lambda d,h,a:fork(d,h,an+.05*math.sin(ph),112 if an>-.3 else 104,'or_',46 if an>-.3 else 34,4) if wp=='fork' else louche(d,h,an+.12*math.sin(ph),96,34),
               hold_far=None)
        jambe(d,(1,y0-8),(10,y0+42),lk['hose'],None,'encre',.72,.80,1.0,lk.get('bands')); d.line([(3,y0+36),(3,y0-4)],'brun',2.4); d.line(cr([(1,y0+44.6),(10,y0+46),(20,y0+44.6)],n=4),'or_',2.6)
    pig(d,x,y,1.22,flip,ph,['rose','brique','rosef','sauge'][i%4],1.0,rider=rider)
def s3(d,t):
    k=t-12.2; av=185*(1-math.exp(-max(k,0)*46/185)) if k>0 else k*46
    for i,(x,y,w_,an) in sorted(enumerate(((2380,G-31,'fork',-1.02),(2490,G,'fork',-.98),(2614,G-29,'lou',-1.05),(2728,G,'fork',-.12))),key=lambda z:z[1][1]): cav(d,x+av,y,i,t,wp=w_,an=an)
    # projectiles : lances par un cavalier, recus par un bouclier (et retour) ; les deux bouts du vol sont caches derriere les corps
    r=np.random.default_rng(5)
    for i in range(15):
        a=r.uniform(0,1.9); jy=r.uniform(-14,22); u=((max(k,0)*.62+a)%1.9)/1.15; dr=1 if i%2==0 else -1
        if u>=1: continue
        xa=(2380,2490,2614,2728)[i%4]+av+6; xb=3010+(i*3%5)*50; w=u if dr>0 else 1-u; x=lerp(xa,xb,w); y=G-86-(212+jy)*math.sin(pi*u)**.9; an=dr*(-.75+1.6*u); z=cloche(u,.10,.10)
        def pj(i=i,dr=dr):
            if i%3==0: jambon(d,0,0,.72,0)
            elif i%3==1: d.line([(-17,0),(17,0)],'encre',9); d.line([(-17,0),(17,0)],'brique',6.2,L=5)
            else: fork(d,(0,0),0 if dr>0 else pi,35,'or_',20,5)
        mini(d,x,y,z,pj,an+(t*5 if i%3==0 else 0))
    # mur d'assiettes en face
    for i in (1,3,0,2,4):
        x=3010+i*50; j=3*math.sin(t*16+i*2.1); an=(.04 if i==0 else -1.50+.03*math.sin(t*16+i) if i%2==0 else -1.28); person(d,x+j*.4,G-(29 if i%2 else 0),q(300+i,True),1.0,flip=True,near=(20,-96),far=(42,-90+j) if i==0 else (13,-122+j) if i%2==0 else (30,-122+j),fk='grip',lean=.08,brow=-2,mouth='open' if (int(t*6)+i)%3 else 'line',hold_far=(lambda d,h,a,an=an:louche(d,h,an,86,46)) if i%2 else (lambda d,h,a,an=an:fork(d,h,an,96,'or_',46,4)),front2=lambda d,B,i=i:assiette(d,B(9,-27)[0],B(9,-27)[1],29,['creme','paille','ciel'][i%3],['garance','bordeaux','nuit'][i%3],em=1))
sc.dy(s3,(12.0,1.3))
def mort(d,x,i,t):
    """gisant dans la bordure du bas ; se releve a t>t0."""
    t0=P['morts'][0]+.9+.13*((i*5)%9); u=ea(pr(t,t0,t0+.8)); lk=q(400+i); y=491
    s=.62+.38*u; yy=lerp(y,G,u); rot=-pi/2*(1-u); d.push(x,yy,rot*(1 if i%2 else -1),1)
    w=math.sin(t*9+i)*3*(1-pr(t,t0+1.2,t0+2)); person(d,0,-4*(1-u),lk,s*.98,near=(30+6*u,-60-62*u+w),far=(-34,-64-30*u),nk='open',fk='open',mouth='line' if u<.3 else ('open' if i%2 else 'line'),blink=u<.4,eye=(math.sin(t*4+i),0),brow=1.4*u,flip=bool(i%2)); d.pop()
def s3m(d,t):
    for i in range(9): mort(d,3440+(i-4)*52,i,t)
sc.dy(s3m,(12.6,1.0))
# ================================================================= 4. Douzi, la salle, la table
D0=3760; TBL=332                                                     # hauteur du plateau
TX0,TX1=4392,6010; TT0,TT1=P['table'][0]-.15,P['table'][0]+2.35
PLX=4398+1.24*(52+70)
def texte_table(t): return PLX+(TX1-PLX)*ea(pr(t,TT0,TT1))**1.1
_tg=np.linspace(TT0,TT1,700); _xg=np.array([texte_table(z) for z in _tg])
def quand(x): return float(np.interp(x,_xg,_tg))                       # l'instant ou la table atteint x
sc=Scene(3700,6180); sc.st(lambda d:ground(d,3700,6180,G,13,('or_','brique','olive','sauge')),(20.0,1.8))
sc.st(lambda d:(arche(d,3850,4240,142,G,'or_','garance'),tour(d,3806,G,46,236,'sauge','bordeaux',3),tour(d,4284,G,46,236,'sauge','bordeaux',3)),(20.6,1.5))
sc.st(*titre("ICI SOFIANE DOUZI",4045,P['douzi'][0]-.1,1.3,col='bordeaux')); sc.st(*titre("RALLONGE LA TABLE",4700,P['table'][0]-.1,1.2,col='bordeaux'))
def s4(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph)
    n=lerp(8,28.6,ea(pr(t,23.4,26.7)))                              # la salle se remplit : chacun se coud a sa place
    r=np.random.default_rng(8)
    pos=[(3880+(i%7)*50+(24 if (i//7)%2 else 0),G-126+(i//7)*42) for i in range(28)]
    for i in sorted(range(28),key=lambda k:k//7):
        rk=(3-i//7)*7+(i*3)%7; v=1 if rk<8 else pr(n,rk-2.6,rk+.6)
        if v>0: x,y=pos[i]; i0=d.mark(); person(d,x+1.6*o(.5+.07*i,i),y+max(0,o(.4,i*2))*3,q(500+i),.80,flip=bool(i%2),near=(15,-196+5*o(.6,i)) if i%5==2 else (30,-86) if i%3==0 else None,nk='open' if i%5==2 else 'fist',na=-pi/2+.2*o(.6,i) if i%5==2 else None,mouth='open' if (int(t*5)+i)%4==0 else 'line',eye=(o(1.7,i),0),noleg=i<14); d.sew(i0,v,.6)
    # on lui conseille de fermer la porte ; puis il regarde la table, sans voix
    vt=ea(pr(t,29.2,29.8))
    person(d,4300,G,q(31),1.02,flip=True,near=(lerp(48,30,vt),lerp(-118+4*o(.45),-74,vt)),nk='point' if vt<.5 else 'lache',far=(-30,-80),mouth='open' if o(.5)>0 and t<29.2 else 'line',eye=(lerp(-1,-1.6,vt),0),brow=1.6*vt)
def s4b(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph)
    k=ea(pr(t,TT0-.55,TT0-.05)); xe=texte_table(t); 
    # planche qu'il porte, puis la table qui file
    lean=.10*k
    person(d,4398,G,LOOK['douzi'],1.24,near=(52,lerp(-86+3*o(1.4),-(G-TBL)/1.24+.6,k)),far=(36,-92),nk='grip',fk='grip',lean=lean,nf=(16+8*k,0),ff=(-14-6*k,0),mouth='smile' if t>29.6 else 'line',eye=(1,0),
           hold_near=None if t>=TT0 else lambda d,h,a:(d.shape(rect(h[0]-52,h[1]-6,122,11),'or_',0,'encre',2,1.9,16)))
sc.dy(s4,(21.4,1.4)); 
def guests(d,t):
    xe=texte_table(t); i=0; x=4520
    while x<xe-30 and x<TX1-40:
        ta=max(quand(x+30),TT0+.42); u=ea(pr(t,ta,ta+.55)); i0=d.mark(); lk=q(600+i); ph=t*2*pi/(1.1+.13*(i%5))+i*1.7; m=i%4
        up=max(0,math.sin(ph))
        person(d,x,TBL+58+12*(1-u),lk,.98,flip=bool((i//2)%2),hip=(0,-46),noleg=True,near=(30,-112-34*up) if m!=2 else (34,-96),far=(-28,-86),nk='grip',mouth='open' if up>.5 else ('rire' if i%3==0 else 'smile'),eye=(math.sin(ph*.4),0),tilt=.05*math.sin(ph*.5),
               hold_near=(lambda d,h,a,up=up:chope(d,h[0]+4,h[1]+14,.76,tilt=.18*up)) if m!=2 else (lambda d,h,a:jambon(d,h[0]+10,h[1]-6,.7,-.5)))
        d.sew(i0,u,.5); x+=74; i+=1
sc.dy(guests)
def table(d,t):
    xe=texte_table(t)
    if t<TT0: return
    dn=ea(pr(t,TT0+.02,TT0+.5)); NA=max(6,58*dn)                       # la nappe se deroule
    n=int((xe-TX0)//220)+1
    for i in range(n):
        a=TX0+220*i; b=min(a+220,xe)
        if b-a<3: continue
        d.fill(rect(a,TBL+4,b-a,NA),'creme',pi/2,2,-1,o=(a,TBL)); d.line([(a,TBL+4+NA),(b,TBL+4+NA)],'encre',2)
        if dn>.98: d.line([(a,TBL+50),(b,TBL+50)],'garance',2.6); [d.line(cr([(x-8,TBL+44),(x-4,TBL+35),(x,TBL+44),(x+4,TBL+35),(x+8,TBL+44)],n=4),'bleu',1.7) for x in np.arange(a+11,b-6,22)]; [d.line(cr([(x,TBL+8),(x+2.4,TBL+22),(x+.6,TBL+33)],n=4),'gris',1.1) for x in np.arange(a+5,b-3,27)]; [d.line([(x,TBL+62),(x,TBL+67)],'creme',2.2) for x in np.arange(a+3,b-1,7)]
        d.fill(rect(a,TBL-5,b-a,10),'or_',0,2,-1,o=(TX0,TBL)); d.line([(a,TBL-6),(b,TBL-6)],'encre',2.3); d.line([(a,TBL+5),(b,TBL+5)],'encre',1.9)
    d.line([(xe,TBL-6),(xe,TBL+4+NA)],'encre',2.4); d.line([(TX0,TBL-6),(TX0,TBL+4+NA)],'encre',2.4)
    x=TX0+40; i=0
    while x<xe-6:
        z=ea(pr(t,quand(x+6),quand(x+6)+.4)); y1=lerp(TBL+62,G+1,z); y0=TBL+61
        if y1<y0+4: x+=132; continue
        for s in(-1,1): d.shape(A([(x-s*15-4,y0),(x-s*15+4,y0),(x-s*15+s*32*z+4.6,y1),(x-s*15+s*32*z-4.6,y1)]),'brun' if s>0 else 'brunl',pi/2,'encre',1.8,1.6,-1)
        if z>.9: d.flat(ell(x,(TBL+62+G+1)/2,2.2,2.2,n=9),'or_',0,1)
        x+=132
    x=TX0+66; i=0
    while x<xe-34:
        k=i%5; y=TBL-7; z=bou(pr(t,quand(x+34),quand(x+34)+.35))
        def plat(k=k,i=i):
            if k==0: roti(d,0,0,.8); fumee(d,-6,-32,40,t*4+i)
            elif k==1: chope(d,0,0,.8)
            elif k==2: d.shape(cr([(-22,0),(-18,-10),(18,-10),(22,0)],True,3),'garance',0,'encre',1.8,1.6,-1); [d.shape(ell(-11+j*11,-13-(j%2)*5,7.6,6.4),['or_','brique','paille'][j],0,'encre',1.4,1.4,-1) for j in range(3)]
            elif k==3: jambon(d,0,-12,.95,.05)
            else: chope(d,-12,0,.74,flip=True); chope(d,16,0,.74)
        mini(d,x,y,z,plat)
        x+=97; i+=1
sc.dy(table); sc.dy(s4b,(21.6,1.5))
# ================================================================= 5. les trois piliers
PX=[6330,6590,6850]; PT=[P['pbt'][0]-.1,P['pbt'][0]+1.05,P['pbt'][0]+2.1]
sc=Scene(6180,7150); sc.st(lambda d:ground(d,6180,7150,G,15),(29.5,2)); sc.st(*titre("ICI NAÎT LA RÉPUBLIQUE",6460,P['republique'][0]+.1,1.9))
def colonne(d,x,y0,y1,c1,c2,w=26):
    d.fill(rect(x-w/2,y0,w,y1-y0),c1,pi/2,2.1,-1); yy=np.linspace(y0+16,y1-18,max(8,int((y1-y0)/3)))
    for ph in(0,pi): d.line(np.stack([x+(w/2-4)*np.sin(yy*.088+ph),yy],1),c2,2.6)
    for v in np.arange(y0+16+17.8,y1-22,35.7): d.flat(ell(x,v,2.7,3.4,n=10),'or_',0,1.1)
    d.line(close(rect(x-w/2,y0,w,y1-y0)),'encre',2.4)
    d.shape(rect(x-w*.62,y1-19,w*1.24,7),'or_',0,'encre',1.9,1.6,-1); d.shape(cr([(x-w*.66,y1-12),(x+w*.66,y1-12),(x+w*.92,y1-6),(x+w*.66,y1-2),(x-w*.66,y1-2),(x-w*.92,y1-6)],True,4),'or_',0,'encre',2,1.7,-1); d.shape(rect(x-w*1.02,y1-3.6,w*2.04,7),'or_',0,'encre',2.1,1.7,-1)
    d.shape(rect(x-w*.62,y0+8,w*1.24,5.6),'or_',0,'encre',1.8,1.5,-1); q_=cr([(x-w*1.0,y0-7),(x+w*1.0,y0-7),(x+w*.84,y0),(x+w*.58,y0+8),(x-w*.58,y0+8),(x-w*.84,y0)],True,4); d.shape(q_,'or_',pi/2,'encre',2.1,1.7,-1)
    for s in(-1,0,1): d.line(cr([(x+s*w*.42-3,y0+6.6),(x+s*w*.56,y0-4),(x+s*w*.42+3,y0+6.6)],n=4),'cuivre',1.6)
    d.shape(rect(x-w*1.08,y0-13,w*2.16,6.8),'or_',0,'encre',2.1,1.7,-1)
CT=276
sc.st(lambda d:(colonne(d,PX[0],CT,G,'rose','bordeaux'),text(d,"LE PORC",PX[0],G+0-24,0.01) if False else None),(P['piliers'][0]-.2,.9)); sc.st(lambda d:colonne(d,PX[1],CT,G,'paille','cuivre'),(P['piliers'][0]+.05,.9))
sc.st(*titre("LE PORC",PX[0]-26,PT[0],.7,y=140,h=21,col='bordeaux')); sc.st(*titre("LA BIÈRE",PX[1],PT[1],.7,y=140,h=21,col='cuivre'))
sc.st(*titre('TOUJOURS PLUS',PX[2]+40,PT[2],.9,y=140,h=21,col='vert',anchor='l'))
def s5(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph)
    if t>PT[0]-.4: i0=d.mark(); pig(d,PX[0]-6,CT-13,1.02,col='or_',ear='or_',ph=.4+.25*o(2)); d.sew(i0,pr(t,PT[0]-.4,PT[0]+.5))
    if t>PT[1]-.4: i0=d.mark(); f=1+.12*o(1.6); chope(d,PX[1]-4,CT-13,1.9,foam=1.05*f); d.sew(i0,pr(t,PT[1]-.4,PT[1]+.5))
    # Toujours Plus : le pilier ne s'arrete pas de monter
    if t>P['piliers'][0]+.3:
        u=t-PT[2]; h=CT-(0 if u<.25 else 60*(u-.25)**1.35+22*(u-.25)); h=max(h,-160); i0=d.mark(); colonne(d,PX[2],h,G,'sauge','vert',30); 
        y=h-13; [d.shape(rect(PX[2]-26+13*j+(6 if k_ else 0),y-9-9*k_,12,9),'garance',0,'encre',1.6,1.6,-1) for k_ in range(2) for j in range(2-k_)]
        person(d,PX[2]+14,y,q(760),.50,flip=True,near=(38,-60+22*max(0,o(.45))),far=(20,-70),nk='grip',lean=.16,hold_near=lambda d,h,a:(d.line([h,(h[0]+18,h[1]+3)],'encre',6),d.line([h,(h[0]+18,h[1]+3)],'gris',3.6)))
        d.sew(i0,pr(t,P['piliers'][0]+.3,P['piliers'][0]+1.2))
    # celui qui voudrait demander, celui qui l'en empeche, et les autres qui regardent en l'air
    k=ea(pr(t,PT[2]+.4,PT[2]+1.0)); look_up=-1.5*k
    a=ea(pr(t,P['oser'][0]-.1,P['oser'][0]+.45)); b=ea(pr(t,P['oser'][0]+.75,P['oser'][0]+1.05))
    person(d,6975,G,q(710),1.02,flip=True,near=(26+4*a,-96-96*a+26*b),far=(-26,-74),nk='point' if a>.3 else 'fist',eye=(0,look_up*.8),tilt=-.16*k*(1-b),mouth='open' if a>.5 and b<.4 else 'line',brow=1.5)
    person(d,7052,G,q(723),1.05,flip=True,near=(30+34*b,-88-58*b),far=(-28,-76),nk='open',eye=(-1*b,look_up*(1-b)),lean=.10*b,tilt=-.14*k*(1-b),brow=-1.5*b)
    person(d,6726,G,q(731),1.0,near=(28,-86),far=(-28,-78),eye=(0,look_up),tilt=-.2*k,mouth='open' if k>.6 else 'line',brow=1.4*k); 
    person(d,6462,G,LOOK['douzi'],1.14,near=(40,-120+4*o(1.8)),far=(-30,-84),nk='open',mouth='smile',eye=(1,look_up*.6))
sc.dy(s5,(31.0,1.5))
# ================================================================= 6. le pays : Douzi City
C0=7480
sc=Scene(7150,7860)
def cityb(d):
    ground(d,7150,7860,G,17,('olive','sauge','or_'))
    hump(d,C0+4,G+4,640,176,'sauge'); hump(d,C0+40,G+4,380,226,'olive',.3)
    for x,y,w,h,c,r in((-205,0,44,70,'creme','garance'),(-160,-40,40,84,'paille','bordeaux'),(-112,-74,46,96,'brique','nuit'),(-60,-118,42,92,'creme','garance'),(66,-150,44,78,'sauge','garance'),(116,-120,46,84,'or_','bordeaux'),(166,-70,44,90,'ciel','nuit'),(212,-20,46,76,'creme','garance')): tour(d,C0+x,G+y,w,h,c,r,2)
    tour(d,C0+4,G-150,62,150,'or_','garance',3); banniere(d,C0+4,G-150-150-90,46,24,em=True,ph_=36)
    for x,y,w,h,c,r in((-190,4,56,38,'brique','bordeaux'),(-126,2,60,44,'creme','garance'),(-56,-14,58,46,'ciel','nuit'),(8,-8,62,52,'paille','garance'),(74,-14,56,46,'creme','bordeaux'),(136,0,60,42,'sauge','garance'),(-92,-52,50,36,'creme','garance'),(46,-66,50,38,'brique','nuit'),(100,-54,50,36,'creme','garance')): maison(d,C0+x,G+y,w,h,c,r)
def pylones(d):
    for x,y in((7176,200),(7834,226)): [d.shape(A([(x+s*3-2,y),(x+s*3+2,y),(x+s*15+2.4,G+2),(x+s*15-2.4,G+2)]),'brun',pi/2,'encre',1.7,1.5,-1) for s in(-1,1)]; [d.line([(x-3-12*v,y+(G-y)*v),(x+3+12*v,y+(G-y)*v)],'encre',2.6) for v in(.22,.48,.74)]; d.shape(rect(x-15,y-4,30,6.4),'or_',0,'encre',1.8,1.5,-1)
sc.st(pylones,(P['city'][0]-.4,1.1)); sc.st(cityb,(P['city'][0]-1.0,1.9),.8); sc.st(*titre("DOUZI CITY",C0-318,P['city'][0]+.5,1.0,y=112,h=28,col='bordeaux',anchor='l',w=3.8))
def s6(d,t):
    for x,y in((-113,-84),(23,-103),(87,-100)): fumee(d,C0+x,G+y,46,t*3+x,'creme',2.8,1)
    for i in range(7): x=7030+i*128+30*(t-P['city'][0]); pig(d,x,G+1,.62,ph=t*7+i)           # les cochons montent en ville
    # le telepherique a cochon
    d.line(cr([(7176,206),(7320,186),(C0-26,154)],n=8),'encre',1.7); d.line(cr([(C0+34,152),(7660,200),(7834,232)],n=8),'encre',1.7); u=min(.06+.085*max(0,t-P['city'][0]+.3),1); x=lerp(C0+40,7820,u); y=lerp(151,234,u); d.line([(x,y),(x,y+14)],'encre',2); d.shape(cr([(x-19,y+14),(x+19,y+14),(x+17,y+36),(x-17,y+36)],True,3),'garance',0,'encre',2,1.7,-1); d.push(x-3,y+30,0,.30); pig(d,0,0,1); d.pop()
sc.dy(s6,(P['city'][0]-.3,1.2))
# ================================================================= 7. Hamelot
H0=8240
sc=Scene(7860,8640)
def hameb(d):
    ground(d,7860,8640,G,19,('sauge','olive','brique')); 
    p=cr([(H0-260,G+4),(H0-226,G-66),(H0-196,G-112),(H0-172,G-168),(H0-138,G-184),(H0-60,G-187),(H0+70,G-187),(H0+138,G-184),(H0+172,G-164),(H0+194,G-104),(H0+226,G-62),(H0+262,G+4)],n=6); d.fill(p,'gris',.4,2.2,15); d.line(p,'encre',2.5)
    for q_ in([(-192,-116),(-150,-84),(-158,-48),(-150,-18)],[(-122,-184),(-96,-128),(-112,-92),(-92,-52),(-104,-16)],[(-60,-186),(-46,-150),(-66,-116),(-40,-78),(-54,-40)],[(4,-188),(16,-146),(0,-112),(20,-74),(8,-34)],[(70,-190),(62,-150),(84,-116),(70,-78),(92,-40)],[(126,-184),(118,-122),(138,-92),(124,-56),(146,-22)],[(190,-110),(172,-66),(190,-36)]): z=cr([(H0+a,G+b) for a,b in q_],n=5); d.line(z,'grisf',2.2)
    for a,b,c_,e in((-134,-74,-112,-92),(-96,-128,-66,-116),(-40,-78,0,-112),(20,-74,70,-78),(84,-116,118,-122),(92,-60,124,-56),(-92,-52,-54,-46),(16,-146,62,-150)): d.line([(H0+a,G+b),(H0+c_,G+e)],'grisf',1.7)
    for tx,ty in((-128,-108),(-30,-60),(44,-104),(104,-88)): touffe(d,H0+tx,G+ty,.8,'olive',tx)
    y=G-184; d.fill(rect(H0-104,y-46,208,48),'or_',pi/2,2.1,-1); joints(d,H0-104,y-46,208,48,'cuivre',11.5,16,1.0); d.line(close(rect(H0-104,y-46,208,48)),'encre',2.4)
    for i in range(9): d.shape(rect(H0-104+i*24.4,y-55,13,10),'or_',pi/2,'encre',1.7,1.6,-1)
    for x,w,h,r in((-112,40,92,'bordeaux'),(-44,34,104,'nuit'),(44,34,100,'nuit'),(112,40,88,'bordeaux')): tour(d,H0+x,y+4,w,h,'brique',r,2)
    tour(d,H0,y-20,46,86,'or_',None,1,cren=True); d.shape(np.vstack([[(H0-13,y+2),(H0+13,y+2)],arc(H0,y-20,13,14,0,-180,12)]),'nuit',pi/2,'encre',2,1.6,-1); [d.line([(H0+u,y-30),(H0+u,y+1)],'gris',1.5) for u in(-7,0,7)]; [d.line([(H0-12,y-v),(H0+12,y-v)],'gris',1.3) for v in(7,16)]
    for x,yy,w,h,c,r in((-226,0,50,40,'creme','garance'),(-176,-16,46,42,'paille','bordeaux'),(172,-12,48,42,'creme','nuit'),(222,2,52,40,'ciel','garance')): maison(d,H0+x,G+yy,w,h,c,r)
sc.st(hameb,(P['hamelot'][0]-.9,1.9),.8); sc.st(*titre("HAMELOT",H0-352,P['hamelot'][0]+.7,.9,y=112,h=29,col='nuit',anchor='l',w=3.8))
def s7(d,t):
    r=np.random.default_rng(3)
    for i in range(9):
        a=t*.62+i*2*pi/9; x=H0+74+(196+30*(i%3))*math.cos(a); y=140+44*math.sin(a)+(i%3)*17-10; vx=-math.sin(a); d.push(x,y); d.M[-1]=d.M[-1]@np.diag([max(.34,min(1,abs(vx)*2.6)),1,1.]); corbeau(d,0,0,.72+.06*(i%3),flap=math.sin(t*15+i*2),flip=vx<0); d.pop()
    corbeau(d,H0-3,G-319,.9,flip=True,open_=math.sin(t*5)>.4); corbeau(d,H0-226,G-70,.85,open_=math.sin(t*6+1)>.5)
    # le tram des rues basses
    d.line([(7870,G-3),(8630,G-3)],'encre',2.6); x=lerp(7770,8420,math.sin(pi/2*pr(t,45.6,53.6))); d.shape(cr([(x-74,G-6),(x-76,G-46),(x-64,G-54),(x+60,G-54),(x+78,G-40),(x+80,G-6)],True,2),'creme',0,'encre',2.3,1.9,-1)
    d.line([(x-74,G-16),(x+79,G-16)],'garance',4); [d.shape(rect(x-62+i*30,G-46,22,20),'nuit' if i!=3 else 'or_',0,'encre',1.6,1.4,-1) for i in range(4)]; d.shape(A([(x+61,G-46),(x+70,G-38),(x+72,G-26),(x+61,G-26)]),'ciel',0,'encre',1.6,1.4,-1)
    [d.shape(ell(x+u,G-4,6,6,n=14),'grisf',0,'encre',1.7,1.4,-1) for u in(-52,-34,36,56)]; d.line([(x,G-54),(x-12,G-68),(x+8,G-76)],'encre',2)
sc.dy(s7,(P['hamelot'][0]-.3,1.2))
# ================================================================= 8. le cube de porc
K0=9010
sc=Scene(8640,9400)
def cubeb(d):
    for x,w,h,c in((-300,260,190,'ciel'),(330,300,210,'sauge'),(-190,220,140,'sauge'),(220,240,150,'ciel')): p=A([(K0+x-w/2,G+2),(K0+x-w*.12,G-h),(K0+x+w*.02,G-h*.9),(K0+x+w*.14,G-h*1.02),(K0+x+w/2,G+2)]); d.shape(p,c,1.1,'encre',2.3,2.2,-1); [d.line(cr([(K0+x+a*w,G-h*b),(K0+x+(a+e)*w*.6+a*w*.4,G-h*(b+f_)/2-4),(K0+x+e*w,G-h*f_)],n=4),{'ciel':'bleu','sauge':'olive'}[c],2) for a,b,e,f_ in((-.10,.74,-.20,.30),(.03,.66,-.03,.14),(.13,.70,.24,.26),(-.24,.44,-.32,.14),(.24,.46,.34,.12))]; d.shape(A([(K0+x-w*.2,G-h*.79),(K0+x-w*.12,G-h),(K0+x+w*.02,G-h*.9),(K0+x+w*.14,G-h*1.02),(K0+x+w*.22,G-h*.76),(K0+x+w*.06,G-h*.70),(K0+x-w*.06,G-h*.80)]),'creme',.2,'encre',1.8,1.7,-1)
    ground(d,8640,9400,G,21,('olive','sauge','vert'))
    s=212; x0,y0=K0-150,G-2-s; f=rect(x0,y0,s,s); t_=A([(x0,y0),(x0+74,y0-52),(x0+74+s,y0-52),(x0+s,y0)]); r_=A([(x0+s,y0),(x0+s+74,y0-52),(x0+s+74,y0-52+s),(x0+s,y0+s)])
    d.shape(t_,'rose',0,'encre',2.8,2.2,13); d.shape(r_,'bordeaux',pi/2,'encre',2.8,2.2,13); d.shape(f,'garance',0,'encre',2.8,2.2,13); xs=np.linspace(x0+1,x0+s-1,40); co=np.stack([xs,y0+15+3.4*np.sin((xs-x0)*.085)+2*np.sin((xs-x0)*.21)],1); d.fill(np.vstack([[(x0+1.4,y0+1.4),(x0+s-1.4,y0+1.4)],co[::-1]]),'creme',0,2,-1); d.line(co,'rose',2.2); xs=np.linspace(0,73,16); co=np.stack([x0+s+xs,y0+15-xs*.70+3*np.sin(xs*.11)],1); d.fill(np.vstack([[(x0+s+1,y0+1),(x0+s+73,y0-50.6)],co[::-1]]),'paille',0,2,-1); d.line(co,'rose',2); [d.line(l_,'encre',2.8) for l_ in([(x0,y0),(x0+s,y0),(x0+s+74,y0-52)],[(x0+s,y0),(x0+s,y0+s)])]
    rg=np.random.default_rng(6)
    for k in range(1,9): # le gras
        yy=y0+16+k*22.6; xs=np.linspace(x0+6,x0+s-6,9); ys=yy+rg.uniform(-9,9,9)+12*np.sin(np.linspace(0,5,9)+k); ys=np.clip(ys,y0+24,y0+s-6); d.line(cr(np.stack([xs,ys],1),n=6),'creme' if k%2 else 'rose',rg.uniform(3,6.4))
    for k in range(4): xs=x0+s+np.linspace(5,69,6); ys=y0+46+k*39-(xs-x0-s)*.70+rg.uniform(-5,5,6); d.line(cr(np.stack([xs,ys],1),n=6),'rose',4)
    for k in range(3): xs=np.linspace(x0+24+k*16,x0+s+10+k*20,7); d.line(cr(np.stack([xs,y0-12-k*15+rg.uniform(-3,3,7)],1),n=5),'creme',4)
sc.st(cubeb,(P['cube'][0]-1.0,2.2),.8); sc.st(*titre("LE CUBE DE PORC",K0-10,P['cube'][0]+.8,1.4,y=84,h=30,col='bordeaux',w=3.6))
def s8(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph); x0=K0-150
    def pel(x,i,flip,arm,kneel=0,sc=.86):
        hip=(0,-80+34*kneel); person(d,x,G,q(800+i),sc,flip=flip,hip=hip,near=(42*arm+10,-122+34*kneel+2*o(1.5,i)),far=(34*arm+4,-104+34*kneel),nk='open',fk='open',lean=.12*arm+.10*kneel,mouth='sad',blink=o(2.3,i)>-.3,tilt=.12*kneel,ff=(-16,0),nf=(10+8*kneel,0),kneeb=1)
        hx=x+(1 if not flip else -1)*8*sc; # larmes
        for j in range(3): u=((t*1.3+j/3+i*.21)%1); yy=G+(hip[1]-60-22+4)*sc+u*44; z=cloche(u,.15,.25); z>.1 and d.flat(ell(hx+(3+j*3)*(1 if not flip else -1),yy,1.8*z,2.9*z,n=10),'bleu',pi/2,1.1)
    pel(x0-24,1,False,1); pel(x0-92,2,False,.2,1); pel(x0-160,4,False,.5); pel(x0-236,6,False,0)
    pel(K0+162,3,True,.9); pel(K0+236,5,True,.1,1); 
    for i in range(3):
        z=max(0,t-P['cube'][0]-.2)*.55-i*.16; pas=math.floor(z)+ea((z-math.floor(z))/.5); x=K0+338+i*58-11*max(pas,0); m=math.sin(pi*min((z-math.floor(z))/.5,1)) if z>0 else 0
        person(d,x,G,q(815+i),.8,flip=True,near=(26,-104),far=(-24,-76),nk='grip',mouth='sad',nf=(9+9*m,-5*m),ff=(-9+7*m,0),hold_near=lambda d,h,a:(d.line([(h[0]+4,h[1]-60),(h[0]+4,h[1]+92)],'encre',5),d.line([(h[0]+4,h[1]-60),(h[0]+4,h[1]+92)],'brun',2.8)))
sc.dy(s8,(P['cube'][0]+.2,1.5))
# ================================================================= 9. le dragon sous Brassefort
R0=9790
sc=Scene(9400,10180)
def dragb(d):
    # la ville au-dessus, la voute, la cave
    cave=np.vstack([A([(9450,G+6)]),cr([(9452,G-60),(9500,G-190),(9620,G-232),(9800,G-240),(9980,G-230),(10090,G-180),(10130,G-60)],n=7),A([(10132,G+6)])])
    d.patch(cave,LIN); d.fill(np.vstack([A([(9404,G+6),(9404,G-262),(10176,G-262),(10176,G+6)]),cave[::-1]]),'brun',0,2.3,-1); d.line(cave,'encre',3); d.line([(9404,G-262),(10176,G-262)],'encre',2.4)
    rg=np.random.default_rng(2); CV=_pg(cave).buffer(9)
    for y in range(int(G-250),int(G),17): # couches de terre
        for x0 in np.arange(9410,10138,46):
            q_=np.stack([np.linspace(x0,x0+34,9),y+2.4*np.sin(np.linspace(0,5,9)+x0)+rg.uniform(-3,3)],1)
            if not CV.intersects(LineString(q_)): d.line(q_,'brunf',1.8)
    for _ in range(46): # pierres prises dans la terre
        x,y,r_=rg.uniform(9414,10166),rg.uniform(G-252,G-8),rg.uniform(4,8); q_=cr([(x-r_,y),(x-r_*.4,y-r_*.7),(x+r_*.7,y-r_*.5),(x+r_,y+r_*.2),(x,y+r_*.7)],True,3)
        if not CV.intersects(_pg(q_)): d.shape(q_,['gris','grisf','brunl'][_%3],0,'encre',1.4,1.4,-1)
    ground(d,9450,10134,G,23,('gris','grisf','gris'),amp=2)
    for i,(x,w,h,c,r) in enumerate(((9440,42,30,'creme','garance'),(9500,46,34,'or_','bordeaux'),(9566,40,28,'creme','nuit'),(9990,44,32,'paille','garance'),(10054,48,34,'creme','bordeaux'),(10126,40,28,'sauge','garance'))): maison(d,x,G-262,w,h,c,r)
    for x in(9976,10016): tonneau(d,x,G-2,1.15)
    tonneau(d,9996,G-48,1.15); tonneau(d,10062,G-2,1.15)
sc.st(dragb,(P['dragon'][0]-1.0,1.8),.7); sc.st(*titre("BRASSEFORT",R0,P['dragon'][0]+.2,1.1,y=106,h=34,col='cuivre',w=3.8))
def corne(d,pts,wid,col):
    c=cr(pts,n=9); w=np.interp(np.linspace(0,1,len(c)),np.linspace(0,1,len(wid)),wid); q_=np.gradient(c,axis=0); q_/=np.linalg.norm(q_,axis=1)[:,None]; n=np.stack([-q_[:,1],q_[:,0]],1); d.fill(limb(pts,list(wid),9),col,0,1.5,-1); [d.line([c[i]+n[i]*w[i]*.92,c[i]+q_[i]*1.8,c[i]-n[i]*w[i]*.92],'cuivre',1.3) for i in range(6,len(c)-5,4)]; d.line(close(limb(pts,list(wid),9)),'encre',1.8)
def ecailles(d,c,W,nn,dr,i0,i1,pas=3):
    """rangs d'ecailles en travers du corps."""
    for i in range(i0,i1,pas):
        w=W[i]; m=max(2,int(w/7)); u=np.linspace(-.62,.86,m*6+1); q_=c[i]+nn[i]*(u*w)[:,None]+dr[i]*((np.abs(np.sin((u+.62)/1.48*m*pi))*4.2-1.5))[:,None]; d.line(q_,'garance',1.25)
def s9(d,t):
    """dragon roman : corps en S, queue nouee, aile a pennes, pattes de lion."""
    br=.5+.5*math.sin(t*1.5); bl=pr(t,P['dragon'][0]+1.7,P['dragon'][0]+2.5); o=lambda a,b:np.array([R0+12+a,G+b])
    def bande(pts,wid,n=9): c=cr(np.array(pts)+[R0+12,G],n=n); u=np.linspace(0,1,len(c)); w=PCH(np.linspace(0,1,len(wid)),np.array(wid,float),u); dr=np.gradient(c,axis=0); dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-9; nn=np.stack([-dr[:,1],dr[:,0]],1); return c,w,dr,nn
    def tube(c,w,nn): return np.vstack([c+nn*w[:,None],(c-nn*w[:,None])[::-1]])
    lv=-2.4*br
    # queue nouee : dessous, puis dessus
    sw_=5*math.sin(t*1.1)
    q1=[(150,-52),(196,-36),(244,-34),(282,-56),(288,-96),(258,-118),(228,-102),(226,-74)]; q2=[(226,-74),(240,-50),(268,-44)]; q3=[(258,-46),(296,-52),(318+sw_*.3,-86),(308+sw_,-124),(286+sw_*1.4,-150)]
    c,w,dr,nn=bande(q1,(19,15,12,10.5,9.4,8.6,8)); tq_=tube(c[:26],w[:26]*1.02,nn[:26]); d.fill(tube(c,w,nn),'cuivre',1.0,2,-1); d.line(c+nn*w[:,None],'encre',2.4); d.line(c-nn*w[:,None],'encre',2.4); [d.line(cr([c[i]+nn[i]*w[i]*.8,c[i]+dr[i]*4,c[i]-nn[i]*w[i]*.8],n=4),'or_',1.7) for i in range(10,len(c)-3,5)]
    c,w,dr,nn=bande([(222,-84)]+q2[1:]+q3[1:],(8,7.8,7.2,6.4,5.2,3.6)); d.fill(tube(c,w,nn),'cuivre',1.0,2,-1); d.line(c+nn*w[:,None],'encre',2.4); d.line(c-nn*w[:,None],'encre',2.4); [d.line(cr([c[i]+nn[i]*w[i]*.8,c[i]+dr[i]*4,c[i]-nn[i]*w[i]*.8],n=4),'or_',1.7) for i in range(4,len(c)-4,5)]
    e=c[-1]; palmette(d,e[0],e[1],math.atan2(dr[-1][1],dr[-1][0]),1.35,('vert','or_','garance'),0)
    # corps : centre, de la croupe au cou
    B_=[(176,-44),(120,-66),(66,-74+lv),(8,-74+lv),(-44,-82+lv),(-82,-110+lv),(-90,-144+lv*1.4),(-80,-172+lv*1.6)]; c,w,dr,nn=bande(B_,(15.4,31,35,34+1.6*br,33,25,17,13.4),10); tr=tube(c,w,nn)
    def patte(hx,hy,kx,ky,fx,ch,w0,col):
        P_=[seg(o(hx,hy),o(kx,ky),(w0,w0*.74,9.4)),seg(o(kx,ky),o(fx,-9),(9.4,7.4,6.6)),fus([ell(*o(fx-6+j*6,-4.6-1.2*(j==1)),5.4,4.8,n=12) for j in range(3)]+[ell(*o(fx,-7),9,5,n=14)],1)]; return P_,fx
    def griffes(fx): [d.shape(cr([o(fx-9+j*6,-4),o(fx-14+j*6,-1.4),o(fx-15.4+j*6,3.2),o(fx-9.4+j*6,1.4)],True,3),'or_',0,'encre',1.2,1.1,-1) for j in range(3)]
    for a in((-14,-54,-2,-30,-20,0,17,'brun'),(146,-52,158,-28,136,0,18,'brun')): P_,fx=patte(*a); q_=fus(P_,2.4); d.fill(q_,'brique',pi/2,1.9,-1); d.line(close(q_),'encre',2.2); griffes(fx)
    # crete du dos
    for i in range(5,len(c)-3,4):
        s_=-1 if nn[i][1]>0 else 1; p=c[i]+nn[i]*s_*w[i]; h_=11+5*math.sin(pi*i/len(c)); d.shape(cr([p-dr[i]*7-nn[i]*s_*2,p+nn[i]*s_*h_*.6-dr[i]*1.5,p+nn[i]*s_*h_+dr[i]*-5,p+dr[i]*4+nn[i]*s_*h_*.35,p+dr[i]*7-nn[i]*s_*2],True,3),'garance',1,'encre',1.6,1.4,-1)
    P1,f1=patte(-46,-70+lv,-66,-34,-52,0,21,'cuivre'); P2,f2=patte(112,-62,134,-28,106,0,31,'cuivre'); cp=fus([tr]+P1+P2,4); d.fill(cp,'cuivre',.12,2.2,-1)
    s_=np.where(nn[:,1]>0,1,-1); k=slice(8,len(c)-2); ve=c+nn*(s_*w*.56)[:,None]; bo=c+nn*(s_*w*.97)[:,None]
    d.fill(np.vstack([ve[k],bo[k][::-1]]),'paille',pi/2,1.9,-1); d.line(ve[k],'encre',1.5); [d.line([ve[i],bo[i]],'cuivre',1.6) for i in range(10,len(c)-3,3)]     # ventre annele
    ecailles(d,c,w*.98,-nn*s_[:,None],dr,8,len(c)-4,4)
    for P_,ar in((P1,0),(P2,1)): q_=fus(P_,2.4); d.fill(q_,'cuivre',pi/2 if not ar else .4,2.0,-1); [d.line(z,'encre',2.0) for z in reste(q_,tr,o(-46,-74) if not ar else o(112,-66),24 if not ar else 27)]
    [d.line(z,'encre',2.7) for z in reste(cp,tq_,o(172,-46),26)]; griffes(f1); griffes(f2); sp=lambda x,y,r:(lambda a:d.line(np.stack([x+r*(1-a/7.5)*np.cos(a),y+r*(1-a/7.5)*np.sin(a)],1),'or_',2.2))(np.linspace(0,6.2,26)); sp(*o(110,-66),17); sp(*o(-44,-74+lv),12)
    # aile : bras, puis pennes en bandes de couleur
    up=.18*bl+.05*math.sin(t*1.5); d.push(*o(-14,-92+lv),-up)
    for j,(L,a) in enumerate(((78,-.10),(92,-.34),(102,-.58),(106,-.82),(100,-1.06))):
        v=np.array([math.cos(a),math.sin(a)]); m=np.array([-v[1],v[0]]); q_=cr([v*4-m*7,v*L*.5-m*10,v*L*.88-m*8.6,v*L,v*L*.90+m*7.4,v*L*.5+m*10,v*4+m*8],True,5); d.fill(q_,['vert','or_','bordeaux','bleu','sauge'][j],a,1.9,-1); d.line(close(q_),'encre',1.9); d.line([v*L*.30,v*L*.90],'encre',1.2); [d.line(cr([v*L*u-m*7.6,v*L*(u+.05),v*L*u+m*7.6],n=4),'creme',1.4) for u in(.52,.68)]
    ar=cr([(-9,8),(-11,-10),(4,-44),(28,-84),(42,-100),(48,-92),(36,-68),(22,-36),(17,-8),(12,10)],True,5); d.shape(ar,'cuivre',1.1,'encre',2.3,1.9,-1); [d.flat(ell(5+a_*34,-14-a_*66,3.2,3.2,n=10),'or_',0,1.1) for a_ in(0,.3,.6,.9)]; d.pop()
    # tete
    hx,hy=o(-82,-179+lv*1.6); hy+=8*(1-ea(bl*1.0))
    op=.08+.42*bl
    if bl>0: # la mousse
        for j in range(26):
            v=((t*.75+j/26)%1)
            if v*1.0>bl and bl<1: continue
            x=hx-66-v*150; y=hy+10+v*v*92+(14+44*v)*math.sin(j*2.4); r=(7+27*v**.8)*ea(v/.07)*ea((1-v)/.30)
            if r<1.5: continue
            p=cloud(x,y,r,r*.8,7,.26,j); d.fill(p,'mousse',.2*j,1.9,-1); d.line(close(p),'ciel',1.6)
    d.push(hx,hy,.10-.10*bl,1.16)
    corne(d,[(4,-14),(22,-28),(46,-32),(62,-22)],(5.6,4.6,3.2,1.2),'paille')
    d.push(-2,6,-op*.95); ma=cr([(12,-4),(-8,0),(-28,1.4),(-46,0),(-56,-3.4),(-58,3),(-46,10),(-26,12.6),(-4,13),(12,10)],True,5); 
    if bl>0: d.shape(limb([(-8,1),(-28,-3),(-44,-1),(-54,-7)],[4,3.6,2.6,1.2],6),'bordeaux',0,'encre',1.5,1.3,-1)
    d.shape(ma,'brique',0,'encre',2.1,1.8,-1); [d.shape(A([(-51+k*8.4,-1.8+k*.5),(-48+k*8.4,-9+k*.5),(-44.6+k*8.4,-.8+k*.4)]),'creme',0,'encre',1.1,1,-1) for k in range(5)]; [d.line(cr([(-6-u,12),(-9-u,19),(-14-u,24)],n=4),'garance',2.4) for u in(0,8,16)]; d.pop()
    ha=cr([(16,10),(18,-8),(8,-21),(-9,-22),(-20,-14.6),(-36,-11.6),(-50,-14),(-60,-9),(-62,-1),(-54,4),(-38,2.4),(-22,4),(-8,8),(4,14)],True,6); d.fill(ha,'cuivre',.1,1.9,-1); d.line(close(ha),'encre',2.4)
    [d.shape(A([(-54+k*8.6,2.6-.2*k),(-51+k*8.6,10.4),(-47.4+k*8.6,2.4+.1*k)]),'creme',0,'encre',1.1,1,-1) for k in range(5)]; d.line(cr([(-60,-3),(-56,-7.6),(-51,-6)],n=5),'encre',2.0); [d.line(cr([(-24-u,-12.6),(-22-u,-7),(-25-u,-3)],n=4),'garance',1.4) for u in(0,6,12)]
    e_=(-6,-9)
    if bl<=0: d.line(cr([(e_[0]-7,e_[1]),(e_[0],e_[1]+3.4),(e_[0]+7,e_[1]-.6)],n=5),'encre',2.1)
    else: d.shape(cr([(e_[0]-8,e_[1]+1.4),(e_[0]-1,e_[1]-5),(e_[0]+7,e_[1]-1.6),(e_[0],e_[1]+4.4)],True,4),'paille',0,'encre',1.7,1.2,-1); d.flat(ell(e_[0]-1.2,e_[1]-.4,1.6,3.6,n=9),'encre',0,1)
    d.line(cr([(e_[0]-10,e_[1]-4.6),(e_[0]-1,e_[1]-9.6),(e_[0]+9,e_[1]-5.4)],n=5),'encre',2.5)
    d.shape(cr([(8,-12),(18,-25),(33,-25),(27,-13),(14,-4)],True,5),'garance',.4,'encre',1.8,1.5,-1); d.line([(13,-11),(26,-20)],'encre',1.1); corne(d,[(0,-18),(12,-38),(34,-48),(54,-42)],(5.6,4.6,3.0,1.0),'or_'); d.pop()
    if bl<=0:
        for j in range(3): u_=((t*.5+j/3)%1); z_=cloche(u_,.2,.25); z_>.1 and text(d,'Z',hx-70-u_*36,hy-24-u_*44,(10+13*u_)*z_,'paille',2.4)
sc.dy(s9,(P['dragon'][0]-.2,1.5))
# ================================================================= 10. les gobelins qui n'existent pas
B1=10560
sc=Scene(10180,10960); sc.st(lambda d:(ground(d,10180,10960,G,25,('brique','or_','sauge')),[d.shape(rect(x,G-124,12,126),'brun',pi/2,'encre',2.2,1.9,-1) for x in(10284,10806)],[d.shape(A([(x+6-4,G-124+38),(x+6+4,G-124+38),(x+6+s*34+4,G-124+6),(x+6+s*34-4,G-124+6)]),'brunl',pi/2,'encre',1.8,1.5,-1) for x,s in((10284,1),(10806,-1))],d.shape(rect(10268,G-136,566,12),'brun',0,'encre',2.3,2,-1),[d.line([(x,G-135),(x,G-125)],'brunf',1.4) for x in range(10310,10830,46)]),(P['gobelins'][0]-1.0,1.4))
sc.st(*titre("ICI IL N'Y A PAS DE GOBELINS",B1,P['gobelins'][0]+1.6,1.7,col='bordeaux'))
GOB=[dict(skin='goblin',goblin=True,hair='rien',haircol='noir',top=c,trim=t_,hose=h,g=1.05,hsz=1.34,shoe='brun',belt='brun',nose=1.34,brow=2.4) for c,t_,h in(('garance','or_','brun'),('bleu','creme','brun'),('or_','garance','nuit'),('bordeaux','or_','olive'),('gris','garance','brun'))]
def s10(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph); K=.60; Y2=G-136; al=P['gobelins'][0]+1.75; caught=pr(t,al+1.05,al+1.15)*0
    def gob(x,y,i,**k): person(d,x,y,GOB[i%5],K,**k)
    # etage : tonneau roule, cable, marteau
    for i in range(3): x=10292+i*112+38*max(0,t-P['gobelins'][0]+.6); w=t*8+i; gob(x,Y2,i,near=(27,-196),far=(-3,-196),nk='open',fk='open',na=-pi/2+.3,fa=-pi/2-.3,nf=(12*math.sin(w),0-max(0,math.cos(w))*6),ff=(-12*math.sin(w),0-max(0,-math.cos(w))*6),mouth='smile'); tonneau(d,x+8,Y2-122,.72)
    gob(10330,G,3,near=(46,-120+44*max(0,o(.7))),nk='grip',lean=.1,mouth='line',hold_near=lambda d,h,a:(d.line([h,(h[0]+10,h[1]-34)],'brun',4),d.shape(rect(h[0]-4,h[1]-46,28,13),'gris',0,'encre',1.7,1.4,-1))); ecran(d,10386,G,.95,txt=[30,18+10*(int(t*4)%2),26,12,34])
    gob(10450,G,4,flip=True,near=(38,-96+5*o(.3)),far=(30,-90+5*o(.3,2)),nk='open',fk='open',lean=.18,mouth='rire',eye=(1,0))
    for i,x in enumerate((10664,10716,10768)): w=o(.8,i*2); gob(x,G,i+1,near=(40,-104+12*w),far=(30,-96+12*w),nk='grip',fk='grip',lean=.24+.1*w,ff=(-22,0),nf=(12,0),mouth='open' if w>0 else 'line')
    d.line(cr([(10640,G-60),(10690,G-66),(10740,G-60),(10800,G-70),(10880,G-62),(10960,G-66),(11020,G-44)],n=6),'encre',7); d.line(cr([(10640,G-60),(10690,G-66),(10740,G-60),(10800,G-70),(10880,G-62),(10960,G-66),(11020,G-44)],n=6),'bleu',4.6)
    # le fonctionnaire
    if not hasattr(s10,'k'): s10.k=dict(skin=None,hair='chapeau',haircol='nuit',beard='moustache',top='nuit',trim='or_',cuff='or_',hose='grisf',kind='robe',g=1.12,belt='or_',torso=t_col('creme','garance',7,'or_'))
    k=ea(pr(t,al,al+.4)); w=o(.55)*k
    person(d,B1+4,G,s10.k,1.10,near=(40+16*w,-128*k-70*(1-k)),far=(-34,-104),nk='open',na=-1.4 if k>.5 else None,fk='grip',mouth='open' if (k>.5 and o(.4)>0) else 'line',eye=(-.2,0),blink=(k>.3 and o(1.9)>.7),tilt=.05*w,brow=1.2,
        hold_far=lambda d,h,a:(d.shape(rect(h[0]-26,h[1]-44,34,48),'creme',pi/2,'encre',1.8,1.6,-1),[d.line([(h[0]-21,h[1]-36+7*j),(h[0]-21+[22,16,24,12][j],h[1]-36+7*j)],'gris',1.5) for j in range(4)],d.shape(ell(h[0]-2,h[1]-3,5,5,n=14),'garance',0,'encre',1.4,1.2,-1)))
    # un gobelin salue derriere lui
    u=ea(pr(t,al+.5,al+.8)); gob(B1+58,G,2,near=(30,-128-20*u+10*o(.35)*u),nk='open',na=-1.5,mouth='rire' if u>.3 else 'line',eye=(-1,-.6),far=(-20,-80))
sc.dy(s10,(P['gobelins'][0]-.4,1.3))
# ================================================================= 11. des gens normaux (Megot, chat roux de Hamelot, fume)
N0=11120
sc=Scene(10960,11320); sc.st(lambda d:(ground(d,10960,11320,G,27),arbre(d,11020,G,170,8,('garance','olive','or_')),[d.shape(A([(N0+x-5,G-126),(N0+x+5,G-126),(N0+x+5,G-70),(N0+x-5,G-70)]),'brun',pi/2,'encre',2,1.7,-1) for x in(10,132)],[d.shape(rect(N0-8,G-124+k*18,158,9.6),'brunl',0,'encre',2,1.8,-1) for k in(0,1)],d.shape(rect(N0-12,G-75,166,10.6),'brun',0,'encre',2.3,2,-1),[(d.shape(cr([(N0+x-6,G-64),(N0+x+7,G-64),(N0+x+5,G-34),(N0+x+9,G+1),(N0+x-8,G+1),(N0+x-4,G-34)],True,4),'brun',pi/2,'encre',2,1.8,-1)) for x in(10,132)],d.shape(rect(N0+14,G-30,114,6),'brunl',0,'encre',1.7,1.6,-1),[d.flat(ell(N0+x,G-70,1.6,1.6,n=8),'or_',0,1) for x in(10,132)]),(P['normaux'][0]-1.6,1.4))
def chat(d,t):
    """Megot : assis de trois quarts, bavette creme, queue rayee, clope au bec."""
    x,y=N0+66,G-74; o=math.sin(t*2.2)
    tl=cr([(x-22,y-9),(x-48,y-3),(x-62,y-20),(x-54,y-40+5*o),(x-64,y-56+8*o)],n=8); d.line(tl,'encre',14); d.line(tl,'brique',10.4); L_=len(tl); [d.line(tl[k:k+3],'garance',10.4) for k in range(6,L_-5,5)]; d.line(tl[-4:],'creme',10.4)
    co=cr([(x-33,y+1),(x-37,y-14),(x-31,y-34),(x-17,y-53),(x-2,y-62),(x+16,y-60),(x+25,y-42),(x+27,y-20),(x+28,y+1)],True,6); d.fill(co,'brique',pi/2,1.9,-1); d.shape(cr([(x+0,y-56),(x+18,y-57),(x+22,y-38),(x+17,y-20),(x+8,y-24),(x-1,y-40)],True,5),'creme',pi/2,'encre',1.2,1.6,-1)
    [d.line(cr([(x-35.4+k*5.4,y-24-k*9),(x-25+k*4.6,y-22-k*8.4),(x-17+k*4,y-25-k*7)],n=4),'garance',3) for k in range(4)]; d.line(close(co),'encre',2.3); d.line(cr([(x-10,y-1),(x-14,y-16),(x-24,y-24)],n=5),'encre',1.7)
    for u in(0,14): pa=cr([(x+3+u,y-30),(x+1+u,y-12),(x-3+u,y-4),(x-1+u,y+2),(x+12+u,y+2),(x+13+u,y-4),(x+12.6+u,y-14),(x+14+u,y-30)],False,5); d.fill(pa,'brique',pi/2,1.7,-1); d.line(pa,'encre',1.9); d.fill(cr([(x-2.4+u,y-6),(x+5+u,y-8.4),(x+12.6+u,y-6),(x+12+u,y+1.4),(x-1+u,y+1.4)],True,3),'creme',0,1.4,-1); d.line(cr([(x-3+u,y-4),(x-1.4+u,y+2),(x+12+u,y+2),(x+13+u,y-4)],n=4),'encre',1.8); [d.line([(x+3+k*4.4+u,y-3),(x+3+k*4.4+u,y+1.4)],'encre',1.1) for k in(0,1)]
    d.push(x+11,y-68,.05*o,1.0)
    te=fus([ell(0,-9,26,19.6,n=30),ell(0,-3,28,14,n=30),A([(-24,-12),(-24.6,-42),(-6,-27)]),A([(24,-12),(24.6,-42),(6,-27)])],1.6,.7); d.fill(te,'brique',pi/2,1.8,-1); [d.shape(A([(s*21,-20),(s*21.6,-34.6),(s*11,-26)]),'rose',1,'encre',1.2,1.2,-1) for s in(-1,1)]
    [d.line(cr([(k,-28.4),(k*.8,-23),(k*.62,-19)],n=3),'garance',2.8) for k in(-7,0,7)]; [d.line(cr([(s*27,-6+k*5.6),(s*21,-5+k*5),(s*17,-6+k*4.6)],n=3),'garance',2.3) for s in(-1,1) for k in(0,1)]
    mu=fus([ell(-6,2,8.4,6.6,n=16),ell(6,2,8.4,6.6,n=16),ell(0,7,6,4,n=12)],1); d.shape(mu,'creme',0,'encre',1.4,1.4,-1); d.shape(A([(-4,-4.4),(4,-4.4),(0,.4)]),'rosef',0,'encre',1.2,1,-1); d.line([(0,.4),(0,3.4)],'encre',1.3); [d.line(cr([(0,3.4),(s*4.4,6),(s*8.4,4)],n=4),'encre',1.3) for s in(-1,1)]
    d.shape(cr([(-19,-10),(-12,-16.4),(-4.6,-10),(-12,-6.4)],True,5),'paille',0,'encre',1.8,1.2,-1); d.flat(ell(-11.4,-11.2,1.8,4.0,n=9),'encre',0,1); d.line(cr([(5,-9),(12,-12.6),(19.4,-9.6)],n=5),'encre',2.5); d.line(cr([(-20,-17),(-12,-20.4),(-5,-16.6)],n=4),'encre',1.3)
    for s in(-1,1): [d.line(cr([(s*11,1+k*2.6),(s*24,-1+k*4.4),(s*37,-.4+k*6.4)],n=4),'creme',1.2) for k in range(3)]
    d.line([(7,6.4),(27,10)],'encre',5.6); d.line([(7,6.4),(23,9.3)],'creme',3.6); d.line([(23,9.3),(27.4,10.1)],'garance',4); d.pop()
    fumee(d,x+43,y-60,74,t*3,'gris',3.2,2,8)
sc.dy(chat,(P['normaux'][0]-1.2,1.2))
# ================================================================= 12. la galerie
GX=[11320+500*i for i in range(6)]; GC=[x+250 for x in GX]
assert abs(GC[5]-14070)<1
import builtins
def cadre(d,i,c1,c2,seed):
    ground(d,GX[i],GX[i]+500,G,30+seed)
    arche(d,GX[i]+34,GX[i]+466,152 if i!=3 else 160,G,c1,c2)
NOMS=[("STANLEY FERRET",'bordeaux','stanley','or_','bordeaux'),("KEVIN RANGA",'vert','kevin','cuivre','olive'),("JOHN PORK",'nuit','john','garance','nuit'),("LE GÉNÉRAL BERNIS MANO",'bordeaux','bernis','or_','grisf'),("FATBASS",'bleu','fatbass','or_','bleu'),("MICKAEL JOX",'cuivre','jox','or_','cuivre')]
GS=[]
for i,(nm,co,ky,c1,c2) in enumerate(NOMS):
    sc=Scene(GX[i],GX[i]+500); GS.append(sc)
    if i not in(2,4,5): sc.st(lambda d,i=i,c1=c1,c2=c2:cadre(d,i,c1,c2,i),(P[ky][0]-1.35,1.2),.8)
    else: sc.st(lambda d,i=i:ground(d,GX[i],GX[i]+500,G,30+i),(P[ky][0]-1.5,.7))
    sc.st(*titre(nm,GC[i] if i!=2 else GC[i]-236,P[ky][0]+(.1 if i!=3 else .3),1.1,y=80 if i!=2 else 92,h=27 if i!=2 else 25,col=co,w=3.4,anchor='m' if i!=2 else 'l'))
def porte_wc(d,x,y,w,h,ang=0):
    d.push(x,y,ang); d.shape(rect(-w/2-9,-h-9,w+18,h+9),'grisf',0,'encre',2.2,2,-1); d.shape(rect(-w/2,-h,w,h),'brun',pi/2,'encre',2.3,2.4,17); [d.line([(-w/2+w*k/4,-h+3),(-w/2+w*k/4,-3)],'brunf',2) for k in(1,2,3)]
    c=cr([(0,-h+44),(-13,-h+30),(-8,-h+21),(0,-h+27),(8,-h+21),(13,-h+30)],True,6); d.shape(c,'nuit',0,'encre',1.8,1.4,-1); d.shape(ell(w/2-11,-h*.48,4.4,4.4,n=14),'or_',0,'encre',1.5,1.2,-1); d.pop()
def g_stan(d,t):
    x=GC[0]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph); kn=max(0,math.sin(t*17))*cloche(min(((t*1.1)%1)/.55,1),.15,.3)
    porte_wc(d,x+112,G,92,196,.012*kn*(1 if int(t*12)%2 else -1)); text(d,'WC',x+94,G-232,20,'creme',3) if False else None
    # la main du maire, par le guichet du bas
    d.shape(rect(x+90,G-42,46,24),'nuit',0,'encre',2,1.6,-1); hx=x+92-10*kn; sl=limb([(x+122,G-29),(hx+4,G-29)],[8,7],4); d.fill(sl,'creme',0,1.7,-1); d.line(close(sl),'encre',2); d.push(hx,G-29,pi,1.15); hand(d,0,0,.25*o(.5),'open',None); d.pop()
    kz=cloche(min(((t*1.1)%1)/.55,1),.25,.35)
    if kz>.08: [d.line([(x+112+48*math.cos(a)*1.25,G-116+52*math.sin(a)*1.6),(x+112+lerp(48*1.25,60*1.32,kz)*math.cos(a),G-116+lerp(52*1.6,62*1.7,kz)*math.sin(a))],'garance',3*kz) for a in(-2.7,-3.14,-3.6,-.45,0,.45)]
    k=ea(pr(t,P['stanley'][0]+.9,P['stanley'][0]+1.6))
    def verre(d,h,a): d.line([(h[0]+5,h[1]+15),(h[0]+5,h[1]-6)],'encre',4); d.line([(h[0]+5,h[1]+15),(h[0]+5,h[1]-6)],'creme',2); d.line([(h[0]-4,h[1]+16),(h[0]+14,h[1]+16)],'encre',3.6); d.line([(h[0]-3,h[1]+16),(h[0]+13,h[1]+16)],'creme',1.7); g_=cr([(h[0]-7,h[1]-28),(h[0]-7,h[1]-12),(h[0]+5,h[1]-5),(h[0]+17,h[1]-12),(h[0]+17,h[1]-28)],False,5); d.patch(g_,hexl('#E9DFC6')); w_=cr([(h[0]-7,h[1]-20),(h[0]-6,h[1]-12),(h[0]+5,h[1]-6),(h[0]+16,h[1]-12),(h[0]+17,h[1]-20)],False,5); d.fill(w_,'bordeaux',0,1.5,-1); d.line(close(g_),'encre',1.7)
    def cle(d,h,a): 
        d.push(h[0]+3,h[1]+4,.25*o(1.1)+pi/2); d.line(close(ell(0,0,7,7,n=16)),'encre',6); d.line(close(ell(0,0,7,7,n=16)),'or_',3.4); d.line([(7,0),(33,0)],'encre',6); d.line([(7,0),(33,0)],'or_',3.4); [d.line([(u,0),(u,8)],'or_',3.2) for u in(25,31)]; d.pop()
    person(d,x-82,G,LOOK['stanley'],1.38,near=(44,-128-10*k+2*o(1.7)),nk='grip',hold_near=verre,far=(-46,-104),fk='grip',hold_far=cle,mouth='smile',eye=(.9*o(3.1),0),tilt=.05*o(2.4),blink=o(2.7)>.93)
    corbeau(d,x-122,G-205,1.1,flip=True,open_=o(.9)>.5); corbeau(d,x+136,G-222,1.1,flip=True,open_=o(.8,2)>.4)
GS[0].dy(g_stan,(P['stanley'][0]-.7,1.3))
def g_kev(d,t):
    x=GC[1]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph); k=ea(pr(t,P['kevin2'][0]-.1,P['kevin2'][0]+.5))
    # RangaNet : trois ecrans relies a la marmite
    for j,(u,v) in enumerate(((-146,0),(-146,-62),(-86,0))): 
        ecran(d,x+u,G-4+v,1.02,face=[0,1,2][(int(t*2.2)+j)%3] if j<2 else None,txt=None if j<2 else [14+int(9*abs(math.sin(t*3+m*1.3))) for m in range(5)],col='creme')
    d.line(cr([(x-58,G-26),(x-30,G-8),(x+4,G-16),(x+26,G-40)],n=7),'encre',6); d.line(cr([(x-58,G-26),(x-30,G-8),(x+4,G-16),(x+26,G-40)],n=7),'garance',3.6)
    # la maison qu'il ne retrouve pas, juste derriere lui
    maison(d,x+178,G-2,62,54,'creme','garance'); d.shape(rect(x+160,G-88,38,13),'or_',0,'encre',1.5,1.4,-1); text(d,'KEVIN',x+163.5,G-85,7,'nuit',1.3)
    # marmite
    mx=x+44; [d.line(cr([(mx-34+j*17,G+1),(mx-38+j*17+4*o(.3,j),G-11),(mx-34+j*17,G-22-4*o(.25,j))],n=4),['garance','or_','ambre'][j%3],4.6) for j in range(5)]
    p=cr([(mx-60,G-104),(mx-62,G-62),(mx-40,G-24),(mx,G-17),(mx+40,G-24),(mx+62,G-62),(mx+60,G-104)],False,6)
    # Kevin derriere la marmite
    a=t*4.2; 
    a0=P['kevin2'][0]*4.2-.42; aa=min(a,a0)                                     # il lache la cuillere, qui reste dans la marmite, et se prend la tete
    hs=(34+15*math.cos(aa),-112+5*math.sin(aa)); cu=lambda d,h,a_:(d.line([(h[0]+2,h[1]-30),(h[0]-6,h[1]+52)],'encre',7),d.line([(h[0]+2,h[1]-30),(h[0]-6,h[1]+52)],'brun',4.4))
    if k>0: d.push(x+34,G,0,1.36); cu(d,(hs[0]+1,hs[1]),0); d.pop()
    person(d,x+34,G,LOOK['kevin'],1.36,near=(lerp(hs[0],19+3*o(.35),k),lerp(hs[1],-171,k)),na=None if k<.05 else lerp(-.4,-2.0,k),nk='grip' if k<.25 else 'open',far=(lerp(-34,-40,k),lerp(-96,-116,k)),fk='fist' if k<.5 else 'open',eye=(lerp(.6*math.cos(a),-1.2*o(1.2),k),lerp(1,-.6,k)),tilt=lerp(.05*o(1.5),-.12*o(1.6),k),mouth='smile' if k<.4 else 'line',brow=1.6*k,hold_near=cu if k<=0 else None)
    for s in(-1,1): z=cr([(mx+s*60,G-84),(mx+s*76,G-88),(mx+s*76,G-66),(mx+s*61,G-64)],n=6); d.line(z,'encre',7); d.line(z,'or_',3.8); d.shape(A([(mx+s*34-5,G-24),(mx+s*34+5,G-24),(mx+s*42+4,G+1),(mx+s*42-4,G+1)]),'cuivre',pi/2,'encre',2,1.7,-1)
    d.fill(p,'cuivre',0,2.2,-1); [d.line(cr([(mx-w_,G-v),(mx,G-v+6),(mx+w_,G-v)],n=7),'or_',3.2) for v,w_ in((78,60),(48,54))]; [d.flat(ell(mx+u*13,G-63+5*(1-(u/4.2)**2),2.3,2.3,n=9),'or_',0,1) for u in(-4,-3,-2,-1,0,1,2,3,4)]; d.line(p,'encre',2.6); d.shape(cr([(mx-66,G-104),(mx,G-118),(mx+66,G-104),(mx,G-92)],True,6),'or_',0,'encre',2.3,1.9,-1); d.fill(cr([(mx-53,G-104),(mx,G-113),(mx+53,G-104),(mx,G-97)],True,6),'ambre',.1,1.9,-1)
    [d.shape(ell(mx-34+j*17,G-104+3*o(.8,j),5.6,3.8,n=12),['garance','brique','olive'][j%3],0,'encre',1.2,1.2,-1) for j in range(5)]; fumee(d,mx-30,G-118,58,t*4,'creme',3,2)
    if k>.3: [text(d,'?',x+92+28*j,G-226+6*o(.9,j)-12*j,26*bou(pr(t,P['kevin2'][0]+.4+.35*j,P['kevin2'][0]+.8+.35*j)),'garance',3.6) for j in range(2) if t>P['kevin2'][0]+.44+.35*j]
GS[1].dy(g_kev,(P['kevin'][0]-.75,1.3))
def montb(d):
    x=GC[2]; p=A([(x-236,G+4),(x-168,G-70),(x-126,G-64),(x-66,G-150),(x-30,G-140),(x-6,G-166),(x+66,G-166),(x+92,G-132),(x+128,G-120),(x+176,G-44),(x+210,G-40),(x+240,G+4)]); d.fill(p,'ciel',1.05,2.3,-1)
    for q_ in([(-66,-150),(-84,-108),(-70,-66),(-92,-20)],[(-6,-166),(-22,-120),(2,-78),(-14,-24)],[(66,-166),(50,-120),(74,-84),(58,-30)],[(128,-120),(112,-88),(134,-54),(120,-16)],[(-126,-64),(-138,-40),(-128,-12)],[(176,-44),(168,-24),(178,-6)]): d.line(cr([(x+a,G+b) for a,b in q_],n=6),'bleu',2.3)
    for a,b,c_,e in((-70,-66,-22,-60),(2,-78,50,-70),(74,-84,112,-88),(-92,-20,-136,-30),(58,-30,120,-34),(-14,-24,-60,-14)): d.line([(x+a,G+b),(x+c_,G+e)],'bleu',1.7)
    d.line(close(p),'encre',2.6)
    s=A([(x-86,G-122),(x-66,G-150),(x-30,G-140),(x-6,G-166),(x+66,G-166),(x+92,G-132),(x+100,G-126),(x+74,G-116),(x+52,G-132),(x+24,G-112),(x-6,G-130),(x-40,G-106),(x-60,G-120)]); d.shape(s,'creme',.1,'encre',2.2,2,-1)
    d.shape(rect(x+94,G-226,8,100),'brun',pi/2,'encre',2,1.8,-1); d.shape(A([(x+72,G-222),(x+124,G-222),(x+136,G-213),(x+124,G-204),(x+72,G-204)]),'paille',0,'encre',2,1.7,-1); text(d,'HAUT',x+79,G-218,10,'nuit',1.8)
GS[2].st(montb,(P['john'][0]-1.3,1.3),.7)
def g_john(d,t):
    x=GC[2]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph)
    fl=ea(o(1.9)*.5+.5); vj=ea(pr(t,P['john2'][0]+.15,P['john2'][0]+.45))
    # la cordee
    pts=[(x-60,G-148),(x-104,G-96),(x-150,G-70),(x-196,G-40)]; 
    for j,(px,py) in enumerate(pts[1:]): person(d,px+4,py+2,q(850+j),.46,near=(34,-150+10*o(.8,j)),far=(26,-130),nk='open',lean=.3,mouth='open',brow=1.6,nf=(12,0),ff=(-12,4))
    d.line(cr([(x+4,G-196),(x-52,G-158),(x-98,G-128),(x-146,G-104),(x-192,G-72)],n=6),'or_',3)
    # ceux qu'il ne ramene pas
    for j,(ax,ay) in enumerate(((112,-126),(146,-92),(192,-42))):                # ils sont au bord, ils vacillent, ils tombent
        t0=P['john2'][0]-.1+.42*j; u=max(0,t-t0); vac=ea(pr(t,t0-.9,t0)); w=math.sin(t*13+j*2)
        if u<1.7: d.push(x+ax+52*u,G+ay-24-(70*u-430*u*u),u*5.2+.10*w*vac,1); person(d,0,24,q(860+j),.42,near=(lerp(26,38,vac),lerp(-84,-170,vac)+6*w*vac),far=(lerp(-26,-38,vac),lerp(-84,-168,vac)-6*w*vac),nk='open',fk='open',mouth='open' if vac>.3 else 'smile',nf=(10+10*min(u*4,1),0),ff=(-10-10*min(u*4,1),0),brow=2*vac); d.pop()
    person(d,x+30,G-162,LOOK['john'],1.05,near=(48-14*fl,-128-32*fl),far=(-50+14*fl,-128-32*fl),nb=1,fb=-1,na=-pi/2,fa=-pi/2,nk='fist',mouth='smile',nf=(16,0),ff=(-14,0),tilt=.04*o(2.2),eye=(lerp(-.6,1.2,vj),lerp(.4,1.2,vj)),brow=1.6*vj)
    for j in range(8):
        c_=t*.22+j/8; u=c_%1; z=4*cloche(u,.12,.15); xx=x-230+((j*131+int(c_)*97)%340)+110*u; yy=170+u*200
        if z>.4: d.line([(xx-z,yy),(xx+z,yy)],'creme',2.6); d.line([(xx,yy-z),(xx,yy+z)],'creme',2.6)
GS[2].dy(g_john,(P['john'][0]-.7,1.3))
def g_bern(d,t):
    x=GC[3]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph); st=o(.5)
    # cinq reacteurs dans le dos
    for j,a in enumerate((-1.02,-.52,0,.52,1.02)):
        bx,by=x-8+math.sin(a)*92,G-196-math.cos(a)*22; p=limb([(x-8+math.sin(a)*52,G-168),(bx,by),(bx+math.sin(a)*10,by-34)],[13,15,18],5,(1,0)); d.shape(p,'cuivre',pi/2,'encre',2.3,2,11); d.line([(bx+math.sin(a)*10-18,by-34),(bx+math.sin(a)*10+18,by-34)],'encre',6.4); d.line([(bx+math.sin(a)*10-18,by-34),(bx+math.sin(a)*10+18,by-34)],'or_',3.8); d.line([(bx+math.sin(a)*6-15.4,by-17),(bx+math.sin(a)*6+15.4,by-17)],'or_',2.6)
        fl=1+.35*o(.21,j*1.9); q_=cr([(bx+math.sin(a)*10-13,by-37),(bx+math.sin(a)*14-9,by-48*fl),(bx+math.sin(a)*22,by-61*fl),(bx+math.sin(a)*14+10,by-47*fl),(bx+math.sin(a)*10+13,by-37)],True,5); d.shape(q_,'garance',pi/2,'encre',1.8,1.8,-1); c_=np.array([bx+math.sin(a)*11,by-37.5]); d.fill((q_-c_)*[.70,.72]+c_,'ambre',pi/2,1.7,-1); d.fill((q_-c_)*[.40,.42]+c_,'paille',pi/2,1.6,-1); 
    # il roule a la biere
    tonneau(d,x+146,G+1,2.75); d.shape(ell(x+146,G-55,22,22,n=28),'creme',0,'encre',2.2,1.7,-1); d.line(close(ell(x+146,G-55,18.4,18.4,n=26)),'or_',2); chope(d,x+144,G-43,.64)
    ho=cr([(x+96,G-88),(x+92,G-72+3*st),(x+84,G-92),(x+72,G-122),(x+48,G-128),(x+22,G-104)],n=8); d.line(ho,'encre',11); d.line(ho,'ambre',7)
    for k in range(4): u=(t*1.6+k/4)%1; z=2.6*cloche(u,.15,.15); z>.4 and d.flat(ell(*[np.interp(u*(len(ho)-1),np.arange(len(ho)),ho[:,c_]) for c_ in(0,1)],z,z,n=9),'mousse',0,1)
    person(d,x-6,G,LOOK['bernis'],1.34,near=(60,-94),nk='grip',nb=-1,far=(-58,-92),fk='fist',mouth='line',brow=-1.8,tilt=.02*st,bob=1.2*st)
    # le bataillon de porcs cyborgs : il avance au pas
    px=x-232+9*max(0,t-P['bernis'][0]+.75)
    for j in range(3): pig(d,px+j*46,G,.62,ph=t*7+j*.8,col='gris',ear='bordeaux'); 
    for j in range(3): d.flat(ell(px+j*46+30,G-36,2.6,2.6,n=9),'garance',0,1)
def etoiles(d,t):
    for j in range(5):
        t0=P['bernis'][0]+1.15+.17*j; p=bou(pr(t,t0,t0+.4))
        if p<=.08: continue
        cx,cy=GC[3]-56+28*j,121; r=9.5*p; st=[(cx+(r if k%2==0 else r*.44)*math.cos(-pi/2+k*pi/5),cy+(r if k%2==0 else r*.44)*math.sin(-pi/2+k*pi/5)) for k in range(10)]; d.shape(A(st),'or_',.4,'encre',1.8,1.6,-1)
GS[3].dy(g_bern,(P['bernis'][0]-.75,1.4)); GS[3].dy(etoiles)
def g_fat(d,t):
    x=GC[4]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph); BP=60/118; beat=max(0,1-((t/BP)%1)*2.6); c0=P['fatbass2'][0]+.75; crk=pr(t,c0,c0+1.2); sh=(math.sin(t*41)*3.2*beat+crk*math.sin(t*57)*3)
    # la mer
    for j in range(6):
        y=172+j*50; xs=np.linspace(x-246,x+246,40); d.line(np.stack([xs,y+6*np.sin(xs*.045+t*2+j*1.3)],1),['bleu','ciel'][j%2],3.4)
    [motif(d,'poisson',x-214+j*138+17*(t-P['fatbass'][0]),[214,392,186][j],0) for j in range(3)] 
    y0=G-104+sh*.5; 
    hull=cr([(x-222,y0+6),(x-196,y0-62),(x-110,y0-86),(x+110,y0-86),(x+190,y0-56),(x+222,y0+6),(x+190,y0+66),(x+110,y0+90),(x-110,y0+90),(x-196,y0+66)],True,7); d.shape(A([(x-206,y0-12),(x-244,y0-44),(x-244,y0+44),(x-206,y0+14)]),'bordeaux',pi/2,'encre',2.2,1.9,-1); d.line([(x-243,y0),(x-206,y0)],'encre',1.8); d.fill(hull,'grisf',0,2.3,-1); inn=(hull-[x,y0])*[.90,.84]+[x,y0]; d.patch(inn,hexl('#E9DDC3')); d.line(close(hull),'encre',3); d.line(close(inn),'encre',2.2)
    d.shape(cr([(x-52,y0-84),(x-44,y0-126),(x-38,y0-132),(x+18,y0-132),(x+25,y0-126),(x+36,y0-84)],False,4),'grisf',pi/2,'encre',2.5,2.2,-1); d.line([(x-47,y0-112),(x+29,y0-112)],'encre',5); d.line([(x-46.4,y0-112),(x+28.6,y0-112)],'or_',3); [(d.shape(ell(x-26+k*18,y0-99,5.4,5.4,n=16),'paille',0,'encre',1.8,1.3,-1)) for k in range(3)]; d.line([(x-10,y0-128),(x-10,y0-160),(x+14,y0-160)],'encre',8); d.line([(x-10,y0-128),(x-10,y0-160),(x+14,y0-160)],'gris',4.6)
    pr_=t*14; [d.shape(cr([(x-250,y0),(x-259,y0+22*math.sin(pr_+k*pi)),(x-254,y0+38*math.sin(pr_+k*pi)),(x-246,y0+24*math.sin(pr_+k*pi))],True,4),'or_',0,'encre',1.8,1.5,-1) for k in(0,1)]; d.shape(ell(x-251,y0,5,6,n=12),'cuivre',0,'encre',1.8,1.3,-1)
    hc=(hull-[x,y0])*[.95,.92]+[x,y0]; [d.flat(ell(hc[i][0],hc[i][1],1.9,1.9,n=9),'gris',0,1) for i in range(0,len(hc),3)]
    # enceintes
    for s in(-1,1):
        ex=x+s*142; d.shape(rect(ex-31,y0-46,62,110),'noir',pi/2,'encre',2.4,2,-1)
        for yy,r in((-18,15),(30,23)): r2=r*(1+.16*beat); d.shape(ell(ex,y0+yy,r2,r2,n=26),'gris',0,'encre',2,1.7,-1); d.shape(ell(ex,y0+yy,r2*.45,r2*.45,n=16),'grisf',0,'encre',1.6,1.3,-1)
        if beat>.35: [d.line(arc(ex-s*20,y0+16,40+14*k,40+14*k,150 if s>0 else -30,210 if s>0 else 30,9),'garance',3*min(1,(beat-.35)/.2)) for k in range(1,3)]
    # Fatbass et ses platines
    person(d,x,y0+72,LOOK['fatbass'],1.0,near=(44,-88+4*beat),far=(-44,-88-4*o(.5)),fb=-1,nk='open',fk='open',na=.9,fa=2.3,noleg=True,hip=(0,-46),mouth='rire' if crk<.2 else 'open',tilt=.13*o(2*BP),eye=(0,.6) if crk<.2 else (1.4*o(.6),-1),brow=0 if crk<.2 else 2,bob=3*beat)
    d.shape(rect(x-86,y0+26,172,48),'noir',0,'encre',2.4,2,15); 
    for s in(-1,1): d.shape(ell(x+s*46,y0+28,30,9,n=26),'grisf',0,'encre',2,1.6,-1); d.flat(ell(x+s*46,y0+28,9,3,n=14),'garance',0,1.2); a=t*9; d.line([(x+s*46,y0+28),(x+s*46+26*math.cos(a),y0+28+7*math.sin(a))],'gris',1.4)
    text(d,'FATBASS',x,y0+45,17,'or_',2.8,'m')
    if crk>0: # la coque lache
        lv=y0+72-46*crk
        for (u,v,dx) in((-92,-78,1),(84,-80,-1),(112,78,-1),(-66,80,1)):
            cx,cy=x+u,y0+v; sg=1 if v<0 else -1; d.line(A([(cx-6,cy-7*sg),(cx+5,cy-2*sg),(cx-4,cy+4*sg),(cx+4,cy+9*sg)]),'encre',3.2)
            for k in range(3): 
                ln=ea(pr(t,c0+.1*k,c0+.35+.1*k)); wv=2.4*math.sin(t*19+k*2)
                q_=cr([(cx,cy+7*sg),(cx+dx*(10+12*k)+wv,cy+(20+4*k)*sg if sg>0 else cy-30-6*k),(cx+dx*(20+20*k)-wv,(lerp(cy,lv,.62) if sg>0 else cy-34-5*k)),(cx+dx*(27+25*k)+wv,lv+3)],n=7); d.line(q_[:max(2,int(len(q_)*ln))],['bleu','ciel','bleu'][k],5.4-k)
        lv=y0+72-46*crk; xs=np.linspace(x-196,x+196,40); w=np.clip(1-np.abs((xs-x)/199)**3.4,0,1)**(1/3.4); top=lv+3*np.sin(xs*.08+t*8); bot=y0+75*w; m=bot>top+2
        if m.sum()>4: d.fill(np.vstack([np.stack([xs[m],top[m]],1),np.stack([xs[m],bot[m]],1)[::-1]]),'bleu',0,2.2,13); d.line(np.stack([xs[m],top[m]],1),'creme',2.6)
GS[4].dy(g_fat,(P['fatbass'][0]-.75,1.4))
def g_jox(d,t):
    x=GC[5]; o=lambda per,ph=0:math.sin(t*2*pi/per+ph); tj=P['jox'][0]+.75; T_=2.35; u=(t-tj)/T_
    # le panier de Groinball
    d.shape(rect(x+176,G-262,16,262),'brun',pi/2,'encre',2.4,2.1,14); d.shape(rect(x+160,G-292,12,64),'creme',pi/2,'encre',2.2,1.9,-1); d.line(arc(x+130,G-238,28,7,0,360,24),'encre',6.4); d.line(arc(x+130,G-238,28,7,0,360,24),'or_',3.8); [d.line([(x+104+k*10.6,G-234),(x+112+k*7.4,G-196)],'creme',1.8) for k in range(6)]; d.line([(x+110,G-214),(x+150,G-214)],'creme',1.6)
    air=0<u<1; Yj=G-(0 if not air else 4*u*(1-u)*760); cr_=30*ea(pr(t,tj-.45,tj-.08))*(1-ea(pr(u,0,.045))) if u<.5 else 34*ea(pr(t,tj+T_-.02,tj+T_+.10))*(1-ea(pr(t,tj+T_+.16,tj+T_+.65))); av_=ea(pr(u,0,.05))*(1-ea(pr(u,.95,1)))
    if not air or Yj>-260:
        person(d,x-6,Yj,LOOK['jox'],1.22,hip=(0,-90+cr_),near=(44,-190+cr_*2.8),far=(-34,lerp(-110+cr_,-80,av_)),nk='open',fk='open',nf=(14+16*av_,-30*av_),ff=(-14-12*av_,-6*av_),mouth='smile' if not air else 'open',eye=(0,-1) if u<=0 else (0,0),lean=.10*(cr_/30),na=-1.2,
           hold_near=lambda d,h,a:(d.shape(ell(h[0]+9,h[1]-17,15,15,n=24),'brique',.6,'encre',2.2,1.8,-1),d.line(arc(h[0]+9,h[1]-17,15,6,0,180,10),'encre',1.6),d.line([(h[0]+9,h[1]-32),(h[0]+9,h[1]-2)],'encre',1.6)))
    if u>=1 and u<1.25: k=(u-1)/.25; [d.line([(x-6+s*(36+44*k),G-2),(x-6+s*(50+60*k),G-14-10*k)],'brun',.3+3.4*(1-k)) for s in(-1,1)]
    # la foule attend
    hy=max(-1.8,min(.4,(Yj-300)/120)); up=ea(pr(t,tj,tj+.35))*(1-ea(pr(t,tj+T_-.25,tj+T_)))
    for j,px in enumerate((x-222,x-174,x-126,x+110,x+226)): 
        w=ea(pr(t,tj+1.25,tj+1.55))*(1-ea(pr(t,tj+T_-.6,tj+T_-.3)))*(j==1); person(d,px,G+6,q(880+j),.80,flip=px>x,near=(28-6*w,-88-42*w),far=(-28,-76),nk='open',eye=(0,-1.8*up),tilt=-.24*up,mouth='open' if (up>.5 and j%2) or u>1 else 'line',brow=1.6*up)
GS[5].dy(g_jox,(P['jox'][0]-.75,1.2))
# ================================================================= 13. retenez leurs visages
L0=14860
sc=Scene(14320,15300); sc.st(lambda d:(ground(d,14320,15300,G,41),d.fill(rect(14450,G-66,760,70),'gris',0,2.2,-1),joints(d,14450,G-62,760,66,'grisf',16,30,1.4),d.line(close(rect(14450,G-66,760,70)),'encre',2.4),d.shape(rect(14442,G-72,776,9),'or_',0,'encre',2.1,1.8,-1)),(P['retenez'][0]-1.7,1.0))
LN=['ponio','brandon','maxime','chou','bjorn','pierrick','alvarez','viteau']; LB=['stanley','kevin','john','bernis','fatbass','jox']
def s13(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph); st=pr(t,P['retenez'][0],P['retenez'][0]+.5)
    for i,k in enumerate(LB): person(d,L0-300+i*120,G-70,LOOK[k],1.10,near=(40,-104),far=(-34,-80),nk='grip',eye=(0,0),brow=-1.7*st,flip=i>2,hold_near=(lambda d,h,a:fork(d,(h[0]+3,h[1]),-pi/2,116,'or_',150,4.4)) if i%2==0 else (lambda d,h,a:louche(d,(h[0]+3,h[1]),-pi/2,104,150)),tilt=.02*o(2.3,i))
    for i,k in enumerate(LN):
        x=L0-343+i*98; fr=(lambda d,B:assiette(d,14,-84,37,'paille','bordeaux',em=1)) if k=='bjorn' else None
        person(d,x,G+4,LOOK[k],1.10,near=(38,-98) if k!='bjorn' else (20,-76),far=(-30,-78),nk='grip',brow=-1.7*st,flip=i>3,front2=fr,hold_near=None if k=='bjorn' else ((lambda d,h,a:louche(d,(h[0]+3,h[1]),-pi/2,92,98)) if i%2==0 else (lambda d,h,a:fork(d,(h[0]+3,h[1]),-pi/2,100,'gris',98,4))),tilt=.02*o(2.1,i))
sc.dy(s13,(P['retenez'][0]-1.25,1.35))
# ================================================================= 14. Kenny
KX=15760
sc=Scene(15300,16700); sc.st(lambda d:(ground(d,15300,16700,G,43,('bordeaux','or_','brique')),arche(d,KX-330,KX+330,144,G,'or_','bordeaux')),(P['kenny'][0]-1.8,1.4))
sc.st(*titre("KENNY",KX,P['kenny'][0]+.55,.9,y=76,h=40,col='bordeaux',w=4.8))
TKN=P['kenny2'][0]; TC=P['conge'][0]; TF=P['frappe'][0]
def s14(d,t):
    o=lambda per,ph=0:math.sin(t*2*pi/per+ph); act=ea(pr(t,TKN-.3,TKN+.5))*(1-ea(pr(t,TC-.1,TC+.35))); off=t>TC+.75; rep=t>P['conge'][1]+.25; off=off and not rep
    # mur de moniteurs
    for j,(u,v) in enumerate(((66,0),(134,0),(202,0),(100,-58),(168,-58),(134,-116),(270,0),(236,-58))):
        if off: ecran(d,KX+u+20,G-96+v,1.02,txt=None)
        else: ecran(d,KX+u+20,G-96+v,1.02,txt=[8+int(30*abs(math.sin(t*(2+act*5)+j*1.7+m*1.9))) for m in range(5)],glow=['sauge','or_','ciel'][j%3])
    d.shape(rect(KX-10,G-98,330,13),'or_',0,'encre',2.4,2,16); [d.shape(rect(KX+x,G-85,13,85),'brun',pi/2,'encre',2,1.8,-1) for x in(6,150,296)]
    # les tickets : le rouleau sans fin
    n=30; s=np.linspace(0,1,n); sp=t*(1.2+7*act); xs=KX+54-150*s-60*s*s; ys=G-104+np.where(s<.35,s*70,24+(s-.35)*132)+6*np.sin(s*20-sp)*s; c=np.stack([xs,np.minimum(ys,G-6)],1); d.fill(np.vstack([c,c[::-1]+[4,17]]),'creme',pi/2,1.8,-1); d.line(np.vstack([c,c[::-1]+[4,17],c[:1]]),'encre',1.8); [d.line([c[i]+[2,5],c[i]+[3,12]],'gris',2) for i in range(1,n,2)]
    # la pyramide de chopes
    nb=3+19*ea(pr(t,TKN+2.6,TC-.2)); k=0
    for row in range(6):
        for m in range(6-row):
            if k<nb-.06: chope(d,KX-292+m*31+row*15.5,G-row*39-16*(1-min(nb-k,1)),.86*bou(nb-k),fill=0 if (k*7)%3 else .3,foam=0.0 if (k*7)%3 else .3,flip=False)
            k+=1
    # Kenny
    w=t*(9 if act>.1 else 1.5); knock=t>TF+.55; dr=max(0,math.sin((t-TKN)*2*pi/1.15))*act; 
    cg=ea(pr(t,TC-.25,TC+.3)); sur=ea(pr(t,TF+.5,TF+.8)); u=ea(pr(t,TC+.9,TC+1.3))*(1-sur); dk=max(dr,u)     # conge : il se pose et boit ; on frappe : il baisse sa chope
    person(d,KX-46,G,LOOK['kenny'],1.33,near=(lerp(46+10*math.cos(w),49,cg),lerp(-112+7*math.sin(w*1.7)*act,-84,cg)),far=(3+18*dk,-82-74*dk),fk='grip',fb=1,fa=-.5,avant=True,nk='open' if cg<.5 else 'lache',na=lerp(.5,.75,cg),hold_far=lambda d,h,a:chope(d,h[0]+7+4*dk,h[1]+15,.78,tilt=-.62*dk),eye=(max(act,1.7*sur),.4*act),mouth='open' if dk>.6 else ('smile' if act<.1 and cg<.5 else 'line'),lean=.05*act,blink=(u>.5) or (t%2.3)<.1,brow=1.7*sur,tilt=.03*o(1.3)*(1-sur)+.05*sur)
    # les gens de derriere : ils trinquent, se figent quand le pays s'arrete, puis se tournent vers la porte
    if t>TKN-1:
        ar=ea(pr(t,TC+.6,TC+.85)); a_=7*min(t,TC+.85); i0=d.mark()
        for j in range(3):
            s_=math.sin(a_+j); m_=1-ar; fx=(20*ar+(9+12*s_)*m_)*(1-.5*sur)
            person(d,KX+385+j*47,G,q(900+j),.96,flip=j!=1,near=(26+8*j,-120+13*s_*m_+(24*sur if j else 0)),far=(-30,-86+8*j*ar-9*s_*m_),nk=['grip','open','fist'][j],fk='open',mouth='open' if ar>.5 else 'smile',brow=2*ar,eye=((-1.7 if j!=1 else 1.7)*sur,0),nf=(fx,0),ff=(-fx,0),hold_near=(lambda d,h,a:chope(d,h[0]+4,h[1]+13,.75,fill=.35,foam=.3)) if j==0 else None)
        d.sew(i0,pr(t,TKN-1,TKN+.1),.6)
sc.dy(s14,(P['kenny'][0]-1.0,1.5))
# la porte et le messager
DX=16330
def s14b(d,t):
    if t<TC+1.8: return
    kn=[TF+.62,TF+.95,TF+1.28]; k=max([0]+[1-abs(t-x)/.11 for x in kn if abs(t-x)<.11]); kv=max([0]+[1-(t-x+.04)/.26 for x in kn if -.04<t-x<.22]); i0=d.mark()
    d.push(DX,G,.010*k*(1 if int(t*24)%2 else -1)); d.shape(np.vstack([[(-66,0),(66,0)],arc(0,-196,66,58,0,-180,22)]),'gris',pi/2,'encre',2.6,2.3,14); d.shape(np.vstack([[(-50,0),(50,0)],arc(0,-190,50,46,0,-180,20)]),'brun',pi/2,'encre',2.4,2.4,17); [d.line([(u,-4),(u,-222)],'brunf',2.2) for u in(-25,0,25)]; [d.line([(-49,-v),(20,-v)],'encre',5) for v in(52,168)]; d.shape(ell(32,-108,6,6,n=14),'or_',0,'encre',1.8,1.3,-1); d.pop()
    if not hasattr(s14b,'k'): s14b.k=dict(skin='noir',hair='capuche',top='bordeaux',trim='or_',cuff='or_',kind='robe',g=1.16,hose='noir',belt='or_')
    messager(d,DX+128,k,t); d.sew(i0,pr(t,TC+1.8,TC+3.2),.7)
    if kv>.1: [d.line([(DX+36+(15+10*(1-kv))*math.cos(a),G-172+(15+10*(1-kv))*math.sin(a)),(DX+36+30*math.cos(a),G-172+30*math.sin(a))],'garance',3.6*kv**.5) for a in(-2.75,-2.1,-1.45,2.75)]
def messager(d,x,k,t):
    """l'huissier du Conseil : robe a manches cloches, capuche vide, convocation scellee."""
    d.push(x,G,0,1.36,True); 
    hem=np.stack([np.linspace(-50,50,17),1.5+2.2*np.cos(np.linspace(0,6*pi,17))-2.4*np.abs(np.linspace(-1,1,17))],1); ro=cr([(-24,-154),(-33,-140),(-34,-96),(-41,-44)]+[tuple(z) for z in hem]+[(41,-44),(33,-96),(31,-140),(23,-154),(0,-160)],True,4); d.fill(ro,'bordeaux',pi/2,2.1,14)
    c=cr(hem+[0,-10],n=4); b_=cr(hem+[0,-1],n=4); d.fill(np.vstack([c,b_[::-1]]),'or_',0,1.7,-1); d.line(c,'encre',1.4); d.line(close(ro),'encre',2.6)
    [d.line(cr(q_,n=6),'encre',1.6) for q_ in([(-22,-118),(-25,-66),(-33,-12)],[(-10,-108),(-10,-60),(-17,-11)],[(4,-92),(5,-52),(1,-10)],[(16,-108),(18,-60),(19,-11)],[(26,-112),(29,-62),(35,-12)])]
    # bras tendu vers la porte : manche cloche
    s0_=np.array([17,-141.]); e0=np.array([39,-120.]); w0=np.array([60+5*k,-126.]); mch=fus([seg(s0_,e0,(12,12)),seg(e0,w0,(12,11)),A([e0+[-6,6],w0+[1,-9],w0+[4,9],w0+[-3,25],e0+[4,18]])],2.4); hand(d,w0[0]+6,w0[1]+.6,0,'fist','gris',1.25)
    d.fill(mch,'bordeaux',.25,1.9,11); [d.line(z,'encre',2.3) for z in reste(mch,ro,s0_,17)]; q_=cr([w0+[1,-9.4],w0+[4.4,8],w0+[-2.4,25]],n=5); d.line(q_,'encre',5); d.line(q_,'or_',2.8); d.line(cr([e0+[-2,3],e0+[6,9],w0+[-8,10]],n=5),'encre',1.4)
    # convocation : parchemin roule, ruban, sceau au groin
    px,py=29,-132; d.shape(cr([(px-14,py),(px+14,py-1),(px+13,py+34),(px+15,py+66),(px-13,py+67),(px-15,py+33)],True,2),'creme',pi/2,'encre',2,1.7,-1); [d.shape(ell(px,py+v,16.4,3.8,n=18),'paille',0,'encre',1.7,1.4,-1) for v in(-1,67)]
    [d.line([(px-9,py+10+j*7),(px-9+l_,py+10+j*7)],'grisf' if j else 'garance',1.7 if j else 2.4) for j,l_ in enumerate((17,18,14,18,11))]; [d.line(cr([(px+4+s*2,py+52),(px+4+s*5,py+66),(px+4+s*4,py+78)],n=4),'garance',3.4) for s in(-1,1)]; d.shape(ell(px+4,py+52,7.6,7.6,n=18),'garance',0,'encre',1.7,1.3,-1); d.line(close(ell(px+4,py+52,4,3,n=12)),'bordeaux',1.3); [d.flat(ell(px+4+s*1.5,py+52,.9,1.2,n=7),'bordeaux',0,.9) for s in(-1,1)]
    # bras qui tient l'acte
    s1_=np.array([-17,-139.]); e1=np.array([-13,-104.]); w1=np.array([11,-99.]); m2=fus([seg(s1_,e1,(12,12)),seg(e1,w1,(12,10.4)),A([e1+[-4,8],w1+[0,-8.6],w1+[3,8],w1+[-3,23],e1+[2,18]])],2.4); hand(d,w1[0]+6,w1[1],-.05,'grip','gris',1.2); d.fill(m2,'bordeaux',.7,1.9,11); [d.line(z,'encre',2.3) for z in reste(m2,ro,s1_,17)]; q_=cr([w1+[0,-9],w1+[3.6,7],w1+[-2.6,23]],n=5); d.line(q_,'encre',5); d.line(q_,'or_',2.8)
    # capuche : pelerine, puis cagoule a pointe
    pe=cr([(-34,-136),(-26,-152),(-12,-160),(14,-160),(27,-151),(34,-137),(20,-131),(3,-125),(-16,-130)],True,5); d.shape(pe,'bordeaux',.1,'encre',2.3,1.9,-1); d.line(cr([(-31,-137.6),(-15,-133),(3,-128.6),(19,-134),(31,-139)],n=6),'or_',2.4)
    ca=cr([(-21,-150),(-26,-172),(-34,-186),(-40,-197),(-24,-200),(-9,-213),(9,-216),(23,-205),(28,-186),(26,-166),(19,-151),(0,-146)],True,6); d.fill(ca,'bordeaux',1.2,2,12); d.line(close(ca),'encre',2.5); d.line(cr([(-18,-156),(-21,-176),(-13,-196),(2,-207)],n=6),'encre',1.4); d.line(cr([(-34,-193),(-25,-186),(-20,-176)],n=5),'encre',1.3)
    vi=cr([(0,-154),(-5,-168),(-3,-186),(8,-200),(19,-191),(23,-174),(20,-160),(12,-151)],True,6); d.fill(vi,'noir',pi/2,1.7,-1); d.line(close(vi),'encre',5.4); d.line(close(vi),'or_',3)
    d.pop()
sc.dy(s14b)
# ================================================================= le fil casse
FX,FY,FH=DX-236,82,30
_tf=DL(); text(_tf,'ICI KENNY EST CONVOQ',FX,FY,FH,'garance',4); _TF=[(h,q_) for h,q_ in _tf.e]; _lf=np.array([np.hypot(*np.diff(q_,axis=0).T).sum() for h,q_ in _TF]); _cf=np.r_[0,np.cumsum(_lf)]
TS0,TS1=TF+1.55,TF+3.35                                               # couture, puis rupture
def finL(t): return _cf[-1]*ea(pr(t,TS0,TS1))**.9
def tipf(L):
    L=min(max(L,0),_cf[-1]-1e-3); i=int(np.searchsorted(_cf,L,'right')-1); p=_TF[i][1]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return np.array([np.interp(L-_cf[i],s,p[:,k]) for k in(0,1)])
def couture_fin(d,t):
    if t<TS0-.4: return
    L=finL(t); 
    for i,(h,q_) in enumerate(_TF):
        if L<=_cf[i]: break
        h=h.copy(); h[9]=min((L-_cf[i])/_lf[i],1); d.e.append((h,q_))
    if t<TS1:
        p=tipf(L); prev=tipf(L-7); z=1-ea(pr(t,TS0-.4,TS0+.05)); aiguille(d,p+np.array([330,-190])*z,(t*7)%1,prev if z<=0 else p+np.array([330,-190])*z,-.8,58,'garance',4,13,1.0)
    else: # rupture : le bout de fil retombe, l'aiguille chute et pend
        u=t-TS1; p=tipf(_cf[-1]); sw=math.sin(u*7)*math.exp(-u*1.2)*16; q_=cr([p,p+[10+sw*.3,18],p+[4+sw*.8,44],p+[12+sw,66]],n=10); d.shadow(q_+[4,5],3,.35); d.loose(q_,'garance',2.7)
        yy=min(130*u+900*u*u,340); a=-.8+u*7; e=p+[44+30*u,-10+yy]
        if yy<330: aiguille(d,e,.2,e+[30*math.cos(a+3),40*math.sin(a)],a,58,'garance',4,8,.4)
# ================================================================= ceux qui furent convoques : broderies decousues
UX=21000
def fantome(d,x,seed,nom,sc=1.25):
    """un personnage defait : il ne reste que les trous d'aiguille, et quelques bouts de fil."""
    e=DL(); person(e,x,G,q(960+seed),sc,near=(34,-96),far=(-32,-84),flip=bool(seed%2)); r=np.random.default_rng(seed); 
    L_=[q_ for h,q_ in e.e if h[0]==3 and h[11]>1.55 and len(q_)>6]
    for q_ in L_:
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(q_,axis=0).T))]; n=int(s[-1]/6.2)
        for u in (np.arange(n)+.5)*6.2: 
            px,py=np.interp(u,s,q_[:,0]),np.interp(u,s,q_[:,1]); d.flat(ell(px,py,.95,.95,n=7),'brun',0,1)
        if r.random()<.36 and n>6 and q_[:,1].mean()<G-34:
            u0=r.uniform(0,s[-1]*.7); uu=np.linspace(u0,u0+r.uniform(8,22),6); d.line(np.stack([np.interp(uu,s,q_[:,k]) for k in(0,1)],1),['garance','encre','bleu','or_'][r.integers(4)],2.4)
            p=np.array([np.interp(u0,s,q_[:,k]) for k in(0,1)]); c=cr([p,p+[r.uniform(-9,9),12],p+[r.uniform(-14,14),26],p+[r.uniform(-10,16),r.uniform(34,52)]],n=8); d.shadow(c+[3,4],2.6,.3); d.loose(c,['garance','encre','bleu','or_'][r.integers(4)],2.0)
def sU(d):
    ground(d,UX-700,UX+1500,G,51,('grisf','gris','brun'))
    for i in range(6):
        x=UX-250+i*330; arche(d,x-140,x+140,150,G,['or_','cuivre','or_','cuivre'][i%4],['bordeaux','nuit','grisf','vert'][i%4]); fantome(d,x,i,'')
        text(d,['ICI YVON FUT CONVOQUÉ','ICI MARTHE FUT CONVOQUÉE','ICI GONTRAN FUT CONVOQUÉ','ICI ODILE FUT CONVOQUÉE','ICI LÉONCE FUT CONVOQUÉ','ICI BERTHE FUT CONVOQUÉE'][i],x,96,13.6,'nuit',2.1,'m')
sc=Scene(UX-700,UX+1600); sc.st(sU); sc.st(lambda d:bordure(d,UX-826,UX+1652,6,62,1)); sc.st(lambda d:bordure(d,UX-826,UX+1652,438,494,2))
# ================================================================= camera
K=[(5.35,440,250,2.16),(6.75,1215,250,2.2),(8.0,1290,252,2.3),(9.3,1800,250,2.2),(12.3,1900,250,2.3),(14.0,2790,250,2.16),(17.2,2960,250,2.2),(18.7,3400,256,2.16),(21.1,3455,256,2.25),(22.8,4120,250,2.2),(27.3,4170,250,2.35),(29.75,4260,250,2.35),
 (30.75,4760,256,2.2),(32.4,5760,256,2.2),(34.2,6400,250,2.2),(36.4,6440,250,2.25),(39.4,6680,250,2.2),(42.8,6840,250,2.2),(44.4,7480,248,2.16),(47.0,7515,246,2.28),(48.3,8220,248,2.16),(50.4,8262,246,2.26),(52.0,8950,250,2.16),(56.6,9075,252,2.3),
 (58.1,9740,250,2.16),(60.5,9790,252,2.24),(61.9,10530,250,2.16),(64.4,10575,250,2.26),(66.0,11125,300,3.0),(67.9,11140,302,3.2),(69.2,GC[0],250,2.3),(73.9,GC[0]+16,252,2.42),(75.2,GC[1],250,2.3),(80.4,GC[1]+16,252,2.42),(81.6,GC[2],250,2.24),(85.2,GC[2]+12,254,2.34),
 (86.5,GC[3],250,2.3),(90.4,GC[3]+10,250,2.4),(91.6,GC[4],256,2.3),(95.9,GC[4]+12,264,2.42),(97.0,GC[5],250,2.18),(99.7,GC[5]+8,250,2.24),(101.2,14760,262,2.4),(102.7,14900,250,2.7),(104.1,KX-10,250,2.24),(112.3,KX+6,252,2.36),(113.6,KX+92,252,2.14),(115.9,KX+110,252,2.18),(117.3,DX+10,250,2.3),(118.3,DX+6,248,2.36)]
_K=np.array(K,float); _px,_py=[PchipInterpolator(_K[:,0],_K[:,k]) for k in(1,2)]; _ps=PchipInterpolator(_K[:,0],np.log(_K[:,3]))
TCUT=TS1+.95                                                          # la suite est dans la salle (salle.py)
def camera(t):
    if t<K[0][0]:
        p,_=tip(titleL(t)); u=ea(pr(t,.5,5.2)); s=math.exp(lerp(math.log(9.0),math.log(K[0][3]),u**1.15)); w=ea(pr(t,1.4,4.9)); return lerp(p[0]+4,K[0][1],w),lerp(p[1]-2,K[0][2],w),s
    if t<K[-1][0]-.1 : return float(_px(t)),float(_py(t)),float(math.exp(_ps(t)))
    a=np.array([K[-1][1],K[-1][2],math.log(K[-1][3])]); p=tipf(finL(min(t,TS1))); u=ea(pr(t,TS0-.35,TS0+.85)); b=np.array([p[0]+14,p[1]+34,math.log(4.6)]); r=a*(1-u)+b*u; return r[0],r[1],math.exp(r[2])
def extra(t,view):
    """aiguilles, par-dessus tout."""
    d=DL()
    if t<T0B+.02:
        p,i=tip(titleL(t)); pv,_=tip(titleL(t)-11); aiguille(d,p,(t*6.5)%1,pv)
    elif t<T0B+.7:                                                    # l'aiguille s'en va
        u=(t-T0B)/.7; p,_=tip(1e9); e=p+[260*u*u,-330*u*u]; aiguille(d,e,.5,p,slack=1-u)
    if t>TS0-.5 and t<130: couture_fin(d,t)
    return d.arr(view) if d.e else np.zeros(0,np.float32)
def image(t,W=1920,H=1080,SS=2,cam_=None):
    cx,cy,s=cam_ or camera(t); k=W/1920; w,h=1000/s*1.06,560/s*1.06; view=(cx-w,cy-h,cx+w,cy+h); s0.t=t
    a=frame_list(t,view); b=extra(t,view); a=np.concatenate([a,b]) if len(b) else a
    z=1-ea(pr(t,TS0,TS1)) if t<130 else 1; rot=(.0035*math.sin(t*.37)+.002*math.sin(t*.91))*z; return render(a,cam(cx,cy,s*k,rot,.035*z*math.sin(t*.23),.03*z*math.sin(t*.31+1),W,H,.11,t),W,H,SS),s
