"""Exact local feasible counts. Certified signs by integer enclosures."""

from collections import Counter
import numpy as np

from geometry import changes, value

SCALE = 10**9
INF = 10**15


def releases(slots, role, cap):
    """States (switch cost, mandatory sum, room sum, released slot mask)."""
    candidates = [(i, s) for i, s in enumerate(slots) if s.role == role and s.room]
    candidates.sort(key=lambda t: -t[1].room)
    states = {(0, 0): (0, 0)}
    for index, slot in candidates:
        next_states = states.copy()
        for (price, h), (c, mask) in states.items():
            key = price+slot.weight, h+slot.need
            capacity = min(cap, c+slot.room)
            if key not in next_states or next_states[key][0] < capacity:
                next_states[key] = capacity, mask | (1 << index)
        # Discard states dominated on cost, required count and capacity.
        states = {}
        for price, h in sorted(next_states, key=lambda x: (x[0], -x[1])):
            c, mask = next_states[price, h]
            if not any(j >= h and r >= c for (p, j), (r, m) in states.items()):
                states[price, h] = c, mask
    return [(p, h, c, mask) for (p, h), (c, mask) in states.items() if p]


def summary(g):
    low, high = Counter(), Counter()
    for slot in g.slots:
        low[slot.role] += slot.need
        high[slot.role] += slot.room
    word = g.roles
    return len(word), sum(word), changes(word), low, high


def regions(g, low, high, cap):
    """Bounds for total insertions m are max(h1,m-c0), min(c1,m-h0)."""
    h0, h1 = low[0], low[1]
    c0, c1 = high[0]+high[None], high[1]+high[None]
    yield 0, 0, h0, h1, c0, c1
    for p, h, c, mask in releases(g.slots, 0, cap):
        yield p, mask, h0-h, h1, c0, c1+c
    for p, h, c, mask in releases(g.slots, 1, cap):
        yield p, mask, h0, h1-h, c0+c, c1


def profile(g, cap):
    n, ones, s, low, high = summary(g)
    m = np.arange(low.total(), min(cap, high.total())+1, dtype=np.int64)
    size = m+n
    ans = np.full(m.shape, INF, dtype=np.int64)
    for cost, mask, h0, h1, c0, c1 in regions(g, low, high, cap):
        lo = np.maximum(h1, m-c0)
        hi = np.minimum(c1, m-h0)
        z = np.clip(size//2, lo+ones, hi+ones)
        score = (s+cost)*SCALE-(2*z*(size-z)*SCALE)//size
        ans = np.minimum(ans, score)
    return int(m[0]), ans


def local(g, m):
    """Exact rescore and one assignment of added labels to slots."""
    n, ones, s, low, high = summary(g)
    size = m+n
    assert low.total() <= m <= high.total()
    best = None
    for cost, mask, h0, h1, c0, c1 in regions(g, low, high, m):
        lo = max(h1, m-c0)
        hi = min(c1, m-h0)
        y = max(lo, min(hi, size//2-ones))
        candidate = value(size, ones+y, s+cost), mask, y
        if best is None or candidate < best:
            best = candidate
    score, mask, y = best
    return score, allocate(g, m, y, mask)


def allocate(g, m, y, mask):
    """Meet each forced minimum, fill locked slots, then flexible ones."""
    labels = [None if mask & (1 << i) else slot.role
              for i, slot in enumerate(g.slots)]
    quota = [m-y, y]
    amounts = [slot.need for slot in g.slots]
    extra = m-sum(amounts)
    for b, k in zip(labels, amounts):
        if b is not None:
            quota[b] -= k
    assert min(quota) >= 0
    for target in (0, 1, None):
        for i, (b, slot) in enumerate(zip(labels, g.slots)):
            if b != target:
                continue
            add = min(extra, slot.room-amounts[i])
            if b is not None:
                add = min(add, quota[b])
                quota[b] -= add
            amounts[i] += add
            extra -= add
    assert extra == 0
    words = []
    for i, (b, k) in enumerate(zip(labels, amounts)):
        if b is None:
            n1 = min(quota[1], k)
            quota[1] -= n1
            quota[0] -= k-n1
        else:
            n1 = b*k
        word = [0]*(k-n1)+[1]*n1
        if (i == 0 and g.rows[0].role == 0) or (i > 0 and g.rows[i-1].role == 1):
            word.reverse()
        words.append(word)
    assert quota == [0, 0]
    return words


class Solver:
    def __init__(self, branches, cap):
        self.branches = branches
        self.cap = cap
        self.costs = [[profile(g, cap) for g in groups] for groups in branches]
        i = np.arange(cap+1)
        self.index = i[:, None]-i
        self.index[self.index < 0] = cap+1

    def solve(self, omit=None):
        """For each suffix, best upper enclosure at every budget ceiling."""
        cap, n = self.cap, len(self.branches)
        out = np.full((n+1, cap+2), INF, dtype=np.int64)
        out[n, :cap+1] = 0
        for i in reversed(range(n)):
            if self.branches[i][0].day == omit:
                out[i] = out[i+1]
                continue
            target = out[i, :cap+1]
            for g, (k, local_costs) in zip(self.branches[i], self.costs[i]):
                t = len(local_costs)
                suffix = out[g.stop, self.index[:cap+1-k, :t]]
                target[k:] = np.minimum(target[k:], (suffix+local_costs).min(axis=1))
        assert np.all(np.diff(out[0, :cap+1]) <= 0)
        return out

    def witness(self, out, budget):
        selected = []
        i, remaining = 0, budget
        while i < len(self.branches):
            best = out[i, remaining]
            for g, (k, costs) in zip(self.branches[i], self.costs[i]):
                if k > remaining:
                    continue
                m = np.arange(k, min(k+len(costs), remaining+1))
                agree = np.flatnonzero(costs[:len(m)]+out[g.stop, remaining-m] == best)
                if len(agree):
                    j = int(m[agree[0]])
                    score, words = local(g, j)
                    assert -((-score*SCALE)//1) == int(costs[j-k])
                    selected.append((g, words, score))
                    i, remaining = g.stop, remaining-j
                    break
            else:
                raise AssertionError('No attaining group')
        exact = sum(z[2] for z in selected)
        assert 0 <= int(out[0, budget])-exact*SCALE < len(selected)
        return selected

    def sign(self, out, k):
        upper = int(out[0, k])
        if upper <= 0:
            return False
        if upper >= len(self.branches):
            return True
        raise ArithmeticError('Unresolved sign, refine enclosure')

    def threshold(self, out):
        failures = np.flatnonzero(out[0, :self.cap+1] <= 0)
        first = int(failures[0]) if len(failures) else self.cap+1
        if first:
            assert self.sign(out, first-1)
        return first
