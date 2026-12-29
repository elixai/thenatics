// rasterise triangles in UV space, interpolating n attributes; also writes a coverage mask
#include <math.h>
void rast(int nt,const float*uv,const float*at,int n,int W,int H,float*out,unsigned char*mask){
 for(int t=0;t<nt;t++){const float*u=uv+t*6;float x0=u[0]*W,y0=(1-u[1])*H,x1=u[2]*W,y1=(1-u[3])*H,x2=u[4]*W,y2=(1-u[5])*H;
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(d)<1e-9)continue;
  int a=floorf(fminf(x0,fminf(x1,x2))-1.5f),b=ceilf(fmaxf(x0,fmaxf(x1,x2))+1.5f),c=floorf(fminf(y0,fminf(y1,y2))-1.5f),e=ceilf(fmaxf(y0,fmaxf(y1,y2))+1.5f);
  if(a<0)a=0;if(c<0)c=0;if(b>W-1)b=W-1;if(e>H-1)e=H-1;
  float eps=1.0f/sqrtf(fabsf(d));
  for(int y=c;y<=e;y++)for(int x=a;x<=b;x++){float px=x+.5f,py=y+.5f;float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,w0=1-w1-w2;
   int in=w0>=0&&w1>=0&&w2>=0; if(!in&&(w0<-1.2f*eps||w1<-1.2f*eps||w2<-1.2f*eps))continue; long i=(long)y*W+x; if(!in&&mask[i])continue; if(in&&mask[i]==2)continue; mask[i]=in?2:1;
   for(int k=0;k<n;k++)out[i*n+k]=w0*at[(t*3)*n+k]+w1*at[(t*3+1)*n+k]+w2*at[(t*3+2)*n+k];}}}
