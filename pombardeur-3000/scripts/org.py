import sys; sys.path.insert(0,'/home/user/work/axes')
from kit import *
import numpy as np
from skimage.measure import marching_cubes
def pork():
    m=mat('pork',(.8,.3,.27),0,.3,coat=.35); nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; I=b.inputs
    I['Subsurface Weight'].default_value=.3; I['Subsurface Radius'].default_value=(1,.3,.18); I['Subsurface Scale'].default_value=.09; I['Coat Roughness'].default_value=.12
    co=nt.nodes.new('ShaderNodeTexCoord')
    def nz(s,d=4,dist=0):
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Distortion'].default_value=dist; L(co.outputs['Object'],n.inputs['Vector']); return n
    a=nz(1.7,5,.8); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[0].color=(.36,.045,.04,1); e[1].position=.7; e[1].color=(.78,.27,.21,1); L(a.outputs['Fac'],r.inputs['Fac'])
    v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=4.2; wn=nz(3,3); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='VECTOR'; mx.inputs[0].default_value=.12; L(co.outputs['Object'],mx.inputs[4]); L(wn.outputs['Color'],mx.inputs[5]); L(mx.outputs[1],v.inputs['Vector'])
    f=nt.nodes.new('ShaderNodeValToRGB'); f.color_ramp.elements[0].position=.17; f.color_ramp.elements[0].color=(1,1,1,1); f.color_ramp.elements[1].position=.23; f.color_ramp.elements[1].color=(0,0,0,1); L(v.outputs['Distance'],f.inputs['Fac'])
    mc=nt.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; L(f.outputs['Color'],mc.inputs[0]); L(r.outputs['Color'],mc.inputs[6]); mc.inputs[7].default_value=(.90,.62,.46,1); L(mc.outputs[2],I['Base Color'])
    fn=nz(38,6); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.28; bp.inputs['Distance'].default_value=.02; L(fn.outputs['Fac'],bp.inputs['Height']); L(bp.outputs['Normal'],I['Normal'])
    mat('string',(.8,.68,.48),0,.8); mat('croute',(.33,.09,.035),0,.35,coat=.3); mat('paper',(.86,.76,.55),0,.8); mat('nail',(.85,.62,.42),0,.25,coat=.6)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r):
    q=[(p-a)/b for p,a,b in zip(P,c,r)]; return (np.sqrt(sum(t*t for t in q))-1)*min(r)
def cap(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; t=np.clip(sum((p-x)*y for p,x,y in zip(P,a,d))/(d@d),0,1); return np.sqrt(sum((p-(x+t*y))**2 for p,x,y in zip(P,a,d)))-(ra+(rb-ra)*t)
def iso(f,lo,hi,h=.022,m='pork'):
    g=[np.arange(a,b,h,dtype=np.float32) for a,b in zip(lo,hi)]; P=np.meshgrid(*g,indexing='ij'); v,t,_,_=marching_cubes(f(P).astype(np.float32),0,spacing=(h,)*3); v+=np.array(lo)
    me=bpy.data.meshes.new('chair'); me.from_pydata(v.tolist(),[],t[:,::-1].tolist()); me.update(); me.shade_smooth(); o=marque(bpy.data.objects.new('chair',me)); bpy.context.collection.objects.link(o); me.materials.append(M[m]); 
    s=o.modifiers.new('s','SMOOTH'); s.iterations=4; s.factor=.5; return o
def quat(d): return tuple(Vector(d).to_track_quat('Z','Y').to_euler())
def collar(p,d,R,w=.17,lug=None,n=10):
    e=quat(d); ring(p,R+.045,R-.09,w,'brass',e,.02); 
    for s in (-1,1): torus(Vector(p)+Vector(d).normalized()*s*w*.5,R+.03,.026,'gold',e)
    bolts(p,0,1,r=.001,h=.001); E_=Euler(e).to_matrix()
    for i in range(n): a=2*pi*i/n; q=E_@Vector((math.cos(a),math.sin(a),0)); cyl(Vector(p)+q*(R+.05),.024,.03,'steel',quat(q),n=6,bev=.004)
def bristles(pts,n,l,seed=2):
    R=random.Random(seed)
    for p,d in pts:
        for i in range(n):
            q=Vector(p)+Vector((R.gauss(0,.05),R.gauss(0,.05),0)); v=(Vector(d)+Vector((R.gauss(0,.35),R.gauss(0,.35),R.gauss(0,.1)))).normalized()*l*R.uniform(.6,1.2); tube([q,q+v*.5+Vector((0,0,.02)),q+v+Vector((R.gauss(0,.04),R.gauss(0,.04),-.03))],.005,'croute')
def yoke(x,y,z,R):
    cyl((x,y,.05),.17,.1,'brass'); cyl((x,y,(z-R)/2),.055,z-R,'brass'); cyl((x,y,(z-R)*.55),.09,.05,'gold')
    tube([(x,y+(R+.05)*math.sin(a),z-(R+.05)*math.cos(a)) for a in [(-1.25+i*.25) for i in range(11)]],.055,'brass')
    for s in (-1,1): ball((x,y+s*(R+.05)*math.sin(1.25),z-(R+.05)*math.cos(1.25)),.085,'brass')
def tag(p,s,rot=(pi/2,0,.12)):
    def f():
        box((0,-.02,0),(.86,.46,.012),'paper',.004); 
        for i,t in enumerate(s): text(t,(0,(.05-.15*i if len(s)>1 else -.04),.008),min(.115,.98/len(t)),'wine',(0,0,0),ex=.001)
        ring((0,.17,.006),.03,.014,.01,'brass')
    group(f,p,rot)
def bulbe(p,d,r):
    d=Vector(d).normalized(); e=quat(d); p=Vector(p); ring(p,r*1.12,r*.5,r*.4,'brass',e); bolts(p+d*r*.22,r*.92,8,ax=e,r=.018,h=.03); ball(p+d*r*.75,r,'amber'); coil(p+d*r*.7,r*.4,.014,r*1.0,5,'copper',e)
def crank(p,d):
    d=Vector(d).normalized(); p=Vector(p); e=quat(d); cyl(p+d*.05,.13,.12,'brass',e); cyl(p+d*.2,.035,.3,'steel',e); u=Vector((0,0,1)); tg('rot',p,d,.35); tube([p+d*.33,p+d*.35+u*.2+Vector((.1,0,0)),p+d*.36+u*.36+Vector((.22,0,0))],.03,'steel'); cyl(p+d*.36+u*.36+Vector((.22,0,0))+d*.1,.06,.22,'wood',e); tg()
def axis(x): return .06*math.sin(x*1.5)
def P1():  # l'Officiel : silhouette d'origine
    plinth(4.6,1.9); zc=1.32
    kn=[(-1.75,.44),(-1.45,.50),(-1.22,.43),(-.75,.70),(-.28,.49),(-.12,.47),(.38,.80),(.92,.52),(1.06,.50),(1.42,.64),(1.78,.40),(1.98,.15),(2.06,.13),(2.2,.33),(2.34,.44)]
    from scipy.interpolate import PchipInterpolator as Pi
    R=Pi([a for a,b in kn],[b for a,b in kn])
    def f(P):
        x,y,z=P; ax=.06*np.sin(x*1.5); z2=z-zc-ax; rho=np.sqrt(y*y+z2*z2); th=np.arctan2(z2,y)
        w=np.clip((x-1.35)/.6,0,1); pl=.10*w*np.abs(np.cos(th*7))*R(np.clip(x,-1.75,2.34))
        for c in (-1.32,-.2,1.0): pl=pl+.035*np.exp(-((x-c)/.2)**2)*np.cos(th*11+c*9)
        d=(rho-(R(np.clip(x,-1.75,2.34))-pl))*.7; d=smax(d,x-2.3+.05*np.cos(th*5),.05); d=smax(d,-1.7-x,.06)
        d=np.where(x>2.1,smax(d,-(rho-(R(np.clip(x,-1.75,2.34))-pl-.07)),.03),d)
        for c,r in (((.25,-.35,zc+.72),(.09,.09,.08)),((.62,.15,zc+.78),(.12,.11,.10)),((-.62,-.55,zc+.42),(.07,.07,.07)),((.55,-.76,zc-.05),(.08,.07,.08)),((1.45,-.45,zc+.42),(.08,.08,.07))): d=smin(d,ell(P,c,r),.07)
        # oreilles
        for s in (-1,1):
            q=ell(P,(-.72,s*.52,zc+.72),(.22,.13,.34)); q=smax(q,-ell(P,(-.86,s*.56,zc+.80),(.17,.10,.27)),.03); d=smin(d,q,.08)
        # nombril
        d=smax(d,-ell(P,(.38,-.86,zc+.12),(.13,.16,.13)),.08); return d
    iso(f,(-1.85,-1.05,.3),(2.45,1.05,2.6))
    for x in (-1.24,-.2,1.0): collar((x,0,zc+axis(x)),(1,.0,.09*math.cos(x*1.5)),float(R(x))+.03)
    # iris de laiton et boule rouge
    p=Vector((-1.72,0,zc-.03)); ring(p,.56,.38,.2,'brass','x'); torus(p-Vector((.1,0,0)),.52,.05,'gold','x'); bolts(p-Vector((.11,0,0)),.47,14,ax='x'); ball(p-Vector((.42,0,0)),.52,'red')
    for i in range(6): a=i*pi/3+.2; tube([p+Vector((-.08,.5*math.cos(a),.5*math.sin(a))),p+Vector((-.32,.57*math.cos(a),.57*math.sin(a))),p+Vector((-.6,.5*math.cos(a),.5*math.sin(a)))],.035,'brass')
    # ficelle de boucher
    for i in range(7): torus((1.97+i*.024,0,zc+axis(2)),.165,.017,'string','x')
    tube([(2.05,-.16,zc),(2.12,-.4,zc-.25),(2.05,-.42,zc-.62)],.015,'string'); tag((2.02,-.45,zc-.8),('HOMOLOGUÉ',))
    # queue en tire-bouchon cuivre
    n=80; tube([(2.2+.75*i/n,.17*math.sin(i/n*15)*(1-.3*i/n),zc+.02+.17*math.cos(i/n*15)*(1-.3*i/n)+.25*i/n) for i in range(n+1)],.035,'copper',poly=True); ball((2.95,.17*math.sin(15)*.7,zc+.27+.12*math.cos(15)),.06,'enam')
    bulbe((.12,.1,zc+.82),(-.1,-.1,1),.26); gauge((1.42,-.63,zc+.2),.17,(.15,0,.15),'GRAS',.9); crank((-.2,-.5,zc-.12),(0,-1,0)); ring((.38,-.76,zc+.12),.1,.05,.06,'brass','y'); 
    pipe([(-.2,-.1,zc+.5),(-.2,-.1,zc+1.02),(-.95,-.1,zc+1.02),(-1.24,-.1,zc+.45)],.04,'copper',.14)
    bristles([((-.75,-.1,zc+.68),(0,0,1)),((1.4,.05,zc+.64),(0,0,1)),((.62,.15,zc+.86),(0,0,1))],14,.17)
    yoke(-.72,0,zc-.05,.66); yoke(1.42,0,zc+.05,.6)
    return dict(t=(.2,0,1.15),d=11.4,az=-74,el=14)
def P2():  # la Couennette : gourde a collerettes, groin vers le ciel, trois pattes
    plinth(3.8,2.4); n=np.array([-.50,-.42,.757]); n=n/np.linalg.norm(n); c=np.array([-.62,-.42,2.62])
    legs=[(-.62,-.38),(.66,-.34),(.05,.6)]
    def f(P):
        x,y,z=P; d=smin(ell(P,(.05,0,1.12),(.98,.86,.62)),ell(P,(-.05,-.02,1.72),(.62,.58,.62)),.3)
        d=smin(d,cap(P,(-.12,-.08,1.95),tuple(c-n*.2),.40,.30),.18)
        for q,k in (((.62,-.5,1.25),.2),((.85,.1,1.5),.17),((.3,-.78,.98),.16),((-.75,-.42,1.15),.19)): d=smin(d,ell(P,q,(k,k,k)),.1)
        a=np.cross(n,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,n); q=[p-t for p,t in zip(P,c)]
        S=sum(p*t for p,t in zip(q,n)); A_=sum(p*t for p,t in zip(q,a)); B_=sum(p*t for p,t in zip(q,b))
        d=smin(d,smax(np.sqrt((A_/1.2)**2+B_**2)-.44,np.abs(S)-.1,.08),.08)
        for k in (-1,0,1): d=smax(d,-(np.sqrt(((A_-k*.25)/.75)**2+((B_-.06*(k==0))/1.2)**2+np.clip(-S-.14,0,None)**2)-.085),.04)
        th=np.arctan2(y,x); rr=np.sqrt(x*x+y*y)
        for z0,ro,ph,m_,am in ((1.02,1.42,0,9,.12),(1.40,1.12,1,8,.10),(1.72,.90,2,7,.085)):
            fr=smax(np.abs(z-z0+(rr-.7)*.35-am*np.sin(th*m_+ph)*np.clip((rr-.45)*1.6,0,1.3))-.045,smax(rr-(ro+.04*np.sin(th*m_*2)),.4-rr,.05),.05); d=smin(d,fr*.65,.06)
        for a_,b_ in legs: d=smin(d,cap(P,(a_*.8,b_*.8,.85),(a_*1.12,b_*1.12,.3),.25,.16),.14)
        q=ell(P,(.72,-.15,2.0),(.36,.13,.24)); q=smax(q,-ell(P,(.80,-.25,2.03),(.28,.10,.17)),.03); d=smin(d,q,.12)
        return d
    iso(f,(-1.75,-1.65,.12),(1.75,1.65,3.2))
    for a_,b_ in legs:
        ring((a_*1.09,b_*1.09,.34),.215,.12,.09,'brass')
        for k in (-1,1): ball((a_*1.12+k*.075,b_*1.12-.04,.12),.115,'nail',s=(.75,1.25,1.1))
    p=c-n*.33; collar(p,n,.33,.13)
    # boule rouge au bout d'une potence
    pipe([(.35,.25,2.0),(.35,.25,3.0),(1.55,-.1,3.0),(1.55,-.1,2.62)],.055,'copper',.3); coil((1.55,-.1,2.42),.09,.02,.36,6,'steel'); cyl((1.55,-.1,2.23),.13,.06,'brass'); ball((1.55,-.1,1.96),.29,'red')
    bulbe((-.72,.25,1.95),(-.8,.1,.6),.25); gauge((.18,-.66,1.9),.19,(-.25,0,.1),'GRAS',.35); crank((.62,-.62,1.3),(.45,-1,.1))
    bristles([((.85,.1,1.64),(.3,0,1)),((.15,-.1,2.28),(0,0,1))],16,.2)
    tube([(-.62,-.78,1.0),(-.66,-1.3,.95),(-.68,-1.42,.72)],.014,'string'); tag((-.68,-1.43,.52),('LOT N° 7','NE PAS LÉCHER'),(pi/2-.15,0,-.1))
    return dict(t=(.05,0,1.5),d=11.2,az=-88,el=13)
def P3():  # le Bretzel : boyau noue sur lui-meme
    plinth(3.6,1.9); zc=1.95; N_=420
    K=[]; 
    for i in range(N_): t=2*pi*i/N_; K.append(((math.sin(t)+2*math.sin(2*t))*.47,-math.sin(3*t)*.42,(math.cos(t)-2*math.cos(2*t))*.44+zc))
    K=np.array(K); rad=np.array([.30+.06*math.sin(9*2*pi*i/N_)+.03*math.sin(4*2*pi*i/N_) for i in range(N_)])
    from scipy.spatial import cKDTree; T=cKDTree(K)
    def f(P):
        Q=np.stack([p.ravel() for p in P],1); d,i=T.query(Q); return (d-rad[i]).reshape(P[0].shape)
    iso(f,(-2,-.95,.3),(2,.95,3.6))
    for i in range(9):
        j=int((i+.75)*N_/9)%N_; d=Vector(K[(j+2)%N_]-K[j-2]); 
        if i%3==0: collar(K[j],d,rad[j]+.02,.15)
        else:
            for s in (-1,0,1): torus(Vector(K[j])+d.normalized()*s*.034,rad[j]+.008,.02,'string',quat(d))
    # boule rouge prisonniere
    c=Vector((0,0,zc+.02)); ball(c,.36,'red'); torus(c,.4,.03,'gold','y')
    for a in (.5,2.6,4.7): bolts(c+Vector((math.cos(a)*.41,0,math.sin(a)*.41)),.0,1,r=.05,h=.1,ax='y')
    top=max(range(N_),key=lambda i:K[i][2]); p=Vector(K[top])
    def out(i): 
        v=Vector((K[i][0],0,K[i][2]-zc)); return v.normalized()
    ex=sorted(range(N_),key=lambda i:-math.hypot(K[i][0],K[i][2]-zc)); pk=[]
    for i in ex:
        if all(min(abs(i-j),N_-abs(i-j))>70 for j in pk): pk.append(i)
        if len(pk)==3: break
    up=[i for i in pk if K[i][2]>zc-.2]; 
    for n,i in enumerate(up): bulbe(Vector(K[i])+out(i)*(rad[i]+.0),out(i),.23)
    low=min(pk,key=lambda i:K[i][2]); zl=K[low][2]; 
    fr=sorted(range(N_),key=lambda i:K[i][1]); f0=fr[0]; f1=next(i for i in fr if min(abs(i-f0),N_-abs(i-f0))>70); f2=next(i for i in fr if all(min(abs(i-j),N_-abs(i-j))>70 for j in (f0,f1))); fs=sorted((f0,f1,f2),key=lambda i:K[i][2]); j=fs[2]; gauge(Vector(K[j])+Vector((0,-rad[j]-.04,0)),.17,(0,0,0),'NŒUD',.95); j=fs[1]; crank(Vector(K[j])+Vector((0,-rad[j]+.03,0)),(0,-1,0))
    zb=float(K[low][2]-rad[low]); box((K[low][0],0,.1),(1.2,.95,.2),'wood',.05); cyl((K[low][0],0,(zb+.1)/2+.05),.2,max(.1,zb),'brass'); ring((K[low][0],0,zb+.05),.36,.05,.16,'brass')
    n=70; a=pk[1]; b=Vector(K[a])
    j=fs[0]; q=Vector(K[j])+Vector((0,-rad[j],0)); tube([q,q+Vector((.05,-.12,-.2)),q+Vector((0,-.12,-.42))],.014,'string'); tag(q+Vector((0,-.13,-.6)),('NE PAS','DÉNOUER'))
    bristles([(Vector(K[k])+Vector((0,0,rad[k]-.02)),(0,0,1)) for k in ((top+25)%N_,(top-30)%N_)],14,.16)
    return dict(t=(0,0,1.62),d=11.3,az=-80,el=11)
if __name__=='__main__':
    k,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    reset(); pork(); c=globals()[k](); studio(c['t'],c['d'],c['az'],c['el'])
    if len(sys.argv)>5: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[5],compress=True)
    render(out,w,w*3//4,spp)
