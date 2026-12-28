// Compatibility with every lag of one sign bounded in absolute rate.
// Integer times t in microseconds. Lag endpoints in 1/250 microsecond.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;
using I = long long;
using Set = vector<pair<I,I>>;      // sorted, disjoint, closed intervals
const I SCALE=250, RADIUS=5000;
const I BREAK=30000000;

void append(Set& s, I x, I y) {
    if (y < x) return;
    if (s.empty() || s.back().second < x) s.emplace_back(x,y);
    else s.back().second = max(y,s.back().second);
}
Set join(const Set& a, const Set& b) {
    Set c;
    size_t i=0,j=0;
    while (i<a.size() || j<b.size()) {
        auto r = j==b.size() || (i<a.size() && a[i]<b[j]) ? a[i++] : b[j++];
        append(c,r.first,r.second);
    }
    return c;
}
Set meet(const Set& a, const Set& b) {
    Set c;
    size_t i=0,j=0;
    while (i<a.size() && j<b.size()) {
        append(c,max(a[i].first,b[j].first),min(a[i].second,b[j].second));
        if (a[i].second<b[j].second) ++i;
        else ++j;
    }
    return c;
}
Set expand(const Set& a, I dist, I lo, I hi) {
    Set c;
    for (auto [x,y]:a) append(c,max(lo,x-dist),min(hi,y+dist));
    return c;
}

struct Window {
    vector<I> a, b;
    array<int,3> thresholds() const {
        int n=min(a.size(),b.size());
        return {max(7,(n+1)/2),max(5,(30*n+99)/100),max(4,(15*n+99)/100)};
    }

    // Run forwards from the left or backwards from the right.
    array<Set,3> reachable(int sign, I rate) const {
        I lo = SCALE * (sign>0 ? 12000:-5900000);
        I hi = SCALE * (sign>0 ? 5900000:-12000);
        auto q=thresholds();
        vector<Set> state(q[0]+1);
        state[0]={{lo,hi}};
        I t=a.front();
        for (I x:a) {
            Set hit;
            for (I y:b) append(hit, max(lo,SCALE*(y-x-RADIUS)), min(hi,SCALE*(y-x+RADIUS)));
            for (auto &s:state) s=expand(s,rate*abs(x-t),lo,hi);
            t=x;
            // Descend in count so one x cannot supply two hits.
            for (int k=q[0];k>0;--k) state[k]=join(state[k],meet(state[k-1],hit));
        }
        array<Set,3> result;
        for (int j=0;j<3;j++) result[j]=expand(state[q[j]],rate*abs(t-BREAK),lo,hi);
        return result;
    }
};

int main() {
    int n,m;
    while (cin>>n>>m) {
        if (n<1 || m<1 || n>5000 || m>5000) return 2;
        Window first,last;
        I previous=-12000;
        for (int i=0;i<n+m;i++) {
            I x; cin>>x;
            if (i==n) previous=-12000;
            if (!cin || x<0 || x>=60000000 || x-previous<12000) {
                cerr<<"Supply ordered marks, [0,60 s), spacing >=12 ms per line\n";
                return 2;
            }
            previous=x;
            if (x>=27000000 && x<33000000) continue;
            Window& w=x<27000000 ? first:last;
            (i<n ? w.a:w.b).push_back(x);
        }
        if (first.a.empty() || last.a.empty()) return 2;
        reverse(last.a.begin(),last.a.end());
        for (int rate:{3,6}) {           // 3/250 and 6/250
            array<int,3> ok{};
            for (int s:{-1,1}) {
                auto early=first.reachable(s,rate), late=last.reachable(s,rate);
                for (int j=0;j<3;j++) ok[j]|=!meet(early[j],late[j]).empty();
            }
            for (int j:ok) cout<<j<<" ";
        }
        cout<<"\n";
    }
}
