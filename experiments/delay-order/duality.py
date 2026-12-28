"""An independent lower certificate for every mixed threshold."""

from fractions import Fraction as Q


def lower(series, D, price):
    """Minimize S - U + price * errors on ideals of the interval order."""
    y, x = series.streams
    n = len(y)+len(x)
    u, v = price.numerator, price.denominator
    old = {(0, 0, None): 0}
    for size in range(1, n+1):
        next_costs = {}
        for i in range(max(0, size-len(y)), min(size, len(x))+1):
            j = size-i
            if (i and j < len(y) and x[i-1] > y[j]+D) or (
                    j and i < len(x) and y[j-1] > x[i]+D):
                continue
            for (prev, a, end), value in old.items():
                b = i-prev
                if b not in (0, 1):
                    continue
                for new in (0, 1):
                    z = value+v*(end is not None and new != end)+u*(b != new)
                    key = i, a+new, new
                    if key not in next_costs or z < next_costs[key]:
                        next_costs[key] = z
        old = next_costs
    return min(Q(cost, v)-Q(2*a*(n-a), n) for (i, a, end), cost in old.items())
