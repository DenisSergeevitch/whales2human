"""Direct range formula with at most five slopes. Python standard library."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from travel import M, MS, problem


def optimize(intercepts, start):
    """Minimum height of the upper envelope on [start,infinity)."""
    up = [(s,c) for s,c in intercepts.items() if s > 0]
    down = [(s,c) for s,c in intercepts.items() if s < 0]
    value = max([intercepts[0]] + [c+s*start for s,c in up] +
                [Q(s*e-k*c,s-k) for s,c in up for k,e in down])
    time = max([start]+[Q(value-c,s) for s,c in down])
    assert max(s*time+c for s,c in intercepts.items()) == value
    return value,time


def envelope(data, reaction, inner, audit=None):
    """Bound the exact expression. Only evaluate after checking consistency.
    inner=True increases the needed radius. It need not preserve a metric.
    """
    small, large = (data.lower,data.upper) if inner else (data.upper,data.lower)
    lo, hi = zip(*data.bounds)
    x, y = data.a, data.b

    def cap(group,i):
        return min(hi[k]+small[i][k] for k in group)

    def within(group,loss):
        return max(large[i][k]+loss[i]+loss[k] for i in group for k in group)

    if reaction is None:
        def alone(group):
            p = max(lo[i] for i in group)
            return within(group,{i:max(0,p-cap(group,i)) for i in group})
        return Q(max(alone(x),alone(y)),2)

    r = reaction
    peak = max(lo[i] for i in x)
    alpha = {i:min(cap(x,i),cap(y,i)-r) for i in x}
    beta = {j:cap(y,j) for j in y}
    gamma = {j:cap(x,j) for j in y}
    assert all(alpha[i]>=lo[i] for i in x) and all(beta[j]>=lo[j] for j in y)
    start = max(r,max(lo[j]-peak for j in y),
                max(Q(lo[j]+r-gamma[j],2) for j in y))
    p = {i:max(0,peak-alpha[i]) for i in x}
    q = {j:((0,0),(1,peak-beta[j]),(-1,peak+r-gamma[j])) for j in y}
    lines = {0:within(x,p)}

    def add(s,b):
        lines[s] = max(b,lines.get(s,b))

    for j in y:
        for s,b in q[j]:
            for i in x:
                add(s-1,large[i][j]+p[i]+b+r)
            for k in y:
                for t,c in q[k]:
                    add(s+t,large[j][k]+b+c)
    assert set(lines) == set(range(-2,3))
    twice,gap = optimize(lines,start)
    radius = Q(twice,2)
    if audit:
        assert data.upper == data.lower
        u = peak-radius
        lengths = [radius-p[i] for i in x]+[
            radius-max(s*gap+b for s,b in q[j]) for j in y]
        audit(data,u,u+gap,lengths,gap-r)
    return radius


def minimum(data, reaction=0):
    """Return rigorous lower and upper bounds in distance units, or None."""
    limit = data.ceiling()
    if limit is None or (reaction is not None and limit.value < reaction):
        return None
    low = envelope(data,reaction,False)
    high = envelope(data,reaction,True)
    assert 0 <= low <= high
    return low, high


def main():
    import argparse
    from run import load, DELAYS
    from program import solve
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source','old','tracks'):
        parser.add_argument(key,type=Path)
    panel = [problem(times,pos,MS) for _,times,pos,_,flags in load(parser.parse_args())
             if flags[3]]
    print('caps in metres 1000 5000. For each, yes no unknown.')
    for delay in (None,*DELAYS):
        reaction = None if delay is None else delay*MS
        results = []
        for data in panel:
            value = minimum(data,reaction)
            if value is not None:
                low,high = value
                a,b = solve(data,'free' if delay is None else 'reply',
                            reaction or 0)
                assert a <= high and low <= b
                results.append(value)
        def counts(cap):
            n = sum(b<=cap*M for a,b in results)
            miss = sum(a>cap*M for a,b in results)+len(panel)-len(results)
            return n,miss,len(panel)-n-miss
        gap = max(b-a for a,b in results)
        print('delay',delay if delay is not None else 'free',
              'finite',len(results),'caps',*counts(1000),*counts(5000),
              'widest_interval_ticks',gap)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
