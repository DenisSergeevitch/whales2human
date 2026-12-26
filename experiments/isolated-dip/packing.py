"""Verify 18-second covers, disjoint examples and small-graph controls."""
from collections import Counter
from functools import cache
from itertools import combinations
from random import Random
from types import SimpleNamespace


def cover(calls, edges, windows):
    """Each closed 18-second window can contain at most one kept endpoint."""
    totals, credits = Counter(), Counter()
    for i, units in windows:
        assert type(units) is int and units > 0
        a = calls[i]
        totals[a.tag] += units
        for j, b in calls.items():
            if b.tag == a.tag and 0 <= b.s-a.s <= 18:
                credits[j] += units
    assert all(credits[i]+credits[j] >= 2 for i, j in edges)
    return {tag: units//2 for tag, units in totals.items()}


def disjoint(calls, chosen):
    kept = [calls[i] for edge in chosen for i in edge]
    return all(a.tag != b.tag or abs(a.s-b.s) > 18 for a, b in combinations(kept, 2))


def check(calls, edges, windows, chosen, name):
    picked = Counter()
    assert disjoint(calls, chosen)
    for pair in chosen:
        i, j = sorted(pair)
        assert (i, j) in edges
        picked[calls[i].tag] += 1
    upper = cover(calls, edges, windows)
    assert picked == upper
    dates = {a.tag: a.date for a in calls.values()}
    groups = {a.date: a.group for a in calls.values()}
    assert len({(a.tag, a.date) for a in calls.values()}) == len(dates) == 19
    assert len({(a.date, a.group) for a in calls.values()}) == len(groups) == 14
    assert len(set(groups.values())) == 7
    per_day = Counter()
    for tag, n in picked.items():
        per_day[dates[tag]] += n
    print(name, "edges in upper graph", len(edges))
    print("Half units by tag", sorted((tag, sum(w for i, w in windows if calls[i].tag == tag))
                                      for tag in upper))
    print("Matching upper and lower bounds by date")
    for date in sorted(groups):
        print(date, per_day[date])
    per_group = Counter()
    for date, count in per_day.items():
        per_group[groups[date]] += count
    print("Pairs by linked group", sorted(per_group.items()))
    for label, omit in (("All", set()), ("Without 2 and 19 March", {"15_061", "15_078"})):
        keep = {d for d in per_day if d not in omit}
        represented = {groups[d] for d in keep}
        print(label, "pairs", sum(per_day[d] for d in keep), "dates", len(keep),
              "groups", len(represented), *sorted(represented))
    return sum(picked.values()), len({groups[d] for d in per_day})


def synthetic():
    """Compare branch search, explicit packings and upper bounds on tiny graphs."""
    rng = Random(34661)
    tight = 0
    for _ in range(100):
        n = rng.randint(3, 9)
        calls = {i: SimpleNamespace(tag="x", s=rng.randint(0, 140)) for i in range(n)}
        edges = [(i, j) for i, j in combinations(calls, 2)
                 if abs(calls[i].s-calls[j].s) > 18 and rng.random() < .5]
        # Exhaust all sizes and edge lists that could possibly fit.
        exact = max(size for size in range(n//2+1)
                    if any(disjoint(calls, seq) for seq in combinations(edges, size)))

        @cache
        def branch(remaining):
            if not remaining:
                return 0
            x = min(remaining)
            best = branch(remaining-{x})
            for a, b in edges:
                if a == x and b in remaining:
                    rest = frozenset(i for i in remaining
                                     if all(abs(calls[i].s-calls[j].s) > 18 for j in (a, b)))
                    best = max(best, 1+branch(rest))
            return best

        # One half unit on each window covering the next uncovered endpoint.
        active = {i for edge in edges for i in edge}
        windows = []
        while active:
            i = min(active, key=lambda k: (calls[k].s, k))
            windows.append((i, 1))
            active = {j for j in active if calls[j].s > calls[i].s+18}
        bound = sum(cover(calls, edges, windows).values())
        assert branch(frozenset(calls)) == exact <= bound
        tight += (exact == bound)
    print("Synthetic graphs 100, invalid bounds 0, exact covers", tight)

    # A deliberately loose cover. Three possible pairs all need the same call.
    calls = {i: SimpleNamespace(tag="x", s=19*i) for i in range(4)}
    star = [(0, i) for i in (1, 2, 3)]
    assert all(disjoint(calls, [e]) for e in star)
    assert not any(disjoint(calls, two) for two in combinations(star, 2))
    assert cover(calls, star, [(i, 1) for i in calls]) == {"x": 2}
    assert cover(calls, star, [(0, 2)]) == {"x": 1}
    calls[1].s = 18
    assert not disjoint(calls, [(0, 1)])
    print("Star graph, loose upper 2, tight upper 1, spacing equality rejected")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    synthetic()
