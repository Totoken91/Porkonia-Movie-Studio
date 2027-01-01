"""La machine à jetons, les jetons : modelés pour de bon, aux cotes lues sur la photo."""
import numpy as np, math, bpy, bmesh
def _mat(g,n,c,r,met=0.,bump=0.,sc=80.,tache=None):
    m=bpy.data.materials.new(n);t,b=g['noeuds'](m);N=t.nodes;L=t.links;b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
    o=N.new('ShaderNodeTexCoord')
    if tache:
        z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=tache[1];z.inputs['Detail'].default_value=6;L.new(o.outputs['Object'],z.inputs['Vector'])
        if len(tache)>2: mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=tache[2];L.new(o.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],z.inputs['Vector'])
        k=N.new('ShaderNodeValToRGB');k.color_ramp.elements[0].position=.35;k.color_ramp.elements[1].position=.68;k.color_ramp.elements[0].color=(*c,1);k.color_ramp.elements[1].color=(*tache[0],1);L.new(z.outputs[0],k.inputs[0]);L.new(k.outputs[0],b.inputs['Base Color'])
    if bump:
        z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;L.new(o.outputs['Object'],z.inputs['Vector']);u=N.new('ShaderNodeBump');u.inputs['Distance'].default_value=bump;L.new(z.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    return releve(g,m)
def releve(g,m):
    """la teinte relevée sur la photo, projetée depuis l'appareil : multiplie la couleur et le reflet"""
    import os
    if not os.path.exists('tex/objets.npy') or g['E_']('NU'): return m
    im=bpy.data.images.get('objets')
    if not im:
        a=np.load('tex/objets.npy')[::-1];im=bpy.data.images.new('objets',a.shape[1],a.shape[0],alpha=False,float_buffer=True,is_data=True);q=np.ones((*a.shape[:2],4),np.float32);q[...,:3]=a;im.pixels.foreach_set(q.ravel());im.pack()
    t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];F=g['F'];ge=N.new('ShaderNodeNewGeometry')
    def v(op,*k):
        x=N.new('ShaderNodeVectorMath');x.operation=op
        for i,w in enumerate(k):
            if hasattr(w,'is_output'):L.new(w,x.inputs[i])
            else:x.inputs[i].default_value=tuple(map(float,w))
        return x.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def f(op,a,c,d=None):
        x=N.new('ShaderNodeMath');x.operation=op
        for i,w in enumerate((a,c,d)):
            if w is None:continue
            if hasattr(w,'is_output'):L.new(w,x.inputs[i])
            else:x.inputs[i].default_value=float(w)
        return x.outputs[0]
    p=v('SUBTRACT',ge.outputs['Position'],g['C']);R=g['R'];X,Y,Z=[v('DOT_PRODUCT',p,R[i]) for i in range(3)];c0=g['proj'](np.array([g['C']+R[2]]))[0]
    co=N.new('ShaderNodeCombineXYZ');L.new(f('MULTIPLY_ADD',f('DIVIDE',X,Z),F/1448,(c0[0]+.5)/1448),co.inputs[0]);L.new(f('MULTIPLY_ADD',f('DIVIDE',Y,Z),-F/1086,1-(c0[1]+.5)/1086),co.inputs[1])
    i=N.new('ShaderNodeTexImage');i.image=im;i.extension='EXTEND';L.new(co.outputs[0],i.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(i.outputs[0],x.inputs[7]);B=b.inputs['Base Color']
    if B.is_linked:L.new(B.links[0].from_socket,x.inputs[6])
    else:x.inputs[6].default_value=B.default_value
    L.new(x.outputs[2],B);L.new(i.outputs[0],b.inputs['Specular Tint']);return m
def tour(g,n,pts,mat,M,k=40):
    """révolution autour de l'axe z local ; M : matrice 4x4 monde"""
    V=[(r*math.cos(a),r*math.sin(a),z) for r,z in pts for a in np.linspace(0,2*math.pi,k,endpoint=False)];f=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(pts)-1) for i in range(k)]+[tuple(range(k))[::-1],tuple(range((len(pts)-1)*k,len(pts)*k))]
    o=g['maille'](n,V,f,None,mat,95);o.matrix_world=M;lisse(o);return o
def lisse(o,a=40):
    for p in o.data.polygons:p.use_smooth=True
    o.data.set_sharp_from_angle(angle=math.radians(a))
def repere(p,x,y,z):
    from mathutils import Matrix
    M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=z;M[:3,3]=p;return Matrix(M.tolist())
def axe(p,d):
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,[.3,.9,.1]);x/=np.linalg.norm(x);return repere(p,x,np.cross(d,x),d)
def corps(g,n,w,p,h,r1,r2,ar,mat,M,seg=7):
    """boîte de tôle au dos rond : profil dans (y,z), extrudé sur la largeur, toutes arêtes adoucies"""
    P=[(0,0)]+[(r1-r1*math.cos(a),h-r1+r1*math.sin(a)) for a in np.linspace(0,math.pi/2,22)]+[(p-r2+r2*math.sin(a),h-r2+r2*math.cos(a)) for a in np.linspace(0,math.pi/2,14)]+[(p,0)];k=len(P)
    V=[(x,y,z) for x in(0,w) for y,z in P];f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,k+i,k+(i+1)%k,(i+1)%k) for i in range(k)]
    o=g['maille'](n,V,f,None,mat,95);o.matrix_world=M;b=o.modifiers.new('b','BEVEL');b.width=ar;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(50);lisse(o,80);b.harden_normals=True;return o
def boite(g,n,d,mat,M,ar=.002):
    x,y,z=d;V=[(i*x,j*y,k*z) for k in(0,1) for j in(0,1) for i in(0,1)];o=g['maille'](n,V,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],None,mat,95);o.matrix_world=M;b=o.modifiers.new('b','BEVEL');b.width=ar;b.segments=3;lisse(o,80);return o
def poser(g):
    E3,N3,Z3,ZC=g['E3'],g['N3'],g['Z3'],g['ZC'];sG,surG,prof=g['sG'],g['surG'],g['prof'];O3=g['O3']
    lai=_mat(g,'laiton',(.225,.148,.026),.44,.8,.0004,40,((.165,.108,.019),7));sol=g['surz']
    a=sol(797.1,570.4,ZC);b=sol(838.0,570.9,ZC);c=sol(851.0,567.4,ZC);w=float((b-a)@E3);s0=float((a-O3)@E3);d0=float((a-O3)@N3);p=float((c-b)@N3)*.68
    P0=O3+E3*s0+N3*d0+Z3*ZC;h=float(surG(820,490.3,d0+p*.55)[2])-ZC-.004;print('machine',w,p,h,'saillie',d0)
    Mx=lambda q:repere(q,E3,N3,Z3)
    corps(g,'machine',w,p,h,p*.90,p*.09,.011,lai,Mx(P0+Z3*.004))
    boite(g,'embase',(w+.008,p+.008,.011),lai,Mx(P0-E3*.004-N3*.004+Z3*.0005),.003)
    dy=d0+p*.55;A_=surG(849,498.8,dy);B_=surG(865.3,498.6,dy);L=float((B_-A_)@E3);z=float(A_[2]+B_[2])/2;s=float((A_-O3)@E3);Ax=O3+E3*(s-.012)+N3*dy+Z3*z
    ac=_mat(g,'acier',(.45,.36,.32),.22,1);q=L+.012;r=.0155
    tour(g,'axe',[(.0,0),(.021,0),(.021,.014),(r,.016),(r,q*.52),(.0135,q*.53),(.0135,q*.56),(r,q*.57),(r,q-.004),(r-.004,q),(0.0005,q)],ac,axe(Ax,E3))
    ps=lambda x,y:surG(x,y,dy);l0,l1,l2=ps(859.6,495.5),ps(858.6,476.5),ps(857.1,448.2);u=l2-l0;H_=np.linalg.norm(u);h1=np.linalg.norm(l1-l0)
    tour(g,'tige',[(.0005,-.006),(.0085,-.005),(.0085,.006),(.0062,.008),(.0100,.016),(.0115,.024),(.0100,.031),(.0060,.035),(.0062,h1*.7),(.0078,h1+.004)],ac,axe(l0,u))
    no=_mat(g,'poignée',(.005,.0035,.001),.36,0,.0003,60);k=H_-h1
    tour(g,'poignée',[(.0005,0),(.0125,0),(.0135,.004),(.0150,k*.25),(.0185,k*.55),(.0205,k*.78),(.0190,k*.90),(.0135,k*.97),(.006,k*.998),(.0005,k)],no,axe(l1,u))
    b0,b1=ps(857.6,500.5),ps(864.6,513.2);v=b1-b0;k=np.linalg.norm(v);tour(g,'bec',[(.0005,0),(.0068,0),(.0062,k*.5),(.0055,k-.002),(.0045,k),(.0035,k-.004),(.0005,k-.006)],ac,axe(b0,v))
    # jetons
    bo=_mat(g,'bois de jeton',(.325,.15,.012),.45,0,.0010,90,((.17,.072,.005),22,(1,1,3)));rng=np.random.default_rng(4)
    for i,(x0,x1,y0,y1) in enumerate(((911.0,949.4,562.8,572.4),(911.2,948.5,552.2,562.3),(910.7,949.9,541.4,551.8))):
        dd=g['JO'].get('jetons_d',.07);a=surG(x0,y1,dd);b=surG(x1,y1,dd);R_=float((b-a)@E3)/2;c=(a+b)/2
        if i==0:zz=ZC+.0005
        e=float(surG((x0+x1)/2,y0,dd)[2]-surG((x0+x1)/2,y1,dd)[2])+.001;c[2]=zz;k=.0036;R_-=(.001,.0035,.0)[i]
        o=tour(g,'jeton%d'%i,[(.0005,0),(R_-k,0),(R_-k*.3,k*.3),(R_,k),(R_*1.0,e*.5),(R_,e-k),(R_-k*.3,e-k*.3),(R_-k,e),(.0005,e)],bo,repere(c,E3,N3,Z3),64);o.rotation_euler.z+=rng.uniform(0,6);zz+=e+.0008
