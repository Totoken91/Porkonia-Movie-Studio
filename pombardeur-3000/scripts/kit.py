import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
pi=math.pi
FONT='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
WEB=[0]; LISTE=[]; GID=[0,0,0]; SC=[1.]; TAG=[None]; SOL=[-.45]; M={}; CUT=[]; LIQ=[]; HIDE=[]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); LISTE.clear(); CUT.clear(); HIDE.clear(); LIQ.clear(); mats()
def mat(n,c,metal=0,rough=.4,trans=0,emit=0,coat=0,ior=1.45,bump=0,scale=30):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*c,1); I['Metallic'].default_value=metal; I['Roughness'].default_value=rough
    I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat
    if emit: I['Emission Color'].default_value=(*c,1); I['Emission Strength'].default_value=emit
    nt=m.node_tree
    if bump or metal:
        nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=6
        co=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'],nz.inputs['Vector'])
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=max(.03,rough-.09); mr.inputs['To Max'].default_value=rough+.14
        nt.links.new(nz.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],I['Roughness'])
        if bump:
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
            nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],I['Normal'])
    M[n]=m; return m
def wood():
    m=mat('wood',(.2,.08,.03),0,.35,coat=.4); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.6,9,9)
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=9; nz.inputs['Distortion'].default_value=.6
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.07,.022,.008,1); r.color_ramp.elements[1].color=(.36,.15,.055,1)
    r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72
    L=nt.links.new; L(co.outputs['Object'],mp.inputs['Vector']); L(mp.outputs['Vector'],nz.inputs['Vector']); L(nz.outputs['Fac'],r.inputs['Fac']); L(r.outputs['Color'],b.inputs['Base Color'])
def mats():
    mat('copper',(.78,.33,.16),1,.22); mat('brass',(.86,.58,.18),1,.2); mat('steel',(.6,.61,.63),1,.26); mat('dark',(.07,.075,.085),1,.38)
    mat('iron',(.10,.105,.115),.6,.55,bump=.25,scale=60); mat('chrome',(.85,.86,.88),1,.06)
    mat('red',(.55,.008,.012),0,.14,coat=1); mat('cut',(.62,.03,.02),0,.45); mat('amber',(1,.36,.02),0,.04,trans=.9,emit=.1,ior=1.34)
    mat('glow',(1,.24,.01),0,.4,emit=2.6); mat('hot',(1,.10,.01),0,.4,emit=2.2); mat('green',(.1,1,.25),0,.4,emit=4)
    mat('glass',(1,1,1),0,.02,trans=1,ior=1.25); mat('ivory',(.80,.74,.60),0,.25,coat=.6); mat('black',(.015,.015,.017),0,.4)
    mat('rubber',(.03,.03,.032),0,.7); mat('enam',(.80,.17,.0),0,.18,coat=1); mat('pcb',(.012,.17,.07),0,.35,coat=.5); mat('gold',(1,.68,.22),1,.18)
    mat('white',(.85,.84,.8),0,.4); mat('blue',(.02,.09,.4),0,.3); mat('jelly',(1,.45,.07),0,.1,trans=.95,ior=1.12); mat('lead',(.28,.29,.32),1,.5)
    mat('wine',(.22,.012,.02),0,.2,coat=1); wood()
def lod(hi,r,a=14,b=280,mx=104): return hi if not WEB[0] else int(max(6,min(hi,mx,a*(1 if SC[0]==1 else .8)+r*b*SC[0]*(1 if SC[0]==1 else 1.8))))
def ens(f):
    """tout ce que f construit forme une seule piece de l'eclate"""
    if not GID[0]: GID[1]+=1
    GID[0]+=1; f(); GID[0]-=1
def tg(kind=None,pv=(0,0,0),ax=(1,0,0),k=0.): TAG[0]=(kind,tuple(pv),tuple(ax),float(k)) if kind else None
def marque(o):
    LISTE.append(o)
    if not GID[0]: GID[1]+=1
    o['gid']=GID[1]
    if TAG[0]: o['a'],o['pv'],o['ax'],o['k']=TAG[0]
    return o
def fin(bm,name,m,loc=(0,0,0),rot=(0,0,0),smooth=True,cut=False,bev=0,ang=35):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name+str(len(LISTE))); bm.to_mesh(me); bm.free(); o=marque(bpy.data.objects.new(name+'_'+str(len(LISTE)),me)); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=rot; me.materials.append(M[m])
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(ang))
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4 if not WEB[0] else (2 if bev*SC[0]>.012 else 1); b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    if cut: CUT.append(o)
    return o
AX={'z':(0,0,0),'x':(0,pi/2,0),'y':(pi/2,0,0)}
def rotof(ax): return AX[ax] if isinstance(ax,str) else ax
def cyl(p,r,h,m,ax='z',bev=.015,n=64,cut=False,r2=None):
    n=n if n<20 else lod(n,max(r,r2 or 0)); bev=0 if WEB[0] and r*SC[0]<.02 else bev; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    return fin(bm,'cyl',m,p,rotof(ax),cut=cut,bev=min(bev,h*.3))
def ring(p,ro,ri,h,m,ax='z',bev=.012,cut=False):
    return lathe([(ri,-h/2),(ro,-h/2),(ro,h/2),(ri,h/2)],m,p,rotof(ax),cut=cut,bev=min(bev,h*.3))
def box(p,s,m,bev=.03,rot=(0,0,0),cut=False):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    return fin(bm,'box',m,p,rot,cut=cut,bev=bev)
def ball(p,r,m,cut=False,s=(1,1,1)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=lod(64,r,10,130),v_segments=lod(40,r,7,90,36),radius=r); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    return fin(bm,'ball',m,p,cut=cut,ang=80)
def torus(p,R,r,m,ax='z',cut=False):
    return lathe([(R+r*math.cos(a*2*pi/n_),r*math.sin(a*2*pi/n_)) for n_ in [lod(20,r,6,250,14)] for a in range(n_)],m,p,rotof(ax),cut=cut)
def lathe(pr,m,p=(0,0,0),rot=(0,0,0),n=96,cut=False,bev=0):
    n=lod(n,max(q[0] for q in pr),12,110,72); bm=bmesh.new(); rs=[]
    for i in range(n):
        a=2*pi*i/n; rs.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for r,z in pr])
    k=len(pr)
    for i in range(n):
        for j in range(k):
            A,B=rs[i],rs[(i+1)%n]; q=(j+1)%k
            bm.faces.new((A[j],B[j],B[q],A[q]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6)
    return fin(bm,'lathe',m,p,rot,cut=cut,bev=bev)
def smooth(pr,k=6):
    out=[]; n=len(pr)
    for i in range(n-1):
        p0,p1,p2,p3=pr[max(i-1,0)],pr[i],pr[i+1],pr[min(i+2,n-1)]
        for t in range(k):
            t/=k; out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    return out+[tuple(pr[-1])]
def shell(pr,th,m,p=(0,0,0),cut=True):
    pr=smooth(pr); inn=[]
    for i,(r,z) in enumerate(pr):
        a=pr[max(i-1,0)]; b=pr[min(i+1,len(pr)-1)]; dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz) or 1
        inn.append((max(.001,r-dz/l*th),z+dx/l*th))
    return lathe(pr+inn[::-1],m,p,cut=cut)
def tube(pts,r,m,cyc=False,poly=False,radii=None,res=10):
    c=bpy.data.curves.new('t'+str(len(LISTE)),'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=(res if r>.03 else 4) if not WEB[0] else (0 if r*SC[0]<.0012 else 1 if r*SC[0]<.02 else 2 if r<.05 else 3); c.use_fill_caps=True; c.resolution_u=12 if not WEB[0] else 5
    if poly:
        s=c.splines.new('POLY'); s.points.add(len(pts)-1)
        for i,q in enumerate(pts): s.points[i].co=(*q,1); s.points[i].radius=radii[i] if radii else 1
        s.use_smooth=True
    else:
        s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
        for i,q in enumerate(pts):
            b=s.bezier_points[i]; b.co=q; b.handle_left_type=b.handle_right_type='AUTO'
    s.use_cyclic_u=cyc; o=marque(bpy.data.objects.new('t_'+str(len(LISTE)),c)); bpy.context.collection.objects.link(o); c.materials.append(M[m]); return o
def pipe(pts,r,m,rad=None):
    """tuyau a coudes arrondis + brides"""
    rad=rad or r*2.6; P=[Vector(q) for q in pts]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u=(a-b); v=(c-b); d=min(rad,u.length*.49,v.length*.49); s=b+u.normalized()*d; e=b+v.normalized()*d
        out+= [s*(1-t)**2+b*2*t*(1-t)+e*t*t for t in [i/10 for i in range(11)]]
    out.append(P[-1])
    for a,b in ((P[0],P[1]),(P[-1],P[-2])):
        d=(b-a).normalized(); q=d.to_track_quat('Z','Y').to_euler(); cyl(a+d*.03,r*1.55,.05,'brass',tuple(q)); 
        for i in range(6):
            t=i*pi/3; w=d.to_track_quat('Z','Y')@Vector((math.cos(t)*r*1.32,math.sin(t)*r*1.32,0)); cyl(a+d*.065+w,r*.16+.006,.03,'steel',tuple(q),n=6,bev=.003)
    return tube(out,r,m,poly=True)
def coil(p,R,r,h,turns,m,ax=None,ends=0):
    q_=36 if not WEB[0] else 14; n=int(turns*q_); pts=[(R*math.cos(i/q_*2*pi),R*math.sin(i/q_*2*pi),h*(i/n-.5)) for i in range(n+1)]
    o=tube(pts,r,m,poly=True,res=5); o.location=p
    if ax: o.rotation_euler=rotof(ax)
    return o
def bolts(p,R,n,m='steel',r=.028,h=.035,ax='z',ph=0):
    e=Euler(rotof(ax)).to_matrix()
    for i in range(n):
        a=2*pi*i/n+ph; cyl(Vector(p)+e@Vector((R*math.cos(a),R*math.sin(a),0)),r,h,m,ax,n=6,bev=.004)
def gear(p,R,h,n,m,ax='z',hole=.25,ph=0):
    bm=bmesh.new(); pts=[]
    for i in range(n):
        for f,rr in ((-.27,.86),(-.15,1),(.15,1),(.27,.86)):
            a=2*pi*(i+f)/n+ph; pts.append((R*rr*math.cos(a),R*rr*math.sin(a)))
    k=len(pts); lo=[];hi=[];li=[];hi2=[]
    for x,y in pts:
        a=math.atan2(y,x); lo.append(bm.verts.new((x,y,-h/2))); hi.append(bm.verts.new((x,y,h/2)))
        cx,cy=R*hole*math.cos(a),R*hole*math.sin(a); li.append(bm.verts.new((cx,cy,-h/2))); hi2.append(bm.verts.new((cx,cy,h/2)))
    for i in range(k):
        j=(i+1)%k
        for q in ((lo[i],lo[j],hi[j],hi[i]),(li[j],li[i],hi2[i],hi2[j]),(hi[i],hi[j],hi2[j],hi2[i]),(lo[j],lo[i],li[i],li[j])): bm.faces.new(q)
    o=fin(bm,'gear',m,p,rotof(ax),ang=25,bev=.006); ring(p,R*hole*1.7,R*hole*.8,h*1.5,m,ax); return o
def text(s,p,size,m,rot=(pi/2,0,0),ex=.012,al='CENTER'):
    c=bpy.data.curves.new('x'+str(len(LISTE)),'FONT'); c.body=s; c.size=size; c.extrude=ex; c.bevel_depth=.002 if size>.12 and not WEB[0] else 0; c.resolution_u=12 if not WEB[0] else 3; c.align_x=al; c.align_y='CENTER'
    c.font=bpy.data.fonts.load(FONT,check_existing=True); o=marque(bpy.data.objects.new('x_'+str(len(LISTE)),c)); bpy.context.collection.objects.link(o); o.location=p; o.rotation_euler=rot; c.materials.append(M[m]); return o
def group(f,p,rot):
    """execute f() puis place tout ce qui vient d'etre cree"""
    i_=len(LISTE); ens(f); T=Matrix.Translation(p)@Euler(rot).to_matrix().to_4x4()
    for o in LISTE[i_:]:
        o.matrix_basis=T@o.matrix_basis
        if 'a' in o: o['pv']=tuple(T@Vector(o['pv'])); o['ax']=tuple(T.to_3x3()@Vector(o['ax']))
def gauge(p,r,rot=(0,0,0),lab='x1000',v=.7):
    def f():
        cyl((0,.0,0),r,.12,'brass','y',.02); cyl((0,-.062,0),r*.86,.01,'white','y',0)
        for i in range(21):
            a=math.radians(225-270*i/20); L=.16 if i%5==0 else .08; q=r*.8
            box((math.cos(a)*(q-r*L/2),-.07,math.sin(a)*(q-r*L/2)),(r*L,.006,r*.022),'red' if i>15 else 'black',0,(0,-a,0))
        tg('aig',(0,-.08,0),(0,1,0),v+lab.__len__()); a=math.radians(225-270*v); box((math.cos(a)*r*.3,-.08,math.sin(a)*r*.3),(r*.72,.008,r*.04),'red',0,(0,-a,0)); tg(); cyl((0,-.08,0),r*.08,.03,'brass','y')
        text(lab,(0,-.07,-r*.42),r*.2,'black',ex=.001); torus((0,-.075,0),r*.93,r*.075,'brass','y')
    group(f,p,rot)
def turbo(p,s,rot=(0,0,0),m='steel',cutaway=False):
    def f():
        n=80; pts=[];rr=[]
        for i in range(n+1):
            t=i/n; a=t*2*pi*1.0; pts.append((s*.62*math.cos(a),0,s*.62*math.sin(a))); rr.append(.35+.75*t)
        pts.append((s*.62,0,s*.9)); rr.append(1.1)
        tube(pts,s*.27,m,poly=True,radii=rr); ring((s*.62,0,s*.92),s*.38,s*.24,s*.09,'brass'); bolts((s*.62,0,s*.98),s*.33,8,r=s*.03,h=s*.04)
        ring((0,-s*.22,0),s*.47,s*.36,s*.42,m,'y'); torus((0,-s*.44,0),s*.42,s*.06,'chrome','y'); cyl((0,-s*.05,0),s*.4,s*.04,'dark','y')
        cyl((0,-s*.3,0),s*.09,s*.3,'brass','y'); ball((0,-s*.46,0),s*.09,'brass')
        for i in range(12):
            a=2*pi*i/12
            box((math.cos(a)*s*.21,-s*.26,math.sin(a)*s*.21),(s*.27,s*.2,s*.018),'chrome',.003,Euler((0,-a,0)).to_matrix().to_euler() if 0 else (.55*math.cos(0),-a,0))
        cyl((0,s*.45,0),s*.2,s*.5,'iron','y'); ring((0,s*.3,0),s*.3,s*.1,s*.08,'brass','y'); bolts((0,s*.25,0),s*.25,8,r=s*.025,h=s*.05,ax='y')
    group(f,p,rot)
def pcb(p,sx,sy,rot=(0,0,0),seed=1,leds=True):
    R=random.Random(seed)
    def f():
        box((0,0,0),(sx,sy,.03),'pcb',.004)
        for i in range(int(sx*sy*42)):
            x,y=R.uniform(-.46,.46)*sx,R.uniform(-.46,.46)*sy; L=R.uniform(.08,.3)*min(sx,sy); 
            x2=max(-.47*sx,min(.47*sx,x+L)); d=R.choice((-1,1))*L*.4; y2=max(-.47*sy,min(.47*sy,y+d))
            tube([(x,y,.0165),(x2,y,.0165),(min(.48*sx,x2+abs(y2-y)),y2,.0165)],.0045,'gold',poly=True)
        used=[]
        def free(w,h):
            for _ in range(60):
                x,y=R.uniform(-.5*sx+w/2+.02,.5*sx-w/2-.02),R.uniform(-.5*sy+h/2+.02,.5*sy-h/2-.02)
                if all(abs(x-a)>(w+c)/2+.015 or abs(y-b)>(h+d)/2+.015 for a,b,c,d in used): used.append((x,y,w,h)); return x,y
        for k in range(int(sx*sy*3)+2):
            w=R.choice((.18,.24,.34)); h=R.choice((.14,.2)); q=free(w,h+.06)
            if q:
                box((*q,.045),(w,h,.05),'black',.006); cyl((q[0]-w*.38,q[1]-h*.3,.071),.012,.003,'white',bev=0,n=16)
                for i in range(int(w/.03)): 
                    for s in (-1,1): box((q[0]-w/2+.02+i*.03,q[1]+s*(h/2+.012),.03),(.012,.03,.025),'steel',0)
        for k in range(int(sx*sy*7)+3):
            r=R.choice((.03,.045)); q=free(2*r,2*r)
            if q: h=R.uniform(.1,.2); cyl((*q,h/2+.015),r,h,R.choice(('blue','black','enam')),bev=.008,n=28); cyl((*q,h+.016),r*.85,.004,'steel',bev=0,n=28)
        for k in range(int(sx*sy*14)+4):
            q=free(.09,.035)
            if q:
                cyl((*q,.035),.014,.06,'ivory','x',.004,16); cyl((*q,.035),.0145,.01,R.choice(('red','black','brass')),'x',0,16); tube([(q[0]-.045,q[1],.02),(q[0]-.03,q[1],.035),(q[0]+.03,q[1],.035),(q[0]+.045,q[1],.02)],.003,'steel',poly=True)
        if leds:
            for k in range(int(sx*sy*3)+2):
                q=free(.04,.04)
                if q: cyl((*q,.035),.014,.03,'steel',n=16,bev=0); ball((*q,.055),.016,R.choice(('glow','green','hot')))
    group(f,p,rot)
def motor(p,r,h,ax='z'):
    def f():
        for i in range(12):
            a=i*pi/6; o=coil((math.cos(a)*r*.72,math.sin(a)*r*.72,0),r*.13,r*.022,h*.72,9,'copper'); box((math.cos(a)*r*.72,math.sin(a)*r*.72,0),(r*.16,r*.16,h*.8),'dark',.004,(0,0,a))
        cyl((0,0,0),r*.5,h*.8,'steel'); ring((0,0,h*.46),r*.95,r*.55,h*.05,'dark'); ring((0,0,-h*.46),r*.95,r*.55,h*.05,'dark')
        for i in range(8): cyl((0,0,h*(-.35+i*.1)),r*.51,h*.02,'dark',bev=0)
        cyl((0,0,0),r*.12,h*1.3,'chrome')
    group(f,p,rotof(ax))
def plinth(w,d,plate=True):
    box((0,0,-.14),(w,d,.28),'wood',.07); box((0,0,-.36),(w+.3,d+.3,.18),'wood',.05)
    if plate:
        box((0,-d/2-.012,-.14),(2.5,.03,.2),'brass',.012); text('POMBARDEUR TURBO AMBRÉ 3000',(0,-d/2-.03,-.143),.125,'black',ex=.002)
        for s in (-1,1): cyl((s*1.19,-d/2-.03,-.14),.022,.015,'steel','y',n=20)
def wedge(p,az,size=8,half=48,zlo=-10,zhi=10):
    """coin ouvert vers l'azimut az"""
    bm=bmesh.new(); a0,a1=math.radians(az-half),math.radians(az+half)
    pts=[(0,0),(size*math.cos(a0),size*math.sin(a0)),(size*1.5*math.cos(math.radians(az)),size*1.5*math.sin(math.radians(az))),(size*math.cos(a1),size*math.sin(a1))]
    lo=[bm.verts.new((x,y,zlo)) for x,y in pts]; hi=[bm.verts.new((x,y,zhi)) for x,y in pts]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(4): bm.faces.new((lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]))
    o=fin(bm,'wedge','cut',p,smooth=False); o.hide_render=True; return o
def slab(p,s,rot=(0,0,0)):
    o=box(p,s,'cut',0,rot); o.hide_render=True; return o
def hidden(f):
    a=set(bpy.data.objects); f(); HIDE.extend(set(bpy.data.objects)-a)
def apply_cut(cutter):
    for o in HIDE: o.hide_render=True
    for o in CUT:
        own=o in LIQ
        b=o.modifiers.new('cut','BOOLEAN'); b.operation='DIFFERENCE'; b.solver='EXACT'; b.object=cutter
        b.material_mode='INDEX' if own else 'TRANSFER'
        for md in [m for m in o.modifiers if m.type=='BEVEL']: o.modifiers.move(o.modifiers.find(md.name),0)
def liquid(o): CUT.append(o) if o not in CUT else None; LIQ.append(o); return o
def studio(target,dist,az,el,lens=60):
    S=bpy.context.scene
    bm=bmesh.new(); L=30; prof=[(-L,0)]+[(6+4*math.sin(a),4-4*math.cos(a)) for a in [i*pi/2/16 for i in range(17)]]+[(10,20)]
    d=Vector((math.cos(math.radians(az)),math.sin(math.radians(az)),0)); s=Vector((-d.y,d.x,0)); prev=None
    for q,z in prof:
        c=[bm.verts.new(-d*q+s*k*L+Vector((0,0,z+SOL[0]))) for k in (-1,1)]
        if prev: bm.faces.new((prev[0],prev[1],c[1],c[0]))
        prev=c
    M.get('floor') or mat('floor',(.20,.17,.15),0,.45); fin(bm,'floor','floor',ang=180)
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); S.collection.objects.link(cam); S.camera=cam; cd.lens=lens
    e=math.radians(el); T=Vector(target); cam.location=T+Vector((d.x*math.cos(e),d.y*math.cos(e),math.sin(e)))*dist
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    def area(ang,z,r,size,en,col,sy=None):
        l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size; l.energy=en; l.color=col; o=bpy.data.objects.new('a',l); S.collection.objects.link(o)
        a=math.radians(az+ang); o.location=(r*math.cos(a),r*math.sin(a),z); o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler()
    area(-48,6.5,7,3.5,900,(1,.95,.88)); area(62,4,7.5,2,420,(.8,.88,1),6); area(165,6,6,4,700,(1,.75,.5)); area(-110,3,7,1.2,350,(1,.9,.8),6); area(5,10,3,5,350,(1,1,1))
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.4,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
def render(path,w=1600,h=1200,spp=96):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03
    S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=10; S.cycles.transmission_bounces=10; S.cycles.transparent_max_bounces=48; S.cycles.caustics_refractive=False; S.cycles.caustics_reflective=False; S.cycles.sample_clamp_indirect=6
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.filepath=path; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
    S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
