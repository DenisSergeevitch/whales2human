// Exhaustive bitset index for seven matched marks. Input lists are sorted.
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cstdint>
#include <cmath>
using namespace std;

bool extend(double u,double v,double &lo,double &hi) {
    lo=max(lo,(v-u-.002)/u);
    hi=min(hi,(v-u+.002)/u);
    return lo<=hi;
}
bool finish(const double *u, int p, const double *y, const double *end,
            int skip, double start, double lo, double hi) {
    if(p==6) return true;
    // Scan through all possible marks, retaining ties at either boundary.
    const double *stop=end;
#ifdef CAP
    stop=y+min<int>(end-y,p==skip ? 6 : 3);
#endif
    for(;y<stop;++y) {
        double v=*y-start;
        if((v-u[p]-.002)/u[p]>hi) break;
        double a=lo,b=hi;
        if(extend(u[p],v,a,b) && finish(u,p+1,y+1,end,skip,start,a,b)) return true;
    }
    return false;
}
int main() {
    int m,n;
    if(scanf("%d%d",&m,&n)!=2) return 1;
    vector<double> y(n);
    for(double &v:y) if(scanf("%lf",&v)!=1) return 1;
    // Each bit represents a possible target origin. Invert all elapsed
    // times to the superset of compatible source milliseconds. Allow
    // an extra bin on each side so roundoff cannot exclude a boundary.
    const int words=(n+63)/64;
    vector<uint64_t> masks(14002*words,0);
    for(int j=0;j<n;j++)
        for(int k=j+1;k<n && y[k]-y[j]<14.02;k++) {
            double v=y[k]-y[j];
            int a=max(0,int(floor(1000*(v-.002)/1.001))-1);
            int b=min(14001,int(floor(1000*(v+.002)/.999))+1);
            for(int t=a;t<=b;t++) masks[t*words+j/64]|=uint64_t(1)<<(j%64);
        }
    for(int r=0;r<m;r++) {
        int i;
#ifdef SEVEN
        double elapsed[6];
#else
        double elapsed[7];
#endif
        if(scanf("%d",&i)!=1) return 1;
        for(double &v:elapsed) if(scanf("%lf",&v)!=1) return 1;
#ifdef SEVEN
        for(int skip=6;skip<7;skip++) {
#else
        for(int skip=0;skip<6;skip++) {
#endif
            double u[6];
            for(int h=0;h<6;h++) u[h]=elapsed[h+(h>=skip)];
            const uint64_t *bits[6];
            for(int h=0;h<6;h++) bits[h]=masks.data()+int(1000*u[h])*words;
            for(int w=0;w<words;w++) {
                uint64_t candidates=bits[0][w]&bits[1][w]&bits[2][w]&
                                    bits[3][w]&bits[4][w]&bits[5][w];
                while(candidates) {
                    int j=w*64+__builtin_ctzll(candidates);
                    candidates &= candidates-1;
                    if(finish(u,0,y.data()+j+1,y.data()+n,skip,y[j],-.001,.001))
                        printf("%d %d\n",i,j);
                }
            }
        }
    }
}
