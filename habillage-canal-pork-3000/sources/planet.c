// Fond spatial : planete Porkonia au lever du jour. planet W H focal cx.. -> float32 RGB lineaire sur stdout
// args: W H mode(0 perspective,1 equirect) focale(demi-hauteur=1) 9 floats base camera (droite, avant, haut) drift
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define VV(a,b,c)((V){a,b,c})
static inline V add(V a,V b){return VV(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return VV(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return VV(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));} static inline V mv(V a,V b){return VV(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline V cr(V a,V b){return VV(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline unsigned hh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float h3(int x,int y,int z){return (hh(x,y,z)&0xffffff)/16777216.f;}
static float no(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float u=p.x-X,v=p.y-Y,w=p.z-Z;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10);
#define M(a,b,t)((a)+((b)-(a))*(t))
 return M(M(M(h3(X,Y,Z),h3(X+1,Y,Z),u),M(h3(X,Y+1,Z),h3(X+1,Y+1,Z),u),v),M(M(h3(X,Y,Z+1),h3(X+1,Y,Z+1),u),M(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),u),v),w);}
static float fbm(V p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*no(p);p=VV(p.y*1.21f+p.z*1.62f+3.1f,p.z*1.21f-p.x*1.62f+1.7f,-p.y*1.62f+p.x*1.21f+9.2f);a*=.5;}return s;}
static float ridge(V p,int o){float a=.5,s=0;for(int i=0;i<o;i++){float n=1-fabsf(2*no(p)-1);s+=a*n*n;p=VV(p.y*1.21f+p.z*1.62f+3.1f,p.z*1.21f-p.x*1.62f+1.7f,-p.y*1.62f+p.x*1.21f+9.2f);a*=.5;}return s;}
static V SUN; static float RA=1.055f, H0=.0058f; // rayon atmosphere, echelle
static const V BR={5.8f,13.5f,33.1f}; // Rayleigh relatif
static float sph(V o,V d,float r,float*t1){float b=dot(o,d),c=dot(o,o)-r*r,q=b*b-c;if(q<0)return -1;q=sqrtf(q);*t1=-b+q;return -b-q;}
static float dens(V p){return expf(-(sqrtf(dot(p,p))-1)/H0);}
static V atm(V o,V d,float ta,float tb,V*tr){int N=40;float dt=(tb-ta)/N,od=0;V s=VV(0,0,0),m=VV(0,0,0);
 for(int i=0;i<N;i++){V p=add(o,mul(d,ta+dt*(i+.5f)));float de=dens(p)*dt;od+=de;float t1,t0;t0=sph(p,SUN,1.0f,&t1);float hit=0;float bb=dot(p,SUN);
  if(bb<0){V q=sub(p,mul(SUN,bb));float r=sqrtf(dot(q,q));hit=1-ss(.985f,1.004f,r);} 
  sph(p,SUN,RA,&t1);float os=0,ds=t1/6;for(int j=0;j<6;j++)os+=dens(add(p,mul(SUN,ds*(j+.5f))))*ds; 
  float O=od+os;V a=VV(expf(-BR.x*O*1.9f),expf(-BR.y*O*1.9f),expf(-BR.z*O*1.9f));a=mul(a,de*(1-hit));s=add(s,mv(a,BR));m=add(m,a);}
 float mu=dot(d,SUN);float pr=.0597f*(1+mu*mu),g=.80f,pm=.1194f*(1-g*g)*(1+mu*mu)/((2+g*g)*powf(1+g*g-2*g*mu,1.5f));
 *tr=VV(expf(-BR.x*od*1.9f),expf(-BR.y*od*1.9f),expf(-BR.z*od*1.9f));return add(mul(s,pr*34.f),mul(m,pm*34.f));}
static V star(V d,float px){V c=VV(0,0,0);float S=150;V p=mul(d,S);int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){int a=X+i,b=Y+j,e=Z+k;float h=h3(a,b,e);if(h<.982f)continue;V s=norm(VV(a+h3(a,b,e+77),b+h3(a+33,b,e),e+h3(a,b+51,e)));
  float dd=dot(sub(d,s),sub(d,s))/(px*px);if(dd>12)continue;float m=powf(h3(a+9,b+5,e),9)*4+.05f;float t=h3(a,b+2,e+8);V col=t<.3f?VV(1,.78f,.6f):t<.7f?VV(1,.96f,.9f):VV(.7f,.82f,1);c=add(c,mul(col,m*expf(-dd*1.6f)));}
 float g=fbm(VV(d.x*3+5,d.y*3,d.z*3),5),bd=expf(-powf((d.x*.45f+d.z*.8f-d.y*.2f)*2.6f,2));c=add(c,mul(VV(.030f,.024f,.034f),bd*powf(g,2)*2.0f));return c;}
static float pts(V p,float S,float dn,float fp,float*tn){p=mul(p,S);int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float r=fmaxf(.10f,fp*S*.75f),s=0;*tn=0;
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){int a=X+i,b=Y+j,e=Z+k;float h=h3(a,b,e);if(h>dn)continue;V c=VV(a+h3(a+5,b,e),b+h3(a,b+5,e),e+h3(a,b,e+5));V d=sub(p,c);
  float w=expf(-dot(d,d)/(r*r))*(.25f+3*powf(h3(a+7,b+3,e+1),4))*(.01f/(r*r));s+=w;}return s;}
int main(int n,char**v){int W=atoi(v[1]),H=atoi(v[2]),mode=atoi(v[3]);float F=atof(v[4]);float B[9];for(int i=0;i<9;i++)B[i]=atof(v[5+i]);float dr=n>14?atof(v[14]):0;
 V R=VV(B[0],B[1],B[2]),FW=VV(B[3],B[4],B[5]),U=VV(B[6],B[7],B[8]);
 // repere planete : le limbe passe a l'elevation EL devant la camera (+y), penche de TILT
 float AR=60*M_PI/180, EL=8.5f*M_PI/180, TL=-9*M_PI/180; // rayon angulaire du disque, elevation du limbe, inclinaison
 V nad=VV(sinf(TL)*sinf(AR-EL),cosf(AR-EL),-cosf(TL)*sinf(AR-EL)); // direction du centre de la planete
 float D=1/sinf(AR);V O=mul(nad,-D); // observateur, planete au centre
 { // soleil au ras du limbe, a droite de la couronne
  V up=norm(sub(VV(0,1,0),mul(nad,dot(VV(0,1,0),nad))));float az=9.6f*M_PI/180;V sd=cr(nad,up);V e=add(mul(up,cosf(az)),mul(sd,sinf(az)));if(e.x<0)e=add(mul(up,cosf(az)),mul(sd,-sinf(az)));
  float a=AR+.55f*M_PI/180;SUN=norm(add(mul(nad,cosf(a)),mul(e,sinf(a))));}
 if(mode==2){printf("%f %f %f\n",SUN.x,SUN.y,SUN.z);return 0;}
 float*o=malloc(12*(size_t)W*H);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V d;float px;
  if(mode==0){float a=((x+.5f)/W*2-1)*W/H,b=1-(y+.5f)/H*2;d=norm(add(mul(FW,F),add(mul(R,a),mul(U,b))));px=1.7f/(H*F);}
  else{float a=((x+.5f)/W-.5f)*2*M_PI,b=(.5f-(y+.5f)/H)*M_PI;d=VV(sinf(a)*cosf(b),cosf(a)*cosf(b),sinf(b));px=.004f;}
  float t1,t0=sph(O,d,1,&t1),a1,a0=sph(O,d,RA,&a1);V c=VV(0,0,0);
  if(t0>0){V p=add(O,mul(d,t0));float mu=dot(p,SUN);V q=add(p,VV(dr,0,0));
   float land=fbm(add(mul(q,3.1f),VV(4.2f,1.3f,7.7f)),7);float L=ss(.485f,.505f,land);
   V w=add(mul(q,5.5f),mul(VV(fbm(mul(q,9),4)-.5f,fbm(add(mul(q,9),VV(5,5,5)),4)-.5f,fbm(add(mul(q,9),VV(9,2,1)),4)-.5f),2.2f));
   float cd=fbm(w,9);float C=ss(.47f,.66f,cd);
   float cs=ss(.47f,.66f,fbm(add(w,mul(SUN,.09f)),6));
   float nl=ss(-.02f,.30f,mu)*.9f; float tw=ss(-.06f,.10f,mu);
   V warm=VV(1.0f,.52f+.4f*ss(0,.3f,mu),.26f+.6f*ss(0,.35f,mu));
   V g=mul(VV(.05f+.05f*L,.075f+.03f*L,.13f-.06f*L),nl);
   V cc=mul(VV(.95f,.93f,.9f),nl*(1-.55f*cs)+tw*.10f*C);
   c=mv(add(mul(g,1-C),mul(cc,C)),mul(warm,3.2f));
   // nuit : villes
   float ng=1-ss(-.10f,.02f,mu);
   if(ng>0){float dens1=ss(.40f,.68f,fbm(add(mul(q,11),VV(1,8,3)),4))*L+.25f*expf(-powf((land-.495f)*60,2));
    float r1=powf(ridge(mul(q,30),4),6)*4.f, r2=powf(ridge(add(mul(q,95),VV(3,3,3)),3),6)*3.f;
    float fp=t0*px/fmaxf(.12f,-dot(d,p));float tn;float den=cl(dens1*(.05f+r1*.8f+r2*.45f),0,1);
    float cty=pts(q,900,den*.75f,fp,&tn)*9+pts(q,2100,den*1.0f,fp,&tn)*5+pts(q,330,den*.35f,fp,&tn)*9+den*.10f; cty*=(1-.88f*C);
    float hh1=no(mul(q,60));V k=hh1>.72f?VV(1,.82f,.62f):VV(1,.56f,.20f);
    c=add(c,mul(k,cty*ng*1.5f));c=add(c,mul(VV(.010f,.020f,.046f),(C*(1.25f-.8f*cs)+.16f)*ng*1.5f));}
   }
  else{c=star(d,px);}
  if(a1>0&&(a0>0||1)){float e=t0>0?t0:a1;if(a0>=0||t0>0){V tr;V s=atm(O,d,fmaxf(a0,0),e,&tr);c=add(mv(c,tr),s);
    // airglow
    if(t0<0){float b=dot(O,d);float m=sqrtf(dot(O,O)-b*b)-1;c=add(c,mul(VV(.02f,.055f,.035f),.35f*expf(-powf((m-.021f)/.003f,2))));}}}
  float*q=o+3*((size_t)y*W+x);q[0]=c.x;q[1]=c.y;q[2]=c.z;}
 fwrite(o,12,(size_t)W*H,stdout);}
