// Exhaustive optional S04 insertion check. Input supplied by insertions.py.
// Also score the no-insertion case for comparison with the Python reconstruction.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <string>
#include <utility>
#include <stdexcept>
#include <tuple>
#include <unordered_map>
#include <vector>

using namespace std;
using Tick = __int128;
using Int = int64_t;
constexpr Tick second = 1000000000000000000LL;
constexpr Int unit = 100000000;
constexpr Int cut = unit * unit / 200;

void require(bool ok) {
    if (!ok) throw runtime_error("invalid input or stream");
}

Tick ticks() {
    string s;
    cin >> s;
    require(!s.empty() && s.size() <= 28);
    Tick t = 0;
    for (char c : s) {
        require('0' <= c && c <= '9');
        t = 10 * t + c - '0';
    }
    return t;
}

struct Call {
    int id, code;
    bool wearer;
    vector<Tick> t;
    Tick start() const { return t.front(); }
};

Call read_call(int id, int code, bool wearer) {
    int n;
    cin >> n;
    require(3 <= n && n < 100);
    Call a{id, code, wearer, {}};
    while (n--) {
        Tick v = ticks();
        require(a.t.empty() || a.t.back() < v);
        a.t.push_back(v);
    }
    return a;
}

size_t visible(const Call& a, Tick end) {
    return upper_bound(a.t.begin(), a.t.end(), end) - a.t.begin();
}

bool close_time(Tick a, Tick b) { return max(a,b) - min(a,b) <= second / 500; }

bool copy_at(const Call& w, const Call& c, Tick end) {
    size_t n = visible(w,end), m = visible(c,end);
    int hits = 0;
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j < m; ++j) {
            if (close_time(w.t[i],c.t[j])) { ++hits; break; }
        }
    }
    if (hits >= 2) return true;
    if (n != m || n < 3) return false;
    for (size_t i = 1; i < n; ++i)
        if (!close_time(w.t[i]-w.t[i-1], c.t[i]-c.t[i-1])) return false;
    return true;
}

using Features = array<double,11>;
struct Model {
    double intercept;
    Features mean, scale, weight;
    void read() {
        cin >> intercept;
        for (int i = 0; i < 11; ++i) {
            cin >> mean[i] >> scale[i] >> weight[i];
            require(scale[i] > 0);
        }
    }
    Int predict(const Features& x) const {
        double v = intercept;
        for (int i = 0; i < 11; ++i)
            v += weight[i] * clamp((x[i]-mean[i])/scale[i], -4., 4.);
        return llrint(unit / (1. + exp(-v)));
    }
};

double gap(Tick v) {
    require(v >= 0);
    return log1p(double((long double)v/second));
}

struct Forecasts {
    Model self, activity;
    // Cache is reset for each file. Codes distinguish every candidate offset.
    unordered_map<uint64_t,array<Int,2>> cache;
    array<Int,2> errors(const vector<const Call*>& v, int w, int c, int pw,
                        int pc, int first, int nw, int nc, Tick at) {
        uint64_t key = 0;
        for (int i : {w,c,pw,pc,first})
            key = (key << 8) | (i < 0 ? 0 : v[i]->code);
        key = (key << 16) | (nw << 8) | nc;
        auto it = cache.find(key);
        if (it != cache.end()) return it->second;
        const auto& t = v[w]->t;
        size_t n = visible(*v[w],at);
        require(n >= 3);
        Features x = {
            gap(at-t[0]), pw < 0 ? 0 : gap(t[0]-v[pw]->start()), double(pw < 0),
            pc < 0 ? 0 : gap(v[c]->start()-v[pc]->start()), double(pc < 0),
            double(nw), double(nc), double(n), gap(at-t[n-1]), gap(t[2]-t[0]),
            double((long double)(t[2]-2*t[1]+t[0])/(t[2]-t[0]))
        };
        Int p = self.predict(x), q = activity.predict(x);
        cout << "x " << p << ' ' << q;
        for (double val : x) cout << ' ' << val;
        cout << '\n';
        return cache[key] = {(p-q)*(p+q), (p-q)*(p+q-2*unit)};
    }
};

struct Score {
    Int n = 0, positive = 0, gain = 0;
    Int margin() const { return gain - n * cut; }
};
using Pair = array<Score,2>;

struct Stream {
    vector<const Call*> v;
    vector<Tick> t;
    vector<int> last, first, left, right;
    Tick end;

    explicit Stream(vector<const Call*> rows, Tick duration) : v(std::move(rows)), end(duration) {
        sort(v.begin(),v.end(),[](auto x,auto y) {
            return tie(x->t.front(),x->id) < tie(y->t.front(),y->id);
        });
        for (auto x : v) t.push_back(x->start());
        for (int i = 0; i < int(v.size()); ++i) {
            Tick d = t[i]+second;
            int f = upper_bound(t.begin(),t.end(),d) - t.begin() - 1;
            last.push_back(f);
            // Once later W starts are excluded, every later opener
            // through d is C, so the copy check is independent of flips.
            int h = i+1;
            while (h <= f && copy_at(*v[i],*v[h],d)) ++h;
            first.push_back(h <= f ? h : -1);
            left.push_back(upper_bound(t.begin(),t.end(),t[i]-second/100)-t.begin());
            right.push_back(lower_bound(t.begin(),t.end(),t[i]+second/100)-t.begin());
        }
    }

    Pair score(int a, int b, Forecasts& model) const {
        int n = int(v.size()), w = -1, c = -1, count[256] = {};
        int prior_w[256], prior_c[256], next_w[256];
        bool wearer[256];
        for (int i = 0; i < n; ++i) {
            wearer[i] = v[i]->wearer != (v[i]->id == a || v[i]->id == b);
            prior_w[i] = w;
            prior_c[i] = c;
            count[i+1] = count[i]+wearer[i];
            (wearer[i] ? w : c) = i;
        }
        int after = n;
        for (int i = n-1; i >= 0; --i) {
            next_w[i] = after;
            if (wearer[i]) after = i;
        }
        Pair result{};
        for (int i = 0; i < n; ++i) {
            int f = last[i], h = first[i], prev = prior_c[i];
            if (!wearer[i] || next_w[i] <= f || prev < 0 || t[i]-t[prev] > 15*second) continue;
            if (count[right[i]]-count[left[i]] != right[i]-left[i]) continue;
            if (f > i && h < 0) continue;
            int latest = f > i ? f : prev;
            Tick u = max(t[i]+second,v[i]->t[2]);
            if (h >= 0) u = max(u,v[h]->t[2]);
            u += second/5;
            if (u >= t[i]+16*second || v[latest]->t[2] > u || (f+1 < n && t[f+1] <= u)) continue;
            int l = lower_bound(t.begin(),t.begin()+f+1,u-15*second)-t.begin();
            int nw = count[f+1]-count[l], nc = f+1-l-nw;
            bool y = next_w[i]<n && t[next_w[i]] <= u+3*second;
            Int diff = model.errors(v,i,latest,prior_w[i],prior_c[latest],h,nw,nc,u)[y];
            for (int j = 0; j < 2; ++j) {
                if ((j ? end : t.back()) < u+3*second) continue;
                ++result[j].n;
                result[j].positive += y;
                result[j].gain += diff;
            }
        }
        return result;
    }
};

struct Minimum {
    Pair worst{};
    int variants = 0;
    bool nonempty = true;
    void add(const Pair& s) {
        for (int j = 0; j < 2; ++j) {
            if (variants == 0 || s[j].margin() < worst[j].margin()) worst[j] = s[j];
            nonempty &= s[j].n > 0;
        }
        ++variants;
    }
};

int main() {
    cin.exceptions(ios::failbit | ios::badbit);
    cout << setprecision(17);
    Forecasts model;
    model.self.read();
    model.activity.read();
    for (int file = 0; file < 17; ++file) {
        int n,k;
        cin >> n >> k;
        Tick end = ticks();
        require(n > 0 && n < 255 && k >= 0 && k <= 7 && n+6*k < 255);
        vector<Call> calls;
        vector<pair<int,int>> edits{{-1,-1}};
        for (int i = 0; i < n; ++i) {
            int id;
            bool w;
            cin >> id >> w;
            require(0 <= id && id < 399);
            calls.push_back(read_call(id,i+1,w));
            edits.emplace_back(id,-1);
            for (int j = 0; j < i; ++j) edits.emplace_back(calls[j].id,id);
        }
        vector<bool> yes(k);
        int variants = 1;
        for (int i = 0; i < k; ++i) {
            bool y;
            cin >> y;
            yes[i] = y;
            variants *= 7;
            Call original = read_call(399+i,0,false);
            for (int s = 1; s <= 6; ++s) {
                Call alt = original;
                alt.code = int(calls.size())+1;
                alt.wearer = s%2;
                for (auto& t : alt.t) t += s<=2 ? 0 : (s<=4 ? -second/50 : second/50);
                require(alt.start() > 0 && alt.t.back() < end);
                calls.push_back(std::move(alt));
            }
        }
        vector<array<Minimum,4>> result(edits.size());
        model.cache.clear();
        for (int code = 0; code < variants; ++code) {
            vector<const Call*> seq;
            for (int i = 0; i < n; ++i) seq.push_back(&calls[i]);
            int rest = code;
            bool fixed = true, shifted = true;
            for (int i = 0; i < k; ++i) {
                int s = rest%7;
                rest /= 7;
                if (!s) continue;
                fixed &= yes[i] && s<=2;
                shifted &= yes[i];
                seq.push_back(&calls[n+6*i+s-1]);
            }
            Stream stream(std::move(seq),end);
            for (size_t i = 0; i < edits.size(); ++i) {
                auto [a,b] = edits[i];
                auto score = stream.score(a,b,model);
                if (!code) result[i][0].add(score);
                if (fixed) result[i][1].add(score);
                if (shifted) result[i][2].add(score);
                result[i][3].add(score);
            }
        }
        for (size_t i = 0; i < edits.size(); ++i) {
            for (int g = 0; g < 4; ++g) {
                const auto& r = result[i][g];
                cout << "m " << file << ' ' << edits[i].first << ' ' << edits[i].second
                     << ' ' << g << ' ' << r.variants << ' ' << r.nonempty;
                for (auto s : r.worst) cout << ' ' << s.n << ' ' << s.positive << ' ' << s.gain;
                cout << '\n';
            }
        }
    }
    return !cout.flush();
}
