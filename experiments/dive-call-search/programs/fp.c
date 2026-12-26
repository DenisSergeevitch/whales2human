#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define S 32
#define N 1024
static void haar(float*im){float t[N];int h=S;while(h>1){int q=h/2;for(int r=0;r<q;r++)for(int c=0;c<q;c++){float a=im[2*r*S+2*c],b=im[2*r*S+2*c+1],d=im[(2*r+1)*S+2*c],e=im[(2*r+1)*S+2*c+1];
 t[r*h+c]=.5f*(a+b+d+e);t[r*h+q+c]=.5f*(a-b+d-e);t[(q+r)*h+c]=.5f*(a+b-d-e);t[(q+r)*h+q+c]=.5f*(a-b-d+e);}for(int r=0;r<h;r++)memcpy(im+r*S,t+r*h,h*4);h=q;}}
static int cmpf(const void*a,const void*b){float x=*(float*)a,y=*(float*)b;return x<y?1:x>y?-1:0;}
static float kth(float*v,int n,int k){int lo=0,hi=n-1;while(lo<hi){float p=v[(lo+hi)/2];int i=lo,j=hi;while(i<=j){while(v[i]>p)i++;while(v[j]<p)j--;if(i<=j){float t=v[i];v[i]=v[j];v[j]=t;i++;j--;}}if(k<=j)hi=j;else if(k>=i)lo=i;else break;}return v[k];}
/* image rows = band, cols = time, values 0..1; blur one step, Haar, scale, strongest keep signs */
void print1(const float*img,const float*med,const float*mad,int keep,uint64_t*out,float*prof){float im[N],a[N];
 for(int b=0;b<S;b++)for(int c=0;c<S;c++){float v=img[b*S+c],l=c?img[b*S+c-1]:0,r=c<S-1?img[b*S+c+1]:0;float m=.5f*(l>r?l:r);im[b*S+c]=v>m?v:m;}
 float mu=0,nn=0;for(int c=0;c<S;c++){float s=0;for(int b=0;b<S;b++)s+=im[b*S+c];prof[c]=s;mu+=s;}mu/=S;for(int c=0;c<S;c++){prof[c]-=mu;nn+=prof[c]*prof[c];}nn=1/sqrtf(nn+1e-9f);for(int c=0;c<S;c++)prof[c]*=nn;
 haar(im);im[0]=0;if(med)for(int i=0;i<N;i++)im[i]=(im[i]-med[i])/mad[i];if(med)im[0]=0;
 for(int i=0;i<N;i++)a[i]=fabsf(im[i]);float t=kth(a,N,keep-1);if(t<1e-6f)t=1e-6f;memset(out,0,256);int n=0;
 for(int i=0;i<N&&n<keep;i++)if(fabsf(im[i])>=t){int b=2*i+(im[i]<0);out[b>>6]|=1ull<<(b&63);n++;}}
void prints(const float*img,long n,const float*med,const float*mad,int keep,uint64_t*out,float*prof){for(long i=0;i<n;i++)print1(img+i*N,med,mad,keep,out+i*32,prof+i*S);}
void coef(const float*img,long n,float*o){for(long i=0;i<n;i++){float im[N];const float*g=img+i*N;for(int b=0;b<S;b++)for(int c=0;c<S;c++){float v=g[b*S+c],l=c?g[b*S+c-1]:0,r=c<S-1?g[b*S+c+1]:0;float m=.5f*(l>r?l:r);im[b*S+c]=v>m?v:m;}haar(im);memcpy(o+i*N,im,sizeof im);}}
/* E: frames x 32 dB over background. at: first frame. ref 1 = level of the click at column 1, 0 = loudest in window */
void image(const float*E,long F,long at,int per,int ref,float*img){memset(img,0,N*4);for(int c=0;c<S;c++){long i=at+(long)c*per;if(i<0||i>=F)continue;const float*e=E+i*S;for(int b=0;b<S;b++)if(e[b]>0)img[b*S+c]=e[b];}
 float pk=0;for(int c=ref?0:0;c<(ref?3:S);c++)for(int b=0;b<S;b++)if(img[b*S+c]>pk)pk=img[b*S+c];float lo=pk-20;if(lo<6)lo=6;float w=pk-lo;if(w<6)w=6;for(int i=0;i<N;i++){float v=(img[i]-lo)/w;img[i]=v<0?0:v>1?1:v;}}
static float*pool(const float*E,long F,int per){float*P=malloc(F*S*4);for(long i=0;i<F;i++){memcpy(P+i*S,E+i*S,S*4);for(int f=1;f<per&&i+f<F;f++){const float*q=E+(i+f)*S;float*p=P+i*S;for(int b=0;b<S;b++)p[b]=q[b]>p[b]?q[b]:p[b];}}return P;}
void images(const float*E0,long F,const int64_t*at,long n,int per,int ref,float*o){float*E=pool(E0,F,per);for(long i=0;i<n;i++)image(E,F,at[i],per,ref,o+i*N);free(E);}
/* best similarity of every start with every pattern set. T: sets*per_set prints. out: n x sets best jaccard, arg; cosine likewise */
void scan(const float*E0,long F,const int64_t*at,long n,int per,int ref,const float*med,const float*mad,int keep,const uint64_t*T,const float*Q,int sets,int each,float*sj,int32_t*aj,float*sc,int32_t*ac){
 float*E=pool(E0,F,per);for(long i=0;i<n;i++){float im[N],p[S];uint64_t u[32];image(E,F,at[i],per,ref,im);print1(im,med,mad,keep,u,p);int pu=0;for(int w=0;w<32;w++)pu+=__builtin_popcountll(u[w]);
  for(int s=0;s<sets;s++){float bj=-1,bc=-2;int xj=0,xc=0;for(int t=0;t<each;t++){const uint64_t*v=T+((long)s*each+t)*32;int a=0,o=0;for(int w=0;w<32;w++){a+=__builtin_popcountll(u[w]&v[w]);o+=__builtin_popcountll(v[w]);}float j=(float)a/(pu+o-a);if(j>bj){bj=j;xj=t;}
    const float*q=Q+((long)s*each+t)*S;float c=0;for(int w=0;w<S;w++)c+=q[w]*p[w];if(c>bc){bc=c;xc=t;}}sj[i*sets+s]=bj;aj[i*sets+s]=xj;sc[i*sets+s]=bc;ac[i*sets+s]=xc;}}free(E);}
