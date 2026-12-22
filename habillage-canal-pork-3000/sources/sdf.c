// champ de distance de la tete du vaisseau-cochon. Repere : x droite, y profondeur (le visage regarde vers -y), z haut.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{float x,y,z;}V;
static inline float L(float x,float y,float z){return sqrtf(x*x+y*y+z*z);}
static float cl(float x){return x<0?0:x>1?1:x;}
static float ell(V p,float cx,float cy,float cz,float rx,float ry,float rz){float x=p.x-cx,y=p.y-cy,z=p.z-cz;
 float a=L(x/rx,y/ry,z/rz),b=L(x/rx/rx,y/ry/ry,z/rz/rz);return b<1e-6f?-fminf(rx,fminf(ry,rz)):a*(a-1)/b;}
static float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
static float smax(float a,float b,float k){return -smin(-a,-b,k);}
// distance approchee a un cylindre elliptique d'axe y
static float ecyl(V p,float cx,float cz,float rx,float rz,float y0,float y1,float r){
 float x=(p.x-cx),z=(p.z-cz);float a=sqrtf(x*x/rx/rx+z*z/rz/rz),b=sqrtf(x*x/rx/rx/rx/rx+z*z/rz/rz/rz/rz);
 float d=b<1e-6f?-fminf(rx,rz):a*(a-1)/b;d+=r;float e=fabsf(p.y-.5f*(y0+y1))-.5f*fabsf(y1-y0)+r;
 return fminf(fmaxf(d,e),0)+sqrtf(fmaxf(d,0)*fmaxf(d,0)+fmaxf(e,0)*fmaxf(e,0))-r;}
static float head(V p){float ax=fabsf(p.x);V q={ax,p.y,p.z};
 float d=ell(q,0,.35f,.42f,2.28f,2.0f,2.0f);
 d=smin(d,ell(q,1.28f,-.55f,-.55f,1.08f,1.05f,1.0f),.7f);       // joues
 d=smin(d,ell(q,0,-.70f,-1.18f,1.45f,.92f,.66f),.6f);           // menton
 d=smin(d,ell(q,0,-1.1f,-.05f,1.25f,.95f,1.0f),.45f);         // base du groin
 // arcades
 d=smin(d,ell(q,.95f,-1.15f,1.52f,.62f,.42f,.24f),.28f);
 // orbites
 d=smax(d,-ell(q,.92f,-1.72f,1.02f,.43f,.40f,.50f),.10f);
 // sourire : une rainure sous le groin
 {float x=ax,z=p.z; float zz=-1.02f+.20f*x*x; float g=sqrtf((z-zz)*(z-zz)*1.0f)-.035f; float m=fmaxf(g,fmaxf(x-1.12f,p.y+.2f)); d=smax(d,-m,.05f);}
 // oreilles : lames epaisses inclinees vers l'avant
 {float x=ax-1.55f,y=p.y-.05f,z=p.z-1.72f; float c=cosf(.60f),t=sinf(.60f); float X=c*x-t*z, Z=t*x+c*z;
  float zp=fmaxf(Z,0),u=cl(zp/1.52f); float w=.70f*sqrtf(fmaxf(1-powf(u,1.7f),0))*(1-.18f*u); float Y=y+.10f*zp+.34f*zp*zp;
  float e=fmaxf(fabsf(X+.05f*zp)-w,fmaxf(-Z-.45f,Z-1.5f))*.62f; float th=(fabsf(Y)-.15f)*.72f; float o=smax(e,th,.22f);
  V r={X+.05f*zp,Y+.17f,Z}; o=smax(o,-ell(r,0,-.02f,.50f,.46f,.17f,.80f)*.7f,.08f);
  d=smin(d,o,.26f);}
 d=smax(d,-ecyl(q,.5f,-.1f,.34f,.54f,-4,-.35f,.02f),.03f);
 // logement du groin (jeu mecanique)
 d=smax(d,-ecyl(q,0,-.1f,1.12f,.90f,-3.4f,-1.55f,.03f),.04f);
 return d;}
static float snout(V p){float ax=fabsf(p.x);V q={ax,p.y,p.z};
 float d=ecyl(q,0,-.1f,1.06f,.84f,-2.45f,-1.2f,.13f);
 float gr=ecyl(q,0,-.1f,1.10f,.88f,-2.05f,-1.98f,.01f), gi=ecyl(q,0,-.1f,1.00f,.78f,-2.3f,-1.7f,.01f);
 d=smax(d,-fmaxf(gr,-gi),.02f);
 // cuvette legere de la face avant
 d=smax(d,-ell(q,0,-2.62f,-.1f,.92f,.26f,.70f),.05f);
 d=smax(d,-ecyl(q,.5f,-.1f,.335f,.535f,-4,-.9f,.02f),.05f);      // narines
 return d;}
int main(int c,char**v){int w=atoi(v[1]);float h=atof(v[2]);float x0=atof(v[3]),x1=atof(v[4]),y0=atof(v[5]),y1=atof(v[6]),z0=atof(v[7]),z1=atof(v[8]);
 int nx=(x1-x0)/h+1,ny=(y1-y0)/h+1,nz=(z1-z0)/h+1;fwrite(&nx,4,1,stdout);fwrite(&ny,4,1,stdout);fwrite(&nz,4,1,stdout);
 float*b=malloc(sizeof(float)*(size_t)nx*ny*nz);
 #pragma omp parallel for
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){V p={x0+i*h,y0+j*h,z0+k*h};b[((size_t)i*ny+j)*nz+k]=w?snout(p):head(p);}
 fwrite(b,4,(size_t)nx*ny*nz,stdout);}
