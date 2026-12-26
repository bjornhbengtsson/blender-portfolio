// Patch-based fill (PatchMatch search, coarse to fine). hole: 1 = rebuild. src: 1 = patch centre allowed as a source.
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define R 4
typedef struct{int w,h;float*c;unsigned char*hole,*src;int*nx,*ny;float*nd;}L;
static unsigned rs=12345;static inline unsigned rn(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return rs;}
static float dist(L*l,int x,int y,int u,int v,float best){float s=0;int n=0;
 for(int j=-R;j<=R;j++){for(int i=-R;i<=R;i++){int a=x+i,b=y+j,p=u+i,q=v+j;if(a<0||b<0||a>=l->w||b>=l->h)continue;
  float*A=l->c+3*(b*l->w+a),*B=l->c+3*(q*l->w+p);float d0=A[0]-B[0],d1=A[1]-B[1],d2=A[2]-B[2];float k=l->hole[b*l->w+a]?1.f:3.f;s+=k*(d0*d0+d1*d1+d2*d2);n+=k;}
  if(s>best*400)return 1e30f;}
 float dx=(x-u)/(float)l->w,dy=(y-v)/(float)l->h; return s/(n+1e-6f)+900*dy*dy+90*dx*dx;}
static int ok(L*l,int u,int v){return u>=R&&v>=R&&u<l->w-R&&v<l->h-R&&l->src[v*l->w+u];}
static void search(L*l,int it){int w=l->w,h=l->h;for(int k=0;k<it;k++){int s=(k&1)?-1:1;
 for(int yy=0;yy<h;yy++)for(int xx=0;xx<w;xx++){int x=s>0?xx:w-1-xx,y=s>0?yy:h-1-yy,i=y*w+x;if(!l->hole[i])continue;
  float b=dist(l,x,y,l->nx[i],l->ny[i],1e29f);int bu=l->nx[i],bv=l->ny[i];
  for(int m=0;m<2;m++){int a=x-(m?0:s),c=y-(m?s:0);if(a<0||c<0||a>=w||c>=h)continue;int j=c*w+a;if(!l->hole[j])continue;int u=l->nx[j]+(m?0:s),v=l->ny[j]+(m?s:0);
   if(ok(l,u,v)){float d=dist(l,x,y,u,v,b);if(d<b){b=d;bu=u;bv=v;}}}
  for(int r=w;r>=1;r/=2){int u=bu+(int)(rn()%(2*r+1))-r,v=bv+(int)(rn()%(2*r+1))-r;if(ok(l,u,v)){float d=dist(l,x,y,u,v,b);if(d<b){b=d;bu=u;bv=v;}}}
  l->nx[i]=bu;l->ny[i]=bv;l->nd[i]=b;}}}
static void vote(L*l){int w=l->w,h=l->h;float*o=malloc(12L*w*h);memcpy(o,l->c,12L*w*h);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){int i=y*w+x;if(!l->hole[i])continue;float s[3]={0},W=0;
  for(int j=-R;j<=R;j++)for(int k=-R;k<=R;k++){int a=x+k,b=y+j;if(a<0||b<0||a>=w||b>=h)continue;int q=b*w+a;if(!l->hole[q])continue;int u=l->nx[q]-k,v=l->ny[q]-j;if(u<0||v<0||u>=w||v>=h)continue;
   float g=1.f/(l->nd[q]*l->nd[q]*1e-3f+1.f)*(1.f/(1+k*k+j*j));float*B=l->c+3*(v*w+u);s[0]+=g*B[0];s[1]+=g*B[1];s[2]+=g*B[2];W+=g;}
  if(W>0)for(int c=0;c<3;c++)o[3*i+c]=s[c]/W;}
 memcpy(l->c,o,12L*w*h);free(o);}
// one level: nnf in/out (init=0: random start)
void level(float*c,unsigned char*hole,unsigned char*src,int w,int h,int*nx,int*ny,int init,int em){L l={w,h,c,hole,src,nx,ny,malloc(4L*w*h)};
 for(int i=0;i<w*h;i++)if(hole[i]&&(init==0||!ok(&l,nx[i],ny[i]))){int t=0,u,v;do{u=rn()%w;v=rn()%h;}while(!ok(&l,u,v)&&++t<200000);nx[i]=u;ny[i]=v;}
 for(int e=0;e<em;e++){search(&l,e==0?4:2);vote(&l);}free(l.nd);}
