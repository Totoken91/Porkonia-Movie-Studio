"""Plan 1 : le compteur officiel de l'annee, 1999 -> 3000. t de 0 a 1.9 s."""
import sys
from lib import *
import tunnel
from PIL import Image,ImageDraw,ImageFont
B='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def tex():
    for nm,bg,fg in (('roue.png',(16,14,14),(238,228,205)),('rouer.png',(104,12,26),(242,232,210))):
        im=Image.new('RGB',(700,7000),bg); d=ImageDraw.Draw(im); f=ImageFont.truetype(B,640); f.set_variation_by_axes([700])
        for i in range(10): d.text((350,350+700*i),str(i),font=f,fill=fg,anchor='mm'); d.line((0,700*i,700,700*i),fill=tuple(int(c*.55) for c in fg),width=5)
        im.save(D+nm)
    im=Image.new('L',(2600,360),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(B,118); f.set_variation_by_axes([600]); g=ImageFont.truetype(B,84); g.set_variation_by_axes([500])
    sp=lambda s,f,y,k: [d.text((x,y),c,font=f,fill=255,anchor='lm') for c,x in zip(s,np.cumsum([0]+[d.textlength(c,font=f)+k for c in s])[:-1]+(2600-(sum(d.textlength(c,font=f)+k for c in s)-k))/2)]
    sp('RÉPUBLIQUE DE PORKONIA',f,115,16); sp('ANNÉE EN COURS',g,255,30); im.save(D+'grav.png')
W_=.70; R=1.0
STOP=[1.00,1.12,1.24,1.36]; D0=[1,9,9,9]; D1=[3,0,0,0]; TURNS=[2,4,6,9]
def ang(i,t):
    a0=D0[i]; a1=D1[i]+10*TURNS[i]; ts=.42+.02*i; te=STOP[i]
    if t<=ts: return a0+ (.055*math.exp(-((t-.34)/.05)**2) if i==3 else 0)
    if t>=te: s=t-te; return a1+.10*math.exp(-s*26)*math.cos(s*95)
    u=(t-ts)/(te-ts); return a0+(a1-a0)*(u*u*(1.7-.7*u) if u<1 else 1)
def build():
    tex(); ob={'r':[]}
    brass=N('laiton'); n1=brass.n('ShaderNodeTexNoise',{'Scale':9.0,'Detail':8.0,'Roughness':.7}); n2=brass.n('ShaderNodeTexNoise',{'Scale':160.0,'Detail':2.0}); mp=brass.n('ShaderNodeTexCoord'); mm=brass.n('ShaderNodeMapping',{'Vector':mp.outputs['Object'],'Scale':(1,12,12)}); brass.t.links.new(mm.outputs[0],n2.inputs['Vector']); brass.t.links.new(mp.outputs['Object'],n1.inputs['Vector'])
    pat=brass.math('MULTIPLY_ADD',n1.outputs[0],1.5,-.72,clamp=True); bu=brass.n('ShaderNodeBump',{'Height':n2.outputs[0],'Distance':.003,'Strength':.2})
    brass.bsdf(base=brass.mix(pat,(.95,.62,.24),(.50,.28,.10)),metal=1.0,rough=brass.math('MULTIPLY_ADD',pat,.32,.16),normal=bu.outputs[0]); brass=brass.m
    lac=N('laque'); q=lac.n('ShaderNodeTexNoise',{'Scale':55.0,'Detail':5.0}); c=lac.n('ShaderNodeTexCoord'); lac.t.links.new(c.outputs['Object'],q.inputs['Vector']); b=lac.n('ShaderNodeBump',{'Height':q.outputs[0],'Distance':.018,'Strength':.5}); lac.bsdf(base=(.17,.012,.028),rough=.30,coat=.7,coatr=.14,normal=b.outputs[0]); lac=lac.m
    n=160; a=np.arange(n+1)*2*np.pi/n
    for i in range(4):
        m=N('roue%d'%i); im=m.img('rouer.png' if i==3 else 'roue.png',noncolor=False); im.extension='REPEAT'; nz=m.n('ShaderNodeTexNoise',{'Scale':26.0,'Detail':6.0}); tc=m.n('ShaderNodeTexCoord'); m.t.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        w=m.math('GREATER_THAN',nz.outputs[0],.655); m.bsdf(base=m.mix(m.math('MULTIPLY',w,.65),im.outputs[0],(.09,.07,.06)),rough=m.math('MULTIPLY_ADD',nz.outputs[0],.35,.12),coat=.35,coatr=.1)
        xs=np.array([-W_/2+.012,-W_/2+.03,W_/2-.03,W_/2-.012]); rr=np.array([R-.02,R,R,R-.02])
        V_=np.stack([np.tile(xs,(n+1,1)),-np.outer(np.cos(a),rr),np.outer(np.sin(a),rr)],-1).reshape(-1,3)
        uv=np.stack([np.tile((xs/W_)+.5,(n+1,1)),np.repeat((a/(2*np.pi)-.05)[:,None],4,1)],-1).reshape(-1,2)
        F_=[(j*4+k,j*4+k+1,(j+1)*4+k+1,(j+1)*4+k) for j in range(n) for k in range(3)]
        o=meshvf('roue%d'%i,V_,F_,m.m,uv=uv); o.location=((i-1.5)*(W_+.035),0,0); ob['r'].append(o)
        for s in (-1,1): 
            g=cyl('eng%d%d'%(i,s),((i-1.5)*(W_+.035)+s*(W_/2-.004),0,0),R-.03,.02,brass,(0,math.pi/2,0),64)
    # boitier : plaque frontale percee d'une fenetre
    WW=4*(W_+.035)/2+.03; HH=.56
    def rrect(w,h,r,k=10):
        p=[]
        for cx,cy,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)): p+=[(cx+r*math.cos(math.radians(a0+i*90/k)),cy+r*math.sin(math.radians(a0+i*90/k))) for i in range(k+1)]
        return np.array(p)
    f=curve('facade',[rrect(5,3.6,.3),rrect(WW+.10,HH+.10,.12)],lac,.03,True,.10,4,'2D'); f.rotation_euler=(math.pi/2,0,0); f.location=(0,-.80,0)
    f=curve('cadre',[rrect(WW+.24,HH+.24,.20),rrect(WW,HH,.07)],brass,.035,True,.07,6,'2D'); f.rotation_euler=(math.pi/2,0,0); f.location=(0,-.96,0)
    # plaque gravee
    pl=curve('plaque',[rrect(1.66,.27,.05)],simple('email',base=(.80,.74,.62),rough=.16,coat=.8,coatr=.05),.012,True,.02,4,'2D'); pl.rotation_euler=(math.pi/2,0,0); pl.location=(0,-.95,-1.16)
    g=N('grav'); im=g.img('grav.png'); tr=g.n('ShaderNodeBsdfTransparent'); d=g.n('ShaderNodeBsdfPrincipled',{'Base Color':(.03,.012,.01),'Roughness':.5}); mx=g.n('ShaderNodeMixShader'); g.set(mx.inputs[0],im.outputs[0]); g.t.links.new(tr.outputs[0],mx.inputs[1]); g.t.links.new(d.outputs[0],mx.inputs[2]); g.t.links.new(mx.outputs[0],g.out.inputs[0])
    meshvf('grav',[(-1.6,-.984,-1.38),(1.6,-.984,-1.38),(1.6,-.984,-.94),(-1.6,-.984,-.94)],[(0,1,2,3)],g.m,smooth=False,uv=[(0,0),(1,0),(1,1),(0,1)])
    r=np.random.default_rng(1)
    for x,z,k in [(-1.60,-1.16,.035),(1.60,-1.16,.035),(-WW-.14,HH+.13,.05),(WW+.14,HH+.13,.05),(-WW-.14,-HH-.13,.05),(WW+.14,-HH-.13,.05)]:
        h=lathe('vis',[(0,k*.55),(k*.6,k*.5),(k,k*.1),(k,-.02)],brass,32,(x,-1.03 if k>.04 else -.985,z),(math.pi/2,0,0)); c=cube('fente',(x,(-1.03 if k>.04 else -.985)-k*.52,z),(k*2.1,k*.25,k*.30),simple('n',base=(.01,.01,.01),rough=.6),rot=(0,r.uniform(0,3),0))
    tunnel.ship  # meme module
    ob['l']=[area('lampe',(-3.2,-4.2,3.4),(0,-.9,.1),1.1,380,(1,.76,.48)),area('froid',(4.2,-2.6,1.0),(0,-.9,0),1.2,60,(.45,.60,1.0),sizey=3),area('futur',(0,-2.8,-2.6),(0,-.9,.2),2.4,0,(1,.33,.22)),area('haut',(-.6,-3.6,2.9),(0,-.95,.2),4.5,70,(1,.84,.66),sizey=1.2),area('bande',(2.6,-5.5,-1.6),(0,-.95,-.2),.5,34,(1,.80,.6),sizey=5)]
    bpy.context.scene.world.node_tree.nodes.clear()
    return ob
def pose(ob,cam,t):
    for i,o in enumerate(ob['r']): o.rotation_euler=(-ang(i,t)*2*math.pi/10,0,0)
    k=t/1.9; j=max(t-1.36,0); sh=.05*math.exp(-j*16)*math.sin(j*120)*(t>=1.36)
    p=sm(1.42,1.9,t)**1.6
    look(cam,(mixf(-1.05,-.35,sm(0,1.5,t))*(1-p),-6.1+.42*k+1.0*p,.52-.25*k-.27*p+sh*.4),(0,-.95,-.16+.10*k+.06*p+sh),.0); cam.data.lens=12*3.15
    cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=.45; cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-1.0,0))).length
    ob['l'][2].data.energy=6+120*sm(1.36,1.85,t)**1.5
    fl=1-.35*(math.sin(t*61)>.93); ob['l'][0].data.energy=380*fl
if __name__=='__main__': tunnel.run(build,pose)
