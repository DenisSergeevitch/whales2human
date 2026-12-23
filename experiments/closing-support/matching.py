"""Count matching outcomes and exact extrema by date. Python >=3.10."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import prod, sqrt
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import graph, MS, SEC


def table(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def possibilities(edges, priority=False):
    """Map (size, sum of waits, net switches) to count and a cheapest witness."""
    by_key = {e.key: e for e in edges}

    @cache
    def solve(keys):
        if not keys:
            return {(0, 0, 0): (1, 0, ())}
        # A given edge occupies both source rows regardless of orientation.
        if priority:
            # Any remaining alarm can be first. Peer priority never changes.
            # Count paths, not distinct matchings, in this sensitivity.
            choices = {}
            for key in keys:
                e = by_key[key]
                if e.alarm not in choices or (e.cost, e.peer) < choices[e.alarm][:2]:
                    choices[e.alarm] = e.cost, e.peer, key
            actions = [(key, key) for _, _, key in choices.values()]
        else:
            # Unique partition: the pivot is either unused or has exactly one edge.
            v = Counter(i for key in keys for i in key).most_common(1)[0][0]
            actions = [((v,), None)] + [(key, key) for key in keys if v in key]
        result = {}
        for taken, key in actions:
            left = tuple(k for k in keys if k[0] not in taken and k[1] not in taken)
            for (n, w, s), (count, cost, witness) in solve(left).items():
                if key:
                    e = by_key[key]
                    n, w, s = n+1, w+e.wait, s+e.switch
                    cost, witness = cost+e.cost, (key,)+witness
                old, c, a = result.get((n, w, s), (0, cost, witness))
                result[n, w, s] = (old+count, *min((cost, witness), (c, a)))
        return result
    result = solve(tuple(by_key))
    solve.cache_clear()
    return result


def contrast(values):
    return mean(values) if values else F(0)


def summarize(edges, greedy, policy):
    dates = sorted({e.tag for e in edges})
    quota = Counter(e.tag for e in greedy)
    by_date, counts = [], []
    for d in dates:
        ee = [e for e in edges if e.tag == d]
        dist = possibilities(ee, priority=policy == "priority")
        by_date.append(dist)
        counts.append(dict(policy=policy, tag=d, unit=ee[0].unit,
                           nodes=len({j for e in ee for j in e.key}), edges=len(ee),
                           positive=sum(e.wait > 0 for e in ee), negative=sum(e.wait < 0 for e in ee),
                           switch_plus=sum(e.switch > 0 for e in ee), switch_minus=sum(e.switch < 0 for e in ee),
                           greedy=quota[d], maximum=max(k[0] for k in dist)))
    largest = [d["maximum"] for d in counts]
    fixed = [quota[d] for d in dates]
    print(policy, "score states", list(map(len, by_date)), "max", largest)
    bins = defaultdict(Counter)
    best, witnesses = {}, {}
    for keys in product(*by_date):
        n = [k[0] for k in keys]
        if sum(n) < 10 or sum(bool(i) for i in n) < 3:
            continue
        weight = prod(d[k][0] for d, k in zip(by_date, keys))
        w = contrast([F(t, m*MS) for m, t, _ in keys if m])
        s = contrast([F(100*u, m) for m, _, u in keys if m])
        for label in ("quota", "maximum", "supported"):
            if (label == "quota" and n != fixed) or (label == "maximum" and n != largest):
                continue
            bins[label][w, s] += weight
            for score, value in (("wait_min", w), ("wait_max", -w), ("switch_min", s), ("switch_max", -s)):
                index = label, score
                if index not in best or value < best[index]:
                    best[index] = value
                    witnesses[index] = keys
            if label != "supported":
                cost = sum(d[k][1] for d, k in zip(by_date, keys))
                if cost < best.get((label, "cost"), float("inf")):
                    best[label, "cost"] = cost
                    witnesses[label, "cost"] = keys
    bounds, examples = [], []
    for label, b in bins.items():
        # Greedy orders can lead to the same matching. No uniform counts there.
        field = lambda x: x if policy != "priority" else ""
        bounds.append(dict(policy=policy, size=label, n=field(sum(b.values())),
                           at_most_zero=field(sum(v for (w, _), v in b.items() if w <= 0)),
                           over_100=field(sum(v for (w, _), v in b.items() if w > 100)),
                           low_ms=float(min(b)[0]), high_ms=float(max(b)[0]),
                           low_points=float(min(s for _, s in b)), high_points=float(max(s for _, s in b))))
    for (label, col), keys in sorted(witnesses.items()):
        chosen = tuple(edge for d, k in zip(by_date, keys) for edge in d[k][2])
        assert len(set(j for edge in chosen for j in edge)) == 2*len(chosen)
        w = contrast([F(t, m*MS) for m, t, _ in keys if m])
        s = contrast([F(100*u, m) for m, _, u in keys if m])
        examples.append(dict(policy=policy, size=label, objective=col, pairs=len(chosen),
                             wait_ms=float(w), switch_points=float(s),
                             alarm_peer=" ".join(f"{a}/{b}" for a, b in chosen)))
    return counts, bounds, examples


def components(rows, unit):
    blocks = defaultdict(list)
    for e in rows:
        blocks[getattr(e, unit)].append(e.wait/SEC)
    x = [e.wait/SEC for e in rows]
    n, g = len(x), len(blocks)
    if g < 2:
        return
    w = sum(sum((y-mean(b))**2 for y in b) for b in blocks.values())/(n-g)
    bt = sum(len(b)*(mean(b)-mean(x))**2 for b in blocks.values())/(g-1)
    n0 = (n-sum(len(b)**2 for b in blocks.values())/n)/(g-1)
    return dict(block=unit, n=n, groups=g, gain=mean(map(mean, blocks.values())), within_sd=sqrt(w),
                between_var=(bt-w)/n0, between_sd=sqrt(max(0, (bt-w)/n0)))


def report(root, out):
    out.mkdir(parents=True, exist_ok=True)
    edges, greedy = graph(root)
    table(out/"edges.csv", [dict(e._asdict(), greedy=int(e in greedy)) for e in edges])
    groups = defaultdict(list)
    for e in greedy:
        groups[e.tag].append(e)
    means = [mean(e.wait/MS for e in g) for g in groups.values()]
    p = sum(sum(k*v for k, v in zip(sign, means)) >= sum(means)-1e-8
            for sign in product((-1, 1), repeat=len(means)))/2**len(means)
    floor = mean(mean((max(e.b, 100*MS)-max(e.a, 100*MS))/MS for e in g) for g in groups.values())
    print("observed", dict(zip(groups, means)), "mean", mean(means), "tail", p, "floor", floor)
    print("floored changes", sum(max(e.b, 100*MS)-max(e.a, 100*MS) != e.wait for e in edges))
    table(out/"variance.csv", [dict(omit=omit, **components([e for e in greedy if e.tag != omit], unit))
                               for unit in ("tag", "unit") for omit in ("none", *groups)])
    totals = [[], [], []]
    for name in ("all", "local", "priority"):
        chosen = [e for e in edges if name != "local" or e.same_rec]
        for acc, result in zip(totals, summarize(chosen, greedy, name)):
            acc.extend(result)
    for name, rows in zip(("dates", "ranges", "witnesses"), totals):
        table(out/(name+".csv"), rows)


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
