// Exact outward verification of a candidate rejection rule for a quarter audit.
// Every input here is synthetic. One row of the convolution is a subprobability.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

using Mass=std::uint64_t;
using Wide=unsigned __int128;
using Row=std::vector<Mass>;
constexpr Mass Q=Mass{1}<<52;
constexpr int n=801, half=55000, m=2*half+1, cut=7573, jitter=40;
constexpr int draws=2*jitter+1, chunk=30;
constexpr Wide denom=Wide(Q)*Q*draws;

struct Kernel {
    std::array<int,4> shift;
    std::array<Mass,4> numerator;
};

Row step(const Row &v, const Kernel &k) {
    Row r(m);
    for (int t=0;t<4;++t) {
        int s=k.shift[t];
        for (int j=std::max(0,s);j<m+std::min(0,s);++j)
            r[j]+=v[j-s]*k.numerator[t];
    }
    for (auto &x:r) x/=40;
    return r;
}

Mass mass(const Row &r) {return std::accumulate(r.begin(),r.end(),Mass{0});}

std::pair<Wide,Wide> assess(const Row &f, const Row &g) {
    Mass a=mass(f), b=mass(g);
    if (a>Q || b>Q) throw std::runtime_error("mass");
    // For each score in f sum survival in g over all 81 tie offsets.
    Row tail(m+1);
    for (int i=m-1;i>=0;--i) tail[i]=tail[i+1]+g[i];
    auto ge=[&](int r){ return tail[std::clamp(r+half,0,m)]; };
    int t=cut+half;
    Mass acc=0;
    for (int d=-jitter;d<=jitter;++d) acc+=ge(t+d);
    Wide lower=0;
    for (int i=0;i<m;++i) {
        lower+=Wide(f[i])*acc;
        acc-=ge(t+jitter);
        --t;
        acc+=ge(t-jitter);
    }
    return {lower,lower+denom-Wide(a)*b*draws};
}

void run(Mass q40) {
    // Extreme laws h=0 or h=.10. In either case an unaudited mark
    // has mass 3/40. The score at an audited mismatch is -560.
    Kernel a{{138,-138,-560,7},{q40,36-q40,1,3}};
    Kernel b{{138,-138,543,7},{q40-4,40-q40,1,3}};
    Row e(m);e[half]=Q;
    std::vector<Row> checkpoints{e};
    Row f=e;
    for (int i=1;i<=n;++i) {
        f=step(f,a);
        if (i%chunk==0) checkpoints.push_back(f);
    }
    Row g=e;
    Wide worstHi=0,worstLo=denom,loss=0;
    int seen=0,hiIdx=-1,loIdx=-1;
    for (int block=n/chunk;block>=0;--block) {
        std::vector<Row> rows{checkpoints[block]};
        int len=std::min(chunk,n-block*chunk+1);
        for (int u=1;u<len;u++) rows.push_back(step(rows.back(),a));
        for (int u=len-1;u>=0;--u) {
            if (seen+block*chunk+u!=n) throw std::runtime_error("index");
            auto [lo,hi]=assess(rows[u],g);
            if (hi>denom || lo>hi) throw std::runtime_error("bad bounds");
            if (hi>worstHi) {worstHi=hi;hiIdx=seen;}
            if (lo<worstLo) {worstLo=lo;loIdx=seen;}
            loss=std::max(loss,hi-lo);
            ++seen;
            if (seen<=n) g=step(g,b);
        }
    }
    if (seen!=n+1 || (q40==20 && worstHi*20 >= denom) ||
        (q40==22 && worstLo*5 <= 4*denom)) throw std::runtime_error("gate");
    // In 128 bits we can multiply denom (below 2^111) by 10^4.
    // Emit one digit at a time to print an outward decimal.
    auto scale=[](Wide v,bool up){
        Mass z=0;
        for(int i=0;i<10;++i){
            v*=10;
            z=10*z+Mass(v/denom);
            v%=denom;
        }
        return z+(up && v!=0);
    };
    std::cout<<q40<<" "<<seen<<" "<<scale(worstHi,true)<<" "<<hiIdx
             <<" "<<scale(worstLo,false)<<" "<<loIdx<<" "<<scale(loss,true)<<"\n";
}

int main() {run(20); run(22);}
