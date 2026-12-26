#include "tracks.hpp"
using namespace array2017;

static Track sample(const vector<double> &times) {
    vector<Click> clicks;
    vector<int> order;
    for (double t: times) {
        order.push_back(int(clicks.size()));
        clicks.push_back({t,0.});
    }
    return Track(0,order,clicks);
}

int main(int argc, char **argv) {
    try {
        if (argc==2 && std::string(argv[1])=="--test") {
            vector<double> times;
            for (int i=0; i<20; ++i) times.push_back(i);
            const Event cue{1,20,21,1};
            ensure(sample(times).at(cue,true)==Response::loss,"ending");
            times.push_back(23);
            ensure(sample(times).at(cue,true)==Response::pause,"four seconds");
            times.back()=22.99999;
            times.push_back(24); times.push_back(25); times.push_back(26);
            auto t=sample(times);
            ensure(t.at(cue,true)==Response::none,"less than four");
            ensure(t.at({2,20,21,.99999},true)==Response::ineligible,"same direction");
            auto close=sample({0,.02,.04,1.0});
            ensure(close.time.size()==2 && close.time.back()==1.0,"adjacent repeats");
            auto raw=follow({{0,0},{0,1},{1,.0001},{1,.9999},{14,1}});
            ensure(raw.size()==3 && raw[1]==vector<int>({1,3}),"two directions, new start");
            std::cout<<"Synthetic tracks OK\n";
            return 0;
        }
        auto recs=read(std::cin);
        std::cout<<"version\trow\ttable\tgroup\ttrack\tfirst\tresponse\n";
        for (const auto &r: recs) {
            if (r.calls.empty()) continue;
            auto list=tracks(r.marks,9);
            for (auto c: r.calls) {
                if (c.b+16 > r.marks.back().t) continue;
                for (const auto &t: list) {
                    if (t.time.front()>c.a-15 || t.time.back()<c.a-4) continue;
                    for (int v=0; v<3; ++v) {
                        if (v!=2 && t.raw.size()<18) continue;
                        auto w=t.at(c,v!=0);
                        if (w==Response::ineligible) continue;
                        std::cout<<(v==0?"original":v==1?"cut":"nine")<<'\t'<<c.row<<'\t'
                                 <<r.name<<'\t'<<r.encounter<<'\t'<<t.ix<<'\t'
                                 <<t.raw.front()<<'\t'<<word(w)<<'\n';
                    }
                }
            }
        }
    } catch (const std::exception &e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
