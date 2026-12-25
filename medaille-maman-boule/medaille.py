"""La medaille « Rien du tout », niveau 12. Rayon 1, face vers -Y, centre a l'origine de l'empty 'M'."""
import cv2, sys
from lib import *
import ship, alphabet_3000 as AL
from shapely import affinity as AF
from shapely.geometry import MultiPolygon, Polygon
TAU=2*math.pi
def empty(n,parent=None):
    e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); e.parent=parent; return e
def textures():
    if os.path.exists(D+'guil.png'): return
    n=3072; y,x=np.mgrid[0:n,0:n].astype(np.float32); x=(x+.5)/n*2-1; y=1-(y+.5)/n*2; r=np.hypot(x,y); a=np.arctan2(x,y)
    h=.5+.5*np.sin(72*a+5.5*np.sin(r*46)); h=.62*h**.7+.38*(.5+.5*np.cos(r*300+2.2*np.sin(24*a)))
    cv2.imwrite(D+'guil.png',(np.clip(h,0,1)*65535).astype(np.uint16))
    g=np.random.default_rng(1).normal(0,1,(1,2048)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.0); g=g/abs(g).max()*.5+.5
    q=np.interp((r*1024).ravel(),np.arange(2048),g[0]).reshape(n,n); cv2.imwrite(D+'brosse.png',(q*65535).astype(np.uint16))
    # ruban : gros-grain
    w,hh=1024,1024; yy,xx=np.mgrid[0:hh,0:w].astype(np.float32); c=.5+.5*np.sin(yy*TAU/8); c=c*(.75+.25*np.sin(xx*TAU/4)); cv2.imwrite(D+'grain.png',(c*255).astype(np.uint8))
def mats():
    M={}
    def gold(n,ro,var=.10,bump=0,base=(1.0,.62,.21)):
        m=N(n); co=m.n('ShaderNodeTexCoord').outputs['Object']; z=m.n('ShaderNodeTexNoise',{'Scale':9.0,'Detail':8.0,'Roughness':.7,'Vector':co}); s=m.n('ShaderNodeTexNoise',{'Scale':140.0,'Detail':2.0,'Vector':co})
        k=dict(base=base,metal=1.0,rough=m.math('MULTIPLY_ADD',z.outputs[0],var,ro))
        if bump: k['normal']=m.n('ShaderNodeBump',{'Height':s.outputs[0],'Distance':bump,'Strength':.5}).outputs[0]
        m.bsdf(**k); return m.m
    M['or']=gold('poli',.05,.12); M['satin']=gold('satin',.26,.14,.003); M['rose']=gold('orrose',.10,.1,0,(1.0,.50,.30))
    def plan(m,sc=.5):
        c=m.n('ShaderNodeTexCoord').outputs['Object']; p=m.n('ShaderNodeSeparateXYZ',{0:c}); u=m.math('MULTIPLY_ADD',p.outputs[0],sc,.5); v=m.math('MULTIPLY_ADD',p.outputs[1],sc,.5); return m.n('ShaderNodeCombineXYZ',{0:u,1:v}).outputs[0]
    # email translucide sur guilloche : metal teinte grave, vernis par-dessus
    m=N('bordeaux'); h=m.img('guil.png',plan(m)).outputs[0]; b=m.n('ShaderNodeBump',{'Height':h,'Distance':.007,'Strength':.8}); m.bsdf(base=m.mix(h,(.045,.001,.006),(.30,.006,.022)),metal=.85,rough=.22,normal=b.outputs[0],coat=1.0,coatr=.03); M['email']=m.m
    m=N('laque'); h=m.img('guil.png',plan(m)).outputs[0]; b=m.n('ShaderNodeBump',{'Height':h,'Distance':.0025,'Strength':.5}); m.bsdf(base=(.050,.0015,.007),metal=.6,rough=.20,normal=b.outputs[0],coat=1.0,coatr=.03); M['laque']=m.m
    M['aucun']=simple('oraucun',base=(1.0,.66,.26),metal=1.0,rough=.16,emi=(1,.55,.18),emis=.28)
    m=N('ivoire'); z=m.n('ShaderNodeTexNoise',{'Scale':5.0,'Detail':5.0}); m.bsdf(base=m.mix(z.outputs[0],(.56,.50,.41),(.72,.66,.57)),rough=.22,coat=1.0,coatr=.03,sss=.0); M['ivoire']=m.m
    m=N('brosse'); h=m.img('brosse.png',plan(m)).outputs[0]; b=m.n('ShaderNodeBump',{'Height':h,'Distance':.004,'Strength':.5}); m.bsdf(base=(1.0,.62,.22),metal=1.0,rough=.24,normal=b.outputs[0]); M['brosse']=m.m
    M['rubis']=simple('rubisf',base=(.80,.010,.035),rough=.0,trans=1.0,ior=1.77,emi=(1,.01,.03),emis=.05,coat=1.0,coatr=0.)
    M['perle']=simple('perlef',base=(.62,.55,.49),rough=.16,coat=1.0,coatr=.04,film=420.0)
    M['neon']=emit('neonm',(1,.40,.28),9)
    m=N('ruban'); uv=m.n('ShaderNodeUVMap').outputs[0]; s=m.n('ShaderNodeSeparateXYZ',{0:uv}); u=m.math('ABSOLUTE',m.math('SUBTRACT',s.outputs[0],.5)); d=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',u,.30)),.055)
    mp=m.n('ShaderNodeMapping',{'Vector':uv,'Scale':(1.6,3.2,1)}); h=m.img('grain.png',mp.outputs[0]).outputs[0]; b=m.n('ShaderNodeBump',{'Height':h,'Distance':.004,'Strength':.7})
    m.bsdf(base=m.mix(d,(.16,.006,.022),(.78,.44,.10)),rough=m.math('MULTIPLY_ADD',d,-.22,.58),metal=m.math('MULTIPLY',d,.7),sheen=.5,normal=b.outputs[0]); M['ruban']=m.m
    return M
def star(name,n,R,r,h,y0,mat,par,rot=0,inset=0,thick=.03):
    """etoile a facettes : arete sur chaque branche, vallee entre deux. h = hauteur de l'arete (vers -Y)"""
    v=[(0,y0-h,0)]; f=[]
    for i in range(2*n):
        a=rot+i*TAU/(2*n); q=R if i%2==0 else r; v.append((q*math.sin(a),y0-(h*.10 if i%2==0 else 0),q*math.cos(a)))
    m=2*n
    for i in range(m): v.append((v[1+i][0],y0+thick,v[1+i][2]))
    for i in range(m): j=(i+1)%m; f+=[(0,1+j,1+i),(0,1+j,1+i)][:1]; 
    o=meshvf(name,v,np.array(f),mat,smooth=False); o.parent=par
    s=[(1+i,1+(i+1)%m,1+m+(i+1)%m,1+m+i) for i in range(m)]; q=meshvf(name+'t',v,np.array(s),mat,smooth=False); q.parent=par
    return o
def branche(name,R,r,w,h,y0,mat,par,a,edge=.0):
    """une branche en losange facettee, du rayon r au rayon R, demi-largeur w au rayon rm"""
    rm=r+(R-r)*.36; P=[(0,r),(w,rm),(0,R),(-w,rm)]; c=(0,rm)
    v=[]; 
    for x,z in P: v.append((x,y0,z))
    for x,z in P: v.append((x,y0+.05,z))
    v.append((c[0],y0-h,c[1])); f=[(8,(i+1)%4,i) for i in range(4)]
    ca,sa=math.cos(a),math.sin(a); v=[(x*ca+z*sa,y,-x*sa+z*ca) for x,y,z in v]
    o=meshvf(name,v,np.array(f),mat,smooth=False); o.parent=par; q=meshvf(name+'c',v,np.array([(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]),mat,smooth=False); q.parent=par
def rlathe(name,prof,mat,par,n=256):
    """profil (r, y)"""
    o=lathe(name,[(r,-y) for r,y in prof],mat,n,(0,0,0),(math.pi/2,0,0)); o.parent=par; return o
def brillant(name,mat,rad,par,loc):
    n=12; v=[];f=[]
    for R,y,o in ((.55,-.42,0),(.80,-.30,.5),(1,-.05,0),(1,.02,0),(.0,.75,0)):
        for i in range(n): a=(i+o)*TAU/n; v.append((R*math.sin(a),y,R*math.cos(a)))
    for i in range(n):
        j=(i+1)%n; f+=[(i,j,n+i),(n+i,j,n+j),(n+i,n+j,2*n+j),(n+i,2*n+j,2*n+i),(2*n+i,2*n+j,3*n+j),(2*n+i,3*n+j,3*n+i),(3*n+i,3*n+j,4*n+i)]
    for i in range(1,n-1): f.append((0,i+1,i))
    o=meshvf(name,v,np.array(f),mat,smooth=False); o.scale=(rad,)*3; o.location=loc; o.parent=par; return o
def polys(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
def contours(g):
    out=[]
    for p in polys(g):
        if p.is_empty: continue
        out.append(np.array(p.exterior.coords)[:-1]); out+=[np.array(i.coords)[:-1] for i in p.interiors]
    return out
def texte(txt,inter=.17,esp=.55):
    x=0; o=[]
    for c in AL.polis(txt):
        if c==' ': x+=esp; continue
        g,w=AL.glyphe(c); o.append(AF.translate(g,x,0)); x+=w+inter
    return o,x-inter
def mot_courbe(name,txt,R,h,y,mat,par,bas=False,depth=.010,centre=0.0,inter=.36,esp=.70):
    G,W=texte(txt,inter,esp); P=[]
    for g in G:
        g=g.segmentize(.06)
        for p in contours(g):
            u=(p[:,0]-W/2)*h; v=(p[:,1]-.5)*h
            if bas: rr=R-v; a=math.pi-u/R
            else: rr=R+v; a=u/R
            a=a+centre; P.append(np.stack([rr*np.sin(a),rr*np.cos(a)],1))
    o=curve(name,P,mat,.0022,True,depth,2,'2D'); o.rotation_euler=(math.pi/2,0,0); o.location=(0,y,0); o.parent=par; return o
def mot_droit(name,txt,h,z,y,mat,par,depth=.012,dos=False,maxw=None,bev=.003):
    G,W=texte(txt); h=min(h,maxw/W) if maxw else h; P=[(p-[W/2,.5])*h for g in G for p in contours(g)]
    o=curve(name,P,mat,bev,True,depth,3,'2D'); o.rotation_euler=(math.pi/2,0,math.pi if dos else 0); o.location=(0,y,z); o.parent=par; return o
def tete(par):
    """le cochon 3000 de l'intro, en ronde-bosse"""
    sc=bpy.context.scene; av=set(sc.objects); ob=ship.build(); new=[o for o in sc.objects if o not in av]
    jeter=[]
    for e,*r in ob['L']: jeter+=[e]+list(e.children)
    for e,*_ in ob['fl']: jeter+=[e]+list(e.children)
    for o in jeter: bpy.data.objects.remove(o,do_unlink=True)
    r=empty('tete3000',par)
    for o in sc.objects:
        if o in av or o is r or o.parent: continue
        o.parent=r
    for nm,xx in (('c3',-1.5),('c0',1.5)): ob[nm].location=(xx,-2.62,-.1)
    ob['ant']=bpy.data.objects.get('antennes'); 
    for n in ('antennes','feux'): bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
    for n in ('tete','groin'): ob[n]['win']=.0; ob[n].update_tag()
    r.scale=(.150,.082,.150); r.location=(0,-.175,-.055); ob['r']=r; return ob
def neon(ob,k):
    """k : 0 eteint, 1 allume"""
    for n,v in (('tube',14),('tubeb',3.0)):
        m=bpy.data.materials[n]; e=[x for x in m.node_tree.nodes if x.type=='EMISSION'][0]; e.inputs[1].default_value=v*k*1.05+.02; m.cycles.emission_sampling='NONE'
    for s in (-1,1): ob['iris%d'%s].scale=(.150,.035,.235*max(k,.02)); 
    e=[x for x in bpy.data.materials['iris'].node_tree.nodes if x.type=='EMISSION'][0]; e.inputs[1].default_value=2.6*k
def build():
    textures(); M=mats(); O={'M':empty('M')}; m=O['M']
    g={k:empty('g_'+k,m) for k in ('rayons','etoile','gemmes','dos','anneau','coeur','tete','attache')}; O['g']=g
    # 1. gloire : 72 rayons fins
    r=np.random.default_rng(3)
    for i in range(72):
        a=i*TAU/72; k=i%6; L=(.80,.86,.915,.93,.915,.86)[k]
        if k==0: continue
        branche('ray%d'%i,L,.40,.030,.030,.035,M['satin'] if i%2 else M['or'],g['rayons'],a)
    # 2. douze branches : or, puis lames d'email ivoire posees dessus
    for i in range(12):
        a=i*TAU/12; branche('br%d'%i,1.06,.30,.128,.060,.0,M['or'],g['etoile'],a)
        # deux lames d'ivoire, une par facette
        rm=.30+(1.06-.30)*.36; ca,sa=math.cos(a),math.sin(a)
        for s in (-1,1):
            A=np.array([0,-.060,rm]); B=np.array([s*.128,0,rm]); C=np.array([0,0,1.06]); c=(A+B+C)/3; q=[c+(p-c)*.80+[0,-.004,0] for p in (A,B,C)]; e=[p+[0,.012,0] for p in q]; v=[(x*ca+z*sa,y,-x*sa+z*ca) for x,y,z in q+e]
            f=[(0,2,1),(3,4,5)] if s>0 else [(0,1,2),(3,5,4)]; o=meshvf('iv%d%d'%(i,s),v,np.array(f),M['ivoire'],smooth=False); o.parent=g['etoile']; o=meshvf('ivc%d%d'%(i,s),v,np.array([(0,1,4,3),(1,2,5,4),(2,0,3,5)]),M['or'],smooth=False); o.parent=g['etoile']
        p=ball('bout%d'%i,M['perle'],32,18); p.scale=(.030,)*3; p.location=(1.075*sa,.012,1.075*ca); p.parent=g['etoile']
    # 3. gemmes dans les vallees
    for i in range(12):
        a=(i+.5)*TAU/12; x,z=.835*math.sin(a),.835*math.cos(a)
        t=rlathe('chaton%d'%i,[(.0,.05),(.040,.05),(.046,-.010),(.043,-.022),(.037,-.020),(.034,.005),(0,.012)],M['or'],g['gemmes'],48); t.location=(x,0,z)
        brillant('rub%d'%i,M['rubis'],.037,g['gemmes'],(x,-.014,z))
        for s in (-1,1): p=ball('grain%d%d'%(i,s),M['or'],20,12); p.scale=(.013,)*3; q=a+s*.075; p.location=(.80*math.sin(q),-.004,.80*math.cos(q)); p.parent=g['gemmes']
    # 4. anneau du nom
    Y=-.075
    rlathe('jante',[(.70,.05),(.715,.0),(.715,Y-.01),(.700,Y-.028),(.682,Y-.028),(.674,Y-.012),(.672,Y+.004)],M['or'],g['anneau'],360)
    rlathe('piste',[(.676,Y),(.60,Y-.004),(.524,Y)],M['laque'],g['anneau'],360)
    rlathe('jante2',[(.528,Y+.004),(.524,Y-.014),(.514,Y-.030),(.498,Y-.030),(.486,Y-.012),(.480,Y+.05)],M['or'],g['anneau'],360)
    vs=[]
    for R,n,rad in ((.7115,150,.0095),):
        for i in range(n): p=ball('perl%d'%i,M['or'],14,8) if i==0 else bpy.data.objects.new('perl%d'%i,bpy.data.objects['perl0'].data); 
    base=bpy.data.objects['perl0']; k=0
    for i in range(150):
        o=bpy.data.objects['perl%d'%i]; 
        if i: bpy.context.scene.collection.objects.link(o)
        a=i*TAU/150; o.scale=(.0095,)*3; o.location=(.7225*math.sin(a),Y+.004,.7225*math.cos(a)); o.parent=g['anneau']
    mot_courbe('nom','MAMAN BOULE',.600,.098,Y-.012,M['ivoire'],g['anneau']); mot_courbe('niv','NIVEAU 12 SUR 12',.600,.066,Y-.012,M['ivoire'],g['anneau'],True)
    for s in (-1,1): brillant('sep%d'%s,M['rubis'],.030,g['anneau'],(s*.600,Y-.012,-.015))
    # 5. coeur : email bordeaux guilloche
    rlathe('fond',[(.50,-.03),(.30,-.045),(0,-.05)],M['email'],g['coeur'],256)
    O['tete']=tete(g['tete'])
    # 6. revers
    rlathe('dosj',[(.74,.045),(.745,.085),(.725,.108),(.700,.108),(.690,.092),(.686,.080)],M['or'],g['dos'],360); rlathe('dosp',[(.69,.082),(0,.082)],M['brosse'],g['dos'],256)
    rlathe('dosc',[(.545,.080),(.545,.094),(.535,.099),(.525,.099),(.515,.092),(.515,.088)],M['or'],g['dos'],256); rlathe('dose',[(.518,.090),(0,.090)],M['laque'],g['dos'],256)
    mot_droit('motif','MOTIF',.075,.185,.098,M['ivoire'],g['dos'],.006,True,bev=.002); O['aucun']=mot_droit('aucun','AUCUN',.23,-.045,.102,M['aucun'],g['dos'],.012,True,maxw=.80,bev=.004)
    P=[]; 
    for s,h_ in (('MINISTÈRE DU PORC',False),('PORKONIA 3000',True)):
        o=mot_courbe('t'+s,s,.615,.056,.088,M['or'],g['dos'],h_,.005); o.rotation_euler=(math.pi/2,0,math.pi)
    # 7. attache et ruban
    t=rlathe('bel',[(.075,.0),(.082,-.014),(.096,-.018),(.108,-.010),(.110,.0),(.108,.010),(.096,.018),(.082,.014),(.075,0)],M['or'],g['attache'],96); t.location=(0,.02,1.185)
    t=curve('anse',[np.stack([.30*np.sin(np.linspace(-1.57,1.57,60)),np.full(60,.02),1.34+.0*np.linspace(0,1,60)],1)],M['or'],.028,False); t.parent=g['attache']
    for s in (-1,1): p=ball('fin%d'%s,M['perle'],32,18); p.scale=(.045,)*3; p.location=(s*.33,.02,1.34); p.parent=g['attache']
    c=cube('clip',(0,.02,1.300),(.20,.075,.07),M['or'],.012); c.parent=g['attache']
    nu,nv=48,240; u=np.linspace(0,1,nu); w=np.linspace(0,1,nv); U_,V_=np.meshgrid(u,w); L=6.0; hw=.27+.03*np.exp(-V_*20)*0
    x=(U_-.5)*2*hw; z=1.34+V_*L; y=.02+.028*np.sin(U_*5+V_*17)*np.minimum(V_*14,1)+.02*np.sin(V_*31+1)*np.minimum(V_*14,1)
    f=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    o=meshvf('ruban',np.stack([x,y,z],-1).reshape(-1,3),f,M['ruban'],uv=np.stack([U_,V_*L/.54],-1).reshape(-1,2)); o.parent=g['attache']; so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.008
    return O,M
