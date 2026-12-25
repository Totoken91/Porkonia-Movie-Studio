"""gens.py : personnages articules facon Bayeux, tetes ressemblantes, mains, cochons."""
from fig import *
pi=math.pi
# ---------------------------------------------------------------- formes : fusion propre de morceaux (un seul contour, creux arrondis)
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
def _pg(p):
    q=Polygon(np.asarray(p)); return q if q.is_valid else q.buffer(0)
def fus(ps,r=1.6,op=0,tol=.12):
    """union de polygones ; r arrondit les creux (coude, aine, encolure), op arrondit les pointes."""
    u=unary_union([_pg(p) for p in ps])
    if r: u=u.buffer(r,quad_segs=5).buffer(-r,quad_segs=5)
    if op: u=u.buffer(-op,quad_segs=5).buffer(op,quad_segs=5)
    if u.geom_type!='Polygon': u=max(u.geoms,key=lambda g:g.area)
    return np.asarray(u.simplify(tol).exterior.coords)[:-1]
def seg(a,b,w):
    """troncon droit fusele, bouts ronds ; w : rayons du debut a la fin."""
    a,b=np.asarray(a,float),np.asarray(b,float); u=b-a; L=np.hypot(*u)+1e-6; u=u/L; n=np.array([-u[1],u[0]]); m=max(len(w)*3,8); t=np.linspace(0,1,m); w_=PCH(np.linspace(0,1,len(w)),w,t); c=a+np.outer(t,b-a); an=math.atan2(n[1],n[0]); h=np.linspace(0,pi,9)[1:-1]
    e1=b+w_[-1]*np.stack([np.cos(an-h),np.sin(an-h)],1); e0=a+w_[0]*np.stack([np.cos(an+pi-h),np.sin(an+pi-h)],1); return np.vstack([c+n*w_[:,None],e1,(c-n*w_[:,None])[::-1],e0])
def PCH(x,y,t):
    if len(x)<3: return np.interp(t,x,y)
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(x,y)(t)
def reste(p,hors,c,R):
    """morceaux du contour ferme p a dessiner : tout sauf ce qui est a la fois dans le polygone hors et a moins de R de c (raccord d'epaule, de cuisse, de cou)."""
    q=np.vstack([p,p[:1]]); d_=np.hypot(*np.diff(q,axis=0).T); s_=np.r_[0,np.cumsum(d_)]; m=max(int(s_[-1]/1.1),24); u=np.linspace(0,s_[-1],m,endpoint=False); z=np.stack([np.interp(u,s_,q[:,k]) for k in(0,1)],1)
    H=_pg(hors); from shapely import contains_xy
    k=~(contains_xy(H,z[:,0],z[:,1])&(np.hypot(*(z-np.asarray(c)).T)<R))
    if k.all(): return [np.vstack([z,z[:1]])]
    if not k.any(): return []
    i0=int(np.argmin(k)); z=np.roll(z,-i0,0); k=np.roll(k,-i0); o=[];cur=[]
    for a,b in zip(z,k):
        if b: cur.append(a)
        elif len(cur)>2: o.append(np.array(cur)); cur=[]
        else: cur=[]
    if len(cur)>2: o.append(np.array(cur))
    return o
# ---------------------------------------------------------------- mains
def skin(d,p,sk,ang=pi/2,tw=1.5):
    if sk is None: d.patch(p,hexl('#EBDCC0'))
    else: d.flat(p,sk,ang,tw)
def hand(d,x,y,ang,kind='fist',sk=None,s=1.0,flip=1):
    """ang : direction de l'avant-bras. open : paume ouverte ; lache : main detendue ; grip : poing serre sur un manche ; point : index tendu."""
    d.push(x,y,ang,s)
    if flip<0: d.M[-1]=d.M[-1]@np.diag([1,-1,1.])
    li=[]
    if kind=='open':
        P=[ell(3,0,5.8,5.0,n=18),seg((-4,0),(2,0),(3.8,4.4)),seg((5,-2.8),(13.8,-6.8),(1.95,1.6)),seg((6,-1.1),(17.2,-2.9),(2.0,1.65)),seg((6,1.0),(17,1.5),(2.0,1.65)),seg((5,2.9),(13.8,5.4),(1.9,1.5)),fus([seg((.5,-2.6),(4.2,-8.0),(2.5,2.1)),seg((4.2,-8.0),(8.6,-10.6),(2.1,1.6))],.8)]; r=.35; li=[[(2.5,3.4),(5.5,1.6),(7.4,-1.6)]]
    elif kind=='point':
        P=[seg((-4,0),(3,0),(3.8,4.8)),ell(4.4,1.4,5.0,4.3,n=16),seg((5,-2.4),(18.5,-3.4),(2.1,1.6)),seg((1,-2.6),(8.4,-.2),(2.3,1.8))]; r=.5; li=[[(5.6,1.2),(9.0,1.0)],[(5.6,3.4),(8.4,3.4)],[(1.6,-.8),(5.4,.6),(8.4,1.0)]]
    elif kind=='lache':
        P=[seg((-4,0),(3,0),(3.8,4.9)),seg((3,-1.4),(13.0,-.6),(3.4,2.0)),seg((3,1.6),(12.0,2.8),(3.2,1.9)),fus([seg((0,-2.8),(4.4,-6.2),(2.3,1.9)),seg((4.4,-6.2),(8.4,-5.8),(1.9,1.5))],.6)]; r=.5; li=[[(6,-1.2),(13.2,-1.0)],[(6,1.0),(13.4,1.2)],[(6,3.0),(11.6,3.4)]]
    elif kind=='grip':
        P=[seg((-4,0),(2,0),(3.8,5.0)),fus([ell(5,-3.6,4.4,2.5,n=12),ell(5.4,-1.1,4.8,2.4,n=12),ell(5.2,1.5,4.6,2.4,n=12),ell(4.6,3.9,4.0,2.2,n=12)],.3)]; r=.4; li=[[(2.4,-2.4),(9.4,-2.4)],[(2.4,.2),(9.8,.2)],[(2.4,2.7),(9.0,2.7)]]
    else:
        P=[seg((-4,0),(2,0),(3.8,5.0)),cr([(0,-4.6),(5,-5.6),(9.4,-3.4),(9.6,1.6),(6.4,5.0),(0,4.8)],True,5)]; r=.6; li=[[(4.6,-2.6),(9.2,-2.0)],[(4.8,-.2),(9.6,.2)],[(4.4,2.2),(8.8,2.4)],[(.4,-1.2),(3.6,.6),(6.6,.2)]]
    p=fus(P,r,0,.05); skin(d,p,sk,0); d.line(close(p),'encre',1.55)
    for q in li: d.line(cr(q,n=4) if len(q)>2 else A(q),'encre',1.0)
    d.pop()
# ---------------------------------------------------------------- tetes : origine = base du cou, face tournee vers +x
def curls(d,cx,cy,rx,ry,n,col,seed=1,w=1.5,r0=3.2,amin=0,amax=360,ring=(.45,1.0)):
    r=np.random.default_rng(seed)
    for i in range(n):
        a=math.radians(r.uniform(amin,amax)); q=r.uniform(*ring); x,y=cx+rx*q*math.cos(a),cy+ry*q*math.sin(a); rr=r0*r.uniform(.7,1.25); a0=r.uniform(0,360)
        t=np.linspace(0,1,15); ang=np.radians(a0+t*400); rad=rr*(1-.62*t); d.line(np.stack([x+rad*np.cos(ang),y+rad*np.sin(ang)],1),col,w)
def cloud(cx,cy,rx,ry,n,amp,seed,a0=0,a1=360):
    """contour bosselee (cheveux crepus, nuages)."""
    a=np.radians(np.linspace(a0,a1,n*8,endpoint=(a1-a0)<360)); r=np.random.default_rng(seed); ph=r.uniform(-.25,.25,n+1); j=r.uniform(.85,1.15,n+1)
    k=(np.degrees(a)-a0)/(a1-a0)*n; i=np.minimum(k.astype(int),n); m=1+amp*(np.abs(np.sin(pi*k))**.7-.5)*j[i]; return np.stack([cx+rx*m*np.cos(a),cy+ry*m*np.sin(a)],1)
def head(d,look,mouth='line',eye=(0,0),brow=0,blink=False,fr=1):
    brow=-brow; sk=look.get('skin'); hc=look.get('haircol','noir'); hair=look.get('hair','bol'); hl=look.get('hairlite','grisf'); bd=look.get('beard'); fw=look.get('fw',1.0)
    dark=sk in('peauk','peaub','peaur'); 
    # cheveux derriere
    if hair=='afro':
        p=cloud(-3,-31,27,24,13,.16,4); d.fill(p,hc,.4,1.9,couch=-1); curls(d,-3,-31,25,22,58,hl,3,1.05,3.0); d.line(close(p),'encre',1.9)
    if hair=='locks':
        for i,(x,l) in enumerate([(-15,26),(-11,30),(-18,20),(-6,28)]): 
            q=[(x*.8,-32),(x-2,-20),(x-1,-32+l+8)]; d.line(cr(q,n=5),'encre',6.4); d.line(cr(q,n=5),hc,4.8)
        for x in(-9,-3,4,9): q=[(x*.7,-36),(x-5,-46),(x-13,-42)]; d.line(cr(q,n=5),'encre',6); d.line(cr(q,n=5),hc,4.4)
    if hair=='long': p=cr([(-14,-34),(-17,-18),(-15,-4),(-6,0),(0,-10),(-4,-30)],True); d.shape(p,hc,pi/2,'encre',1.8,1.9,-1)
    if hair=='voile': p=cr([(-15,-36),(0,-46),(16,-34),(15,-16),(10,4),(-14,8),(-19,-10)],True); d.shape(p,hc,pi/2,'encre',2,2,12)
    # cou
    nk=limb([(-2,8),(-1,-8)],[6.5*fw,6*fw]); skin(d,nk,sk); d.line([(-8*fw,7),(-7*fw,-5)],'encre',1.8); d.line([(4.5*fw,7),(4.6*fw,0)],'encre',1.8)
    # oreille + visage
    if look.get('goblin'):
        for (q) in ([(-10,-22),(-24,-31),(-40,-33),(-26,-20),(-11,-14)],): p=cr(q,True,5); skin(d,p,sk,0); d.line(close(p),'encre',1.7); d.line([(-14,-20),(-27,-27)],'encre',1.1)
    face=cr([(-13,-31),(-8,-39),(2,-41.5),(11,-37),(14*fw,-28),(14.6*fw,-20),(12.6*fw,-9),(8,-2),(3.5,.5),(-4,-1.5),(-11*fw,-9),(-13.6*fw,-20)],True,6)
    skin(d,face,sk); d.line(close(face),'encre',1.9)
    if look.get('goblin'): p=cr([(12,-22),(25,-30),(37,-33),(27,-19),(13,-15)],True,5); skin(d,p,sk,0); d.line(close(p),'encre',1.7)
    elif hair not in('voile','heaume'): 
        e=ell(-12.4*fw,-18.5,3,5.2,.1); skin(d,e,sk); d.line(close(e),'encre',1.5); d.line([(-12.6*fw,-21),(-11.6*fw,-17)],'encre',.9)
    # barbe
    if bd=='pleine': p=cr([(-12.6*fw,-20),(-12,-8),(-6,0),(3,4.5),(10,0),(14*fw,-9),(14.2*fw,-19),(11.6,-12.5),(8,-12.8),(4,-12),(0,-12.6),(-6,-11),(-9.5,-16)],True,5); d.fill(p,hc,pi/2,1.5,-1); d.line(cr([(-12.6*fw,-20),(-12,-8),(-6,0),(3,4.5),(10,0),(14*fw,-9),(14.2*fw,-19)],n=6),'encre',1.8); d.patch(ell(4.4,-7.6,4.4,1.9)) if sk is None else d.flat(ell(4.4,-7.6,4.4,1.9),sk)
    if bd=='longue': p=cr([(-12*fw,-18),(-11,-4),(-7,9),(1,20),(6,20),(11,8),(13.6*fw,-6),(13.6*fw,-17),(9,-12),(0,-12),(-7,-12)],True,5); d.shape(p,hc,pi/2,'encre',1.7,1.6,-1); [d.line(cr([(x,-3),(x*.9+1,6),(x*.6+2,14)],n=4),hl,1.1) for x in(-6,-1,4,8)]
    if bd=='bouc': 
        p=cr([(1,-3.4),(7,-3.6),(7.4,1),(4,4),(.6,1)],True,5); d.flat(p,hc,pi/2,1.4); d.line(cr([(-2,-9.2),(1.5,-11.6),(4.6,-10.6),(8,-11.8),(11.4,-9.6)],n=5),hc,2.5)
    if bd=='fine': d.line(cr([(-11.6*fw,-14),(-9,-5),(-3,-.6),(4,1.4),(9,-1.6),(13*fw,-9)],n=6),hc,2.2); d.line(cr([(-1,-9.6),(4.6,-11.2),(10.4,-9.8)],n=5),hc,1.7)
    if bd=='cirage': d.line(cr([(4.8,-11),(0,-9.2),(-6,-10),(-9.6,-14.5)],n=6),hc,2.6); d.line(cr([(4.8,-11),(9,-9.2),(14,-10.6),(17,-15)],n=6),hc,2.6)
    if bd=='moustache': d.line(cr([(-2.6,-8.6),(1,-11.4),(4.8,-10.4),(8.6,-11.4),(12,-8.8)],n=5),hc,3.2)
    # bouche
    my=-7.6 if bd!='longue' else -6.6
    mc='bordeaux' if not dark else 'noir'
    if mouth=='open': p=ell(4.6,my+.4,3.9,3.4); d.flat(p,'bordeaux',0,1.3); d.line(close(p),'encre',1.4); d.line([(2,my-1.6),(7.4,my-1.6)],'creme',1.3)
    elif mouth=='rire': p=cr([(-1.4,my-2),(4.6,my-1),(10.6,my-2.4),(8,my+3),(4.4,my+4.2),(1,my+2.8)],True,4); d.flat(p,'creme',pi/2,1.3); d.line(close(p),'encre',1.4)
    elif mouth=='smile': d.line(cr([(-.8,my-1.6),(2.6,my+.8),(6.8,my+.8),(10.2,my-2)],n=5),'encre',1.7)
    elif mouth=='sad': d.line(cr([(0,my+1.6),(4.6,my-.8),(9.4,my+1.4)],n=5),'encre',1.7)
    else: d.line([(.6,my),(5,my+.3),(9,my-.3)],'encre',1.7); d.line([(3,my+2.6),(6.6,my+2.6)],'encre',.9)
    # nez
    ns=look.get('nose',1.0); d.line(cr([(4.4,-24.5),(6.6,-18.5),(9.4*ns,-13.6),(7.4,-12.2),(4,-12.6)],n=5),'encre',1.5)
    # yeux
    for x,wd in((-2.6,4.3),(9.2,3.6)):
        y=-21.8
        if blink: d.line(cr([(x-wd,y),(x,y+1.4),(x+wd,y)],n=4),'encre',1.5); continue
        p=cr([(x-wd,y+.3),(x-1,y-2.7),(x+1.6,y-2.6),(x+wd,y),(x+1,y+2.1),(x-1.6,y+2)],True,4)
        d.flat(p,'creme',0,1.1); d.flat(ell(x+.7+eye[0]*1.7,y-.3+eye[1],1.75,1.95,n=12),'noir',0,1.0); d.line(cr([(x-wd-.6,y+.4),(x-1,y-3),(x+1.8,y-2.9),(x+wd+.5,y)],n=5),'encre',1.6); d.line(cr([(x-wd,y+.4),(x-1,y+2.2),(x+wd,y+.2)],n=5),'encre',.9)
    bw=look.get('brow',2.0); bc=hc if hair!='gris' else 'grisf'
    if sk in('peauk','peaub'): bc='noir'
    d.line(cr([(-8,-26.4+brow*1.2),(-3.4,-28.4),(1.4,-27+brow*1.8)],n=4),bc,bw); d.line(cr([(6,-27+brow*1.8),(9.6,-28.2),(13.2,-26.2+brow)],n=4),bc,bw)
    # cheveux devant
    if hair=='afro':
        p=np.vstack([cr([(-15,-20),(-11.5,-27),(-6,-30.5),(0,-30),(4,-32.5),(9,-30),(13.4,-29.5),(16.4,-23)],n=5),cloud(0,-33,18,13.5,6,.12,8,-8,-172)]); d.fill(p,hc,.4,1.9,-1); curls(d,0,-36,15,8,26,hl,9,1.05,2.7); d.line(cr([(-15,-20),(-11.5,-27),(-6,-30.5),(0,-30),(4,-32.5),(9,-30),(13.4,-29.5),(16.4,-23)],n=5),'encre',1.3)
    elif hair=='court':  # boucle court, dense, degrade sur les cotes
        p=np.vstack([cr([(-14.4,-19),(-12.6,-28),(-7,-32.5),(1,-33.4),(8,-32.6),(13,-30),(15,-25)],n=5),cloud(0,-34,16.5,13,9,.09,5,-8,-172)]); d.fill(p,hc,.5,1.6,-1); curls(d,0,-39,14,6,30,hl,4,1.0,1.9); d.line(cloud(0,-34,16.5,13,9,.09,5,2,-182),'encre',1.7)
    elif hair=='ras': p=np.vstack([cr([(-14.2,-21),(-12.4,-30),(-5,-34.4),(4,-35),(11,-33),(14.6,-26)],n=5),arc(.3,-29,14.8,13.6,-4,-172,16)]); d.flat(p,hc,pi/2,1.2); d.line(arc(.3,-29,14.8,13.6,0,-180,16),'encre',1.8)
    elif hair=='gomine': # Stanley : mi-long, plaque en arriere
        p=cr([(-13,-9),(-16.6,-20),(-15.6,-34),(-6,-44.5),(6,-44.5),(14.4,-36),(16,-26),(13,-31),(6,-35.6),(2,-34),(-5,-31),(-10.6,-25),(-11.4,-14)],True,5); d.shape(p,hc,.3,'encre',1.7,1.5,-1); [d.line(cr(q,n=8),hl,1.1) for q in([(9,-42.4),(-3,-42),(-12,-35),(-14.6,-22)],[(8,-39.4),(-2,-38.6),(-10,-32),(-13,-19)],[(6,-36.8),(-1,-35.4),(-8,-29.6)],[(10,-40.6),(13.6,-35),(14.6,-29)])]
    elif hair=='meche': # Alvarez : effile, sur le front
        p=cr([(-13,0),(-18,-14),(-18,-32),(-9,-45),(5,-47),(16,-39),(18.6,-24),(17,-6),(14,-14),(13.4,-24),(10,-21),(8,-29),(4,-22.5),(1,-30),(-3,-22),(-6,-30),(-9,-20),(-11,-12)],True,4); d.shape(p,hc,pi/2,'encre',1.6,1.5,-1); [d.line(cr(q,n=8),hl,1.1) for q in([(-2,-45),(-10,-36),(-14,-18)],[(3,-45),(8,-36),(15,-24)],[(0,-45),(1,-36),(-1,-28)])]
    elif hair=='banane': # John Pork, Brandon : volume releve
        p=cr([(-14,-17),(-16,-29),(-12,-41),(-2,-49),(9,-49.5),(16,-42),(15.6,-30),(13,-26),(11,-32),(3,-34.5),(-5,-33),(-10.6,-28),(-11.6,-20)],True,5); d.shape(p,hc,.9,'encre',1.7,1.6,-1); [d.line(cr(q,n=8),hl,1.1) for q in([(-9,-32),(-6,-42),(3,-46)],[(-1,-35),(2,-42),(10,-46)],[(6,-34),(9,-40),(14,-40)])]
    elif hair=='raie': p=cr([(-13.6,-17),(-15.6,-30),(-8,-42.5),(4,-45),(14,-38),(15,-26),(12,-31),(2,-35.6),(-6,-31),(-11,-24)],True,5); d.shape(p,hc,.5,'encre',1.7,1.5,-1); [d.line(cr(q,n=8),hl,1.1) for q in([(5,-43),(-5,-40.6),(-12,-33),(-13.6,-23)],[(5.4,-40),(-2,-37.8),(-9,-31)],[(6.4,-42.6),(11.6,-38),(13.6,-31)])]
    elif hair=='gris': p=cr([(-14,-16),(-15.4,-29),(-8,-42),(4,-44.4),(13.6,-38),(15,-27),(11,-33),(1,-36),(-7,-32),(-11.2,-23)],True,5); d.shape(p,'gris',pi/2,'encre',1.7,1.4,-1)
    elif hair=='bol': # coupe au bol a la normande : meches qui descendent du sommet, frange legerement ondulee
        p=cr([(-13.8,-14),(-15.8,-22),(-15.6,-31),(-9,-41.6),(1,-44.6),(10.6,-40.6),(15,-33),(15.2,-28.2),(12.2,-27.4),(9,-29),(5.4,-27.8),(2,-29.2),(-1.6,-27.8),(-5,-28.8),(-8.6,-26.4),(-10.4,-21),(-10.8,-14.4)],True,5); d.shape(p,hc,pi/2,'encre',1.7,1.6,-1); hl_=hl if hc!='brun' else 'brunf'; hl_={'garance':'brique','or_':'cuivre','gris':'grisf','noir':'noirl','brunf':'brunl'}.get(hc,hl_) if isinstance(hc,str) else hl_
        [d.line(cr(q,n=6),hl_,1.15) for q in([(-3,-43.4),(-9.6,-37),(-12.8,-28),(-13,-19)],[(-1,-43),(-5.6,-37),(-7.4,-30.6)],[(1.4,-43),(.6,-37),(-.2,-30)],[(4,-43),(6,-37.4),(6.4,-30)],[(6.4,-42),(11,-37),(12.4,-29.6)])]
    elif hair=='locks': p=np.vstack([cr([(-14,-19),(-12.4,-30),(-4,-34.6),(5,-35),(12,-32),(14.6,-26)],n=5),arc(0,-31,15.4,13.4,-6,-172,14)]); d.fill(p,hc,pi/2,1.8,-1); d.line(arc(0,-31,15.4,13.4,0,-180,16),'encre',1.8); [d.line(cr([(x,-33),(x*.8-2,-40),(x*.5-5,-45)],n=4),hl,1.2) for x in(-8,-3,3,9)]
    elif hair=='heaume': # casque conique a nasal
        p=cr([(-15.4,-25),(-12,-38),(-1,-53),(10,-39),(15.6,-26),(6,-28.4),(-6,-28)],True,5); d.shape(p,look.get('helm','gris'),1.2,'encre',2,1.8,-1); d.shape(A([(5,-28),(8.6,-28),(9.4,-15),(6.4,-15)]),look.get('helm','gris'),pi/2,'encre',1.3,1.4,-1); d.line([(-15.4,-26),(0,-29),(15.6,-26.6)],'or_',2)
    elif hair=='toque': p=cr([(-13,-32),(-18,-46),(-9,-57),(1,-54),(10,-58),(18,-47),(13,-33)],True,5); d.shape(p,'creme',pi/2,'encre',1.8,1.8,-1); d.shape(rect(-13.6,-37,27.4,6),'creme',0,'encre',1.6,1.5,-1)
    elif hair=='chapeau': d.shape(cr([(-24,-33),(0,-37),(24,-32),(0,-29.5)],True,5),hc,0,'encre',1.7,1.6,-1); d.shape(cr([(-13,-35),(-11,-49),(0,-52),(11,-48.6),(13,-34.4)],True,5),hc,pi/2,'encre',1.7,1.6,-1); d.line([(-13,-37.4),(13,-36.8)],'or_',2)
    g=look.get('glasses')
    if g:
        for x,rx in((-2.8,6.6),(9.8,5.4)): pass 
        for x,rx in((-2.8,6.6),(9.8,5.4)): d.line(close(ell(x,-21.4,rx,5.6)),g,1.15)
        d.line([(3.6,-22.4),(4.6,-22.4)],g,1.1); d.line([(-9.2,-22),(-13,-20.4)],g,1.1)
    if look.get('casque'): # casque audio
        d.line(arc(-1,-26,18.4,21,-14,-170,18),'encre',5.6); d.line(arc(-1,-26,18.4,21,-14,-170,18),'gris',3.2)
        e=ell(-14.4,-19,5,8); d.shape(e,'grisf',pi/2,'encre',1.8,1.5,-1)
    if look.get('crown'): p=A([(-13,-38),(-15,-54),(-7,-46),(0,-58),(7,-46),(15,-54),(13,-38)]); d.shape(p,'or_',pi/2,'encre',1.8,1.6,-1)

# ---------------------------------------------------------------- corps
LEG=86;TOR=59
def jambe(d,a0,f,hc,sk,shoe,g,ll,kb,bands=None,col=True):
    """cuisse, genou, mollet, cheville, chaussure."""
    f=np.asarray(f,float); k,an=ik(a0,(f[0],f[1]-6),40.6*ll,40.6*ll,-kb); k=np.asarray(k); an=np.asarray(an); w=g**.6; u=(an-k)/(np.hypot(*(an-k))+1e-6); n=np.array([u[1],-u[0]]); n=n if n[0]>0 else -n
    T=[0,.12,.30,.50,.72,.90,1.0]; av=[6.6,6.3,5.6,5.0,4.2,3.7,3.7]; ar=[6.4,7.0,8.4,7.6,5.2,3.9,3.9]; L=an-k; dev=k+np.outer(T,L)+np.outer(np.array(av)*w,n); der=k+np.outer(T,L)-np.outer(np.array(ar)*w,n)
    sh_=cr(np.vstack([dev,der[::-1]]),True,3); p=fus([seg(a0,k,np.array([10.4,9.8,7.8,6.7])*w),sh_],2.0)
    ch=cr([(an[0]-4.6,an[1]-2.6),(an[0]+4.2,an[1]-3.0),(an[0]+9,an[1]+1.4),(an[0]+15,an[1]+3.6),(an[0]+21,an[1]+5.6),(an[0]+15,an[1]+7.6),(an[0]+4,an[1]+7.2),(an[0]-5,an[1]+7.0),(an[0]-6.4,an[1]+3.0)],True,4)
    if hc=='peau': skin(d,p,sk)
    else: d.fill(p,hc,pi/2,1.8,-1)
    d.line(close(p),'encre',2.1)
    if bands: [d.line(cr([k*(1-t)+an*t-n*6.6*w,k*(1-t)+an*t+u*1.6,k*(1-t)+an*t+n*5*w-u*.6],n=3),bands,1.8) for t in(.22,.40,.58,.76,.92)]
    d.shape(ch,shoe,0,'encre',1.8,1.5,-1); d.line([(an[0]-4.8,an[1]-.4),(an[0]+6.0,an[1]-.8)],'gris' if shoe in('encre','noir') else 'encre',1.1); return k
def person(d,x,y,look,sc=1.0,flip=False,lean=0.0,hip=None,near=None,far=None,nk='fist',fk='fist',nf=(10,0),ff=(-10,0),tilt=0.0,mouth='line',eye=(0,0),brow=0,blink=False,
           hold_far=None,hold_near=None,behind=None,front=None,front2=None,avant=False,nb=1,fb=1,na=None,fa=None,seated=False,noleg=False,kneeb=1,bob=0):
    """x,y : point entre les pieds. near/far : cible de la main proche / lointaine. flip : tourne vers la gauche."""
    g=look.get('g',1.0); sw=21*look.get('sw',g); hw_=13.6*g; top=look.get('top','bordeaux'); trim=look.get('trim','or_'); hose=look.get('hose','olive'); hose2=look.get('hose2',hose); shoe=look.get('shoe','encre'); sk=look.get('skin'); kind=look.get('kind','tunique')
    sleeve=look.get('sleeve',top); cuff=look.get('cuff',trim); mus=look.get('mus',1.0)
    d.push(x,y,0,sc,flip); hx,hy=hip if hip is not None else (0,-LEG); hy+=bob
    ca,sa=math.cos(lean),math.sin(lean)
    def B(u,v): return (hx+u*ca-v*sa*1.0, hy+u*sa+v*ca)          # repere du buste : v negatif vers le haut
    sh_n=B(sw*.80,-TOR+10); sh_f=B(-sw*.78,-TOR+10); neck=B(1,-TOR)
    if behind: behind(d,B)
    # buste + jupe de tunique
    ep=[B(hw_*1.04,-10),B(hw_*1.16,-22),B(sw*.97,-TOR+20),B(sw*1.05,-TOR+12),B(sw*.86,-TOR+4.6),B(8.6*g,-TOR+1.2),B(5.4*g,-TOR-2),B(-4.4*g,-TOR-2),B(-7.8*g,-TOR+1.2),B(-sw*.86,-TOR+4.6),B(-sw*1.04,-TOR+12),B(-sw*.96,-TOR+20),B(-hw_*1.14,-22),B(-hw_*1.03,-10)]
    if kind=='robe':
        W=hw_*1.9; ph=np.linspace(0,1,15); hem=np.stack([hx-W+2*W*ph,-8+1.9*np.cos(ph*6*pi)-3*np.abs(ph-.5)],1); jup=[B(-hw_*1.05,-6),(hx-hw_*1.45,hy+30)]+[tuple(q_) for q_ in hem]+[(hx+hw_*1.5,hy+30),B(hw_*1.06,-6)]
    elif kind in('veste','armure','maillot'): jup=[B(-hw_*1.04,-6),(hx-hw_*1.16,hy+10),(hx-hw_*.4,hy+13),(hx+hw_*.4,hy+13),(hx+hw_*1.18,hy+10),B(hw_*1.05,-6)]
    else:
        W=hw_*1.72; ph=np.linspace(0,1,13); hem=np.stack([hx-W+2*W*ph,hy+34+1.15*np.cos(ph*6*pi+2.6)+4.2*np.sin(pi*ph)**.6],1); jup=[B(-hw_*1.05,-6),(hx-hw_*1.34,hy+10),(hx-hw_*1.60,hy+24)]+[tuple(q_) for q_ in hem]+[(hx+hw_*1.62,hy+24),(hx+hw_*1.36,hy+10),B(hw_*1.06,-6)]
    body=cr(jup+ep,True,4); o=B(0,-30); tors=cr([B(-hw_*1.05,4),B(hw_*1.05,4)]+ep,True,4)
    def arm(sh,tgt,bend,col,kd,hold,ang_h,z):
        lib=tgt is None
        if lib: tgt=(sh[0]+(7 if z else -9),sh[1]+53)
        e,h=ik(sh,tgt,31,29,bend); e=np.array(e); h=np.array(h); sh=np.array(sh); m=mus*g**.5; mm=max(mus,1)
        up=seg(sh,e,np.array([8.2,8.2+3.4*(mm-1),6.6+.8*(mm-1)])*m if mus<1.3 else np.array([8.4,9.8,6.4])*m**.86); av=seg(e,h,np.array([6.5,6.3,4.7])*m if mus<1.3 else np.array([6.3,7.2,5.0])*m**.86)
        p=fus([up,av],3.4 if mus<1.3 else 2.0); a=math.atan2(h[1]-e[1],h[0]-e[0]); u=np.array([math.cos(a),math.sin(a)]); n=np.array([-u[1],u[0]])
        if hold: hold(d,h,a)
        a1=math.atan2(e[1]-sh[1],e[0]-sh[0]); same=(col==top); v1=(sh-e)/(np.hypot(*(sh-e))+1e-6); plie=float(v1@u)>.30
        if plie:
            up=fus([up],0); av=fus([av],0)
            for q0,an_,k_ in((up,a1,0),(av,a,1)):
                if col=='peau': skin(d,q0,sk,an_+pi/2)
                else: d.fill(q0,col,an_+pi/2,1.9,11)
                for q_ in (reste(q0,tors,sh,13.5*g) if (k_==0 and z and (same or col=='peau')) else [close(q0)] if k_==0 else reste(q0,up,e,8.6*m)): d.line(q_,'encre',2.2)
        elif col=='peau': skin(d,p,sk,a1+pi/2)
        else: d.fill(p,col,a1+pi/2,1.9,11)
        if plie: pass
        elif z and (same or col=='peau'):
            for q_ in reste(p,tors,sh,13.5*g): d.line(q_,'encre',2.2)
        else: d.line(close(p),'encre',2.2)
        # plis du coude
        if col!='peau':
            b=(sh-e)/(np.hypot(*(sh-e))+1e-6)-u*-1; b=(sh-e)/(np.hypot(*(sh-e))+1e-6)+u; lb=np.hypot(*b)
            if lb>.5 and not plie: b/=lb; c_=np.array([-b[1],b[0]]); [d.line(cr([e+b*(4.6*m)-c_*k_*.4,e+b*.6+c_*k_*2.6,e-b*2.0+c_*k_*4.2],n=3),'encre',1.05) for k_ in(-1,1)]
            if cuff and mus<1.4: q=h-u*2.4; r_=5.4*m**.8; d.shape(cr([q+n*r_-u*2.4,q+n*r_*1.02+u*2.6,q-n*r_*1.02+u*2.6,q-n*r_-u*2.4],True,2),cuff,a,'encre',1.5,1.4,-1)
        hh=h+u*4.0; kk='lache' if (lib and kd=='fist') else kd
        hand(d,hh[0],hh[1],ang_h if ang_h is not None else a,kk,sk,1.0*max(g**.4,1)*look.get('hs',1.08),1 if z else -1)
    # bras lointain, jambes
    if not avant: arm(sh_f,far,fb,look.get('sleevef',sleeve),fk,hold_far,fa,False)
    if not noleg:
        cu=[]
        for ff_,hc,dx in((ff,hose2,-6*g),(nf,hose,6*g)):
            a0=(hx+dx,hy-2); k=jambe(d,a0,ff_,hc,sk,shoe,g,look.get('ll',1),kneeb,look.get('bands')); u_=(k-np.array(a0))/(np.hypot(*(k-np.array(a0)))+1e-6); n_=np.array([-u_[1],u_[0]])*g**.6; e_=np.array(a0)+(k-np.array(a0))*.93; cu.append(A([np.array(a0)+n_*11.6,e_+n_*13.6,e_-n_*13.6,np.array(a0)-n_*11.6]))
        if look.get('short'):
            q_=fus(cu+[ell(hx,hy-2,hw_*1.12,9,n=18)],1.2); d.fill(q_,look['short'],pi/2,1.9,11); d.line(close(q_),'encre',2.2); [d.line(A([c_[1]*.86+c_[0]*.14,c_[2]*.86+c_[3]*.14]),'creme' if look['short']!='brun' else 'brunf',2.2) for c_ in cu]
    d.fill(body,top,pi/2+lean,2.0,13,o=o)
    if kind in('tunique','robe'):
        q_=hem[(hem[:,0]>=hx-W)&(hem[:,0]<=hx+W)]; c=cr(q_+[0,-7.4],n=4); b_=cr(q_+[0,-.6],n=4); m_=max(1,2); d.fill(np.vstack([c,b_[::-1]]),trim,0,1.6,-1); d.line(c,'encre',1.3); bas=hem[len(hem)//2,1]-9
        for v,s_ in((.17,-1),(.34,-1),(.5,0),(.67,1),(.84,1)):  # plis qui partent de la taille
            x1=hx-W+2*W*v; x0=hx+(x1-hx)*.46; h0=hy+(3 if s_ else 8); d.line(cr([(x0,h0),(x0+(x1-x0)*.34,h0+(bas-h0)*.45),(x1-s_*1.0,bas+2)],n=5),'encre',1.3)
        if not look.get('torso'): [d.line(cr([B(s_*sw*.62,-TOR+19),B(s_*sw*.36,-TOR+30),B(s_*sw*.40,-TOR+41)],n=5),'encre',1.05) for s_ in(-1,1)]
    d.line(close(body),'encre',2.4)
    if look.get('belt'):
        c=cr([B(-hw_*1.08,-9),B(0,-5),B(hw_*1.1,-9)],n=6); d.line(c,'encre',6); d.line(c,look['belt'],3.7)
        if kind=='tunique': q_=B(hw_*.42,-6.2); d.shape(ell(q_[0],q_[1],3.3,3.5,n=12),look['belt'],0,'encre',1.5,1.2,-1); d.flat(ell(q_[0],q_[1],1.2,1.3,n=8),'encre',0,1)
    if look.get('torso'): look['torso'](d,B,g)
    elif kind!='maillot': # encolure
        c=cr([B(-8.4*g,-TOR+.4),B(-5.4*g,-TOR+8.2),B(1,-TOR+11.6),B(7.4*g,-TOR+8.0),B(9.6*g,-TOR+.4)],n=5); d.line(c,'encre',5.6); d.line(c,trim,3.2)
    # tete
    d.push(neck[0],neck[1]-1,lean*.5+tilt,look.get('hsz',1.04)); head(d,look,mouth,eye,brow,blink); d.pop()
    if look.get('over'): look['over'](d,B,g)
    if front: front(d,B)
    if avant: arm(sh_f,far,fb,look.get('sleevef',sleeve),fk,hold_far,fa,True)      # bras gauche qui passe devant le buste
    arm(sh_n,near,nb,sleeve,nk,hold_near,na,True)
    if front2: front2(d,B)
    d.pop()

# ---------------------------------------------------------------- habits particuliers
def t_stan(d,B,g):
    p=A([B(-7,-60),B(8,-60),B(9,-8),B(-3,-8)]); d.shape(p,'or_',pi/2,'encre',1.5,1.4,-1); [d.line([B(-5,-y),B(8,-y)],'brun',1.1) for y in(14,20,26,32,38)]
    d.shape(A([B(-6,-61),B(8,-61),B(3,-42)]),'creme',pi/2,'encre',1.3,1.3,-1); [d.flat(ell(*B(2.5,-y),1.3,1.3,n=8),'noir',0,1) for y in(14,23,32)]
    d.line([B(-8,-60),B(-4,-34),B(-5,2)],'encre',2.2); d.line([B(9,-60),B(12,-34),B(11,2)],'encre',2.2)
def t_col(shirt,tie=None,op=8,lap='encre'):
    def f(d,B,g):
        d.shape(A([B(-op,-61),B(op+1,-61),B(2,-14)]),shirt,pi/2,'encre',1.4,1.4,-1)
        if tie: d.shape(A([B(-2.4,-55),B(3.6,-55),B(5,-24),B(1,-17),B(-2.6,-24)]),tie,pi/2,'encre',1.2,1.3,-1)
        d.line([B(-op,-61),B(-op-4,-46),B(1,-12),B(1.6,6)],lap,2.1); d.line([B(op+1,-61),B(op+6,-46),B(3,-12)],lap,2.1)
    return f
def t_kev(d,B,g): t_col('noir',None,7)(d,B,g); [d.flat(ell(*B(5,-y),1.4,1.4,n=8),'noir',0,1) for y in(8,1)]
def t_john(d,B,g):
    p=cr([B(-13,-58),B(13,-58),B(16,-38),B(11,-6),B(-9,-6),B(-14,-38)],True,5); d.shape(p,'grisf',pi/2,'encre',1.6,1.6,-1)
    d.line(cr([B(-12,-40),B(-6,-33),B(1,-37),B(8,-33),B(14,-40)],n=5),'encre',1.7); d.line([B(1,-52),B(1,-12)],'encre',1.4); [d.line(cr([B(-7,-y),B(1,-y+2),B(8,-y)],n=4),'encre',1.2) for y in(28,20)]
    d.line(cr([B(-22,-22),B(0,-2),B(20,-24)],n=6),'garance',2.6); d.line(cr([B(-18,-8),B(0,1),B(17,-8)],n=6),'or_',2.2)
def t_ponio(d,B,g):
    t_col('creme','bordeaux',7,'or_')(d,B,g); e=cr([B(12,-40),B(19,-40),B(19,-31),B(15.5,-26),B(12,-31)],True,4); d.shape(e,'or_',0,'encre',1.2,1.2,-1)
def t_brandon(d,B,g): t_col('grisf',None,8)(d,B,g); d.line([B(12,-30),B(18,-34)],'gris',1.6)
def t_douzi(d,B,g): t_col('noir',None,8)(d,B,g); d.line([B(9,-28),B(18,-29)],'encre',1.6); d.line([B(-18,-27),B(-10,-27)],'encre',1.6)
def t_kenny(d,B,g): d.line(cr([B(-8,-59),B(1,-54),B(10,-59)],n=6),'gris',2.2); [d.line(cr([B(u,-46),B(u*1.05,-24),B(u,-4)],n=4),'grisf',1.0) for u in(-12,-6,0,6,12)]
def t_fat(d,B,g):
    d.shape(cr([B(-10,-61),B(12,-61),B(8,-40),B(2,-30),B(-5,-42)],True,4),'garance',pi/2,'encre',1.7,1.6,-1); d.line([B(2,-30),B(2,2)],'encre',2); [d.flat(ell(*B(u,-y),1.9,1.9,n=9),'or_',0,1.1) for y in(26,15,4) for u in(-6,10)]
    for s in(-1,1): q=cr([B(s*26,-51),B(s*17,-56),B(s*13,-50),B(s*24,-44)],True,4); d.shape(q,'or_',0,'encre',1.4,1.3,-1)
def t_vit(d,B,g): t_col('bordeaux',None,9)(d,B,g)
def t_max(d,B,g):
    d.shape(A([B(-13,-44),B(14,-44),B(16,-4),B(-15,-4)]),'grisf',pi/2,'encre',1.6,1.8,-1); d.line([B(-12,-44),B(-16,-60)],'grisf',4.4); d.line([B(13,-44),B(17,-60)],'grisf',4.4); d.shape(A([B(-6,-34),B(8,-34),B(8,-22),B(-6,-22)]),'nuit',0,'encre',1.3,1.4,-1)
def t_chou(d,B,g):
    d.line([B(1,-60),B(2,4)],'or_',4); r=np.random.default_rng(4)
    for y in(48,38,28,18,8):
        for s in(-1,1): x0,y0=B(s*11,-y); d.line(cr([(x0-5*s,y0),(x0,y0-4),(x0+4*s,y0),(x0,y0+3),(x0-1.5*s,y0)],n=4),'or_',1.6)
    d.shape(cr([B(-6,-62),B(8,-62),B(6,-48),B(1,-42),B(-4,-48)],True,4),'creme',pi/2,'encre',1.2,1.2,-1)
def t_pier(d,B,g): t_col('grisf',None,8)(d,B,g); [d.shape(A([B(u,-24),B(u+8,-24),B(u+8,-12),B(u,-12)]),'olive',0,'encre',1.2,1.4,-1) for u in(-17,9)]
def t_alv(d,B,g): d.shape(A([B(-7,-61),B(8,-61),B(1.5,-34)]),'peau',pi/2,'encre',1.3,1.3,-1); d.line([B(1.5,-34),B(1.5,2)],'encre',1.5)
def t_jox(d,B,g):
    for s in(-1,1): d.line(cr([B(s*9,-60),B(s*15,-44),B(s*13,-4)],n=5),'bordeaux',3.6)
    d.push(*B(-9,-42),0,1); text(d,'12',0,0,17,'bordeaux',3); d.pop()
def t_bjorn(d,B,g):
    d.line(cr([B(-9,-36),B(-3,-32),B(3,-35)],n=4),'encre',1.3); d.line(cr([B(4,-35),B(9,-32),B(14,-36)],n=4),'encre',1.3); d.line(cr([B(-5,-14),B(2,-12),B(9,-14)],n=4),'encre',1.2); d.line([B(2,-30),B(2,-16)],'encre',1.0)
def o_fur(d,B,g):
    for s in(-1,1):
        x0,y0=B(s*21,-50); p=cloud(x0,y0,17,13,9,.25,3+s); d.fill(p,'gris',1.2*s,1.8,-1); r=np.random.default_rng(5+s); [d.line([(x0+a,y0+b),(x0+a+2*s,y0+b+5)],c_,1.2) for a,b,c_ in zip(r.uniform(-12,12,16),r.uniform(-9,6,16),['grisf','creme']*8)]; d.line(close(p),'encre',1.8)
def o_ep(d,B,g): pass
def t_bernis(d,B,g):
    q=cr([B(-26,-50),B(0,-58),B(28,-50),B(24,-26),B(0,-20),B(-23,-26)],True,5); d.shape(q,'bordeaux',.2,'encre',2,2,10)
    for i in range(5): sx,sy=B(-11.5+i*5.9,-42); st=[(sx+(3.3 if k%2==0 else 1.5)*math.cos(-pi/2+k*pi/5),sy+(3.3 if k%2==0 else 1.5)*math.sin(-pi/2+k*pi/5)) for k in range(10)]; d.flat(A(st),'or_',0,1.1); d.line(close(st),'encre',.9)
    for y in(18,11,4): d.line(cr([B(-15,-y),B(0,-y+3),B(16,-y)],n=5),'cuivre',3)
    for u in(-11,12): d.shape(ell(*B(u,-29.5),4.4,4.4),'ambre',0,'encre',1.5,1.3,-1)
def o_bernis(d,B,g):
    for s in(-1,1):
        x0,y0=B(s*31,-49); p=cr([(x0-17,y0+9),(x0-14,y0-9),(x0,y0-16),(x0+15,y0-8),(x0+17,y0+10),(x0,y0+14)],True,5); d.shape(p,'bordeaux',.3*s,'encre',2.2,2,10); d.line(cr([(x0-13,y0+3),(x0,y0-3),(x0+13,y0+4)],n=5),'or_',2)
LOOK={
 'kenny':dict(skin='peaur',hair='afro',haircol='noir',hairlite='brunl',beard='fine',glasses='or_',top='noir',trim='grisf',cuff='grisf',kind='tunique',hose='bleu',shoe='brun',torso=t_kenny,belt='brun',hsz=1.16),
 'douzi':dict(skin=None,hair='court',haircol='noir',hairlite='noirl',beard='pleine',top='grisf',trim='or_',cuff='or_',kind='tunique',hose='bordeaux',shoe='brun',torso=t_douzi,g=1.16,brow=2.7,belt='or_'),
 'stanley':dict(skin=None,hair='gomine',haircol='brunf',hairlite='brun',beard='bouc',top='bordeaux',trim='or_',cuff='creme',kind='tunique',hose='nuit',torso=t_stan),
 'kevin':dict(skin='peaur',hair='raie',haircol='noir',hairlite='noirl',top='gris',trim='grisf',cuff='noir',kind='tunique',hose='grisf',torso=t_kev),
 'john':dict(skin=None,hair='banane',haircol='noir',hairlite='noirl',top='garance',trim='noir',cuff='noir',kind='veste',hose='noir',shoe='garance',torso=t_john,g=1.34,sw=1.62,mus=1.62,fw=1.06),
 'bernis':dict(skin='peaub',hair='ras',haircol='peaub',beard=None,top='grisf',trim='cuivre',cuff='cuivre',sleeve='bordeaux',kind='armure',hose='bordeaux',hose2='grisf',torso=t_bernis,over=o_bernis,g=1.5,sw=1.7,mus=1.6,fw=1.1,hs=1.35,ll=.95),
 'fatbass':dict(skin='peaub',hair='locks',haircol='noir',hairlite='brun',beard='bouc',top='nuit',trim='or_',cuff='or_',kind='veste',hose='nuit',torso=t_fat,g=1.42,fw=1.2,casque=True),
 'jox':dict(skin='peauk',hair='ras',haircol='noir',beard='bouc',top='creme',trim='bordeaux',cuff=None,sleeve='peau',kind='maillot',hose='peau',short='bordeaux',shoe='creme',torso=t_jox,mus=1.12,ll=1.02),
 'ponio':dict(skin='peaub',hair='ras',haircol='noir',beard='bouc',top='bordeaux',trim='or_',cuff='or_',kind='tunique',hose='noir',torso=t_ponio),
 'brandon':dict(skin=None,hair='banane',haircol='brunf',hairlite='brun',beard='fine',top='brun',trim='brunf',cuff='brunf',kind='tunique',hose='bleu',torso=t_brandon),
 'maxime':dict(skin='peaum',hair='court',haircol='noir',hairlite='noirl',beard='bouc',top='noir',trim='grisf',cuff='grisf',kind='veste',hose='grisf',torso=t_max,g=1.45,sw=1.6,mus=1.5,fw=1.1),
 'viteau':dict(skin=None,hair='gris',haircol='gris',top='noir',trim='bordeaux',cuff='bordeaux',kind='tunique',hose='grisf',torso=t_vit,casque=True,g=1.05),
 'alvarez':dict(skin=None,hair='meche',haircol='brunf',hairlite='brun',beard='fine',top='creme',trim='gris',cuff='creme',kind='tunique',hose='grisf',torso=t_alv,g=.95),
 'pierrick':dict(skin=None,hair='gomine',haircol='brunf',hairlite='brun',beard='longue',top='olive',trim='brun',cuff='brun',kind='tunique',hose='brun',torso=t_pier),
 'bjorn':dict(skin=None,hair='court',haircol='noir',hairlite='noirl',beard='pleine',glasses='encre',top=hexl('#EBDCC0'),trim='or_',cuff=None,sleeve='peau',kind='maillot',hose='peau',short='brun',shoe='brun',torso=t_bjorn,over=o_fur,g=1.25,mus=1.2),
 'chou':dict(skin=None,hair='raie',haircol='noir',hairlite='noirl',top='violet',trim='or_',cuff='or_',kind='tunique',hose='creme',torso=t_chou,g=1.12,fw=1.08),
}
_r=np.random.default_rng(12)
def quidam(i,war=False):
    r=np.random.default_rng(100+i); ch=lambda *a:a[r.integers(len(a))]
    return dict(skin=ch(None,None,None,'peaum','peauk',None),hair=ch('bol','raie','bol','gomine') if not war else 'heaume',helm=ch('gris','or_','sauge','ciel'),haircol=ch('brun','garance','or_','noir','brunf','gris'),hairlite='brun',beard=ch(None,None,'moustache','pleine','fine'),
      top=ch('garance','bleu','olive','or_','vert','sauge','brique','bordeaux','ciel'),trim=ch('or_','creme','bordeaux','nuit'),hose=ch('olive','garance','bleu','or_','vert'),hose2=ch('garance','sauge','nuit','brique'),belt=ch('or_','brun',None),g=r.uniform(.92,1.12),bands=ch(None,None,'or_'))
# ---------------------------------------------------------------- cochon a quatre pattes (deux narines rondes toutes simples)
_HD=[(24,-55),(29,-66),(39,-71.5),(49,-68.5),(55.5,-60),(63,-56.6),(69,-55.4),(71.4,-48),(69.6,-41.2),(62,-39),(54,-35.6),(44,-30.4),(33,-30.6),(25,-38)]
def pig(d,x,y,sc=1.0,flip=False,ph=0.0,col='rose',run=0,crown=False,rider=None,tilt=0,dead=False,ear='rosef',sad=False):
    d.push(x,y,tilt,sc,flip); b=-abs(math.sin(ph))*2.2*(1+run); amp=9+9*run; fin=sc<.75; om={'rose':'rosef','brique':'garance','rosef':'bordeaux','sauge':'olive','or_':'cuivre','gris':'grisf'}.get(col,ear) if isinstance(col,str) else ear
    def patte(px,off,ar):
        """cuisse large fondue dans le corps, jarret, canon fin, onglons fendus."""
        a=math.sin(ph+off)*amp; lf=max(0,math.cos(ph+off))*(4+6*run); f=np.array([px+a,-lf]); h=np.array([px+(-3 if ar else 2),-33+b]); k=np.array([px+a*.45+(-4.6 if ar else 1.6),-15.5-lf*.6]); 
        P=[seg(h,k,(12.5,10.2,5.6) if ar else (10.6,8.4,5.2)),seg(k,f+[0,-5],(5.4,4.1,3.7))]; s_=f; return P,s_
    def sabot(f):
        d.shape(A([(f[0]-4.2,f[1]-6),(f[0]+3.8,f[1]-6),(f[0]+7.2,f[1]+.4),(f[0]-4.8,f[1]+.4)]),'brunf',0,'encre',1.4,1.2,-1); d.line([(f[0]+1.2,f[1]-4.4),(f[0]+2.6,f[1]+.2)],'creme' if not fin else 'brunl',.9)
    # pattes du fond
    for px,off,ar in((-23,pi*.9,1),(21,.1+pi,0)): P,f=patte(px,off,ar); q=fus(P,2); d.fill(q,om,pi/2,1.7,-1); d.line(close(q),'encre',2); sabot(f)
    # queue en tire-bouchon
    u=np.linspace(0,1,26); th=u*4.6*pi/2+.4; r_=2.2+4.6*np.sin(pi*np.minimum(u*1.05,1))**.8; tl=np.stack([-41-u*15+r_*np.cos(th)*.9,-46+b-u*5+r_*np.sin(th)],1); tl=np.vstack([[(-36,-44+b)],tl]); d.line(tl,'encre',4.4); d.line(tl,col,2.4)
    # corps + pattes proches : un seul contour
    corps=cr([(-41,-40+b),(-39,-52+b),(-28,-61.5+b),(-10,-64+b),(10,-64.5+b),(27,-62+b),(38,-52+b),(39,-38+b),(29,-24+b),(8,-17+b),(-14,-17.6+b),(-31,-23+b)],True,6); P1,f1=patte(-28,0,1); P2,f2=patte(26,pi*1.05,0)
    cp=fus([corps]+P1+P2,3.2); d.fill(cp,col,.05,2.0,17); d.line(close(cp),'encre',2.4); sabot(f1); sabot(f2)
    d.line(cr([(-21,-46+b),(-14.6,-36+b),(-16.4,-25+b)],n=5),'encre',1.5); d.line(cr([(18,-44+b),(14.8,-34+b),(17.4,-25+b)],n=5),'encre',1.5)       # jambon, epaule
    if not fin: [d.line(cr([(-6+k*9,-61.4+b),(-3+k*9,-65.6+b),(-1.5+k*9,-66.8+b)],n=3),'encre',1.2) for k in range(4)]                                    # soies du dos
    if rider: rider(d,b)
    hb=b*.6; H=lambda q:A(q)+[0,hb]
    d.shape(cr(H([(31,-66),(27,-79),(33,-86),(42,-79),(45,-67)]),True,5),om,1,'encre',1.8,1.5,-1)
    hd=cr(H(_HD),True,6); d.fill(hd,col,.15,1.8,-1); [d.line(q_,'encre',2.2) for q_ in reste(hd,corps,(24,-46+hb),25)]
    d.shape(ell(69.4,-48.2+hb,5.2,8.2,-.10,n=20),ear if ear!='or_' else 'cuivre',pi/2,'encre',1.8,1.4,-1); [d.flat(ell(69.4+u_,-48.2+v_+hb,1.35,1.9,n=10),'encre',0,1) for u_,v_ in((-.9,-3),(.9,2.8))]
    if dead: d.line([(48,-60+hb),(53.6,-54.4+hb)],'encre',1.7); d.line([(53.6,-60+hb),(48,-54.4+hb)],'encre',1.7)
    else: d.flat(ell(50.8,-57.4+hb,3.3,3.0),'creme',0,1.1); d.flat(ell(51.8,-57.2+hb,1.75,2.0,n=10),'noir',0,1); d.line(cr(H([(46.6,-57),(50,-61),(55,-58.4)]),n=4),'encre',1.6)
    d.line(cr(H([(60.6,-42.6),(55,-42.4),(50.4,-45.4)]),n=5),'encre',1.7); d.line(cr(H([(50.8,-47),(49.2,-45),(50.4,-43)]),n=3),'encre',1.2)              # petit sourire
    d.shape(cr(H([(36.6,-68),(33.6,-80),(38.4,-90),(47,-82.6),(52,-72),(50.6,-62.6),(44,-61.6)]),True,5),om if col!='or_' else 'cuivre',1.2,'encre',1.8,1.5,-1); d.line(cr(H([(40.4,-82),(43.6,-74.6),(45.6,-66.6)]),n=4),'encre',1.1)
    if crown: p=A([(38,-69),(34,-86),(43,-78),(49,-90),(54,-77),(63,-83),(58,-66)])+[0,hb]; p=A([(33,-70),(28,-88),(37,-80),(42,-93),(48,-80),(57,-87),(53,-69)])+[0,hb]; d.shape(p,'or_',pi/2,'encre',1.8,1.4,-1); d.line(H([(33.6,-73.4),(53.4,-72.4)]),'garance',2.4)
    d.pop()
