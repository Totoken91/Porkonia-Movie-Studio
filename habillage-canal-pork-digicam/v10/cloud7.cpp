#include <cstdio>
#include <cmath>
#include <random>
#include <algorithm>
using namespace std;
float v[128][128][128];
float mix(float a,float b,float t){return a+(b-a)*t;}
float ease(float x){return x*x*(3-2*x);}
float noise(float x,float y,float z){
 int i=floor(x),j=floor(y),k=floor(z);
 x=ease(x-i);y=ease(y-j);z=ease(z-k);
 auto line=[&](int a,int b){auto p=v[b&127][a&127];return mix(p[i&127],p[(i+1)&127],x);};
 return mix(mix(line(j,k),line(j+1,k),y),mix(line(j,k+1),line(j+1,k+1),y),z);
}
float sat(float v){return clamp(v,0.f,1.f);}
float sm(float v){return ease(sat(v));}
float density(float x,float y,float z,int oct){
 float far=sm((z-4.1f)*.48f);
 float alt=y-.274f*(z-4.f);
 float walls=(fabs(x)-.56f)*.88f;
 float roof=-y-.39f+.14f*x;
 float arch=.14f+max(roof,max(walls,y-.14f))-.87f*(z-2.95f)*(z-2.95f);
 float bank=alt-.30f+.27f*sin(x*2+z)+.2f*sin(3.42f*x-1.11f*z)+.14f*sin(3*z)+.32f*sm(fabs(x)-.8f);
 float h=max(arch,bank-1.5f*(1.f-far));
 if(h< -1.32f)return 0;
 float f=1.46f,amp=.67f;
 for(int k=0;k<oct;k++){
  h+=amp*noise(31+x*f,15+y*f,11+z*f);amp*=.53f;f*=2.065f;
 }
 return sm(h*3.1f+.24f);
}
const int W=1184,H=904,N=176;
struct Pix{unsigned char a,l;};
Pix map7[N][H][W];
float depth(int i){float p=float(i)/N;return 1.15f+6.45f*p+4.5f*p*p;}
float span(float z){return 1.65f*z+.61f;}
void bake(){
 mt19937 gen(489);
 for(auto &k:v)for(auto &j:k)for(float &i:j)i=uniform_real_distribution<float>(-1,1)(gen);
 #pragma omp parallel for schedule(dynamic)
 for(int n=0;n<N;n++){
  float z=depth(n),scale=span(z)/W;
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   float x=(i-W/2)*scale,y=(j-H/2)*scale;
   float d=density(x,y,z,8);
   if(d<.001f)continue;
   float o=0;
   for(float h=.026;h<2.8;h*=1.83){
    o+=density(x-.66f*h,y-.73f*h,z+.24f*h,5)*h;
   }
   float glow=exp(-o*2.7f);
   float lum=.17f+.61f*glow+.35f*exp(-o*.67f)+.08f*sm(-y+.9f);
   float a=1-exp(-d*(depth(n+1)-z)*6.8f);
   map7[n][j][i]={static_cast<unsigned char>(a*255+.5f),static_cast<unsigned char>(sat(lum*.85f)*255+.5f)};
  }
 }
 fwrite(map7,1,sizeof map7,stdout);
}
extern "C" void draw(void* layers,unsigned char* im,int w,int h,float t){
 auto data=(Pix (*)[H][W])layers;
 float travel=sm((t-1.33f)/2.67f);
 float pos=.18f+3.99f*travel+.32f*(1-exp(-max(t-3.15f,0.f)*.40f));
 float xcam=.10f*sin(2.6f*travel)+.052f*max(0.f,t-3.8f);
 float ycam=.14f-.19f*travel+.04f*cos(travel*5.7f)-.025f*max(t-3.9f,0.f);
 float tilt=-.038f+.032f*travel;
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<h;j++){
 float sy=(j-h*.5f)*1.44f/w+tilt;
 float aa[1500]={},ll[1500]={},haze[1500]={};
 for(int n=0;n<N;n++){
  float z=depth(n),dz=z-pos;if(dz<.01f)continue;
  float sc=W/span(z);
  float row=(ycam+sy*dz)*sc+H*.5f;
  if(row<0||row>=H-1)continue;
  float step=1.44f*sc*dz/w,offset=(xcam-.72f*dz)*sc+W*.5f;
  float fog=.36f*sm((dz-1.5f)/7.6f);
  float soften=sm((dz-.04f)/.65f);
  int y=int(row);float b=row-y;
  auto p=data[n][y];auto q=data[n][y+1];
  for(int i=max(0,(int)ceil(-offset/step));i<w;i++){
   float f=i*step+offset;int k=int(f);
   if(k>=W-1)break;
   if(aa[i]>.997f||!(p[k].a|p[k+1].a|q[k].a|q[k+1].a))continue;
   float a=f-k;
   float c0=(1-b)*(1-a)*p[k].a,c1=(1-b)*a*p[k+1].a,c2=b*(1-a)*q[k].a,c3=b*a*q[k+1].a;
   float alpha=(1-aa[i])*soften/255.f;
   ll[i]+=alpha*(c0*p[k].l+c1*p[k+1].l+c2*q[k].l+c3*q[k+1].l)/255.f;
   aa[i]+=alpha*(c0+c1+c2+c3);
   haze[i]+=alpha*(c0+c1+c2+c3)*fog;
  }
 }
 for(int i=0;i<w;i++){
 float a=aa[i],l=ll[i]/max(.001f,a),hz=haze[i]/max(a,.001f);
 float u=1-exp(-l*2.26f);
 float cols[]={65+211*u,99+177*u,157+111*u};
 for(int k=0;k<3;k++){
 auto &v=im[(j*w+i)*3+k];
 v=clamp(mix(v,mix(cols[k],187.f+28.f*k,hz),a)+.5f,0.f,255.f);
 }
 }
 }
}
int main(){bake();}
