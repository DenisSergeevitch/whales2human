"""Sharp Lipschitz rates for compulsory half adjustment. No records printed."""
import argparse
from collections import defaultdict, deque
from dataclasses import dataclass, replace
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from math import inf
from pathlib import Path
import sys


LIMIT = Q(50)
TEST = Q(1, 10)
PIN = '9439285fb10e4e7e307050865e6e9d96e84be77cd892d56d9b21ba9441825072'


def read():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='S19A retagged CSV')
    parser.add_argument('timing', type=Path, help='pinned pending-copy directory')
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    file = args.timing / 'pending.py'
    if sha256(file.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != PIN:
        raise ValueError('Check #4246 revision')
    sys.path.insert(0, str(args.timing.resolve()))
    import pending
    if Path(pending.__file__).resolve() != file.resolve():
        raise ValueError('Check module path')
    return pending.select(args), pending.eligible


@dataclass(frozen=True)
class Row:
    x: Q  # recorded lag in ms, up to a common translation
    a: Q  # largest latency selecting low at z = 0
    c: Q  # must exceed this latency to select high


def rows(pairs, e):
    result = []
    for p in pairs:
        r = Row(p.d, 2*p.D - p.d + 6*e, p.D - 2*e)
        if r.c >= 0 and r.a < min(r.c, LIMIT):
            result.append(r)
    return result


def group(pairs, key):
    groups = defaultdict(list)
    for p in pairs:
        groups[getattr(p, key) if key else None].append(p)
    return list(groups.values())


def ratio(n, d):
    # A nonnegative gap at zero distance conflicts at every finite rate.
    return n/abs(d) if d else inf


def graph(rr, width=0):
    """High i forces j high below and including each edge's rate.
    width>0 allows a different position at every edge (necessary test).
    """
    g = [[] for _ in rr]
    for i, u in enumerate(rr):
        for j, v in enumerate(rr):
            if i == j or v.a < 0 or u.c < v.a:
                continue
            bound = min(ratio(u.c-v.a+z, u.x+y-v.x-z)
                        for y in {0, width} for z in {0, min(width, v.a)})
            g[i].append((j, bound))
    return g


def search(rr, g, rate):
    """Return shortest contradiction size (0 if none) and reached rows."""
    seen = {i for i, r in enumerate(rr) if r.a < 0}
    queue = deque((i, 1) for i in sorted(seen))
    while queue:
        i, depth = queue.popleft()
        if rr[i].c >= LIMIT:
            return depth, seen
        for j, weight in g[i]:
            if j not in seen and rate <= weight:
                queue.append((j, depth+1))
                seen.add(j)
    return 0, seen


def boundary(candidates, possible):
    """Return (infimum, attained). Every finite rate zero or an open left end."""
    if possible(Q(0)):
        return Q(0), True
    rates = sorted(set(k for k in candidates if k != inf) | {Q(0)})
    if not possible(rates[-1]+1):
        return inf, False
    lo, hi = 0, len(rates)
    while lo+1 < hi:
        mid = (lo+hi)//2
        if possible(rates[mid]):
            hi = mid
        else:
            lo = mid
    return rates[lo], False


def edge_bound(rr, width=0):
    g = graph(rr, width)
    return boundary((w for adj in g for _, w in adj),
                    lambda x: not search(rr, g, x)[0])


def free_position(r, lows, rate, width):
    """Find a position avoiding every closed blocked interval."""
    if not rate:
        return r.x if all(r.c < s.a for s in lows) else None
    blocked = sorted((s.x-(r.c-s.a)/rate, s.x+(r.c-s.a)/rate)
                     for s in lows if r.c >= s.a)
    end = r.x + width
    if all(r.x < a or r.x > b for a, b in blocked):
        return r.x
    right = r.x
    for a, b in blocked:
        if right >= end:
            return None
        if a > right:
            return (min(end, a) + right)/2
        right = max(right, b)
    return end if right < end else None


def allocation(rr, rate, width):
    """Maximal high set with every low placed at its left endpoint."""
    low = {i for i, r in enumerate(rr) if r.c >= LIMIT}
    while not any(rr[i].a < 0 for i in low):
        blocked = [rr[i] for i in low]
        positions = {i: free_position(r, blocked, rate, width)
                     for i, r in enumerate(rr) if i not in low}
        add = {i for i, x in positions.items() if x is None}
        if not add:
            return positions
        low.update(add)
    return None


def critical(rr, width):
    # Interval ends cross a high's endpoint, or two forbidden intervals meet.
    for r in rr:
        potential = [s for s in rr if r.c >= s.a >= 0]
        for s in potential:
            for p in (r.x, r.x + width):
                yield ratio(r.c-s.a, p-s.x)
        for u, v in combinations(potential, 2):
            yield ratio(2*r.c-u.a-v.a, u.x-v.x)


def left_bound(rr, width):
    return boundary(critical(rr, width), lambda k: allocation(rr, k, width) is not None)


def witness(rr, positions, rate, width):
    """Check a concrete Lipschitz envelope and the schedules it permits."""
    x = [positions.get(i, r.x) for i, r in enumerate(rr)]
    assert all(r.x <= z <= r.x+width for r, z in zip(rr, x))
    slack = [Q(1)]
    for i in positions:
        slack.append(LIMIT-rr[i].c)
        slack.extend(r.a + rate*abs(x[i]-x[j]) - rr[i].c
                     for j, r in enumerate(rr) if j not in positions)
    eps = min(slack)/2
    assert eps > 0
    f = [max([Q(0)] + [rr[i].c+eps-rate*abs(u-x[i]) for i in positions])
         for u in x]
    for j, r in enumerate(rr):
        assert 0 <= f[j] <= LIMIT
        assert f[j] > r.c if j in positions else f[j] <= r.a - (x[j]-r.x)
        assert all(abs(f[j]-t) <= rate*abs(x[j]-z) for t, z in zip(f, x))


def solve(rr, e):
    fixed, attained = edge_bound(rr)
    assert (fixed, attained) == left_bound(rr, Q(0))
    if fixed < inf:
        rate = fixed + (Q(0) if attained else Q(1, 10**8))
        count, high = search(rr, graph(rr), rate)
        assert count == 0
        witness(rr, {i: rr[i].x for i in high}, rate, 0)
    width = 4*e
    lower, _ = edge_bound(rr, width)
    upper, ok = left_bound(rr, width)
    assert ok == attained and lower <= upper <= fixed
    if upper < inf:
        rate = upper + (Q(0) if ok else Q(1, 10**8))
        witness(rr, allocation(rr, rate, width), rate, width)
    return fixed, max(lower, min(Q(1), upper)), upper, attained


def panel(pairs, e, key='view'):
    groups = [rows(block, e) for block in group(pairs, key)]
    fixed, lower, upper, ok = zip(*(solve(rr, e) for rr in groups))
    sizes = [search(rr, graph(rr), TEST)[0] for rr in groups]
    sizes = [v for v in sizes if v]
    latent = sum(allocation(rr, TEST, 4*e) is None for rr in groups)
    return (len(groups), sum(map(len, groups)), max(fixed), max(lower),
            max(upper), all(ok), len(sizes), min(sizes or [0]), latent)


def scenario(pairs, e, key):
    g, active, fixed, lower, upper, attained, fails, depth, latent = panel(pairs, e, key)
    print(key or 'all', 'groups', g, 'active', active, 'fixed', fixed, 'true', lower, upper,
          'constant_ok', int(attained), 'fail_0.1', fails, 'size', depth, 'true_fail', latent)


def omit(pairs, e, key):
    dates = sorted({p.day for p in pairs})
    values = [panel([p for p in pairs if p.day != d], e, key) for d in dates]
    fixed, lo, hi, _, fails, _, latent = list(zip(*values))[2:]
    print('omit', key or 'all', 'dates', len(dates), 'fixed', min(fixed), max(fixed),
          'true_lo', min(lo), max(lo), 'true_hi', min(hi), max(hi),
          'still_fail', sum(map(bool, fails)), sum(map(bool, latent)))


def reverse(pairs, i, e):
    p = pairs[i]
    x, y = p.d+p.y, p.x-p.d
    if min(p.d, x-p.d, x, y) <= 2*e:
        return None
    return pairs[:i] + [replace(p, D=-p.D, x=x, y=y)] + pairs[i+1:]


def swaps(pairs, e):
    base = panel(pairs, e)
    changed = []
    for i in range(len(pairs)):
        switched = reverse(pairs, i, e)
        if switched is not None:
            changed.append(panel(switched, e))
    print('single exchanges', len(changed), 'reversals constant fixed true',
          *(sum(bool(y[k]) != bool(base[k]) for y in changed) for k in (5, 6, 8)),
          'fixed changed', sum(y[2] != base[2] for y in changed))


def main():
    all_pairs, eligible = read()
    for restricted, e in [(True, 1), (False, 1), (True, 0), (True, 2)]:
        pairs = eligible(all_pairs, restricted, Q(e))
        print('restricted', int(restricted), 'e', e, 'pairs', len(pairs),
              'dates', len({p.day for p in pairs}))
        if e == 1:
            assert len(pairs) == (97 if restricted else 136)
        for key in ('view', 'day', None):
            scenario(pairs, Q(e), key)
            if restricted and e == 1:
                omit(pairs, Q(e), key)
        if restricted and e == 1:
            swaps(pairs, Q(e))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
