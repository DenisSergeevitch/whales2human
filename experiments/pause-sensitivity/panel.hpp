#pragma once
// Count one schedule and its comparison shifts on a verified recording.
#include "history.hpp"
#include "cues.hpp"
#include <set>
#include <map>
namespace calibration {
constexpr int MOVES=999;
template<class T> T get() {
    T x;
    ensure(bool(std::cin.read(reinterpret_cast<char*>(&x),sizeof(x))),"short request");
    return x;
}
template<class T> void give(T x) {
    std::cout.write(reinterpret_cast<const char*>(&x),sizeof(x));
}
struct Table {
    int group;
    Recording r;
    Schedule sound;
    vector<Track> listeners;
    vector<double> shifts;
    Table(Recording rec, int g):group(g), r(std::move(rec)),sound(schedule(r)),
                               listeners(tracks(r.marks)),shifts(1,0.) {
        ensure(!r.marks.empty() && r.marks[0].t>=0,"no clock origin");
        for (size_t i=1;i<r.marks.size();++i)
            ensure(r.marks[i].t>=r.marks[i-1].t,"unordered marks");
        for (int j=0;j<MOVES;++j) {
            double v=get<double>();
            ensure(std::abs(v)>=60 && std::abs(v)<=600,"invalid move");
            shifts.push_back(v);
        }
    }
    double last() const {return r.marks.back().t;}
};

struct Output {
    int groups, positions;
    vector<Counts> cube;
    Output(int arms,int n,int rows=MOVES+1):groups(n),positions(rows),cube(arms*n*rows) {}
    void add(int arm,int j,int group, Counts value) {
        auto &dst=cube.at((arm*positions+j)*groups+group);
        for (int k=0;k<4;++k) dst[k]+=value[k];
    }
    void send() const {
        static_assert(sizeof(Counts)==16,"unexpected count size");
        std::cout.write(reinterpret_cast<const char*>(cube.data()),cube.size()*sizeof(Counts));
        std::cout.flush();
    }
};

inline Schedule inside(const Table &a,double d) {
    Schedule out;
    for (int kind=0;kind<3;++kind)
        for (auto x:a.sound[kind])
            if (x.a+d>=0 && x.b+d<=a.last()) out[kind].push_back(x);
    return out;
}

// For j=0 the actual shift is d. Further moves start at d unless the diagnostic
// deliberately keeps the original reference origin.
void series(Output &out,const Table &a,int arm,const Index &ix,
            const vector<Event> &events,double d, double early=0, bool original_origin=false) {
    if (events.empty()) return;
    for (int j=0;j<=MOVES;++j) {
        double shift=((j && original_origin) ? 0 : d)+a.shifts[j]+early;
        Counts c=ix.count(events,shift,j==0 || j==1 || j==MOVES);
        out.add(arm,j,a.group,c);
    }
}

void controls(Output &out,const Table &a,int start,const Index &ix,const Schedule &s,double d) {
    series(out,a,start,ix,s[0],d);
    series(out,a,start+1,ix,s[0],d,-10.);
    series(out,a,start+2,ix,s[1],d);
    series(out,a,start+3,ix,s[2],d);
}

} // namespace calibration
