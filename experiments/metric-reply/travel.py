"""Exact integer tests and constructive radius bounds. All times times c."""
from dataclasses import dataclass
from math import isqrt


MM = 10000               # distance units per millimetre
M = 1000*MM
US = 14691               # distance units per microsecond at 1469.1 m/s
MS = 1000*US


def less(x, y):
    """Compare a+sqrt(s) < b+sqrt(t), exactly even at tangencies."""
    a, s = x
    b, t = y
    if a <= b:
        h = b-a
        u = s-t-h*h
        return u < 0 or u*u < 4*h*h*t
    h = a-b
    v = t-s-h*h
    return v > 0 and v*v > 4*h*h*s


def smallest(items):
    values = iter(items)
    best = next(values)
    for x in values:
        if less(x, best):
            best = x
    return best


@dataclass(frozen=True)
class Bound:
    value: int  # floor of the all-pairs limit
    same: int   # floor using the same physical station only
    tighter: bool


class Problem:
    """One order, n receiver points per row, integer mark intervals."""
    def __init__(self, boxes, squares):
        self.bounds = tuple(boxes)
        size = len(boxes)
        assert size > 0 and size % 2 == 0
        self.ids = range(size)
        self.n = size//2
        self.a, self.b = self.ids[:self.n], self.ids[self.n:]
        self.squares = squares
        self.lower = [[isqrt(t) for t in row] for row in squares]
        self.upper = [[k+int(k*k < t) for k,t in zip(r,q)]
                      for r,q in zip(self.lower,squares)]
        assert all(lo <= hi for lo,hi in boxes)

    def consistent(self):
        return all(self.bounds[i][0] <= self.bounds[j][1]+self.lower[i][j]
                   for idx in (self.a,self.b) for i in idx for j in idx)

    def ceiling(self):
        if not self.consistent():
            return None
        def term(i,j):
            return self.bounds[j][1]-self.bounds[i][0], self.squares[i][j]
        x = smallest(term(i,j) for i in self.a for j in self.b)
        y = smallest(term(i,j) for i,j in zip(self.a,self.b))
        return Bound(x[0]+isqrt(x[1]), y[0]+isqrt(y[1]), less(x,y))

    def integral_marks(self, suggested, reaction):
        """Close rounding under inward bounds. Return None if too tight."""
        idx = self.ids
        d = [[None for _ in idx] for _ in idx]
        for group in (self.a,self.b):
            for i in group:
                for j in group:
                    d[i][j] = self.lower[i][j]
        if reaction is not None:
            for i in self.a:
                for j in self.b:
                    d[i][j] = self.lower[i][j]-reaction
        for k in idx:
            for i in idx:
                if d[i][k] is None:
                    continue
                for j in idx:
                    if d[k][j] is not None:
                        t = d[i][k]+d[k][j]
                        if d[i][j] is None or t < d[i][j]:
                            d[i][j] = t
        lo = [max(self.bounds[i][0]-d[i][j] for i in idx if d[i][j] is not None)
              for j in idx]
        if any(lo[i] > self.bounds[i][1] for i in idx):
            return None
        cap = [max(lo[i],min(self.bounds[i][1],suggested[i])) for i in idx]
        vals = [min(cap[j]+d[i][j] for j in idx if d[i][j] is not None) for i in idx]
        assert all(self.bounds[i][0] <= vals[i] <= self.bounds[i][1] for i in idx)
        assert all(vals[i] <= vals[j]+d[i][j] for i in idx for j in idx
                   if d[i][j] is not None)
        return vals

    def witness(self, suggested, reaction=0, audit=None):
        """Verify both source stars and all cycles through both sources."""
        t = self.integral_marks(suggested, reaction)
        if t is None:
            return None
        def latest(group):
            return min((t[i]+t[j]-self.upper[i][j])//2 for i in group for j in group)
        u,v = latest(self.a), latest(self.b)
        if reaction is not None:
            assert reaction >= 0
            u = min(u,min((t[i]+t[j]-self.upper[i][j]-reaction)//2
                          for i in self.a for j in self.b))
            gap = max(reaction,max((t[j]-t[i]-self.lower[i][j]+reaction+1)//2
                                    for i in self.a for j in self.b))
            u = min(u,v-gap)
            separation = v-u-reaction
            assert separation >= 0
        radii = [t[i]-(u if i in self.a else v) for i in self.ids]
        assert min(radii) >= 0
        for group in (self.a,self.b):
            for i in group:
                for j in group:
                    assert abs(radii[i]-radii[j]) <= self.lower[i][j]
                    assert self.upper[i][j] <= radii[i]+radii[j]
        if reaction is not None:
            for i in self.a:
                for j in self.b:
                    x, y = radii[i], radii[j]
                    assert abs(x-y) <= separation+self.lower[i][j]
                    assert self.upper[i][j] <= x+y+separation
                    # The added edge may itself shorten. That only helps.
        if audit:
            audit(self,u,v,radii,None if reaction is None else separation)
        return max(radii)


def problem(arrivals, positions, slack, reverse=False):
    """Input matched marks in microseconds and coordinates in mm."""
    n = len(positions)//2
    if reverse:
        arrivals = arrivals[::-1]
        positions = positions[n:]+positions[:n]
    marks = [US*(t-arrivals[0][0]) for row in arrivals for t in row]
    q = [[sum((a-b)**2 for a,b in zip(u,v))*MM**2 for u in positions] for v in positions]
    assert all(type(v) is int for row in q for v in row)
    return Problem([(t-slack,t+slack) for t in marks], q)
