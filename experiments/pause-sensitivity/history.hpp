#pragma once
// The kept marks in [s-15,s) change only at a click and 15 seconds after one.
// Index possible histories by second, then test the original inequalities exactly.
#include "../recurring-tracks/tracks.hpp"
namespace calibration {
using namespace array2017;
using Counts = std::array<int32_t,4>;  // pauses, losses, pairs, events with a pair

inline void add(Counts &total, Response w) {
    total[0]+=w==Response::pause;
    total[1]+=w==Response::loss;
    total[2]+=w!=Response::ineligible;
}
inline Event moved(Event e,double shift) {
    e.a+=shift;
    e.b+=shift;
    return e;
}
inline Counts direct(const vector<Track> &tracks, const vector<Event> &calls, double shift,
                     double last, bool corrected) {
    Counts result{};
    for (auto src:calls) {
        auto cue=moved(src,shift);
        if (cue.b+4+12>last) continue;
        auto n=result[2];
        for (const auto &t:tracks) add(result,t.at(cue,corrected));
        result[3]+=result[2]>n;
    }
    return result;
}

struct Window {
    const Track *track;
    int start, end;   // lower_bound(s-15), lower_bound(s)
    double m, z;

    Response at(Event cue) const {
        const auto &t=track->time;
        double s=cue.a, a=s-15;
        if (s<=t[end-1] || (end<int(t.size()) && s>t[end]) ||
            (start>0 && a<=t[start-1]) || a>t[start] || a<t[0] || t.back()<s-4 ||
            s-t[end-1]>2*m || std::abs(z-cue.z)<1) return Response::ineligible;
        double limit=std::max(4.,3*m);
        for (int k=end-1; k<int(t.size()) && t[k]<=cue.b+4; ++k) {
            if (k+1==int(t.size())) return Response::loss;
            if (track->gap[k]>=limit) return Response::pause;
        }
        return Response::none;
    }
};

struct Index {
    vector<vector<Window>> bin;
    double last;
    bool cut;
    const vector<Track> &list;
    Index(const vector<Track> &tracks, double stop, bool corrected)
        : bin(size_t(std::max(stop+2,2.))), last(stop), cut(corrected), list(tracks) {
        for (const auto &b:list) index(b);
    }

    void index(const Track &b) {
        const auto &t=b.time;
        constexpr double pad=1e-8; // only broadens the search, never changes qualification
        vector<double> used;
        for (int i=9; i<=int(t.size()); ++i) {
            double low=t[i-1], high=(i<int(t.size()) ? t[i] : t.back()+4);
            if (high<t.front()+15-pad) continue;
            int j=int(std::lower_bound(t.begin(),t.begin()+i,low-15-pad)-t.begin());
            if (j>i-9) continue;
            // Full-track flags are identical except for at most five intervals.
            std::array<bool,5> tail{};
            if (cut) for (int k=i-6; k<i-1; ++k) tail[k-i+6]=b.ok(k,i-1);
            for (; j<=i-9 && (!j || t[j-1]<high-15+pad); ++j) {
                double a=std::max(low,t[j>0 ? j-1 : 0]+15);
                double u=std::min(high,t[j]+15);
                if (a>u+pad) continue;
                double longest=0;
                used.clear();
                for (int k=j; k<i-1; ++k) {
                    longest=std::max(longest,b.gap[k]);
                    bool ok=(cut && k>=i-6 ? tail[k-i+6] : bool(b.regular[k]));
                    if (ok) used.push_back(b.gap[k]);
                }
                if (used.size()<8) continue;
                double m=middle(used.data(),int(used.size()));
                if (longest>=std::max(4.,3*m) || a>low+2*m+pad) continue;
                double z=median(b.delay,j,i);
                for (int sec=std::max(0,int(a-pad)); sec<=int(u+pad) && sec<int(bin.size()); ++sec)
                    bin[sec].push_back({&b,j,i,m,z});
            }
        }
    }
    Counts count(const vector<Event> &source,double shift,bool verify=false) const {
        Counts result{};
        for (auto e:source) {
            e=moved(e,shift);
            if (e.a<0 || e.b+4+12>last) continue;
            auto n=result[2];
            for (const Window &w:bin.at(size_t(e.a))) add(result,w.at(e));
            result[3]+=result[2]>n;
        }
        if (verify)
            ensure(result==direct(list,source,shift,last,cut),"indexed history differs from direct");
        return result;
    }
};
} // namespace calibration
