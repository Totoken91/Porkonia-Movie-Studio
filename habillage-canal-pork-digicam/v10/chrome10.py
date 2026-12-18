import os,sys,cv2,numpy as np,optique as Y, y2k_aero as A
from PIL import Image,ImageDraw,ImageFont
from math import *
cv2.setNumThreads(2)
E=Y._ease
W,H=1440,1080
from optic10 import source, sky, save
import moderngl as gl
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((2592,1944),components=4)
fb.use()
p=ctx.program(vertex_shader="""#version 330
in vec2 uv;
uniform vec2 center,box;
out vec2 pos;
void main(){
pos=center+box*uv;
gl_Position=vec4(pos/vec2(720,-540),0,1);
}""",fragment_shader="""#version 330
in vec2 pos;
out vec4 outColor;
uniform vec2 center,dim;
uniform mat3 R;
uniform float z,b,depth,t,style,rim;
uniform sampler2D df;
float field(vec3 q){
 vec2 st=q.xy/dim+.5;
 float d=-rim+texture(df,clamp(st,0.,1.)).r+length(max(abs(q.xy)-dim*.5,0.));
 vec2 h=vec2(d,abs(q.z)-depth)+b;
 return min(max(h.x,h.y),0.)+length(max(h,0.))-b;
}
vec3 sky(vec3 r){
 float a=r.y+.085*r.x+.059*sin(5.*r.x+1.5*t);
 a+=.013*cos(9.*r.x+t*.7);
 vec3 c=mix(vec3(.028,.075,.22),vec3(.18,.61,1.),smoothstep(-1.,-.16,a));
 c=mix(c,vec3(1.,1.15,1.22),smoothstep(-.25,-.015,a));
 c=mix(c,vec3(.018,.04,.16),smoothstep(-.01,.018,a));
 c=mix(c,vec3(.58,.8,.99),smoothstep(.03,.38,a));
 c=mix(c,vec3(.98,.95,.9),smoothstep(.4,.63,a));
 c=mix(c,vec3(.075,.2,.4),smoothstep(.65,1.,a));
 c+=1.3*pow(max(0.,dot(r,normalize(vec3(-.6,-.65,.6)))),30.);
 c+=.7*smoothstep(.88,.96,abs(sin(r.x*4.+.32*t)))*smoothstep(.04,.3,-a);
 return c;
}
void main(){
 vec3 rd=R*vec3(0,0,-1);
 float l=length(dim)*.52+depth;
 vec3 q=R*vec3((pos-center)/z,l);
 float d=1.;
 for(int i=0;i<55;i++){
 d=field(q);
 if(d<.07||q.z < -2.*l)break;
 q+=rd*d*.91;
 }
 if(d>.19)discard;
 vec2 e=vec2(1.48,0.);
 vec3 n=normalize(vec3(field(q+e.xyy)-field(q-e.xyy),field(q+e.yxy)-field(q-e.yxy),field(q+e.yyx)-field(q-e.yyx)));
 vec2 u=q.xy/(dim-48.);
 vec3 N=transpose(R)*normalize(n+vec3(u.x*.23,u.y*.38,0.)*abs(n.z));
 vec3 r=reflect(normalize(vec3(pos/2300.,-1)),N);
 vec3 c=sky(r);
 float glint=pow(max(0.,dot(r,normalize(vec3(-.25+.35*sin(t*2.7),-.58,.85)))),50.);
 c+=vec3(.59,.7,.86)*glint;
 
 float a=-texture(df,q.xy/dim+.5).r;
 float shine=exp(-pow(abs((pos.x+pos.y*.38-((t-3.85)*1420.))/51.),2.));
 if(rim>0.){c=vec3(.01,.04,.16)+c*vec3(.05,.13,.26);}
 else if(style==3.){
 c=vec3(1.,.64,.12)*c.r*1.14+vec3(.32,.12,.02)+vec3(.5,.36,.25)*pow(max(0.,c.r),5.);
 c+=vec3(.29,.18,.04)*exp(-pow(abs((u.x+.22*u.y-.23*sin(4.*t))/.12),2.));
  // Cast gold waist, central garnet with a faceted cut
 if(n.z>.88){
  float band=abs(q.y-37.);
  c=mix(c,vec3(.54,.22,.025),.72*(1.-smoothstep(.2,1.8,band)));
  c+=vec3(.56,.39,.11)*(1.-smoothstep(.4,2.,abs(q.y-40.)));
  vec2 gem=(q.xy-vec2(0.,9.))/vec2(15.,20.);
  float d=abs(gem.x)+abs(gem.y);
  if(d<1.24){
   c=vec3(.88,.49,.09)*(1.+.5*sign(gem.y));
   if(d<1.){
    float f=step(.16,abs(gem.x)-.24*gem.y)*.25+step(.08,gem.y)*.41+.34;
    c=vec3(.88,.015,.11)*f+vec3(.31,.013,.024);
    c+=vec3(1.,.51,.49)*exp(-25.*length(gem-vec2(-.26,-.33)));
    c+=vec3(.22,.03,.044)*step(d,.56);
 c+=vec3(.55,.27,.11)*exp(-abs(gem.x+gem.y+sin(7.*t)) * 14.);
 c*=.81+.22*step(.0,gem.x*gem.y);
   }
  }
 }
 }else if(style==2.){
 c=c*.94+.043;
 // A softer horizon reflection and sky fill in the nostrils
 c+=vec3(.02,.044,.069)*pow(1.-abs(n.z),2.);
 float fres=pow(1.-clamp(N.z,0.,1.),2.);
 c+=fres*vec3(.18,.44,.69);
 if(n.z>.6)c+=vec3(.12,.15,.19)*smoothstep(.10,.19,-u.y);
 
 float ridge=smoothstep(.22,.40,length(u));
 c+=vec3(.04,.11,.15)*(1.-ridge);
 c*=.93+.10*smoothstep(-.22,.19,-u.y);
 
 }else{
 vec3 ink=vec3(.012,.065,.24);
 if(n.z<.24)c=ink+c*vec3(.14,.37,.69);
 else if(a>b+1.){
 float v=u.y+.052*sin(pos.x*.008+t)+.052*u.x*u.x;
 
 vec3 paint=mix(vec3(.012,.14,.64),vec3(.018,.83,1.),smoothstep(-.05,.48,v));
 paint+=vec3(.12,.32,.38)*(1.-smoothstep(-.065,-.028,v))+.35*(1.-smoothstep(-.5,-.24,v));
 if(style==0.)paint=vec3(.94,.99,1.)-vec3(.26,.13,.025)*smoothstep(-.25,.4,v)+.09*(1.-smoothstep(-.055,-.02,v));
 paint+=vec3(.16,.19,.23)*exp(-pow(abs((u.x+.36*u.y+.21*cos(t*2.))/.12),2.))*.28;
 paint+=vec3(.1,.24,.25)*exp(-abs(a-b-6.)*.29);
 c=mix(ink,paint,smoothstep(b+1.,b+3.,a))+.09*c;
 }
 }
 c+=shine*.46+1.04*pow(max(0.,dot(r,normalize(vec3(-.4,-.54,.8)))),55.);
 outColor=vec4(c,1);
}""")
vao=ctx.simple_vertex_array(p,ctx.buffer(np.float32([[-1,-1],[1,-1],[-1,1],[1,1]])),'uv')
def glyph(ch,w,h):
 k=3
 im=Image.new('L',(k*w,k*h))
 D=ImageDraw.Draw(im)
 if ch=='@':
  D.ellipse((1,1,w*k-2,h*k-2),255)
  for x in [.34,.66]:
   D.ellipse(((w*x-23)*k,63*k,(w*x+23)*k,(h-63)*k),0)
 elif ch=='^':
  D.polygon([(x*k,y*k) for x,y in [(15,30),(62,62),(95,12),(128,62),(175,30),(155,110),(35,110)]],255)
  for x,y in [(15,30),(95,12),(175,30)]:D.ellipse(((x-11)*k,(y-11)*k,(x+11)*k,(y+11)*k),255)
 else:
  f=ImageFont.truetype('polices/Rubik-BlackItalic.woff',800)
  im=Image.new('L',(1200,1200));ImageDraw.Draw(im).text((0,0),ch,font=f,fill=255)
  im=im.crop(im.getbbox()).resize((w*k,h*k))
 a=np.pad(np.uint8(np.array(im)>127),24*k)
 dt=lambda x:cv2.distanceTransform(x,cv2.DIST_L2,5)
 sdf=cv2.resize((dt(1-a)-dt(a))/k,(w+48,h+48),interpolation=cv2.INTER_AREA)
 return ctx.texture((w+48,h+48),1,cv2.GaussianBlur(sdf,(5,5),.85),dtype='f4')
def rot(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def yaw(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def pitch(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
chars=[]
def add(c,x,y,w,h,style,delay):chars.append((glyph(c,w,h),x,y,style,delay))
for i,c in enumerate('CANAL'):add(c,-356+i*166,-155,150,136,0,2.37+i*.07)
for i,c in enumerate('P@RK'):add(c,[-415,-143,132,405][i],65,[262,246,268,274][i],242 if i!=1 else 224,1 if i!=1 else 2,[2.30,1.77,2.44,2.55][i])
add('^',480,-166,190,115,3,2.816)
def render(t):
 fb.clear()
 for tex,x,y,s,start in chars:
  if t<=start:continue
  u=min(1,(t-start)/(.87 if s==2 else .56))
  q=Y._back(u,.72 if s!=3 else 1.17)
  g=E((t-1.85)/1.32)
  angle=-.105+.25*(1-g)+.007*sin(t*2.7)
  size=.93+.045*E((t-3.)/2.1)
  X=x*(.82+.18*q);Y0=y+((515 if s==2 else -390 if s==3 else (165 if s else -160))*(1-q))
  if s==2:
   Y0-=148*sin(u*pi)**2
   X+=121*(1-E(u))+31*sin(u*pi)**2
  ctr=rot(angle)@np.array([X,Y0,0])*size
  scale=size*(max(.01,q) if s!=2 else max(.01,q)*(1+.47*sin(pi*u)**2))
  r=rot(angle+(.23+.25*sin(2*pi*u)*(1-u) if s==3 else 0))@yaw((2*pi if s==2 else (-1.32 if x<0 else 1.32))*(1-E(u))+.075*sin(3*t)*(.3 if s!=2 else 1))@pitch(-.21+.045*cos(t*2)+(.92 if s!=2 else .32)*(1-q))
  tex.use()
  for name,val in dict(dim=tex.size,center=(ctr[0],ctr[1]-21+6*sin(3*t)),box=(max(tex.size)*scale*.78,)*2,z=scale,b=[6,10,26,8][s],depth=[19,29,39,14][s],style=s,t=t).items():p[name].value=val
  p['R'].write(np.float32(r))
  for rr in (5.,0.):
   p["rim"].value=rr
   if rr:p["center"].value=(ctr[0]-3*scale,ctr[1]-21+6*sin(3*t)+6*scale)
   else:p["center"].value=(ctr[0],ctr[1]-21+6*sin(3*t))
   vao.render(gl.TRIANGLE_STRIP)
 return cv2.resize(np.frombuffer(fb.read(components=4),"uint8").reshape(1944,2592,4)[::-1],(W,H),interpolation=cv2.INTER_AREA)
if __name__=='__main__' and sys.argv[1]=='test':
 for t in (2.18,2.62,4.2):
  a=render(t);im=A.ciel();im[a[:,:,3]>0]=a[:,:,:3][a[:,:,3]>0];Image.fromarray(im).resize((720,540)).save(str(t)+'.jpg',quality=95)
def trail(img,t):
 u=E((t-1.92)/1.44)
 if u==0:return
 layer=np.zeros_like(img)
 def orbit(p):
  a=6.28318530718*p-.62
  x=720-650*np.cos(a)+48*np.sin(a)
  return x,526+208*np.sin(a)-.262*(x-720)
 p=np.linspace(0,u,600)
 x,y=orbit(p)
 width=(np.sin(p*np.pi)**.7)*(.32+.68*np.exp(-((p-u)/.26)**2))
 for j in range(13):
  f=(j-6)/6
  offset=(46*f+11*np.sin(10*p+f*3+t*2))*width
  col=np.array([85+150*(1-abs(f)),175+62*(1-abs(f)),255])*(1-.57*abs(f))
  pts=np.int32(16*np.c_[x,y+offset])
  cv2.polylines(layer,[pts],False,col.tolist(),2 if j in [0,12] else 4,cv2.LINE_AA,4)
 glow=cv2.resize(cv2.GaussianBlur(cv2.resize(layer,(360,270)),(0,0),5),(W,H))
 strength=(.56-.43*E((t-3.1)/.82))*E(u/.16)
 cv2.addWeighted(img,1,layer,strength,0,img)
 cv2.addWeighted(img,1,glow,strength*.76,0,img)
 if u<1:Y._star(img,x[-1],y[-1],134,.81*sin(pi*u))
 for i in range(12):
  seed=(i+.52)/12
  dt=u-seed
  if dt<0:continue
  sx,sy=orbit(seed+.012*dt)
  sy+=sin(28*i+2)*32-39*dt
  m=E(dt/.048)*(1-E((dt-.02)/.23))*(1-E((t-3.26)/.29))
  Y._star(img,sx,sy,(19+27*(i%3==0))*m,m*.97,i%4==0)
tag=Image.new('L',(900,85))
D=ImageDraw.Draw(tag)
f=ImageFont.truetype('polices/Hind-Medium.woff',47)
msg='100 % NUMÉRIQUE'
x=(900-sum(f.getlength(c) for c in msg)-13*(len(msg)-1))/2
for c in msg:
 D.text((x,8),c,255,font=f);x+=f.getlength(c)+13
tag=np.asarray(tag)
def droplets(img,t):
 # A few drifting, iridescent water droplets catching the sun, behind the lettering.
 for j,(cx,cy,r0,start,life,speed) in enumerate([(162,835,39,3.54,3.13,180),(245,801,13,3.59,2.52,209),(1204,802,24,3.67,2.77,157),(1309,778,49,4.14,3.58,185),(1357,712,15,4.02,2.16,216),(279,585,22,4.08,2.93,180),(1046,690,11,4.61,2.56,219),(93,678,16,4.61,2.55,144)]):
  dt=t-start
  if dt<=0 or dt>=life:continue
  strength=E(dt/.53)*E((life-dt)/.81)*.64
  a=dt/life
  xc=cx+19*sin(dt*2.08+j)+(-1 if cx<720 else 1)*a*44
  yc=cy-speed*dt+11*cos(j+dt*1.1)
  r=r0*(.63+.61*a)
  s=int(r*1.36)+2
  x0=max(0,int(xc)-s);y0=max(0,int(yc)-s)
  x1=min(W,int(xc)+s);y1=min(H,int(yc)+s)
  if x1<=x0 or y1<=y0:continue
  y,x=np.mgrid[y0:y1,x0:x1].astype('f')
  x=(x-xc)/r;y=(y-yc)/r
  radius=np.hypot(x,y)
  rim=np.clip((1-radius)*r+.5,0,1)
  n=np.sqrt(np.clip(1-radius**2,0,1))
  ang=np.arctan2(y,x)
  F=.044+.95*(1-n)**3
  displacement=1-.39*(1-n)
  refr=cv2.remap(img,xc+r*displacement*x,yc+r*displacement*y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  band=.5+.5*np.cos((ang*3+dt*.9+9*n)[...,None]+np.float32([.1,2.19,4.28]))
  light=np.exp(-((radius-.933)*19)**2)*(.62+.37*np.cos(ang*2-1.6))
  col=np.float32([.42,.66,.85])+.47*band
  surface=refr*(1-F[...,None])+F[...,None]*np.float32([254,255,255])
  surface+=light[...,None]*col*142
  dot=np.exp(-((x+.48)**2/.020+(y+.64)**2/.014))
  arc=np.exp(-((radius-.82)*13)**2-((ang+2.34)*2.6)**2)
  bounce=np.exp(-((radius-.73)*11)**2-((ang-.97)*2.5)**2)
  surface+=((dot+arc*.66)*260+bounce*117)[...,None]
  alpha=strength*rim[...,None]
  before=img[y0:y1,x0:x1]
  before[:]=np.uint8(np.clip(before*(1-alpha)+surface*alpha,0,255))
  if j in (0,3):Y._star(img,xc-.49*r,yc-.65*r,34,strength*exp(-((a-.58)/.065)**2))

def finish(real):
 t=np.interp(real,[3.8,5.32,6.66,7.53,9.24,9.6],[1.77,2.64,3.41,3.92,5.06,5.31])
 img=sky(real)
 droplets(img,real)
 trail(img,t)
 a=render(t)
 if real<4.34:
  # Selectively mask the emerging metal without affecting the sky
  k=E((real-3.81)/.33)
  a=cv2.convertScaleAbs(a,alpha=k)
 mask=a[:,:,3]
 shadow=cv2.resize(cv2.GaussianBlur(cv2.resize(mask,(360,270)),(0,0),5),(W,H))
 img=cv2.subtract(img,np.uint8(np.roll(shadow,21,0)[:,:,None]*[.29,.225,.086]))
 img=cv2.add(a[:,:,:3],cv2.multiply(img,cv2.merge([255-mask]*3),scale=1/255))
 v=E((t-3.302)/.42)
 if v:
  m=cv2.warpAffine(tag,np.float32([[1,0,270],[0,1,800+25*(1-v)]]),(W,H))
  reveal=np.clip((v*1.38-.36*abs(np.arange(W)-720)/305.),0.,1.)
  m=np.uint8(m*reveal[None,:])
  img[m>0]=np.uint8(img[m>0]+(np.array([9,47,105])-img[m>0])*(m[m>0,None]/255)*min(1,v*3))
 for x,y,tm in [(323,377,3.54),(739,446,3.83),(1217,410,4.164),(1176,268,4.405)]:
  q=exp(-((t-tm)/.099)**2)
  Y._star(img,x,y,137*q,1.09*q,tm>4.4)
 img=Y._douceur(img,.22*E((real-3.8)/.5))
 # Sensor flash blossoms at the source before exposing the whole frame
 if real>9.15:
  exposure=E((real-9.16)/.18)
  yy,xx=np.mgrid[0:H:4,0:W:4].astype('f')
  sx,sy=source(real)
  intensity=np.exp(-((xx-sx)**2+(yy-sy)**2)/(110+exposure*965)**2)
  img=cv2.add(img,cv2.resize(np.uint8(intensity[...,None]*np.float32([255,246,225])*exposure),(W,H)))
 k=E((t-5.044)/.13)
 if k:img=cv2.addWeighted(img,1-k,np.full_like(img,255),k,0)
 return img

if __name__=='__main__':
 for i in range(190+int(sys.argv[1]),480,4):
  save(i,finish(i/50))
