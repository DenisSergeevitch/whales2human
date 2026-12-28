// Fixed-point Bellman iteration, outer or inner. All certificates supplied on stdin.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

using Unit = std::uint64_t;
constexpr Unit Q = Unit{1} << 30;

int main() {
    int m, width, steps, inner;
    Unit left_halo;
    if (!(std::cin >> m >> width >> steps >> inner >> left_halo) || inner<0 || inner>1 || left_halo>Q || m < 1 || m > 500000 ||
        width < 2 || width > m || steps < 1 || steps > 5000) return 2;
    const int n = 2*m+1;
    std::vector<Unit> left(width), high(n), low(n), v(n+2*width, inner ? 0 : Q);
    std::fill_n(v.begin(),width,left_halo);
    std::vector<Unit> out(v);
    for (int d=1; d<width; ++d)
        if (!(std::cin >> left[d]) || left[d]>Q) return 3;
    for (int i=0; i<n; ++i) {
        if (!(std::cin >> v[i+width] >> high[i] >> low[i]) ||
            v[i+width]>Q || high[i]>20*Q || low[i]>20*Q) return 4;
    }
    for (int turn=1; turn<=steps; ++turn) {
        for (int j=0; j<n; ++j) out[j+width] = v[j+width]*Q;
        // Halo values stay fixed. Every product is at most Q squared.
        for (int d=1; d<width; ++d) {
            const Unit a=left[d], b=Q-a;
            const Unit *l=v.data()+width-d, *r=l+width;
            Unit *z=out.data()+width;
            for (int j=0; j<n; ++j)
                z[j]=std::max(z[j], a*l[j]+b*r[j]);
        }
        Unit best=20*Q, least=20*Q;
        int pos=-1;
        for (int j=0; j<n; ++j) {
            Unit &x=out[j+width];
            x=(x+(inner ? 0 : Q-1))/Q;
            least=std::min(least,20*x+low[j]);
            Unit cost=20*x+high[j];
            if (cost<best) {best=cost; pos=j;}
        }
        std::cout << turn << " " << best << " " << pos-m << " " << least << "\n";
        v.swap(out);
    }
}
