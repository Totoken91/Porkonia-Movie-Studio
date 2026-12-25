// post.c : passe finale en une fois (lumiere, or, halos, matieres, etalonnage pellicule)
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static float G[256]; static uint8_t O[4097]; static int ok=0;
static void ini(){ for(int i=0;i<256;i++) G[i]=powf(i/255.f,2.2f); for(int i=0;i<=4096;i++) O[i]=0; ok=1; }
static inline uint32_t h3(uint32_t a,uint32_t b,uint32_t c){ uint32_t h=a*374761393u+b*668265263u+c*2147483647u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline float cl(float x,float a,float b){ return x<a?a:x>b?b:x; }
static inline float ss(float a,float b,float x){ x=cl((x-a)/(b-a),0,1); return x*x*(3-2*x); }
static inline void bil(const float*m,int w,int h,float u,float v,float*o){ u=cl(u,0,w-1.001f); v=cl(v,0,h-1.001f); int x=u,y=v; float a=u-x,b=v-y; const float*p=m+3*(y*w+x),*q=p+3*w; float k0=(1-a)*(1-b),k1=a*(1-b),k2=(1-a)*b,k3=a*b; for(int c=0;c<3;c++) o[c]=p[c]*k0+p[c+3]*k1+q[c]*k2+q[c+3]*k3; }
// P: 0..8 M ecran->monde ; 9 t ; 10 or ; 11 balayage ; 12 grain ; 13 vignette ; 14 aberration ; 15 nettete ; 16 contraste ; 17 saturation ; 18 barre(px) ; 19 graine ; 20 flash ; 21..23 ombre ; 24..26 lumiere
void passe(const uint8_t*I,const float*L,int lw,int lh,const float*B,const float*Ad,int aw,int ah,const float*P,int W,int H,uint8_t*out){
  if(!ok) ini(); float t=P[9]; int bar=(int)P[18]; uint32_t sd=(uint32_t)P[19];
  for(int y=0;y<H;y++){ uint8_t*o=out+3*(size_t)y*W;
    if(y<bar||y>=H-bar){ for(int i=0;i<3*W;i++) o[i]=0; continue; }
    float ry=(y-H*.5f)/(H*.5f); int y0=y>0?y-1:0,y1=y<H-1?y+1:y; const uint8_t*r0=I+3*(size_t)y*W,*ru=I+3*(size_t)y0*W,*rd=I+3*(size_t)y1*W;
    for(int x=0;x<W;x++,o+=3){ float rx=(x-W*.5f)/(W*.5f),r2=rx*rx+ry*ry*.6f; float c[3],m[3];
      int xl=x>0?x-1:0,xr=x<W-1?x+1:x;
      float ca=P[14]*rx*r2; float fx=cl(x+ca,0,W-1.01f),bx=cl(x-ca,0,W-1.01f); int fi=fx,bi=bx; float fa=fx-fi,ba=bx-bi;
      c[0]=G[r0[3*fi]]*(1-fa)+G[r0[3*fi+3]]*fa; c[1]=G[r0[3*x+1]]; c[2]=G[r0[3*bi+2]]*(1-ba)+G[r0[3*bi+5]]*ba;
      float n=(G[ru[3*x+1]]+G[rd[3*x+1]]+G[r0[3*xl+1]]+G[r0[3*xr+1]])*.25f, hf=c[1]-n; for(int k=0;k<3;k++) c[k]=fmaxf(0,c[k]+hf*P[15]);
      bil(L,lw,lh,(x+.5f)*lw/W-.5f,(y+.5f)*lh/H-.5f,m); float lum=.3f*c[0]+.59f*c[1]+.11f*c[2];
      { float f=1+.55f*expf(-lum*lum*160); for(int k=0;k<3;k++) m[k]*=f; }
      if(P[10]>0){ float q=P[6]*x+P[7]*y+P[8],wx=(P[0]*x+P[1]*y+P[2])/q,wy=(P[3]*x+P[4]*y+P[5])/q;
        float g=ss(.20f,.42f,c[0])*ss(.50f,.60f,c[1]/(c[0]+.01f))*ss(.50f,.28f,c[2]/(c[0]+.01f));                // fil d'or
        float d=(wx*.82f+wy*.57f-P[11])/110.f, ba2=expf(-d*d); float sp=lum*lum*ba2*.55f;
        if(g>.02f){ uint32_t h=h3((int)floorf(wx*.95f)+90000,(int)floorf(wy*.95f)+90000,7); float a=(h&1023)/1023.f,f=1.3f+((h>>10)&255)/255.f*2.4f; float s=sinf(a*6.283f+t*f+wx*.013f); s=s>0?powf(s,26):0; g*=P[10]; float e=g*(.30f*ba2+.10f)*(.5f+6*fmaxf(hf,0)+lum)+g*s*(1.1f+5*lum)*((h>>20&3)==0); c[0]+=e*1.0f; c[1]+=e*.78f; c[2]+=e*.36f; }
        for(int k=0;k<3;k++) c[k]+=sp; }
      float b[3],a[3]; bil(B,lw,lh,(x+.5f)*lw/W-.5f,(y+.5f)*lh/H-.5f,b); bil(Ad,aw,ah,(x+.5f)*aw/W-.5f,(y+.5f)*ah/H-.5f,a);
      float vg=1-P[13]*ss(.25f,1.55f,r2); 
      for(int k=0;k<3;k++){ float v=c[k]*m[k]*vg+b[k]+a[k]+P[20]; if(v>.62f) v=.62f+.38f*(1-expf(-(v-.62f)/.38f)); c[k]=v; }
      lum=.3f*c[0]+.59f*c[1]+.11f*c[2]; for(int k=0;k<3;k++) c[k]=powf(fmaxf(lum+(c[k]-lum)*P[17],0),1/2.2f);
      lum=.3f*c[0]+.59f*c[1]+.11f*c[2]; float sh=(1-lum)*(1-lum),hi=lum*lum; uint32_t h=h3(x,y,sd); float gr=(((h&255)+((h>>8)&255)+((h>>16)&255))/382.5f-1)*P[12]*(.35f+1.3f*lum*(1-lum)*2);
      for(int k=0;k<3;k++){ float v=c[k]; float s=v*v*(3-2*v); v+=(s-v)*P[16]; v+=P[21+k]*sh+P[24+k]*hi+gr; o[k]=(uint8_t)(cl(v,0,1)*255+.5f); } } } }
// disques lumineux : x,y,rayon,r,g,b,creux
void disques(float*A,int w,int h,const float*D,int n){ for(int i=0;i<n;i++){ const float*d=D+7*i; float r=d[2]; int x0=fmaxf(0,d[0]-r-1),x1=fminf(w-1,d[0]+r+1),y0=fmaxf(0,d[1]-r-1),y1=fminf(h-1,d[1]+r+1);
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float q=hypotf(x-d[0],y-d[1])/r; if(q>=1) continue; float k=d[6]>0?ss(1,.86f,q)*(.55f+.45f*q*q):(1-q*q)*(1-q*q); float*p=A+3*(y*w+x); p[0]+=d[3]*k;p[1]+=d[4]*k;p[2]+=d[5]*k; } } }
