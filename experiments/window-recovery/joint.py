"""Joint partitions with a hard check on all three pairwise maxima."""
from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import add, close, combine, data, gap, match  # noqa: E402


def local(groups, cut):
    nodes = tuple((c, i) for c, g in enumerate(groups) for i in range(len(g)))
    edges = {frozenset(((c, i), (d, j))) for (c, i), (d, j) in combinations(nodes, 2)
             if c != d and close(groups[c][i], groups[d][j], *cut)}

    @lru_cache(None)
    def solve(rem):
        if not rem:
            return 0, {(0,)*7}
        best, all_tables = -1, set()
        for k in range(min(3, len(rem))):
            for extra in combinations(rem[1:], k):
                chosen = (rem[0], *extra)
                if not all(frozenset(p) in edges for p in combinations(chosen, 2)):
                    continue
                pairs, ts = solve(tuple(e for e in rem if e not in chosen))
                pairs += (k+1)*k//2
                if pairs < best:
                    continue
                if pairs > best:
                    best, all_tables = pairs, set()
                mask = sum(1 << c for c, _ in chosen)
                inc = tuple(int(m == mask) for m in range(1, 8))
                all_tables.update(add(t, inc) for t in ts)
        return best, all_tables

    upper = tuple(next(iter(match(a, b, cut))).bit_count() for a, b in combinations(groups, 2))
    n, tables = solve(nodes)
    assert n <= sum(upper)
    return upper, n, tables


def values(t):
    a, b, ab, c, ac, bc, abc = t
    return gap((abc, ac, ab, a)), gap((abc, bc, ab, b))


if __name__ == "__main__":
    windows = data(Fraction)
    print("Cells A, B, AB, C, AC, BC, ABC (A and B readers, C catalogue).")
    print("All-only cells are exact list memberships. Maxima order AB AC BC.")
    for keep in ("overlap", "onset"):
        for f in (1, Fraction(1, 2), 2):
            cut = Fraction("0.30")*f, Fraction("0.06")*f, False
            pieces = [local((a, b, c if keep == "overlap" else [v for v in c if v[0]>=0]), cut)
                      for *_, a, b, c in windows]
            upper = tuple(map(sum, zip(*(u for u, _, _ in pieces))))
            best = sum(n for _, n, _ in pieces)
            print(keep, "factor", f, "pair maxima", upper, "best", best,
                  "lost", sum(upper)-best)
            for t in combine((ts for _, _, ts in pieces), 7):
                print("  ", t, "D", *(str(v) for v in values(t)))
