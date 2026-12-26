// Feasible lower bound without a minimax interchange or interpolation theorem.
// The grid is a search heuristic. Only achieved size and power are certified.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using Z=std::uint64_t;
constexpr Z D=Z{1}<<30;
struct Rule {Z risk,hit,priority;};

int main(){
    int m,w,n;
    if (!(std::cin>>m>>w>>n) || m<2 || m>100000 || w<2 || w>m || n<1 || n>1000) return 1;
    std::vector<Z> p(w),q(w);
    for (int d=1;d<w;++d){
        if (!(std::cin>>p[d]>>q[d]) || p[d]>q[d] || q[d]>D ||
            9*q[d]*(D-p[d])>11*p[d]*(D-q[d])) return 2;
    }
    std::vector<Rule> a(2*(m+w)+1), b(a.size());
    for (int i=-m-w;i<=m+w;++i){
        Z prior;
        if (!(std::cin>>prior)||prior>D) return 3;
        a[i+w+m]=b[i+w+m]=Rule{i<0?D:0,i<0?D:0,prior};
    }
    for (int step=1;step<=n;++step){
        for (int i=w;i<=2*m+w;++i){
            Z top=D*a[i].priority;
            int chosen=0;
            for(int d=1;d<w;++d){
                Z trial=q[d]*a[i-d].priority+(D-q[d])*a[i+w-d].priority;
                if(trial>top){top=trial;chosen=d;}
            }
            if(!chosen){b[i]=a[i];continue;}
            const auto &l=a[i-chosen], &r=a[i+w-chosen];
            Z x=p[chosen]*l.risk+(D-p[chosen])*r.risk;
            Z y=q[chosen]*l.hit+(D-q[chosen])*r.hit;
            b[i]=Rule{(x+D-1)/D, y/D, top/D};
        }
        a.swap(b);
    }
    for (int i=-m;i<=m;++i){
        auto r=a[i+w+m];
        std::cout<<i<<" "<<r.risk<<" "<<r.hit<<"\n";
    }
}
