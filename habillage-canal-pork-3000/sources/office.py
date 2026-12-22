"""Outro : le bureau de demonstration de Porkonia 3000. L'image projetee est posee apres (calque 'ecran'), avec deux groupes de lumieres :
 S = lumiere renvoyee par l'ecran, P = projecteur + piece. t en secondes depuis le debut du recul."""
import sys
from lib import *
import tunnel
from PIL import Image,ImageDraw,ImageFont
B='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
SW,SH=2.6,1.95; SZ=1.62; SY=6.0       # ecran 4:3 : largeur, hauteur, centre, profondeur (camera regarde vers +y)
F0=2.4
def tex():
    r=np.random.default_rng(3)
    im=Image.new('RGB',(900,1270),(238,231,214)); d=ImageDraw.Draw(im); d.rectangle((0,0,900,820),fill=(96,14,30))
    f=lambda s:ImageFont.truetype(B,s)
    d.ellipse((190,130,710,650),fill=(236,190,176)); d.ellipse((330,300,440,500),fill=(96,14,30)); d.ellipse((460,300,570,500),fill=(96,14,30))
    d.text((450,890),'PORKONIA 3000',font=f(98),fill=(96,14,30),anchor='mm'); d.text((450,1010),"C'est bon,",font=f(66),fill=(40,30,30),anchor='mm'); d.text((450,1090),"on est dans le futur.",font=f(66),fill=(40,30,30),anchor='mm'); d.text((450,1195),'Ministère du Porc · Bureau de démonstration',font=f(27),fill=(110,90,80),anchor='mm'); im.save(D+'aff.png')
    im=Image.new('RGB',(900,620),(250,250,246)); d=ImageDraw.Draw(im); d.text((450,130),'FUTUR EN COURS',font=f(82),fill=(20,20,30),anchor='mm'); d.text((450,270),'NE PAS DÉBRANCHER',font=f(76),fill=(190,16,24),anchor='mm'); d.text((450,400),'merci',font=f(58),fill=(20,20,30),anchor='mm'); d.text((450,520),'(la cafetière est sur la même prise)',font=f(40),fill=(60,60,70),anchor='mm'); im.save(D+'note.png')
    im=Image.new('L',(1024,1024),200); a=np.array(im).astype(np.float32); a+=np.random.default_rng(1).normal(0,20,a.shape); 
    import cv2; a=cv2.GaussianBlur(a,(0,0),1.2); m=np.random.default_rng(2).random(a.shape)>.9975; a-=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)*1900; cv2.imwrite(D+'dalle.png',np.clip(a,0,255).astype(np.uint8))
def imgmat(nm,file,rough=.5,sc=None,**k):
    m=N(nm); im=m.img(file,noncolor=False); m.bsdf(base=im.outputs[0],rough=rough,**k); return m.m
def quad(nm,c,w,h,mat,ry=0,rx=math.pi/2,rz=0):
    o=meshvf(nm,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],mat,smooth=False,uv=[(0,0),(1,0),(1,1),(0,1)]); o.location=c; o.rotation_euler=(rx,ry,rz); return o
def chair(i,p,rz,mat,met,tilt=0):
    e=bpy.data.objects.new('ch%d'%i,None); bpy.context.scene.collection.objects.link(e); n=14
    u=np.linspace(-1,1,n); s=np.linspace(0,1,22); V_=[]
    for q in s:
        if q<.5: y=-.21+.42*(q/.5); z=.44+.018*math.cos(q/.5*math.pi)-.0; w=.21
        else: k=(q-.5)/.5; y=.21+.03+.10*k-.03*math.cos(k*math.pi/2); z=.44+.40*k+.02; w=.21-.03*k
        for a in u: V_.append((a*w,y+(-.035*a*a if q>.55 else 0),z+(.022*a*a if q<=.5 else 0)))
    F_=[(a*n+b,a*n+b+1,(a+1)*n+b+1,(a+1)*n+b) for a in range(21) for b in range(n-1)]
    o=meshvf('coq%d'%i,V_,F_,mat); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.009; o.parent=e
    for sx in (-1,1): c=curve('pied%d%d'%(i,sx),[np.array([(sx*.19,-.22,0),(sx*.185,-.17,.42),(sx*.185,.17,.42),(sx*.19,.24,0)])],met,.0105,res=2); c.parent=e
    e.location=p; e.rotation_euler=(tilt,0,rz); return e
def build():
    tex(); ob={}; r=np.random.default_rng(5)
    wall=N('mur'); nz=wall.n('ShaderNodeTexNoise',{'Scale':220.0,'Detail':3.0}); n2=wall.n('ShaderNodeTexNoise',{'Scale':1.3,'Detail':5.0}); tc=wall.n('ShaderNodeTexCoord')
    for q in (nz,n2): wall.t.links.new(tc.outputs['Object'],q.inputs['Vector'])
    bu=wall.n('ShaderNodeBump',{'Height':nz.outputs[0],'Distance':.004,'Strength':.5}); wall.bsdf(base=wall.mix(wall.math('MULTIPLY_ADD',n2.outputs[0],1.6,-.5,clamp=True),(.62,.57,.47),(.50,.45,.36)),rough=.75,normal=bu.outputs[0]); wall=wall.m
    lino=N('lino'); br=lino.n('ShaderNodeTexChecker',{'Scale':2.2}); tc=lino.n('ShaderNodeTexCoord'); lino.t.links.new(tc.outputs['Object'],br.inputs['Vector']); lino.set(br.inputs['Color1'],(.20,.19,.175)); lino.set(br.inputs['Color2'],(.155,.045,.05)); nz=lino.n('ShaderNodeTexNoise',{'Scale':5.0,'Detail':7.0}); lino.t.links.new(tc.outputs['Object'],nz.inputs['Vector']); lino.bsdf(base=br.outputs[0],rough=lino.math('MULTIPLY_ADD',nz.outputs[0],.45,.04),coat=.12); lino=lino.m
    quad('sol',(0,2,0),9,12,lino,rx=0); quad('fond',(0,6.55,1.5),9,3.2,wall); 
    for s in (-1,1): quad('mur%d'%s,(s*3.55,2,1.5),12,3.2,wall,rz=-s*math.pi/2)
    dal=N('dalle'); tc=dal.n('ShaderNodeTexCoord'); mp=dal.n('ShaderNodeMapping',{'Vector':tc.outputs['Object'],'Scale':(1.6,1.6,1)}); im=dal.img('dalle.png',mp.outputs[0],noncolor=False); dal.bsdf(base=im.outputs[0],rough=.9); quad('plaf',(0,2,2.95),9,12,dal.m,rx=math.pi)
    grid=simple('grille',base=(.7,.7,.68),rough=.5)
    for x in np.arange(-3.6,3.7,.6): cube('gx%.1f'%x,(x,2,2.945),(.024,12,.014),grid)
    for y in np.arange(-3.4,7,.6): cube('gy%.1f'%y,(0,y,2.945),(9,.024,.014),grid)
    st=N('tache'); quad('fluo',(1.2,3.2,2.94),1.18,.58,simple('fluo',base=(.75,.76,.74),rough=.3,coat=.5),rx=math.pi)
    alu=simple('alu',base=(.62,.63,.65),metal=1.0,rough=.32); noir=simple('plno',base=(.02,.02,.022),rough=.42); beige=N('beige'); nz=beige.n('ShaderNodeTexNoise',{'Scale':300.0}); bb=beige.n('ShaderNodeBump',{'Height':nz.outputs[0],'Distance':.0012,'Strength':.5}); beige.bsdf(base=(.52,.47,.37),rough=.45,normal=bb.outputs[0]); beige=beige.m
    bois=simple('bois',base=(.30,.19,.10),rough=.42,coat=.25); org=simple('orange',base=(.60,.135,.03),rough=.34,coat=.2); met=simple('metn',base=(.05,.05,.055),rough=.4,metal=.8)
    # ecran sur trepied : la surface est noire ici (image posee ensuite), une lumiere en grille devant l'eclaire la piece
    ecr=N('toile'); ho=ecr.n('ShaderNodeHoldout'); ecr.t.links.new(ho.outputs[0],ecr.out.inputs[0]); ecr=ecr.m; quad('toile',(0,SY,SZ),SW,SH,ecr)
    bord=simple('bord',base=(.012,.012,.012),rough=.8); quad('bord',(0,SY+.004,SZ),SW+.10,SH+.10,bord)
    cyl('carter',(0,SY+.03,SZ+SH/2+.085),.052,SW+.24,alu,(0,math.pi/2,0)); cube('barre',(0,SY+.01,SZ-SH/2-.065),(SW+.12,.03,.035),alu,.006)
    cyl('matE',(0,SY+.09,1.35),.016,2.65,alu); 
    for a in (-.5,2.6,4.2): curve('trE%.1f'%a,[np.array([(0,SY+.09,.52),(.55*math.cos(a),SY+.09+.42*math.sin(a),.01)])],alu,.013,res=2)
    l=bpy.data.lights.new('ecranL','AREA'); l.shape='RECTANGLE'; l.size=SW; l.size_y=SH; l.energy=26; l.color=(1,1,1); q=obj('ecranL',l); q.location=(0,SY-.012,SZ); q.rotation_euler=(-math.pi/2,0,0); q.visible_camera=False; q.lightgroup='S'
    # table roulante + retroprojecteur
    PX,PY=.72,2.35; TZ=.78
    cube('plateau',(PX,PY,TZ-.015),(.74,.58,.03),bois,.006); cube('plateau2',(PX,PY,.28),(.70,.54,.022),bois,.004)
    for sx in (-1,1):
        for sy in (-1,1): cyl('pt%d%d'%(sx,sy),(PX+sx*.33,PY+sy*.25,.41),.013,.74,met); cyl('ro%d%d'%(sx,sy),(PX+sx*.33,PY+sy*.25,.03),.03,.022,noir,(0,math.pi/2,0))
    cube('corps',(PX,PY,TZ+.135),(.36,.38,.27),beige,.018); cube('cadreV',(PX,PY,TZ+.276),(.33,.33,.012),noir,.004)
    vit=emit('vitre',(1,.95,.86),7); vit_o=quad('vitre',(PX,PY,TZ+.2835),.285,.285,vit,rx=0); vit_o.lightgroup='P'
    for i in range(9): cube('ouie%d'%i,(PX-.13+i*.0325,PY-.191,TZ+.13),(.017,.006,.13),noir)
    for i in range(9): cube('ouies%d'%i,(PX-.181,PY-.13+i*.0325,TZ+.13),(.006,.017,.13),noir)
    lf=bpy.data.lights.new('fuite','AREA'); lf.size=.2; lf.energy=1.1; lf.color=(1,.62,.28); q=obj('fuite',lf); q.location=(PX,PY-.21,TZ+.13); q.rotation_euler=(-math.pi/2,0,0); q.visible_camera=False; q.lightgroup='P'; ob['fuite']=lf
    cube('inter',(PX+.12,PY-.192,TZ+.225),(.035,.012,.02),emit('interl',(1,.10,.03),5),.002).lightgroup='P'
    cyl('bras',(PX+.205,PY+.10,TZ+.44),.013,.66,alu); cube('tete',(PX+.12,PY+.10,TZ+.70),(.20,.05,.035),noir,.006)
    cyl('lens',(PX,PY,TZ+.68),.058,.07,noir); lathe('len2',[(0,.0),(.04,0),(.046,-.008)],emit('lenl',(1,.95,.85),9),48,(PX,PY,TZ+.642)).lightgroup='P'
    mir=cube('miroir',(PX,PY+.02,TZ+.80),(.13,.012,.15),noir,.004,(-.72,0,0)); q=quad('mirf',(PX,PY+.028,TZ+.806),.115,.13,emit('mirl',(1,.95,.88),6),rx=math.pi/2-.72+math.pi); q.lightgroup='P'
    lz=bpy.data.lights.new('halo','POINT'); lz.energy=2.2; lz.shadow_soft_size=.10; lz.color=(1,.9,.74); q=obj('halo',lz); q.location=(PX,PY,TZ+.46); q.lightgroup='P'; ob['halo']=lz
    # note scotchee
    quad('note',(PX-.02,PY-.300,TZ-.185),.50,.345,imgmat('note','note.png',.6)); 
    # maquette du vaisseau (carton, papier alu), pendue par des fils a une potence
    MX,MY,MZ=-1.18,2.75,1.50; k=.105
    d=np.load('head.npz'); s_=np.load('snout.npz'); card=N('carton'); nz=card.n('ShaderNodeTexNoise',{'Scale':3.0,'Detail':8.0}); tc=card.n('ShaderNodeTexCoord'); card.t.links.new(tc.outputs['Object'],nz.inputs['Vector']); bb=card.n('ShaderNodeBump',{'Height':nz.outputs[0],'Distance':.10,'Strength':.7}); card.bsdf(base=(.58,.54,.47),rough=.68,normal=bb.outputs[0])
    foil=N('papalu'); vz=foil.n('ShaderNodeTexVoronoi',{'Scale':5.0},distance='CHEBYCHEV'); tc=foil.n('ShaderNodeTexCoord'); foil.t.links.new(tc.outputs['Object'],vz.inputs['Vector']); bb=foil.n('ShaderNodeBump',{'Height':vz.outputs[0],'Distance':.12,'Strength':1.0}); foil.bsdf(base=(.80,.80,.82),metal=1.0,rough=.24,normal=bb.outputs[0])
    M=bpy.data.objects.new('maq',None); bpy.context.scene.collection.objects.link(M); M.location=(MX,MY,MZ); M.scale=(k,)*3; M.rotation_euler=(0,0,.42); ob['maq']=M
    st_=3; o=meshvf('mt',d['v'],d['f'][:,::-1],card.m); o.parent=M; o=meshvf('ms',s_['v'],s_['f'][:,::-1],simple('rosep',base=(.62,.30,.28),rough=.6)); o.parent=M
    n=240; th=np.arange(n)*2*np.pi/n; w=np.abs(((th/(2*np.pi)*8+.5)%1)*2-1); top=.35+.7*(1-w); V_=np.concatenate([np.stack([1.17*np.sin(th),-np.cos(th),np.zeros(n)],1),np.stack([1.25*np.sin(th),-1.07*np.cos(th),top],1)])
    o=meshvf('mc',V_,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],foil.m,smooth=False); o.location=(0,.05,2.0); o.parent=M; o.modifiers.new('s','SOLIDIFY').thickness=.03
    for s in (-1,1):
        e=ball('bo%d'%s,simple('bouton',base=(.02,.02,.02),rough=.2,coat=1.0)); e.scale=(.36,.12,.36); e.location=(s*.92,-1.52,1.02); e.parent=M
        curve('fil%d'%s,[np.array([(MX+s*.1,MY,MZ+.2),(MX+s*.03,MY,2.94)])],simple('fil',base=(.5,.5,.5),rough=.3),.0012,res=1)
    # table basse sous la maquette avec planete en polystyrene
    cube('tab',(-1.45,3.05,.735),(1.15,.62,.03),simple('formica',base=(.55,.52,.46),rough=.35,coat=.2),.005)
    for sx in (-1,1):
        for sy in (-1,1): cyl('tp%d%d'%(sx,sy),(-1.45+sx*.52,3.05+sy*.26,.36),.014,.72,met)
    pl=N('poly'); vz=pl.n('ShaderNodeTexVoronoi',{'Scale':30.0}); tc=pl.n('ShaderNodeTexCoord'); pl.t.links.new(tc.outputs['Object'],vz.inputs['Vector']); nn=pl.n('ShaderNodeTexNoise',{'Scale':2.4,'Detail':5.0}); pl.t.links.new(tc.outputs['Object'],nn.inputs['Vector']); bb=pl.n('ShaderNodeBump',{'Height':vz.outputs[0],'Distance':.03,'Strength':.6}); pl.bsdf(base=pl.mix(pl.math('GREATER_THAN',nn.outputs[0],.52),(.05,.12,.32),(.10,.24,.07)),rough=.6,normal=bb.outputs[0])
    b=ball('planete',pl.m); b.scale=(.15,)*3; b.location=(-1.72,2.98,.90); cyl('mug',(-1.10,2.92,.80),.04,.095,simple('mug',base=(.45,.02,.05),rough=.2,coat=.6))
    # chaises
    P=[(-1.32,1.62,.10),(-.62,1.55,-.07),(1.72,1.75,-.22),(2.55,3.4,-1.0)]
    for i,(x,y,a) in enumerate(P): chair(i,(x,y,0),a+math.pi,org,met)
    for j in range(5): chair(20+j,(-2.95,4.9,.075*j),.5+.02*j,org,met)
    # affiche, prise, rallonge
    quad('affiche',(2.55,6.54,1.72),.80,1.13,imgmat('affiche','aff.png',.35,coat=.4)); quad('affiche2',(-2.62,6.54,1.72),.80,1.13,bpy.data.materials['affiche'])
    pr=simple('prise',base=(.72,.70,.64),rough=.3,coat=.3); cube('prise',(1.62,6.535,.30),(.085,.02,.085),pr,.006); cube('fiche',(1.62,6.50,.30),(.045,.06,.045),noir,.008)
    pts=np.array([(PX+.10,PY+.19,TZ+.06),(PX+.12,PY+.36,.62),(PX+.15,PY+.52,.08),(PX+.5,PY+.9,.012),(PX+.2,PY+1.6,.012),(PX+.9,PY+2.2,.012),(PX+1.2,PY+3.2,.012),(1.75,6.2,.03),(1.63,6.44,.18),(1.62,6.47,.30)])
    from scipy.interpolate import make_interp_spline; tt=np.linspace(0,1,len(pts)); cur=make_interp_spline(tt,pts,k=2)(np.linspace(0,1,220)); cur[:,2]=np.maximum(cur[:,2],.011); curve('cable',[cur],simple('cable',base=(.55,.50,.42),rough=.4),.0085,res=3)
    # plante fatiguee
    lathe('pot',[(0,0),(.11,0),(.15,.26),(.14,.26),(.13,.22),(0,.22)],simple('pot',base=(.35,.13,.07),rough=.7),40,(2.75,5.6,0)); fe=simple('feuille',base=(.09,.13,.03),rough=.45,sheen=.2)
    for i in range(22):
        a=r.uniform(0,2*np.pi); L=r.uniform(.35,.75); h=np.linspace(0,1,12); c=np.stack([L*h*np.cos(a)*.8,L*h*np.sin(a)*.8,.22+L*1.25*h-1.15*L*h**2.4],1); s=np.array([-np.sin(a),np.cos(a),0]); wd=.028*np.sin(np.pi*np.clip(h*.92+.06,0,1))[:,None]; V_=np.concatenate([c-s*wd,c+s*wd]); o=meshvf('fe%d'%i,V_,[(j,j+1,12+j+1,12+j) for j in range(11)],fe); o.location=(2.75,5.6,0)
    # bloc de secours + veilleuse
    ex=Image.new('RGB',(520,220),(8,120,58)); d_=ImageDraw.Draw(ex); d_.text((260,110),'SORTIE',font=ImageFont.truetype(B,112),fill=(240,255,244),anchor='mm'); ex.save(D+'sortie.png')
    m=N('bloc'); im=m.img('sortie.png',noncolor=False); e=m.n('ShaderNodeEmission',{'Color':im.outputs[0],'Strength':1.6}); m.t.links.new(e.outputs[0],m.out.inputs[0]); cube('blocb',(-3.50,5.3,2.42),(.07,.46,.21),pr,.01); q=quad('bloc',(-3.46,5.3,2.42),.42,.178,m.m,rz=math.pi/2); q.lightgroup='A'
    area('vert',(-3.36,5.3,2.38),(-1.4,4.6,.8),.35,3.5,(.25,1,.55)).lightgroup='A'
    area('lune',(3.3,.2,2.3),(-1.2,3.2,.2),.8,20,(.42,.58,1.0),sizey=1.0).lightgroup='A'
    area('couloir',(3.45,4.6,1.5),(1.9,6.5,1.5),.5,3.2,(1,.72,.42),sizey=1.8).lightgroup='A'
    area('notel',(PX-.3,PY-1.0,TZ+.35),(PX,PY-.3,TZ-.18),.3,1.5,(1,.86,.66)).lightgroup='P'
    n_=bpy.context.scene.world.node_tree.nodes; n_.clear()
    return ob
def pose(ob,cam,t):
    """t=0 : l'image projetee remplit exactement le cadre ; puis recul"""
    d0=SH/2*F0; k=min(max(t/3.4,0),1); g=k*k*k*(k*(k*6-15)+10); g=.35*sm(0,1,k)+.65*g
    d=d0+(5.65-d0)*g; x=mixf(0,-.32,sm(.15,1,k)); z=mixf(SZ,1.52,sm(.1,1,k)); 
    look(cam,(x,SY-d,z),(mixf(0,.10,sm(.2,1,k)),SY,mixf(SZ,1.36,sm(.1,1,k))),0); cam.data.lens=12*mixf(F0,1.62,sm(.2,1,k))
    ob['maq'].rotation_euler=(0,.02*math.sin(t*1.1),.42+.10*math.sin(t*.7))
def ex(cam):
    s=bpy.context.scene; vl=s.view_layers[0]; vl.name='V'
    for n in 'SPA': g=vl.lightgroups.add(); g.name=n
    vl.cycles.denoising_store_passes=True; s.render.film_transparent=True; s.cycles.use_denoising=False
    if hasattr(s.render.image_settings,'media_type'): s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
if __name__=='__main__': tunnel.run(build,pose,ex,motion=False,bounces=(6,4,3,2))
