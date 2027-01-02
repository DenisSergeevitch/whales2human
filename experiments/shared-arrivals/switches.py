"""Exact timing compatibility and change-count extrema for a finite collection."""

from fractions import Fraction as F
from functools import cache
from itertools import chain, groupby

A, B, AB, OTHER = 1, 2, 3, 0


def clocks(marks, delta, ppm):
    """Emit (u,v,w) for scale u/v and offset w/v in the integer tick system."""
    lo, hi = 1_000_000-ppm, 1_000_000+ppm
    lower = [(x-delta, y+delta) for x, y, flag in marks if flag & A]
    upper = [(x+delta, y-delta) for x, y, flag in marks if flag & B]
    # At a rate endpoint, at least one finite boundary suffices unless
    # every anchor is anonymous. Include a free witness in that case.
    for u in sorted({lo, hi}):
        v = 1_000_000
        for w in {x*v-y*u for x, y in lower+upper} or {0}:
            yield u, v, w
    if ppm == 0:
        return
    for x, y in lower:
        for xx, yy in upper:
            u, v = x-xx, y-yy
            if v < 0:
                u, v = -u, -v
            if lo*v < 1_000_000*u < hi*v:
                yield u, v, x*v-y*u


def families(marks, delta, ppm):
    """Fewest bit changes, then all minimizing families. No parameter averaging."""
    unavoidable = sum(flag == AB for _, _, flag in marks)
    raw = bytes(flag for _, _, flag in marks)
    if delta is None:
        return unavoidable, {raw}
    best = len(marks)+1
    choices = set()
    for u, v, w in clocks(marks, delta, ppm):
        slack = delta*(u+v)
        state, cost = bytearray(), unavoidable
        for x, y, flag in marks:
            d = x*v-y*u-w
            available = B if d > slack else A if d < -slack else AB
            keep = flag & available
            cost += bool(flag and not keep)
            if cost > best:
                break
            state.append(keep)
        else:
            if cost < best:
                choices.clear()
                best = cost
            choices.add(bytes(state))
    assert choices
    return best, choices


def outsiders(runs, n):
    """Exact extremes for sum of count squared minus n times equal adjacencies."""
    low = high_count = total = 0
    for k in runs:
        best = k
        for m in range(1, k+1):
            a, r = divmod(k, m)
            best = min(best, k*a+r*(a+1)-n*(k-m))
        low += best
        high_count += (k+1)//2
        total += k
    return low, high_count**2+(total-high_count)**2


def worn(path, n):
    """Range of contribution from the two named roles only."""
    # State: number of A calls so far, preceding role. Value: smallest and
    # largest counts of equal adjacent wearer pairs up to this point.
    table = {(0, OTHER): (0, 0)}
    for mask in path:
        nxt = {}
        for (na, prev), (lo, hi) in table.items():
            for z in ((A, B) if mask == AB else (mask,)):
                extra = int(z != OTHER and z == prev)
                key = na+(z == A), z
                low, high = nxt.get(key, (n, -1))
                nxt[key] = min(low, lo+extra), max(high, hi+extra)
        table = nxt
    m = n-path.count(OTHER)
    vals = [a*a+(m-a)**2-n*e for (a, _), ends in table.items() for e in ends]
    return min(vals), max(vals)


@cache
def limits(path):
    n = len(path)
    runs = [len(list(r)) for k, r in groupby(path) if k == OTHER]
    lo, hi = outsiders(runs, n)
    a, b = worn(path, n)
    return F(lo+a-n, n), F(hi+b-n, n)


@cache
def one_more(path):
    # The insertion has no reported bits. Consider a wearer or an unnamed source.
    options = {path[:i]+bytes([role])+path[i:]
               for i in range(1, len(path)) for role in (A, B, OTHER)}
    values = [limits(v) for v in options]
    return min(a for a, _ in values), max(b for _, b in values)


def date_curve(paths, delta, ppm):
    marks = list(chain.from_iterable(paths))
    edits, modes = families(marks, delta, ppm)
    width = len(paths)+1
    sentinel = F(2*len(marks)+1)
    minima = [sentinel]*width
    maxima = [-sentinel]*width
    for mode in modes:
        i = 0
        lo = hi = F(0)
        left, right = [], []
        for path in paths:
            seq = mode[i:i+len(path)]
            i += len(path)
            a, b = limits(seq)
            x, y = one_more(seq)
            lo += a
            hi += b
            left.append(min(F(0), x-a))
            right.append(max(F(0), y-b))
        assert i == len(marks)
        minima[0], maxima[0] = min(minima[0], lo), max(maxima[0], hi)
        left.sort()
        right.sort(reverse=True)
        for h, (a, b) in enumerate(zip(left, right, strict=True), 1):
            lo += a
            hi += b
            minima[h], maxima[h] = min(minima[h], lo), max(maxima[h], hi)
    return edits, len(modes), list(zip(minima, maxima, strict=True))


def pool(curves):
    """Independent clocks across dates, one budget across the whole collection."""
    result = [(F(0), F(0))]
    for curve in curves:
        combined = []
        for h in range(len(curve)+len(result)-1):
            lo = max(0, h+1-len(result))
            hi = min(len(curve), h+1)
            combined.append((min(result[h-i][0]+curve[i][0] for i in range(lo, hi)),
                             max(result[h-i][1]+curve[i][1] for i in range(lo, hi))))
        result = combined
    return result
