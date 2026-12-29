"""Post hoc. Exact score bounds retaining only the ten-second bin of each call."""
import argparse
import csv
import math
from collections import defaultdict
from itertools import chain, groupby, permutations, product
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def relax(table, state, left, v, weight):
    """Extend both attaining paths by the same next event."""
    lo, a, hi, b = left
    lo, hi = lo+weight, hi+weight
    old = table.get(state)
    if old is None:
        table[state] = lo, a+(v,), hi, b+(v,)
        return
    x, p, y, q = old
    if lo < x:
        x, p = lo, a+(v,)
    if hi > y:
        y, q = hi, b+(v,)
    table[state] = x, p, y, q


def extrema(bins, z):
    """At bin boundaries retain one pair of witnesses per possible last call."""
    prev = {None: (0., (), 0., ())}
    for group in bins:
        front = {}
        for j, v in enumerate(group):
            for u, old in prev.items():
                relax(front, (1 << j, v), old, v, 0. if u is None else z[u]*z[v])
        for _ in range(1, len(group)):
            nxt = {}
            for (mask, u), old in front.items():
                for j, v in enumerate(group):
                    if not (mask & (1 << j)):
                        relax(nxt, (mask | (1 << j), v), old, v, z[u]*z[v])
            front = nxt
        prev = {v: pair for (mask, v), pair in front.items()}
    lo, a, _, _ = min(prev.values(), key=lambda p: p[0])
    _, _, hi, b = max(prev.values(), key=lambda p: p[2])
    for path, score in ((a, lo), (b, hi)):
        start = 0
        for group in bins:
            assert sorted(path[start:start+len(group)]) == sorted(group)
            start += len(group)
        assert len(path) == start
        assert math.isclose(run.edge_sum(path, z), score, abs_tol=1e-10, rel_tol=1e-11)
    return a, b


def controls():
    # Every partition into consecutive bins of eight test calls.
    z = [1., -4., 3., 2., 2., -1., -5., 2.]
    for code in range(128):
        bins = [[0]]
        for i in range(1, 8):
            if code & (1 << (i-1)):
                bins.append([])
            bins[-1].append(i)
        brute = [run.edge_sum(tuple(chain.from_iterable(choice)), z)
                 for choice in product(*(permutations(group) for group in bins))]
        low, high = extrema(bins, z)
        assert min(brute) == run.edge_sum(low, z) and max(brute) == run.edge_sum(high, z)
    print("Checked all 128 partitions of eight events by enumeration")


def windows(events):
    ids = range(len(events))
    return [tuple(g) for _, g in groupby(ids, key=lambda i: int((events[i].time-events[0].time)//10))]


def enumerate_bins(bins, z):
    """Additional post hoc check after the largest bin proved to have eight calls."""
    low, high = {}, {}
    for items in bins:
        enter_low = {u: min((v + z[u]*z[i] for i, v in low.items()), default=0.) for u in items}
        enter_high = {u: max((v + z[u]*z[i] for i, v in high.items()), default=0.) for u in items}
        low, high = {}, {}
        for seq in permutations(items):
            inside = sum(z[i]*z[j] for i, j in zip(seq, seq[1:]))
            a, b = seq[0], seq[-1]
            low[b] = min(low.get(b, math.inf), enter_low[a] + inside)
            high[b] = max(high.get(b, -math.inf), enter_high[a] + inside)
    return min(low.values()), max(high.values())


def solve(events, bins):
    z, Q = run.centered(events)
    roles = [e.role for e in events]
    orders = extrema(bins, z)
    tight = [[], []]
    for group in bins:
        for target, sub in zip(tight, run.paths(group, roles, z)):
            target.extend(sub)
    low, high, inner_low, inner_high = (
        1/len(z)+run.edge_sum(order, z)/Q for order in (*orders, *tight)
    )
    assert low <= inner_low+1e-10 and inner_high <= high+1e-10
    if max(map(len, bins)) <= 8:
        for reference, score in zip(enumerate_bins(bins, z), (low, high)):
            assert abs(1/len(z)+reference/Q-score) < 1e-10
    return low, high, orders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roles", type=Path)
    parser.add_argument("calls", type=Path)
    parser.add_argument("directory", nargs="?", type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Please enable assertions")
    controls()
    selected = run.roster(run.read(args.roles, run.R), run.read(args.calls, run.C),
                          run.read(Path("tools/coda-pairs.csv"), run.PAIRS))
    sizes = [len(g) for _, events in selected for g in windows(events)]
    print("Bins", len(sizes), "largest", max(sizes, default=0),
          "events in nonsingletons", sum(k for k in sizes if k>1))
    if not sizes or max(sizes) > 18:
        print("Abstain")
        return
    units = defaultdict(list)
    traces, scores = [], []
    for key, events in selected:
        day = key[0].isoformat()
        low, high, orders = solve(events, windows(events))
        unit = "2015-03-31" if day == "2015-04-01" else day
        units[unit].append((low, high))
        scores.append((day, low, high))
        traces.extend((day, rank, events[a].key, events[b].key)
                      for rank, (a, b) in enumerate(zip(*orders), 1))
    print("Units", len(units))
    if max(sizes) <= 8:
        print("Extrema checked by enumerating each occupied bin")
    print("Cells spanning zero", sum(lo < -1e-9 and hi > 1e-9 for day, lo, hi in scores))
    values = [[fmean(column) for column in zip(*rows)] for rows in units.values()]
    for name, x in zip(("low", "high"), zip(*values)):
        omitted = [fmean(x[:i]+x[i+1:]) for i in range(len(x)) if len(x)>1]
        print(name, "mean, min and max after omission",
              *(f"{v:.8f}" for v in (fmean(x), min(omitted), max(omitted))))
        if name == "low":
            print("Positive guaranteed by these bins", min([fmean(x)]+omitted) > 1e-9)
    if args.directory:
        for name, header, entries in (
                ("coarse-orders", ["date", "rank", "low", "high"], traces),
                ("coarse-scores", ["date", "low", "high"], scores)):
            with (args.directory/(name+".csv")).open("x", newline="") as f:
                out = csv.writer(f)
                out.writerow(header)
                out.writerows(entries)


if __name__ == "__main__":
    main()
