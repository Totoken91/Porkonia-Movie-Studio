// brod.c : moteur de broderie. Prend une liste d'elements (aplats en point couche, traits en point de tige, reserves de lin,
// fils libres, aiguille) en unites tapisserie et rend l'image avec le relief des fils, eclairee en lumiere rasante.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define HD 16
#define NT 1024
static float NZ[NT*NT]; static int init_=0; static uint8_t GAM[4097];
static inline float cl(float x,float a,float b){return x<a?a:(x>b?b:x);}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float fr(float x){return x-floorf(x);}
static inline uint32_t hu(int a,int b){uint32_t h=(uint32_t)a*374761393u+(uint32_t)b*668265263u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float hs(int a,int b){return (hu(a,b)&0xffff)/65535.0f;}
static inline float nz(float x,float y){ // bruit bilineaire, periode 1024, valeurs -1..1
  float fx=floorf(x),fy=floorf(y);int ix=(int)fx&(NT-1),iy=(int)fy&(NT-1),jx=(ix+1)&(NT-1),jy=(iy+1)&(NT-1);x-=fx;y-=fy;
  x=x*x*(3-2*x);y=y*y*(3-2*y);
  float a=NZ[iy*NT+ix],b=NZ[iy*NT+jx],c=NZ[jy*NT+ix],d=NZ[jy*NT+jx];return (a+(b-a)*x)*(1-y)+(c+(d-c)*x)*y;}
static inline float sn(float x){ // sinus rapide, x en tours
  x=x-floorf(x+0.5f);float y=x*(8-16*fabsf(x));return y*(0.775f+0.225f*fabsf(y));}
static void ini(){ if(init_)return; for(int i=0;i<NT*NT;i++)NZ[i]=hs(i%NT,i/NT)*2-1; for(int i=0;i<=4096;i++){float v=i/4096.0f;v=v<=0.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-0.055f;GAM[i]=(uint8_t)(v*255+0.5f);} init_=1;}
typedef struct{float r,g,b,h;}Px;
// cam: [0..5] ecran->monde affine (x=a*sx+b*sy+c ; y=d*sx+e*sy+f), [6..7] perspective, [8] temps des plis, [9] force plis, [10] lin r,g,b...
int render(const float*D,int nf,const float*C,int W,int H,int S,uint8_t*out,float bright){
  ini(); int w=W*S,h=H*S; static Px*B=0; static int32_t*I=0; static long cap=0;
  if((long)w*h>cap){cap=(long)w*h;free(B);free(I);B=aligned_alloc(64,((cap*sizeof(Px))+63)/64*64);I=aligned_alloc(64,((cap*4)+63)/64*64);}
  // index des elements
  int ne=0;for(int p=0;p<nf;){ne++;p+=HD+2*(int)D[p+1];}
  int*E=malloc(sizeof(int)*(ne+1));{int k=0;for(int p=0;p<nf;){E[k++]=p;p+=HD+2*(int)D[p+1];}}
  // monde -> ecran
  float a=C[0],b=C[1],c=C[2],d=C[3],e=C[4],f=C[5],g6=C[6],g7=C[7];
  // matrice M=[a b c; d e f; g6 g7 1] ecran->monde ; inverse
  float i00=e-f*g7,i01=c*g7-b,i02=b*f-c*e,i10=f*g6-d,i11=a-c*g6,i12=c*d-a*f,i20=d*g7-e*g6,i21=b*g6-a*g7,i22=a*e-b*d;
  int np=0;for(int k=0;k<ne;k++)np+=(int)D[E[k]+1];
  float*P=malloc(sizeof(float)*2*(np+1));int*Q=malloc(sizeof(int)*(ne+1));float*BB=malloc(sizeof(float)*4*(ne+1));
  {int q=0;for(int k=0;k<ne;k++){const float*el=D+E[k];int n=(int)el[1];Q[k]=q;float x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
    for(int i=0;i<n;i++){float X=el[HD+2*i],Y=el[HD+2*i+1];float z=i20*X+i21*Y+i22;float sx=(i00*X+i01*Y+i02)/z*S,sy=(i10*X+i11*Y+i12)/z*S;P[2*q]=sx;P[2*q+1]=sy;q++;
      if(sx<x0)x0=sx;if(sx>x1)x1=sx;if(sy<y0)y0=sy;if(sy>y1)y1=sy;}
    BB[4*k]=x0;BB[4*k+1]=y0;BB[4*k+2]=x1;BB[4*k+3]=y1;}}
  float pxu=S/sqrtf(fabsf(a*e-b*d)); // pixels SS par unite
  float lodL=ss(1.6f,4.0f,1.15f*pxu), ia=a/S,ib=b/S,id=d/S,ie=e/S,ig=g6/S,ih=g7/S;
  const int BH=48;int nb=(h+BH-1)/BH;
  #pragma omp parallel for schedule(dynamic,1)
  for(int bi=0;bi<nb;bi++){int yA=bi*BH,yB=yA+BH<h?yA+BH:h;
    float xs[512];
    for(int y=yA;y<yB;y++){Px*r=B+(long)y*w;int32_t*ir=I+(long)y*w;
      for(int x=0;x<w;x++){float z=1/(ig*x+ih*y+1);float X=(ia*x+ib*y+c)*z,Y=(id*x+ie*y+f)*z;
        // lin : armure toile
        float p=1/1.15f,wx=X*p+0.16f*nz(Y*0.09f,X*0.021f),wy=Y*p+0.16f*nz(X*0.09f+77,Y*0.021f);
        float cx=floorf(wx),cy=floorf(wy);int cix=(int)cx,ciy=(int)cy;float fx=(wx-cx)*2-1,fy=(wy-cy)*2-1;
        int ov=(cix+ciy)&1;float ac=ov?fx:fy,al=ov?fy:fx;float hv=ov?hs(cix,91):hs(ciy,37);
        float prof=1-ac*ac*(0.75f+0.25f*hv);float bul=1-0.55f*al*al;float hh=prof*bul;
        float tn=0.93f+0.12f*hv+0.05f*nz(X*0.35f,Y*0.35f);
        float gr=0.80f+0.20f*hh; gr=0.93f+(gr-0.93f)*lodL;
        float st=nz(X*0.011f+3,Y*0.013f+9)*0.055f+nz(X*0.045f,Y*0.05f+40)*0.028f;
        float t=tn*gr*(1+st);
        r[x].r=C[10]*t;r[x].g=C[11]*t*(1-0.25f*fabsf(st));r[x].b=C[12]*t*(1-0.9f*fabsf(st));r[x].h=hh*0.26f*lodL;ir[x]=0;}
    }
    for(int k=0;k<ne;k++){const float*el=D+E[k];int ty=(int)el[0],n=(int)el[1];float*pp=P+2*Q[k];float*bb=BB+4*k;
      float wd=el[11]*pxu*0.5f+2;if(ty==1||ty==2||ty==5)wd=0;
      if(bb[3]+wd<yA||bb[1]-wd>=yB||bb[2]+wd<0||bb[0]-wd>=w||n<2)continue;
      float cr=el[2],cg=el[3],cb=el[4],ox=el[5],oy=el[6],ca=cosf(el[7]),sa=sinf(el[7]),tw=el[8],prg=el[9];int seed=(int)el[10];float e1=el[11],e2=el[12],e3=el[13],e4=el[14];
      if(prg<=0)continue;
      float lod=ss(1.4f,3.4f,tw*pxu);
      if(ty==1||ty==2||ty==5){
        float vm=0,vn=1;int nth=1;
        if(ty==1&&prg<1){vm=1e9;vn=-1e9;for(int i=0;i<n;i++){float X=el[HD+2*i]-ox,Y=el[HD+2*i+1]-oy;float v=-X*sa+Y*ca;if(v<vm)vm=v;if(v>vn)vn=v;}nth=(int)((vn-vm)/tw)+1;}
        int y0=(int)fmaxf(yA,floorf(bb[1])),y1=(int)fminf(yB-1,ceilf(bb[3]));
        for(int y=y0;y<=y1;y++){int nx=0;float yc=y+0.5f;
          for(int i=0,j=n-1;i<n;j=i++){float ay=pp[2*j+1],by=pp[2*i+1];if((ay<=yc)!=(by<=yc)&&nx<510){xs[nx++]=pp[2*j]+(yc-ay)/(by-ay)*(pp[2*i]-pp[2*j]);}}
          for(int i=1;i<nx;i++){float v=xs[i];int j=i-1;while(j>=0&&xs[j]>v){xs[j+1]=xs[j];j--;}xs[j+1]=v;}
          Px*r=B+(long)y*w;int32_t*ir=I+(long)y*w;
          for(int q=0;q+1<nx;q+=2){int xa=(int)fmaxf(0,ceilf(xs[q]-0.5f)),xb=(int)fminf(w-1,floorf(xs[q+1]-0.5f));
            for(int x=xa;x<=xb;x++){float z=1/(ig*x+ih*y+1);float X=(ia*x+ib*y+c)*z,Y=(id*x+ie*y+f)*z;
              if(ty==2){ // reserve : lin nu (cache ce qu'il y a dessous)
                float wx=X/1.15f,wy=Y/1.15f;float cx=floorf(wx),cy=floorf(wy);int ov=((int)cx+(int)cy)&1;float fx=(wx-cx)*2-1,fy=(wy-cy)*2-1;float ac=ov?fx:fy,al=ov?fy:fx;float hv=ov?hs((int)cx,91):hs((int)cy,37);
                float hh=(1-ac*ac*(0.75f+0.25f*hv))*(1-0.55f*al*al);float t=(0.93f+0.12f*hv)*(0.93f+(0.80f+0.20f*hh-0.93f)*lodL);
                r[x].r=cr*t;r[x].g=cg*t;r[x].b=cb*t;r[x].h=hh*0.26f*lodL;ir[x]=0;continue;}
              float lx=X-ox,ly=Y-oy;float u=lx*ca+ly*sa,v=-lx*sa+ly*ca;
              if(ty==5){ // metal (aiguille) : e1 = demi-largeur
                float dd=cl(v/e1,-1,1);float s1=expf(-(dd+0.35f)*(dd+0.35f)*14),s2=0; (void)s2;float k0=0.30f+0.55f*(1-dd*dd)+1.1f*s1;
                r[x].r=cr*k0;r[x].g=cg*k0;r[x].b=cb*k0;r[x].h=0;ir[x]=-2;continue;}
              float vv=v+tw*0.38f*nz(u*0.045f+seed,v*0.05f)+tw*0.12f*nz(u*0.3f,v*0.2f+seed);
              float q0=vv/tw,qi=floorf(q0);int id0=(int)qi;
              if(prg<1){float rel=(v-vm)/tw;float cur=prg*(nth+1);if(rel>cur)continue;}
              float c0=(q0-qi)*2-1;float pr=sqrtf(fmaxf(0,1-c0*c0*0.94f));
              float hc=hs(id0,seed);
              float tw2=sn(u*0.42f+c0*0.32f+hc*7);        // torsion de la laine
              float fz=pxu*tw>14?ss(14,40,pxu*tw):0; float fb=fz>0?fz*(0.55f*nz(u*0.55f+hc*90,v*5.5f+u*0.9f)+0.45f*nz(u*1.3f+hc*50,v*11.f-u*1.4f)):0;
              float P0=e2>0?e2:14.0f;float uu=(u+1.3f*nz(v*0.07f,seed*3.1f))/P0+0.37f;float ku=(uu-floorf(uu)-0.5f)*P0/tw;float ak=fabsf(ku);
              float hgt,alb;float edge;
              if(e2>=0&&ak<0.62f){float c1=ak/0.62f;float p1=sqrtf(1-c1*c1*0.95f);hgt=0.62f+0.72f*p1;float t3=sn(v*0.42f+ku*0.4f);alb=(0.70f+0.36f*p1)*(1+0.07f*t3)*1.04f;
                float tie=fr(v/(tw*3.7f)+0.5f*((int)floorf(uu)&1)+0.13f*seed);if(tie<0.16f){alb*=0.80f;hgt-=0.35f;} }
              else{float pin=e2>=0?0.45f*expf(-(ak-0.62f)*1.7f):0;hgt=pr*(1-pin);alb=(0.56f+0.48f*pr)*(1+0.075f*tw2)*(1-0.45f*pin);}
              edge=0.86f+0.28f*hc; float dye=1+0.10f*nz(lx*0.021f+seed*1.7f,ly*0.024f)+0.05f*nz(id0*0.31f,u*0.03f+seed);
              alb=1+(alb-0.90f)*lod-0.06f; if(alb<0.12f)alb=0.12f; alb*=1+0.20f*fb; hgt+=0.10f*fb;
              alb*=(1+(edge-1)*(0.35f+0.65f*lod))*dye; float hu_=(hs(id0,seed+5)-0.5f)*0.07f;
              r[x].r=cr*alb*(1+hu_);r[x].g=cg*alb;r[x].b=cb*alb*(1-hu_);r[x].h=0.30f+hgt*tw*0.55f*lod;ir[x]=k+1;}
          }}
      } else if(ty==6){ // ombre douce : distance minimale a la ligne
        float hw=e1; float m=hw*pxu+2; static __thread float*DM=0; static __thread long dc=0; if((long)w*BH>dc){dc=(long)w*BH;free(DM);DM=malloc(dc*4);}
        int X0=(int)fmaxf(0,floorf(bb[0]-m)),X1=(int)fminf(w-1,ceilf(bb[2]+m)),Y0=(int)fmaxf(yA,floorf(bb[1]-m)),Y1=(int)fminf(yB-1,ceilf(bb[3]+m));
        for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++)DM[(long)(y-yA)*w+x]=1e9f;
        for(int i=0;i+1<n;i++){float ax=pp[2*i],ay=pp[2*i+1],bx=pp[2*i+2],by=pp[2*i+3];float dx=bx-ax,dy=by-ay,l2=dx*dx+dy*dy+1e-9f;
          int y0=(int)fmaxf(Y0,floorf(fminf(ay,by)-m)),y1=(int)fminf(Y1,ceilf(fmaxf(ay,by)+m)),x0=(int)fmaxf(X0,floorf(fminf(ax,bx)-m)),x1=(int)fminf(X1,ceilf(fmaxf(ax,bx)+m));
          for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float t=cl(((x-ax)*dx+(y-ay)*dy)/l2,0,1);float ex=x-ax-t*dx,ey=y-ay-t*dy;float d2=ex*ex+ey*ey;float*q=DM+(long)(y-yA)*w+x;if(d2<*q)*q=d2;}}
        for(int y=Y0;y<=Y1;y++){Px*r=B+(long)y*w;for(int x=X0;x<=X1;x++){float dd=sqrtf(DM[(long)(y-yA)*w+x])/pxu;if(dd<hw){float o=1-e4*(1-ss(0,hw,dd));r[x].r*=o;r[x].g*=o;r[x].b*=o;}}}
      } else { // traits : 3 point de tige, 4 fil libre, 6 ombre douce
        float hw=e1*0.5f;float L=e2>0?e2:e1*2.35f;float s0=e3;float tot=0;
        if(prg<1){for(int i=0;i+1<n;i++)tot+=hypotf(el[HD+2*i+2]-el[HD+2*i],el[HD+2*i+3]-el[HD+2*i+1]);}
        float smax=prg<1?tot*prg:1e9f;float acc=0;float lw=ss(1.2f,3.4f,e1*pxu);
        for(int i=0;i+1<n;i++){float ax=el[HD+2*i],ay=el[HD+2*i+1],bx=el[HD+2*i+2],by=el[HD+2*i+3];float dx=bx-ax,dy=by-ay;float len=sqrtf(dx*dx+dy*dy);if(len<1e-6f)continue;
          if(acc>smax)break; float mxx=len; if(acc+len>smax)mxx=smax-acc;
          float sx0=pp[2*i],sy0=pp[2*i+1],sx1=pp[2*i+2],sy1=pp[2*i+3];float m=(ty==6?hw*2.0f:hw*1.15f)*pxu+1.5f;
          int y0=(int)fmaxf(yA,floorf(fminf(sy0,sy1)-m)),y1=(int)fminf(yB-1,ceilf(fmaxf(sy0,sy1)+m));int x0=(int)fmaxf(0,floorf(fminf(sx0,sx1)-m)),x1=(int)fminf(w-1,ceilf(fmaxf(sx0,sx1)+m));
          float ux=dx/len,uy=dy/len;
          for(int y=y0;y<=y1;y++){Px*r=B+(long)y*w;int32_t*ir=I+(long)y*w;
            for(int x=x0;x<=x1;x++){float z=1/(ig*x+ih*y+1);float X=(ia*x+ib*y+c)*z-ax,Y=(id*x+ie*y+f)*z-ay;
              float t=X*ux+Y*uy;float tc=cl(t,0,mxx);float ex=X-tc*ux,ey=Y-tc*uy;float dd=sqrtf(ex*ex+ey*ey);
              if(ty==6){ if(t<0&&i>0)continue; if(dd>hw*2)continue; float o=1-ss(0,hw*2,dd);o=1-o*e4; if(ir[x]!=-(k+100)){r[x].r*=o;r[x].g*=o;r[x].b*=o;ir[x]=ir[x];} continue;}
              float s=s0+acc+tc;float sd=(-X*uy+Y*ux)<0?-dd:dd;
              float hwv=hw*(1+0.13f*nz(s*0.35f,seed*7.7f)*lw);
              if(dd>hwv)continue;float q=sd/hwv;float pr=sqrtf(fmaxf(0,1-q*q));
              if(ir[x]==k+1&&r[x].h>=0.42f+pr*hw*1.05f)continue;
              float ph,fq,alb,hgt;float fz=ss(16,44,pxu*e1);float fb=fz>0?fz*(0.55f*nz(s*0.5f+q*1.5f,sd*5+s*0.8f)+0.45f*nz(s*1.2f+30,sd*10-s*1.1f)):0;
              if(ty==3){ph=(s/L)-0.42f*q;float fi=floorf(ph);fq=ph-fi;float hc=hs((int)fi,seed+11);
                float hump=sqrtf(fmaxf(0,1-(2*fq-1)*(2*fq-1)*0.92f));hgt=pr*(0.55f+0.50f*hump);
                float fib=sn(q*1.6f+s*0.16f+hc);alb=(0.52f+0.34f*pr+0.24f*hump)*(1+0.06f*fib);alb=1+(alb-0.95f)*lw-0.03f;alb*=1+(hc-0.5f)*0.20f;}
              else{ph=s/(e1*1.1f)-0.55f*q;fq=fr(ph);float hump=sqrtf(fmaxf(0,1-(2*fq-1)*(2*fq-1)*0.9f));hgt=pr*(0.7f+0.35f*hump);alb=(0.5f+0.36f*pr+0.22f*hump)*(1+0.05f*sn(q*2+s*0.3f));}
              alb*=1+0.24f*fb;hgt+=0.09f*fb;r[x].r=cr*alb+0.012f*(1+fb);r[x].g=cg*alb+0.011f*(1+fb);r[x].b=cb*alb+0.010f*(1+fb);r[x].h=0.42f+hgt*hw*1.05f;ir[x]=ty==4?k+1:k+1;}
          }
          acc+=len;}
      }
    }
  }
  // eclairage + reduction
  float lx=-0.60f,ly=-0.62f,lz=0.62f;float ln=1/sqrtf(lx*lx+ly*ly+lz*lz);lx*=ln;ly*=ln;lz*=ln;
  int o1=(int)(0.9f*pxu+0.5f),o2=(int)(2.0f*pxu+0.5f),o3=(int)(3.3f*pxu+0.5f);if(o1<1)o1=1;
  float gk=pxu*0.5f*0.85f;float is=1.0f/(S*S);
  float tf=C[8],kf=C[9];
  #pragma omp parallel for schedule(dynamic,8)
  for(int Yo=0;Yo<H;Yo++){
    for(int Xo=0;Xo<W;Xo++){float R=0,G=0,Bb=0;
      for(int j=0;j<S;j++){int y=Yo*S+j;int ym=y>0?y-1:0,yp=y<h-1?y+1:y;Px*r=B+(long)y*w,*ru=B+(long)ym*w,*rd=B+(long)yp*w;int32_t*ir=I+(long)y*w;
        for(int i=0;i<S;i++){int x=Xo*S+i;int xm=x>0?x-1:0,xp=x<w-1?x+1:x;
          float gx=cl((r[xp].h-r[xm].h)*gk,-1.6f,1.6f),gy=cl((rd[x].h-ru[x].h)*gk,-1.6f,1.6f);
          float inv=1/sqrtf(gx*gx+gy*gy+1);float nl=(-gx*lx-gy*ly+lz)*inv;if(nl<0)nl=0;
          float lt=0.34f+1.06f*nl; 
          if(ir[x]==0){int s=0;int xx,yy;
            #define SM(o) xx=x-(o)*0.72f;yy=y-(o)*0.75f;if(xx>=0&&yy>=0&&I[(long)yy*w+xx]>0)s++;
            SM(o1) SM(o2) SM(o3) lt*=1-0.135f*s;}
          else if(ir[x]==-2)lt=1;
          R+=r[x].r*lt;G+=r[x].g*lt;Bb+=r[x].b*lt;}}
      // plis larges du tissu
      float z=1/(g6*Xo+g7*Yo+1);float X=(a*Xo+b*Yo+c)*z,Y=(d*Xo+e*Yo+f)*z;
      float F=1+kf*(0.55f*sn(X*0.0031f+0.10f*sn(Y*0.0016f+tf*0.05f)+tf*0.021f)+0.35f*sn(X*0.0083f+Y*0.0009f-tf*0.027f)+0.25f*sn(Y*0.0022f+0.2f+X*0.0011f));
      F*=is*bright;
      float rr=R*F,gg=G*F,bb_=Bb*F; // epaule douce
      rr=rr/(1+0.18f*rr)*1.12f;gg=gg/(1+0.18f*gg)*1.12f;bb_=bb_/(1+0.18f*bb_)*1.12f;
      uint8_t*o=out+3*((long)Yo*W+Xo);o[0]=GAM[(int)(cl(rr,0,1)*4096)];o[1]=GAM[(int)(cl(gg,0,1)*4096)];o[2]=GAM[(int)(cl(bb_,0,1)*4096)];}
  }
  free(E);free(P);free(Q);free(BB);return ne;}
