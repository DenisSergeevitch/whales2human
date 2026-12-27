// Stream records, trial instructions and unscored counts. See replay.py.
#include "panel.hpp"
namespace calibration {
struct Selection { int row, track; double end; };
struct Edits {
    double d;
    vector<char> removed, complete;
    int cases=0, chosen=0;
    explicit Edits(const Table &a)
        :d(get<double>()),removed(a.r.marks.size()),complete(removed) {
        ensure(std::abs(d)>=60 && std::abs(d)<=600,"bad trial move");
        vector<Selection> cases_here;
        for (auto src:a.r.calls) {
            auto cue=moved(src,d);
            if (cue.b+4+12>a.last()) continue;
            for (int k=0; k<int(a.listeners.size()); ++k) {
                const auto &b=a.listeners[k];
                if (b.at(cue,false)!=Response::ineligible)
                    cases_here.push_back({cue.row,k,cue.b});
            }
        }
        cases=int(cases_here.size());
        give(int32_t(cases));
        for (auto f:cases_here) {
            give(int32_t(f.row));
            give(int32_t(a.listeners[f.track].raw.front()));
            give(f.end);
        }
        std::cout.flush();
        // Python uses the same NumPy generator, interleaving moves and selections.
        for (auto f:cases_here) {
            double l=get<double>(),h=get<double>();
            if (l<0) {ensure(l==-1 && h==-1,"bad skip");continue;}
            ensure(l>f.end && h>l,"bad interval");
            ++chosen;
            const auto &b=a.listeners[f.track];
            const auto &p=a.r.marks;
            for (int j:b.kept) {
                if (p[j].t<=l || p[j].t>=h) continue;
                int i=j;
                while (i>0 && p[j].t-p[i-1].t<1e-7) --i;
                for (;i<int(p.size()) && std::abs(p[i].t-p[j].t)<1e-7;++i)
                    complete[i]=removed[i]=1;
            }
            for (int j:b.raw)
                if (p[j].t>l && p[j].t<h) complete[j]=1;
        }
    }
    static vector<Track> refit(const Table &a,const vector<char> &mask) {
        vector<Click> kept;
        kept.reserve(mask.size());
        for (int i=0;i<int(mask.size());++i)
            if (!mask[i]) kept.push_back(a.r.marks[i]);
        return tracks(kept);
    }
};

void observed(const vector<Table> &data,int groups) {
    Output out(6,groups);
    for (const auto &a:data) {
        if (!a.r.calls.empty()) {
            Index ix(a.listeners,a.last(),false);
            series(out,a,0,ix,a.r.calls,0.);
            series(out,a,1,ix,a.r.calls,0.,-10.);
        }
        Index cut(a.listeners,a.last(),true);
        controls(out,a,2,cut,a.sound,0.);
    }
    out.send();
}

void trial(const vector<Table> &data,int groups,bool full) {
    Output out(full?11:1,groups,full?MOVES+1:1);
    Counts summary{};
    for (const auto &a:data) {
        Edits e(a);
        summary[0]+=e.cases;
        summary[1]+=e.chosen;
        summary[2]+=std::accumulate(e.removed.begin(),e.removed.end(),0);
        summary[3]+=std::accumulate(e.complete.begin(),e.complete.end(),0);
        vector<Track> refit;
        if (e.chosen) refit=Edits::refit(a,e.removed);
        const auto &tracks1=e.chosen ? refit : a.listeners;
        if (!full) {
            out.add(0,0,a.group,direct(tracks1,a.r.calls,e.d,a.last(),false));
            continue;
        }
        auto kept=inside(a,e.d);
        if (!a.r.calls.empty()) {
            Index ix(tracks1,a.last(),false);
            series(out,a,0,ix,a.r.calls,e.d,0.,true);
        }
        bool same=e.complete==e.removed;
        {
            Index ix(tracks1,a.last(),true);
            series(out,a,1,ix,a.r.calls,e.d,0.,true);
            series(out,a,2,ix,a.r.calls,e.d);
            controls(out,a,3,ix,kept,e.d);
            if (same) controls(out,a,7,ix,kept,e.d);
        }
        if (!same) {
            auto tracks2=Edits::refit(a,e.complete);
            Index ix(tracks2,a.last(),true);
            controls(out,a,7,ix,kept,e.d);
        }
    }
    for (auto x:summary) give(x);
    out.send();
}

void tests() {
    vector<Click> marks;
    for (int i=0;i<160;++i)
        if (i<66 || i>74) {
            marks.push_back({.5*i,1.});
            if (i%7==0) marks.push_back({.5*i+.02,1.001});
        }
    auto set=tracks(marks);
    ensure(set.size()==1,"simple track");
    int compared=0;
    for (bool cut:{false,true}) {
        Index x(set,81,cut);
        ensure(x.count({{0,30.,31.,2.}},0,true)==Counts{1,0,1,1},"pause");
        ensure(x.count({{0,30.,31.,1.999}},0,true)==Counts{},"direction");
        ensure(x.count({{0,66.,66.,2.}},0,true)==Counts{},"coverage");
        for (int k=0;k<180;++k) for (double shift:{-1e-11,0.,1e-11})
            for (double z:{1.,2.,-1.}) {
                x.count({{0,.5*k,.5*k+1.2,z}},shift,true);
                ++compared;
            }
    }
    Recording r;
    r.marks={{10,1},{10.04,1},{10.08,1},{40,1},{40.04,1},{40.08,1},
             {45,1},{45.38,1},{45.76,1},{46.14,1},{77,1},{77.04,1},{77.08,1}};
    r.calls={{0,47.,48.,2.}};
    auto cues=schedule(r);
    ensure(cues[1].empty() && cues[2].size()==2 && cues[2][1].a==77,"control exclusions");
    std::cout<<compared<<" indexed and direct boundary checks, six counts, control test passed\n";
}
void run() {
    auto recordings=read(std::cin);
    std::set<std::string> labels;
    for (auto &r:recordings) labels.insert(r.encounter);
    int groups=int(labels.size());
    vector<Table> data;
    for (auto &r:recordings) {
        int g=int(std::distance(labels.begin(),labels.find(r.encounter)));
        data.emplace_back(std::move(r),g);
    }
    for (;;) {
        int32_t command=get<int32_t>();
        if (command==0) return;
        if (command==1) observed(data,groups);
        else if (command==2 || command==3) trial(data,groups,command==3);
        else throw std::runtime_error("unknown request");
    }
}
} // namespace calibration

int main(int argc,char **argv) {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        if (argc==2 && std::string(argv[1])=="test") calibration::tests();
        else calibration::run();
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
