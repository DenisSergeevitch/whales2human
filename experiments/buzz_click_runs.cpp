// T-300. Independent count of maximal rapid-run pairs at any time offset.
// Read the same hash-checked input as buzz_click_table.py. No source rows printed.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using Times = std::vector<double>;
using Runs = std::vector<Times>;

Runs runs(const Times& t, double gap) {
    Runs result;
    for (int i = 0, j; i < int(t.size()); i = j) {
        j = i+1;
        while (j < int(t.size()) && t[j]-t[j-1] <= gap+1e-9) ++j;
        if (j-i >= 10) result.emplace_back(t.begin()+i, t.begin()+j);
    }
    return result;
}

// Return one bit per test, regardless of how many starting clicks match.
// Low bits mean 10 clicks (gaps, then gaps and offset), high bits 20.
int compare(const Times& a, const Times& b) {
    int flags = 0, n = a.size(), m = b.size();
    int all = (m >= 20 && n >= 20) ? 15 : 3;
    for (int i = 0; i <= n-10; ++i) {
        double gap = a[i+1]-a[i];
        for (int j = 0; j <= m-10; ++j) {
            if (std::abs(b[j+1]-b[j]-gap) > .002000001) continue;
            double lo = a[i]-b[j], hi = lo, last = lo;
            for (int k = 1; k < 20 && i+k < n && j+k < m; ++k) {
                double offset = a[i+k]-b[j+k];
                if (std::abs(last-offset) > .002000001) break;
                last = offset;
                lo = std::min(lo, offset);
                hi = std::max(hi, offset);
                if (k == 9 || k == 19) {
                    flags |= (hi-lo <= .004000001 ? 3 : 1) << (k == 9 ? 0 : 2);
                    if (flags == all) return flags;
                }
            }
        }
    }
    return flags;
}

int main(int argc, char** argv) {
    if (argc != 2) return 1;
    std::ifstream input(argv[1]);
    std::string line, row, tag, depth;
    std::map<std::string, Times> data;
    double time;
    if (!std::getline(input, line)) return 1;
    int total = 0;
    while (input >> row >> time >> std::quoted(tag) >> depth) {
        data[tag].push_back(time);
        ++total;
    }
    if (total != 7559858 || data.size() != 150) return 1;
    for (auto& [key, times] : data) {
        std::sort(times.begin(), times.end());
        times.erase(std::unique(times.begin(), times.end()), times.end());
    }
    for (double gap : {.1, .05, .2}) {
        for (const auto& [a, x] : data) for (const auto& [b, y] : data) {
            if (a >= b || a.substr(0, 8) != b.substr(0, 8)) continue;
            Runs left = runs(x, gap), right = runs(y, gap);
            if (left.empty() || right.empty()) continue;
            int counts[2][4] = {};
            for (int flip : {0, 1}) {
                if (flip) for (Times& r : right) {
                    std::reverse(r.begin(), r.end());
                    for (double& s : r) s = -s;
                }
                for (const Times& u : left) for (const Times& v : right) {
                    int flags = compare(u, v);
                    for (int i = 0; i < 4; ++i) counts[flip][i] += (flags >> i) & 1;
                }
            }
            std::cout << "pair " << gap << " " << a << " " << b
                      << " " << left.size() << " " << right.size();
            for (int j : {0, 2}) for (int i : {0, 1})
                std::cout << " (" << counts[i][j] << ", " << counts[i][j+1] << ")";
            std::cout << std::endl;
        }
    }
}
