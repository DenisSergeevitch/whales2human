"""Lower certificate for single censor times. See the post hoc plan."""
from collections import defaultdict
import math

import numpy as np

from score import limits


def single(panel):
    """Return a lower bound on total gain, a feasible value and the cutoffs."""
    by_origin = defaultdict(list)
    locked = {s.origins[0] for s, _ in panel}
    base = 0.
    records = []
    for s, z in panel:
        need = s.old | np.array([v in locked for v in s.origins])
        e = s.time-s.origins[0]
        gain, _ = limits(z, need)
        base += gain
        r = math.exp(gain+z[0, 0]-z[0, 1])
        a, b = np.exp(z[:, :2]).T
        delta = a-r*b
        Q = sum(abs(delta[~need]))
        slope = math.log1p(Q/(r*sum(b))) / Q if Q else 0.
        for j in np.flatnonzero(~need):
            by_origin[s.origins[j]].append((e, slope*delta[j]))
        records.append((s, need, e, a, b, gain, delta*slope))

    cut = {}
    penalty = 0.
    for v, items in by_origin.items():
        # Initially all optional entries absent. Including one adds its
        # signed cost. Only consider cuts after complete groups of ties.
        sums = defaultdict(float)
        for e, cost in items:
            sums[e] += cost
        total = sum(-c for _, c in items if c < 0)
        best = (total, 0)
        for e in sorted(sums):
            total += sums[e]
            best = min(best, (total, e))
        cost, cut[v] = best
        penalty += cost

    feasible = 0.
    for s, need, e, a, b, gain, scaled in records:
        use = need | np.array([e <= cut.get(v, 0) for v in s.origins])
        attained = math.log(b[0]/a[0]) + math.log(sum(a[use])/sum(b[use]))
        lost = (~need) & (use != (scaled < 0))
        assert attained + 1e-10 >= gain + sum(abs(scaled[lost]))
        feasible += attained
    return base + penalty, feasible, cut


def combined(data, blocks):
    by_tag = defaultdict(list)
    for s, block in zip(data, blocks):
        by_tag[s.tag].append((s, block))
    totals = {0: np.zeros(2)}
    full = np.zeros(2)
    for panel in by_tag.values():
        old = [(s, z) for s, z in panel if s.target]
        choices = [(len(p), np.array(single(p)[:2])) for p in [old, panel]]
        full += choices[1][1]
        new = {}
        for n, values in totals.items():
            for size, pair in choices:
                new[n+size] = np.minimum(new.get(n+size, np.inf), values+pair)
        totals = new
    return full/len(data), np.min([pair/k for k, pair in totals.items()], axis=0)
