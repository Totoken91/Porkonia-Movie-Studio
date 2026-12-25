"""Plan 2 : la traversee. t de 1.9 a 4.5 s."""
import sys
from lib import *
import ship, cv2
from PIL import Image,ImageDraw,ImageFont
T0,T1=1.9,4.5
RX,RZ=3.5,5.5; LEN=130.0; PITCH=6.0
def sign():
    im=Image.new('RGB',(1600,760),(18,52,140)); d=ImageDraw.Draw(im); B='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    d.rounded_rectangle((22,22,1578,738),50,outline=(245,245,240),width=16)
    d.text((110,70),'FUTUR',font=ImageFont.truetype(B,250),fill=(245,245,240)); d.text((110,415),'Toutes directions',font=ImageFont.truetype(B,125),fill=(245,245,240)); 
    d.text((110,575),'(sauf passé)',font=ImageFont.truetype(B,78),fill=(245,245,240))
    x=1370; d.polygon([(x,90),(x+110,240),(x+42,240),(x+42,640),(x-42,640),(x-42,240),(x-110,240)],fill=(245,245,240)); im.save(D+'sign.png')
def pos(t):
    u=(t-T0)/(T1-T0); return LEN*(.11*u+.89*u**2.7)-0
def build():
    ob={}
    n=160; a=np.arange(n+1)*2*np.pi/n; ys=np.linspace(-6,LEN+2,60)
    # paroi en coordonnees miroir (u=|angle|)
    V_=np.stack([np.tile(RX*np.sin(a),(len(ys),1)),np.repeat(ys[:,None],n+1,1),np.tile(RZ*np.cos(a),(len(ys),1))],-1).reshape(-1,3); m=n+1
    F_=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(ys)-1) for j in range(n)]
    uv=np.stack([np.tile(np.minimum(a,2*np.pi-a)/np.pi,(len(ys),1)),np.repeat(ys[:,None]/48,m,1)],-1).reshape(-1,2)
    wall=ship.hull('paroi','g_tun.png',(.20,.215,.245),.10,1,9); w=meshvf('paroi',V_,F_,wall,uv=uv); w['win']=1.0
    gold=simple('or',base=(1.0,.60,.20),metal=1.0,rough=.17); dk=simple('graph',base=(.045,.04,.045),rough=.32,metal=.7,coat=.3); iv=simple('iv',base=(.72,.66,.58),rough=.3,coat=.4)
    E=lambda k,y: [ship.ell(0,0,RX*k,RZ*k,y,96)]
    N_=int(LEN/PITCH)+1
    for i in range(N_):
        y=i*PITCH
        curve('arc%d'%i,E(.97,y),dk,.26,True,res=2); curve('arcb%d'%i,E(.905,y),gold,.055,True,res=2)
        m=emit('anneau%d'%i,(1,.27,.16),6.0); curve('neon%d'%i,E(.90,y+PITCH*.5),m,.085,True,res=2); ob.setdefault('neon',[]).append((y+PITCH*.5,[q for q in m.node_tree.nodes if q.type=='EMISSION'][0]))
        for k in range(12):                       # contreforts
            t=k*2*np.pi/12+.26; p=(RX*.93*np.sin(t),y,RZ*.93*np.cos(t)); c=cube('cf%d_%d'%(i,k),p,(.42,1.25,.42),iv if (k+i)%3 else gold,.05,(0,math.atan2(np.sin(t)*RZ,np.cos(t)*RX),0),2)
    # longerons lumineux
    ln=emit('rail',(.62,.80,1.0),6.0)
    for t in (.62,-.62,math.pi-.55,-(math.pi-.55)): curve('rail%.1f'%t,[np.array([(RX*.955*np.sin(t),yy,RZ*.955*np.cos(t)) for yy in (-6,LEN)])],ln,.045,res=2)
    r=np.random.default_rng(2)
    for i in range(16): 
        t=r.uniform(0,2*np.pi); curve('tuyau%d'%i,[np.array([(RX*r.uniform(.925,.95)*np.sin(t),yy,RZ*.94*np.cos(t)) for yy in (-6,LEN)])],r.choice([0,1]) and gold or dk,r.uniform(.03,.10),res=2)
    # portes de cloison : deux demi-disques a denture qui s'ecartent
    ob['iris']=[]; ph=ship.hull('porte','g_flat.png',(.66,.62,.56),.05,2.2,7)
    ea=np.linspace(0,2*np.pi,97); from shapely.geometry import Polygon,box; from shapely.affinity import scale as sc_
    el=Polygon([(RX*1.0*math.cos(x),RZ*1.0*math.sin(x)) for x in ea])
    for g,(yg,ax) in enumerate(((40.0,0),(80.0,1))):
        cut=[(-20,-20),(0,-20),(0,-2.6),(1.0,-1.9),(1.0,1.9),(0,2.6),(0,20),(-20,20)]
        if ax: cut=[(-20,-20),(-20,0),(-1.7,0),(-1.1,.9),(1.1,.9),(1.7,0),(20,0),(20,-20)]
        A=el.intersection(Polygon(cut)); B_=el.difference(Polygon(cut))
        for k,(P,sg) in enumerate(((A,-1),(B_,1))):
            pts=np.array(P.exterior.coords)[:-1]; e=bpy.data.objects.new('pv%d_%d'%(g,k),None); bpy.context.scene.collection.objects.link(e); e.location=(0,yg,0)
            m=len(pts); v=np.concatenate([np.stack([pts[:,0],np.full(m,yy),pts[:,1]],1) for yy in (-.3,.3)]); me=bpy.data.meshes.new('p'); me.from_pydata(v.tolist(),[],[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)]); ul=me.uv_layers.new(name='UVMap')
            for l in me.loops: q=v[l.vertex_index]; ul.data[l.index].uv=(q[0]/14+.5,q[2]/14+.5)
            o=obj('porte%d%d'%(g,k),me,ph); o['win']=1.0; o.parent=e
            seam=[p for p in cut if abs(p[0])<19 and abs(p[1])<19]; 
            ext=[(0,-5.4)]+seam+[(0,5.4)] if not ax else [(-3.4,0)]+seam+[(3.4,0)]
            c=curve('joint%d%d'%(g,k),[np.array([(p[0]+(0 if ax else sg*.07),-.34,p[1]+(-sg*.0+(.07*sg if ax else 0))) for p in ext])],emit('jt%d%d'%(g,k),(1,.55,.30),10),.05,res=2); c.parent=e
            for zz in (.55,.8): 
                c=curve('nerv%d%d%.1f'%(g,k,zz),[np.stack([pts[:,0],np.full(m,-.32),pts[:,1]],1)*[zz,1,zz]+[(sg*.5*(1-zz)*2 if not ax else 0),0,(sg*(1-zz)*2 if ax else 0)]],gold,.05,True,res=2); c.parent=e
            ob['iris'].append((e,ax,sg,yg))
    # panneau de direction
    sign(); m=N('panneau'); im=m.img('sign.png',noncolor=False); m.bsdf(base=im.outputs[0],rough=.35,emi=im.outputs[0],emis=1.1)
    ys_=15.5; meshvf('panneau',[(-1.75,ys_,.9),(1.75,ys_,.9),(1.75,ys_,2.56),(-1.75,ys_,2.56)],[(0,1,2,3)],m.m,smooth=False,uv=[(0,0),(1,0),(1,1),(0,1)])
    cube('dos',(0,ys_+.09,1.73),(3.6,.14,1.76),dk,.03)
    for x in (-1.3,1.3): cyl('mat%d'%int(x*10),(x,ys_+.12,3.8),.05,2.6,gold,n=16)
    # sortie
    ex=emit('sortie',(1.0,.93,.86),16); lathe('sortie',[(0,0),(1,0)],ex,64,(0,LEN+1.5,0),(math.pi/2,0,0)).scale=(RX*1.1,RZ*1.1,1); ob['ex']=[q for q in ex.node_tree.nodes if q.type=='EMISSION'][0]
    w=bpy.context.scene.world.node_tree; w.nodes['Background'].inputs[0].default_value=(.02,.012,.012,1) if 'Background' in w.nodes else (0,0,0,1)
    return ob
def pose(ob,cam,t):
    y=pos(t); u=(t-T0)/(T1-T0)
    look(cam,(.55*math.sin(u*4.2+.5)*(1-u*.8),y,-.5+.6*math.sin(u*3.1)*(1-u)),(.0,y+9,.15+.5*(1-u)),.10*math.sin(u*5)+.35*sm(.35,1,u)*math.sin(u*3.0)); cam.data.lens=12*mixf(1.55,.82,u**1.6)
    cam.data.shift_x=0
    for e,ax,sg,yg in ob['iris']:
        ty=T0+(T1-T0)*float(np.interp(yg,[pos(T0+(T1-T0)*i/200) for i in range(201)],[i/200 for i in range(201)])); o=sm(ty-.52,ty-.10,t)**1.3*(6.4 if ax else 4.6); e.location=(0 if ax else sg*o,yg,sg*o if ax else 0)
    for yy,nd in ob['neon']:
        d=yy-y; nd.inputs[1].default_value=2.4+9*math.exp(-((d-16-10*math.sin(t*9))/7)**2)
    ob['ex'].inputs[1].default_value=mixf(5,30,sm(.55,1,u))
def camj(cam): return [list(cam.location),list(cam.rotation_quaternion),cam.data.lens/12]
def run(build,pose,extra=None,**kw):
    import json,time
    out,W,H,spp,f0,f1=sys.argv[1],*map(int,sys.argv[2:7]); st=int(sys.argv[7]) if len(sys.argv)>7 and sys.argv[7][0]!='-' else 1
    s=reset(W,H,spp,**kw); s.render.image_settings.color_mode='RGBA'; ob=build(); cam=camera(1.0); 
    if extra: extra(cam)
    def upd(sc,dg=None): pose(ob,cam,sc.frame_current/25+sc.frame_subframe/25)
    bpy.app.handlers.frame_change_pre.append(upd); J={}
    for f in range(f0,f1,st):
        p=f'{out}{f:04d}.exr'; t=time.time(); s.frame_set(f); J[f]=camj(cam)
        if not os.path.exists(p): s.render.filepath=p; bpy.ops.render.render(write_still=True); print('F',f,round(time.time()-t,1),flush=True)
    json.dump(J,open(out+'cam%d.json'%f0,'w'))
def xx(cam):
    c=bpy.context.scene.cycles; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2
if __name__=='__main__': run(build,pose,xx)
