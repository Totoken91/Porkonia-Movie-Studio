"""Le guichet zéro dans Blender. Variables : SORTIE, ECH (échantillons), MODE=image|indices, BLEND=chemin à enregistrer."""
import bpy,sys,os,math,json,numpy as np
sys.path.insert(0,'.');os.chdir('.')
from surfaces import *
import objets
E_=os.environ.get;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def noeuds(m): m.use_nodes=True;t=m.node_tree;return t,t.nodes['Principled BSDF']
from scene_base import BASE
RUG=dict(mur=.72,plafond=.95,moquette=1.,plinthe=.5,embrasure=.6,comptoir=.32)
def matiere(n,q):
    m=bpy.data.materials.new(n);t,b=noeuds(m);N=t.nodes;L=t.links;ge=q['genre'];uv=N.new('ShaderNodeUVMap');b.inputs['Roughness'].default_value=RUG[ge];b.inputs['Specular IOR Level'].default_value=.3 if ge!='moquette' else .05
    f='tex/t_%s.png'%n;c=None
    rgb=N.new('ShaderNodeRGB');rgb.outputs[0].default_value=(*BASE[ge],1)
    if os.path.exists(f) and not E_('NU'):
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(f));i.image.colorspace_settings.name='Non-Color';i.extension='EXTEND';L.new(uv.outputs[0],i.inputs[0]);L.new(i.outputs[0],b.inputs['Base Color'])
    else: L.new(rgb.outputs[0],b.inputs['Base Color'])
    bu=N.new('ShaderNodeBump')
    if ge=='mur':
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath('tex/h_%s.png'%n));i.image.colorspace_settings.name='Non-Color';i.extension='EXTEND';L.new(uv.outputs[0],i.inputs[0]);bu.inputs['Distance'].default_value={'G':.0022,'D':.0022,'F':.0022,'L1':.0018}.get(n,.001);L.new(i.outputs[0],bu.inputs['Height'])
    else:
        g=N.new('ShaderNodeNewGeometry');z=N.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=dict(moquette=210,plafond=160,plinthe=90,embrasure=60,comptoir=70)[ge];z.inputs['Detail'].default_value=4;L.new(g.outputs['Position'],z.inputs['Vector']);bu.inputs['Distance'].default_value=dict(moquette=.006,plafond=.0012,plinthe=.0006,embrasure=.0006,comptoir=.0004)[ge];L.new(z.outputs[0],bu.inputs['Height'])
    L.new(bu.outputs[0],b.inputs['Normal']);return m
def maille(n,V,F_,UV,mat,i=0):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(map(float,v)) for v in V],[],F_)
    if UV is not None:
        l=me.uv_layers.new();a=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',a);l.data.foreach_set('uv',np.asarray(UV,np.float32)[a].ravel())
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.pass_index=i
    if mat:me.materials.append(mat)
    return o
def grilleF(a,b): return [(j*a+i,j*a+i+1,(j+1)*a+i+1,(j+1)*a+i) for j in range(b-1) for i in range(a-1)]
MAT={}
CH=bpy.data.materials.new('chant');noeuds(CH)[1].inputs['Base Color'].default_value=(.045,.03,.009,1)
for n,q in S.items():
    ge=q['genre'];m=MAT[n]=matiere(n,q)
    if n[:4] in('sol_','pla_') :
        a,b=(2,2) if n[0]=='s' else (int(q['L']/.25)+2,int(q['h']/.25)+2);s=np.linspace(0,q['L'],a);t=np.linspace(0,q['h'],b);X,Y=np.meshgrid(s,t);V=q['f'](X,Y).reshape(-1,3);f=grilleF(a,b);f=f if n[0]=='s' else [x[::-1] for x in f]
        o=maille(n,V,f,np.c_[X.ravel()/q['L'],Y.ravel()/q['h']],m,q['i'])
    elif n=='G':                       # le mur percé du guichet
        O=OUV;xs=[0,O['x0'],O['x0']+LO,q['L']] if O['x0']+LO<q['L'] else [0,O['x0'],q['L']-.3,q['L']];zs=[0,O['z0']-.03,O['z1'],q['h']]
        V=[q['a']+q['u']*x+Z3*z for z in zs for x in xs];maille(n,V,[f for k,f in enumerate(grilleF(4,4)) if k!=4],[(x/q['L'],z/q['h']) for z in zs for x in xs],m,q['i'])
    elif n in'DF':
        bord=dict(D=[(981.5,0),(981.6,149),(983.6,300),(984.9,717),(984.6,850),(983.9,1086)],F=[(66.7,0),(68.7,44),(73.3,155),(76.6,227),(80.6,537),(86.9,870),(90,1086)])[n];ps=[surp(x,y,q['a'],q['n']) for x,y in bord];ss=[float((p-q['a'])@q['u']) for p in ps];zs=[p[2] for p in ps];zs=[q['h']]+zs+[0.];ss=[ss[0]]+ss+[ss[-1]];o_=q['L'] if n=='D' else 0.
        P=[(x,z) for x,z in zip(ss,zs)]+[(o_,z) for z in zs];k=len(zs);maille(n,[q['a']+q['u']*x+Z3*z for x,z in P],[(i,i+1,k+i+1,k+i) for i in range(k-1)],[(x/q['L'],z/q['h']) for x,z in P],m,q['i'])
    else:
        V=np.concatenate([q['f'](np.array([0,q['L']]),z_) for z_ in(0.,q['h'])]);maille(n,V,[(0,1,3,2)],[(0,0),(1,0),(0,1),(1,1)],m,q['i'])
    if ge=='mur' and n not in('G','L2r','L2'):           # épaisseur de la cloison, côté caché
        e=.1 if n=='L2' else .26 if n in M else .1;A_=q['a'];B_=A_+q['u']*q['L'];nn=q['n'];z=Z3*q['h'];P=[A_,B_,B_+nn*e,A_+nn*e];P=P+[p+z for p in P];e_=dict(D=[(3,0,4,7)],F=[(1,2,6,5)]).get(n,[])
        fd=[(1,2,6,5),(2,3,7,6),(3,0,4,7)];fd=fd[1:] if n in('L2','F') else fd[:2] if n=='D' else fd
        w=MAT.setdefault('_cache',None) or bpy.data.materials.new('papier caché')
        if MAT['_cache'] is None: MAT['_cache']=w;t,b=noeuds(w);b.inputs['Base Color'].default_value=(*BASE['mur'],1)
        maille(n+'_dos',P,fd,None,w,q['i'] if n in'DF' else 0)
    if ge=='plinthe':                  # chant du dessus et bout
        A_=q['a'];B_=A_+q['u']*q['L'];nn=q['n'];z=Z3*q['h'];P=[A_+z,B_+z,B_+z+nn*.004,A_+z+nn*.004,B_,B_+nn*.27,B_+nn*.27+z];maille(n+'_chant',P,[(0,1,2,3),(4,5,6,1)],None,CH,94)

q=S['compF'];o=O3+E3*SC+N3*PC+Z3*ZC;d=-Z3*EC;P=[o,o+N3*(FC-PC),o+N3*(FC-PC)+d,o+d,o+d+E3*LO,o+d+E3*LO+N3*(FC-PC)];maille('comp_dos',P,[(0,1,2,3),(3,2,5,4)],[(.01,.5)]*6,MAT['compF'],q['i'])
# derrière le guichet, sous le comptoir, et dos du mur
w=MAT['_cache'];a=O3+N3*OUV['e']
maille('dosG',[a,a+E3*OUV['x0'],a+E3*OUV['x0']+Z3*2.6,a+Z3*2.6],[(0,1,2,3)],None,w)
# ossature du plafond
bar=bpy.data.materials.new('ossature');t,b=noeuds(bar);b.inputs['Base Color'].default_value=(.33,.28,.15,1);b.inputs['Roughness'].default_value=.5
def barre(pts,l=.022,e=.004):
    e=.004 if min(p[1] for p in pts)<4.5 else .0012;e=min(e,.002)
    c=[];[c.extend(np.linspace(p,q_,max(2,int(np.hypot(*(np.array(q_)-p))/.2)+1))[:-1]) for p,q_ in zip(np.array(pts[:-1]),np.array(pts[1:]))];c=np.array(c+[pts[-1]]);k=len(c);u=np.gradient(c,axis=0);u/=np.hypot(*u.T)[:,None];n=np.c_[-u[:,1],u[:,0]]*l/2;z=zplaf(c)[:,None]
    V=np.concatenate([np.c_[c-n,z+.001],np.c_[c-n,z-e],np.c_[c+n,z-e],np.c_[c+n,z+.001]]);f=[(a*k+i,(a+1)*k+i,(a+1)*k+i+1,a*k+i+1) for a in range(3) for i in range(k-1)];zo='a' if c[:,1].mean()<9.5 else 'b';b_=ZON[zo];q=S['pla_'+zo];maille('barre',V,f,np.c_[(V[:,0]-b_[0])/q['L'],(V[:,1]-b_[2])/q['h']],MAT['pla_'+zo],q['i'])
for p_ in json.load(open('barres.json')): barre(p_)
# pavés lumineux
def lueur(c,f):
    m=bpy.data.materials.new('lueur');t,b=noeuds(m);e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=f;t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);return m
LUM=(1,.97,.30)
JO=json.load(open('reglages.json')) if os.path.exists('reglages.json') else {}
GR_=E_('GROUPE','');g_=lambda k:(JO.get(k,1.) if not GR_ else float(GR_==k));FL=9.;lum=lueur(LUM,FL)
LEV=dict(N1=3.2,N2=1.9,N3=1.3,R1=1.,R2=1.1)
def lev(c):
    m=bpy.data.materials.new('lèvre');t,b=noeuds(m);e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);return m
LV=lev((.60,.66,.17))
for n,p in LAMPES.items():
    k=LEV.get(n,.8);bas={0,len(p)-1} if n!='R3' else {0,1,2};P2=[(x,y-(.72*k if i_ in bas else 0)) for i_,(x,y) in enumerate(p)];V=[plafond(*x)-Z3*.006 for x in P2];maille(n,V,[tuple(range(len(V)))],None,lueur(LUM,FL*g_('vus')*JO.get(n,1)),91)
    a_,b_=(P2[0],P2[-1]) if n!='R3' else (P2[0],P2[2]);Q_=[a_,b_,(b_[0]+k*.3,b_[1]+k*.85),(a_[0],a_[1]+k)];maille(n+'_levre',[plafond(*x)-Z3*.0055 for x in Q_],[(0,1,2,3)],None,LV,93)
def pave(n,x,y,f,l=1.3,h=.5,z=2.49): maille(n,[(x-l/2,y-h/2,z),(x-l/2,y+h/2,z),(x+l/2,y+h/2,z),(x+l/2,y-h/2,z)],[(0,1,2,3)],None,lueur(LUM,f*FL),92)
for n,(x,y,f) in {**dict(D1=(-1.9,.2,1),D2=(.9,.2,1),D3=(1.3,4.4,1),D4=(-1.2,-2.2,1),D5=(-4.4,.3,1),D6=(-7.6,1.,1),D7=(-9.5,4.4,1),D8=(-5.2,12.7,1),D9=(-14.5,15.7,1),DA=(-10.3,18.7,1),DB=(-22.3,36.5,3)),**JO.get('caches',{})}.items(): pave(n,x,y,f*g_(dict(D1='haut',D2='haut',D4='haut',D3='droite',D5='gauche',D6='gauche',D7='gauche',DA='l3',DB='l3').get(n,'loin')))
p=O3+E3*1.9+N3*.95;pave('GR',p[0],p[1],g_('guichet'),.9,.3,2.3)
# plafond de la petite pièce
def flash(n,p,f,t):
    l=bpy.data.lights.new(n,'AREA');l.shape='DISK';l.size=t;l.energy=f;l.color=(1,.97,.95);o=bpy.data.objects.new(n,l);o.location=p;sc.collection.objects.link(o);from mathutils import Vector;o.rotation_euler=Vector(R[2]).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
if g_('flash')>0: flash('flash',C+R[0]*.10-R[1]*.06,60*g_('flash'),.12)
if JO.get('rebond',0)>0 and not GR_:
    l=bpy.data.lights.new('rebond','AREA');l.shape='DISK';l.size=3.5;l.energy=JO['rebond'];l.color=(1,.93,.72);o=bpy.data.objects.new('rebond',l);o.location=(-1.9,3.6,.12);o.rotation_euler=(math.pi,0,0);sc.collection.objects.link(o);o.visible_camera=False;o.visible_glossy=False
o=maille('reflet',[(-.2,5.1,.85),(-.2,6.35,.85),(-.2,6.35,1.6),(-.2,5.1,1.6)],[(0,1,2,3)],None,lev(tuple(c*JO.get('reflet',5.) for c in(1,.9,.75))));o.visible_camera=False;o.visible_diffuse=False;o.visible_shadow=False
objets.poser(globals())
# monde, caméra
W=bpy.data.worlds.new('m');sc.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(*[c*g_('monde') for c in(.4,.385,.11)],1)
cd=bpy.data.cameras.new('c');ca=bpy.data.objects.new('c',cd);sc.collection.objects.link(ca);sc.camera=ca;cd.sensor_width=36;cd.lens=36*F/1448;cd.shift_x=-.5/1448;cd.shift_y=.5/1448;cd.clip_start=.02;cd.clip_end=300
from mathutils import Matrix
MM=np.eye(4);MM[:3,0]=R[0];MM[:3,1]=-R[1];MM[:3,2]=-R[2];MM[:3,3]=C;ca.matrix_world=Matrix(MM.tolist())
r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=1448,1086;r.resolution_percentage=int(E_('PC','100'));cy=sc.cycles;cy.device='CPU';cy.samples=int(E_('ECH','64'));cy.use_denoising=True;cy.max_bounces=10;cy.diffuse_bounces=8;cy.sample_clamp_indirect=6;cy.use_light_tree=True;cy.pixel_filter_type='BLACKMAN_HARRIS'
sc.view_settings.view_transform='Raw';r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='32';r.filepath=E_('SORTIE','./rendus/r.exr')
if E_('MODE')=='indices':
    m=bpy.data.materials.new('i');m.use_nodes=True;t=m.node_tree;e=t.nodes.new('ShaderNodeEmission');i=t.nodes.new('ShaderNodeObjectInfo');t.links.new(i.outputs['Object Index'],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);sc.view_layers[0].material_override=m;cy.samples=1;cy.use_denoising=False;cy.pixel_filter_type='BOX';cy.filter_width=.01
if E_('BLEND'): bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=E_('BLEND'),compress=True)
if E_('MODE')!='rien':
    bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(r.filepath);a=np.empty(i.size[0]*i.size[1]*4,np.float32);i.pixels.foreach_get(a);np.save(r.filepath[:-4]+'.npy',a.reshape(i.size[1],i.size[0],4)[::-1,:,:3])
