"""Conditional schedules that preserve the pairwise screen."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import permutations, pairwise
from math import prod

from roster import MS, SEC, shifted


@dataclass
class Batch:
    day: object
    cluster: int
    offered: int
    orders: int
    moved: int
    observed: tuple
    expected: Q
    wide: Q
    outcomes: tuple
    checks: int


def sequences(ws, frozen):
    chain = []
    for w in ws:
        ok = w.usable and w.line not in frozen
        if chain and (not ok or chain[-1].rec != w.rec or not (
                2*MS <= w.t-chain[-1].end <= 30*SEC)):
            yield chain
            chain = []
        if ok:
            chain.append(w)
    if chain:
        yield chain


def positions(ws, pauses):
    t = ws[0].t
    times = [t]
    for w, gap in zip(ws, pauses):
        t += w.duration+gap
        times.append(t)
    assert t == ws[-1].t
    return tuple(times)


def check_cluster(cluster, ws, times):
    """Changing this batch alone must preserve the whole original cluster."""
    mapping = {w.line: t for w, t in zip(ws, times)}
    order = sorted((mapping.get(x.line, x.t), x.duration) for x in cluster.rows)
    assert order[0][0] == cluster.start
    last = cluster.start
    for t, duration in order:
        assert t <= last+30*SEC
        last = max(last, t+duration)
    assert last == cluster.end


def trial(cluster, idx, ws, others, mode, check=False):
    original = tuple(w.t for w in ws)
    pauses = tuple(y.t-x.end for x, y in pairwise(ws))
    schedules = sorted(set(permutations(pauses)))
    if mode == 'count':
        n = [w.n for w in ws[:-1]]
        classes = sorted(zip(n, pauses))
        schedules = [s for s in schedules if sorted(zip(n, s)) == classes]
    eligible = []
    gate = cluster.screen
    for p in schedules:
        times = positions(ws, p)
        if mode != 'ungated' and any(
                gate.signature(w, t) != gate.observed[w.line]
                for w, t in zip(ws, times) if w.t != t):
            continue
        eligible.append(times)
        if check:
            check_cluster(cluster, ws, times)
            # Same positions, fixed endpoints, multiset and screen as invariants.
            back = tuple(t-v-w.duration for w, (v, t) in zip(ws, pairwise(times)))
            assert sorted(back) == sorted(pauses)
    assert original in eligible
    live = [i for i in range(len(ws)) if len({s[i] for s in eligible}) > 1]
    expected = sum((shifted(cluster, ws[i].t, others) for i in live), Q(0))
    wide = sum((shifted(cluster, ws[i].t, others, 300*MS) for i in live), Q(0))

    def pairs(times):
        contacts = [(ws[i].line, o.line, abs(times[i]-o.t)) for i in live for o in others
                    if abs(times[i]-o.t) < 300*MS]
        near = frozenset((i, j) for i, j, dt in contacts if dt < 150*MS)
        return len(near), len(contacts), near

    outcomes = tuple(pairs(times) for times in eligible)
    return Batch(cluster.day, idx, len(schedules), len(eligible), len(live), pairs(original),
                 expected, wide, outcomes, len(eligible) if check else 0)


def batches(roster, mode, check=False):
    size = 2 if mode == 'two' else 4
    skip = 2 if mode == 'offset' else 0
    frozen = roster.bad if mode == 'screened' else set()
    for idx, c in enumerate(roster.kept):
        others = [o for o in c.o if o.line not in frozen]
        for ws in sequences(c.w, frozen):
            for start in range(skip, len(ws)-1, size):
                group = ws[start:start+size+1]
                yield trial(c, idx, group, others, mode, check)


def convolve(histograms):
    h = Counter({0: 1})
    for g in histograms:
        out = Counter()
        for x, u in h.items():
            for y, v in g.items():
                out[x+y] += u*v
        h = out
    return h


def one_day(parts):
    """Condition separately on each date's actual T."""
    total = sum(v.observed[1] for v in parts)
    h = Counter({(0, 0): 1})
    schedule_counts = []
    for part in parts:
        counts = Counter((n, t) for n, t, pairs in part.outcomes)
        schedule_counts.append(Counter(n for n, t, pairs in part.outcomes))
        out = Counter()
        for (u, v), a in h.items():
            for (n, t), b in counts.items():
                if v+t <= total:
                    out[u+n, v+t] += a*b
        h = out
    conditional = Counter({n: k for (n, t), k in h.items() if t == total})
    free = convolve(schedule_counts)
    n = sum(p.observed[0] for p in parts)
    assert conditional[n] and free[n]
    assert free.total() == prod(p.orders for p in parts)
    return free, conditional


def support(parts):
    """Identify particular near pairs that cannot leave under date conditioning."""
    def forward(sequence):
        sums = [{0}]
        for p in sequence:
            vals = {t for n, t, hits in p.outcomes}
            sums.append({a+b for a in sums[-1] for b in vals})
        return sums

    total = sum(v.observed[1] for v in parts)
    before = forward(parts)
    after = forward(reversed(parts))[::-1]
    variable = fixed = 0
    for i, p in enumerate(parts):
        viable = [(n, hits) for n, t, hits in p.outcomes
                  if any(total-t-v in before[i] for v in after[i+1])]
        assert viable
        variable += len(set(n for n, h in viable)) > 1
        fixed += len(frozenset.intersection(*(hits for n, hits in viable)))
    return variable, fixed


def assess(hist, observed):
    size = hist.total()
    mean = Q(sum(n*c for n, c in hist.items()), size)
    tail = Q(sum(c for n, c in hist.items() if n >= observed), size)
    floor = Q(hist[max(hist)], size)
    cutoff = None
    acc = 0
    for n in sorted(hist, reverse=True):
        acc += hist[n]
        if mean > 0 and 5*n >= 6*mean and 100*acc <= size:
            cutoff = n
    tilted = sum(c << n for n, c in hist.items())
    power = (Q(sum(c << n for n, c in hist.items() if n >= cutoff), tilted)
             if cutoff is not None else Q(0))
    return mean, tail, floor, cutoff, power
