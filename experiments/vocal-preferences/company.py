"""Co-callers on the same calendar date. See run.py."""

import random
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import sqrt
from statistics import mean, median


def select(calls, minimum=1):
    rosters, days = defaultdict(set), defaultdict(dict)
    for (u, w, d), types in calls.items():
        if len(types) >= minimum:
            rosters[u, d].add(w)
    for (u, w, d), types in calls.items():
        other = rosters[u, d] - {w}
        if len(types) >= 3 and other:
            days[u, w][d] = other
    return days


def design(days, same_size=False, same_year=False, match_time=True):
    triples = defaultdict(list)
    for w, roster in sorted(days.items()):
        for a, b, c in permutations(sorted(roster), 3):
            if roster[a] != roster[b] or roster[a] == roster[c]:
                continue
            if match_time and not 0.5 <= abs((a - b).days / (a - c).days) <= 2:
                continue
            if same_size and len(roster[b]) != len(roster[c]):
                continue
            if same_year and b.year != c.year:
                continue
            triples[w].append((a, b, c))
    return triples


def coverage(calls, triples):
    cells = {(*w, d) for w, ts in triples.items() for t in ts for d in t}
    gaps = [(abs((a - b).days), abs((a - c).days)) for ts in triples.values() for a, b, c in ts]
    return dict(
        animals=len(triples),
        groups=len({u for u, _ in triples}),
        dates=len({d for _, _, d in cells}),
        cells=len(cells),
        codas=sum(len(calls[k]) for k in cells),
        triples=sum(map(len, triples.values())),
        median_days_same_changed=[median(g) for g in zip(*gaps)],
    )


def distance(x, y):
    p, q = Counter(x), Counter(y)
    return sqrt(sum((sqrt(p[k] / len(x)) - sqrt(q[k] / len(y))) ** 2 for k in sorted(p | q)) / 2)


def effects(calls, triples):
    """Whale means of changed-list minus same-list Hellinger distances."""
    return {
        u + w: mean(
            distance(calls[u, w, a], calls[u, w, c]) - distance(calls[u, w, a], calls[u, w, b])
            for a, b, c in ts
        )
        for (u, w), ts in triples.items()
    }


def unmatched(calls, days):
    """Extra check: all day pairs, dropping both the shared anchor and lag constraint."""
    result = {}
    for (u, w), rosters in sorted(days.items()):
        same, changed = [], []
        for a, b in combinations(sorted(rosters), 2):
            target = same if rosters[a] == rosters[b] else changed
            target.append(distance(calls[u, w, a], calls[u, w, b]))
        if same and changed:
            result[u + w] = mean(changed) - mean(same)
    return result


def thin(calls, triples):
    rng = random.Random(20261224)
    cells = sorted({(*w, d) for w, ts in triples.items() for t in ts for d in t})
    draws = []
    for _ in range(2000):
        sampled = {key: rng.sample(calls[key], 3) for key in cells}
        draws.append(mean(effects(sampled, triples).values()))
    draws.sort()
    return dict(
        positive=sum(x > 1e-12 for x in draws),
        q025=draws[49],
        median=mean(draws[999:1001]),
        q975=draws[1949],
    )


def analyze(calls):
    days = select(calls)
    designs = {
        "main": design(days),
        "size": design(days, True),
        "year": design(days, False, True),
        "both": design(days, True, True),
        "others_min3": design(select(calls, 3)),
        "no_lag": design(days, match_time=False),
        "no_5722": design(select({k: v for k, v in calls.items() if k[1] != "5722"})),
    }
    data = {name: coverage(calls, t) for name, t in designs.items()}
    values = {name: effects(calls, t) for name, t in designs.items()}
    values["unmatched"] = unmatched(calls, days)
    for name, v in values.items():
        data.setdefault(name, {}).update(contrast=mean(v.values()), per_whale=v)
    focal = designs["main"]
    for k, label in ((1, "same"), (2, "changed")):
        data["main"][label] = mean(
            mean(distance(calls[(*w, t[0])], calls[(*w, t[k])]) for t in items)
            for w, items in focal.items()
        )
    dates = sorted({d for items in focal.values() for tri in items for d in tri})
    data["omit_date"] = {}
    for d in dates:
        kept = {w: [t for t in items if d not in t] for w, items in focal.items()}
        selected = {w: ts for w, ts in kept.items() if ts}
        data["omit_date"][str(d)] = mean(effects(calls, selected).values())
    v = values["main"]
    data["omissions"] = {
        s: mean(x for w, x in v.items() if not w.startswith(s)) for s in ("F", "J", "U", "F5722")
    }
    data["thin"] = thin(calls, designs["main"])
    return data
