"""python3 decors.py plan W H spp sortie.exr : une image par plan de la pub du Pombardeur"""
from base import *
OR=(1.0,.62,.21); CORAIL=(1,.34,.22)
def matieres():
    M={}
    def gold(n,ro,base=OR):
        m=N(n); co=m.n('ShaderNodeTexCoord').outputs['Object']; z=m.n('ShaderNodeTexNoise',{'Scale':7.0,'Detail':8.0,'Vector':co}); m.bsdf(base=base,metal=1.0,rough=m.math('MULTIPLY_ADD',z.outputs[0],.12,ro)); return m.m
    M['or']=gold('orpoli',.06); M['satin']=gold('orsatin',.24)
    m=N('pierreiv'); co=m.n('ShaderNodeTexCoord').outputs['Object']; a=m.n('ShaderNodeTexNoise',{'Scale':1.6,'Detail':8.0,'Vector':co}); m.bsdf(base=m.mix(a.outputs[0],(.42,.36,.29),(.72,.65,.54)),rough=.42); M['pierre']=m.m
    m=N('ivoirem'); z=m.n('ShaderNodeTexNoise',{'Scale':3.0,'Detail':5.0}); m.bsdf(base=m.mix(z.outputs[0],(.60,.54,.45),(.76,.70,.60)),rough=.22,coat=1.0,coatr=.03); M['ivoire']=m.m
    M['laque']=simple('laqueb',base=(.075,.003,.010),metal=.3,rough=.22,coat=1.0,coatr=.03)
    M['neon']=emit('neond',CORAIL,8)
    m=N('marbren'); co=m.n('ShaderNodeTexCoord').outputs['Object']; a=m.n('ShaderNodeTexNoise',{'Scale':.55,'Detail':10.0,'Roughness':.62,'Distortion':1.6,'Vector':co}); v=m.math('ABSOLUTE',m.math('SUBTRACT',a.outputs[0],.5)); ve=m.math('SUBTRACT',1.0,m.math('MULTIPLY',v,38.0),clamp=True); m.bsdf(base=m.mix(ve,(.010,.007,.008),(.42,.25,.12)),rough=m.math('MULTIPLY_ADD',a.outputs[0],.07,.03),coat=.6,coatr=.02); M['marbre']=m.m
    m=N('damier'); co=m.n('ShaderNodeTexCoord').outputs['Object']; k=m.n('ShaderNodeTexChecker',{'Scale':1.0,'Vector':co,'Color1':(.72,.66,.56),'Color2':(.11,.004,.014)}); m.bsdf(base=k.outputs[0],rough=.10,coat=1.0,coatr=.02); M['damier']=m.m
    return M
def estrade(M,rx=3.4,ry=2.0,h=.5,z=G):
    """podium ovale laque bordeaux, filet or, neon au pied"""
    for i,(k,hh,mm) in enumerate(((1.0,h,'laque'),(1.12,h*.5,'laque'))):
        o=lathe('est%d'%i,[(0,0),(.985,0),(1,-.02),(1,-hh),(0,-hh)],M[mm],160); o.scale=(rx*k,ry*k,1); o.location=(0,0,z-(0 if i==0 else h*.5)) if 0 else (0,0,z-(h*.5 if i else 0))
        a=np.linspace(0,TAU,160,endpoint=False); curve('estor%d'%i,[np.stack([rx*k*1.004*np.cos(a),ry*k*1.004*np.sin(a),0*a+z-(h*.5 if i else 0)-.03],-1)],M['or'],.028,True)
    a=np.linspace(0,TAU,160,endpoint=False); curve('estn',[np.stack([rx*1.15*np.cos(a),ry*1.15*np.sin(a),0*a+z-h+.05],-1)],M['neon'],.022,True)
def colonnade(M,z,long=9,ecart=5.6):
    mu=N('murb'); co=mu.n('ShaderNodeTexCoord').outputs['Object']; a=mu.n('ShaderNodeTexNoise',{'Scale':1.2,'Detail':7.0,'Vector':co}); mu.bsdf(base=mu.mix(a.outputs[0],(.030,.004,.008),(.10,.012,.022)),rough=.30,coat=.3)
    neo=emit('neonsalle',CORAIL,6); neo.cycles.emission_sampling='NONE'; bl=emit('verriere',(1.0,.74,.50),2.6); P=[]
    def c(*a,**k): o=cube(*a,**k); o.location.z+=z; return o
    c('sol',(0,0,-.5),(60,140,1),M['marbre'])
    for i in range(-1,long): c('filet%d'%i,(0,i*7-1,.003),(ecart*1.36,.05,.01),M['or'])
    n=24; aa=np.linspace(0,TAU,n*8,endpoint=False); rr=.62-.035*np.abs(np.sin(aa*n/2))**.6; V=[]
    for zz in (0.9,10.5): V+=[(q*math.cos(t),q*math.sin(t),zz) for q,t in zip(rr*(1 if zz<5 else .9),aa)]
    k=len(aa); fut=meshvf('fut',V,[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)],M['pierre']); fut.data.set_sharp_from_angle(angle=.5)
    p=[(0,0),(.95,0),(.95,.35),(.84,.42),(.86,.55),(.80,.66),(.70,.72),(.70,.92),(0,.92)]; b0=lathe('bas',p,M['satin'],64); b1=lathe('hau',[(r_,.92-z_) for r_,z_ in p][::-1],M['satin'],64); nn=curve('ann',[np.array([(.70*math.cos(t),.70*math.sin(t),0) for t in np.linspace(0,TAU,64,endpoint=False)])],neo,.022,True)
    def inst(src,l):
        o=bpy.data.objects.new(src.name,src.data); bpy.context.scene.collection.objects.link(o); o.location=l
    for s in (-1,1):
        c('fl%d'%s,(s*ecart*.68,20,.003),(.05,110,.012),M['or']); c('mur%d'%s,(s*(ecart+5.4),18,7),(.6,120,16),mu.m); c('nb%d'%s,(s*(ecart+5),18,.35),(.05,110,.06),neo)
        for i in range(-4,long):
            y=i*7+2.5; inst(fut,(s*ecart,y,z)); inst(b0,(s*ecart,y,z)); inst(b1,(s*ecart,y,z+10.4)); inst(nn,(s*ecart,y,z+1.06))
        c('arch%d'%s,(s*ecart,18,11.7),(1.9,120,1.0),M['pierre']); c('archo%d'%s,(s*(ecart-.98),18,11.35),(.06,120,.12),M['or'])
    for o in (fut,b0,b1,nn): o.hide_render=True
    for i in range(-3,long): c('ver%d'%i,(0,i*7-1,13.6),(ecart*.93,4.6,.05),emit('ver%d'%i,(1.0,.74,.50),2.6))
    c('plaf',(0,18,14),(ecart*2+13,120,.3),mu.m); L=long*7+3
    cyl('disque',(0,L,5.4+z),4.3,.1,emit('soleilfin',(1,.50,.26),2.6),(math.pi/2,0,0),96); cyl('disqueb',(0,L+.2,5.4+z),4.7,.1,M['or'],(math.pi/2,0,0),96); c('fondm',(0,L+1,7),(ecart*2+13,.5,16),mu.m); c('fondd',(0,-38,7),(ecart*2+13,.5,16),mu.m)
def eau(nom,base,ro,bump,ech,z,R=900,etir=1):
    m=N(nom); co=m.n('ShaderNodeNewGeometry').outputs['Position']; p=vm(m,'MULTIPLY',co,(1,etir,1)); a=m.n('ShaderNodeTexNoise',{'Scale':ech,'Detail':4.0,'Vector':p}).outputs[0]
    b=m.n('ShaderNodeBump',{'Height':a,'Distance':bump,'Strength':1.0}); m.bsdf(base=base,rough=ro,normal=b.outputs[0],ior=1.6,spec=.9); o=meshvf(nom,[(-R,-R,z),(R,-R,z),(R,R,z),(-R,R,z)],[(0,1,2,3)],m.m); return o,m
def lettres(txt,h,mat,ep,nom='let'):
    import alphabet_3000 as AL; x=0; P=[]
    for q in txt:
        if q==' ': x+=.5; continue
        g,l=AL.glyphe(q)
        for p in getattr(g,'geoms',[g]):
            for r_ in [p.exterior,*p.interiors]: P.append(np.array(r_.coords)[:-1]*h+[x*h,0])
        x+=l+.17
    w=(x-.17)*h; return curve(nom,[p-[w/2,h/2] for p in P],mat,ep*.12,True,ep/2,2,'2D')
def bouts(P,M):
    """habille les deux petits cotes du meuble : cadre de laiton, cuir, ouies, plaque PK 3000, lanternes"""
    la=bpy.data.materials['brass']; cu=N('cuirb'); co=cu.n('ShaderNodeTexCoord').outputs['Object']; v=cu.n('ShaderNodeTexVoronoi',{'Scale':46.0,'Vector':co}); cu.bsdf(base=(.13,.008,.018),rough=.42,normal=cu.n('ShaderNodeBump',{'Height':v.outputs[0],'Distance':.006,'Strength':.6}).outputs[0]); iv=M['ivoire']; no=simple('noirp',base=(.02,.012,.012),rough=.4); avn=set(bpy.data.objects)
    for s_ in (-1,1):
        pc=cube('parechoc',(s_*2.435,0,-1.02),(.05,2.10,.20),la,.018); [setattr(cube('pcv',(s_*2.465,y,-1.02),(.02,.05,.05),la,.012),'rotation_euler',(0,0,0)) for y in (-.95,-.5,0,.5,.95)]
        X=s_*2.305; R_=(math.pi/2,0,s_*math.pi/2)
        cube('bcu',(X,0,-.46),(.03,1.74,.78),cu.m,.008)
        for y in (-.90,.90): cube('bca',(X+s_*.012,y,-.46),(.055,.07,.86),la,.012)
        for z in (-.86,-.065): cube('bcb',(X+s_*.012,0,z),(.055,1.86,.06),la,.012)
        for y in np.linspace(-.80,.80,15):
            for z in (-.80,-.125): b=ball('bcl',la,14,9); b.scale=(.012,.016,.016); b.location=(X+s_*.018,y,z)
        cube('bpc',(X+s_*.026,0,-.46),(.03,.80,.25),la,.012); cube('bpi',(X+s_*.036,0,-.46),(.03,.75,.205),iv,.008); l=lettres('PK 3000',.098,no,.012); l.location=(X+s_*.056,0,-.46); l.rotation_euler=R_
        for k in range(6): cube('ouie',(X+s_*.022,0,-.70+k*.0-.0+(-.012*0)),(.02,.80,.012),la) if k==0 else cube('ouie',(X+s_*.022,0,-.70-.022*k if k<4 else -.21-.03*(k-4)),(.02,.80,.010),la)
        for y in (-.62,.62):
            c=lathe('lan',[(.0,.0),(.155,.0),(.165,.02),(.150,.06),(.135,.10),(.120,.10),(.120,.05),(0,.03)],la,64); c.rotation_euler=(0,s_*math.pi/2,0); c.location=(X+s_*.012,y,-.46)
            g=ball('lang',bpy.data.materials['glass'] if s_<0 else simple('feur',base=(.7,.01,.01),rough=.05,trans=.6,emi=(1,.03,.02),emis=1.2),40,24); g.scale=(.05,.118,.118); g.location=(X+s_*.105,y,-.46)
            if s_<0: a_=ball('lana',emit('phare',(1,.72,.42),22),20,14); a_.scale=(.03,.055,.055); a_.location=(X+s_*.075,y,-.46)
    for o in set(bpy.data.objects)-avn: o.parent=P
# ------------------------------------------------------------------ les plans
def p_boule(s,P,M):
    monde((.004,.003,.004)); cube('sol',(0,0,G-.5),(60,60,1),M['marbre']); B=(-1.86,0,1.32)
    area('raie',(-4.2,1.6,3.4),B,.10,330,(1,.93,.84),sizey=4.5); area('raie2',(-3.4,-3.6,1.0),B,.22,60,(1,.52,.40),sizey=3); area('dos',(1.5,3.6,3.6),(-1.2,0,1.3),1.2,520,(1,.76,.52)); area('fil',(-1.6,-1.2,4.6),(-1.4,0,1.3),.5,70,(1,.9,.8),sizey=2)
    b=emit('bok',(1,.40,.20),5); b.cycles.emission_sampling='NONE'; r=np.random.default_rng(2)
    for i in range(46): o=ball('bk%d'%i,b,10,8); q=r.uniform(.015,.05); o.scale=(q,)*3; o.location=(r.uniform(2,16),r.uniform(5,16),r.uniform(-1,7))
    poudre(500,((-4.2,-2.2,0),(-.6,2,2.8)),.0045,(1,.72,.42),7,evite=(B,.6)); cam((-3.35,-1.22,1.02),(-1.78,-.05,1.40),2.55,(-2.12,-.32,1.36),.5,-.10)
def p_salle(s,P,M):
    monde((.05,.035,.05),1); colonnade(M,G-.5,9,6.6); estrade(M); C=(0,0,.6)
    area('cle',(-5,-6.5,6),C,2,1000,(1,.93,.84)); area('deb',(5.6,-4.5,1),C,.7,300,(1,.55,.42),sizey=5); area('con',(2.6,6,6),C,2,900,(1,.78,.55)); poudre(500,((-6,-8,-1),(6,12,8)),.011,(1,.70,.36),8)
    cam((-3.5,-9.0,-1.25),(.55,0,1.45),1.95,(0,-.8,.5),.9)
def p_sel(s,P,M):
    su=(-.55,1,.115); ciel(su,[(0,(1.15,.50,.27)),(.22,(.86,.40,.34)),(.45,(.36,.26,.40)),(.75,(.10,.12,.28)),(1,(.035,.05,.16))],(1.0,.50,.22),(.9,5,1.2,70),dict(ech=.85,seuil=.50,doux=.17,clair=(1.55,.72,.42),ombre=(.26,.15,.23),graine=3.2,etir=1.5,bas=.09,hz=.6),1.0)
    soleil(su,5.0,(1,.60,.34),1.0); o,m=eau('sel',(.55,.40,.36),.035,.0035,1.3,G); 
    # cretes de sel hexagonales qui affleurent
    r=np.random.default_rng(4); from scipy.spatial import Voronoi
    pt=np.stack(np.meshgrid(np.arange(-26,26,1.5),np.arange(-13,60,1.3)),-1).reshape(-1,2); pt[:,0]+=(np.round(pt[:,1]/1.3).astype(int)%2)*.75; pt+=r.normal(0,.17,pt.shape); vo=Voronoi(pt); L=[]
    for a,b in vo.ridge_vertices:
        if a<0 or b<0: continue
        p,q=vo.vertices[a],vo.vertices[b]
        if np.abs(p).max()>70 or np.linalg.norm(p-q)>4: continue
        t=np.linspace(0,1,7)[:,None]; w=p+(q-p)*t; w[1:-1]+=r.normal(0,.025,(5,2)); L.append(np.c_[w,np.full(7,G-.003)])
    se=simple('cristal',base=(.80,.70,.66),rough=.7); c=curve('cretes',L,se,.021,res=1); c.scale=(1,1,1)
    x=np.linspace(-700,700,900); X,Y=np.meshgrid(x,np.linspace(420,640,60)); H=np.maximum(relief(X/170,Y/170,8,.7,.6,5)*46+14,0)*np.sin(np.clip((Y-420)/220,0,1)*math.pi)**.7; mo=simple('monts',base=(.10,.07,.09),rough=.9); nappe('monts',X,Y,H+G-1,mo); brume([mo],su,(.42,.24,.27),(1.2,.55,.28),.0028)
    area('fill',(-3,-7,3),(0,0,.5),4,300,(.8,.72,1.0)); area('fil',(-6,-3,2.2),(0,0,.6),1.2,240,(1,.80,.62)); poudre(200,((-9,-6,-1),(9,14,5)),.010,(1,.66,.34),7,2)
    cam((2.3,-9.4,-.92),(-.62,0,1.20),1.95,(0,-.8,.4),2.0)
def p_oeil(s,P,M):
    p_sel(s,P,M); bpy.data.objects.remove(s.camera); E=OEIL
    for o in P.children:
        if o.name in FICELLES: print('cache',o.name,tuple(o.dimensions)); o.hide_render=True
    area('ring',(E[0]-.6,-2.3,E[2]+.9),E,.35,26,(1,.9,.8)); cam((E[0]-.62,E[1]-1.15,E[2]+.10),(E[0]+.06,E[1],E[2]-.02),2.9,(E[0],E[1]-.08,E[2]),.45,-.06)
FICELLES=('t_1447',)
OEIL=(-1.17,-.50,1.45)
def p_route(s,P,M):
    su=(-.10,1,.15); ciel(su,[(0,(1.25,.66,.36)),(.25,(.80,.50,.42)),(.5,(.34,.36,.52)),(1,(.06,.12,.30))],(1,.60,.30),(.9,5,1.2,70),dict(ech=.9,seuil=.53,doux=.16,clair=(1.5,.85,.55),ombre=(.34,.24,.32),graine=11,etir=1.3),1.0); soleil(su,6.5,(1,.70,.44),.8)
    R=lambda x:30*(1-np.cos(np.clip(x-4,-190,190)/60.))  # axe de la route, droite autour de l'appareil
    x=np.r_[np.arange(-420,-84,1.3),np.arange(-84,30,.16),np.arange(30,120,1.)]; y=np.r_[np.arange(-60,-14,.8),np.arange(-14,14,.14),np.arange(14,150,.8),np.arange(150,420,3)]; X,Y=np.meshgrid(x,y); D=Y-R(X); lar=3.9
    mont=np.maximum(D-lar,0); bas=np.maximum(-D-lar,0); D=-D; mont=np.maximum(D-lar,0); bas=np.maximum(-D-lar,0); n=relief(X/38,Y/38,10,.55,.8,2); n2=relief(X/6,Y/6,7,.6,.7,9)
    Z=np.where(D>0,np.minimum(mont*1.25,9+mont*.42)*(1+.38*n)+n2*np.clip(mont/3,0,1)*1.0+n*np.clip(mont/20,0,1)*14,-bas*1.35*(1+.35*n)+n2*np.clip(bas/3,0,1)*.9); Z=np.maximum(Z,-40)+G-np.where((mont==0)&(bas==0),.05,0)
    m=N('falaise'); ge=m.n('ShaderNodeNewGeometry'); po=ge.outputs['Position']; no=m.n('ShaderNodeSeparateXYZ',{0:ge.outputs['Normal']}).outputs[2]; a=m.n('ShaderNodeTexNoise',{'Scale':1.6,'Detail':10.0,'Vector':po}).outputs[0]; c=m.n('ShaderNodeTexNoise',{'Scale':9.0,'Detail':8.0,'Vector':po}).outputs[0]
    ro=m.mix(a,(.16,.085,.055),(.44,.27,.18)); he=m.mix(c,(.070,.075,.018),(.27,.20,.055)); f=m.n('ShaderNodeMapRange',{0:m.math('ADD',no,m.math('MULTIPLY',a,.35)),1:.86,2:1.02,3:0.0,4:1.0}).outputs[0]; b=m.n('ShaderNodeBump',{'Height':m.math('ADD',a,m.math('MULTIPLY',c,.35)),'Distance':.30,'Strength':.8}); m.bsdf(base=m.mix(f,ro,he),rough=.92,normal=b.outputs[0]); nappe('falaise',X,Y,Z,m.m)
    r=np.random.default_rng(8)
    # bitume, lignes, glissiere
    xs=np.arange(-300,110,.5); t=np.gradient(R(xs),xs); nx,ny=-t/np.hypot(1,t),1/np.hypot(1,t)
    def ruban(nom,a,b,z,mat,k=None):
        A=np.stack([xs+nx*a,R(xs)+ny*a,0*xs+z],-1); B=np.stack([xs+nx*b,R(xs)+ny*b,0*xs+z],-1); i=np.arange(len(xs)-1); i=i if k is None else i[k(xs[:-1])]; n_=len(xs); return meshvf(nom,np.r_[A,B],np.stack([i,i+1,n_+i+1,n_+i],-1)[:,::-1],mat)
    bi=N('bitume'); po=bi.n('ShaderNodeNewGeometry').outputs['Position']; g=bi.n('ShaderNodeTexNoise',{'Scale':60.0,'Detail':3.0,'Vector':po}).outputs[0]; l=bi.n('ShaderNodeTexNoise',{'Scale':.5,'Detail':6.0,'Vector':vm(bi,'MULTIPLY',po,(.25,1,1))}).outputs[0]; bi.bsdf(base=bi.mix(bi.math('MULTIPLY',g,l),(.018,.017,.018),(.085,.075,.070)),rough=bi.math('MULTIPLY_ADD',l,.45,.22),normal=bi.n('ShaderNodeBump',{'Height':g,'Distance':.012,'Strength':.6}).outputs[0]); ruban('bitume',-3.7,3.7,G,bi.m)
    li=simple('ligne',base=(.80,.76,.68),rough=.6); ruban('l1',-3.35,-3.2,G+.004,li); ruban('l2',3.2,3.35,G+.004,li); ruban('l3',-.07,.07,G+.004,li,lambda q:(q%9)<4)
    ac=simple('glissiere',base=(.60,.58,.55),metal=1.0,rough=.32); q=np.linspace(-.16,.16,9); of=.035*np.cos(q/.16*TAU); V=np.concatenate([np.stack([xs+nx*(3.95-o),R(xs)+ny*(3.95-o),0*xs+G+.62+z_],-1) for z_,o in zip(q,of)]); n_=len(xs); meshvf('gliss',V,np.array([(j*n_+i,j*n_+i+1,(j+1)*n_+i+1,(j+1)*n_+i) for j in range(8) for i in range(n_-1)]),ac)
    for xx in np.arange(-200,60,4.): cube('pot',(xx+0,float(R(xx))+4.05,G+.35),(.09,.14,.8),ac)
    e,me=eau('mer',(.012,.035,.055),.10,.30,.16,G-34,3500); brume([m.m,me.m,bi.m,li],su,(.42,.34,.40),(1.35,.72,.40),.0007)
    # touffes d'herbe sur le talus
    he=simple('herbe',base=(.34,.25,.07),rough=.8,trans=.0); V=[];F=[]
    for i in range(24000):
        xx=r.uniform(-96,14); d=r.uniform(3.95,13)*r.choice([1,1,1,-1]); 
        if d<0: d=-r.uniform(4.1,7)
        yy=float(R(xx))-d; ix=np.searchsorted(x,xx); iy=np.searchsorted(y,yy); zz=Z[min(iy,len(y)-1),min(ix,len(x)-1)]; 
        for b_ in range(5):
            h=r.uniform(.12,.42); a_=r.uniform(0,TAU); k=len(V); w=.012; dx,dy=r.normal(0,.13,2); V+=[(xx+dx+w*math.cos(a_),yy+dy+w*math.sin(a_),zz-.05),(xx+dx-w*math.cos(a_),yy+dy-w*math.sin(a_),zz-.05),(xx+dx+h*.45*r.uniform(-.2,1),yy+dy+h*.3*r.uniform(-1,1),zz+h)]; F.append((k,k+1,k+2))
    meshvf('herbes',V,F,he,smooth=False)
    P.location=(0,.0,0); area('fill',(-6,-5,2.5),(0,0,.6),2.5,900,(1,.86,.74)); 
    s.render.use_motion_blur=True; K=cam((-6.5,-3.6,.05),(-.35,.25,.42),1.62,(-2.0,-.6,.8),3.0,-.035)
    for o in (P,K,bpy.data.objects['fill']):
        b=o.location.copy()
        pass
    s.frame_set(1); s.render.motion_blur_position='START'
def p_tunnel(s,P,M):
    monde((.01,.006,.01)); Rt=5.2; a=np.linspace(-.62,math.pi+.62,64); z0=.9
    iv=N('plaque'); po=iv.n('ShaderNodeNewGeometry').outputs['Position']; v=iv.n('ShaderNodeTexBrick',{'Vector':iv.n('ShaderNodeTexCoord').outputs['UV'],'Color1':(.50,.43,.35),'Color2':(.62,.56,.47),'Mortar':(.03,.01,.01),'Scale':1.0,'Mortar Size':.012,'Brick Width':1.0,'Row Height':.5}); iv.bsdf(base=v.outputs[0],rough=.22,coat=1.0,coatr=.04,normal=iv.n('ShaderNodeBump',{'Height':v.outputs[1],'Distance':-.02}).outputs[0])
    xs=np.arange(-190,50,2.5); X,A=np.meshgrid(xs,a); V=np.stack([X,Rt*np.cos(A),z0+Rt*np.sin(A)],-1).reshape(-1,3); I=np.arange(X.size).reshape(X.shape); meshvf('tube',V,np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4),iv.m,uv=np.stack([X/2.5,A*2.2],-1).reshape(-1,2))
    ne=emit('neont',CORAIL,13); bl=emit('blanc',(1,.86,.68),7); an=lambda r:np.stack([0*a,r*np.cos(a),z0+r*np.sin(a)],-1); A0=curve('ann',[an(Rt-.10)],ne,.055); A1=curve('rib',[an(Rt-.05)],M['or'],.13)
    for i,xx in enumerate(np.arange(-186,48,6.)):
        for src,dx in ((A0,0),(A1,-.35),(A1,.35)): o=bpy.data.objects.new('a',src.data); s.collection.objects.link(o); o.location.x=xx+dx
    A0.hide_render=A1.hide_render=True
    for sg in (-1,1): cube('rail%d'%sg,(-70,sg*1.5,z0+Rt-.30),(240,.10,.05),bl); cube('bord%d'%sg,(-70,sg*3.9,G+.13),(240,.5,.26),M['laque']); cube('bordn%d'%sg,(-70,sg*3.63,G+.2),(240,.03,.03),ne)
    o,m=eau('mouille',(.012,.010,.012),.10,.004,2.2,G,200); li=emit('lig',(1,.80,.55),1.6)
    for xx in np.arange(-186,48,4.): cube('t',(xx,1.9,G+.006),(1.9,.10,.004),li); cube('t',(xx,-1.9,G+.006),(1.9,.10,.004),li)
    cyl('bout',(-189,0,1.6),5.2,.1,emit('sortie',(1,.80,.60),14),(0,math.pi/2,0)); area('fill',(-7,-1.6,2.6),(0,0,.7),1.6,300,(1,.88,.76)); 
    s.render.use_motion_blur=True; K=cam((-6.3,-1.35,-.72),(-.6,.12,.62),1.35,(-2.2,-.3,1.0),2.2,.09)
    for o in (P,K,bpy.data.objects['fill']):
        b=o.location.copy()
        pass
    s.frame_set(1); s.render.motion_blur_position='START'
def p_sommet(s,P,M):
    su=(-.75,.8,.20); ciel(su,[(0,(1.05,.66,.52)),(.2,(.66,.54,.62)),(.45,(.26,.36,.62)),(1,(.035,.10,.32))],(1,.62,.38),(.7,6,1.2,80),dict(ech=.7,seuil=.56,doux=.16,clair=(1.3,.86,.70),ombre=(.42,.36,.50),graine=21,etir=1.2),1.0); soleil(su,6.5,(1,.76,.56),.6)
    from scipy.ndimage import gaussian_filter as gf
    def T(x,y):
        X,Y=np.meshgrid(x,y); r=np.maximum(np.hypot(X/3.0,Y/1.9)-1,0)*2.3; th=np.arctan2(Y,X); q=relief(X/26+3.1,Y/26+.4,11,.85,.7,1); ar=.62+.30*np.abs(np.sin(th*1.5+.9+.25*np.sin(r/9)))**.7
        Z=-(r*ar*1.05)/(1+r/170)+q*np.clip(r/16,0,1)*(4.2+r*.045)+relief(X/5,Y/5,8,.7,.8,8)*.75*np.clip(r/3,0,1); Z=np.where(r<40,np.minimum(Z,-.10*r),np.minimum(Z,-.22*r)); Z-=np.maximum(r-45,0)**1.25*.5; return X,Y,Z+G+.02
    g=np.sign(np.linspace(-1,1,1300))*np.abs(np.linspace(-1,1,1300))**2.2*260; X,Y,Z=T(g,g)
    m=N('neige'); ge=m.n('ShaderNodeNewGeometry'); po=ge.outputs['Position']; no=m.n('ShaderNodeSeparateXYZ',{0:ge.outputs['Normal']}).outputs[2]; a=m.n('ShaderNodeTexNoise',{'Scale':.35,'Detail':12.0,'Vector':po}).outputs[0]; c=m.n('ShaderNodeTexNoise',{'Scale':3.0,'Detail':10.0,'Vector':vm(m,'MULTIPLY',po,(1,1,3))}).outputs[0]
    f=m.n('ShaderNodeMapRange',{0:m.math('ADD',no,m.math('MULTIPLY',m.math('SUBTRACT',a,.5),.7)),1:.58,2:.72,3:0.0,4:1.0}).outputs[0]; b=m.n('ShaderNodeBump',{'Height':m.math('ADD',a,m.math('MULTIPLY',c,m.math('MULTIPLY_ADD',f,-.45,.5))),'Distance':.5,'Strength':.6}); m.bsdf(base=m.mix(f,m.mix(c,(.045,.040,.045),(.20,.16,.15)),(.82,.84,.90)),rough=m.math('MULTIPLY_ADD',f,-.25,.9),normal=b.outputs[0]); nappe('mont',X,Y,Z,m.m)
    x=np.linspace(-1500,1500,1500); X,Y=np.meshgrid(x*1.3,np.linspace(480,2900,1400)); Z=gf(relief(X/520+4.3,Y/520+2.1,8,.9,.8,4),2.0)*170-120+50*np.exp(-((Y-1500)/700)**2); brume([m.m],su,(.42,.46,.66),(1.25,.80,.60),.0008,(-95,60))
    # mer de nuages
    n=N('mernuages'); n.bsdf(base=(.86,.84,.86),rough=1.0,sss=.0); X,Y=np.meshgrid(np.linspace(-1700,1700,900),np.linspace(-300,2700,900)); Z=(np.abs(relief(X/120,Y/120,8,-.55,.12,7)))*16+relief(X/400,Y/400,4,0,0,2)*14-62; nappe('nuages',X,Y,Z,n.m); brume([n.m],su,(.55,.55,.74),(1.4,.92,.70),.0007)
    poudre(1600,((-16,-22,-4),(16,14,12)),.020,(1,.92,.88),1.6,3); area('fill',(-5,-9,5),(0,0,.4),4,900,(.72,.82,1.0))
    cam((5.6,-11.4,3.5),(-1.0,1.4,.15),1.62,(0,0,.5),4.0,.05)
POSE={}
def p_tempete(s,P,M):
    su=(.7,1,.30); q=ciel(su,[(0,(.115,.13,.14)),(.3,(.06,.075,.09)),(1,(.018,.024,.034))],(.30,.34,.36),(.35,3,.0,60),dict(ech=1.1,seuil=.42,doux=.30,clair=(.22,.25,.27),ombre=(.016,.020,.027),graine=5,etir=1.4,hz=.7),1.0)
    bpy.ops.mesh.primitive_plane_add(); o=bpy.context.object; o.name='mer'; w=o.modifiers.new('o','OCEAN'); w.geometry_mode='GENERATE'; w.repeat_x=w.repeat_y=3; w.resolution=w.viewport_resolution=17; w.spatial_size=90; w.wave_scale=5.4; w.choppiness=1.25; w.wind_velocity=17; w.wave_scale_min=.02; w.wave_alignment=.35; w.wave_direction=.9; w.random_seed=4; w.time=3.0; w.use_foam=True; w.foam_layer_name='ecume'; w.foam_coverage=.18
    m=N('merm'); co=m.n('ShaderNodeNewGeometry').outputs['Position']; e=m.n('ShaderNodeAttribute',attribute_name='ecume').outputs['Fac']; a=m.n('ShaderNodeTexNoise',{'Scale':2.6,'Detail':10.0,'Roughness':.7,'Distortion':.8,'Vector':co}).outputs[0]; f=m.n('ShaderNodeMapRange',{0:m.math('MULTIPLY',e,m.math('MULTIPLY_ADD',a,2.4,-.5)),1:.10,2:.55,3:0.0,4:1.0}).outputs[0]
    h=m.n('ShaderNodeSeparateXYZ',{0:co}).outputs[2]; cr=m.n('ShaderNodeMapRange',{0:h,1:-2.5,2:3.6,3:0.0,4:1.0}).outputs[0]; b=m.n('ShaderNodeBump',{'Height':a,'Distance':.05,'Strength':.7}); m.bsdf(base=m.mix(f,m.mix(cr,(.004,.012,.016),(.018,.085,.085)),(.70,.76,.78)),rough=m.math('MULTIPLY_ADD',f,.6,.06),normal=b.outputs[0],ior=1.5); o.data.materials.append(m.m); w.name='o'
    d=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(d); me=ev.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); print('mer',V.min(0),V.max(0),len(V))
    # creux/crete : pose l'appareil sur le flanc d'une vague, incline selon la pente
    best=None
    for cx in np.arange(-30,30,3.):
        for cy in np.arange(-30,30,3.):
            k=(np.abs(V[:,0]-cx)<2.4)&(np.abs(V[:,1]-cy)<1.2); z=V[k]; A=np.c_[z[:,0]-cx,z[:,1]-cy,np.ones(len(z))]; p=np.linalg.lstsq(A,z[:,2],rcond=None)[0]; re=np.std(A@p-z[:,2]); av=V[(np.abs(V[:,0]-cx)<5)&(V[:,1]<cy-3)&(V[:,1]>cy-13)][:,2].max(); de=V[(np.abs(V[:,0]-cx)<16)&(V[:,1]>cy+6)&(V[:,1]<cy+26)][:,2].max(); sc=min(-p[0],.32)*5-abs(p[1])*3-re*3-max(av-p[2]+.3,0)*2+min(de-p[2],3)*.8+p[2]*.2
            if best is None or sc>best[0]: best=(sc,cx,cy,p)
    _,cx,cy,p=best; POSE.update(cx=cx,cy=cy,p=p,mer=o); print('pose',best); o.location=(-cx,-cy,0); P.location=(0,0,p[2]-G-.42); P.rotation_euler=(math.atan(p[1])*.8,-math.atan(p[0])*.9,0); z0=p[2]+1.2
    brume([m.m],su,(.10,.115,.125),(.20,.23,.24),.010)
    r=np.random.default_rng(12)
    def eclair(a,b,n,k): 
        L=[np.array(a,float),np.array(b,float)]; e_=np.linalg.norm(L[1]-L[0])*.16
        for _ in range(n): L=[q for i in range(len(L)-1) for q in (L[i],(L[i]+L[i+1])/2+r.normal(0,e_,3)*[1,.2,.6])]+[L[-1]]; e_*=.52
        return np.array(L)
    ec=emit('eclair',(.80,.90,1.0),60); ec.cycles.emission_sampling='NONE'; A=eclair((-34,120,75),(-22,118,0),7,0); curve('ec',[A],ec,.20,res=2); 
    for i in (22,40,58,75): e_=A[i]+np.array([r.uniform(-20,20),0,-r.uniform(12,26)]); curve('ecb',[eclair(A[i],e_,5,0)],ec,.08,res=2)
    monde_=s.world; l=bpy.data.lights.new('flash','POINT'); l.energy=900000; l.color=(.75,.86,1); l.shadow_soft_size=3; f_=obj('flash',l); f_.location=(-28,95,36)
    poudre(9000,((-14,-15,-2),(14,22,12)),.006,(.75,.85,.95),1.1,4,etir=(-.09,0,.42)); area('cle',(-6,-5,5.5),(0,0,z0),1.6,1500,(.82,.92,1.0)); area('chaud',(5.5,-5,2.5),(0,0,z0),1,240,(1,.62,.42)); area('contre',(3,7,6),(0,0,z0),1.5,1900,(.70,.85,1))
    cam((-3.9,-8.8,z0-.25),(.30,0,z0+.30),1.72,(0,-.6,z0),2.2,.10)
def p_ecran(s,P,M):
    monde((.02,.012,.016)); cube('sol',(0,0,G-.5),(60,60,1),M['marbre']); colonnade(M,G,6,7.5); E=(-.92,-.97,-.30)
    area('haut',(-2.6,-3.4,1.4),E,.5,60,(1,.9,.8),sizey=2.4); area('ras',(-4.6,-1.7,-.2),E,.35,70,(1,.52,.38)); area('ras2',(3.6,-1.9,.3),E,.4,70,(1,.8,.6)); area('h2',(0,-1.5,5),(0,0,1),1.5,260,(1,.9,.8)); poudre(260,((-2.6,-2.7,-1),(1,-1.05,.4)),.0022,(1,.7,.4),7)
    cam((-1.92,-2.28,-.52),(-.70,-.95,-.30),2.35,(-1.02,-.98,-.22),.32,-.09)
def jambon(m1,m2,m3):
    """un jambon entier : couenne doree, gras, os, corde"""
    n=64; t=np.linspace(0,1,46); prof=np.interp(t,[0,.03,.09,.2,.32,.45,.57,.68,.78,.88,.94,.97,1],[.0,.14,.24,.325,.34,.29,.205,.130,.088,.075,.088,.082,.0]); from scipy.ndimage import gaussian_filter1d as g1; prof=g1(prof,1.0); prof[0]=prof[-1]=0; z=-1.62*(1-t); a=np.arange(n)*TAU/n; V=[]
    for zi,ri,ti in zip(z,prof,t):
        for q in a: k=1+.16*math.cos(q)*(1-ti)-.10*math.cos(2*q)*(1-ti)+.02*math.sin(5*q+9*ti); V.append((ri*k*math.cos(q)+.16*(1-ti)**2-.05*math.sin(math.pi*ti),ri*k*.60*math.sin(q),zi+.10*(1-ti)**4*math.cos(q)))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(t)-1) for j in range(n)]; o=meshvf('jambon',V,F,m1); os_=lathe('os',[(0,-.05),(.082,-.05),(.090,.02),(.070,.085),(0,.10)],m2,20); os_.scale=(1,.62,1); c=curve('corde',[np.array([(0,0,.02),(0,0,1.6)]),np.array([(.115*math.cos(q),.10*math.sin(q),-.16) for q in np.linspace(0,TAU,24)])],m3,.012); return [o,os_,c]
def p_jambons(s,P,M):
    monde((.012,.007,.006)); z=G-.5; nef=5.2
    pi=N('voute'); po=pi.n('ShaderNodeNewGeometry').outputs['Position']; a=pi.n('ShaderNodeTexNoise',{'Scale':1.1,'Detail':10.0,'Vector':po}).outputs[0]; v=pi.n('ShaderNodeTexBrick',{'Vector':pi.n('ShaderNodeTexCoord').outputs['UV'],'Color1':(.40,.29,.20),'Color2':(.28,.19,.13),'Mortar':(.06,.04,.03),'Scale':1.0,'Mortar Size':.012,'Brick Width':.9,'Row Height':.42}); pi.bsdf(base=pi.mix(pi.math('MULTIPLY',a,.8),v.outputs[0],(.10,.06,.04)),rough=.75,normal=pi.n('ShaderNodeBump',{'Height':pi.math('SUBTRACT',a,pi.math('MULTIPLY',v.outputs[1],.6)),'Distance':.05}).outputs[0])
    so=N('dalle'); po=so.n('ShaderNodeNewGeometry').outputs['Position']; a=so.n('ShaderNodeTexNoise',{'Scale':.9,'Detail':9.0,'Vector':po}).outputs[0]; v=so.n('ShaderNodeTexBrick',{'Vector':po,'Color1':(.17,.10,.065),'Color2':(.11,.065,.045),'Mortar':(.02,.012,.01),'Scale':1.0,'Mortar Size':.012,'Brick Width':1.6,'Row Height':1.6}); so.bsdf(base=v.outputs[0],rough=so.math('MULTIPLY_ADD',a,.5,-.02),normal=so.n('ShaderNodeBump',{'Height':v.outputs[1],'Distance':-.012}).outputs[0]); cube('sol',(0,40,z-.5),(30,130,1),so.m)
    # voute brisee : section en ogive
    def ogive(l,h0,h1,n=26): t=np.linspace(0,1,n); R_=(l*l+(h1-h0)**2)/(2*l); th=math.asin(min((h1-h0)/R_,1)); q=t*th; x=-(l-R_+R_*np.cos(q)); y=h0+R_*np.sin(q); L=np.stack([x,y],-1); return np.r_[L,(L*[-1,1])[::-1][1:]]
    og=ogive(nef,6.2,12.2); ys=np.arange(-14,92,1.); X=np.repeat(og[None,:,0],len(ys),0); Zz=np.repeat(og[None,:,1],len(ys),0)+z; Y=np.repeat(ys[:,None],len(og),1); I=np.arange(X.size).reshape(X.shape); u=np.r_[0,np.cumsum(np.hypot(*np.diff(og,axis=0).T))]; meshvf('voute',np.stack([X,Y,Zz],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4),pi.m,uv=np.stack([Y,np.repeat(u[None],len(ys),0)],-1).reshape(-1,2))
    vi=N('vitrail'); uv=vi.n('ShaderNodeTexCoord').outputs['Object']; q=vi.n('ShaderNodeTexVoronoi',{'Scale':2.6,'Vector':uv}); q2=vi.n('ShaderNodeTexVoronoi',{'Scale':2.6,'Vector':uv},feature='DISTANCE_TO_EDGE'); co=vi.ramp(vi.n('ShaderNodeSeparateColor',{0:q.outputs['Color']}).outputs[0],[(0,(1,.45,.12)),(.35,(1,.70,.34)),(.6,(1,.22,.12)),(.85,(1,.86,.62))],'CONSTANT'); e=vi.n('ShaderNodeEmission',{'Color':co,'Strength':vi.math('MULTIPLY',vi.math('GREATER_THAN',q2.outputs[0],.035),2.0)}); vi.t.links.new(e.outputs[0],vi.out.inputs[0]); vi.m.cycles.emission_sampling='NONE'
    ra=N('rai'); cd=ra.n('ShaderNodeTexCoord').outputs['UV']; sx=ra.n('ShaderNodeSeparateXYZ',{0:cd}); k=ra.math('MULTIPLY',ra.math('POWER',ra.math('SUBTRACT',1.0,sx.outputs[0],clamp=True),1.3),ra.math('SINE',ra.math('MULTIPLY',sx.outputs[1],math.pi))); e=ra.n('ShaderNodeEmission',{'Color':(1,.62,.32),'Strength':ra.math('MULTIPLY',k,.11)}); tr=ra.n('ShaderNodeBsdfTransparent'); ad=ra.n('ShaderNodeAddShader'); ra.t.links.new(e.outputs[0],ad.inputs[0]); ra.t.links.new(tr.outputs[0],ad.inputs[1]); ra.t.links.new(ad.outputs[0],ra.out.inputs[0]); ra.m.cycles.emission_sampling='NONE'
    aa=np.linspace(0,TAU,40,endpoint=False); fen=[(-.9,2.4),(.9,2.4),(.9,4.6),(.62,5.35),(0,6.0),(-.62,5.35),(-.9,4.6)]
    for i,yy in enumerate(np.arange(-12,90,6.)):
        curve('nerv',[np.c_[og[:,0]*.985,0*og[:,0]+yy,og[:,1]+z-.05]],M['pierre'],.20)
        for sg in (-1,1):
            c=lathe('pil',[(0,0),(.72,0),(.72,.35),(.50,.5),(.42,.62),(.42,5.7),(.55,5.85),(.62,6.2),(0,6.2)],M['pierre'],40); c.location=(sg*nef*.985,yy,z)
            w=meshvf('fen',[(q_[0],0,q_[1]) for q_ in fen],[tuple(range(7))],vi.m,smooth=False); w.location=(sg*(nef+.35),yy+3,z); w.rotation_euler=(0,0,math.pi/2)
            for zc in (0,): 
                L=np.array([(sg*(nef+.3),yy+3-.8,z+5.2),(sg*(nef+.3),yy+3+.8,z+5.2),(-sg*2.4,yy+3+1.7,z),(-sg*2.4,yy+3-1.7,z)]); 
                if sg<0: 
                    for dz in np.linspace(-1.5,.4,6): meshvf('rai',L+[0,0,dz],[(0,1,2,3)],ra.m,uv=np.array([(0,0),(0,1),(1,1),(1,0)]))
        for sg in (-1,1): 
            for (y0,y1,h0,h1) in ((yy,yy+2.12,0,6.6),(yy+3.88,yy+6.,0,6.6),(yy+2.12,yy+3.88,0,2.45),(yy+2.12,yy+3.88,5.9,6.6)): cube('mur',(sg*(nef+.25),(y0+y1)/2,z+(h0+h1)/2),(.4,y1-y0,h1-h0),pi.m)
        if i%2==0: l=area('jour%d'%i,(-nef-.1,yy+3,z+4.6),(1.5,yy+3,z+.3),1.6,900,(1,.64,.34),sizey=3); l.visible_glossy=False
    co=N('couenne'); po=co.n('ShaderNodeTexCoord').outputs['Object']; oi=co.n('ShaderNodeObjectInfo').outputs['Random']; a=co.n('ShaderNodeTexNoise',{'Scale':5.0,'Detail':8.0,'Vector':po}).outputs[0]; hz=co.n('ShaderNodeSeparateXYZ',{0:po}).outputs[2]; c1=co.mix(a,(.30,.085,.035),(.62,.27,.11)); c1=co.mix(co.math('MULTIPLY',oi,.5),c1,(.40,.10,.055)); g=co.n('ShaderNodeMapRange',{0:co.math('ADD',hz,co.math('MULTIPLY',a,.4)),1:-1.36,2:-1.16,3:1.0,4:0.0}).outputs[0]; co.bsdf(base=co.mix(g,c1,(.78,.58,.42)),rough=.30,coat=.5,coatr=.15,normal=co.n('ShaderNodeBump',{'Height':a,'Distance':.03}).outputs[0])
    J=jambon(co.m,simple('os',base=(.09,.045,.03),rough=.35),simple('cordej',base=(.50,.38,.24),rough=.9)); r=np.random.default_rng(6)
    for o in J: o.hide_render=True
    for yy in np.arange(-9,88,1.55):
        for xx,h in ((-4.0,5.9),(-3.0,6.9),(-1.9,8.0),(1.9,8.0),(3.0,6.9),(4.0,5.9)):
            if xx in(-1.9,1.9) and yy<4: continue
            q=(r.normal(0,.05),r.normal(0,.05),r.uniform(0,TAU)); k=r.uniform(.85,1.2); l=(xx+r.normal(0,.08),yy+r.normal(0,.15),z+h+r.normal(0,.15))
            for src in J: o=bpy.data.objects.new('j',src.data); s.collection.objects.link(o); o.location=l; o.rotation_euler=q; o.scale=(k,k,k)
    vi2=[(-1.6,3),(-1.6,6.5),(-.9,8.0),(0,9.2),(.9,8.0),(1.6,6.5),(1.6,3)]; w=meshvf('fond',[(1.7*a_,0,1.12*b_) for a_,b_ in vi2],[tuple(range(7))][0:1],vi.m,smooth=False); w.location=(0,90.5,z); cube('mfond',(0,91,z+7),(14,.5,16),pi.m); w.data.flip_normals()
    estrade(M,3.3,1.9,.5); ve=simple('cire',base=(.80,.70,.52),rough=.4,emi=(1,.5,.2),emis=.25); fl=emit('flamme',(1,.55,.20),40)
    for i in range(44):
        a_=r.uniform(0,TAU); q=r.uniform(1.20,1.42); x_,y_=3.75*q*math.cos(a_),2.4*q*math.sin(a_); h=r.uniform(.15,.55)
        if abs(x_)>4.5: continue
        cyl('ci',(x_,y_,z+h/2),.045,h,ve,n=16); f=ball('fl',fl,10,8); f.scale=(.013,.013,.036); f.location=(x_,y_,z+h+.05)
    brume([pi.m,co.m,so.m],(0,1,.2),(.09,.040,.022),(.62,.27,.12),.012); area('cle',(-4,-6,5.4),(0,0,.7),1.4,1700,(1,.88,.74)); area('contre',(2.5,6,6),(0,0,.9),1.6,900,(1,.62,.34)); poudre(1200,((-5,-9,-1.6),(5,22,8)),.010,(1,.66,.34),6)
    
    for o in s.objects:
        if o.type=='LIGHT': o.visible_glossy=False
    cam((2.3,-8.6,-1.35),(-.12,0,1.75),1.58,(0,-.7,.6),1.3)
def p_repas(s,P,M):
    P.scale=(.27,)*3; zt=.78; P.location=(0,-.05,zt-G*.27); monde((.05,.030,.022),1.0)
    pa=N('papierpeint'); uv=pa.n('ShaderNodeTexCoord').outputs['Object']; sx=pa.n('ShaderNodeSeparateXYZ',{0:uv}); st=pa.math('GREATER_THAN',pa.math('SINE',pa.math('MULTIPLY',sx.outputs[0],42.0)),0.0); vo=pa.n('ShaderNodeTexVoronoi',{'Scale':7.5,'Randomness':0.0,'Vector':uv}); do=pa.math('LESS_THAN',vo.outputs[0],.030); c=pa.mix(st,(.16,.012,.022),(.21,.022,.030)); pa.bsdf(base=pa.mix(pa.math('MULTIPLY',do,.0),c,(.8,.5,.2)),rough=.7)
    cube('murf',(0,2.6,1.5),(9,.1,3.4),pa.m); cube('murg',(-3.4,0,1.5),(.1,8,3.4),pa.m); cube('murd',(3.4,0,1.5),(.1,8,3.4),pa.m); bo=bpy.data.materials.get('wood'); cube('lambris',(0,2.53,.45),(9,.05,.95),bo); cube('cim',(0,2.50,.94),(9,.08,.05),M['or']); cube('solr',(0,0,-.05),(9,9,.1),bo); cube('plafr',(0,0,3.2),(9,9,.1),M['pierre'])
    # cadres
    import os
    for i,(x,z,w,h) in enumerate(((-1.75,1.85,.62,.80),(1.75,1.85,.62,.80),(0,2.15,1.0,.50))):
        cube('cad%d'%i,(x,2.50,z),(w,.07,h),M['satin'],.03); cube('ptr%d'%i,(x,2.462,z),(w*.80,.02,h*.80),simple('pt%d'%i,base=((.10,.07,.05),(.06,.08,.07),(.12,.05,.05))[i],rough=.4)); o=ball('tp%d'%i,simple('pp%d'%i,base=(.75,.34,.30),rough=.5),24,16); o.scale=(.13*w/.6,.012,.13*w/.6); o.location=(x,2.448,z); o=ball('tq%d'%i,simple('pq%d'%i,base=(.55,.18,.17),rough=.5),24,16); o.scale=(.05*w/.6,.012,.035*w/.6); o.location=(x,2.436,z-.02)
    # table dressee
    na=N('nappe'); po=na.n('ShaderNodeTexCoord').outputs['Object']; k=na.n('ShaderNodeTexWave',{'Scale':0.0,'Vector':po}); na.bsdf(base=(.80,.75,.66),rough=.75,sheen=.4); o=lathe('table',[(0,0),(.96,0),(1.0,-.012),(1.012,-.05),(1.02,-.32),(1.0,-.34)],na.m,240); o.scale=(1.32,.86,1); o.location=(0,0,zt)
    V=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); a=np.arctan2(V[:,1],V[:,0]); w=np.clip(-V[:,2]/.3,0,1)*.028*np.sin(a*46+1.5*np.sin(a*7)); V[:,:2]*=(1+w)[:,None]; o.data.vertices.foreach_set('co',V.ravel()); cyl('pied',(0,0,.36),.12,.72,bo); 
    po_=simple('porcel',base=(.80,.77,.72),rough=.12,coat=1); ag=simple('argent',base=(.85,.82,.78),metal=1.0,rough=.12); ve=simple('vin',base=(.25,.004,.015),rough=.0,trans=.6); gl=simple('verrep',base=(1,1,1),rough=.0,trans=1.0,ior=1.45); r=np.random.default_rng(3)
    for a in (-158,-125,-90,-55,-22,22,55,125,158):
        t=math.radians(a); x,y=1.08*math.cos(t),.66*math.sin(t); p=lathe('as',[(0,.004),(.075,.004),(.085,.012),(.125,.020),(.128,.017),(.09,.0),(0,0)],po_,64); p.location=(x,y,zt+.001); curve('asf',[np.array([(x+.112*math.cos(q),y+.112*math.sin(q),zt+.0185) for q in np.linspace(0,TAU,64,endpoint=False)])],M['or'],.0022,True)
        q=lathe('ve',[(0,.0),(.032,.0),(.034,.004),(.006,.010),(.004,.075),(.02,.09),(.036,.13),(.034,.175),(.0325,.175),(.034,.13),(.018,.094),(0,.09)],gl,40); q.location=(x*.86+.11*math.sin(t),y*.80-.05*math.cos(t),zt); q=lathe('vv',[(0,.095),(.017,.095),(.0325,.13),(.032,.142),(0,.142)],ve,32); q.location=(x*.86+.11*math.sin(t),y*.80-.05*math.cos(t),zt)
        for dx in (-.155,.155): cube('cou',(x+dx*math.sin(t)*-1,y+dx*math.cos(t),zt+.004),(.17,.012,.004),ag,.0015,rot=(0,0,t))
    # suspension
    la=lathe('susp',[(.05,.36),(.10,.34),(.34,.10),(.42,0),(.415,0),(.33,.09),(.09,.33),(.05,.35)],M['laque'],96); la.location=(0,0,2.36); curve('suspf',[np.array([(.42*math.cos(q),.42*math.sin(q),2.36) for q in np.linspace(0,TAU,96,endpoint=False)])],M['or'],.010,True); a=ball('amp',emit('ampoule2',(1,.66,.36),12)); a.scale=(.07,)*3; a.location=(0,0,2.44); curve('fil',[np.array([(0,0,2.7),(0,0,3.2)])],M['or'],.008); area('lampe',(0,0,2.34),(0,0,.8),.7,42,(1,.72,.45)); l=area('visage',(0,-2.6,2.5),(0,.6,1.1),1.8,85,(1,.80,.62)); area('mur',(0,1.6,3.0),(0,2.6,1.5),2.5,38,(1,.66,.42),sizey=.4)
    # la famille
    for i,(n,x,y,rz,k,dy) in enumerate((('retraite',-1.62,.10,1.15,1.0,.02),('mamie',-1.08,.86,.75,1.0,.02),('voisin',1.24,.90,-.75,1.0,0),('enfant',1.80,.06,-1.15,1.0,.18))):
        av=set(bpy.data.objects); 
        with bpy.data.libraries.load(f'../cit/{n}.blend') as (a,b): b.objects=[q for q in a.objects]
        nv=[o for o in bpy.data.objects if o not in av]
        for o in nv: 
            if o.name not in s.collection.objects: s.collection.objects.link(o)
        ar=[o for o in nv if o.type=='ARMATURE'][0]; ar.animation_data_clear(); ar.location=(x,y,dy); ar.rotation_euler=(0,0,rz); ar.scale=(k,k,k)
        for b,v in (('tete',(.16,0,0)),): 
            if b in ar.pose.bones: q=ar.pose.bones[b]; q.rotation_mode='XYZ'; q.rotation_euler=v
    cam((.0,-3.15,1.50),(0,.3,1.20),1.98,(0,-.1,1.15),1.9)
DEP={}
def eclate(P,e=1.0):
    from collections import defaultdict
    O=[o for o in bpy.data.objects if o.parent is P and 'gid' in o]; bpy.context.view_layer.update(); U={}
    for o in O:
        c=np.array([o.matrix_world@Vector(v) for v in o.bound_box]); u=U.setdefault(o['gid'],dict(o=[],lo=c.min(0),hi=c.max(0))); u['o'].append(o); u['lo']=np.minimum(u['lo'],c.min(0)); u['hi']=np.maximum(u['hi'],c.max(0))
    ZC=1.32; L=list(U.values()); G_=[]
    for u in L:
        u['c']=(u['lo']+u['hi'])/2; u['e']=u['hi']-u['lo']; u['m']=max(u['o'],key=lambda o:max(o.dimensions)).data.materials[0].name.split('.')[0]
        if u['e'].max()>=.105: G_.append(u)
    lo=np.array([w['lo'] for w in G_]); hi=np.array([w['hi'] for w in G_]); vol=np.prod(hi-lo+.01,axis=1); D={}
    def dep(u):
        x,y,z=u['c']; ex=u['e']; m=u['m']
        if z<.02 and u['hi'][2]<.03:
            if z<-.9: return np.array([x*.75,y*.8,-1.65])
            i=int(np.clip(np.floor((x+2.3)/.92),0,4)); cx=-1.84+.92*i; return np.array([cx*.75+(x-cx)*.95,-1.1+y*.3 if y<-.7 else y*.8,-.85+(z+.45)*1.1])
        if u['lo'][2]<.05 or z<.72: return np.array([x*.75,y*.6,-.36+max(0,z)*.75])
        if z>1.92 and u['lo'][2]>1.7: return np.array([x*.75,y*1.3,1.5+(z-1.9)*1.4])
        R=np.array([y,z-ZC]); n=np.linalg.norm(R); k,k0=(1.45,.30) if m in('pork','red') else (1.5,.45) if m=='string' else (1.25,.24) if n>.40 else (1.1,.15); f=k+(k0/n if n>.03 else 0); return np.array([x*.85+(.12*np.sign(x) if n<.03 else 0),y*f,.75+(z-ZC)*f])
    for u in L:
        w=u
        if u['e'].max()<.105: d=np.linalg.norm(np.maximum(0,np.maximum(lo-u['c'],u['c']-hi)),axis=1); w=G_[int(np.argmin(np.maximum(d,.012)+vol*.02))]
        d=dep(w)*e
        for o in u['o']: DEP[o.name]=(o.location.copy(),Vector(d),w['m'],float(u['e'].max())); o.location=Vector(d)+o.location
    print('pieces',len(G_))
def p_eclate(s,P,M):
    monde((.60,.50,.42),.32); m=N('cyclo'); m.bsdf(base=(.62,.53,.44),rough=.6); a=np.linspace(0,math.pi/2,24); pr=np.r_[[(-30,0)],np.stack([9+9*np.sin(a),9-9*np.cos(a)],-1),[(18,40)]]; X=np.linspace(-60,60,2); V=np.array([(x,p[0],p[1]-3.9) for x in X for p in pr]); n=len(pr); meshvf('cyclo',V,[(i,n+i,n+i+1,i+1) for i in range(n-1)],m.m)
    eclate(P,1.15); area('cle',(-6,-8,9),(0,0,.6),4,2900,(1,.95,.88)); area('fond',(0,6,-2.5),(0,17,4),6,1500,(1,.62,.44)); area('deb',(8,-5,3),(0,0,.8),3,900,(1,.82,.70)); area('con',(3,7,7),(0,0,1),3,1500,(1,.90,.78))
    cam((-3.4,-13.6,1.6),(.15,0,.75),2.75,(0,-1,.5),4)
def p_coupe(s,P,M):
    monde((.012,.007,.010)); cube('sol',(0,0,G-.5),(80,80,1),M['marbre']); d=cyl('disque',(.6,9.5,1.2),3.9,.1,emit('soleilfin',(1,.30,.10),.62),(math.pi/2,0,0),128); cyl('dqb',(.6,9.65,1.2),4.05,.1,M['or'],(math.pi/2,0,0),128); cube('mur',(0,11,4),(60,.4,20),M['laque'])
    for i in range(-6,7): cube('lat%d'%i,(i*2.6,10.6,4),(.10,.3,20),M['satin'])
    area('cle',(-4.5,-6.5,4.5),(0,0,.6),1.6,430,(1,.94,.86)); area('deb',(5,-5,1),(0,0,.6),.6,260,(1,.56,.42),sizey=4); area('con',(-3,5,5),(0,0,1),1.5,800,(1,.80,.60)); area('face',(.4,-6.5,-.2),(0,0,-.45),1.2,420,(1,.90,.78),sizey=.6); poudre(420,((-5,-6,-1.2),(5,6,4)),.006,(1,.7,.4),7)
    cam((-3.5,-7.7,1.35),(.18,-.1,.62),2.45,(-.4,-.8,.8),1.8)
def p_gobelin(s,P,M):
    monde((.02,.012,.010)); cube('sol',(0,0,G-.5),(80,80,1),M['marbre']); q=GOB
    area('feu',(-1.98,-.35,-.50),q,.12,4.5,(1,.42,.14)); area('face',(-2.3,-1.9,-.25),q,.35,24,(1,.88,.74)); area('contre',(-1.45,-1.25,-.2),q,.15,5,(1,.75,.5)); poudre(200,((-2.25,-1.3,-.9),(-1.4,-.4,-.1)),.0011,(1,.55,.22),12)
    cam((q[0]+.24,q[1]-.70,q[2]+.03),(q[0]+.03,q[1],q[2]+.035),2.75,(q[0],q[1]-.05,q[2]+.06),.55,.03)
GOB=(-1.98,-.62,-.70)
def p_orbite(s,P,M):
    monde((.010,.014,.030)); SU=(.167,.978,.125); soleil(SU,7,(1,.93,.84),.5); area('ter',(1.5,-6,-7),(0,0,.6),7,900,(.50,.66,1.0)); area('fill',(-7,-6,4),(0,0,.6),2.5,900,(1,.88,.76)); area('ros',(7,-3,-1),(0,0,.6),1.2,300,(1,.50,.38))
    P.rotation_euler=(.32,-.42,.25); r=np.random.default_rng(9); fg=[]
    def debris(n): 
        # les objets de la table partent en apesanteur
        for i in range(n):
            o=ball('go%d'%i,bpy.data.materials['amber'],20,14); k=r.uniform(.03,.13); o.scale=(k,k*r.uniform(.8,1.1),k*r.uniform(.8,1.1)); p=np.array([r.uniform(-4.4,4.4),r.uniform(-2.4,2.0),r.uniform(-2.6,3.8)]); 
            if np.linalg.norm(p/[2.9,1.6,2.0]-[0,0,.35])<1.0: o.location=(99,99,99); continue
            o.location=p
    debris(46); poudre(260,((-9,-9,-5),(9,20,9)),.010,(1,.92,.82),4)
    cam((-3.6,-9.6,.9),(-.45,0,.62),2.15,(0,-.6,.8),3.0,-.06)
def p_pack(s,P,M):
    monde((.03,.018,.022)); import alphabet_3000 as AL
    cube('sol',(0,0,G-1.0),(80,80,1),M['damier'])
    ri=N('rideau'); ri.bsdf(base=(.12,.004,.012),rough=.62,sheen=1.0); X,Z=np.meshgrid(np.linspace(-16,16,1800),np.linspace(G-.5,12,8)); nappe('rideau',X,7.2+.34*np.sin(X*5.2+.9*np.sin(X*1.3))+.10*np.sin(X*13.1),Z,ri.m)
    estrade(M,3.3,1.95,.5); a=np.linspace(0,TAU,200,endpoint=False)
    for i,(r_,b,mm) in enumerate(((3.9,.07,'or'),(3.62,.035,'neon'),(3.38,.03,'or'))): curve('cer%d'%i,[np.stack([r_*np.cos(a),0*a+5.0,1.7+r_*np.sin(a)],-1)],M[mm],b,True)
    d=cyl('fonddisque',(0,5.35,1.7),3.9,.08,M['ivoire'],(math.pi/2,0,0),160)
    for i in range(48): t=i*TAU/48; b=ball('amp',emit('ampp',(1,.78,.50),9) if i==0 else bpy.data.materials['ampp'],14,10); b.scale=(.055,)*3; b.location=(4.12*math.cos(t),4.9,1.7+4.12*math.sin(t))
    area('cle',(-5,-7,6.5),(0,0,.7),1.8,1250,(1,.95,.88)); area('deb',(6,-4.5,1.5),(0,0,.7),.7,430,(1,.62,.48),sizey=4); area('con',(-2.5,3.8,6),(0,0,1.1),1.4,800,(1,.82,.62)); area('con2',(4,3.5,5),(0,0,1.1),1.0,500,(1,.80,.58)); area('rid',(0,1.5,9),(0,7.2,2),6,900,(1,.72,.56),sizey=1); area('face',(.5,-8,.0),(0,0,-.4),1.2,260,(1,.94,.86),sizey=.5)
    r=np.random.default_rng(5); mm=[simple('cf%d'%i,base=c,metal=k,rough=.22) for i,(c,k) in enumerate([((1,.62,.2),1.0),((.45,.01,.03),.3),((.8,.74,.64),.0)])]
    for i in range(420): o=meshvf('cf',[(-.5,0,-.3),(.5,0,-.3),(.5,.12,.3),(-.5,.12,.3)],np.array([(0,1,2,3)]),mm[int(r.choice(3,p=[.7,.15,.15]))],smooth=False); k=r.uniform(.05,.10); o.scale=(k,)*3; o.location=(r.uniform(-5.5,5.5),r.uniform(-4,4.4),r.uniform(-.9,6.5)); o.rotation_euler=r.uniform(0,6,3)
    cam((-1.6,-9.6,.25),(.12,0,.92),2.0,(0,-.9,.5),2.6)
    for o in s.objects:
        if o.type=='LIGHT': o.visible_glossy=o.name in('cle','deb')
def p_dessus(s,P,M):
    monde((.012,.007,.010)); z=G; cube('sol',(0,0,z-.5),(60,60,1),M['laque'])
    a=np.linspace(0,TAU,240,endpoint=False); n=24
    for k in range(4):
        r0,r1=2.95+k*.95,2.95+(k+1)*.95; V=[];F=[];m_=[]
        for i in range(n):
            t=np.linspace(i*TAU/n,(i+1)*TAU/n,9); b=len(V); V+=[(r0*math.cos(q),r0*math.sin(q),z+.004) for q in t]+[(r1*math.cos(q),r1*math.sin(q),z+.004) for q in t]; F.append([(b+j,b+9+j,b+10+j,b+j+1) for j in range(8)])
        for w,mm in ((0,'ivoire'),(1,'laque')): meshvf('cad',V,np.array([f for i,f_ in enumerate(F) if (i+k)%2==w for f in f_]),M[mm],smooth=False)
        curve('cer',[np.stack([r0*np.cos(a),r0*np.sin(a),0*a+z+.02],-1)],M['or'],.022,True)
    curve('cern',[np.stack([6.85*np.cos(a),6.85*np.sin(a),0*a+z+.05],-1)],M['neon'],.045,True); curve('cerd',[np.stack([2.86*np.cos(a),2.86*np.sin(a),0*a+z+.03],-1)],M['neon'],.018,True)
    r=np.random.default_rng(3); im=M['or']
    for i in range(24): l=lettres('%d'%((i*125)%3000),.26,M['or'],.03,'chi'); t=math.pi/2-i*TAU/24; l.location=(6.35*0+7.35*math.cos(t),7.35*math.sin(t),z+.03); l.rotation_euler=(0,0,t-math.pi/2)
    area('cle',(-6,-4,8),(0,0,.6),1.6,2300,(1,.94,.86)); area('deb',(7,3,2.5),(0,0,.6),.8,420,(1,.55,.40),sizey=5); area('con',(3,7,6),(0,0,.9),1.4,600,(1,.84,.66)); poudre(300,((-6,-5,0),(6,5,7)),.010,(1,.7,.4),6); P.rotation_euler=(0,0,.42)
    for o in s.objects:
        if o.type=='LIGHT': o.visible_glossy=o.name=='deb'

    cam((0,-.35,13.2),(0,.02,0),2.75,(0,0,1.6),2.2,.0)
CHEMIN=[]; COULOIR=[]
def p_ble(s,P,M):
    su=(-1,.50,.14); ciel(su,[(0,(1.35,.74,.32)),(.2,(1.0,.56,.34)),(.45,(.46,.36,.44)),(1,(.08,.13,.30))],(1,.62,.28),(1.0,5,1.2,70),dict(ech=.8,seuil=.54,doux=.16,clair=(1.6,.92,.50),ombre=(.42,.26,.28),graine=31,etir=1.4),1.0); soleil(su,7,(1,.66,.36),.9)
    r=np.random.default_rng(2); f=lambda x,y:G+.0+1.6*np.clip(np.hypot(x,y)/60-.12,0,None)*np.sin(x/23+1)*np.cos(y/31)
    x=np.linspace(-260,260,400); X,Y=np.meshgrid(x,x); te=simple('terre',base=(.20,.12,.05),rough=1); nappe('terre',X,Y,f(X,Y)-.02,te)
    bl=N('ble'); oi=bl.n('ShaderNodeObjectInfo').outputs['Random']; h_=bl.n('ShaderNodeSeparateXYZ',{0:bl.n('ShaderNodeTexCoord').outputs['Object']}).outputs[2]; c=bl.mix(bl.n('ShaderNodeMapRange',{0:h_,1:.15,2:.85}).outputs[0],(.20,.13,.035),bl.mix(oi,(.72,.44,.13),(.86,.60,.24))); d_=bl.n('ShaderNodeBsdfDiffuse',{'Color':c}); t_=bl.n('ShaderNodeBsdfTranslucent',{'Color':c}); mx=bl.n('ShaderNodeMixShader',{0:.4}); bl.t.links.new(d_.outputs[0],mx.inputs[1]); bl.t.links.new(t_.outputs[0],mx.inputs[2]); bl.t.links.new(mx.outputs[0],bl.out.inputs[0])
    T=[]
    for k in range(6):
        V=[];F=[]
        def tube(p,q,n=3):
            b=len(V); 
            for a_,w in zip(p,q):
                for j in range(n): V.append((a_[0]+w*math.cos(j*TAU/n),a_[1]+w*math.sin(j*TAU/n),a_[2]))
            for i in range(len(p)-1):
                for j in range(n): F.append((b+i*n+j,b+i*n+(j+1)%n,b+(i+1)*n+(j+1)%n,b+(i+1)*n+j))
        for i in range(34):
            x0,y0=r.uniform(-.30,.30,2); H_=r.uniform(.62,.92); de=np.array([.16+r.normal(0,.05),r.normal(0,.05)]); P_=[(x0+de[0]*u*u,y0+de[1]*u*u,H_*u) for u in (0,.4,.75,1)]; tube(P_,(.0045,.004,.0035,.003))
            e0=np.array(P_[-1]); dr=np.array([de[0]*2.2,de[1]*2,.10+0*H_]); dr=dr/np.linalg.norm(dr)*r.uniform(.09,.125); tube([e0+dr*u for u in (0,.12,.5,.85,1)],(.003,.0105,.0125,.008,.001),5)
            for u in np.linspace(.1,.95,8):
                b=len(V); p=e0+dr*u; o_=r.normal(0,.022,3)+dr*.9; V+=[tuple(p+[.0015,0,0]),tuple(p-[.0015,0,0]),tuple(p+o_)]; F.append((b,b+1,b+2,b+2))
        F=[q if q[2]!=q[3] else (q[0],q[1],q[2],q[2]) for q in F]; me=bpy.data.meshes.new('b%d'%k); me.from_pydata(V,[],[q if q[2]!=q[3] else q[:3] for q in F]); me.materials.append(bl.m); T+=[me.copy() for _ in range(12)]
    C=np.array((5.7,-4.6)); n=0
    for d0,d1,p in ((0,14,.27),(14,34,.42),(34,75,.85),(75,170,1.9)):
        g=np.arange(-d1,d1,p); GX,GY=np.meshgrid(g,g); q=np.stack([GX.ravel(),GY.ravel()],-1)+r.uniform(-p/2,p/2,(GX.size,2)); d=np.hypot(*q.T); q=q[(d>=d0)&(d<d1)]+C; dv=np.array([-5.7,4.9])/np.hypot(5.7,4.9); e=q-C; q=q[(e@dv)>np.hypot(*e.T)*.70]
        for x_,y_ in q:
            if abs(x_)<2.65 and abs(y_)<1.35 or np.hypot(x_-C[0]+.4,y_-C[1])<.95: continue
            o=bpy.data.objects.new('b',T[int(r.integers(6))*12+int(((x_*.30+y_*.18)/TAU)%1*12)%12]); s.collection.objects.link(o); k=(1 if d0<30 else p/.5)*r.uniform(.85,1.12); o.location=(x_,y_,f(x_,y_)); o.scale=(k,k,r.uniform(.85,1.1)*(.86+.12*math.sin(x_/3.1+y_/4.7))); o.rotation_euler=(0,0,r.normal(0,.5)); n+=1; (CHEMIN.append(o) if abs(y_)<1.42 and -6.6<x_<0 else COULOIR.append(o) if abs(y_-C[1])<1.3 and C[0]-4.8<x_<C[0]+1.5 else None)
    print('touffes',n); brume([bl.m,te],su,(.50,.34,.26),(1.5,.85,.40),.0055); poudre(420,((-7,-6,-.8),(6,8,4)),.010,(1,.78,.42),6,4); P.location=(0,0,.10)
    area('fill',(5.5,-6,3.5),(0,0,.6),2.5,620,(1,.86,.72)); cam((5.2,-4.7,.02),(.35,.15,.86),1.42,(1.9,-.5,1.0),1.8,.03)
PLANS=dict(dessus='ferme',ble='ferme',boule='ferme',salle='ferme',sel='ferme',oeil='ferme',route='ferme',tunnel='ferme',sommet='ferme',tempete='ferme',ecran='ferme',jambons='ferme',repas='ferme',eclate='coupe',coupe='coupe',gobelin='coupe',orbite='ferme',pack='ferme')
if __name__=='__main__':
    import time; n,w,h,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; t=time.time()
    s,P=ouvrir(PLANS[n],w,h,spp,transp=n=='orbite'); s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('TH','2')); M=matieres(); bouts(P,M); globals()['p_'+n](s,P,M); t1=time.time(); tir(os.path.abspath(out)); print('FAIT',n,'construction %.0f s, rendu %.0f s'%(t1-t,time.time()-t1))
    c=s.camera; np.savetxt(out+'.cam',list(c.location)+list(c.rotation_quaternion)+[c.data.lens/12])
