// Independent verifier. Construct every candidate intersection and
// match directly in time order. No interval event sweep or shared code.
#include <algorithm>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <tuple>
#include <vector>
using namespace std;
using L = long long;
struct Sample {
    vector<L> u, v;
    int count(L a, L b, L q) const {
        size_t i=0, j=0;
        int n=0;
        while (i<u.size() && j<v.size()) {
            L e = u[i]*(q+b)+a-v[j]*q;
            if (e>5000*q) ++j;
            else if (e< -5000*q) ++i;
            else { ++n; ++i; ++j; }
        }
        return n;
    }
    int quota(int floor, int percent) const {
        return max(floor,int((percent*min(u.size(),v.size())+99)/100));
    }
};

struct Best {
    int n=-1;
    L a=0,b=0,q=1;
    void try_fit(int k,L x,L y,L z) {
        if (k<n) return;
        auto key=[](L m, L r, __int128 w) {
            return make_tuple(abs(r)*w,abs(m)*w,r*w,m*w);
        };
        if (k>n || key(x,y,q)<key(a,b,z)) {n=k;a=x;b=y;q=z;}
    }
    void print() const {cout<<n<<" "<<a<<" "<<b<<" "<<q<<" ";}
};

int main() {
    int n,m;
    while (cin>>n>>m) {
        Sample first, last;
        for (int j=0;j<n+m;j++) {
            L t; cin>>t;
            if (27000000<=t && t<33000000) continue;
            Sample &s = t<27000000 ? first:last;
            (j<n ? s.u:s.v).push_back(t);
        }
        int okay[3]{};
        int cut[3]={first.quota(7,50),first.quota(5,30),first.quota(4,15)};
        int need[3]={last.quota(7,50),last.quota(5,30),last.quota(4,15)};
        Best train, fixed;
        // Enumerate first-only vertices separately so that even exact
        // tie handling for training is independent of later clicks.
        for (int both=0;both<=1;both++) for (int s:{-1,1}) {
            // (x,z) denotes a+b*x=z
            vector<pair<L,L>> lines;
            for (L x:{0,60000000}) for (L h:{12000,5900000})
                lines.emplace_back(x,s*h);
            auto append = [&](const Sample& p) {
                for (L u:p.u) for (L v:p.v) {
                    if ((v-u)*s<7000 || (v-u)*s>5905000) continue;
                    lines.emplace_back(u,v-u-5000);
                    lines.emplace_back(u,v-u+5000);
                }
            };
            append(first);
            if (both) append(last);
            sort(lines.begin(),lines.end());
            auto evaluate = [&](L a,L b,L q) {
                if (s*a < 12000*q || s*a > 5900000*q) return;
                L end = s*(a+60000000*b);
                if (end<12000*q || end>5900000*q) return;
                int k=first.count(a,b,q);
                if (!both) {
                    train.try_fit(k,a,b,q);
                    if (!b) fixed.try_fit(k,a,0,q);
                    return;
                }
                if (k<cut[2]) return;
                int h=last.count(a,b,q);
                for (int p=0;p<3;p++) okay[p]|=(k>=cut[p] && h>=need[p]);
            };
            for (size_t i=0;i<lines.size();i++) {
                auto [x,z] = lines[i];
                for (L b:{-3,0,3}) evaluate(250*z-b*x,b,250);
                for (size_t j=0;j<i;j++) {
                    auto [u,v] = lines[j];
                    L q=x-u, b=z-v;
                    if (!q || abs(b)*250>3*q) continue;
                    evaluate(z*q-b*x,b,q);
                }
            }
        }
        train.print(); fixed.print();
        for (int b:okay) cout<<b<<" ";
        cout<<"\n";
    }
}
