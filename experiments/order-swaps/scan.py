"""Exact lower limits for square paired designs. No input files."""
from collections import defaultdict
from itertools import permutations, product


def margins(w, n):
    return (tuple(sum(w[i:i+n]) for i in range(0, n*n, n)),
            tuple(sum(w[j::n]) for j in range(n)))


def scan(n):
    # A swap costs 2 at X, 1 at M and 0 at a dot after minimizing
    # over missing outcomes. Extend any partial matching to a permutation.
    routes = [tuple(i*n+j for i, j in enumerate(p)) for p in permutations(range(n))]
    groups = defaultdict(list)
    for bits in product((0, 1), repeat=n*n-1):
        w = (0,) + bits
        cost = (1,) + tuple(2*b for b in bits)
        loss, path = max((sum(cost[i] for i in route), route) for route in routes)
        groups[margins(w, n)].append((sum(w)-loss, w, path))
    print("order", n, "layouts", sum(map(len, groups.values())), "classes", len(groups))
    for numerator in (1, 0):
        split = []
        for key, rows in groups.items():
            decisions = {20*low > numerator*n*n for low, _, _ in rows}
            if len(decisions) == 2:
                split.append((sum(key[0]), key))
        print("strict", numerator, "/20 mixed classes", len(split))
        if numerator and split:
            _, key = min(split)
            examples = [next(row for row in groups[key] if (20*row[0] > n*n) == ok)
                        for ok in (True, False)]
            yield key, examples


if __name__ == "__main__":
    found = [(n, key, rows) for n in (2, 3, 4) for key, rows in scan(n)]
    if found:
        n, key, rows = found[0]
        print("selected", n, key)
        for low, w, path in rows:
            print("M" + "".join("X" if x else "." for x in w[1:]))
            print("lower upper", low, sum(w)+1, "over", n*n)
            print("swap", [(k//n+1, k%n+1) for k in path if not k or w[k]],
                  "missing", int(0 not in path))
