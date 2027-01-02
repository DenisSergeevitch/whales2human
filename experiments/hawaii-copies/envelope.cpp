// Independent curved-path proof by the least admissible lag envelope.
// Input in microseconds. Heights in nanoseconds, D in parts per thousand.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <deque>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using I = long long;
using Triple = array<int,3>;
using Row = vector<Triple>;

Triple quota(int n) {
    return {max(7,(n+1)/2),max(5,(3*n+9)/10),max(4,(3*n+19)/20)};
}

struct Check {
    vector<I> A, early, late;
    int n0;
    Triple q,r;
    Check(int n,int m) {
        for (int i=0;i<n+m;i++) {
            I t; cin>>t;
            if (27000000<=t && t<33000000) continue;
            if (i<n) A.push_back(t);
            else (t<27000000 ? early:late).push_back(t);
        }
        n0=lower_bound(A.begin(),A.end(),33000000)-A.begin();
        q=quota(min(n0,int(early.size())));
        r=quota(min(int(A.size())-n0,int(late.size())));
    }

    Triple test(int sign,I d) const {
        I low=sign<0 ? -5900000000LL:12000000;
        I high=sign<0 ? -12000000:5900000000LL;
        vector<pair<I,I>> anchors;
        for (I x:A) for (I y:(x<27000000 ? early:late)) {
            I h=(y-x-5000)*1000;
            if (low<=h && h<=high) anchors.emplace_back(x,h);
        }
        vector<I> old;
        Row best;
        for (int i=0;i<int(A.size());++i) {
            I x=A[i];
            if (i==n0) for (auto &v:best) for (int j=0;j<3;j++)
                v[j]=v[j]>=q[j] ? 0:-100000;
            vector<I> grid{low};
            // Every feasible set of matches has a witness equal to
            // max(low, max_j(lower_j-d*|t-x_j|)) over the chosen hits.
            for (auto [t,h]:anchors)
                if (h-d*abs(x-t)>low) grid.push_back(h-d*abs(x-t));
            sort(grid.begin(),grid.end());
            grid.erase(unique(grid.begin(),grid.end()),grid.end());
            Row next(grid.size());
            const auto& B=i<n0 ? early:late;
            size_t k=0;
            for (size_t j=0;j<grid.size();++j) {
                I y=1000*x+grid[j];
                while (k<B.size() && 1000*B[k]<y-5000000) ++k;
                int hit=(k<B.size() && 1000*B[k]<=y+5000000);
                next[j].fill(hit);
            }
            if (i) for (int f=0;f<(i<n0 ? 1:3);f++) {
                // Maximum count on reachable prefix heights, with
                // a monotone deque over the previous sorted grid.
                I radius=d*(x-A[i-1]);
                deque<size_t> p;
                size_t z=0;
                for (size_t j=0;j<grid.size();j++) {
                    while (z<old.size() && old[z]<=grid[j]+radius) {
                        while (!p.empty() && best[p.back()][f]<=best[z][f]) p.pop_back();
                        p.push_back(z++);
                    }
                    while (!p.empty() && old[p.front()]<grid[j]-radius) p.pop_front();
                    next[j][f]+=p.empty() ? -100000:best[p.front()][f];
                }
            }
            if (i==n0-1) for (auto &v:next) v.fill(v[0]);
            best.swap(next);
            old.swap(grid);
        }
        Triple ok{};
        for (auto v:best) for (int f=0;f<3;f++) ok[f]|=v[f]>=r[f];
        return ok;
    }
};

int main(int argc,char** argv) {
    int n,m;
    while (cin>>n>>m) {
        Check c(n,m);
        if (argc==2 && string(argv[1])=="--profile") {
            for (int s:{1,-1}) {
                int d=12;
                while (d<=24 && !c.test(s,d)[0]) ++d;
                cout<<(d==25 ? -1:d)<<" ";
            }
            cout<<"\n";
            continue;
        }
        for (int d:{12,24}) {
            auto a=c.test(1,d), b=c.test(-1,d);
            for (int i=0;i<3;i++) cout<<(a[i] || b[i])<<" ";
        }
        cout<<"\n";
    }
}
