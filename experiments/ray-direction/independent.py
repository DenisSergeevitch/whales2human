"""Second certificate. Clip a convex polytope using exact homogeneous vertices."""
from collections import Counter
from itertools import combinations, product
from math import gcd
from pathlib import Path
import sys
import evaluate


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def primitive(row):
    d = gcd(*row) or 1
    return tuple(x//d for x in row)


def project(rows, stations, pivot, lo, hi):
    """Use h.(u,1)+b t >= 0. Distances are in quarter units."""
    h0 = stations[pivot][2]*4
    planes = [((0,0,0,0), 1), ((0,0,1,0), h0)]
    zero_range = True
    for j, lower, upper in rows:
        if j != pivot:
            v = tuple(4*(p-q) for p,q in zip(stations[j],stations[pivot]))
            sq = dot(v,v)
            a, b = max(0,lower*4-hi), upper*4-lo
            if a > b or a*a > sq:
                return [(0,0,0,-1)]
            zero_range &= b*b >= sq
            for x, sign in ((a,-1), (b,1)):
                h = tuple(2*sign*n for n in v+(x,))
                planes.append((h, sign*(x*x-sq)))
    if zero_range:
        return None
    cuts = [h for h,c in planes if c == 0]
    for h,c in planes:
        if c > 0:
            for g,d in planes:
                if d < 0:
                    cuts.append(primitive([c*y-d*x for x,y in zip(h,g)]))
    return list(dict.fromkeys(cuts))


def vertices(cuts):
    """Keep the incident plane set at each vertex of the clipped cube."""
    cube = {}
    labels = {}

    def marker(h):
        if not any(h[:3]):
            return 0
        # An inequality and its reverse define the same boundary plane.
        n = primitive(h)
        key = max(n,tuple(-v for v in n))
        return labels.setdefault(key, 1 << len(labels))

    for corner in product((-1,1), repeat=3):
        cube[corner+(1,)] = sum(marker(tuple(-s if j == i else 0 for j in range(3))+(1,))
                               for i,s in enumerate(corner))
    for cut in cuts:
        label = marker(cut)
        pos, neg, keep = [], [], {}
        for v, mask in cube.items():
            f = dot(cut,v)
            if f >= 0:
                keep[v] = mask if f else mask | label
            if f:
                (pos if f>0 else neg).append((v,mask,f))
        # Every old edge lies on at least two active planes. Extra chords
        # only add points in the convex set and cannot invalidate a bound.
        for u,mu,f in pos:
            for v,mv,g in neg:
                if (mu&mv).bit_count() >= 2:
                    p = primitive([f*y-g*x for x,y in zip(u,v)])
                    keep[p] = keep.get(p,0) | (mu&mv) | label
        cube = keep
        if not cube:
            break
    return list(cube)


def verdict(cuts):
    if cuts is None:
        return 'open'
    V = vertices(cuts)
    if not V:
        return 'empty'
    at = [dot(v[:3],v[:3])-v[3]**2 for v in V]
    if max(at) < 0:
        return 'inside'
    if min(at) <= 0 or all(h[3]>=0 for h in cuts):
        return 'open'
    # Test the orthogonal projection of the origin on each face.
    sides = [tuple(s if i == axis else 0 for i in range(3))+(1,)
             for axis in range(3) for s in (-1,1)]
    for h in cuts+sides:
        d = dot(h[:3],h[:3])
        if d and h[3]**2 <= d:
            foot = tuple(-n*h[3] for n in h[:3])+(d,)
            if all(dot(g,foot)>=0 for g in cuts):
                return 'open'
    # All vertices are outside the unit ball. Test the closest point of
    # every segment between vertices. This includes every edge.
    for u,v in combinations(V,2):
        a = tuple(x*v[3] for x in u[:3])
        e = tuple(y*u[3]-x for x,y in zip(a,v[:3]))
        num, den = -dot(a,e), dot(e,e)
        if 0 < num < den and (dot(a,a)-(u[3]*v[3])**2)*den <= num*num:
            return 'open'
    return 'outside'


def certify(stations, group):
    rows = sum((tuple(ray) for ray in group), ())
    top = min(r[2] for r in rows)
    checks = Counter()
    for i, start, _ in rows:
        if start <= top:
            for k in range(4):
                lo = (4-k)*start + k*top
                cuts = project(rows,stations,i,lo,lo+top-start)
                result = verdict(cuts)
                checks[result] += 1
                assert result != 'open'
    assert checks
    return checks


def audit(old, run):
    clocks, pairs = evaluate.load(old,run)
    for mode in ('published','wide'):
        totals = Counter()
        for (p,marks,_,nom,motion),_ in pairs:
            groups = []
            def retain(stations, group):
                groups.append((stations,group))
                return evaluate.direction(stations,group)
            result = evaluate.method(clocks,retain)(nom).solve(marks,motion,**clocks.SETTINGS[mode])
            if groups and result != 'open':
                totals['new'] += 1
                for stations,group in groups:
                    totals['assignments'] += 1
                    totals.update(certify(stations,group))
        print(mode, sorted(totals.items()), flush=True)


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
