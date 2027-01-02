// S08 conditional replay. The shared reader validates and refines the fixed labels.
#include "../recurring-tracks/tracks.hpp"
#include <map>
#include <random>
#include <set>

namespace {
using namespace array2017;
struct History {
    const Track *track;
    int start, end;
    double m, z, age;
};

bool echo(const History &b, const History &c) {
    vector<double> lags;
    for (int i=b.start; i<b.end; ++i)
        for (int j=c.start; j<c.end; ++j) {
            double lag=b.track->time[i]-c.track->time[j];
            if (std::abs(lag)<2) lags.push_back(lag);
        }
    std::sort(lags.begin(),lags.end());
    int n=std::min(b.end-b.start,c.end-c.start);
    for (int i=0, j=0; j<int(lags.size()); ++j) {
        while (lags[j]>lags[i]+.003) ++i;
        if (5*(j-i+1)>=4*n) return true;
    }
    return false;
}

struct Break {
    bool loss=false, early=false, pause=false;
    double left=0, right=0;
};
Break outcome(const History &b, double t) {
    auto &x=*b.track;
    for (int j=b.end-1; j<int(x.time.size()) && x.time[j]<=t+4; ++j) {
        if (j==int(x.gap.size())) return {true};
        if (x.gap[j]>=std::max(4.,3*b.m))
            return {false,x.time[j]<t,x.time[j]>=t,x.time[j],x.time[j+1]};
    }
    return {};
}

struct Pair {
    vector<History> group;
    const char *reason=nullptr;
    Break b,c;
    bool joint=false, witness=false, all=false;
    bool lost() const { return b.loss && c.loss; }
    double distance(const Pair &other) const {
        auto diff=[](History x, History y) {
            return std::abs(std::log(x.m)-std::log(y.m))+std::abs(x.age/x.m-y.age/y.m);
        };
        return diff(group.front(),other.group.front())+diff(group.back(),other.group.back());
    }
};

struct Array {
    const vector<Click> &marks;
    double last;
    vector<Track> paths;
    vector<vector<const Track*>> active;
    Array(const vector<Click> &raw, double stop):marks(raw),last(stop),
          paths(tracks(raw,9)),active(size_t(last)+2) {
        for (const auto &x:paths)
            for (int j=int(x.time.front()+15); j<=int(std::min(last,x.time.back()+4)); ++j)
                active.at(j).push_back(&x);
    }

    Pair score(const Event &cue, double shift) const {
        double t=cue.b+shift+1;
        Pair p;
        auto skip=[&](const char *why) {p.reason=why;return p;};
        if (cue.a+shift<0 || t+16>last) return skip("edge");
        for (auto x:active.at(int(t))) {
            const auto &v=x->time;
            if (v.front()>t-15) continue;
            int i=int(std::lower_bound(v.begin(),v.end(),t-15)-v.begin());
            int j=int(std::lower_bound(v.begin()+i,v.end(),t)-v.begin());
            if (j-i<9) continue;
            vector<double> good;
            double longest=0;
            for (int k=i; k<j-1; ++k) {
                longest=std::max(longest,x->gap[k]);
                if (k<j-6 ? x->regular[k] : x->ok(k,j-1)) good.push_back(x->gap[k]);
            }
            if (good.size()<8) continue;
            double m=middle(good.data(),int(good.size())), age=t-v[j-1];
            if (age>2*m || longest>=std::max(4.,3*m)) continue;
            double z=median(x->delay,i,j);
            if (std::abs(z-cue.z)>=1) p.group.push_back({x,i,j,m,z,age});
        }
        auto &g=p.group;
        if (g.size()<2) return skip(g.empty()?"zero":"one");
        std::sort(g.begin(),g.end(),[](History a, History b) {
            return std::tie(a.z,a.track->raw.front())<std::tie(b.z,b.track->raw.front());
        });
        if (g.back().z-g.front().z<1) return skip("span");
        if (echo(g.front(),g.back())) return skip("echo");
        p.b=outcome(g.front(),t);
        p.c=outcome(g.back(),t);
        double lo=std::max(p.b.left,p.c.left), hi=std::min(p.b.right,p.c.right);
        p.joint=p.b.pause && p.c.pause && hi-lo>=2;
        if (p.joint) {
            double pad=(hi-lo)*.25;
            auto next=std::upper_bound(marks.begin(),marks.end(),lo+pad,
                                      [](double l, Click m){return l<m.t;});
            p.witness=next!=marks.end() && next->t<hi-pad;
        }
        p.all=p.b.pause && p.c.pause &&
              std::all_of(g.begin()+1,g.end()-1,[t](History h){return outcome(h,t).pause;});
        return p;
    }
};

void compare(const Array &a, Event e, int early, int trial, int arm, const std::string &field) {
    double offset=early ? -20 : 0;
    auto p=a.score(e,offset);
    if (trial>=0 && p.reason) return;
    vector<std::pair<double,Pair>> controls;
    if (!p.reason) {
        for (int sec=60; sec<=600; sec+=30)
            for (int sign:{-1,1}) {
                auto q=a.score(e,offset+sign*sec);
                if (!q.reason && q.group.size()==p.group.size())
                    controls.emplace_back(p.distance(q),std::move(q));
            }
        std::stable_sort(controls.begin(),controls.end(),[](auto &x,auto &y){return x.first<y.first;});
        if (controls.size()<3) p.reason="unmatched";
    }
    int k=std::min(5,int(controls.size())), w=0,l=0,i=0;
    for (int j=0; j<k; ++j) {
        const auto &q=controls[j].second;
        w+=q.witness;
        l+=q.lost();
        for (int h=0; h<k; ++h)
            i+=(h!=j && q.b.pause && controls[h].second.c.pause);
    }
    std::cout<<trial<<' '<<arm<<' '<<field<<' '<<early<<' '<<e.row<<' '
             <<(p.reason?p.reason:"ok")<<' '<<p.group.size()<<' '<<p.b.pause<<' '<<p.c.pause
             <<' '<<p.joint<<' '<<p.witness<<' '<<p.lost()<<' '<<p.all<<' '
             <<(p.b.early || p.c.early)<<' '<<k<<' '<<w<<' '<<l<<' '<<i<<'\n';
}

struct Random {
    std::mt19937_64 gen;
    double draw() {return double(gen()>>11)*0x1.0p-53;}
};
void evaluate(const Recording &r,const Array &original, int trial, Random &rng, double field) {
    double shift=0;
    if (trial>=0) {
        shift=60+540*rng.draw();
        if (rng.draw()<.5) shift=-shift;
    }
    vector<Event> calls;
    for (auto e:r.calls) {
        e.a+=shift; e.b+=shift;
        if (trial<0 || (e.a>=0 && e.b<=original.last)) calls.push_back(e);
    }
    if (calls.empty()) return;
    std::array<std::set<int>,6> mask;
    if (trial>=0) for (auto e:calls) {
        auto p=original.score(e,0);
        if (p.reason) continue;
        double u=rng.draw(), start=e.b+1+2, stop=e.b+1+8;
        for (auto h:p.group) {
            double v=rng.draw();
            for (int j:h.track->raw) if (r.marks[j].t>start && r.marks[j].t<stop) {
                if (v<.2) mask[1].insert(j);
                if (u<.2) mask[2].insert(j);
                if (field<.2) mask[3].insert(j);
                if (field<.1) mask[4].insert(j);
            }
        }
        if (field<.2) {
            auto it=std::upper_bound(r.marks.begin(),r.marks.end(),start,
                                     [](double t,Click m){return t<m.t;});
            for (; it!=r.marks.end() && it->t<stop; ++it)
                mask[5].insert(int(it-r.marks.begin()));
        }
    }
    for (int arm=0; arm<(trial<0?1:6); ++arm) {
        if (trial>=0)
            std::cout<<"cut "<<trial<<' '<<arm<<' '<<r.encounter<<' '<<mask[arm].size()<<'\n';
        auto tally=[&](const Array &a) {
            for (auto e:calls)
                for (int early:{0,1}) compare(a,e,early,trial,arm,r.encounter);
        };
        if (mask[arm].empty()) tally(original);
        else {
            vector<Click> kept;
            for (int j=0;j<int(r.marks.size());++j)
                if (!mask[arm].count(j)) kept.push_back(r.marks[j]);
            tally(Array(kept,original.last));
        }
    }
}

void test() {
    // At 20 s both histories end at 19.5, whatever follows, including an exact tie.
    vector<Click> marks;
    for (int j=0;j<40;++j) for (double z:{-3.,3.}) marks.push_back({j*.5,z});
    Event cue{1,18,19,0};
    Array prefix(marks,40);
    auto old=prefix.score(cue,0);
    ensure(old.reason && std::string(old.reason)=="echo","identical histories");
    for (int j=1;j<80;j+=2) marks[j].t+=.01*(j%11);
    Array prior(marks,40);
    auto before=prior.score(cue,0);
    ensure(!before.reason && before.lost(),"prefix");
    auto extended=marks;
    for (double t:{20.,21.,27.}) for (double z:{-3.,3.}) extended.push_back({t,z});
    Array with_gap(extended,40);
    auto after=with_gap.score(cue,0);
    ensure(!after.reason && after.joint && !after.witness,"joint without witness");
    ensure(after.distance(before)==0 && after.group[0].end==before.group[0].end,"cutoff");
    extended.insert(extended.end()-2,{24,0});
    ensure(Array(extended,40).score(cue,0).witness,"registered overlap");
}
} // namespace

int main(int argc,char **argv) {
    std::ios_base::sync_with_stdio(false);
    test();
    if (argc==2 && std::string(argv[1])=="test") return 0;
    auto rows=read(std::cin);
    std::map<std::string,double> fields;
    vector<Array> survey;
    survey.reserve(rows.size());
    for (auto &r:rows) {
        fields[r.encounter]=0;
        survey.emplace_back(r.marks,r.marks.back().t);
    }
    for (int k=-1;k<100;++k) {
        Random rng{std::mt19937_64(2256000+k)};
        for (auto &entry:fields) entry.second=rng.draw();
        for (size_t j=0;j<rows.size();++j)
            evaluate(rows[j],survey[j],k,rng,fields.at(rows[j].encounter));
        std::cout.flush();
    }
}
