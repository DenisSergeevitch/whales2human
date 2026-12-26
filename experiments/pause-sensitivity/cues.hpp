#pragma once
// Negative control times come from the same sound record as the coda schedule.
#include "../recurring-tracks/tracks.hpp"
namespace calibration {
using namespace array2017;
using Schedule = std::array<vector<Event>, 3>; // coda, ordinary, burst

inline Schedule schedule(const Recording &r) {
    struct Run { vector<double> t,z; };
    vector<Run> open;
    Schedule cues{r.calls, {}, {}};
    auto close = [&](Run &a) {
        int n=int(a.t.size());
        if (n < 3) return;
        vector<double> dt;
        for (int i=1; i<n; ++i) dt.push_back(a.t[i]-a.t[i-1]);
        double gap=middle(dt.data(),n-1);
        int kind=(gap<.06 ? 2 : (gap>.33 && n>=4 ? 1 : 0));
        if (kind)
            cues[kind].push_back({0,a.t.front(),a.t.back(),middle(a.z.data(),n)});
    };
    for (auto m:r.marks) {
        int next=-1;
        double best=.12;
        for (int j=0; j<int(open.size());) {
            auto &a=open[j];
            if (m.t-a.t.back()>.45) {
                close(a);
                open.erase(open.begin()+j);
                continue;
            }
            int n=int(a.t.size());
            double diff=std::abs(median(a.z,std::max(0,n-4),n)-m.z);
            if (diff<best || (next<0 && diff==best)) {next=j;best=diff;}
            ++j;
        }
        if (next<0) open.push_back({{m.t},{m.z}});
        else {
            open[next].t.push_back(m.t);
            open[next].z.push_back(m.z);
        }
    }
    for (auto &a:open) close(a);
    for (int kind:{1,2}) {
        auto &list=cues[kind];
        std::stable_sort(list.begin(),list.end(),[](auto x,auto y){
            return std::tie(x.a,x.b)<std::tie(y.a,y.b);
        });
        vector<Event> out;
        for (auto u:list) {
            if (!out.empty() && u.a-out.back().a<=30) continue;
            bool clear=true;
            for (auto v:r.calls)
                if (v.a>u.a-30 && v.a<u.b+16) {clear=false;break;}
            if (!clear) continue;
            u.b=std::min(u.b,u.a+2);
            out.push_back(u);
        }
        list.swap(out);
    }
    return cues;
}
} // namespace calibration
