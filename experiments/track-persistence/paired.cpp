// One CPU. Python supplies the shifts and draws. Emit counts without any decision.
#include "roster.hpp"
namespace persistence {
vector<Draw> randomize(const Table &a,const vector<Case> &roster) {
    give(int32_t(roster.size()));
    for (const auto &q:roster) {
        give(int32_t(q.cue.row));
        give(int32_t(a.listeners[q.track].raw.front()));
        give(int32_t(q.anchor));
        give(q.cue.b);
    }
    std::cout.flush();
    std::map<int,double> first;
    vector<Draw> v;
    for (const auto &q:roster) {
        double u=get<double>(), l=get<double>(), h=get<double>();
        ensure(0<=u && u<1 && l>q.cue.b && h>l,"invalid selection");
        double p=first.emplace(q.track,u).first->second;
        v.push_back({u,p,l,h});
    }
    return v;
}

// Accumulate one table at a time. Identical deletion masks give identical counts
// even when the assignments responsible for them are different.
void one(Output &out,vector<Metrics> &detail,const Table &a,double shift) {
    Schedule s=inside(a,shift);
    if (s[0].empty() && s[1].empty() && s[2].empty()) {
        give(int32_t(0));
        std::cout.flush();
        return;
    }
    auto original=collect(a.listeners,s,shift,a.last());
    auto draws=randomize(a,original);
    vector<Mask> masks;
    for (int arm=0;arm<ARMS;++arm) masks.emplace_back(a,original,draws,arm);
    Output tmp(4,1);
    vector<bool> visited(ARMS,false);
    for (int i=0;i<ARMS;++i) {
        if (visited[i]) continue;
        const auto &mask=masks[i];
        vector<Track> refit;
        vector<int> raw;
        if (mask.x[removed]) {
            vector<Click> keep;
            for (int j=0;j<int(a.r.marks.size());++j)
                if (!mask.gone[j]) {raw.push_back(j);keep.push_back(a.r.marks[j]);}
            refit=tracks(keep);
        }
        const auto &list=mask.x[removed]?refit:a.listeners;
        auto after=mask.x[removed]?collect(list,s,shift,a.last(),raw):original;
        Index ix(list,a.last(),true);
        std::fill(tmp.cube.begin(),tmp.cube.end(),Counts{});
        // A table's public group need not be zero. Count within this table alone.
        auto tally=[&](int arm,const vector<Event> &calls,double early=0.) {
            if (calls.empty()) return;
            for (int j=0;j<=MOVES;++j) {
                double move=shift+a.shifts[j]+early;
                tmp.add(arm,j,0,ix.count(calls,move,j==0 || j==1 || j==MOVES));
            }
        };
        tally(0,s[0]);
        tally(1,s[0],-10.);
        tally(2,s[1]);
        tally(3,s[2]);
        for (int v=i;v<ARMS;++v) {
            if (mask.gone!=masks[v].gone) continue;
            ensure(!visited[v],"duplicate arm");
            visited[v]=true;
            auto &x=masks[v].x;
            compare(x,original,after,draws,v);
            ensure(x[paired_after]==tmp.cube[0][2] && x[all_pauses]==tmp.cube[0][0] &&
                   x[all_losses]==tmp.cube[0][1],"different paired totals");
            auto &target=detail[v*out.groups+a.group];
            for (int k=0;k<N_FIELDS;++k) target[k]+=x[k];
            for (int kind=0;kind<4;++kind)
                for (int j=0;j<=MOVES;++j)
                    out.add(v*4+kind,j,a.group,tmp.cube[kind*(MOVES+1)+j]);
        }
    }
}

void run() {
    auto recordings=read(std::cin);
    std::set<std::string> labels;
    for (auto &r:recordings) labels.insert(r.encounter);
    int groups=int(labels.size());
    vector<Table> data;
    for (auto &r:recordings) {
        ensure(std::is_sorted(r.calls.begin(),r.calls.end(),[](Event l,Event r){return l.a<r.a;}),
               "unsorted calls");
        int g=int(std::distance(labels.begin(),labels.find(r.encounter)));
        data.emplace_back(std::move(r),g);
    }
    for (;;) {
        int32_t cmd=get<int32_t>();
        if (cmd==0) return;
        ensure(cmd==4,"unknown command");
        vector<Metrics> detail(groups*ARMS);
        Output out(ARMS*4,groups);
        for (const auto &a:data) {
            double d=get<double>();
            ensure(std::abs(d)>=60 && std::abs(d)<=600,"bad shift");
            one(out,detail,a,d);
        }
        give(int32_t(N_FIELDS));
        for (const auto &m:detail) for (auto x:m) give(x);
        out.send();
    }
}

void test() {
    Draw a{.15,.15,7,13}, b{.05,.15,21,28}, c{.3,.15,30,35};
    ensure(!a.select(0) && a.select(1) && a.select(2) && !a.select(3) && !a.select(4),
           "initial assignment");
    ensure(b.select(1) && b.select(2) && b.select(3) && !b.select(4),"re-use first draw");
    ensure(!c.select(1) && c.select(2),"persistence");
    Draw e{.2,.1,20,28};
    ensure(!e.select(1) && !e.select(4),"strict threshold");
    vector<Case> old{{1,{1,5,6,0},8,Response::none},{1,{2,19,20,0},10,Response::pause},
                     {1,{3,28,29,0},12,Response::none}};
    vector<Case> next{{2,{1,5,6,0},8,Response::pause},{3,{2,19,20,0},9,Response::loss},
                      {5,{3,28,29,0},12,Response::none}};
    Metrics x{};
    x[eligible]=3;
    compare(x,old,next,{a,b,c},2);
    ensure(x[later]==2 && x[lost_later]==1 && x[lost_after_selection]==1 &&
           x[lost_links]==1 && x[new_links]==1 && x[selected_to_pause]==1 &&
           x[new_pause]==1 && x[selected_unlinked]==1,"link accounting");
    std::cout<<"Same random number, strict cutoffs, repeated paths and last-click links passed.\n";
}
} // namespace persistence

int main(int argc,char **argv) {
    std::ios_base::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        if (argc==2 && std::string(argv[1])=="test") persistence::test();
        else persistence::run();
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
