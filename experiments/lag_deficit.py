"""Bounds on lag counts across caller reassignments. Standard library only."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
from math import comb, factorial
from pathlib import Path
import json
import sys

U = 1_000_000  # one second in microseconds
W = U // 2
TAGS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split()


def read(root, use_gaps=False):
    data = (root / "S01/sperm-whale-dialogues.csv").read_bytes()
    assert sha256(data).hexdigest() == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    rows = defaultdict(list)
    for i, r in enumerate(DictReader(StringIO(data.decode())), 2):
        section = r["REC"]
        if section[2:6] not in TAGS:
            continue
        x = Decimal(r["TsTo"]) * U
        duration = sum(Decimal(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))) * U
        if not use_gaps:
            duration = Decimal(r["Duration"]) * U
        assert x == int(x) and (duration > 0 or int(r["nClicks"]) == 1)
        rows[section].append((int(x), i, r["Whale"], x + duration))
    out = {}
    for name, calls in sorted(rows.items()):
        freq = Counter(row[2] for row in calls)
        v = sorted(row for row in calls if freq[row[2]] >= 5)
        if len(set(row[2] for row in v)) >= 2 and v[-1][0] - v[0][0] >= 30 * U:
            out[name] = v
    assert len(out) == 47 and sum(map(len, out.values())) == 2307
    return out


def cdf(d, x):
    """Sum of d independent uniform increments on [.5, 2] seconds."""
    if x <= d * W:
        return F()
    if x >= 4 * d * W:
        return F(1)
    num = sum((-1)**i * comb(d, i) * max(0, x - (d + 3*i)*W)**d for i in range(d + 1))
    return F(num, factorial(d) * (3*W)**d)


@lru_cache(120000)
def probability(k, x, lo, hi):
    """Before wrapping, conditional on either common sign."""
    return sum((k-d) * (cdf(d, x+hi) - cdf(d, x+lo) + cdf(d, x-lo)
                        - cdf(d, x-hi) + cdf(d, hi-x) - cdf(d, lo-x))
               for d in range(1, k)) / (k * (k-1))


def pairs(v, k, lo, hi):
    first, last = v[0][0], v[-1][0]
    margin = 2 * (k-1) * U
    assert last - first > margin + hi
    # Positive upper median gap even with a new partition into k nonempty groups.
    assert len(v) - len(set(row[0] for row in v)) <= (len(v)-k) // 2
    for i, (x, _, a, end) in enumerate(v):
        for j in range(i+1, len(v)):
            y = v[j][0]
            z = y - x
            clash = end > y
            if z >= margin + hi and not clash:
                break
            safe = (x - first >= margin) + (last - y > margin)
            yield i, j, clash, z < W, int(lo <= z < hi), probability(k, z, lo, hi)*safe/2


def canonical(labels):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in labels)


def maximum(k, budget, adj, expiry):
    """Maximize cross-label edge weights subject to a same-label clash budget."""
    live = []
    states = {((), 0): 0}
    for j, edges in enumerate(adj):
        keep = [i for i, call in enumerate(live + [j]) if expiry[call] > j]
        incoming = [(live.index(i), w, b) for i, w, b in edges]
        total = sum(w for _, w, _ in incoming)
        new = {}
        for (labels, used), score in states.items():
            # Reuse a live label or introduce one new to this frontier.
            n = min(k, max(labels, default=-1) + 2)
            costs = [score + total] * n
            clashes = [used] * n
            for i, w, b in incoming:
                costs[labels[i]] -= w
                clashes[labels[i]] += b
            for x in range(n):
                if clashes[x] <= budget:
                    ext = labels + (x,)
                    key = canonical(ext[i] for i in keep), clashes[x]
                    if key not in new or costs[x] > new[key]:
                        new[key] = costs[x]
        live = [(live + [j])[i] for i in keep]
        states = new
    assert not live
    return max(states.values(), default=None)


def upper(v, k, ratio=F(1), omit_near=False, width=6, reward=F()):
    """Bound C - ratio*E. With reward, replace clashes by reward per close pair."""
    scale = 2 * factorial(k-1) * (3*W)**(k-1) * k * (k-1) * ratio.denominator * reward.denominator
    adj = [[] for _ in v]
    expiry = list(range(len(v)))
    budget = extra = 0
    for i, j, clash, near, obs, p in pairs(v, k, U, 3*U):
        clash = clash and not reward
        budget += clash and v[i][2] == v[j][2]
        weight = (obs + reward * near - ratio * (0 if near and omit_near else p)) * scale
        assert weight.denominator == 1
        if j-i > width:
            extra += max(0, int(weight))
        elif weight or clash:
            adj[j].append((i, int(weight), clash))
            expiry[i] = max(expiry[i], j)
    score = maximum(k, budget, adj, expiry)
    return None if score is None else F(extra + score, scale)


def rebound(v, k, fixed):
    """Minimize a 3–4 s upper bound by legal swaps. No optimality claim."""
    edges = list(pairs(v, k, 3*U, 4*U))
    original = [row[2] for row in v]
    labels = original.copy()
    scale = 2 * factorial(k-1) * (3*W)**(k-1) * k * (k-1)
    weights = [{} for _ in v]
    graph = [set() for _ in v]
    frozen = {i for i, a in enumerate(labels) if fixed and a == "1"}
    for i, j, clash, near, obs, p in edges:
        if clash or near:
            graph[i].add(j)
            graph[j].add(i)
            if labels[i] == labels[j]:
                frozen.update([i, j])
        cost = (p - obs) * scale
        assert cost.denominator == 1
        if cost:
            weights[i][j] = weights[j][i] = int(cost)
    ids = [i for i in range(len(v)) if i not in frozen]
    while True:
        best = 0
        fees = [Counter() for _ in v]
        conflicts = [Counter(labels[j] for j in g) for g in graph]
        for i in ids:
            for j, cost in weights[i].items():
                fees[i][labels[j]] += cost
        for i, j in combinations(ids, 2):
            a, b = labels[i], labels[j]
            if a == b or conflicts[i][b] + conflicts[j][a] != 2 * (j in graph[i]):
                continue
            gain = fees[i][a]+fees[j][b]-fees[i][b]-fees[j][a]+2*weights[i].get(j, 0)
            if gain > best:
                best = gain
                swap = i, j
        if not best:
            break
        i, j = swap
        labels[i], labels[j] = labels[j], labels[i]
    assert Counter(labels) == Counter(original)
    assert all((original[i] == original[j]) == (labels[i] == labels[j])
               for i, g in enumerate(graph) for j in g)
    if fixed:
        assert all((a == "1") == (b == "1") for a, b in zip(original, labels))
    observed = sum(c for i, j, _, _, c, p in edges if labels[i] != labels[j])
    lower = sum(p for i, j, _, _, c, p in edges if labels[i] != labels[j])
    assigned = [(x, i, r, end) for (x, i, a, end), r in zip(v, labels)]
    return observed, lower, sum(a != b for a, b in zip(labels, original)), circular(assigned, k)


def circular(v, k):
    """Upper bound on the original 3–4 s mean, allowing pairs across the seam."""
    gaps = []
    last = {}
    for t, _, label, _ in v:
        if label in last:
            gaps.append(t - last[label])
        last[label] = t
    length = v[-1][0] - v[0][0] + sorted(gaps)[len(gaps)//2]
    reach = (2 * (k-1) + 4) * U
    assert length > 2 * reach
    return sum(probability(k, z, 3*U, 4*U)
               for (x, _, a, _), (y, _, b, _) in combinations(v, 2) if a != b
               for z in (y-x, length-(y-x)) if z < reach)


def anchored(v, k, width=6):
    """Bound E - C at 3–4 s when membership of label 1 and clash statuses stay fixed."""
    has_one = any(r == "1" for _, _, r, _ in v)
    if k == 2 and has_one:
        return circular(v, k) - sum(a != b and 3*U <= y-x < 4*U
                                    for (x, _, a, _), (y, _, b, _) in combinations(v, 2))
    reach = (2 * (k-1) + 4) * U
    span = v[-1][0] - v[0][0]
    assert span > 2 * reach
    index = {}
    for i, row in enumerate(v):
        if row[2] != "1":
            index[i] = len(index)
    adj = [[] for _ in index]
    expiry = list(range(len(index)))
    pads = set()
    seam = []
    fixed = F()
    scale = factorial(k-1) * (3*W)**(k-1) * k * (k-1)
    for i, j in combinations(range(len(v)), 2):
        x, _, a, end = v[i]
        y, _, b, _ = v[j]
        z = y - x
        clash = end > y
        assert not clash or a != b
        if span-z < reach and not (a == b == "1"):
            seam.append(span-z)
        if z >= reach and not clash:
            continue
        if z < reach and not clash and (a == "1") == (b == "1"):
            pads.add(z)
        cost = probability(k, z, 3*U, 4*U) - int(3*U <= z < 4*U)
        if i not in index or j not in index:
            fixed += cost * (a != b)
        elif index[j] - index[i] > width:
            fixed += cost if clash else max(0, cost)
        elif cost or clash:
            assert (cost*scale).denominator == 1
            adj[index[j]].append((index[i], int(cost*scale), clash))
            expiry[index[i]] = max(expiry[index[i]], index[j])
    # Permit all possible cross pairs at the seam together at any possible pad.
    fixed += max((sum(probability(k, z+p, 3*U, 4*U) for z in seam if z+p < reach)
                  for p in pads), default=0)
    return fixed + F(maximum(k-int(has_one), 0, adj, expiry), scale)


def summarize(v):
    k = len(set(row[2] for row in v))
    values = Counter()
    for i, j, clash, near, obs, p in pairs(v, k, U, 3*U):
        cross = v[i][2] != v[j][2]
        values["near"] += near and cross
        values["overlapping_near"] += near and clash
        values["exceptions"] += clash and not cross
        values["middle"] += obs and cross
        values["middle_lower"] += p * cross
    values["eligible"] = 1
    values["starts"] = len(v)
    values["original"] = upper(v, k)
    values["ratio70"] = upper(v, k, F(7, 10))
    values["width2"] = upper(v, k, width=2)
    values["omit"] = upper(v, k, omit_near=True)
    values["certified"] = int(values["original"] < 0)
    # An empty frontier rules out that k even after relaxation.
    for key, opts in [("variable", {}), ("ratio75", {"ratio": F(3, 4)}),
                      ("variable_omit", {"omit_near": True}), ("bonus", {"reward": F(4, 3)})]:
        nums = [upper(v, count, **opts) for count in range(2, 6)]
        values[key] = max(x for x in nums if x is not None)
    values["rebound"] = sum(c for i, j, _, _, c, p in pairs(v, k, 3*U, 4*U)
                            if v[i][2] != v[j][2])
    values["anchored"] = anchored(v, k)
    values["rebound_ceiling"] = circular(v, k)
    values["rebound_loss"] = values["rebound_ceiling"] - values["rebound"]
    for key, fixed in [("swap", False), ("fixed", True)]:
        c, p, n, high = rebound(v, k, fixed)
        values[key+"_ceiling"] = high
        values[key+"_loss"] = high - c
        values[key+"_obs"] = c
        values[key+"_lower"] = p
        values[key+"_changed"] = n
        values[key+"_upper"] = c - p
    values["threshold"] = values["bonus"] * F(3, 4)
    values["slack"] = values["threshold"] - values["overlapping_near"] + values["exceptions"]
    return values


def report(rows):
    by_tag = defaultdict(Counter)
    for name, v in rows.items():
        by_tag[name[2:6]].update(summarize(v))
    days = sorted(set(tag[:3] for tag in by_tag))

    def total(tags):
        acc = Counter()
        for tag in tags:
            acc.update(by_tag[tag])
        return acc

    full = total(by_tag)
    sets = {"all": [full], "leave_date": [total(t for t in by_tag if t[:3] != day) for day in days],
            "one_recorder": [total(ts) for ts in product(*[[t for t in by_tag if t[:3] == day]
                                                            for day in days])]}
    for key, group in sets.items():
        # Each column takes its own maximum, possibly on different views.
        print(json.dumps(dict(group=key, count=len(group),
                              maxima={k: float(max(row[k] for row in group)) for k in full})))
    for tag in sorted(by_tag):
        print(json.dumps(dict(tag=tag, values={k: str(x) for k, x in by_tag[tag].items()})))


def test():
    assert probability(2, 0, U, 3*U) == F(2, 3)
    assert probability(2, 2*U, U, 3*U) == probability(2, 4*U, U, 3*U) == F(1, 3)
    assert cdf(2, 5*W) == F(1, 2)
    for k in (2, 3, 4):
        for times in ((0, 1, 1, 2, 7, 9, 180), (0, 40, 44, 52, 56, 71, 160), (0, 9, 13, 16, 19, 23, 168)):
            v = [(t*U//4, i, i%k, (t+4)*U//4) for i, t in enumerate(times)]
            edges = list(pairs(v, k, U, 3*U))
            budget = sum(b and v[i][2] == v[j][2] for i, j, b, _, _, _ in edges)
            for opts in ({}, {"omit_near": True}, {"reward": F(4, 3)}, {"ratio": F(7, 10)}):
                reward = opts.get("reward", F())
                costs = [(i, j, b, c + reward*n - opts.get("ratio", 1)*(0 if opts.get("omit_near") and n else p))
                         for i, j, b, n, c, p in edges]
                best = max(sum(w for i, j, b, w in costs if a[i] != a[j])
                           for a in product(range(k), repeat=len(v))
                           if reward or sum(b for i, j, b, w in costs if a[i] == a[j]) <= budget)
                assert upper(v, k, **opts) == best
                assert upper(v, k, width=2, **opts) >= best
    for k in (2, 3, 4):
        for one in (0, 1):
            v = [(t*W, i, str(1 + i%k + one*k), t*W+U)
                 for i, t in enumerate([0, 1, 5, 7, 9, 65, 69])]
            bound = anchored(v, k, 3)
            for seq in product(set(x[2] for x in v), repeat=len(v)):
                if len(set(seq)) < k or any((x[2]=="1") != (r=="1") for x, r in zip(v, seq)):
                    continue
                u = [(x, i, r, end) for (x, i, a, end), r in zip(v, seq)]
                if any(a == b and end > y for (x, _, a, end), (y, _, b, _) in combinations(u, 2)):
                    continue
                c = sum(a != b and 3*U <= y-x < 4*U for (x, _, a, _), (y, _, b, _) in combinations(u, 2))
                assert circular(u, k) - c <= bound
    print("Hand checks and 36 exhaustive comparisons passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        if len(sys.argv) > 2 and sys.argv[2:] != ["--gaps"]:
            raise SystemExit("Pass data root and optionally --gaps")
        report(read(Path(sys.argv[1]), len(sys.argv) > 2))
