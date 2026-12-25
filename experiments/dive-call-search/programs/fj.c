#include "fp.c"
/* best jaccard of every start in each of `sets` pattern groups */
void scanj(const float*E0,long F,const int64_t*at,long n,int per,int keep,const uint64_t*T,int sets,int each,float*sj,int32_t*aj){
 float*E=pool(E0,F,per);long m=(long)sets*each;int*pt=malloc(m*sizeof(int));for(long t=0;t<m;t++){pt[t]=0;for(int w=0;w<32;w++)pt[t]+=__builtin_popcountll(T[t*32+w]);}
 for(long i=0;i<n;i++){float im[N],p[S];uint64_t u[32];image(E,F,at[i],per,1,im);print1(im,0,0,keep,u,p);int pu=0;for(int w=0;w<32;w++)pu+=__builtin_popcountll(u[w]);
  for(int s=0;s<sets;s++){float b=-1;int x=0;for(int t=0;t<each;t++){long g=(long)s*each+t;const uint64_t*v=T+g*32;int a=0;for(int w=0;w<32;w++)a+=__builtin_popcountll(u[w]&v[w]);float j=(float)a/(pu+pt[g]-a);if(j>b){b=j;x=t;}}sj[i*sets+s]=b;aj[i*sets+s]=x;}}
 free(E);free(pt);}
