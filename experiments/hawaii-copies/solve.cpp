// Exact affine strip sweep for plan.md. Times in integer microseconds.
// Requires 64-bit long long and __int128 (GCC or Clang).
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <vector>

using namespace std;
using I = long long;
using W = __int128;
const I STOP = 60000000, LOW = 12000, HIGH = 5900000, E = 5000;

struct Rate {
    I n, d;                         // d > 0, all products here fit int64
    bool operator<(Rate y) const { return n * y.d < y.n * d; }
    bool operator==(Rate y) const { return n * y.d == y.n * d; }
};
const Rate left_limit{-3,250}, right_limit{3,250};
struct Edge { Rate b; int field, change; };
struct Strip { I x, low, high; int field; };   // low <= a+b*x <= high

struct Fit {
    int count = -1;
    I intercept = 0, slope = 0, denom = 1;
    void offer(int hits, I a, Rate b) {
        if (hits < count) return;
        if (hits == count) {
            // Compare |b|, |a|, b, a exactly, including degeneracies.
            array<W,4> you{abs(b.n), abs(a), b.n, a};
            array<W,4> me{abs(slope), abs(intercept), slope, intercept};
            for (auto &v : you) v *= denom;
            for (auto &v : me) v *= b.d;
            if (you >= me) return;
        }
        count = hits;
        intercept = a;
        slope = b.n;
        denom = b.d;
    }
    void print() const { cout << count << ' ' << intercept << ' ' << slope << ' ' << denom << ' '; }
};

int part(I x) { return x < 27000000 ? 0 : x >= 33000000 ? 1 : -1; }

struct Search {
    Fit moving, fixed;
    array<int,2> size{};
    array<int,3> possible{};
    vector<Strip> strips;

    Search(const vector<I>& A, const vector<I>& B) {
        for (int h : {0,1}) {
            auto in = [h](I t){ return part(t) == h; };
            size[h] = min(count_if(A.begin(), A.end(), in), count_if(B.begin(), B.end(), in));
        }
        for (I x : A) for (I y : B) {
            if (part(x) < 0 || part(x) != part(y)) continue;
            I l = y - x;
            if (abs(l) <= HIGH + E && abs(l) >= LOW - E)
                strips.push_back({x, l - E, l + E, part(x)});
        }
    }

    void visit(const array<int,4>& hits, I x, I z, Rate b) {
        if (hits[2] != 2) return;   // both endpoint bounds
        I a = z * b.d - b.n * x;
        moving.offer(hits[0], a, b);
        if (b.n == 0) fixed.offer(hits[0], a, b);
        int k = min(hits[0], hits[1]);
        auto enough = [&](int n, int pct) {
            return k >= n && hits[0]*100 >= pct*size[0] && hits[1]*100 >= pct*size[1];
        };
        possible[0] |= enough(7,50);
        possible[1] |= enough(5,30);
        possible[2] |= enough(4,15);
    }

    void run(int sign, bool training) {
        // The training pass never receives a held strip. In the joint
        // pass, training optima are ignored. Domains include b = 0.
        vector<Strip> V;
        for (auto t : strips)
            if ((!training || !t.field) && (sign > 0 ? t.high > 0 : t.low < 0))
                V.push_back(t);
        for (auto x : {0LL,STOP})
            V.push_back({x,sign>0?LOW:-HIGH,sign>0?HIGH:-LOW,2});
        vector<Edge> events;
        events.reserve(V.size()*2+1);
        for (auto base : V) for (I z : {base.low,base.high}) {
            // Move along a=z-b*base.x. Each other strip intersects
            // this edge over a closed b interval (or all or none).
            events.clear();
            events.push_back({{0,1},3,0});
            array<int,4> hits{};
            for (auto t : V) {
                I dx = t.x - base.x;
                if (dx == 0) {
                    hits[t.field] += (t.low <= z && z <= t.high);
                    continue;
                }
                Rate lo = dx>0 ? Rate{t.low-z,dx} : Rate{z-t.high,-dx};
                Rate hi = dx>0 ? Rate{t.high-z,dx} : Rate{z-t.low,-dx};
                lo = max(lo,left_limit);
                hi = min(hi,right_limit);
                if (hi < lo) continue;
                events.push_back({lo,t.field,1});
                events.push_back({hi,t.field,-1});
            }
            sort(events.begin(),events.end(),[](const Edge& p, const Edge& q){return p.b<q.b;});
            for (size_t i=0; i<events.size();) {
                size_t j=i;
                while (j<events.size() && events[j].b == events[i].b) {
                    if (events[j].change>0) ++hits[events[j].field];
                    ++j;
                }
                visit(hits,base.x,z,events[i].b);
                // Remove ending intervals only after scoring the vertex.
                for (; i<j; ++i) if (events[i].change<0) --hits[events[i].field];
            }
        }
    }
};

int main() {
    int n,m;
    while (cin >> n >> m) {
        vector<I> a(n),b(m);
        for (auto &x : a) cin >> x;
        for (auto &x : b) cin >> x;
        Search q(a,b);
        q.run(-1,true);
        q.run(1,true);
        q.moving.print();
        q.fixed.print();
        q.run(-1,false);
        q.run(1,false);
        for (int v : q.possible) cout << v << ' ';
        cout << '\n';
    }
}
