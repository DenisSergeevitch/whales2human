"""Independent dual calculation. Regenerate and check certificates from private inputs."""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path


def interval_weights(mass, h):
    """Convert a nonnegative integer measure into exact [start, end) weights."""
    if not mass or any(type(v) != int or v <= 0 or not 0 <= k < h for k, v in mass.items()):
        raise ValueError("invalid integer weights")
    points = sorted(mass)
    prefix = [0]
    for x in points:
        prefix.append(prefix[-1] + mass[x])

    def weight(a, b):
        return prefix[bisect_left(points, b)] - prefix[bisect_left(points, a)]
    return weight


def verify(cells, h, labels, mass, fix):
    """cells contains for each key the list of observed (label, start, end) intervals."""
    if set(labels) != set(cells) or set(labels.values()) - {0,1}:
        raise ValueError("not a binary assignment")
    if any(labels[k] != v for k,v in fix.items()):
        raise ValueError("wrong branch")
    weight = interval_weights(mass,h)
    total_weight = sum(mass.values())
    transitions = Counter()
    bound = 0
    for key, spans in cells.items():
        weighted = [0,0]
        for label, start, end in spans:
            if label != labels[key]:
                transitions[start] += 1
                transitions[end] -= 1
            weighted[label] += weight(start,end)
        bound += weighted[1-fix[key]] if key in fix else min(weighted)
    value = worst = 0
    for point in sorted(transitions):
        value += transitions[point]
        worst = max(worst, value)
    assert value == 0
    return (bound + total_weight - 1)//total_weight, worst


def intervals(rows, use_start, h):
    """Reconstruct every half-open plateau of each unmasked row."""
    def ticks(s):
        raw = Decimal(s or 0) * 100 * h
        if raw != int(raw):
            raise ValueError("timestamp truncated")
        return int(raw)
    cells = defaultdict(list)
    cuts = {0}
    for row in rows:
        times = [ticks(row["TsTo"]) if use_start else 0]
        for j in range(1, 5):
            times.append(times[-1] + ticks(row[f"ICI{j}"]))
        chunks = [divmod(x,h) for x in times]
        boundaries = sorted({h-r for q,r in chunks} | {0,h})
        cuts.update(boundaries[:-1])
        for a,b in zip(boundaries, boundaries[1:]):
            landing = [q + (r+a>=h) for q,r in chunks]
            key = tuple(x-landing[0] for x in landing[1:])
            cells[key].append((int(int(row["nClicks"]) > 5),a,b))
    return cells, sorted(cuts)


def votes(spans):
    changes = Counter()
    for side,a,b in spans:
        delta = 1-2*side
        changes[a] += delta
        changes[b] -= delta
    count = low = high = 0
    for cut in sorted(changes):
        count += changes[cut]
        low, high = min(low,count),max(high,count)
    return low, high


def compress(cells, h, fixed):
    pure = fixed.copy()
    active = []
    for key in cells:
        if key in pure:
            continue
        low, high = votes(cells[key])
        if low>=0 or high<=0:
            pure[key]=int(low<0)
        else:
            active.append(key)
    indexes = {k:i+1 for i,k in enumerate(active)}
    # Initial assignment: always end for unresolved keys, count its misses.
    deltas = defaultdict(Counter)
    for key, spans in cells.items():
        for side,a,b in spans:
            if pure.get(key,0) != side:
                deltas[a][0] += 1
                deltas[b][0] -= 1
            if key in indexes:
                j=indexes[key]
                deltas[a][j] += 1-2*side
                deltas[b][j] -= 1-2*side
    vec = [0] * (1+len(active))
    unique = {}
    for x in sorted(set(deltas)|{0}):
        if x == h:
            continue
        for j, value in deltas[x].items():
            vec[j] += value
        unique.setdefault(tuple(vec),x)
    return pure, active, unique


def lower(cells, h, fixed):
    import numpy as np
    from scipy.optimize import linprog
    pure, active, unique = compress(cells,h,fixed)
    costs = np.array(list(unique), dtype=np.float64)
    width = len(active)
    phases = len(unique)
    # Choose weights q maximizing expected baseline cost plus the
    # sum of smaller (zero, weighted cost of flipping each key).
    lp = linprog(np.r_[-costs[:,0], -np.ones(width)],
                 A_ub=np.c_[-costs[:,1:].T, np.eye(width)],
                 b_ub=np.zeros(width),
                 A_eq=np.r_[np.ones(phases), np.zeros(width)][None,:],
                 b_eq=[1.], bounds=[(0,1)]*phases+[(None,0)]*width,
                 method="highs-ds")
    if not lp.success:
        raise RuntimeError(lp.message)
    weights = {p:round(float(q)*10**9) for p,q in zip(unique.values(),lp.x) if round(float(q)*10**9)>0}
    initial = {**pure, **dict.fromkeys(active,0)}
    low,_ = verify(cells,h,initial,weights,fixed)
    return pure, active, costs, weights, low, lp.ineqlin.marginals


def upper(pure, active, costs, goal):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    sol = milp(np.zeros(len(active)), integrality=1, bounds=Bounds(0.,1.),
               constraints=LinearConstraint(costs[:,1:], -np.inf, goal-costs[:,0]),
               options={"time_limit":300.0})
    if sol.x is None:
        return None
    return {**pure,**dict(zip(active, (round(float(v)) for v in sol.x)))}


def tighten(cells, h, fixed, target, budget):
    """Split on one unassigned binary key and require both branches."""
    if budget[0] <= 0:
        return 0, 0
    budget[0] -= 1
    _, active, _, _, lo, marginals = lower(cells, h, fixed)
    if lo >= target or not active:
        return lo, 1
    index = min(range(len(active)), key=lambda j: abs(abs(marginals[j]) - .5))
    key = active[index]
    branches = [tighten(cells, h, {**fixed, key: v}, target, budget) for v in (0, 1)]
    return max(lo, min(x for x, _ in branches)), sum(n for _, n in branches)


def solve(rows, use_start):
    h = 10**14  # 10 ms in units of 10^-16 s
    cells, cuts = intervals(rows, use_start, h)
    pure, active, costs, mass, lo, _ = lower(cells, h, {})
    for goal in range(lo, lo+3):
        labels = upper(pure, active, costs, goal)
        if labels is None:
            continue
        lower_verified, hi = verify(cells, h, labels, mass, {})
        if lower_verified != lo or hi > goal:
            raise ValueError("assignment did not verify")
        leaves = 0
        if lo < hi:
            stronger, leaves = tighten(cells, h, {}, hi, [128])
            lo = max(lo, stronger)
        if lo > hi:
            raise ValueError("inconsistent bounds")
        print("cuts", len(cuts), "keys", len(cells), "free", len(active),
              "distinct constraints", len(costs), "tree leaves", leaves,
              "range", lo, hi, flush=True)
        return
    raise RuntimeError("failed to recover a nearby assignment")


def files(path, digest):
    import csv,hashlib
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
        raise ValueError("wrong source file")
    with open(path,newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def sample(src, pin, tag):
    from datetime import datetime
    pairs=files("tools/coda-pairs.csv","61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    skip=set()
    for pair in pairs:
        if pair["table"]==tag:
            skip.add(int(pair["click_twice"] or max(int(pair["line"]),int(pair["other_line"]))))
    for i,r in enumerate(files(src,pin),2):
        n=int(r["nClicks"])
        if i in skip or n<5:
            continue
        if any(Decimal(r["ICI"+str(k)] or 0)<=0 for k in range(1,min(n,6))):
            continue
        if tag=="S19A":
            date = r["Date"].replace("מרץ","03").replace("מאי","05").replace("/","-")
            day = datetime.strptime(date,"%d-%m-%Y").date().isoformat()
            r["day"]="2015-03-31" if day=="2015-04-01" else day
        yield r


if __name__=="__main__":
    import sys
    if len(sys.argv) != 3:
        raise SystemExit("usage: minimax-check.py R.csv D.csv")
    for path,tag,pin in zip(sys.argv[1:3],["S19A","dialogues"],
        ["17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
         "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"]):
        rows=list(sample(path,pin,tag))
        for d in [None]+(sorted({r["day"] for r in rows}) if tag=="S19A" else []):
            for clock in (True,False):
                print(tag,d,"recording" if clock else "onset",end=" ",flush=True)
                solve([r for r in rows if d is None or r["day"]!=d],clock)
