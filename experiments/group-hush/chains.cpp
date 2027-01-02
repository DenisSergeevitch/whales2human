// Export the same tracker assignments and annotated directions for check.py.
#include "../recurring-tracks/tracks.hpp"
#include <iomanip>

int main() {
    std::cout<<std::setprecision(17);
    for (auto &r:array2017::read(std::cin)) {
        std::cout<<"table "<<r.name<<'\n';
        for (auto c:r.calls) std::cout<<"cue "<<c.row<<' '<<c.z<<'\n';
        for (auto &path:array2017::follow(r.marks)) {
            if (path.size()<9) continue;
            std::cout<<"track";
            for (auto i:path) std::cout<<' '<<i;
            std::cout<<'\n';
        }
    }
}
