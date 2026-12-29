"""Direct small examples and independent allocation and first-crossing sums."""
from fractions import Fraction as Q
from itertools import product, permutations
from math import comb

from packets import frontier
from roster import DELAY, Block
from reverse import reverse


def direct(block, delay, cap):
    """Enumerate every survivor list and hidden binary word, including deletions."""
    n = len(block)
    out = {}
    for kept in range(n+1):
        for order in permutations(range(n), kept):
            moved = []
            ok = True
            for i, index in enumerate(order):
                overtakes = [j for j in order[i+1:] if j < index]
                if any(block.times[index]-block.times[j] >= delay for j in overtakes):
                    ok = False
                    break
                moved.append(bool(overtakes))
            if not ok:
                continue
            for extra in product(range(cap+1), repeat=max(kept-1, 0)):
                size = sum(extra)+kept
                for truth in product((0, 1), repeat=size):
                    cost, p = n-kept, 0
                    for i, j in enumerate(order):
                        omitted = extra[i] if i < len(extra) else 0
                        cost += int(moved[i] or truth[p] != block.word[j] or omitted > 0)
                        p += 1+omitted
                    assert p == size
                    s = sum(x != y for x, y in zip(truth, truth[1:]))
                    u = Q(2*sum(truth)*truth.count(0), size) if size else Q()
                    out[cost] = min(s-u, out.get(cost, s-u))
    return out


def small():
    cases = 0
    for cap in (0, 1, 3):
        for n in range(1, 4 if cap == 3 else 5):
            for word in product((0, 1), repeat=n):
                for step in (DELAY, DELAY/2, DELAY/4):
                    block = Block(0, tuple(step*i for i in range(n)), word)
                    truth = direct(block, DELAY, cap)
                    row = frontier(block, DELAY, cap)
                    assert all(min(v for i, v in truth.items() if i <= k) ==
                               min(v[0] for i, v in row.items() if i <= k)
                               for k in range(n+1))
                    if cap == 1:
                        other = reverse(block, n, DELAY)
                        assert all(min(v for i, v in truth.items() if i <= k) ==
                                   min(v for i, v in other.items() if i <= k)
                                   for k in range(n+1))
                    cases += 1
    print('Direct exhaustive cases', cases)
    artificial = Block(0, tuple(Q(i, 100) for i in range(6)), (0, 1)*3)
    assert frontier(artificial, Q(), 1)[1][0] == Q(1, 7)
    assert frontier(artificial, DELAY, 1)[1][0] == Q(-3, 7)


def audit_roster(entries, main, reduced, largest):
    """A second frontier up to the claimed main crossing, then allocate exactly."""
    limit = max(main.k, reduced.k)
    costs = []
    for block, planned in entries:
        other = reverse(block, limit, DELAY)
        values = [min(v for i, v in other.items() if i <= h)
                  for h in range(min(limit, len(block))+1)]
        assert all(min(v[0] for i, v in planned.items() if i <= h) == score
                   for h, score in enumerate(values))
        costs.append((block.rank, values))
    for summary, exclude in ((main, None), (reduced, largest)):
        best = [Q()]*(summary.k+1)
        for rank, values in reversed(costs):
            if rank != exclude:
                best = [min(best[k-i]+x for i, x in enumerate(values[:k+1]))
                        for k in range(summary.k+1)]
        assert best[-2] == summary.before > 0
        assert best[-1] == summary.score <= 0
        print('Reverse check | N', summary.size, '| K', summary.k,
              '| minimum before', f'{float(best[-2]):+.6f}',
              '| at crossing', f'{float(best[-1]):+.6f}')


def prefix(n, k, t, f, rate, fp=Q()):
    """Probability of one ordered prefix by assigning bad sites to its positions."""
    total = Q()
    for hit in range(0 if fp else f, min(f, k)+1):
        for miss in range(min(k-hit, t-f)+1):
            if n-t < k-hit-miss:
                continue
            ways = comb(f, hit)*comb(t-f, miss)*comb(n-t, k-hit-miss)
            total += (ways*rate**hit*(1-rate)**miss*fp**(f-hit)
                      *(1-fp)**(t-f-miss))
    return total/comb(n, k)


def first_hits(boundary):
    """Count first crossing prefixes without propagating a survival table."""
    earliest = []
    for t, b in enumerate(boundary):
        while b >= len(earliest):
            f = len(earliest)
            ways = comb(t, f)-sum(v*comb(t-s, f-j)
                                 for j, (s, v) in enumerate(earliest))
            assert ways >= 0
            earliest.append((t, ways))
    return earliest


def direct_risk(boundary, k, rate, fp=Q(), stop=None):
    n = len(boundary)-1
    return sum(count*prefix(n, k, t, f, rate, fp)
               for f, (t, count) in enumerate(first_hits(boundary)) if stop is None or t <= stop)


def check_decision(boundary, k, rate, method, target):
    """Verify every record cutoff and its preceding look by direct probabilities."""
    n = len(boundary)-1
    for f, (t, count) in enumerate(first_hits(boundary)):
        for s in (t-1, t):
            if s < f:
                continue
            if method == 0:
                passed = 20*sum(comb(s, i)*prefix(n, k, s, i, rate)
                                for i in range(f+1)) <= 1
            else:
                passed = (prefix(n, k//4, s, f, rate)+int(f == 0)
                          >= 2*method*prefix(n, k, s, f, rate))
            assert passed == (s == t)
    assert direct_risk(boundary, k, rate) == target
