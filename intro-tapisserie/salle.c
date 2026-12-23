// salle.c : la salle du tribunal. Piece calculee analytiquement (sol, murs), personnages en champs de distance, lumieres
// ponctuelles avec ombres douces, faisceau volumetrique, reflets du sol. La tapisserie est une texture rendue par brod.c.
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <omp.h>
typedef struct{float x,y,z;}V;
#define VV(a,b,c) ((V){(a),(b),(c)})
static inline V add(V a,V b){return VV(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return VV(a.x-b.x,a.y-b.y,a.z-b.z);} static inline V mul(V a,float s){return VV(a.x*s,a.y*s,a.z*s);} static inline V mv(V a,V b){return VV(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(V a){return sqrtf(dot(a,a));} static inline V nrm(V a){return mul(a,1/(len(a)+1e-9f));} static inline V crs(V a,V b){return VV(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:(x>b?b:x);} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float mx(float a,float b,float t){return a+(b-a)*t;} static inline V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;} static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline uint32_t hu(int a,int b){uint32_t h=(uint32_t)a*374761393u+(uint32_t)b*668265263u;h=(h^(h>>13))*1274126177u;return h^(h>>16);} static inline float hs(int a,int b){return(hu(a,b)&0xffff)/65535.f;}
static float vn(float x,float y){float fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;x=x*x*(3-2*x);y=y*y*(3-2*y);return mx(mx(hs(i,j),hs(i+1,j),x),mx(hs(i,j+1),hs(i+1,j+1),x),y);}
static float fbm(float x,float y){return .5f*vn(x,y)+.28f*vn(x*2.1f+7,y*2.1f+3)+.15f*vn(x*4.3f+1,y*4.3f+9)+.07f*vn(x*8.7f,y*8.7f);}
static inline float sph(V p,V c,float r){return len(sub(p,c))-r;} static inline float ell(V p,V c,V r){V q=sub(p,c);float k0=len(VV(q.x/r.x,q.y/r.y,q.z/r.z)),k1=len(VV(q.x/(r.x*r.x),q.y/(r.y*r.y),q.z/(r.z*r.z)));return k1<1e-6f?-r.x:k0*(k0-1)/k1;}
static inline float cap(V p,V a,V b,float r0,float r1){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mx(r0,r1,h);}
static inline float box(V p,V c,V b,float r){V q=VV(fabsf(p.x-c.x)-b.x+r,fabsf(p.y-c.y)-b.y+r,fabsf(p.z-c.z)-b.z+r);return fminf(fmaxf(q.x,fmaxf(q.y,q.z)),0)+len(VV(fmaxf(q.x,0),fmaxf(q.y,0),fmaxf(q.z,0)))-r;}
enum{FL=1,MUR,TAP,ROBE,OR_,BOIS,PEAU,PULL,JEAN,CHEV,LUN,COL,VIT,CHAUS,PLAF,OEIL};
static float T; static float JL[3]; static const float *TX; static int TWx,THx; static const float*TC; static int TCw,TCh; static float U0,UA,UB,UCA,UCB; // textures : large et serree
#define ZK 9.0f
#define ZJ 22.0f
#define HW 21.0f
#define ZB 31.0f
#define YT 24.0f
// un juge, repere local : assis, regarde vers -z, base (haut du banc) y=0, echelle 1 = 2 m de haut visible
static float juge(V p,int*m,float sw,int id){
  *m=ROBE; float a=atan2f(p.x,-p.z+.25f);
  float fold=.020f*sinf(a*15+p.y*1.3f)*ss(.0f,-1.2f,p.y-1.0f)+.012f*sinf(a*27+1.3f+p.y*.8f)*ss(1.3f,.2f,p.y);
  float d=ell(p,VV(0,-.25f,.15f),VV(.98f,1.62f,.66f))+fold; // corps
  d=smin(d,cap(p,VV(-.60f,.84f,.10f),VV(.60f,.84f,.10f),.30f,.30f),.30f); // epaules
  // manches posees sur le banc
  V q=VV(fabsf(p.x),p.y,p.z); d=smin(d,cap(q,VV(.80f,.80f,0),VV(.92f,.16f,-.42f),.27f,.27f)+fold*.6f,.16f); d=smin(d,cap(q,VV(.92f,.14f,-.42f),VV(.46f,.10f,-.92f),.27f,.30f)+.012f*sinf(q.x*40),.14f);
  // capuche
  V h=sub(p,VV(0,1.52f,.06f)); h.y+=0; float c=cosf(sw),s=sinf(sw); h=VV(c*h.x+s*h.z,h.y,-s*h.x+c*h.z); float nod=-.13f; float cn=cosf(nod),sn=sinf(nod); h=VV(h.x,cn*h.y+sn*h.z,-sn*h.y+cn*h.z);
  float ho=ell(h,VV(0,.03f,.06f),VV(.47f,.60f,.50f)); ho=smin(ho,cap(h,VV(0,.38f,.10f),VV(0,.72f,.22f),.24f,.05f),.22f); float ouv=ell(h,VV(0,-.02f,-.44f),VV(.33f,.47f,.52f)); ho=smax(ho,-ouv,.05f); d=smin(d,ho,.14f);
  // liseret d'or de la capuche
  float e=fmaxf(fabsf(ell(h,VV(0,-.02f,-.44f),VV(.345f,.485f,.52f)))-.018f,fabsf(ell(h,VV(0,.03f,.06f),VV(.47f,.60f,.50f)))-.030f); if(e<d){d=e;*m=OR_;}
  // masque de cochon en or
  V k=h; k.x=fabsf(k.x); float g=ell(k,VV(0,-.02f,-.16f),VV(.285f,.36f,.25f)); g=smin(g,ell(k,VV(.15f,-.12f,-.30f),VV(.12f,.11f,.09f)),.10f);
  g=smin(g,cap(k,VV(.055f,.125f,-.395f),VV(.245f,.235f,-.30f),.036f,.022f),.045f); // arcade
  {V w=sub(k,VV(.160f,.078f,-.375f)); w=VV(.90f*w.x+.43f*w.y,-.43f*w.x+.90f*w.y,w.z); g=smax(g,-ell(w,VV(0,0,0),VV(.082f,.046f,.10f)),.014f); e=ell(w,VV(0,-.004f,.045f),VV(.080f,.050f,.045f)); if(e<d){d=e;*m=OEIL;}}   // orbites en biais, vides noirs
  V z=sub(h,VV(0,-.10f,-.42f)); float rr=sqrtf(z.x*z.x*.86f+z.y*z.y*1.12f); float gr=fmaxf(rr-.118f,fabsf(z.z)-.085f); gr=smin(gr,g,.07f); float ring=sqrtf((rr-.105f)*(rr-.105f)+(z.z+.088f)*(z.z+.088f))-.017f; gr=smin(gr,ring,.02f);
  V n2=VV(fabsf(z.x)-.045f,z.y,0); gr=smax(gr,-fmaxf(sqrtf(n2.x*n2.x*1.5f+n2.y*n2.y)-.026f,-z.z-.2f+.0f),.012f); g=gr;
  g=smax(g,-ell(h,VV(0,-.262f,-.40f),VV(.135f,.017f,.12f)),.008f); g=smax(g,-cap(k,VV(.128f,-.262f,-.40f),VV(.165f,-.300f,-.38f),.015f,.010f),.008f);                 // bouche
  if(g<d){d=g;*m=OR_;}
  // oreilles d'or qui percent la capuche
  V o=sub(k,VV(.30f,.40f,-.06f)); float ca=cosf(-.55f),sa=sinf(-.55f); o=VV(ca*o.x-sa*o.y,sa*o.x+ca*o.y,o.z+.25f*o.y*o.y); float or1=ell(o,VV(0,.10f,0),VV(.125f,.25f,.052f)); or1=smax(or1,-ell(o,VV(0,.09f,-.05f),VV(.085f,.19f,.04f)),.02f); if(or1<d){d=or1;*m=OR_;}
  return d;}
static float kenny(V p,int*m){ // debout, regarde vers +z, pieds en y=0
  float br=.006f*sinf(T*1.9f); float d,e;*m=JEAN; V q=VV(fabsf(p.x),p.y,p.z);
  d=cap(q,VV(.095f,.92f,0),VV(.125f,.10f,-.01f),.098f,.062f);
  e=box(q,VV(.135f,.045f,.05f),VV(.052f,.046f,.135f),.035f); if(e<d){d=e;*m=CHAUS;}
  float to=ell(p,VV(0,1.20f,0),VV(.215f,.36f,.135f+br)); to=smin(to,cap(q,VV(.0f,1.43f,0),VV(.165f,1.40f,0),.075f,.078f),.10f); to=smin(to,box(p,VV(0,.95f,0),VV(.165f,.09f,.115f),.05f),.08f);
  float ar=cap(q,VV(.205f,1.39f,0),VV(.265f,1.13f,-.02f),.066f,.055f); ar=smin(ar,cap(q,VV(.265f,1.13f,-.02f),VV(.27f,.89f,.05f),.054f,.042f),.03f); to=smin(to,ar,.035f); to+=.0035f*sinf(p.y*150)*ss(.3f,.1f,fabsf(p.x)-.0f)*.5f; if(to<d){d=to;*m=PULL;}
  e=ell(q,VV(.272f,.815f,.065f),VV(.036f,.062f,.045f)); if(e<d){d=e;*m=PEAU;}
  e=cap(p,VV(0,1.46f,0),VV(0,1.56f,.01f),.055f,.055f); V h=sub(p,VV(0,1.655f,.015f)); float t=.10f*sinf(T*.6f)*.4f;float c=cosf(t),s=sinf(t); h=VV(c*h.x+s*h.z,h.y,-s*h.x+c*h.z);
  float f=ell(h,VV(0,-.005f,.012f),VV(.083f,.118f,.098f)); f=smin(f,ell(h,VV(0,-.075f,.04f),VV(.052f,.048f,.056f)),.04f); f=smin(f,cap(h,VV(0,.012f,.106f),VV(0,-.022f,.122f),.011f,.016f),.018f); V k=VV(fabsf(h.x),h.y,h.z); f=smax(f,-ell(k,VV(.034f,.012f,.112f),VV(.022f,.012f,.02f)),.02f); f=smin(f,cap(h,VV(-.022f,-.062f,.096f),VV(.022f,-.062f,.096f),.009f,.009f),.012f); f=fminf(f,e); if(f<d){d=f;*m=PEAU;}
  // afro
  V a=sub(h,VV(0,.085f,-.03f)); float la=len(a); if(la<.32f){V n=mul(a,1/(la+1e-6f)); float b=.026f*sinf(n.x*17+n.y*5)*sinf(n.y*16+1)*sinf(n.z*17+2)+.005f*sinf(n.x*33+3)*sinf(n.y*31)*sinf(n.z*35); float g=ell(a,VV(0,0,0),VV(.200f,.182f,.190f))-b; float fa=ell(h,VV(0,-.035f,.15f),VV(.082f,.088f,.16f)); g=smax(g,-fa,.02f); g*=.7f; if(g<d){d=g;*m=CHEV;}} else {float g=la-.24f; if(g<d){d=g;*m=CHEV;}}
  V l=VV(k.x-.036f,h.y-.010f,h.z-.112f); float r=sqrtf(l.x*l.x+l.y*l.y)-.030f; e=sqrtf(r*r+l.z*l.z)-.0032f; e=fminf(e,cap(h,VV(-.008f,.014f,.115f),VV(.008f,.014f,.115f),.003f,.003f)); e=fminf(e,cap(k,VV(.066f,.014f,.108f),VV(.088f,.012f,.01f),.003f,.003f)); if(e<d){d=e;*m=LUN;}
  return d;}
static float jx[3]={-6.3f,0,6.3f}, jy[3]={4.7f,5.7f,4.7f}, js[3]={2.55f,3.05f,2.55f};
static float ogive(float x,float y,float w,float h){ // arc brise 2D (negatif dedans), base y=0
  float R=w*1.6f; float a=hypotf(x+(R-w),fmaxf(y-h,0))-R,b=hypotf(x-(R-w),fmaxf(y-h,0))-R; return fmaxf(fmaxf(a,b),-y);}
static float map(V p,int*m){
  float d=1e9f,e;int mm;*m=0;
  { V b=sub(p,VV(0,.95f,ZK)); float q=box(b,VV(0,0,0),VV(.38f,1.05f,.30f),0); if(q>.25f){d=q;*m=PEAU;} else {d=kenny(sub(p,VV(0,0,ZK)),m);} }
  if(p.z>14){
    for(int i=0;i<3;i++){V q=mul(sub(p,VV(jx[i],jy[i],ZJ)),1/js[i]);float bb=box(q,VV(0,.7f,0),VV(1.35f,2.0f,1.35f),0);if(bb>.3f){e=bb*js[i];mm=ROBE;}else e=juge(q,&mm,(i-1)*-.20f+.05f*sinf(T*.35f+i*2),i)*js[i]*.82f;if(e<d){d=e;*m=mm;}}
    // le banc : trois tribunes massives
    float q=1e9f; for(int i=0;i<3;i++){float hw=i==1?3.35f:3.0f,top=jy[i]-.05f; V c=VV(jx[i],top*.5f-2,ZJ-1.2f); float b=box(p,c,VV(hw,top*.5f+2,1.25f),.05f); // moulures, panneaux
        float fz=p.z-(ZJ-2.45f); if(fz<.4f&&fabsf(p.x-jx[i])<hw){float px=(p.x-jx[i]);float w=hw*2/4;float ux=px+hw;ux=ux-floorf(ux/w)*w-w*.5f;float uy=p.y-1.15f;float og=ogive(ux,uy,w*.36f,top-3.1f);b=smax(b,-fmaxf(og,fabsf(fz)-.14f),.03f);}
        b=smin(b,box(p,VV(jx[i],top-.12f,ZJ-1.2f),VV(hw+.16f,.14f,1.42f),.05f),.03f); b=fminf(b,box(p,VV(jx[i],top-.62f,ZJ-1.2f),VV(hw+.09f,.07f,1.35f),.04f)); b=fminf(b,box(p,VV(jx[i],.45f,ZJ-1.2f),VV(hw+.2f,.45f,1.5f),.05f)); q=fminf(q,b);
        // dossiers
        float dz=p.z-(ZJ+1.75f); float og=ogive(p.x-jx[i],p.y-jy[i]+1,2.0f,4.4f); float dd=fmaxf(og,fabsf(dz)-.16f); float in=ogive(p.x-jx[i],p.y-jy[i]+1,1.72f,4.25f); dd=smax(dd,-fmaxf(in,fabsf(dz+.18f)-.12f),.03f); if(i!=1)q=fminf(q,dd);}
    if(q<d){d=q;*m=BOIS;}
    // embleme : un groin d'or sculpte au centre
    V c=sub(p,VV(0,3.45f,ZJ-2.50f)); float rr=sqrtf(c.x*c.x*.62f+c.y*c.y); float g=fminf(sqrtf((rr-.74f)*(rr-.74f)+c.z*c.z)-.075f,fmaxf(sqrtf((fabsf(c.x)-.34f)*(fabsf(c.x)-.34f)*1.3f+c.y*c.y*.75f)-.18f,fabsf(c.z)-.07f)-.03f); if(g<d){d=g;*m=OR_;}
  }
  // braseros
  {V b=VV(fabsf(p.x)-12.6f,p.y,p.z-3.4f);float r=hypotf(b.x,b.z);float g=smax(fabsf(len(sub(b,VV(0,2.35f,0)))-.62f)-.04f,b.y-2.35f,.03f);g=fminf(g,fmaxf(hypotf(r-.62f,b.y-2.36f)-.05f,-1));g=smin(g,cap(b,VV(0,0,0),VV(0,1.8f,0),.075f,.09f),.12f);g=smin(g,cap(b,VV(0,0,0),VV(0,.14f,0),.42f,.1f),.1f);if(g<d){d=g;*m=OR_;}}
  // colonnes
  {float cz=p.z-floorf((p.z-1.5f)/7.0f+.5f)*7.0f-1.5f;float ax=fabsf(p.x)-15.5f;float r=hypotf(ax,cz);float a=atan2f(cz,ax);e=(r-1.02f-.07f*cosf(a*8))*.9f;e=fminf(e,box(VV(ax,p.y,cz),VV(0,.6f,0),VV(1.5f,.6f,1.5f),.1f));if(e<d){d=e;*m=COL;}}
  return d;}
static V nor(V p,float e){int m;V n=VV(0,0,0);n=add(n,mul(VV(1,-1,-1),map(add(p,VV(e,-e,-e)),&m)));n=add(n,mul(VV(-1,-1,1),map(add(p,VV(-e,-e,e)),&m)));n=add(n,mul(VV(-1,1,-1),map(add(p,VV(-e,e,-e)),&m)));n=add(n,mul(VV(1,1,1),map(add(p,VV(e,e,e)),&m)));return nrm(n);}
static float shadow(V ro,V rd,float mxd,float k){float r=1,t=.045f;int m;for(int i=0;i<46&&t<mxd;i++){float d=map(add(ro,mul(rd,t)),&m);if(d<.0008f)return 0;r=fminf(r,k*d/t);t+=cl(d,.02f,1.6f);}return cl(r,0,1);}
typedef struct{const float*p[9];int w[9],h[9],n;const float*src;}Mip; static Mip MA,MB;
static void mip(Mip*M,const float*t,int w,int h){ if(M->src==t)return; M->src=t;M->p[0]=t;M->w[0]=w;M->h[0]=h;M->n=1; while(M->n<8&&w>32&&h>32){int W2=w/2,H2=h/2;float*q=malloc(sizeof(float)*3*W2*H2);const float*s=M->p[M->n-1];for(int y=0;y<H2;y++)for(int x=0;x<W2;x++)for(int c=0;c<3;c++)q[3*(y*(long)W2+x)+c]=.25f*(s[3*((long)(2*y)*w+2*x)+c]+s[3*((long)(2*y)*w+2*x+1)+c]+s[3*((long)(2*y+1)*w+2*x)+c]+s[3*((long)(2*y+1)*w+2*x+1)+c]);M->p[M->n]=q;w=W2;h=H2;M->w[M->n]=w;M->h[M->n]=h;M->n++;}}
static inline V bil(const float*t,int w,int h,float a,float b){a=cl(a*w-.5f,0,w-1.01f);b=cl(b*h-.5f,0,h-1.01f);int ia=a,ib=b;float fa=a-ia,fb=b-ib;const float*p=t+3*((long)ib*w+ia),*q=p+3*w;return VV(mx(mx(p[0],p[3],fa),mx(q[0],q[3],fa),fb),mx(mx(p[1],p[4],fa),mx(q[1],q[4],fa),fb),mx(mx(p[2],p[5],fa),mx(q[2],q[5],fa),fb));}
static V tapis(float x,float y,float fw){ // fw : taille d'un pixel sur le mur, en metres
  float u=U0+x/.012f,v=(8.2f-y)/.012f; Mip*M;float a; if(u>UCA+2&&u<UCB-2){M=&MB;a=(u-UCA)/(UCB-UCA);}else{M=&MA;a=(u-UA)/(UB-UA);} float b=v/500;
  float ps=fw/.012f*M->h[0]/500.f; float l=cl(log2f(fmaxf(ps*1.15f,1)),0,M->n-1.01f);int i=l;float f=l-i;V p=bil(M->p[i],M->w[i],M->h[i],a,b);if(f>.02f)p=mixv(p,bil(M->p[i+1],M->w[i+1],M->h[i+1],a,b),f);return p;}
static V vitrail(float x,float y){ // rosace : un groin au centre
  float r=hypotf(x,y),a=atan2f(y,x);if(r>4.6f)return VV(0,0,0);V c;float lead=1;
  if(r<1.35f){float e=hypotf(x*.84f,y);c=e<1.02f?VV(1.0f,.62f,.16f):VV(.75f,.08f,.10f);float n=hypotf((fabsf(x)-.42f)*1.25f,y*.9f);if(n<.25f)c=VV(.06f,.01f,.02f);lead*=ss(.02f,.07f,fabsf(e-1.02f));lead*=ss(.02f,.07f,fabsf(r-1.35f));}
  else{int n=r<3.0f?12:24;float k=a/6.2831853f*n;float fk=k-floorf(k)-.5f;int id=(int)floorf(k);float rr=r<3.0f?(r-1.35f)/1.65f:(r-3.0f)/1.6f;float pet=hypotf(fk*1.9f,(rr-.56f)*1.55f);float hh=hs(id+50,n);
    V p0=hh<.4f?VV(.85f,.10f,.12f):(hh<.7f?VV(1.0f,.58f,.14f):VV(.16f,.26f,.62f));c=pet<.72f?p0:VV(.30f,.06f,.12f);lead*=ss(.03f,.10f,fabsf(pet-.72f));lead*=ss(.015f,.05f,(.5f-fabsf(fk))*r*6.28f/n);lead*=ss(.02f,.07f,fabsf(r-3.0f));lead*=ss(.02f,.07f,fabsf(r-1.35f));}
  lead*=ss(4.6f,4.45f,r);return mul(c,lead*(.75f+.5f*vn(x*2.2f,y*2.2f)));}
static float PXA=.0005f; static float WASH=.35f,KEY=1,WIN=1,TOR=1;
static V shade(V ro,V rd,int depth,float*tout);
static V light(V p,V n,V v,V alb,float gl,float f0,int metal,float ks){
  V c=VV(0,0,0);
  // 1 : faisceau sur Kenny
  {V L=sub(VV(0,19,ZK-.6f),p);float d=len(L);V l=mul(L,1/d);float co=l.y;float sp=ss(.9885f,.9972f,co);float nl=dot(n,l);if(sp>0&&nl>0&&KEY>0){float s=p.z>4&&p.z<14&&fabsf(p.x)<3?shadow(add(p,mul(n,.028f)),l,3.2f,22):1;float k=KEY*sp*nl*s*1.9f;V h=nrm(add(l,v));float sg=powf(fmaxf(dot(n,h),0),gl)*ks;c=add(c,mul(mv(alb,VV(1.0f,.93f,.80f)),k*(metal?.25f:1)));c=add(c,mul(metal?alb:VV(1,.95f,.85f),sg*KEY*sp*s*3));}}
  // 2 : torches de part et d'autre de la tapisserie
  for(int i=0;i<2;i++){V lp=VV(i?12.6f:-12.6f,2.9f,3.4f);V L=sub(lp,p);float d2=dot(L,L),d=sqrtf(d2);V l=mul(L,1/d);float nl=dot(n,l);if(nl<=0)continue;float fl=.86f+.14f*sinf(T*11+i*3)*sinf(T*7.3f+i);float k=TOR*fl*17/(d2+7);if(k<.004f)continue;V h=nrm(add(l,v));float s=(p.z<13)?shadow(add(p,mul(n,.015f)),l,d-.4f,14):1;c=add(c,mul(mv(alb,VV(1.0f,.50f,.18f)),k*nl*s*(metal?.25f:1)));c=add(c,mul(mv(metal?alb:VV(1,1,1),VV(1,.55f,.22f)),powf(fmaxf(dot(n,h),0),gl)*ks*k*s));}
  // 3 : projecteurs des juges (devant, au-dessus)
  for(int i=0;i<3;i++){if(JL[i]<=0)continue;V lp=VV(jx[i]*.72f+(i-1)*.0f,jy[i]+8.6f,ZJ-8.0f);V L=sub(lp,p);float d=len(L);V l=mul(L,1/d);V ax=nrm(sub(VV(jx[i],jy[i]+2.6f*js[i]*.5f+.9f,ZJ-.6f),lp));float sp=ss(.955f,.985f,-dot(l,ax));float nl=dot(n,l);if(sp<=0||nl<=0)continue;float s=shadow(add(p,mul(n,.02f)),l,9.5f,18);V h=nrm(add(l,v));float k=JL[i]*sp*s*2.1f;c=add(c,mul(mv(alb,VV(1.0f,.80f,.55f)),k*nl*(metal?.3f:1)));c=add(c,mul(mv(metal?alb:VV(1,1,1),VV(1,.86f,.62f)),powf(fmaxf(dot(n,h),0),gl)*ks*k*1.6f));}
  // 4 : contre-jour de la rosace
  {V L=sub(VV(0,17.5f,ZB-.5f),p);float d2=dot(L,L),d=sqrtf(d2);V l=mul(L,1/d);float nl=dot(n,l);if(nl>0&&p.z<ZB-1){float s=p.z>13?shadow(add(p,mul(n,.03f)),l,12,8):1;float k=WIN*46/(d2+16);V h=nrm(add(l,v));c=add(c,mul(mv(alb,VV(1.0f,.42f,.34f)),k*nl*s));c=add(c,mul(mv(metal?alb:VV(1,1,1),VV(1,.5f,.38f)),powf(fmaxf(dot(n,h),0),gl)*ks*k*s*1.2f));}}
  // ambiance
  float up=.5f+.5f*n.y;V am=add(mul(VV(.020f,.024f,.036f),up),mul(VV(.030f,.017f,.010f),1-up));return add(c,mv(alb,am));}
static float ao(V p,V n){int m;float o=0,s=1;for(int i=1;i<=4;i++){float h=.05f*i*i;float d=map(add(p,mul(n,h)),&m);o+=(h-fminf(d,h))*s;s*=.55f;}return cl(1-1.5f*o,0.12f,1);}
static V shade(V ro,V rd,int depth,float*tout){
  // plans
  float tb=1e9f;int pm=0;V pn=VV(0,1,0);
  #define PL(tt,M,N) {float t_=(tt);if(t_>1e-3f&&t_<tb){tb=t_;pm=M;pn=N;}}
  if(rd.y<0)PL(-ro.y/rd.y,FL,VV(0,1,0)) if(rd.y>0)PL((YT-ro.y)/rd.y,PLAF,VV(0,-1,0)) if(rd.z<0)PL(-ro.z/rd.z,MUR,VV(0,0,1)) if(rd.z>0)PL((ZB-ro.z)/rd.z,VIT,VV(0,0,-1)) if(rd.x<0)PL((-HW-ro.x)/rd.x,MUR,VV(1,0,0)) if(rd.x>0)PL((HW-ro.x)/rd.x,MUR,VV(-1,0,0))
  float t=.02f;int m=0,hit=0;int N=depth?70:150;for(int i=0;i<N&&t<tb;i++){float d=map(add(ro,mul(rd,t)),&m);if(d<.0006f*t+.0003f){hit=1;break;}t+=d*.93f;}
  V p,n,col;V v=mul(rd,-1);
  if(hit){p=add(ro,mul(rd,t));n=nor(p,(m==CHEV?.007f:.0012f)+.0004f*t);float A=ao(p,n);V alb;float gl=20,ks=.05f;int metal=0;
    switch(m){case ROBE:{float w=fbm(p.x*3,p.y*3);alb=mul(fabsf(p.x)<2.5f?VV(.120f,.012f,.018f):VV(.017f,.014f,.020f),.7f+.6f*w);gl=9;ks=.006f;break;}
      case OEIL:alb=VV(.006f,.003f,.003f);gl=60;ks=.05f;break;
      case OR_:alb=VV(1.0f,.66f,.22f);gl=46;ks=1.1f;metal=1;break;case BOIS:{float g=fbm(p.x*1.4f+p.z*3,p.y*9);alb=mul(VV(.115f,.058f,.030f),.55f+.9f*g);gl=34;ks=.12f;break;}
      case PEAU:alb=VV(.165f,.072f,.036f);{V h=sub(p,VV(0,1.655f,ZK+.015f));if(h.y<-.035f&&h.z>.02f&&h.y>-.14f&&!(fabsf(h.y+.062f)<.010f&&fabsf(h.x)<.026f)){float k=ss(-.035f,-.06f,h.y);alb=mul(alb,1-.55f*k);}}gl=22;ks=.10f;break;case PULL:alb=VV(.020f,.019f,.024f);ks=.012f;gl=8;break;case JEAN:alb=VV(.050f,.090f,.150f);ks=.01f;break;case CHEV:alb=VV(.022f,.012f,.008f);ks=.010f;gl=9;break;case LUN:alb=VV(1,.72f,.3f);metal=1;ks=2.4f;gl=30;break;case CHAUS:alb=VV(.10f,.05f,.03f);break;
      default:{float a=p.y/1.25f;float jo=ss(.0f,.03f,fabsf(a-floorf(a)-.5f)<.485f?1:0);alb=mul(VV(.20f,.175f,.15f),(.6f+.7f*fbm(p.x*2+p.z*2,p.y*2))*(.6f+.4f*jo));}}
    col=light(p,n,v,alb,gl,.04f,metal,ks);if(m>=PEAU&&m<=CHAUS&&m!=COL&&m!=VIT){V fl=nrm(VV(.25f,.55f,1));col=add(col,mul(mv(alb,VV(1,.86f,.70f)),KEY*(m==PEAU?1.5f:m==CHEV?.8f:1.25f)*fmaxf(dot(n,fl),0)));}col=mul(col,A);if(m==OEIL){float f=fmaxf(dot(n,v),0);int ji=p.x<-3?0:p.x<3?1:2;col=add(col,mul(VV(1.0f,.20f,.03f),JL[ji]*(4.5f*powf(f,45)+.22f*powf(f,5))));}
    if(metal){V r=sub(rd,mul(n,2*dot(rd,n)));float e=ss(-.2f,.9f,r.y);V en=add(mul(VV(.11f,.052f,.030f),1-e),mul(VV(.17f,.12f,.10f),e));if(r.z>0){en=add(en,mul(VV(.5f,.20f,.15f),WIN*powf(fmaxf(dot(r,nrm(sub(VV(0,17.5f,ZB),p))),0),12)));}float jl=0;for(int i=0;i<3;i++)if(fabsf(p.x-jx[i])<2.6f)jl=JL[i];col=add(col,mul(mv(alb,en),A*(.35f+1.0f*jl)));}
  } else {t=tb;p=add(ro,mul(rd,t));n=pn;
    if(pm==FL){float a=p.x/1.6f,b=p.z/1.6f;int ck=((int)floorf(a)+(int)floorf(b))&1;float j=fminf(.5f-fabsf(a-floorf(a)-.5f),.5f-fabsf(b-floorf(b)-.5f));float ve=fbm(p.x*1.3f+3*vn(p.x*.6f,p.z*.6f),p.z*1.3f);V alb=mul(ck?VV(.040f,.035f,.033f):VV(.030f,.010f,.013f),(.6f+.8f*ve)*(j<.012f?.35f:1));int mm;float A=1;{float o=0;for(int i=1;i<=3;i++){float h=.14f*i;o+=h-fminf(map(add(p,VV(0,h,0)),&mm),h);}A=cl(1-.9f*o,.2f,1);}
      V nn=nrm(VV(.010f*(vn(p.x*7,p.z*7)-.5f),1,.010f*(vn(p.x*7+9,p.z*7)-.5f)));col=mul(light(p,nn,v,alb,60,.04f,0,.010f),A);if(depth==0){float f=.05f+.55f*powf(1-fmaxf(-dot(rd,n),0),4);V r=sub(rd,mul(nn,2*dot(rd,nn)));float tt;V rc=shade(add(p,VV(0,.004f,0)),r,1,&tt);col=add(col,mul(rc,f*(j<.012f?.3f:1)*(.75f+.4f*ve)));}}
    else if(pm==VIT){float y=p.y-17.5f;V g=vitrail(p.x,y);float r=hypotf(p.x,y);float a=p.y/1.1f;V alb=mul(VV(.13f,.115f,.10f),.6f+.7f*fbm(p.x*1.6f,p.y*1.6f));if(r<4.6f)col=mul(g,1.65f*WIN);else{col=mul(alb,.05f);if(r<5.3f){float rk=(r-4.95f)/.35f;col=add(col,mul(alb,.45f*WIN*(1-rk*rk)));}(void)a;}}
    else if(pm==PLAF)col=mul(VV(.010f,.0065f,.0065f),.4f+WIN*.6f);
    else {int tapw=(pm==MUR&&n.z>.5f);float fw=t*PXA/fmaxf(.35f,-rd.z);
      if(tapw&&p.y>2.2f+.035f*sinf(p.x*1.7f)&&p.y<8.2f&&fabsf(p.x)<19.4f){ // la tapisserie
        V tc=tapis(p.x,p.y,fw);float k=p.x*2.1f;float bend=ss(8.2f,5.0f,p.y);V nn=nrm(VV(.20f*bend*cosf(k+.6f*sinf(p.x*.7f)),.0f,1));float w=WASH*(.86f+.14f*nn.x/.2f*bend*.9f)*mx(1,ss(19,7,fabsf(p.x)),cl(1.35f-WASH,0,1));col=mul(tc,w);V l2=light(add(p,VV(0,0,.02f)),nn,v,tc,10,.04f,0,0.0f);col=add(col,mul(l2,1.05f));if(p.y>8.1f)col=mul(col,.6f);}
      else {float U=n.z>.5f?p.x:p.z;float ry=p.y/.95f;int iy=floorf(ry);float ux=U/1.9f+(iy&1)*.5f;int ix=floorf(ux);float j=fminf((.5f-fabsf(ry-iy-.5f))*.95f,(.5f-fabsf(ux-ix-.5f))*1.9f);float h=hs(ix,iy);float ve=fbm(U*2.3f,p.y*2.3f);V alb=mul(VV(.16f,.135f,.112f),(.55f+.35f*h+.5f*ve)*ss(.0f,.035f,j)*.9f+.06f);V nn=nrm(add(n,VV(.35f*(vn(U*5,p.y*5)-.5f),.35f*(vn(U*5+7,p.y*5)-.5f),0)));if(j<.05f)nn=nrm(add(nn,VV(0,(ry-iy>.5f?.5f:-.5f),0)));
        float sh=1;if(tapw&&fabsf(p.x)<19.6f&&p.y<2.2f&&p.y>1.6f)sh=mx(.35f,1,ss(2.2f,1.6f,p.y));if(tapw&&p.y>=8.2f&&p.y<8.36f&&fabsf(p.x)<19.8f){alb=VV(.30f,.17f,.05f);nn=nrm(VV(0,(p.y-8.28f)*12,1));}
        col=mul(light(p,nn,v,alb,14,.04f,0,.03f),sh);}
    }}
  *tout=t; return col;}
static V volume(V o,V r,float tt){V c=VV(0,0,0);
  if(KEY>0){float ox=o.x,oz=o.z-(ZK-.6f),R=2.3f;float A=r.x*r.x+r.z*r.z,Bq=ox*r.x+oz*r.z,C=ox*ox+oz*oz-R*R;float D=Bq*Bq-A*C;if(D>0&&A>1e-6f){float q=sqrtf(D);float t0=fmaxf(0,(-Bq-q)/A),t1=fminf(tt,(-Bq+q)/A);if(t1>t0){float st=(t1-t0)/18,S=0;for(int i=0;i<18;i++){V p=add(o,mul(r,t0+(i+.5f)*st));if(p.y>19||p.y<0)continue;float ra=(19-p.y)*.112f;float dx=hypotf(p.x,p.z-(ZK-.6f));if(dx<ra)S+=ss(0,.8f,1-dx/ra)*st*(.5f+1.0f*vn(p.x*1.2f+T*.12f,p.y*.8f-T*.18f+p.z*.5f));}{V hp=add(o,mul(r,tt));if(hp.y>.03f&&hp.y<2.0f&&hypotf(hp.x,hp.z-ZK)<.45f)S*=.34f;}c=mul(VV(1,.90f,.74f),S*.030f*KEY);}}}
  if(TOR>0)for(int i=0;i<2;i++){V b=VV(i?12.6f:-12.6f,2.5f,3.4f);for(int k=0;k<7;k++){float ph=T*(2.6f+.3f*k)+i*2+k*1.7f;float u=k/6.f;V f=add(b,VV(.16f*sinf(ph*2.1f)*(.3f+u),.05f+1.15f*u+.10f*sinf(ph*3.1f),.1f*cosf(ph*1.7f)));V l=sub(f,o);float tq=dot(l,r);if(tq<0||tq>tt+.4f)continue;float d2=dot(l,l)-tq*tq;float rr=mx(.34f,.07f,u);c=add(c,mul(mixv(VV(1.0f,.56f,.16f),VV(1,.24f,.04f),u),TOR*(.95f*expf(-d2/(rr*rr))+.020f*expf(-sqrtf(fmaxf(d2,0))*1.1f))));}}
  return c;}
// cam : pos, cible, focale ; g : WASH KEY WIN TOR J0 J1 J2
void salle(const float*cam,const float*g,float t,const float*tx,int tw,int th,const float*tc,int cw,int ch,const float*U,int W,int H,float*out){
  T=t;TX=tx;TWx=tw;THx=th;TC=tc;TCw=cw;TCh=ch;U0=U[0];UA=U[1];UB=U[2];UCA=U[3];UCB=U[4];WASH=g[0];KEY=g[1];WIN=g[2];TOR=g[3];JL[0]=g[4];JL[1]=g[5];JL[2]=g[6];
  V ro=VV(cam[0],cam[1],cam[2]),ta=VV(cam[3],cam[4],cam[5]);float foc=cam[6];PXA=2.f/(H*foc);mip(&MA,TX,TWx,THx);mip(&MB,TC,TCw,TCh);V fw=nrm(sub(ta,ro)),rt=nrm(crs(fw,VV(0,1,0))),up=crs(rt,fw);
  #define RAY(X,Y) nrm(add(mul(fw,foc),add(mul(rt,((X)/W*2-1)*(float)W/H),mul(up,1-(Y)/H*2))))
  float*L=malloc(sizeof(float)*W*H);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V r=RAY(x+.5f,y+.5f);float tt;V c=shade(ro,r,0,&tt);c=add(c,volume(ro,r,tt));float fo=1-expf(-tt*.0075f);c=add(mul(c,1-fo*.5f),mul(VV(.024f,.014f,.014f),fo*(WIN*.8f+.2f)));out[3*(y*W+x)]=c.x;out[3*(y*W+x)+1]=c.y;out[3*(y*W+x)+2]=c.z;L[y*W+x]=sqrtf(fmaxf(0,.3f*c.x+.59f*c.y+.11f*c.z));}
  // anticrenelage la ou ca tranche
  uint8_t*F=calloc(W*H,1);for(int y=1;y<H-1;y++)for(int x=1;x<W-1;x++){int i=y*W+x;float a=L[i];float d=fmaxf(fmaxf(fabsf(a-L[i-1]),fabsf(a-L[i+1])),fmaxf(fabsf(a-L[i-W]),fabsf(a-L[i+W])));if(d>.055f)F[i]=1;}
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++)if(F[y*W+x]){static const float ox[4]={.125f,.625f,.375f,.875f},oy[4]={.375f,.125f,.875f,.625f};V s=VV(0,0,0);for(int k=0;k<4;k++){V r=RAY(x+ox[k],y+oy[k]);float tt;V c=shade(ro,r,0,&tt);c=add(c,volume(ro,r,tt));float fo=1-expf(-tt*.0075f);c=add(mul(c,1-fo*.5f),mul(VV(.024f,.014f,.014f),fo*(WIN*.8f+.2f)));c=VV(fminf(c.x,2),fminf(c.y,2),fminf(c.z,2));s=add(s,c);}
    out[3*(y*W+x)]=s.x*.25f;out[3*(y*W+x)+1]=s.y*.25f;out[3*(y*W+x)+2]=s.z*.25f;}
  free(L);free(F);}
