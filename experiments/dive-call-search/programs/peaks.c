#include <math.h>
#include <stdlib.h>
#include <string.h>
static int cmp(const void*a,const void*b){float x=*(float*)a,y=*(float*)b;return (x>y)-(x<y);}
// x: samples, sos: ns x 5 (b0 b1 b2 a1 a2), hop samples per frame; out t (frame), db over local level
long peaks(const float*x,long n,const double*sos,int ns,int hop,float thr,long cap,int*T,float*D){
  long m=n/hop;if(m<200)return 0;float*e=malloc(m*4);double z[16][2]={{0}};
  for(long i=0;i<m;i++){double mx=0;for(int j=0;j<hop;j++){double v=x[i*hop+j]+1e-20;for(int s=0;s<ns;s++){const double*c=sos+5*s;double y=c[0]*v+z[s][0];z[s][0]=c[1]*v-c[3]*y+z[s][1];z[s][1]=c[2]*v-c[4]*y;v=y;}v=fabs(v);if(v>mx)mx=v;}e[i]=20*log10(mx+1e-7);}
  long B=1000,nb=(m+B-1)/B;float*md=malloc(nb*4),*w=malloc(B*4);
  for(long b=0;b<nb;b++){long k=(b+1)*B<=m?B:m-b*B;memcpy(w,e+b*B,k*4);qsort(w,k,4,cmp);md[b]=w[k/2];}
  long o=0;int R=8;
  for(long i=1;i<m-1&&o<cap;i++){long b=i/B;float g=md[b];if(b&&md[b-1]>g)g=md[b-1];if(b<nb-1&&md[b+1]>g)g=md[b+1];if(e[i]-g<thr)continue;int ok=1;for(int r=1;r<=R&&ok;r++){if(i-r>=0&&e[i-r]>=e[i])ok=0;if(i+r<m&&e[i+r]>e[i])ok=0;}if(ok){T[o]=i;D[o++]=e[i]-g;}}
  free(e);free(md);free(w);return o;}
#define POP {d--;while(d>0&&T[st[d]]-T[st[d-1]]>echo&&D[st[d]]>=cm[d-1]-under)d--;if(d>0)nx=st[d]+1;}
// hits of nc-click rhythms: tm templates (nt x (nc-1)) in frames
long match(const int*T,const float*D,long n,const float*tm,int nt,int nc,float tol,float spread,float under,float thr,int quiet,int echo,long cap,int*O,float*Q){
  long o=0;float lo=1e9,hi=0;for(int i=0;i<nt*(nc-1);i++){if(tm[i]<lo)lo=tm[i];if(tm[i]>hi)hi=tm[i];}lo-=tol;hi+=tol;
  for(long a=0;a<n&&o<cap;a++){long st[8];int d=1;st[0]=a;long nx=a+1;float cm[8];cm[0]=D[a];if(D[a]<thr)continue;{int bad=0;for(long i=a-1;i>=0&&T[a]-T[i]<=quiet;i--)if(D[i]>=D[a]-under){bad=1;break;}if(bad)continue;}
    while(d>0){ // depth first
      if(nx>=n||T[nx]-T[st[d-1]]>hi){POP;continue;}
      int far=T[nx]-T[st[d-1]]>echo&&D[nx]>=cm[d-1]-under; // a loud sound that is skipped ends the branch
      if(T[nx]-T[st[d-1]]<lo||fabsf(D[nx]-D[a])>spread||D[nx]<thr){if(far){POP;continue;}nx++;continue;}
      st[d]=nx;cm[d]=D[nx]<cm[d-1]?D[nx]:cm[d-1];
      if(d<nc-1){d++;nx=st[d-1]+1;continue;}
      float mn=1e9,mx=-1e9;for(int k=0;k<nc;k++){float v=D[st[k]];if(v<mn)mn=v;if(v>mx)mx=v;}
      float best=1e9;if(mx-mn<=spread)for(int t=0;t<nt;t++){float w=0;for(int k=0;k<nc-1;k++){float q=fabsf((T[st[k+1]]-T[st[k]])-tm[t*(nc-1)+k]);if(q>w)w=q;}if(w<best)best=w;}
      if(best<=tol){int ok=1;long i=st[0];while(i>0&&T[st[0]]-T[i-1]<=quiet){i--;if(D[i]>=mn-under)ok=0;}
        int k=0;for(i=st[0]+1;ok&&i<n&&T[i]-T[st[nc-1]]<=quiet;i++){while(k<nc-1&&i>=st[k+1])k++;if(i==st[k])continue;if(T[i]-T[st[k]]<=echo)continue;if(D[i]>=mn-under)ok=0;}
        if(ok&&o<cap){for(k=0;k<nc;k++)O[o*nc+k]=T[st[k]];Q[o*3]=best;Q[o*3+1]=mn;Q[o*3+2]=mx;o++;}}
      if(T[st[d]]-T[st[d-1]]>echo&&D[st[d]]>=cm[d-1]-under){POP;continue;}nx++;}}
  return o;}
