"""python3 film.py W H spp f0 f1 pas dossier  |  film.py W H spp img f1 f2 ... : les images du film (25 i/s, 38 s)"""
from salle import *
import time,json
from comp import rd,bloom,grade
FIN=950
def ea(x): return 1-(1-x)**3
def li(a,b,x): return min(max((x-a)/(b-a),0),1)
def verrou(t,t0,d=.55):
    """1 -> 0 : arrive et se verrouille a t0, petit rebond"""
    if t<t0: return (1-li(t0-d,t0,t))**1.0 if t>t0-d else 1.0
    return -.035*math.exp(-(t-t0)*12)*math.sin((t-t0)*40)
CUTS=(0,4.0,7.4,14.6,18.3,24.0,27.3,99)
def plan(t): return sum(t>=c for c in CUTS)-1
def confettis():
    r=np.random.default_rng(5); L=[]; mm=[simple('cf%d'%i,base=c,metal=me,rough=.22) for i,(c,me) in enumerate([((1,.62,.2),1),((.45,.01,.03),.3),((.8,.74,.64),.0)])]
    me=[]
    for m in mm:
        o=meshvf('cfm',[(-.5,0,-.3),(.5,0,-.3),(.5,.12,.3),(-.5,.12,.3)],np.array([(0,1,2,3)]),m,smooth=False); me.append(o.data); bpy.data.objects.remove(o)
    for i in range(420):
        o=bpy.data.objects.new('cf%d'%i,me[int(r.choice(3,p=[.7,.15,.15]))]); bpy.context.scene.collection.objects.link(o); k=r.uniform(.045,.10); o.scale=(k,k,k); L.append((o,np.array([r.uniform(-3.6,3.6),r.uniform(-5.5,5),r.uniform(3.4,15)]),r.uniform(.6,1.1),r.uniform(0,6.28,3),r.uniform(1.5,6,3)))
    return L
def pose(O,s,t):
    p=plan(math.floor(t*25+.5001)/25); M=O['M']; g=O['g']; cam=O['cam']; C=Vector((0,0,Z0)); u=max(t-CUTS[p],0)
    for e in g.values(): e.location=(0,0,0); e.rotation_euler=(0,0,0); e.scale=(1,1,1)
    M.location=C; M.rotation_euler=(0,0,0); ne=1.0; roll=0; key=330; bal=60; bx=0; foc=None; O['aucun'].location.y=.102; ex=1.0; conf=False
    if p==0:                      # macro rasante : la lumiere decouvre la gloire
        k=sm(0,4.2,t); a=mixf(-.95,.10,.5*k+.5*li(0,4,t)); q=C+Vector((math.sin(a)*1.0,-.02,math.cos(a)*1.0)); l=C+Vector((math.sin(a-.25)*1.18,-1.25+.25*k,math.cos(a-.25)*1.18+.10)); look(cam,l,q,-.35+.35*k); f=3.5; ap=2.0
        key=330*sm(.3,2.4,t)**2; bal=150*math.exp(-((t-1.5)/.9)**2)+20; bx=mixf(-2.2,2.2,li(.2,3.2,t)); ne=0; ex=sm(0,1.0,t)*.55+.45*sm(1,2.6,t)
    elif p==1:                    # la salle
        k=li(0,3.4,u); look(cam,(mixf(-1.9,-1.1,k),mixf(-11.0,-6.6,k),mixf(.7,1.5,k)),(0,0,mixf(3.75,3.45,k))); f=2.05; ap=5.6; ne=0; M.rotation_euler=(0,0,.25*math.sin(u*.8-.6))
    elif p==2:                    # l'assemblage, sur les mots
        k=li(0,7.2,u); an=mixf(-.95,-.16,sm(0,1,k)); d=mixf(5.4,4.5,k); look(cam,C+Vector((math.sin(an)*d,-math.cos(an)*d,mixf(.75,.05,k))),C+Vector((0,mixf(-.45,0,k),.03))); f=mixf(3.0,3.35,k); ap=5.0
        T=dict(etoile=11.35,rayons=8.0,anneau=9.05,coeur=9.05,gemmes=10.25,dos=8.0,tete=13.45,attache=8.0)
        for n,yy,ro in (('rayons',.0,0),('dos',.55,2.2),('anneau',-1.5,-1.8),('coeur',-1.1,1.5),('gemmes',-1.0,-2.6),('etoile',1.3,3.2),('tete',-3.4,0)):
            a=verrou(t,T[n],{'tete':1.0,'etoile':.8}.get(n,.62)); b=abs(a)**1.5*(1 if a>0 else -1); w=1-sm(7.4,T[n],t) if n!='tete' else b
            g[n].location=(0,yy*(b*.55+.45*w) if n!='tete' else -3.4*b,0.9*b if n=='tete' else 0); g[n].rotation_euler=(0,ro*(b*.5+.5*w),0) if n!='tete' else (-.9*b,0,0)
            if n=='gemmes': q=1+.55*max(b*.6+.4*w,0); g[n].scale=(q,1,q)
            if n=='etoile': q=1+.35*max(b*.6+.4*w,0); g[n].scale=(q,1,q)
            if n=='rayons': q=max(1-.55*(1-ea(li(7.4,8.0,t))),.4); g[n].scale=(q,1,q); g[n].rotation_euler=(0,-1.2*(1-ea(li(7.4,8.0,t))),0)
        on=t-13.45; ne=0 if on<0 else (1.0+1.6*math.exp(-on*5))*(0 if .06<on<.10 or .16<on<.19 else 1); bal=60+90*math.exp(-max(on,0)*3)*(on>0); bx=1.2*math.sin(t*.9)
    elif p==3:                    # le nom
        k=li(0,3.7,u); a=mixf(-.62,.50,.3*k+.7*sm(0,1,k)); R=.60; q=C+Vector((math.sin(a)*R,-.08,math.cos(a)*R)); l=C+Vector((math.sin(a*.6)*.62,-1.62,math.cos(a*.6)*.62-.20)); look(cam,l,q,a*.55); f=mixf(3.3,2.9,k); ap=3.2; bx=mixf(-1.8,1.8,k); bal=130
    elif p==4:                    # le revers
        k=sm(18.4,21.3,t); M.rotation_euler=(0,0,math.pi*k); h=sm(18.6,22.0,t); d=mixf(5.2,2.9,h)*(1-.02*li(22,24,t)); look(cam,C+Vector((mixf(.7,.05,h),-d,mixf(.35,.02,h))),C+Vector((0,-.02,mixf(.03,.02,h)))); f=mixf(3.9,4.55,h); ap=mixf(5,3.2,h); on=t-22.16
        O['aucun'].location.y=.102 if on>=0 else mixf(.060,.102,sm(-.05,0,on)); key=330*(1-.55*sm(20.6,21.6,t)*(1-sm(0,.05,on))); bal=60+260*math.exp(-max(on,0)*2.6)*(on>=0)
        if on>0: cam.location.x+=.010*math.exp(-on*9)*math.sin(on*70)
    elif p==5:                    # l'enquete : trois quarts, calme
        k=li(0,3.3,u); an=mixf(.52,.36,k); d=5.6; look(cam,C+Vector((math.sin(an)*d,-math.cos(an)*d,.12)),C+Vector((.34,0,.10))); f=3.15; ap=5.6
    else:                         # l'apotheose
        k=ea(li(0,4.2,u)); q=max(u-4.2,0); d=mixf(3.6,6.3,k)+q*.10; an=mixf(.30,-.12,k); look(cam,C+Vector((math.sin(an)*d,-math.cos(an)*d,mixf(.05,-1.35,k))),C+Vector((0,0,mixf(-.02,.02,k)))); f=mixf(3.6,3.55,k); ap=5.6; M.rotation_euler=(0,0,-.22+.22*math.cos(u*.55)+.05*math.sin(u*1.3)); ne=1.0+1.0*math.exp(-u*3); conf=True; bal=60+200*math.exp(-u*2.2); bx=1.6*math.sin(u*.8)
    cam.data.lens=12*f; cam.data.dof.focus_distance=max((Vector((0,-.12,0))+C-cam.location).length if p not in (0,3) else (q-cam.location).length,.2); cam.data.dof.aperture_fstop=ap*.35 if p not in(0,3) else ap*.9
    O['val']=(ne,key,bal); O['p'].hide_render=p==4
    for sg in (-1,1): O['tete']['iris%d'%sg].scale=(.150,.035,.235*max(min(ne,1.15),.02))
    O['bal'].location.x=bx; O['p'].location=(.12*math.sin(t*.3),0,-.05*t)
    O['dosl'].data.energy=220
    for o,p0,vz,ph,w in O['conf']:
        o.hide_render=not conf
        if conf: o.location=(p0[0]+.16*math.sin(t*1.7+ph[0]),p0[1]+.12*math.sin(t*1.3+ph[1]),(p0[2]-vz*1.15*(u+1.2))); o.rotation_euler=tuple(ph+w*t)
    s.view_layers[0].update(); return ex
def cles(O,s):
    """neons et lampes en cles d'animation : modifies dans le handler, Cycles ne les relit pas toujours"""
    e=lambda n:[x for x in bpy.data.materials[n].node_tree.nodes if x.type=='EMISSION'][0].inputs[1]
    for n in ('tube','tubeb','iris'): bpy.data.materials[n].cycles.emission_sampling='NONE'
    for n,c in (('tube',(1,.17,.08,1)),('tubeb',(1,.20,.10,1))): [x for x in bpy.data.materials[n].node_tree.nodes if x.type=='EMISSION'][0].inputs[0].default_value=c
    for f in range(-1,FIN+1):
        pose(O,s,f/25); ne,key,bal=O['val']
        for i,v in ((e('tube'),6.5*ne+.02),(e('tubeb'),3.15*ne+.02),(e('iris'),2.6*ne)): i.default_value=v; i.keyframe_insert('default_value',frame=f)
        for l,v in ((O['cle'].data,key),(O['bal'].data,bal)): l.energy=v; l.keyframe_insert('energy',frame=f)
if __name__=='__main__':
    W,H,spp=map(int,sys.argv[1:4]); s,O=scene(W,H,spp,True); O['conf']=confettis(); s.cycles.adaptive_min_samples=4; s.cycles.debug_bvh_type='DYNAMIC_BVH'; s.cycles.denoising_quality='BALANCED'; c=s.cycles; c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces=4,1,3,3; s.cycles.adaptive_threshold=.08
    cles(O,s); bpy.app.handlers.frame_change_pre.append(lambda sc,dg=None: pose(O,sc,(sc.frame_current+sc.frame_subframe)/25)); img=sys.argv[4]=='img'; F_=[int(x) for x in sys.argv[5:]] if img else [f for k in (0,5,2,7,1,6,3,8,4,9) for f in range(int(sys.argv[4])+k,int(sys.argv[5]),10)]; D_='img' if img else sys.argv[7]; os.makedirs(D_,exist_ok=True)
    for f in F_:
        p=f'{D}{D_}/{f:04d}.exr'
        if not img:
            if os.path.exists(p) or os.path.exists(p+'.pris'): continue
            open(p+'.pris','w').close()
        r_=s.render; r_.resolution_x,r_.resolution_y=(W,H) if f<822 or img else (W*5//9,H*5//9)
        s.frame_set(f); q=time.time(); s.render.filepath=p[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.rename(p[:-4]+'.tmp.exr',p); print('F',f,round(time.time()-q,1),flush=True)
        if img: cv2.imwrite(p[:-4]+'.jpg',(grade(bloom(rd(p)[...,:3],H))*255).astype(np.uint8)[...,::-1])
