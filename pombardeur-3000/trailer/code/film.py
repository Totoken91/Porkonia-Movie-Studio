"""python3 film.py plan W H spp dossier [debut fin pas] : les images animees d'un plan de la pub.
Les decors viennent de decors.py ; ici : cameras, gestes de l'appareil (memes regles que la page 3D), lumieres, meteo."""
import time
from decors import *
import decors as DC, base as BA
F0=dict(boule=0,salle=88,sel=177,oeil=290,route=352,tunnel=427,sommet=502,tempete=577,ecran=652,dessus=787,jambons=847,repas=922,ble=1012,eclate=1087,coupe=1207,gobelin=1282,orbite=1342,pack=1447); FINAL=1702
ORDRE=list(F0); LON={n:([*F0.values(),FINAL][i+1]-F0[n]) for i,n in enumerate(ORDRE)}
S=math.sin; sin=math.sin
def fcu(o,chemin,vals,idx=None):
    """valeurs par image (0..n-1) -> courbes"""
    v=np.asarray(vals,float); v=v[:,None] if v.ndim==1 else v; o.animation_data_create()
    if not o.animation_data.action: o.animation_data.action=bpy.data.actions.new('a_'+o.name)
    for k in range(v.shape[1]):
        for f,x in enumerate(v[:,k]):
            if v.shape[1]==1 and idx is None: setattr_path(o,chemin,x); o.keyframe_insert(chemin,frame=f)
            else: getattr(o,chemin)[k]=x; o.keyframe_insert(chemin,index=k,frame=f)
def setattr_path(o,c,x):
    if c.startswith('nodes'): 
        exec('o.'+c+'=x')
    else: setattr(o,c,x)
def force(mat,vals):
    """force d'une emission, image par image"""
    n=[x for x in mat.node_tree.nodes if x.type=='EMISSION'][0]; i=n.inputs[1]
    for f,x in enumerate(vals): i.default_value=x; i.keyframe_insert('default_value',frame=f)
def lum(o,vals):
    for f,x in enumerate(vals): o.data.energy=x; o.data.keyframe_insert('energy',frame=f)
def bouge(o,vals):
    for f,x in enumerate(vals): o.location=x; o.keyframe_insert('location',frame=f)
def tourne_(o,vals):
    for f,x in enumerate(vals): o.rotation_euler=x; o.keyframe_insert('rotation_euler',frame=f)
def camera_(N,fn):
    """fn(u,t) -> ecarts (dloc,dtgt,droll,kf) autour du cadrage valide par Kenny"""
    c=bpy.context.scene.camera; C=BA.CAM; der=None
    for f in range(N+1):
        dl,dt,dr,kf=fn(f/(N-1),f/25); l=C['loc']+dl; g=C['tgt']+dt; look(c,l,g,C['roll']+dr); q=c.rotation_quaternion.copy()
        if der is not None and q.dot(der)<0: q.negate(); c.rotation_quaternion=q
        der=q; c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f)
        c.data.lens=12*C['f']*kf; c.data.keyframe_insert('lens',frame=f)
        if c.data.dof.use_dof: c.data.dof.focus_distance=max(.05,float(np.linalg.norm(C['net']+(NET(f) if NET else 0)-l))); c.data.dof.keyframe_insert('focus_distance',frame=f)
NET=None
V=lambda *a:np.array(a,float)
# ------------------------------------------------------------------ gestes de l'appareil (memes regles que pombardeur.js)
T_=Matrix.Translation; R_=lambda x,a:Matrix.Rotation(a,4,Vector(x))
def autour(p,x,a): return T_(p)@R_(x,a)@T_(-p)
class Vie:
    def __init__(s,P,seuls=None):
        s.L=[]; cp={}
        for o in bpy.data.objects:
            if 'a' in o and o.parent is P: s.L.append((o,o['a'],Vector(o['pv']),Vector(o['ax']),float(o['k']),o.matrix_basis.copy()))
        for o,a,p,x,w,m in s.L:
            if a=='gco': cp.setdefault(o['gid'],(p,x))
        s.cp=cp
    def matrice(s,o,a,p,x,w,t,v,iris,paup):
        if a in('gco','gte') or a[:2]=='gb' and a!='gou':
            c=s.cp.get(o['gid'],(p,x)); vv=1+v*.22; q=R_((0,0,1),.13*S(t*.9*vv+w*5))@R_(c[1],.035*S(t*1.3*vv+w)); e=1+.012*S(t*2.6*vv+w*3); M=T_(c[0])@q@Matrix.Diagonal((e**-.5,e**-.5,e,1))@T_(-c[0])
            if a=='gco': return M
            if a=='gte': l=S(t*.43*vv+w*7); return M@T_(p)@R_(x,.42*(l**3+.35*S(t*1.1+w)))@R_(c[1],.09*S(t*1.7*vv+w*2))@T_(-p)
            k=a[2]; u=(t*(.75+.12*v)*vv+w)%1; b=0
            if k=='0': b=.09*S(t*1.6*vv+w)
            elif k=='1': b=-1.05*(1-math.cos(u/.62*math.pi))/2 if u<.62 else -1.05*(1-(u-.62)/.12) if u<.74 else .08*S((u-.74)*24)*math.exp(-(u-.74)*14)
            elif k=='2': b=.30*S(t*6*vv+w)
            elif k=='3': b=.20*S(t*5*vv+w)
            else: b=.38*S(t*2.4*vv+w)
            q=R_(x,b)
            if k=='2': q=q@R_((0,0,1),.25*S(t*6*vv+w+1))
            return M@T_(p)@q@T_(-p)
        if a=='rot': return autour(p,x,t*v*5*w)
        if a=='aig': return autour(p,x,S(t*2.1+w)*.25+S(t*(9+w)+w)*.10*v)
        if a=='gir': return autour(p,x,S(t*.5)*1.2+S(t*1.3)*.5)
        if a=='dial': c=(t*.35)%1; return autour(p,x,(c/.55 if c<.55 else 1-(c-.55)/.45)*3.6)
        if a=='bou': c=1+S(t*3.2)*.012; return T_(p)@Matrix.Scale(c,4)@T_(-p)
        if a=='pis': return T_((0,0,.11*(S(w+t*v*4)-S(w))))
        if a=='iris': 
            sq=Matrix.Diagonal((1,.8,1,1)); return T_(p)@sq@R_((0,0,1),iris[0])@R_((1,0,0),iris[1])@sq.inverted()@T_(-p)
        if a=='paup': return T_((0,0,-paup*.075))
        if a=='gou': c=(t*.45)%1; return T_((0,0,-.55*c*c))
        if a=='fum': 
            c=(t*.5+w*.25)%1; r=(.35+1.5*c)*(1 if c<.85 else max(1e-3,(1-c)/.15)); y=c*.95-w*.115; return T_((p.x*(1-r)+.16*S(c*5+w)-.02*w,p.y*(1-r),p.z*(1-r)+y-.02))@Matrix.Scale(r,4)
        if a=='lev': return autour(p,x,S(2*2.1+w*2.4+t*.8)*.35)
        return None
    def pose(s,t,v=1.0,iris=(0,0),paup=0):
        for o,a,p,x,w,m in s.L:
            A=s.matrice(o,a,p,x,w,t,v,iris,paup)
            if A is not None: o.matrix_basis=A@m
def ease(a,b,x): return sm(a,b,x)
def bruit1(f,g=0): return S(f*1.7+g)*.5+S(f*2.9+g*2.1)*.3+S(f*5.3+g*.7)*.2
# ------------------------------------------------------------------ animation de chaque plan : renvoie maj(f,t)
def a_boule(s,P,M,N,vie):
    ob=bpy.data.objects; B=V(-1.86,0,1.32); r=ob['raie']
    for f in range(N+1): u=f/N; l=V(-4.2,mixf(3.6,-1.7,ease(.05,.95,u)),3.4); r.location=l; r.rotation_euler=(Vector(B)-Vector(l)).to_track_quat('-Z','Y').to_euler(); r.keyframe_insert('location',frame=f); r.keyframe_insert('rotation_euler',frame=f)
    for n in('raie2','dos','fil'): lum(ob[n],[ob[n].data.energy*ease(-.1,.55,f/N) for f in range(N+1)]) if 0 else (lambda e:lum(ob[n],[e*ease(-.12,.5,f/N) for f in range(N+1)]))(ob[n].data.energy)
    camera_(N,lambda u,t:(V(-.42,.50,-.10)*(.5-u)*1.6,V(-.04,0,.02)*(u-.5),.05*(u-.5),1+.05*u)); return None
def a_salle(s,P,M,N,vie):
    for i in range(-3,9):
        m=bpy.data.materials.get('ver%d'%i)
        if not m: continue
        t0=.18+(8-i)*.24; force(m,[2.9*(0 if f/25<t0 else (.55 if int((f/25-t0)*25)%3==0 and f/25<t0+.22 else 1)) for f in range(N+1)])
    ob=bpy.data.objects
    for n in('cle','deb','con'): e=ob[n].data.energy; lum(ob[n],[e*(.16+.84*ease(.5,2.7,f/25)) for f in range(N+1)])
    ob['cle'].visible_glossy=False
    camera_(N,lambda u,t:(V(-1.15,-1.9,.02)*(1-u)+V(.25,.35,0)*u,V(0,0,.35)*(1-u),0,1)); return None
def a_sel(s,P,M,N,vie): camera_(N,lambda u,t:(V(1.5,-.35,0)*(1-u)*1.0+V(-1.5,.2,.05)*u,V(.40,0,0)*(1-u)+V(-.35,0,0)*u,0,1)); return None
def a_oeil(s,P,M,N,vie):
    camera_(N,lambda u,t:(V(-.05,-.13,.0)*(1-u)+V(.03,.07,0)*u,V(-.02,0,0)*(1-u),.02*(u-.5),1)); 
    def maj(f,t):
        a=.38 if t<.72 else mixf(.38,-.60,ease(.72,.88,t)); a+=.03*ease(1.3,1.36,t)-.03*ease(1.9,1.95,t); b=-.10*(1-ease(.72,.88,t)); vie.pose(t+7,1,(a,b),max(ease(.60,.70,t)-ease(.78,.90,t),ease(1.72,1.80,t)-ease(1.86,1.98,t))*.95)
    return maj
def convoi(s,P,N,v,balance,extra=('fill',)):
    global NET; ob=bpy.data.objects; b=P.location.copy(); NET=lambda f:V(-v*f,0,0)
    bouge(P,[(b.x-v*f,b.y+.03*balance*bruit1(f*.21,1),b.z+.022*balance*abs(bruit1(f*.55,3))) for f in range(N+1)]); tourne_(P,[(.012*balance*bruit1(f*.3,2),.008*balance*bruit1(f*.42,5),.010*balance*bruit1(f*.17,4)) for f in range(N+1)])
    for n in extra: q=ob[n].location.copy(); bouge(ob[n],[(q.x-v*f,q.y,q.z) for f in range(N+1)])
    s.render.use_motion_blur=True; s.render.motion_blur_position='CENTER'
def a_route(s,P,M,N,vie):
    """l'appareil suit la courbe de la route ; camera et lumiere tournent avec lui"""
    global NET; Rr=lambda x:30*(1-math.cos((x-4)/60)); X=[0.0]
    for f in range(N+2): X.append(X[-1]-.8/math.hypot(1,.5*S((X[-1]-4)/60)))
    fr=lambda f:(V(X[min(f,N+1)],Rr(X[min(f,N+1)])-Rr(0),0),math.atan(.5*S((X[min(f,N+1)]-4)/60))-math.atan(.5*S(-4/60)))
    def lo(f,q): p,a=fr(f); return p+V(q[0]*math.cos(a)-q[1]*S(a),q[0]*S(a)+q[1]*math.cos(a),q[2])
    b=np.array(P.location); bouge(P,[tuple(lo(f,b)+V(0,.03*bruit1(f*.21,1),.022*abs(bruit1(f*.55,3)))) for f in range(N+1)]); tourne_(P,[(.012*bruit1(f*.3,2)-.02*f/N,.008*bruit1(f*.42,5),fr(f)[1]+.010*bruit1(f*.17,4)) for f in range(N+1)])
    q=bpy.data.objects['fill']; l=np.array(q.location); bouge(q,[tuple(lo(f,l)) for f in range(N+1)]); tourne_(q,[tuple((Vector(lo(f,V(0,0,.6)))-Vector(lo(f,l))).to_track_quat('-Z','Y').to_euler()) for f in range(N+1)])
    C=BA.CAM; n0=C['net'].copy(); NET=lambda f:lo(f,n0)-n0; s.render.use_motion_blur=True; s.render.motion_blur_position='CENTER'
    def c(u,t): f=int(round(t*25)); d=V(-.7,.25,.30)*(1-u)+V(.55,.95,-.12)*u; return lo(f,C['loc']+d)-C['loc']+V(0,.02,.02)*bruit1(t*9,7),lo(f,C['tgt'])-C['tgt']+V(0,.012,.012)*bruit1(t*11,3),.03*(u-.5),1
    camera_(N,c); return None
def a_tunnel(s,P,M,N,vie):
    convoi(s,P,N,2.2,.7); camera_(N,lambda u,t:(V(-2.2*25*t,0,0)+V(-1.7,.3,-.05)*(1-u)+V(.35,-.25,.25)*u+V(0,.015,.015)*bruit1(t*12,7),V(-2.2*25*t,0,0),.26*(u-.35),1)); return None
def a_sommet(s,P,M,N,vie):
    L=BA.CAM['loc'].copy()
    def c(u,t): a=mixf(-.22,.24,u); g=mixf(.98,.80,u); q=V((L[0]*math.cos(a)-L[1]*S(a))*g,(L[0]*S(a)+L[1]*math.cos(a))*g,L[2]+mixf(-.5,.7,u)); return q-L,V(.3*(1-u),0,0),.04*(.5-u),1
    camera_(N,c); [bouge(o,[(.030*f,-.008*f,-.012*f) for f in range(N+1)]) for o in bpy.data.objects if o.name.startswith('poudre')]; return None
def a_tempete(s,P,M,N,vie):
    o=POSE['mer']; w=o.modifiers['o']; cx,cy=POSE['cx'],POSE['cy']; K=list(range(0,N+4,4)); A=[]; lo=BA.CAM['loc']; hc=[]
    for f in K:
        w.time=3.0+(N-f)/25*1.15; me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; Q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',Q); Q=Q.reshape(-1,3); k=(np.abs(Q[:,0]-cx)<2.4)&(np.abs(Q[:,1]-cy)<1.2); z=Q[k]; A.append(np.linalg.lstsq(np.c_[z[:,0]-cx,z[:,1]-cy,np.ones(len(z))],z[:,2],rcond=None)[0]); d=np.hypot(Q[:,0]-cx-lo[0],Q[:,1]-cy-lo[1]); hc.append(Q[d<2.0][:,2].max())
    from scipy.ndimage import gaussian_filter1d as g1
    fr=np.arange(N+1); A=np.stack([np.interp(fr,K,g1(np.array(A)[:,i],.8)) for i in range(3)],-1); hc=np.interp(fr,K,g1(np.array(hc),.8)); print('vague',A[::15].round(2).tolist(),hc[::15].round(2).tolist())
    z0=A[N,2]; bouge(P,[(0,0,a[2]-G-.42) for a in A]); tourne_(P,[(math.atan(a[1])*.8,-math.atan(a[0])*.9,.03*S(f*.06)) for f,a in enumerate(A)])
    global NET; NET=lambda f:V(0,0,A[min(f,N),2]-z0); camz=[max(lo[2]+(A[f,2]-z0)*.75,hc[f]+1.0) for f in fr]; camz=g1(np.array(camz),4)
    camera_(N,lambda u,t:(V(-.5*(1-u)+.4*u,-.2,camz[min(N,int(round(t*25)))]-lo[2]),V(0,0,(A[min(N,int(round(t*25))),2]-z0)*.9),.07*S(t*1.7),1.06+.10*u))
    fl=lambda t:max((math.exp(-(t-a)*9)*(1 if ((t-a)*25)%4<2.6 else .35) if t>=a else 0) for a in (.62,.78,2.28)); bpy.data.materials['eclair']; E=bpy.data.objects['flash'].data.energy; lum(bpy.data.objects['flash'],[E*(.05+1.5*fl(f/25)) for f in range(N+1)])
    ec=[q for q in bpy.data.objects if q.name.startswith('ec')and q.type=='CURVE']; pl=[q for q in bpy.data.objects if q.name.startswith('poudre')]
    for q in pl:
        for k in(1,2,3): c=q.copy(); bpy.context.scene.collection.objects.link(c); bouge(c,[(.065*f-3.0*k*0-.2145*14*k/1.0*0,0,14*k-.42*f) for f in range(N+1)])
        bouge(q,[(.065*f,0,-.42*f) for f in range(N+1)])
    def maj(f,t):
        w.time=3.0+(N/25-t)*1.15; vie.pose(t+3)
        for q in ec: q.hide_render=fl(t)<.12
    return maj
def a_ecran(s,P,M,N,vie):
    camera_(N,lambda u,t:(V(-.34,-.30,-.10)*(1-u)+V(.20,.12,.05)*u,V(-.10,0,0)*(1-u)+V(.03,0,0)*u,.03*(u-.5),1)); tx=bpy.data.objects['x_1020']; B={}
    for o in bpy.data.objects:
        if o.get('a')=='ecran' and o.type=='MESH' and abs(o.dimensions[0]-.03)<.004 and abs(o.dimensions[2]-.018)<.003: q=o.matrix_basis.translation; B.setdefault(round(q.x,3),[]).append((q.z,o))
    for v in B.values(): v.sort(key=lambda q:q[0])
    print('colonnes',len(B))
    def maj(f,t):
        vie.pose(t+5,1.3); n=11400 if t>=1.12 else 11399 if t>.62 else int(11399-(.62-t)*1530); tx.data.body='%d %03d'%(n//1000,n%1000)
        for i,(x,v) in enumerate(sorted(B.items())):
            h=max(1,int(round(len(v)*(.72+.34*bruit1(t*4.2,i*1.3))+(1 if 1.1<t<1.6 else 0)))); 
            for j,(_,o) in enumerate(v): o.hide_render=j>=h
    return maj
def a_dessus(s,P,M,N,vie):
    e=empty('tour')
    for o in list(bpy.data.objects):
        if o.parent is None and o.name.split('.')[0] in('cad','cer','chi'): o.parent=e
    tourne_(e,[(0,0,-.55*f/25*.55) for f in range(N+1)]); tourne_(P,[(0,0,.12+.34*f/25) for f in range(N+1)]); camera_(N,lambda u,t:(V(0,0,1.0)*(1-u)+V(0,0,-1.1)*u,V(0,0,0),0,1)); return None
def a_jambons(s,P,M,N,vie):
    J=[o for o in bpy.data.objects if o.name.split('.')[0]=='j']; R0=[o.rotation_euler.copy() for o in J]; force(bpy.data.materials['flamme'],[40*(1+.18*bruit1(f*.8)) for f in range(N+1)])
    camera_(N,lambda u,t:(V(.15,-.5,-.10)*(1-u)+V(-.6,.5,1.35)*u,V(0,0,-.10)*(1-u)+V(0,0,1.0)*u,0,1))
    def maj(f,t):
        vie.pose(t+2)
        for i,(o,r) in enumerate(zip(J,R0)): g=i//3; o.rotation_euler=(r[0]+.045*S(t*1.9+g*.7),r[1]+.055*S(t*1.6+g*1.9),r[2]+.03*S(t*.9+g))
    return maj
def a_repas(s,P,M,N,vie):
    ar=[o for o in bpy.data.objects if o.type=='ARMATURE']; camera_(N,lambda u,t:(V(0,.10,0)*u,V(0,0,0),0,1)); H=[o for o in bpy.data.objects if any(k in o.name.lower() for k in('helic','pale','helice'))]; print('casquette',[o.name for o in H],[ (a.name,[b.name for b in a.pose.bones][:12]) for a in ar][:1])
    def maj(f,t):
        vie.pose(t+4)
        for i,a in enumerate(ar):
            q=a.pose.bones.get('tete')
            if q: q.rotation_euler=(.16+.025*S(t*2.1+i*1.7),.03*S(t*1.1+i)+(.20*ease(1.5+.0,2.0,t) if i==1 else 0),.02*S(t*1.4+i*2))
            for b in('torse','buste','poitrine'):
                if b in a.pose.bones: a.pose.bones[b].scale=(1,1,1+.008*S(t*2.4+i))
    return maj
def a_ble(s,P,M,N,vie):
    global NET; v=2.7/N; b=P.location.copy(); NET=lambda f:V(-v*f,0,0)
    bouge(P,[(b.x-v*f,b.y,b.z+.012*bruit1(f*.25)) for f in range(N+1)]); tourne_(P,[(.012*bruit1(f*.16,2),.010*bruit1(f*.21,5),0) for f in range(N+1)]); q=bpy.data.objects['fill']; l=q.location.copy(); bouge(q,[(l.x-v*f,l.y,l.z) for f in range(N+1)])
    camera_(N,lambda u,t:(V(-v*25*t,0,0)+V(.35,-.15,.0)*(1-u)+V(-.25,.12,.14)*u,V(-v*25*t,0,0),.0,1)); bl=sorted({o.data for o in bpy.data.objects if o.name.split('.')[0]=='b'and o.type=='MESH' and o.data.name[0]=='b'},key=lambda m:m.name); 
    # phase de chaque gabarit : relue sur les touffes
    ph={}
    for o in bpy.data.objects:
        if o.name.split('.')[0]=='b' and o.type=='MESH' and o.data.name not in ph: ph[o.data.name]=int(((o.location.x*.30+o.location.y*.18)/TAU)%1*12)%12/12*TAU
    V0={}
    for m in bl: q=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',q); V0[m.name]=q.reshape(-1,3)
    C=[(o,o.location.copy(),o.rotation_euler.copy(),o.scale.copy()) for o in CHEMIN]; K2=[(o,np.array(o.location),o.scale.copy()) for o in COULOIR]; print('gabarits',len(bl),'chemin',len(C))
    def maj(f,t):
        vie.pose(t+6)
        for m in bl: q=V0[m.name].copy(); z=np.clip(q[:,2],0,None)**1.7; a=ph[m.name]; g=.5+.5*S(t*.9+a*.3); q[:,0]+=z*(.10*S(t*3.0+a)+.05*g); q[:,1]+=z*.05*S(t*2.3+a*1.0+1); q[:,2]-=z*.02; m.vertices.foreach_set('co',q.ravel()); m.update()
        xa=-2.50-v*f; cl_=np.array(s.camera.matrix_world.translation)
        for o,l,k in K2: c=ease(.40,1.25,math.hypot(l[0]-cl_[0],l[1]-cl_[1])); o.scale=(k[0],k[1],k[2]*max(c,.05))
        for o,l,r,k in C: 
            c=ease(-.10,.30,l.x-xa); o.scale=(k[0],k[1],k[2]*(1-.45*c)); o.rotation_euler=(r[0],-1.38*c,r[2]*(1-c)); o.location=(l.x,l.y,l.z)
    return maj
def a_eclate(s,P,M,N,vie):
    tourne_(P,[(0,0,mixf(-.16,.12,f/N)) for f in range(N+1)]); camera_(N,lambda u,t:(V(.2,.9,0)*(1-ease(.35,1.3,t))+V(0,.8,0)*ease(3.7,4.7,t),V(0,0,-.05)+V(0,0,-.35)*(1-ease(.35,1.1,t)+ease(3.7,4.5,t)),0,1+.42*(1-ease(.38,1.0,t))+.42*ease(3.75,4.6,t))); base={o.name:m for o,a,p,x,w,m in vie.L}; O=[(bpy.data.objects[n],*q) for n,q in DEP.items()]
    # la piece de trop : celle que la vision du ministere pointe (note A VERIFIER)
    bpy.context.view_layer.update(); c=s.camera; from bpy_extras.object_utils import world_to_camera_view as w2; s.frame_set(N//2); bpy.context.view_layer.update(); best=None
    for o,l,d,m,e in O:
        if not .05<e<.22: continue
        q=w2(s,c,o.matrix_world@(sum((Vector(v) for v in o.bound_box),Vector())/8)); r=math.hypot(q.x*1440-1093,(1-q.y)*1080-393); best=min(best,(r,o.name,o.get('gid'))) if best else (r,o.name,o.get('gid'))
    print('piece de trop',best); g=best[2]; TROP={o.name for o,*_ in O if o.get('gid')==g}; s['trop']=best[1]
    def maj(f,t):
        vie.pose(t+1,1.0); x=(t-.45)/.75; k=0 if x<0 else 1-(1-min(x,1))**4; k*=1+.045*max(0,t-1.2); r=ease(3.75,4.45,t); k*=(1-r)
        for o,l,d,m,e in O:
            kk=k if o.name not in TROP else (k if t<3 else max(k,1.13)); 
            if o.name in base: o.location=o.location+d*kk*1.15/1.15*ECL
            else: o.location=l+d*kk
    return maj
ECL=1.0
def a_coupe(s,P,M,N,vie):
    camera_(N,lambda u,t:(V(-1.3,1.9,-.40)*(1-u)+V(2.7,2.1,-.25)*u,V(-1.05,0,.05)*(1-u)+V(.95,0,.0)*u,0,1)); return lambda f,t:vie.pose(t+2,1.25)
def a_gobelin(s,P,M,N,vie):
    ob=bpy.data.objects; e=ob['feu'].data.energy; lum(ob['feu'],[e*(1+.35*bruit1(f*.9)) for f in range(N+1)]); camera_(N,lambda u,t:(V(.05,-.07,.01)*(1-u)+V(-.02,.03,0)*u,V(0,0,0),0,1.12)); return lambda f,t:vie.pose(t+GT,1.0)
GT=.55
def a_orbite(s,P,M,N,vie):
    r=P.rotation_euler.copy(); tourne_(P,[(r[0]+.05*S(f*.02),r[1]+.16*(f/N-.5),r[2]+.34*(f/N-.5)) for f in range(N+1)]); g=np.random.default_rng(4)
    for o in bpy.data.objects:
        if o.name.startswith('go') and o.name[2:3].isdigit(): l=np.array(o.location); v=g.normal(0,.0042,3); bouge(o,[tuple(l+v*(f-N/2)) for f in range(N+1)])
    camera_(N,lambda u,t:(V(-.8,-.6,-.45)*(1-u)+V(.6,.5,.35)*u,V(0,0,0),.10*(.5-u),1)); return None
def a_pack(s,P,M,N,vie):
    C=[o for o in bpy.data.objects if o.name.split('.')[0]=='cf']; g=np.random.default_rng(8); D=[(np.array(o.location),np.array(o.rotation_euler),g.uniform(.45,.95),g.uniform(-3.5,3.5,3),g.uniform(0,6)) for o in C]
    camera_(N,lambda u,t:(V(-.9,-1.3,.15)*(1-ease(0,6.5,t))+V(.35,.25,.0)*ease(0,9,t),V(0,0,0),0,1))
    def maj(f,t):
        vie.pose(t+1,1.0)
        for o,(l,r,v,w,p) in zip(C,D): z=-.95+(l[2]+.95-v*t)%8.2; o.location=(l[0]+.16*S(t*1.9+p),l[1]+.12*S(t*1.5+p*2),z+0); o.rotation_euler=r+w*t
    return maj
def reperes(plan,N,pts):
    """projette des points 3D : (x,y) en 1440x1080 image par image"""
    from bpy_extras.object_utils import world_to_camera_view as w2; s=bpy.context.scene; R={k:[] for k in pts}
    for f in range(0,N,3):
        s.frame_set(f); bpy.context.view_layer.update()
        for k,fn in pts.items(): q=w2(s,s.camera,Vector(fn(f))); R[k].append((f,q.x*1440,(1-q.y)*1080,q.z))
    import json; json.dump(R,open(f'r/{plan}.reperes.json','w'))
if __name__=='__main__':
    n,W,H,spp,dos=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]; N=LON[n]; a,b,k=(list(map(int,sys.argv[6:9]))+[0,N,1][len(sys.argv)-6:])[:3] if len(sys.argv)>6 else (0,N,1); t0=time.time(); os.makedirs(dos,exist_ok=True)
    s,P=ouvrir(PLANS[n],W,H,spp,transp=n=='orbite'); r=s.render; r.threads_mode='FIXED'; r.threads=int(os.environ.get('TH','2')); M=matieres(); bouts(P,M); vie=Vie(P); globals()['p_'+n](s,P,M); s.cycles.denoising_prefilter=os.environ.get('PF','FAST'); r.use_persistent_data=os.environ.get('PD','1')=='1'; r.image_settings.exr_codec='DWAA'; r.motion_blur_shutter=.5; s.cycles.use_animated_seed=True; s.cycles.use_light_tree=os.environ.get('LT','0')=='1'
    maj=globals()['a_'+n](s,P,M,N,vie) or (lambda f,t:vie.pose(t+3)); t1=time.time(); print(n,'construction %.0f s'%(t1-t0),flush=True)
    pt=dict(ecran=dict(e=lambda f:(-.92,-.985,-.245),g=lambda f:(-1.25,-.985,-.365),d=lambda f:(-.59,-.985,-.125)),oeil=dict(e=lambda f:(-1.2,-.5,1.51),g=lambda f:(-1.35,-.5,1.36),d=lambda f:(-1.05,-.5,1.66)),gobelin=dict(e=lambda f:(-1.95,-.68,-.75),g=lambda f:(-2.02,-.70,-.84),d=lambda f:(-1.875,-.70,-.655)))
    if n=='eclate':
        q=bpy.data.objects[s['trop']]; bo=[o for o in bpy.data.objects if o.get('a')=='bou'][0]; pt['eclate']=dict(t=lambda f:(maj(f,f/25),bpy.context.view_layer.update(),tuple(q.matrix_world@(sum((Vector(v) for v in q.bound_box),Vector())/8)))[2],b=lambda f:tuple(bo.matrix_world@(sum((Vector(v) for v in bo.bound_box),Vector())/8)))
    if n in pt: reperes(n,N,pt[n])
    for f in range(a,b,k):
        out=f'{dos}/{f:04d}.exr'
        if os.path.exists(out) and not os.environ.get('REFAIRE'): continue
        t2=time.time(); s.frame_set(f); maj(f,f/25); tmp=out[:-4]+'.part.exr'; r.filepath=os.path.abspath(tmp); bpy.ops.render.render(write_still=True); os.rename(tmp,out)
        c=s.camera; np.savetxt(out+'.cam',list(c.matrix_world.translation)+list(c.rotation_quaternion)+[c.data.lens/12]); print('IMG',n,f,'%.1f s'%(time.time()-t2),flush=True)
