"""Exact probabilities for an audit in a single uniformly random order."""
from collections import Counter
from fractions import Fraction as Q
from math import comb, lcm


def terminal(n, k, rate, scale):
    """Integer mass of one complete binary word of each flag count."""
    a, b = rate.numerator, rate.denominator
    return [comb(k, f)*a**f*(b-a)**(k-f)*(scale//(b**k*comb(n, f)))
            for f in range(k+1)]


def boundaries(n, k, rate):
    """Largest certifying prefix flag count at each time. -1 means never."""
    alt = k//4
    scale = rate.denominator**k*lcm(*(comb(n, f) for f in range(k+1)))
    null = terminal(n, k, rate, scale)
    other = terminal(n, alt, rate, scale)+[0]*(k-alt)
    # Index zero is the repeated ordinary 5% rule. Positive index = likelihood target.
    out = [[-1]*(n+1) for _ in range(21)]
    for t in reversed(range(1, n+1)):
        counts = Counter()
        p, choose = 0, 1
        for f in range(min(k, t)+1):
            p += null[f]*choose
            if 20*p <= scale:
                out[0][t] = f
            choose = choose*(t-f)//(f+1)
            top = other[f]+(scale if not f else 0)
            score = 20 if not null[f] else min(20, top//(2*null[f]))
            if f:
                assert score <= prev
            prev = score
            counts[score] += 1
        assert p == scale
        accepted = -1
        for target in reversed(range(1, 21)):
            accepted += counts[target]
            out[target][t] = accepted
        null = [x+y for x, y in zip(null, null[1:]+[0])]
        other = [x+y for x, y in zip(other, other[1:]+[0])]
    assert null[0] == other[0] == scale
    return out


def survival(boundary, maximum):
    """Counts of binary prefixes surviving every look, by number of flags."""
    row = [1]
    for b in boundary[1:]:
        row = [x+y for x, y in zip(row+[0], [0]+row)][:maximum+1]
        for j in range(min(b+1, len(row))):
            row[j] = 0
    return row


def fixed_counts(boundary, maximum):
    """Exact rejection probability given a fixed population flag total."""
    n = len(boundary)-1
    row = survival(boundary, maximum)
    table = [1-Q(v, comb(n, i)) for i, v in enumerate(row)]
    assert all(x >= y for x, y in zip(table, table[1:]))
    return table


def mix(table, bad, rate):
    a, b = rate.numerator, rate.denominator
    return sum(table[j]*comb(bad, j)*a**j*(b-a)**(bad-j) for j in range(bad+1))/b**bad


def cumulative(boundary, bad, rate):
    """Cumulative crossing probabilities in the independent reference."""
    n = len(boundary)-1
    # Propagate the possible population flags L. Order conditional on L is uniform.
    # Work in units of complete words for each L to avoid rounded probabilities.
    scale = rate.denominator**bad*lcm(*(comb(n, j) for j in range(bad+1)))
    q = terminal(n, bad, rate, scale)
    # Reverse a Pascal array of per-word masses with bounded storage.
    snapshots = {}
    keep = {n//10, n//5, n//3, n//2, n}
    for t in reversed(range(1, n+1)):
        if t in keep:
            counts = survival(boundary[:t+1], bad)
            snapshots[t] = 1-Q(sum(x*y for x, y in zip(counts, q)), scale)
        q = [x+y for x, y in zip(q, q[1:]+[0])]
    return dict(sorted(snapshots.items()))


def frontiers(boundary):
    return [next((t for t, b in enumerate(boundary) if b >= f), None) for f in range(3)]


def false_flags(boundary, bad, rate, time):
    """Reference power with independent 1% flags on good packets."""
    n = len(boundary)-1
    t = time
    assert 100 % rate.denominator == 0
    a = int(100*rate)
    # For b bad packets in the prefix the flag count has generating polynomial
    # (100-a+a*x)^b (99+x)^(t-b), divided by 100^t. Ascend in b by division.
    row = []
    x = 99**t
    for j in range(t+1):
        row.append(x)
        x = x*(t-j)//((j+1)*99)
    law = [0]*(t+1)
    for b in range(min(bad, t)+1):
        weight = comb(t, b)*comb(n-t, bad-b)
        if weight:
            law = [v+weight*w for v, w in zip(law, row)]
        if b == min(bad, t):
            break
        quot, z = [], 0
        for v in row[:-1]:
            z, remainder = divmod(v-z, 99)
            assert not remainder
            quot.append(z)
        assert row[-1] == quot[-1]
        row = [(100-a)*v+a*w for v, w in zip(quot+[0], [0]+quot)]
    den = comb(n, bad)*100**t
    assert sum(law) == den
    keep = survival(boundary[:t+1], t)
    # lcm(C(t, j)) divides lcm(1,...,t+1).
    factor = lcm(*range(1, t+2))
    inc, choose = 0, 1
    for f, (w, c) in enumerate(zip(law, keep)):
        assert factor % choose == 0
        inc += w*c*(factor//choose)
        choose = choose*(t-f)//(f+1)
    return 1-Q(inc, den*factor)


def envelope(values, target):
    """Upper concave envelope at the desired expected number of flags."""
    stack = []
    for i, y in enumerate(values):
        while len(stack) >= 2:
            a, b = stack[-2:]
            if (values[b]-values[a])*(i-b) > (y-values[b])*(b-a):
                break
            stack.pop()
        stack.append(i)
    for a, b in zip(stack, stack[1:]):
        if a <= target <= b:
            return ((b-target)*values[a]+(target-a)*values[b])/(b-a), a, b
    raise ValueError('Mean outside flag range')


def check_hull(values, target):
    best = max(((b-target)*v+(target-a)*w)/(b-a)
               for a, v in enumerate(values) if a <= target
               for b, w in enumerate(values) if a < b and target <= b)
    assert best == envelope(values, target)[0]


def two_looks(n, k, rate):
    late = n//3

    def risk(t):
        values = [Q(comb(n-t, f)+(t*comb(n-late, f-1) if f else 0), comb(n, f))
                  for f in range(k+1)]
        return envelope(values, k*rate), values

    if risk(late)[0][0]**2 > Q(1, 20):
        return None
    lo, hi = 0, late
    while lo+1 < hi:
        mid = (lo+hi)//2
        if risk(mid)[0][0]**2 <= Q(1, 20):
            hi = mid
        else:
            lo = mid
    current, values = risk(hi)
    check_hull(values, k*rate)
    verify = [-1]*(n+1)
    verify[hi], verify[late] = 0, 1
    assert values == fixed_counts(verify, k)
    old = risk(lo)[0][0]**2 if lo else None
    assert old is None or old > Q(1, 20)
    return hi, late, current, old


def schedule(n, k):
    """Report review targets and stopping probabilities from N and K alone."""
    s = Q(4, 5)
    b = boundaries(n, k, s)[20]
    thresholds = [(t, f) for t in range(1, n+1)
                  for f in range(max(b[:t])+1, b[t]+1)]
    print('Reviews | maximum flags | first certification probability')
    print('N', n, '| K', k, '| bad = 0,', k//4, 'or', k)
    previous = []
    for t, f in thresholds:
        ways = comb(t, f)-sum(v*comb(t-r, f-g) for r, g, v in previous)
        previous.append((t, f, ways))
    by_bad = []
    for bad in (0, k//4, k):
        prob = []
        for t, f, ways in previous:
            ordered = sum(Q(comb(bad, j)*comb(n-t, j-f), comb(n, j)) *
                          s**j*(1-s)**(bad-j) for j in range(f, bad+1))
            prob.append(ways*ordered)
        assert sum(prob) == mix(fixed_counts(b, bad), bad, s)
        by_bad.append(prob)
    for (t, f, _), row in zip(previous, zip(*by_bad)):
        print(t, f, *(f'{float(v):.11g}' for v in row))
    print('Unresolved', *(f'{float(1-sum(p)):.11g}' for p in by_bad))


if __name__ == '__main__':
    schedule(2863, 78)
    schedule(1597, 45)
