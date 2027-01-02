"""Count admissible integer rotations and their mean overlap exactly."""
from bisect import bisect_right
from itertools import chain


def placed(fixed,moved,width,last,gap,shift):
    z = sorted(chain(fixed,((u+shift)%width for u in moved)))
    return (z[0]==0 and z[-1]==last and
            all(0<b-a<=gap for a,b in zip(z,z[1:])))


def phase(fixed,moved,width,last,gap):
    """Include isolated event/collision boundaries as one-tick cells."""
    assert placed(fixed,moved,width,last,gap,0)
    if not moved:
        return Support(width,[(0,width)])
    for end in (0,last):
        if end not in fixed:
            # One moved mark has to land exactly on that end.
            shifts = sorted((end-o)%width for o in moved)
            return Support(width,[(t,t+1) for t in shifts
                         if placed(fixed,moved,width,last,gap,t)])
    targets = {0,last}
    for x in fixed:
        targets.update(y for y in (x-gap,x,x+gap) if 0<=y<width)
    cuts = {0,width}
    for o in moved:
        for y in targets:
            z = (y-o)%width
            cuts.add(z)
            cuts.add(z+1)
    cuts = sorted(cuts)
    return Support(width,[(x,y) for x,y in zip(cuts,cuts[1:])
                    if placed(fixed,moved,width,last,gap,x)])


class Support:
    def __init__(self,width,pieces):
        self.width = width
        self.left = []
        self.end = []
        self.mass = [0]
        for x,y in pieces:
            assert 0<=x<y<=width
            if self.end and self.end[-1]==x:
                self.end[-1] = y
                self.mass[-1] += y-x
            else:
                assert not self.end or self.end[-1]<x
                self.left.append(x)
                self.end.append(y)
                self.mass.append(self.mass[-1]+y-x)
        assert self.mass[-1] and self.left[0]==0
        self.total = self.mass[-1]

    def count(self,t):
        """Oriented count below t, periodically extended to all integers."""
        q,z = divmod(t,self.width)
        i = bisect_right(self.left,z)-1
        return q*self.total+self.mass[i]+min(z,self.end[i])-self.left[i]

    def pairs(self,moved,a,b):
        """Total count landing in (a,b], across all admissible shifts."""
        i,j = max(0,a+1),min(self.width,b+1)
        if i>=j:
            return 0
        return sum(self.count(j-o)-self.count(i-o) for o in moved)
