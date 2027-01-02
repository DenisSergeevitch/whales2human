"""T-4410. Sharper date-only bounds using capacities and one-name anchors."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import accumulate
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from date_components import components, scatter, direction


def cluster_cost(values, capacities, anchors):
    """Minimum anchored sum of squares. A fixed observation may carry weight 1/q."""
    zs = list(accumulate(sorted(values), initial=0))
    n = len(values)
    names = sorted(capacities)
    available = [0]
    own = {}
    den = 1
    for j, lab in enumerate(names):
        cap = min(capacities[lab], n)
        available += [v+cap for v in available]
        q, fixed = anchors[lab]
        m, s = len(fixed), sum(fixed)
        den = lcm(den, *(q*(q*k+m) for k in range(cap+1) if q*k+m))
        own[1<<j] = cap, q, m, s
    full = len(available)-1
    base = Q(sum(z*z for z in values))
    for q, fixed in anchors.values():
        base += Q(sum(z*z for z in fixed), q)
    inc = {}
    for bit, (cap, q, m, s) in own.items():
        factor = [den//(q*(q*k+m)) if q*k+m else 0 for k in range(cap+1)]
        inc[bit] = [[(q*(zs[i]-zs[i-k])+s)**2 * factor[k] for k in range(min(i, cap)+1)]
                    for i in range(n+1)]
    dp = [{0:0}]
    for mask in range(1, full+1):
        block = {}
        for bit, (cap, _, _, _) in own.items():
            if bit & mask:
                for start, old in dp[mask-bit].items():
                    lo = max(start, n-available[mask^full])
                    hi = min(n, start+cap)
                    for i in range(lo, hi+1):
                        val = old+inc[bit][i][i-start]
                        if i not in block or val > block[i]:
                            block[i] = val
        dp.append(block)
    result = base-Q(dp[full][n], den)
    assert result >= 0
    return result


def joint(groups, quota):
    assigned = defaultdict(list)
    mixed = {}
    appearances = Counter()
    for d, z in groups.items():
        if len(quota[d]) == 1:
            assigned[next(iter(quota[d]))].extend(z)
        else:
            mixed[d] = z
            appearances.update(quota[d].keys())
    low = sum((scatter(z) for i, z in assigned.items() if not appearances[i]), Q(0))
    for d, z in mixed.items():
        anchors = {i: (appearances[i], assigned[i]) for i in quota[d]}
        low += cluster_cost(z, quota[d], anchors)
    return low


def margin(rows, grid):
    """Separate polarization scale for each independent type/component."""
    quota, groups = defaultdict(Counter), defaultdict(lambda: defaultdict(list))
    for r in rows:
        quota[r.day][r.name] += 1
        groups[r.kind][r.day].append(r)
    lower_xy = upper_xx = Q(0)
    for by_day in groups.values():
        for group in components(by_day, quota):
            entries = [r for x in group.values() for r in x]
            upper_xx += scatter([r.x for r in entries])
            candidates = []
            for t in grid:
                a, b = t.numerator, t.denominator
                plus = {d: [b*r.y+a*r.x for r in x] for d, x in group.items()}
                lo = joint(plus, quota)
                hi = scatter([b*r.y-a*r.x for r in entries])
                candidates.append((lo-hi)/(4*a*b))
            lower_xy += max(candidates)
    return lower_xy, upper_xx


def refine(rows, intervals):
    """Only revisit folds where the first interval did not settle the sign."""
    grid = [Q(i, 8) for i in range(1, 33)]+[Q(1, 16), Q(5), Q(6), Q(8), Q(16)]
    out = dict(intervals)
    for d, (lo, hi) in intervals.items():
        if lo > 0:
            continue
        xy, xx = margin([r for r in rows if r.day != d], grid)
        if xy > 0:
            assert xy/xx <= hi
            out[d] = xy/xx, hi
    return out


if __name__ == "__main__":
    import bounds
    import sample
    for key, data in sample.inputs():
        folds = {None} | {r.day for r in data}
        initial = bounds.all_slopes(data, folds, direction)
        final = refine(data, initial)
        print(key, "date-only slopes times 10^6")
        for stage, intervals in [("initial", initial), ("refined", final)]:
            parts = [v for k, v in intervals.items() if k is not None]
            print(stage, "full", *bounds.outward(intervals[None]))
            print(stage, "training", len(parts), "uncertain", sum(v[0] <= 0 for v in parts),
                  *bounds.outward((min(v[0] for v in parts), max(v[1] for v in parts))))
        changed = sorted(v[0] for k, v in final.items() if initial[k][0] != v[0])
        print("Improved lower limits", *(x*10**6//1 for x in changed))
