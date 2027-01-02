#pragma once
// Independent implementation of the 2017 array rules in plan.md. Seconds and milliseconds.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace array2017 {
using std::vector;
inline void ensure(bool pass, const std::string &message) {
    if (!pass) throw std::runtime_error(message);
}

struct Click { double t, z; };
struct Event { int row; double a, b, z; };
struct Recording {
    std::string name, encounter;
    vector<Click> marks;
    vector<Event> calls;
};

inline double middle(double *v, int n) {
    ensure(n > 0, "empty median");
    if (n == 1) return v[0];
    if (n == 2) return (v[0]+v[1])*.5;
    std::sort(v, v+n);
    return n%2 ? v[n/2] : (v[n/2-1]+v[n/2])*.5;
}
inline double median(const vector<double> &data, int begin, int end) {
    vector<double> copy(data.begin()+begin, data.begin()+end);
    return middle(copy.data(), end-begin);
}
inline void refine(Recording &r) {
    // Only refine the printed direction of a listed coda. Do not classify new events.
    struct Run { double begin, last; vector<double> z; };
    vector<Run> live;
    vector<int> found(r.calls.size());
    auto finish = [&](Run &u) {
        if (u.z.size() < 3) return;
        for (size_t i=0; i<r.calls.size(); ++i) {
            auto &c = r.calls[i];
            if (u.begin != c.a || u.last != c.b) continue;
            double z = middle(u.z.data(), int(u.z.size()));
            ensure(std::abs(z-c.z) <= .000050001, "direction differs");
            ++found[i];
            c.z = z;
        }
    };
    for (const auto &p: r.marks) {
        int next = -1;
        double best = .12;
        for (size_t j=0; j<live.size();) {
            Run &u = live[j];
            if (p.t-u.last > .45) {
                finish(u);
                live.erase(live.begin()+j);
                continue;
            }
            const int n = int(u.z.size()), k = std::min(4, n);
            double sample[4];
            std::copy(u.z.end()-k, u.z.end(), sample);
            const double gap = std::abs(middle(sample,k)-p.z);
            if (gap < best || (next < 0 && gap == best)) {
                best = gap;
                next = int(j);
            }
            ++j;
        }
        if (next < 0) live.push_back(Run{p.t,p.t,{p.z}});
        else {
            live[next].z.push_back(p.z);
            live[next].last = p.t;
        }
    }
    for (auto &u: live) finish(u);
    for (size_t i=0; i<found.size(); ++i)
        ensure(found[i] == 1, "ambiguous or missing run at row "+std::to_string(r.calls[i].row));
}

inline vector<Recording> read(std::istream &in) {
    const uint16_t one = 1;
    ensure(*reinterpret_cast<const unsigned char*>(&one)==1, "need little-endian host");
    int nr;
    ensure(bool(in>>nr) && nr==46, "expected 46 tables");
    vector<Recording> out(nr);
    for (auto &r: out) {
        int n, m;
        ensure(bool(in>>r.name>>r.encounter>>n>>m) && n>=0 && n<=472537 && m>=0 && m<=844,
               "bad table header");
        for (int j=0; j<m; ++j) {
            int i, a, b, z;
            ensure(bool(in>>i>>a>>b>>z), "truncated coda row");
            r.calls.push_back({i, a/1e5, b/1e5, z/1e4});
        }
        ensure(in.get()=='\n', "missing header delimiter");
        vector<int32_t> pairs(2*n);
        ensure(bool(in.read(reinterpret_cast<char*>(pairs.data()),2*n*sizeof(int32_t))),
               "short table");
        for (int j=0; j<n; ++j)
            r.marks.push_back({pairs[2*j]/1e5, pairs[2*j+1]/1e4});
        if (m) refine(r);
    }
    return out;
}

struct Chain {
    double t, d, u=0, p=.02*.02, c=0, v=.02*.02;
    vector<int> raw;
    Chain(Click start, int ix): t(start.t), d(start.z), raw{ix} {}
    double variance(double h) const {
        return p+2*h*c+h*h*v+.08*.08*std::pow(h,3)/3;
    }
    double distance(Click x) const {
        double h = x.t-t;
        if (h > 12) return 1.;
        return std::abs(x.z-d-u*h)/std::min(.25,4*std::sqrt(variance(h)+.02*.02));
    }
    void extend(Click x, int ix) {
        const double h=x.t-t, pp=variance(h), cc=c+h*v+.08*.08*h*h/2;
        const double a=pp/(pp+.02*.02), b=cc/(pp+.02*.02), diff=x.z-d-u*h;
        d=d+u*h+a*diff;
        u+=b*diff;
        t=x.t;
        p=(1-a)*pp;
        c=(1-a)*cc;
        v=v+.08*.08*h-b*cc;
        raw.push_back(ix);
    }
};

// Preserve creation order among competing tracks. Retire in batches as in the reference.
inline vector<vector<int>> follow(const vector<Click> &marks) {
    vector<vector<int>> done;
    vector<Chain> live;
    for (int i=0; i<int(marks.size()); ++i) {
        Click x=marks[i];
        int chosen=-1;
        double best=1.;
        for (int j=0; j<int(live.size()); ++j) {
            double miss=live[j].distance(x);
            if (miss < best) {chosen=j; best=miss;}
        }
        if (chosen < 0) live.emplace_back(x,i);
        else live[chosen].extend(x,i);
        if (i%100 == 0) {
            for (auto &chain: live)
                if (x.t-chain.t > 12) done.push_back(std::move(chain.raw));
            live.erase(std::remove_if(live.begin(),live.end(),
                       [x](const Chain &u){return x.t-u.t > 12;}),live.end());
        }
    }
    for (auto &chain: live) done.push_back(std::move(chain.raw));
    return done;
}

enum class Response { ineligible, none, pause, loss };
inline const char* word(Response w) {
    switch (w) {
        case Response::pause: return "pause";
        case Response::loss: return "loss";
        case Response::none: return "none";
        default: return "ineligible";
    }
}

struct Track {
    int ix;
    vector<int> raw, kept;
    vector<double> time, delay, gap;
    vector<char> regular;

    bool ok(int j, int stop) const {
        int start=std::max(j-5,0), end=std::min(j+6,stop);
        double buffer[11];
        std::copy(gap.begin()+start,gap.begin()+end,buffer);
        double m=middle(buffer,end-start);
        return m>.3 && m<2 && std::abs(gap[j]/m-1)<.25;
    }

    Track(int number, vector<int> indices, const vector<Click> &marks)
        : ix(number), raw(std::move(indices)) {
        int last=-1;
        for (int j: raw) {
            if (last < 0 || marks[j].t-marks[last].t>.03) {
                if (!time.empty()) gap.push_back(marks[j].t-time.back());
                time.push_back(marks[j].t);
                delay.push_back(marks[j].z);
                kept.push_back(j);
            }
            last=j;
        }
        for (int j=0; j<int(gap.size()); ++j)
            regular.push_back(ok(j,int(gap.size())));
    }

    Response at(Event e, bool correct) const {
        if (time.front()>e.a-15 || time.back()<e.a-4) return Response::ineligible;
        int end=int(std::lower_bound(time.begin(),time.end(),e.a)-time.begin());
        int start=int(std::lower_bound(time.begin(),time.begin()+end,e.a-15)-time.begin());
        if (end-start < 9) return Response::ineligible;
        vector<double> used;
        double longest=0;
        for (int j=start; j<end-1; ++j) {
            bool good = correct && j>=end-6 ? ok(j,end-1) : regular[j];
            if (good) used.push_back(gap[j]);
            longest=std::max(longest,gap[j]);
        }
        if (used.size()<8) return Response::ineligible;
        double m=middle(used.data(),int(used.size()));
        double bound=std::max(4.,3*m);
        if (longest>=bound || e.a-time[end-1]>2*m ||
            std::abs(median(delay,start,end)-e.z)<1) return Response::ineligible;
        for (int j=end-1; j<int(time.size()) && time[j]<=e.b+4; ++j) {
            if (j==int(gap.size())) return Response::loss;
            if (gap[j]>=bound) return Response::pause;
        }
        return Response::none;
    }
};

inline vector<Track> tracks(const vector<Click> &marks, int min_length=18) {
    auto chains=follow(marks);
    vector<Track> out;
    for (int i=0; i<int(chains.size()); ++i)
        if (int(chains[i].size())>=min_length)
            out.emplace_back(i,std::move(chains[i]),marks);
    return out;
}
}  // namespace array2017
