"""Sharp type-composition envelopes for arbitrary pairs of three-state margins.

A group is (clean, exposed). Each arm is a triple of counts (unlisted,
listed other type, listed matching type). Equal weight per supported group.
"""
from fractions import Fraction as F
from itertools import product
from typing import NamedTuple


class Cell(NamedTuple):
    clean: tuple
    exposed: tuple

    @property
    def minimum(self):
        return max(F(), 1-self.clean[0]-self.exposed[0])

    @property
    def maximum(self):
        return 1-max(self.clean[0], self.exposed[0])

    def net(self, a, sign):
        # Largest signed difference in matching mass at intersection a.
        _, o0, m0 = self.clean if sign == 1 else self.exposed
        _, o1, m1 = self.exposed if sign == 1 else self.clean
        return min(a,m1)-max(F(),a-o0)

    def table(self, a, sign):
        """An attaining 3 by 3 table, rows clean. State order N, Oth, M."""
        if sign == -1:
            swap = Cell(self.exposed,self.clean).table(a,1)
            return tuple(zip(*swap))
        (n0,o0,m0),(n1,o1,m1) = self
        x,y = max(F(),a-o0),min(m1,a)
        same = min(x,y)
        grid = ((n0+n1+a-1, o1-a+y, m1-y),
                (o0-a+x, a-x-y+same, y-same),
                (m0-x, x-same, same))
        assert all(q >= 0 for row in grid for q in row)
        assert tuple(map(sum,grid)) == self.clean
        assert tuple(map(sum,zip(*grid))) == self.exposed
        return grid


def normalize(arm):
    if len(arm)!=3 or any(x<0 for x in arm) or not sum(arm):
        raise ValueError('Need three nonnegative masses and a positive total')
    return tuple(F(v)/sum(arm) for v in arm)


def prepare(rows):
    return [Cell(normalize(a),normalize(b)) for a,b in rows]


def frontier(cells, sign):
    """Maximize signed net mass at every total intersection by merging slopes."""
    if not cells or sign not in (-1,1):
        raise ValueError('Need supported groups and sign ±1')
    active = [c.minimum for c in cells]
    moves = []
    for i,c in enumerate(cells):
        cuts = sorted({c.minimum,c.maximum} |
                      {v for arm in c for v in arm[1:] if c.minimum<v<c.maximum})
        for a,b in zip(cuts,cuts[1:]):
            slope = (c.net(b,sign)-c.net(a,sign))/(b-a)
            moves.append((-slope,i,a,b))
    yield tuple(active)
    for _,i,a,b in sorted(moves):
        assert active[i]==a
        active[i] = b
        yield tuple(active)


def summarize(cells):
    """Extrema of D and first turnover allowing zero over all positive denominators."""
    if not cells:
        raise ValueError('No common support')
    n = len(cells)
    q = sum(2-c.clean[0]-c.exposed[0] for c in cells)
    out = {'Bmin': (q-2*sum(c.maximum for c in cells))/n,
           'Bmax': (q-2*sum(c.minimum for c in cells))/n,
           'undefined_possible': not any(c.minimum for c in cells)}
    limits = []
    for sign,what in [(-1,'low'),(1,'high')]:
        best = None
        latest = F()
        # Net numerator is piecewise linear. Its nonnegative region ends
        # at a breakpoint or an interpolated zero between adjacent ones.
        previous = None
        for levels in frontier(cells,sign):
            x = sum(levels)
            y = sum(c.net(a,sign) for c,a in zip(cells,levels))
            if x and (best is None or y/x >= best[0]):
                best = (y/x,levels)
            if y>=0:
                latest = x
            elif previous is not None and previous[1]>=0:
                u,v = previous
                latest = u+(x-u)*v/(v-y)
            previous = x,y
        if best is None:
            return out
        out[what] = sign*best[0]
        out['levels_'+what] = best[1]
        out['minB_'+what] = sign*y/x
        limits.append(latest)
    # If zero lies between the extrema, convex mixtures guarantee a
    # nonempty intersection of the two feasible x ranges.
    if out['low'] <= 0 <= out['high']:
        out['Bzero'] = (q-2*min(limits))/n
        assert out['Bmin']<=out['Bzero']<=out['Bmax']
    return out


def at_budget(cells, cap):
    """Sharp bounds with overall turnover no greater than cap (a fraction)."""
    if not cells or not 0 <= cap <= 1:
        raise ValueError('Need cells and a cap in [0,1]')
    required = (sum(2-c.clean[0]-c.exposed[0] for c in cells)-len(cells)*F(cap))/2
    if required>sum(c.maximum for c in cells):
        raise ValueError('Infeasible cap')
    if sum(c.maximum for c in cells)==0:
        raise ValueError('No common listings possible')
    result = []
    for sign in (-1,1):
        values = []
        last = None
        for levels in frontier(cells,sign):
            x = sum(levels)
            y = sum(c.net(a,sign) for c,a in zip(cells,levels))
            if x and x>=required:
                values.append(y/x)
                if last and last[0]<required<x:
                    u,v = last
                    values.append((v+(y-v)*(required-u)/(x-u))/required)
            last = x,y
        result.append(sign*max(values))
    return tuple(result)


def show(label, cells, witnesses=False):
    if not cells:
        print(label, 'unsupported')
        return
    info = summarize(cells)
    names = ['Bmin','Bmax','Bzero','minB_low','minB_high','low','high']
    print(label, *(f'{k}={float(info[k]):+.9f}' if k in info else k+'=NA' for k in names),
          'zero denominator possible',int(info['undefined_possible']))
    if witnesses and 'low' in info:
        for sign,what in [(-1,'low'),(1,'high')]:
            print('witness',what,'net ratio',info[what])
            tables = [c.table(a,sign) for c,a in zip(cells,info['levels_'+what])]
            top = sum(t[1][2]-t[2][1] for t in tables)
            den = sum(t[1][1]+t[2][2]+t[1][2]+t[2][1] for t in tables)
            assert top / den == info[what]
            for i,t in enumerate(tables):
                print(i+1,' / '.join(' '.join(map(str,row)) for row in t))


def selftest():
    complete = summarize(prepare([([0,3,1],[0,2,2])]))
    assert complete['low']==complete['high']==F(1,4) and 'Bzero' not in complete
    equal = summarize(prepare([([5,3,2],[5,2,3])]))
    assert equal['low']==-1 and equal['high']==1 and equal['Bzero']==F(1,5)
    assert 'low' not in summarize(prepare([([1,0,0],[0,0,1])]))
    print('full listing D=1/4, equal listing D=[-1,1] Bzero=1/5, empty intersection undefined')
    # Enumerate all two-group layouts with both margins of size 2 per arm.
    # Compare every fixed-intersection vertex and its exact sign boundary.
    from collections import defaultdict
    by_margin = defaultdict(set)
    for left,right in product(range(9),repeat=2):
        t = [left,right]
        m = tuple(tuple(sum(fn(e)==j for e in t) for j in range(3))
                  for fn in (lambda x:x//3,lambda x:x%3))
        by_margin[m].add((sum(v in (4,5,7,8) for v in t),t.count(5)-t.count(7)))
    for u,v in product(by_margin, repeat=2):
        r = summarize(prepare([u,v]))
        points = {(a+b,c+d) for a,c in by_margin[u] for b,d in by_margin[v]}
        scores = [F(y,x) for x,y in points if x]
        if not scores:
            assert 'low' not in r
            continue
        assert (min(scores),max(scores)) == (r['low'],r['high'])
        zero = [F(x) for x,y in points if y==0 and x]
        zero.extend(F(x*b-a*y,b-y) for x,y in points for a,b in points if y<0<b)
        assert at_budget(prepare([u,v]),r['Bmin']) == (r['minB_low'],r['minB_high'])
        assert at_budget(prepare([u,v]),r['Bmax']) == (r['low'],r['high'])
        if zero:
            a,b=at_budget(prepare([u,v]),r['Bzero'])
            assert a<=0<=b
            assert r['Bzero']==r['Bmin']+(max(x for x,_ in points)-max(zero))/2
        else:
            assert 'Bzero' not in r
    print(len(by_margin)**2,'two-group examples checked')


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('groups', nargs='*', help='six comma-separated counts per stratum')
    p.add_argument('--cap',type=F,help='maximum fraction changing listing status')
    args = p.parse_args()
    if not args.groups:
        selftest()
    else:
        groups = [list(map(int,s.split(','))) for s in args.groups]
        cells=prepare([(g[:3],g[3:]) for g in groups])
        show('custom',cells,True)
        if args.cap is not None:
            try:
                print('D under cap', *(str(r) for r in at_budget(cells,args.cap)))
            except ValueError as e:
                p.error(str(e))
