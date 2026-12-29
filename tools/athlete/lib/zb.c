// quick z-buffer preview: triangles in screen space (x,y,depth) with one shade each
#include <math.h>
void zb(int nt,const float*p,const float*s,int W,int H,float*z,float*im){
 for(int t=0;t<nt;t++){const float*q=p+t*9;float x0=q[0],y0=q[1],x1=q[3],y1=q[4],x2=q[6],y2=q[7];float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9)continue;
  int a=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),b=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),c=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),e=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
  for(int y=c;y<=e;y++)for(int x=a;x<=b;x++){float px=x+.5f,py=y+.5f,w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,w0=1-w1-w2;if(w0<0||w1<0||w2<0)continue;
   float dz=w0*q[2]+w1*q[5]+w2*q[8];long i=(long)y*W+x;if(dz<z[i]){z[i]=dz;im[i]=s[t];}}}}
