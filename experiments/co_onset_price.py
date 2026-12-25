"""Lower bound mandatory within-label pair weight. All arithmetic is integer."""
from itertools import combinations, product


def _dense(values, cost):
    """Maximize one group's price sum minus its total pair weight."""
    best = (0, ())

    def search(pool, total, chosen):
        nonlocal best
        if total > best[0]:
            best = total, chosen
        left = sum(v for i, v in pool)
        for pos, (i, v) in enumerate(pool):
            if total + left <= best[0]:
                return
            left -= v
            # A nonpositive increment can only deteriorate on adding more calls.
            rest = [(j, u-cost[i][j]) for j, u in pool[pos+1:]
                    if cost[i][j] is not None and u > cost[i][j]]
            search(rest, total+v, chosen+(i,))

    pool = [(i, v) for i, v in enumerate(values) if v > 0]
    search(sorted(pool, key=lambda x: -x[1]), 0, ())
    return best


def _sparse(values, cost):
    """Remember a selected index through its last conflict or nonzero cost."""
    n = len(values)
    last = [max((j for j in range(i+1, n) if cost[i][j] != 0), default=i) for i in range(n)]
    states = {(): (0, ())}
    for i, x in enumerate(values):
        next_states = {}
        for indices, (total, path) in states.items():
            kept = tuple(j for j in indices if last[j] > i)
            if kept not in next_states or next_states[kept][0] < total:
                next_states[kept] = (total, path)
            if x <= 0:
                continue
            gain = x
            for j in indices:
                w = cost[j][i]
                if w is None or w >= gain:
                    break
                gain -= w
            else:
                key = kept+(i,) if last[i] > i else kept
                if key not in next_states or next_states[key][0] < total+gain:
                    next_states[key] = (total+gain, path+(i,))
        states = next_states
    return states[()]


def _bound(cost, k, labels, price, steps):
    n = len(labels)
    if n <= k:
        return 0
    target = sum(cost[i][j] for i, j in combinations(range(n), 2) if labels[i] == labels[j])
    # Any prices certify a bound. Search by ascending a supergradient of
    # sum(values) - k*price, using a feasible partition to set step sizes.
    best = 0
    current = [target//(n-k)]*n
    saved = current
    for t in range(steps):
        if t % 200 == 0:
            current = saved
        peak, group = price(current, cost)
        lower = sum(current) - k*peak
        assert lower <= target
        if lower >= best:
            best, saved = lower, current
        if target-best < 1000:
            break
        aim = best + ((target-best) >> (t//200))
        norm2 = n + k*(k-2)*len(group)
        step = max(1, (aim-lower)*6//(5*norm2))
        current = [x+step for x in current]
        for j in group:
            current[j] -= k*step
    return best


def tighten(starts, ends, k, edges, labels=None):
    """Return a loss in twice-area units. Supply a feasible seed for speed.

    k includes the extra labels. No overlap allowance. The caller also
    has a pointwise upper bound and exact solutions for small halves.
    """
    n = len(starts)
    if n <= 11 or (n > 40 and n != 365):
        return 0
    cost = [[None]*n for _ in range(n)]
    for i, j, near, p, clash in edges:
        assert clash == (ends[i] > starts[j]) and p >= 0
        if not clash:
            cost[i][j] = cost[j][i] = p
    if labels is None:
        labels = []
        for i in range(n):
            forbidden = {x for j, x in enumerate(labels) if cost[i][j] is None}
            labels.append(next(x for x in range(k) if x not in forbidden))
    assert len(labels) == n and len(set(labels)) <= k
    if n != 365:
        return _bound(cost, k, labels, _dense, 1200 if n > 30 else 1800)
    # Two disjoint blocks of the longest late half. Ignore costs between
    # them and allow k labels in each. Rotate the second for a short frontier.
    loss = 0
    for ids in (list(range(12, 227)), list(range(227, n))+list(range(12))):
        sub = [[cost[i][j] for j in ids] for i in ids]
        loss += _bound(sub, k, [labels[i] for i in ids], _sparse, 1200)
    return loss


def test():
    from random import Random
    rng = Random(520)
    for n, k in product(range(3, 9), (2, 3)):
        seed = [i % k for i in range(n)]
        cost = [[None]*n for _ in range(n)]
        edges = list(combinations(range(n), 2))
        for i, j in edges:
            if seed[i] == seed[j] or rng.randrange(3):
                cost[i][j] = cost[j][i] = rng.randrange(5)*10**6
        values = [rng.randrange(-1, 5)*10**6 for _ in range(n)]
        w = {(i, j): 10**12 if cost[i][j] is None else cost[i][j] for i, j in edges}
        oracle = max(sum(x*v for x, v in zip(a, values)) -
                     sum(w[i,j] for i,j in edges if a[i] and a[j]) for a in product(range(2), repeat=n))
        exact = min(sum(w[i,j] for i,j in edges if a[i] == a[j]) for a in product(range(k), repeat=n))
        for price in (_dense, _sparse):
            assert price(values, cost)[0] == oracle
            assert _bound(cost, k, seed, price, 40) <= exact
    print("Both pricing algorithms and bounds checked against exhaustive fixtures.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    test()
