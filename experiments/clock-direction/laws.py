"""T-4035. Integer weighted sums and a bound under arbitrary cluster dependence."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import ceil, floor, lcm


def mean(hist):
    return F(sum(x*v for x, v in hist.items()), hist.total())


def independent(laws):
    current = Counter({0: 1})
    for hist in laws:
        merged = Counter()
        for x, a in current.items():
            for y, b in hist.items():
                merged[x+y] += a*b
        current = merged
    return current


def common_rank(laws):
    """Put each score at its own increasing quantile of the same uniform."""
    start, jumps = 0, Counter()
    for law in laws:
        order = sorted(law)
        start += order[0]
        left = 0
        for a, b in zip(order, order[1:]):
            left += law[a]
            jumps[F(left, law.total())] += b-a
    total = lcm(*(q.denominator for q in jumps))
    jumps[F(1)] = 0
    result = Counter()
    past = 0
    for q, delta in sorted(jumps.items()):
        end = int(q*total)
        result[start] += end-past
        start += delta
        past = end
    return result


def upper(hist, cutoff):
    """Bound Pr(S >= cutoff) by a hinge loss, with integer threshold."""
    if cutoff > max(hist):
        return F(0)
    if cutoff <= min(hist):
        return F(1)
    best = F(1)
    mass = area = 0
    for a in range(max(hist)-1, min(hist)-2, -1):
        mass += hist[a+1]
        area += mass
        if a < cutoff:
            best = min(best, F(area, (cutoff-a)*hist.total()))
    return best


def bound(hist, value):
    mu = mean(hist)
    d = abs(value-mu)
    left, right = floor(mu-d), ceil(mu+d)
    negative = Counter({-k: v for k, v in hist.items()})
    return min(F(1), upper(hist, right)+upper(negative, -left))


def cluster(rows, group):
    bins = defaultdict(list)
    for r in rows:
        bins[group[r.tag]].append(r.primary)
    return independent(common_rank(part) for part in bins.values())


def tail(hist, obs):
    mu = mean(hist)
    return F(sum(v for k, v in hist.items() if abs(k-mu) >= abs(obs-mu)),
             hist.total())


def sensitivity(hist, switches):
    """Reweight independent joint draws by 2**(direction * total score)."""
    by_distance = Counter()
    mu = mean(hist)
    for k, v in hist.items():
        by_distance[abs(k-mu)] += v
    reject = set()
    mass = 0
    for distance, weight in sorted(by_distance.items(), reverse=True):
        mass += weight
        if mass*20 <= hist.total() and distance*100 >= switches:
            reject.add(distance)
    for direction in (0, 1, -1):
        base = min(direction*k for k in hist)
        h = {k: v << (direction*k-base) for k, v in hist.items()}
        yield F(sum(v for k, v in h.items() if abs(k-mu) in reject), sum(h.values()))
