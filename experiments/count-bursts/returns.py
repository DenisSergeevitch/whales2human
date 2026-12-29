"""T-4274. Returns to a count after one different count. Optional S19A."""
import argparse
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, sqrt
from pathlib import Path


def returns(z):
    return sum(a == c != b for a, b, c in zip(z, z[1:], z[2:]))


def multiply(x, y):
    p = Counter()
    for a, v in x.items():
        for b, w in y.items():
            p[a+b] += v*w
    return p


def placements(visits, centers, loops):
    """How many ways to restore the self-loops leave k returns?"""
    counts = Counter()
    for k in range(centers+1):
        extra = loops-(centers-k)
        slots = visits-k
        if extra >= 0:
            n = comb(extra+slots-1, slots-1) if slots else int(extra == 0)
            if n:
                counts[k] = comb(centers, k)*n
    assert counts.total() == comb(loops+visits-1, visits-1)
    return counts


def walks(start, steps):
    """Distinct walks on the graph after setting all loops aside."""
    left = Counter({s: c for s, c in steps.items() if s[0] != s[1]})
    answer = Counter()

    def extend(path):
        if not left.total():
            centers = Counter(b for a, b, c in zip(path, path[1:], path[2:]) if a == c != b)
            dist = Counter({0: 1})
            for x, visits in Counter(path).items():
                dist = multiply(dist, placements(visits, centers[x], steps[x, x]))
            answer.update(dist)
            return
        a = path[-1]
        for i, b in left:
            if i == a and left[i, b]:
                left[i, b] -= 1
                extend(path+(b,))
                left[i, b] += 1

    extend((start,))
    return answer


def direct(start, steps):
    """Check all steps together, with no compression of repeated counts."""
    edges = list(steps)
    exits = defaultdict(list)
    for k, (a, b) in enumerate(edges):
        exits[a].append((b, k))

    @lru_cache(None)
    def suffix(prev, current, remaining):
        nonlocal states
        states += 1
        if states > 1_000_000:
            raise RuntimeError("state limit")
        if not any(remaining):
            return Counter({0: 1})
        out = Counter()
        for b, k in exits[current]:
            if remaining[k]:
                reduced = list(remaining)
                reduced[k] -= 1
                gain = int(prev == b != current)
                for x, n in suffix(current, b, tuple(reduced)).items():
                    out[x+gain] += n
        return out

    states = 0
    dist = suffix(None, start, tuple(steps.values()))
    suffix.cache_clear()
    return dist, states


def check_small():
    graphs = defaultdict(Counter)
    for n in range(2, 9):
        for word in product(range(3), repeat=n):
            g = Counter(zip(word, word[1:]))
            graphs[word[0], tuple(sorted(g.items()))][returns(word)] += 1
    for (a, items), hist in graphs.items():
        steps = Counter(dict(items))
        assert walks(a, steps) == direct(a, steps)[0] == hist
    print(len(graphs), "small graphs checked by all words")


def law(by_day, omit=None):
    p = Counter({0: 1})
    obs = 0
    for day, samples in by_day.items():
        if day != omit:
            for x, counts in samples:
                obs += x
                p = multiply(p, counts)
    n = p.total()
    mean = F(sum(x*v for x, v in p.items()), n)
    var = F(sum(x*x*v for x, v in p.items()), n)-mean*mean
    tail = F(sum(v for x, v in p.items() if x >= obs), n)
    return obs, mean, sqrt(var), tail


def field(path):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import bursts

    metrics = Counter()
    by_day = defaultdict(list)
    changes = Counter()
    peak = 0
    for day, panel in enumerate(bursts.sample(path), 1):
        for indices in panel.groups.values():
            n = len(indices)
            if n < 3:
                metrics["short rows"] += n
                continue
            rows = sorted((panel.calls[i].at, panel.calls[i].count) for i in indices)
            assert len({x for x, y in rows}) == n and all(y > 0 for x, y in rows)
            z = tuple(y for x, y in rows)
            steps = Counter(zip(z, z[1:]))
            dist = walks(z[0], steps)
            other, states = direct(z[0], steps)
            assert dist == other and dist[returns(z)] > 0
            peak = max(peak, states)
            by_day[day].append((returns(z), dist))
            changes[day] += sum(a != b for a, b in zip(z, z[1:]))
            metrics["rows"] += n
            metrics["groups"] += 1
            metrics["variable"] += len(dist) > 1
            metrics["steps"] += n-1
            metrics["same"] += sum(a == b for a, b in zip(z, z[1:]))
            metrics["free"] += F(sum(v*(v-1) for v in Counter(z).values()), n)
    print("dates", len(by_day), "maximum prefix states", peak)
    for key, value in metrics.items():
        print(key, float(value) if key == "free" else value)
    print("all, then date omitted, observed, mean, SD, upper tail")
    for day in [None, *by_day]:
        obs, mu, sd, p = law(by_day, day)
        print(day or "all", obs, f"{float(mu):.8f}", f"{sd:.8f}", f"{float(p):.8f}")
    print("date with most changes and its count", *changes.most_common(1)[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path, nargs="?")
    args = parser.parse_args()
    check_small()
    if args.s19a:
        field(args.s19a)
