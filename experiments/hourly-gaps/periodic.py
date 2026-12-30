"""Could interruptions recur at a common phase? All values use integer ticks.

Periods are continuous. The outer test rejects a period cell only if every
possible center violates one or more *different* occurrences. Positive
examples are checked at individual periods with independent occurrence
jitter. Open exclusions preserve exact endpoint contacts.
"""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from decimal import Decimal

SEC = 10**18
MS = SEC//1000


def ticks(text):
    if isinstance(text,float):
        raise TypeError("Use decimal strings, not binary floats")
    n,d = Decimal(text).as_integer_ratio()
    num,rem = divmod(n*SEC,d)
    if rem:
        raise ValueError("Timestamp finer than the selected time grid")
    return num


@dataclass(frozen=True)
class Schedule:
    period: int = 3600*SEC
    variation: int = 180*MS
    step: int = 10*MS
    half: int = 5*SEC
    jitter: int = SEC
    error: int = MS
    false: int = 1

    def __post_init__(self):
        assert self.half > self.error >= 0 and self.jitter >= 0
        assert self.period-self.variation > 2*(self.half+self.jitter)
        assert self.false >= 0 and self.variation >= 0
        assert self.step > 0 and not self.step % 2 and not 2*self.variation % self.step

    def cells(self):
        if self.variation == 0:
            yield self.period, 0
        else:
            for low in range(self.period-self.variation, self.period+self.variation, self.step):
                yield low+self.step//2, self.step//2

    def support(self, center, span, guard=None):
        # Freeze this list for the full family. Check before trimming marks.
        a,b = center
        first,last = span
        v = self.half+self.jitter
        n = max(abs(first-b),abs(last-a))//(self.period-self.variation)+2
        ks = []
        for k in range(-n,n+1):
            z = k*self.period
            pad = v + abs(k)*self.variation
            l,r = a+z-pad, b+z+pad
            if l < first+self.error or r > last-self.error:
                continue
            if guard and l <= guard[1] and r >= guard[0]:
                continue
            ks.append(k)
        return ks


def union_open(ranges):
    """Merge in sorted order. (a,b) and (b,c) leave b admissible."""
    out = []
    for a,b in ranges:
        if a >= b:
            continue
        if out and a < out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a,b))
    return out


def free(interval, blocked):
    """Subtract a sorted union of open intervals from a closed interval."""
    left, right = interval
    good = []
    for a,b in blocked:
        if b <= left:
            continue
        if a > right:
            break
        if left <= a:
            good.append((left,a))
        left = max(left,b)
        if left > right:
            return good
    if left <= right:
        good.append((left,right))
    return good


def intersect(first, second):
    i = j = 0
    out = []
    while i < len(first) and j < len(second):
        a,b = first[i]
        c,d = second[j]
        if max(a,c) <= min(b,d):
            out.append((max(a,c),min(b,d)))
        if b < d:
            i += 1
        else:
            j += 1
    return out


def merge_closed(first, second):
    out = []
    for a,b in sorted(first+second):
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0],max(b,out[-1][1])
        else:
            out.append((a,b))
    return out


def blocked(times, center, delta, radius, count, margin=0):
    """Open forbidden centers from groups of count+1 ordered marks.

    For an exact witness only, a nominal center can move by margin.
    First merge the bans on actual centers, then shrink each connected ban.
    """
    if radius <= 0:
        return []
    i = bisect_left(times,center[0]+delta-radius-margin)
    j = bisect_right(times,center[1]+delta+radius+margin)
    bans = union_open((times[p+count]-delta-radius,times[p]-delta+radius)
                      for p in range(i,j-count))
    return [(a+margin,b-margin) for a,b in bans if a+margin < b-margin]


def survivors(times, center, ks, model, period, half_step=0, exact=False):
    """Compute closed sets of nominal centers allowing zero or one failed cycle."""
    best = one = [center]
    for k in ks:
        radius = model.half-model.error
        if not exact:
            radius -= model.jitter + abs(k)*half_step
        bans = blocked(times,center,k*period,radius,model.false,model.jitter if exact else 0)
        ok = free(center,bans)
        one = merge_closed(best,intersect(one,ok))
        best = intersect(best,ok)
        if not one:
            break
    return best,one


def screen(times,center,ks,model):
    """Return one closed set per surviving period cell, plus the one-loss stress."""
    result = [[],[]]
    for p,b in model.cells():
        for records,values in zip(result,survivors(times,center,ks,model,p,b)):
            if values:
                records.append((p,b,values))
    return result


def middle(left,right):
    """Prefer a simple millisecond witness when it lies inside the closed range."""
    m = (left+right)//2
    rounded = ((m+MS//2)//MS)*MS
    return rounded if left<=rounded<=right else m


def verify_center(times, planned, model):
    """Return an explicit admissible jitter in ticks or None."""
    margin = model.half-model.error
    allowed = (-model.jitter, model.jitter)
    options = free(allowed,blocked(times,allowed,planned,margin,model.false))
    if not options:
        return None
    d = 0 if any(a<=0<=b for a,b in options) else middle(*options[0])
    count = bisect_left(times,planned+d+margin)-bisect_right(times,planned+d-margin)
    assert count <= model.false
    return d


def witness(times,center,ks,model,cells,losses=0):
    """Only a directly checked example establishes compatibility."""
    done = set()
    for p,b,parts in cells:
        for v in (p,p-b,p+b):
            if v in done:
                continue
            done.add(v)
            choices = survivors(times,center,ks,model,v,exact=True)[losses]
            if not choices:
                continue
            left,right = choices[0]
            c = middle(left,right)
            offsets = {k:verify_center(times,c+k*v,model) for k in ks}
            assert sum(t is None for t in offsets.values()) <= losses
            return c,v,offsets
    return None


def inner_marks(times):
    """Drop the first and last mark from each eligible consecutive train."""
    first = 0
    out = []
    for stop in range(1,len(times)+1):
        if stop == len(times) or not SEC//5 < times[stop]-times[stop-1] < 3*SEC:
            if stop-first >= 9:
                out.extend(times[first+1:stop-1])
            first = stop
    return out
