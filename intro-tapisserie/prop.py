"""prop.py : decors et objets brodes."""
from gens import *
from gens import _pg
def touffe(d,x,y,s=1,c="vert",seed=0):
    seed=abs(int(seed))
    r=np.random.default_rng(seed)
    for a in(-.55,-.2,.12,.5): L=(9+5*r.random())*s; q=[(x,y),(x+a*L*.35,y-L*.55),(x+a*L*1.0,y-L)]; d.line(cr(q,n=4),c,1.9*s**.5)
def ground(d,x0,x1,y=426,seed=0,cols=('olive','or_','sauge','brique'),h=12,amp=5):
    r=np.random.default_rng(seed); x=x0; i=0; T=[]
    while x<x1:
        w=r.uniform(110,190); a=y+r.uniform(-amp,amp*.3); p=np.vstack([cr([(x-14,y+h),(x+w*.12,a+2),(x+w*.45,a-r.uniform(0,amp)),(x+w*.85,a+3),(x+w+14,y+h)],n=6)]); d.fill(p,cols[i%len(cols)],.03,2,-1); d.line(p,'encre',2.2); d.line(p[5:-7]+[0,4.6],'encre',.95)
        if i%3==1: T.append((x+w*r.uniform(.3,.7),a+1,i))
        x+=w*.86; i+=1
    for tx,ty,k in T: touffe(d,tx,ty,.9,['vert','olive'][k%2],k)
def joints(d,x,y,w,h,c='encre',pas=12.5,brq=17,lw=.95,seed=0,ox=0):
    """appareil de pierre : assises et joints decales. (x,y) coin haut gauche."""
    n=max(1,int(round(h/pas))); ph=h/n; m=max(1,int(round(w/brq))); pw=w/m
    for j in range(n):
        if j: d.line([(x+1,y+j*ph),(x+w-1,y+j*ph)],c,lw)
        for k in range(m+1):
            u=k*pw+(pw/2 if j%2 else 0)
            if 2<u<w-2: d.line([(x+u,y+j*ph+1),(x+u,y+(j+1)*ph-1)],c,lw)
def tuiles(d,q0,q1,q2,q3,c='encre',n=3,k=7,lw=1.0,clip=None):
    """rangs d'ecailles entre l'arete q0-q1 (haut) et l'egout q3-q2 (bas)."""
    q0,q1,q2,q3=[np.array(z,float) for z in(q0,q1,q2,q3)]
    for j in range(1,n+1):
        v=j/(n+.35); a=q0+(q3-q0)*v; b=q1+(q2-q1)*v; m=max(2,int(round(np.hypot(*(b-a))/k))); u=np.linspace(0,1,m*6+1); L=a+np.outer(u,b-a); L[:,1]+=np.abs(np.sin(u*m*pi))*2.6-1.2
        if clip is None: d.line(L,c,lw); continue
        z=LineString(L).intersection(_pg(clip)); [d.line(np.array(g_.coords),c,lw) for g_ in getattr(z,'geoms',[z]) if g_.geom_type=='LineString' and len(g_.coords)>1]
def hump(d,x,y,w,h,col='olive',ang=0): p=cr([(x-w/2,y),(x-w*.38,y-h*.62),(x-w*.1,y-h),(x+w*.2,y-h*.86),(x+w*.42,y-h*.4),(x+w/2,y)],n=7); d.fill(p,col,ang,2.1,14); d.line(p,'encre',2.4)
def chope(d,x,y,sc=1.0,fill=1.0,tilt=0,foam=1.0,flip=False):
    """base du verre en (x,y)."""
    d.push(x,y,tilt,sc,flip)
    h=cr([(13,-26),(24,-27),(27,-17),(24,-7),(13,-7)],n=6); d.line(h,'encre',7.4); d.line(h,'paille',4)
    g=cr([(-13,0),(-14.5,-14),(-13.5,-32),(13.5,-32),(14.5,-14),(13,0)],False,4); g=A([(-13,0),(-14.6,-15),(-13.4,-32),(13.4,-32),(14.6,-15),(13,0)]); d.patch(g,hexl('#E9DFC6'))
    if fill>0: t=-32*fill; d.fill(A([(-13,0),(-14.6,-15) if fill>.5 else (-13.4,t),(-13.4,t),(13.4,t),(14.6,-15) if fill>.5 else (13.4,t),(13,0)]),'ambre',pi/2,1.9,-1)
    for u in(-7.5,0,7.5): d.line(cr([(u-2.4,-10),(u,-6),(u+2.4,-10),(u,-14.5),(u-2.4,-10)],n=4),'paille',1.4)
    d.line(close(g),'encre',2.1); d.line([(-14,-2.4),(14,-2.4)],'encre',1.5)
    if foam>0: p=cloud(0,-34,17*foam**.3,8*foam,8,.28,3); d.fill(p,'mousse',0,1.9,-1); d.line(close(p),'encre',1.9); 
    if foam>.8: q=cr([(-13,-31),(-15.6,-22),(-12.4,-16),(-10,-24),(-9,-31)],n=5); d.fill(q,'mousse',pi/2,1.6,-1); d.line(q,'encre',1.5)
    d.pop()
def roti(d,x,y,sc=1.0,steam=None):
    d.push(x,y,0,sc); d.shape(cr([(-52,-4),(0,-8),(52,-4),(40,2),(0,4),(-40,2)],True,5),'gris',0,'encre',2,1.7,-1)
    p=cr([(-40,-8),(-42,-24),(-22,-36),(8,-36),(26,-31),(34,-34),(46,-26),(50,-16),(38,-8),(0,-5)],True,6); d.fill(p,'cuivre',.05,2,11); d.line(close(p),'encre',2.2); e=cr([(24,-32),(22,-45),(33,-40),(36,-31)],True,4); d.shape(e,'brique',1,'encre',1.6,1.5,-1)
    d.line(cr([(38,-24),(41,-26.5),(44,-24)],n=4),'encre',1.6); d.shape(ell(50.5,-18,4,5.4),'brique',pi/2,'encre',1.5,1.3,-1); d.shape(ell(55,-13,4.4,4.4),'garance',0,'encre',1.5,1.3,-1)
    for u in(-26,-13,0,12): d.line(cr([(u,-33),(u+5,-22),(u+2,-11)],n=5),'brun',1.6)
    d.pop()
def jambon(d,x,y,sc=1,rot=0):
    d.push(x,y,rot,sc); d.line([(12,-1),(26,-4)],'encre',7); d.line([(12,-1),(26,-4)],'creme',4.4); p=cr([(-20,2),(-16,-13),(0,-16),(12,-7),(15,1),(2,12),(-12,13)],True,5); d.shape(p,'garance',.3,'encre',2,1.9,-1); d.shape(ell(-12,1,7.6,10,-.2),'rose',.8,'encre',1.6,1.5,-1); d.flat(ell(-12,2,2.6,3),'creme',0,1.2); d.pop()
def sauc(d,pts,w=8,n=4,col='brique'):
    c=cr(pts,n=8); L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; 
    for i in range(n):
        a,b=L[-1]*(i+.09)/n,L[-1]*(i+.91)/n; q=np.stack([np.interp(np.linspace(a,b,6),L,c[:,k]) for k in(0,1)],1); d.line(q,'encre',w+3.4); d.line(q,col,w,L=5)
def fork(d,p,ang,L=150,col='or_',back=60,w=4):
    """fourche a trois dents tenue en p, pointee selon ang."""
    d.push(p[0],p[1],ang); d.line([(-back,0),(L-26,0)],'encre',w+2.6); d.line([(-back,0),(L-26,0)],'brun',w)
    for q in([(L-28,0),(L-20,-9),(L,-9)],[(L-28,0),(L-20,9),(L,9)],[(L-28,0),(L+3,0)]): z=cr(q,n=5) if len(q)>2 else A(q); d.line(z,'encre',4.6); 
    for q in([(L-28,0),(L-20,-9),(L,-9)],[(L-28,0),(L-20,9),(L,9)],[(L-28,0),(L+3,0)]): z=cr(q,n=5) if len(q)>2 else A(q); d.line(z,col,2.5)
    d.pop()
def louche(d,p,ang,L=110,back=40):
    d.push(p[0],p[1],ang); d.line([(-back,0),(L-16,0)],'encre',6.4); d.line([(-back,0),(L-16,0)],'gris',3.8); d.shape(cr([(L-16,-11),(L+8,-11),(L+4,3),(L-4,9),(L-13,3)],True,5),'gris',0,'encre',2,1.7,-1); d.pop()
def assiette(d,x,y,r=26,col='creme',c2='garance',em=0):
    d.shape(ell(x,y,r,r*1.04,n=34),col,.6,'encre',2.4,2,-1); d.line(close(ell(x,y,r*.68,r*.7,n=26)),c2,2.4)
    if em: d.push(x,y+2,0,r/30); d.line(close(ell(0,0,9,6.6)),c2,2); d.flat(ell(-3.4,0,1.7,2.1,n=9),c2,0,1); d.flat(ell(3.4,0,1.7,2.1,n=9),c2,0,1); d.pop()
def palmette(d,x,y,an,s,cs,k=0):
    """bouquet de trois feuilles lobees, facon rinceau roman."""
    for j,(a,L) in enumerate(((-.95,17),(.95,17),(0,24))):
        b=an+a; L*=s; e=np.array([math.cos(b),math.sin(b)]); n=np.array([-e[1],e[0]]); o=np.array([x,y]); 
        f=cr([o,o+e*L*.30+n*L*.20,o+e*L*.62+n*L*.25,o+e*L*1.0,o+e*L*.62-n*L*.25,o+e*L*.30-n*L*.20],True,4); d.shape(f,cs[(k+j)%len(cs)],b,'encre',1.6,1.6,-1); d.line([o+e*L*.18,o+e*L*.74],'encre',1.0)
def arbre(d,x,y,h=190,seed=0,cols=('garance','vert','or_'),sway=0):
    """arbre noue facon Bayeux : un tronc, deux tiges qui se croisent, des palmettes."""
    k=h/190; d.push(x,y,sway*.02,k)
    G_=[(3,-27),(-25,-60),(-8,-92),(14,-116),(-2,-146),(-22,-172)]; D_=[(3,-30),(26,-60),(10,-90),(-12,-116),(6,-146),(26,-170)]
    tr=fus([limb([(0,2),(-1,-16),(4,-32)],[10.4,8.4,7.6],6),A([(-21,4),(-12,0),(-8,-9),(8,-9),(12,0),(21,4)]),limb(D_,[7.4,6.2,5.6,5.0,4.3,3.2],8)],2.4)
    R=[((-24,-62),pi*1.02,.80,0),((-22,-172),-pi/2-.42,1.05,1),((14,-116),-.25,.78,2)]; Q_=[((26,-60),-.02,.80,1),((26,-170),-pi/2+.42,1.05,2),((-12,-116),pi+.25,.78,0)]
    for (px,py),a,s,c_ in Q_: palmette(d,px,py,a+sway*.06,s,cols,c_)
    d.shape(tr,cols[0],pi/2,'encre',2.1,1.8,-1); d.line(cr([(0,2),(-1,-22),(3,-36)]+D_[1:5],n=7),cols[2],1.5)
    g_=limb(G_,[6.8,6.0,5.4,4.8,4.1,3.0],8)
    for (px,py),a,s,c_ in R: palmette(d,px,py,a+sway*.06,s,cols,c_)
    d.shape(g_,cols[1],pi/2,'encre',2.1,1.8,-1); d.line(cr(G_[:5],n=7),cols[2],1.5)
    # la tige de droite repasse devant au deuxieme croisement
    c=cr(D_,n=8); m=c[(c[:,1]<-120)&(c[:,1]>-146)]; w_=4.7; q=np.gradient(m,axis=0); q/=np.linalg.norm(q,axis=1)[:,None]; nn=np.stack([-q[:,1],q[:,0]],1); d.fill(np.vstack([m+nn*w_,(m-nn*w_)[::-1]]),cols[0],pi/2,1.8,-1); d.line(m+nn*w_,'encre',2.1); d.line(m-nn*w_,'encre',2.1); d.line(m,cols[2],1.5)
    palmette(d,1,-150,-pi/2,.95,cols,0); d.pop()
def corbeau(d,x,y,sc=1,flap=None,flip=False,rot=0,open_=False):
    """corbeau : gros bec, gorge herissee, ailes a remiges, queue en coin."""
    d.push(x,y,rot,sc,flip)
    def tete(hx,hy):
        t=cr([(hx-9,hy+7),(hx-7.4,hy-3),(hx-1,hy-7.4),(hx+5,hy-5.4),(hx+7.4,hy-.4),(hx+5,hy+4.4),(hx+2.4,hy+8.6),(hx-3,hy+10)],True,4)
        if open_: d.shape(cr([(hx+3.6,hy+2.2),(hx+11,hy+6.0),(hx+15,hy+9.8),(hx+8,hy+8.6),(hx+2.4,hy+5.6)],True,3),'grisf',0,'encre',1.4,1.2,-1)
        d.shape(cr([(hx+4.4,hy-4.6),(hx+12,hy-4.0),(hx+18.6,hy+.6),(hx+20,hy+4.4),(hx+14,hy+3.2),(hx+4.8,hy+3.0)],True,4),'grisf',0,'encre',1.5,1.2,-1); return t
    if flap is None: # pose
        for u in(-1,6): d.line([(u,8),(u+.6,17)],'grisf',2.0); d.line(cr([(u-4,18),(u+.6,16.6),(u+5,18.2)],n=3),'grisf',1.6)
        q=cr([(-17,3),(-29,9),(-37,15.4),(-31,16.4),(-20,12.4),(-12,9)],True,4); d.shape(q,'noir',.4,'encre',1.7,1.5,-1); t=tete(16,-13)
        c=fus([cr([(-20,8),(-14,0),(-3,-7),(9,-12),(17,-8),(16,1),(9,8.6),(-3,11.6),(-14,11.4)],True,5),t],2.4); d.shape(c,'noir',.5,'encre',1.9,1.6,-1)
        a=cr([(9,-5),(-3,-4.4),(-17,2),(-28,10.6),(-15,9.4),(0,6),(9,1.4)],True,5); d.shape(a,'nuit',.5,'encre',1.5,1.5,-1); [d.line(cr(q_,n=4),'bleu',1.1) for q_ in([(5,-1.6),(-7,.6),(-19,6.6)],[(5,1.4),(-5,3.4),(-14,7)])]; hx,hy=16,-13
    else:
        w=flap; t=tete(20,-7); q=cr([(-14,-1),(-27,-3),(-38,-6.4),(-36,0),(-38,6.4),(-26,4.4),(-14,3.6)],True,3); d.shape(q,'noir',.1,'encre',1.7,1.5,-1)
        def aile(bx,by,L,k,c_):
            T=np.array([bx-7,by-w*L]); P=[(bx+8,by),(bx+6,by-w*L*.55),(T[0]+5,T[1]-2*np.sign(w+1e-6))]
            for j in range(5): e_=T+np.array([-3.4*j-1,w*L*(.10+.15*j)]); P+= [tuple(e_+[-6.4,1.6*np.sign(w+1e-6)]),tuple(e_+[-1.6,w*L*.10])]
            P+=[(bx-10,by+1)]; p_=fus([A(P)],1.2,.4); d.shape(p_,c_,math.atan2(-w*L,-10),'encre',1.6,1.6,-1)
        aile(4,-5,27,1,'nuit'); c=fus([cr([(-20,1.6),(-8,-5),(6,-8.4),(18,-7.4),(16,1),(4,6),(-10,5.6)],True,5),t],2); d.shape(c,'noir',.2,'encre',1.9,1.6,-1); aile(-1,-1,31,1,'noir'); hx,hy=20,-7
    d.flat(ell(hx+1.6,hy-1.4,2.0,2.0,n=10),'creme',0,1); d.flat(ell(hx+2.1,hy-1.3,1.0,1.0,n=8),'encre',0,1); d.pop()
def baie(d,x,y,w=9,h=16,cr_=None):
    """fenetre en plein cintre avec son appui. (x,y) milieu du bas."""
    d.shape(np.vstack([[(x-w/2,y),(x+w/2,y)],arc(x,y-h+w/2,w/2,w/2+1,0,-180,9)]),'nuit',pi/2,'encre',1.5,1.3,-1); d.line([(x-w/2-2.4,y+1.2),(x+w/2+2.4,y+1.2)],'encre',3.4); d.line([(x-w/2-1.8,y+1.0),(x+w/2+1.8,y+1.0)],cr_ or 'creme',1.9)
def tour(d,x,y,w,h,col='or_',roof='garance',win=2,cren=False,seed=0,c2='creme'):
    j_={'creme':'gris','paille':'cuivre','or_':'cuivre','brique':'garance','sauge':'olive','ciel':'bleu','gris':'grisf','olive':'vert'}.get(col,'encre'); f=min(1,w/44)
    b=A([(x-w/2-2.4*f,y),(x-w/2,y-min(18,h*.2)),(x-w/2,y-h),(x+w/2,y-h),(x+w/2,y-min(18,h*.2)),(x+w/2+2.4*f,y)]); d.fill(b,col,pi/2,2.1,-1); joints(d,x-w/2,y-h+6*f,w,h-6*f,j_,11.5*max(f,.8),14*max(f,.8),1.0,seed); d.line(close(b),'encre',2.3)
    if cren:
        d.shape(A([(x-w/2-5,y-h-3),(x+w/2+5,y-h-3),(x+w/2+1,y-h+7),(x-w/2-1,y-h+7)]),col,0,'encre',1.9,1.6,-1); W=w+10; n=max(3,int(W//15)); k=W/(2*n-1)
        for i in range(n): d.shape(rect(x-W/2+2*i*k,y-h-14,k,11.5),col,pi/2,'encre',1.8,1.6,-1)
    elif roof:
        a=(x,y-h-w*1.02-4*f); l=(x-w/2-6.5*f,y-h+1); r_=(x+w/2+6.5*f,y-h+1); q=np.vstack([cr([l,(x-w*.27,y-h-w*.44),a],n=6),cr([a,(x+w*.27,y-h-w*.44),r_],n=6)[1:]]); d.fill(q,roof,pi/2,2,-1); tuiles(d,a,a,r_,l,'encre',4 if w>40 else 3,8*f,1.0,clip=q); d.line(close(q),'encre',2.2)
        d.line([(x-w/2-4*f,y-h+3.6),(x+w/2+4*f,y-h+3.6)],'encre',4.6); d.line([(x-w/2-4*f,y-h+3.4),(x+w/2+4*f,y-h+3.4)],c2,2.6); d.line([(x,a[1]+1),(x,a[1]-7*f)],'encre',2.2); d.shape(ell(x,a[1]-8*f,2.9*f+.5,2.9*f+.5,n=11),'or_',0,'encre',1.2,1.1,-1)
    for i in range(win):
        wy=y-h+30*f+i*32*f
        if wy<y-12: baie(d,x,wy,9*f+1,16*f+1,c2 if col!='creme' else 'paille')
def maison(d,x,y,w,h,col='creme',roof='garance',door=True):
    j_={'creme':'gris','paille':'cuivre','or_':'cuivre','brique':'garance','sauge':'olive','ciel':'bleu'}.get(col,'encre'); f=min(1,w/52)
    d.shape(rect(x+w*.14,y-h-w*.66,w*.14,w*.40),'brique' if roof!='garance' else 'gris',pi/2,'encre',1.7,1.5,-1); d.line([(x+w*.12,y-h-w*.66),(x+w*.30,y-h-w*.66)],'encre',3.2)
    d.fill(rect(x-w/2,y-h,w,h),col,pi/2,2,-1); d.line([(x-w/2+1,y-h*.60),(x+w/2-1,y-h*.60)],j_,1.0); [d.line([(x+u*w,y-h+1),(x+u*w,y-h*.60)],j_,1.0) for u in(-.30,-.06,.36)]; [d.line([(x+u*w,y-h*.60),(x+u*w,y-1)],j_,1.0) for u in(-.40,-.2,.44)]; d.line(close(rect(x-w/2,y-h,w,h)),'encre',2.1)
    a,b,c_,e=(x-w*.32,y-h-w*.44),(x+w*.32,y-h-w*.44),(x+w/2+7*f,y-h+2),(x-w/2-7*f,y-h+2); d.fill(A([a,b,c_,e]),roof,pi/2,1.9,-1); tuiles(d,a,b,c_,e,'encre',3,8*f,1.0); d.line(close(A([a,b,c_,e])),'encre',2.1); d.line([(a[0]-2,a[1]),(b[0]+2,b[1])],'encre',3.6)
    if door: dx=x-w*.12; d.shape(np.vstack([[(dx-6.4*f,y),(dx+6.4*f,y)],arc(dx,y-15*f,6.4*f,7*f,0,-180,9)]),'brun',pi/2,'encre',1.7,1.4,-1); d.line([(dx,y-20*f),(dx,y-1)],'brunf',1.0); d.flat(ell(dx+3.6*f,y-9*f,1.1,1.1,n=7),'or_',0,1)
    wx,wy=x+w*.25,y-h*.80; d.shape(rect(wx-5*f,wy,10*f,10.5*f),'nuit',0,'encre',1.5,1.2,-1); d.line([(wx,wy),(wx,wy+10.5*f)],'creme',1.1); d.line([(wx-5*f,wy+5.2*f),(wx+5*f,wy+5.2*f)],'creme',1.1)
def arche(d,x0,x1,y0,y1,col='or_',c2='garance',lob=1,base='creme'):
    """edifice a colonnes facon Bayeux : fut torsade, chapiteau a feuilles, claveaux alternes. y0 haut, y1 sol."""
    w=x1-x0; r=w/2; cx=(x0+x1)/2
    o=arc(cx,y0+36,r+11,54,180,360,69); i_=arc(cx,y0+36,r-9,34,180,360,69); n=17
    for k in range(n):
        a,b=k*4,k*4+4; q=np.vstack([o[a:b+1],i_[a:b+1][::-1]]); d.fill(q,c2 if k%2==0 else col,math.atan2(*(o[a+2]-i_[a+2])[::-1]),1.9,-1); d.line([o[b],i_[b]],'encre',1.3)
    d.line(close(np.vstack([o,i_[::-1]])),'encre',2.3); m=(o*.84+i_*.16); d.line(m,'encre',1.0)
    for x in(x0,x1):
        d.fill(rect(x-7,y0+50,14,y1-y0-64),base,pi/2,1.9,-1); [d.line([(x-6.4,yy),(x,yy+6.4),(x+6.4,yy)],c2,2.0) for yy in np.arange(y0+58,y1-24,12.5)]; d.line(close(rect(x-7,y0+50,14,y1-y0-64)),'encre',2.1)
        d.shape(cr([(x-13,y0+38),(x+13,y0+38),(x+11,y0+45),(x+7.6,y0+52),(x-7.6,y0+52),(x-11,y0+45)],True,3),col,pi/2,'encre',1.9,1.5,-1); [d.line(cr([(x+s*2,y0+51),(x+s*6,y0+46),(x+s*10,y0+41)],n=4),'encre',1.1) for s in(-1,1)]; d.shape(rect(x-15,y0+33,30,6.4),col,0,'encre',1.9,1.5,-1)
        d.shape(A([(x-8,y1-15),(x+8,y1-15),(x+12,y1-7.4),(x-12,y1-7.4)]),col,0,'encre',1.8,1.5,-1); d.shape(rect(x-15,y1-8,30,9),col,0,'encre',2,1.6,-1)
def fumee(d,x,y,h=70,ph=0,col='creme',w=3,n=2,amp=7):
    """volute : un filet qui ondule et se termine en crosse."""
    for k in range(n):
        t=np.linspace(0,1,26); H=h*(1-.30*k); s_=1 if k%2==0 else -1; X=x+k*11-5+np.sin(t*6.2+ph+k*.5)*amp*t**.8+t*6; Y=y-H*t; r_=5.2-1.2*k; a_=np.linspace(0,4.4,18); cx=X[-1]+s_*r_; q_=np.stack([cx-s_*r_*np.cos(a_)*(1-a_*.15),Y[-1]-r_*np.sin(a_)*(1-a_*.15)],1); d.line(np.vstack([np.stack([X,Y],1),q_[1:]]),col,w)
def ecran(d,x,y,sc=1,face=None,txt=None,col='creme',glow='vert'):
    d.push(x,y,0,sc); d.shape(A([(-16,0),(16,0),(11,-9),(-11,-9)]),col,0,'encre',1.8,1.6,-1); d.shape(cr([(-29,-10),(-30,-52),(30,-52),(29,-10)],True,1),col,pi/2,'encre',2.2,1.9,12) if False else d.shape(rect(-30,-54,60,46),col,pi/2,'encre',2.2,1.9,12)
    d.shape(rect(-23,-48,46,33),'nuit',0,'encre',1.8,1.5,-1)
    if face is not None: # visage de l'IA
        c_=C[glow]; e=[2.6,3.4,.6][face%3]; [d.flat(ell(u,-36,2.8,e,n=10),'paille',0,1) for u in(-9,9)]; d.line(cr([(-9,-25),(0,-21-(face%2)*2),(9,-25)],n=5),'paille',2)
    if txt: [d.line([(-19,-43+6*i),(-19+w,-43+6*i)],glow,2) for i,w in enumerate(txt)]
    d.pop()
def tonneau(d,x,y,sc=1,col='brun',hoop='or_'):
    d.push(x,y,0,sc); p=np.vstack([cr([(-15,0),(-20.6,-20),(-15,-40)],n=7),cr([(15,-40),(20.6,-20),(15,0)],n=7)]); d.fill(p,col,pi/2,2.1,-1); [d.line(cr([(u*.76,-39),(u,-20),(u*.76,-1)],n=6),'brunf',1.2) for u in(-13,-6.5,0,6.5,13)]
    for y_,w_ in((5.5,16.9),(13,19),(27,19),(34.5,16.9)): q=cr([(-w_,-y_),(0,-y_+2.4),(w_,-y_)],n=5); d.line(q,'encre',4.2); d.line(q,hoop,2.4)
    d.line(close(p),'encre',2.2); d.shape(ell(0,-20,2.6,2.6,n=10),'paille',0,'encre',1.2,1,-1); d.pop()
def banniere(d,x,y,w,h,col='bordeaux',ph=0,em=True,pole=True,ph_=130):
    if pole: d.line([(x,y+ph_),(x,y-8)],'encre',5); d.line([(x,y+ph_),(x,y-8)],'or_',2.8)
    u=np.linspace(0,1,9); t=np.stack([x+u*w,y+np.sin(u*4+ph)*4*u],1); b=t[::-1]+[0,h]; m=[(x+w*1.0-w*.0,y+h/2+np.sin(4+ph)*4)]; p=np.vstack([t,A([[x+w*.82,y+h/2+math.sin(3.6+ph)*3.4]]),b]); d.shape(p,col,0,'encre',2,1.9,11)
    if em:
        cx,cy=x+w*.42,y+h/2+math.sin(1.7+ph)*1.8; k=h/34; d.line(close(ell(cx,cy,9.6*k,7.4*k)),'or_',2.2); [d.flat(ell(cx+s*3.4*k,cy,1.9*k,2.5*k,n=9),'or_',0,1) for s in(-1,1)]
def motif(d,k,x,y,i=0,flip=False):
    if k=='pig': pig(d,x,y+19,.56,flip,ph=i,col=['rose','rosef','brique','sauge'][i%4],ear=['rosef','bordeaux','garance','olive'][i%4])
    elif k=='chope': chope(d,x,y+17,.95,flip=flip)
    elif k=='jambon': jambon(d,x,y,1.0,-.3 if flip else .2)
    elif k=='houblon':
        d.line(cr([(x-27,y+15),(x-10,y-1),(x+8,y-9),(x+25,y-9)],n=7),'vert',2.6)
        d.shape(cr([(x+2,y-9),(x+1,y-19),(x+7,y-15),(x+11,y-22),(x+14,y-14),(x+21,y-15),(x+14,y-8)],True,3),'vert',.8,'encre',1.3,1.4,-1)
        for u,v,s in((-15,3,.92),(3,-1,1.08),(20,-2,.86)):
            q=cr([(x+u-3*s,y+v-3*s),(x+u+3*s,y+v-3*s),(x+u+7*s,y+v+3*s),(x+u+5.4*s,y+v+12*s),(x+u,y+v+19*s),(x+u-5.4*s,y+v+12*s),(x+u-7*s,y+v+3*s)],True,4); d.fill(q,'sauge',pi/2,1.4,-1)
            for j,(yy,ww) in enumerate(((2,6.4),(7,6.4),(12,4.8))): t_=np.linspace(-1,1,13); d.line(np.stack([x+u+t_*ww*s,y+v+(yy+2.6*np.abs(np.cos(t_*pi*(1 if j%2 else 1.5))))*s],1),'olive',1.3)
            d.line(close(q),'encre',1.6)
    elif k=='fourchettes': d.push(x,y,0,.42); fork(d,(0,20),-pi/2-.5,70,'or_',30,5); fork(d,(0,20),-pi/2+.5,70,'or_',30,5); d.pop()
    elif k=='corbeau': corbeau(d,x,y+2,1.05,flip=flip)
    elif k=='sauc': sauc(d,[(x-26,y-6),(x-8,y+10),(x+10,y-2),(x+27,y+9)],7,4)
    elif k=='marmite':
        [d.line([(x+u,y+10),(x+u*1.35,y+18)],'encre',4) for u in(-9,9)]
        for s in(-1,1): d.line(cr([(x+s*17,y-4),(x+s*25,y-5),(x+s*24,y+4),(x+s*17,y+4)],n=5),'encre',2.6)
        d.shape(cr([(x-16,y-9),(x-19,y+1),(x-13,y+12),(x,y+16),(x+13,y+12),(x+19,y+1),(x+16,y-9)],False,5),'cuivre',0,'encre',2,1.7,-1); d.line(cr([(x-17,y-1),(x,y+2.4),(x+17,y-1)],n=5),'or_',2); d.shape(cr([(x-19,y-9),(x,y-13.4),(x+19,y-9),(x,y-5.4)],True,5),'or_',0,'encre',1.7,1.4,-1)
    elif k=='poisson':
        d.push(x,y,0,1,flip); d.shape(cr([(-4,-7),(2,-14),(10,-9),(8,-4)],True,3),'bleu',.8,'encre',1.4,1.4,-1); d.shape(cr([(15,-1.6),(21,-6),(30,-11),(27,0),(30,11),(21,6),(15,1.6)],True,4),'bleu',0,'encre',1.6,1.5,-1)
        q=cr([(-27,1),(-19,-6.4),(-5,-9.6),(9,-6),(18,-1.6),(18,2),(9,6.6),(-5,9.8),(-19,6.6)],True,5); d.fill(q,'ciel',0,1.6,-1); d.line(cr([(-13,-7),(-9.6,0),(-13,7.4)],n=5),'encre',1.4)
        for a_,b_ in((-4,-4),(-4,3),(2,-.6),(8,-3),(8,2.6)): d.line(cr([(a_,b_-2.6),(a_+2.4,b_),(a_,b_+2.6)],n=4),'bleu',1.2)
        d.line(close(q),'encre',1.9); d.flat(ell(-19,-1.6,2.3,2.3,n=10),'creme',0,1); d.flat(ell(-19.2,-1.5,1.1,1.1,n=8),'encre',0,1); d.line([(-26,2.4),(-22,3.4)],'encre',1.2); d.pop()
    elif k=='couronne':
        d.shape(A([(x-17,y+12),(x-21,y-10),(x-10,y),(x,y-15),(x+10,y),(x+21,y-10),(x+17,y+12)]),'or_',pi/2,'encre',2,1.7,-1); [d.shape(ell(x+u,y+v,2.7,2.7,n=10),'garance',0,'encre',1.2,1,-1) for u,v in((-21,-12),(0,-17.4),(21,-12))]
        d.line([(x-17.4,y+5),(x+17.4,y+5)],'encre',1.3); [d.flat(ell(x+u,y+8.6,2.0,2.0,n=9),['garance','vert','garance'][j_],0,1) for j_,u in enumerate((-9,0,9))]
SEQ=['pig','chope','corbeau','jambon','pig','houblon','fourchettes','pig','marmite','sauc','couronne','pig','poisson','tonneau']
def bordure(d,x0,x1,y0,y1,seed=0,skip=lambda x:False):
    """bande de bordure : filets, barres obliques, betes et victuailles."""
    r=np.random.default_rng(seed); ym=(y0+y1)/2; P=118; i=int(x0//P)
    for y,c_ in((y0,'bleu'),(y1,'bleu')): [d.line(np.stack([np.linspace(a,min(a+200,x1),24),y+.9*np.sin(np.linspace(a,min(a+200,x1),24)*.03+seed)],1),c_,2.8) for a in np.arange(x0,x1,200)]
    x=x0
    while x<x1-10:
        k=int(round(x/P)); s=1 if k%2 else -1; c1,c2=[('garance','or_'),('bleu','or_'),('olive','garance'),('bordeaux','sauge')][k%4]
        for o,c_ in((0,c1),(9,c2)): d.line([(x-15*s+o,y1-3),(x+15*s+o,y0+3)],c_,4.4)
        kd=SEQ[(k*5+seed*3)%len(SEQ)]; cx=x+P/2+4
        if not skip(cx):
            if kd=='tonneau': tonneau(d,cx,ym+18,.9)
            else: motif(d,kd,cx,ym,k,flip=bool(k%2))
        x+=P
