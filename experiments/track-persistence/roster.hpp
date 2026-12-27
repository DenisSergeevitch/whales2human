#pragma once
// Reuse the verified array tracker and the same reference scheduling as in step 7.
#include "../pause-sensitivity/panel.hpp"
namespace persistence {
using namespace calibration;
constexpr int ARMS=5;
using Key = std::pair<int,int>; // coda row and pre-cue anchor, on the unedited table
struct Case {
    int track;
    Event cue;
    int anchor;
    Response response;
    Key key() const {return {cue.row,anchor};}
};

inline vector<Case> collect(const vector<Track> &list,const Schedule &s,double shift,
                            double last,const vector<int> &original={}) {
    vector<Case> roster;
    for (const auto &src:s[0]) {
        auto cue=moved(src,shift);
        if (cue.b+4+12>last) continue;
        for (int t=0;t<int(list.size());++t) {
            const auto &b=list[t];
            auto w=b.at(cue,true);
            if (w==Response::ineligible) continue;
            auto i=std::lower_bound(b.time.begin(),b.time.end(),cue.a)-b.time.begin();
            int anchor=b.kept.at(i-1);
            roster.push_back({t,cue,original.empty()?anchor:original.at(anchor),w});
        }
    }
    return roster;
}

struct Draw {
    double chance, first, l, h;
    bool select(int arm) const {
        if (!arm) return false;
        return (arm%2 ? chance : first)<(arm<=2 ? .2 : .1);
    }
};

enum Field {eligible, paths, selected, chosen_paths, removed, empty_cut, lost_links,
            new_links, later, lost_later, lost_after_selection, selected_to_pause,
            new_pause, paired_after, all_pauses, all_losses, selected_unlinked, N_FIELDS};
using Metrics=std::array<int32_t,N_FIELDS>;
struct Mask {
    vector<char> gone;
    Metrics x{};
    Mask(const Table &a,const vector<Case> &cases,const vector<Draw> &draws,int arm)
        : gone(a.r.marks.size()) {
        std::set<int> included, picked;
        const auto &p=a.r.marks;
        for (size_t j=0;j<cases.size();++j) {
            const auto &q=cases[j];
            included.insert(q.track);
            const auto &u=draws[j];
            if (!u.select(arm)) continue;
            ++x[selected];
            picked.insert(q.track);
            const auto &b=a.listeners[q.track];
            bool any=false;
            for (int k:b.raw)
                if (p[k].t>u.l && p[k].t<u.h) {gone[k]=1;any=true;}
            x[empty_cut]+=!any;
            for (int k:b.kept) {
                if (p[k].t<=u.l || p[k].t>=u.h) continue;
                int left=k;
                while (left>0 && p[k].t-p[left-1].t<1e-7) --left;
                for (int i=left;i<int(p.size()) && std::abs(p[i].t-p[k].t)<1e-7;++i)
                    gone[i]=1;
            }
        }
        x[eligible]=int(cases.size());
        x[paths]=int(included.size());
        x[chosen_paths]=int(picked.size());
        x[removed]=std::accumulate(gone.begin(),gone.end(),0);
    }
};

// Link only by the same last mark in the same input, never by a refitted track number.
inline void compare(Metrics &x,const vector<Case> &before,const vector<Case> &after,
                    const vector<Draw> &draws,int arm) {
    std::map<Key,Response> by_key;
    for (auto &q:after) {
        ensure(by_key.emplace(q.key(),q.response).second,"anchor reused");
        ++x[paired_after];
        x[all_pauses]+=q.response==Response::pause;
        x[all_losses]+=q.response==Response::loss;
    }
    std::map<int,double> first, chosen;
    for (size_t j=0;j<before.size();++j) {
        const auto &q=before[j];
        first.emplace(q.track,q.cue.a);
        if (draws[j].select(arm)) chosen.emplace(q.track,q.cue.a);
    }
    for (size_t j=0;j<before.size();++j) {
        const auto &q=before[j];
        bool is_later=q.cue.a>first.at(q.track);
        bool earlier=chosen.count(q.track) && chosen.at(q.track)<q.cue.a;
        bool pick=draws[j].select(arm);
        x[later]+=is_later;
        auto it=by_key.find(q.key());
        if (it==by_key.end()) {
            ++x[lost_links];
            x[lost_later]+=is_later;
            x[lost_after_selection]+=earlier;
            x[selected_unlinked]+=pick;
        } else {
            if (pick && it->second==Response::pause) {
                ++x[selected_to_pause];
                x[new_pause]+=q.response!=Response::pause;
            }
            by_key.erase(it);
        }
    }
    x[new_links]=int(by_key.size());
    ensure(x[paired_after]==x[eligible]-x[lost_links]+x[new_links],"broken case accounting");
    ensure(x[lost_after_selection]<=x[lost_later],"misordered calls");
}

} // namespace persistence
