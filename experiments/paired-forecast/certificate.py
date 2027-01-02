"""Rigorous bound conditional on the fitted floating-point margins and K.

No floating-point operations are used to bound odds, logs or weighted
scores. Refit the margins in memory and use their binary values as inputs.
"""
import sys
from pathlib import Path
from collections import Counter
from math import isqrt, lcm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forecast
from envelope import collect

P = 1 << 96
S = 1 << 64


def exact(z):
    a, b = float(z).as_integer_ratio()
    assert P % b == 0
    return a * (P//b)


def bounds(p, q, k, v, w):
    """Enclose P*x for odds (k/P) * v/w. Handle 0 and infinity exactly."""
    if v == 0:
        return (max(0, p+q-P),)*2
    if w == 0:
        return (min(p, q),)*2
    g, h = k*v, P*w
    b = h*(P-p-q) + g*(p+q)
    m = 2*g*p*q
    d = isqrt(b*b + 2*(h-g)*m)
    assert b+d > 0
    lo, hi = m//(b+d+1), m//(b+d)+1
    assert lo*(P-p-q+lo)*h <= g*(p-lo)*(q-lo)
    assert hi*(P-p-q+hi)*h >= g*(p-hi)*(q-hi)
    return lo, hi


def coded(p, q, idx, interval):
    lo, hi = interval
    return ((lo, hi), (p-hi, p-lo), (q-hi, q-lo),
            (P-p-q+lo, P-p-q+hi))[idx]


def log_unit(n, d):
    """Enclose S log(n/d) on [1,2], with an integer series for atanh."""
    assert d <= n <= 2*d
    # z = (n-d)/(n+d). Floor each scaled odd power by recursion.
    # A multiplication by z^2 attenuates error by at least 9.
    # Thus power error < 9/8. After dividing by the odd index and
    # rounding down, error is less than 3 scaled units per term.
    a, b = n-d, n+d
    z = S*a//b
    a2, b2 = a*a, b*b
    total = 0
    for i in range(1, 26, 2):
        total += z//i
        z = (z*a2)//b2
    # Remaining series <= 2 * 3^(-27) / (27*(1-1/9)).
    rem = 18*S//(8*27*3**27) + 1
    return 2*total, 2*total+2*13*3+rem


L2, U2 = log_unit(2, 1)


def log_ratio(n, d):
    """Return rigorous integer enclosures for S*log(n/d)."""
    assert min(n,d) > 0
    if n < d:
        lo, hi = log_ratio(d, n)
        return -hi, -lo
    e = n.bit_length() - d.bit_length()
    if d << e > n:
        e -= 1
    lo, hi = log_unit(n, d << e)
    return lo + e*L2, hi + e*U2


def prove(theta, idx, day, flag, all_files=False):
    counts = Counter(map(int, day))
    common = lcm(*map(int, counts.values()))
    groups = sorted(counts)
    scale = common * S
    total = scale*len(groups)
    points = []
    for (p, q, k), y, d, include in zip(theta, idx, day, flag):
        if not include or y >= 4:
            continue
        p, q, k, y, d = exact(p), exact(q), exact(k), int(y), int(d)
        lo, hi = coded(p, q, y, bounds(p,q,k,1,1))
        points.append((p, q, k, y, groups.index(d), common//counts[d], lo, hi))

    def endpoint(u, v):
        # u/v is the multiplier, not its logarithm.
        upper = [[0]*len(groups), [0]*len(groups)]
        lower = 0
        for p,q,k,y,i,wt,lo,hi in points:
            diagonal = int(y in (0, 3))
            if (u == 0 and diagonal) or (v == 0 and not diagonal):
                continue  # these unfavourable infinite endpoints are unused
            a, b = coded(p,q,y,bounds(p,q,k,u,v))
            upper[diagonal][i] += wt*log_ratio(b, lo)[1]
            if u and v:
                lower += wt*log_ratio(a, hi)[0]
        return lower, upper

    # Subdivide r = multiplier/(1+multiplier) at dyadic rationals.
    # Use left values for off-diagonal cells and right for diagonal.
    if not all_files:
        best = endpoint(1343, 1000)[0]
        assert best*10_000_000 > 926*total
    zero, one, inf = endpoint(0,1), endpoint(1,1), endpoint(1,0)
    leaves = [0, 0]
    worst = [-total, -total]
    omit = -total

    class Witness(Exception):
        pass

    def visit(left, right, level, a, b, side):
        nonlocal omit
        by = [x+y for x, y in zip(a[1][0], b[1][1])]
        upper = sum(by)
        without = upper-min(by)
        if all_files:
            passed = upper * 1000 < total
        else:
            passed = upper*10**6 < 93*total and without*10**6 < 560*(total-scale)
        if passed:
            leaves[side] += 1
            worst[side] = max(worst[side], upper)
            omit = max(omit, without)
            return
        if level > 32:
            raise ArithmeticError('No certificate at this resolution')
        mid = left+right
        both = endpoint(mid, 2**(level+1)-mid)
        if all_files and both[0]*1000 >= total:
            raise Witness(f'gain >= 0.001 at factor {mid}/{2**(level+1)-mid}')
        visit(2*left, mid, level+1, a, both, side)
        visit(mid, 2*right, level+1, both, b, side)

    try:
        visit(0, 1, 1, zero, one, 0)
        visit(1, 2, 1, one, inf, 1)
    except Witness as event:
        print(event)
        return
    print('affected', len(points), 'groups', len(groups))
    if all_files:
        print('all-file replay, every common factor below 0.001')
    else:
        print('gain at factor 1343/1000 exceeds 0.0000926')
    for label, n, bound in zip(('up to 1', '1 and above'), leaves, worst):
        print(label, 'intervals', n, 'upper in billionths', -((-bound*10**9)//total))
    print('all omissions upper in billionths', -((-omit*10**9)//(total-scale)))


if __name__ == '__main__':
    args = forecast.parse()
    vals, index, dates, triggers = collect(args)
    prove(vals, index, dates, triggers[0], args.all_files)
