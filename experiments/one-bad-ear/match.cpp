// Exact maximum common direct arrivals for two fixed receivers.
// Feed: n m v e followed by n and m sorted distinct times, all in
// 0.1 ms ticks except v in metres/second. One result per record.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

using i64 = std::int64_t;
using List = std::vector<i64>;

struct State {
    int length;
    i64 a, b;
    bool dominates(const State& r) const {
        return length >= r.length && a >= r.a && b >= r.b;
    }
};
using Frontier = std::vector<State>;

void retain(Frontier& f, const State& t) {
    for (const auto& s : f)
        if (s.dominates(t)) return;
    f.erase(std::remove_if(f.begin(), f.end(),
                           [&](const State& s) { return t.dominates(s); }), f.end());
    f.push_back(t);
}

int longest(const List& x, const List& y, int speed, int error) {
    const int n = x.size(), m = y.size();
    constexpr i64 c = 1469;
    const i64 p = c + speed, q = c - speed, slack = 4*c*error;
    std::vector<Frontier> dp(n*m);
    int best = 0;
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < m; ++j) {
            const int tail = std::min(n-i-1, m-j-1);
            if (std::min(i, j)+1+tail <= best) continue;
            const i64 a = q*y[j]-p*x[i], b = q*x[i]-p*y[j];
            auto& out = dp[i*m+j];
            if (1+tail > best) {
                out.push_back({1, a, b});
                best = std::max(best, 1);
            }
            // A predecessor (h,k) must itself satisfy the interval
            // test against (i,j). Index ranges only prune impossible
            // candidates. Both minima below check the whole history.
            int kmax = j-1;
            for (int h = i-1; h >= 0 && h+2+tail > best; --h) {
                const i64 dx = x[i]-x[h];
                while (kmax >= 0 && p*(y[j]-y[kmax]) < q*dx-slack) --kmax;
                for (int k = kmax; k >= 0 && k+2+tail > best; --k) {
                    if (q*(y[j]-y[k]) > p*dx+slack) break;
                    for (const auto& s : dp[h*m+k]) {
                        if (s.length+1+tail <= best) continue;
                        if (a > s.a+slack || b > s.b+slack) continue;
                        retain(out, {s.length+1, std::min(a,s.a), std::min(b,s.b)});
                        best = std::max(best, s.length+1);
                    }
                }
            }
        }
    }
    return best;
}

bool read(List& times) {
    for (auto& x : times)
        if (!(std::cin >> x) || x < -100000000 || x > 100000000) return false;
    return std::adjacent_find(times.begin(), times.end(),
                              [](i64 a, i64 b) { return a >= b; }) == times.end();
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int n, m, speed, error;
    while (std::cin >> n) {
        if (!(std::cin >> m >> speed >> error) ||
            n < 0 || m < 0 || n > 1000 || m > 1000 ||
            speed < 0 || speed >= 1469 || error < 0 || error > 1000000) return 2;
        List x(n), y(m);
        if (!read(x) || !read(y)) return 2;
        std::cout << longest(x, y, speed, error) << '\n';
    }
    return std::cin.eof() ? 0 : 2;
}
