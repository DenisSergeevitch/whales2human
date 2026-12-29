"""T-4447. Conservative direction check for independent qualifying runs."""
from argparse import ArgumentParser
from math import isqrt


class Band:
    """Closed interval with integer endpoints."""
    def __init__(self, lo, hi=None):
        self.lo, self.hi = lo, lo if hi is None else hi
        assert self.lo <= self.hi

    def __sub__(self, rhs):
        return Band(self.lo-rhs.hi, self.hi-rhs.lo)

    def __add__(self, rhs):
        return Band(self.lo+rhs.lo, self.hi+rhs.hi)

    def __mul__(self, rhs):
        values = [x*y for x in (self.lo, self.hi) for y in (rhs.lo, rhs.hi)]
        return Band(min(values), max(values))


def det(a):
    return a[0]*a[3]-a[1]*a[2]


def mix(a, b):
    return a[0]*b[3]+a[3]*b[0]-a[1]*b[2]-a[2]*b[1]


def classify(h, g, t):
    for row in [h, g, t]:
        if len(row) != 4 or any(type(x) is not int or x < 0 for x in row):
            raise ValueError("use four nonnegative integer counts per table")
    n = sum(h)
    if n == 0 or any(x > y for x, y in zip(g, h)):
        raise ValueError("require a nonempty H and G <= H entry by entry")
    if any(sum(t[i:i+2]) > sum(h[i:i+2]) for i in [0, 2]):
        raise ValueError("too many third marks for this first mark")
    rad = 1+isqrt(4*n-1)
    h, g, t = [[Band(max(0, x-rad), min(n, x+rad)) for x in z] for z in [h, g, t]]
    d = det(h)
    if d.lo <= 0 <= d.hi:
        return "abstain"
    scale = d*d
    a, b, c = mix(g, h), mix(t, h), mix(g, t)
    trace = Band(2)*scale+a*(b-d)-c*d
    determinant = trace-scale+det(g)*det([u-v for u, v in zip(h, t)])
    if trace.lo > scale.hi:
        return "persistence"
    if trace.hi >= scale.lo:
        return "abstain"
    if (Band(4)*determinant+scale).hi < 0:
        return "excess"
    if ((Band(2)*trace-scale).lo > 0 and
            (determinant*scale+trace*(scale-trace)).hi < 0):
        return "excess"
    return "abstain"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for key in ["h", "g", "t"]:
        parser.add_argument("--"+key, type=int, nargs=4, required=True)
    arg = parser.parse_args()
    print(classify(arg.h, arg.g, arg.t))
