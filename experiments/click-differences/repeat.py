"""Separate integer-clock and pairwise-moment check of the primary analysis.

Usage: python -I repeat.py RETAGGED PAIRS
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import lcm
from pathlib import Path
import csv
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import registry


SUFFIXES, GUARDS = registry.rules()


def load(path,digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as f:
        return {i:r for i,r in enumerate(csv.DictReader(f),2)}


def nearest(t,scale):
    n,ticks = divmod(t,scale)
    return n + int(2*ticks>scale or (2*ticks==scale and n%2))


def clock(raw, index):
    suffix = SUFFIXES[index]
    data = [(Decimal(r['TsTo']),j,r['Tag'].strip()[-1]) for j,r in raw.items()
            if r['Tag'].strip()[-4:] in (suffix+'a',suffix+'b')]
    scale = 10**max([2]+[-t.as_tuple().exponent for t,_,_ in data])
    samples = sorted((int(t*scale),j,side) for t,j,side in data)
    def usable(t, side):
        window = GUARDS.get(suffix+side)
        return not window or not window[0]*scale <= t <= window[1]*scale
    anchors = [(t,j) for t,j,side in samples if side=='a' and usable(t,side)]
    followers = [(t,j) for t,j,side in samples if side=='b' and usable(t,side)]
    cut = GUARDS.get(suffix+'a')
    candidates = {q:set() for q in (-30,0,30)}
    for part in (0,1):
        segment = [(t,j) for t,j in anchors if int(cut is not None and t>cut[1]*scale)==part]
        bins = Counter(nearest(b-a,scale) for a,_ in segment for b,_ in followers)
        if not bins:
            continue
        ranked = sorted(bins, key=bins.get, reverse=True)
        if bins[ranked[0]] < 5 or (len(ranked)>1 and bins[ranked[0]]==bins[ranked[1]]):
            continue
        diffs = sorted(b-a for a,_ in segment for b,_ in followers
                       if nearest(b-a,scale)==ranked[0])
        mid = len(diffs)//2
        twice = diffs[mid]+diffs[(len(diffs)-1)//2]
        starts = [4*b for b,_ in followers]
        for q,pairs in candidates.items():
            for a,i in segment:
                expected = 4*(a+q*scale)+2*twice
                start = bisect_left(starts,expected-scale)
                end = bisect_right(starts,expected+scale)
                pairs.update((i,j) for _,j in followers[start:end])
    output = {}
    for q,pairs in candidates.items():
        by_a,by_b = Counter(i for i,_ in pairs),Counter(j for _,j in pairs)
        output[q] = sorted((i,j) for i,j in pairs if by_a[i]==by_b[j]==1)
    return output


def clicks(r,n):
    if Decimal(r['nClicks'])!=n:
        return None
    t = [F(0)]
    for j in range(1,n):
        gap = F(r['ICI'+str(j)])*1000
        if gap <= 0:
            return None
        t.append(t[-1]+gap)
    return t


def third(sequence):
    return [d-3*c+3*b-a for a,b,c,d in zip(sequence,sequence[1:],sequence[2:],sequence[3:])]


def collect(raw,links):
    dates = []
    for h in range(3):
        pairs = clock(raw,h)
        print('date', h+1, 'links at -30 0 30',*[len(ids) for ids in pairs.values()])
        selected = [[],[],[]]
        for n in (5,6,7):
            counts = []
            for shift,match in pairs.items():
                total = 0
                for a,b in match:
                    x,y = clicks(raw[a],n),clicks(raw[b],n)
                    if x is None or y is None:
                        continue
                    total += 1
                    if n==5 and not shift:
                        pair = tuple(t-u for t,u in zip(third(x),third(y)))
                        selected[0].append(pair)
                        if (min(a,b),max(a,b)) in links:
                            selected[1].append(pair)
                        if x!=y and all(u-t>=15 for z in (x,y) for t,u in zip(z,z[1:])):
                            selected[2].append(pair)
                counts.append(total)
            print('size', n, 'usable', *counts)
        dates.append(selected)
    return list(zip(*dates))


def pair_cov(calls):
    """Sum pair differences. Remove the star of each omitted observation."""
    n = len(calls)
    scale = 1
    for p,q in calls:
        scale = lcm(scale,p.denominator,q.denominator)
    x = [(int(p*scale),int(q*scale)) for p,q in calls]
    stars = [[0,0,0] for _ in calls]
    for i,j in combinations(range(n),2):
        a,b = x[i][0]-x[j][0],x[i][1]-x[j][1]
        z = (a*a,b*b,-a*b)
        for k in (i,j):
            stars[k]=[value+part for value,part in zip(stars[k],z)]
    sums = [sum(col)//2 for col in zip(*stars)]
    primary = tuple(F(value,n*(n-1)*scale**2) for value in sums)
    deleted = [tuple(F(value-part,(n-1)*(n-2)*scale**2) for value,part in zip(sums,star))
               for star in stars]
    return [primary]+deleted


def scalar(v,w,r):
    # Independent ray decomposition. Fix central mass z, then the
    # non-central adjacent rows have a fixed sum and separate upper bounds.
    low = max(0,(10*r-3*(v+w))/36)
    high = min(r/9, (v-r/3)/6,(w-r/3)/6)
    if low<=high:
        for z in (low,high,(low+high)/2):
            s = r/3-3*z
            x = min(s,(v-9*z-s)/8)
            y = s-x
            left,right = v-9*x-9*z-y,w-x-9*z-9*y
            assert min(x,y,z,left,right)>=0 and 3*x+9*z+3*y==r
    if low>0 and v+w>2*r:
        k = (v+w+2*r)/(v+w-2*r)
        a,b = k-4,k-1
        # Equal signed correlations after orienting by the sum contrast.
        lam = ((k-1)*a*a+(k-4)*b*b)/(2*k*(a+b)**2)
        rho = lam/(1-lam)
        assert rho == (k-1)*(k-4)/(3*k*k-5*k-4)
        assert 0<rho<F(1,3)
        p = (1+rho)*2*(a*a+b*b)-4*rho*(a+b)**2
        q = (1+rho)*2*(a*a+4*b*b)
        assert q == k*p
        return float(low),float(high),float(rho)
    return float(low),float(high),0.


def mix(u,v,w):
    return tuple((2*a+b+c)/4 for a,b,c in zip(u,v,w))


def arrays(path,library):
    raw = load(path,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = load(library,'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = {tuple(sorted((int(r['line']),int(r['other_line']))))
             for r in pairs.values() if r['table']=='S19A'}
    return collect(raw,links)


def panel(table):
    a,b,c = [pair_cov(rows)[0] for rows in table]
    return a,b,c,mix(b,c,c),mix(a,b,c)


def all_deletions(choices):
    """Enumerate the complete date product with a shared integer scale."""
    def tests(x):
        v,w,r = x
        score = 10*r-3*v-3*w
        caps = (4*r,6*v-2*r,6*w-2*r)
        return (score,*caps,*(c-score for c in caps))

    scale = lcm(*(v.denominator for d in choices for row in d for v in row))
    packed = [[tuple(int(scale*y) for y in tests(x)) for x in d] for d in choices]
    for label,series,weight in (
        ('encounter 1',packed[0],1),
        ('encounter 2',([b+c for b,c in zip(x,y)] for x,y in product(*packed[1:])),2),
        ('pooled',([2*a+b+c for a,b,c in zip(x,y,z)]
                   for x,y,z in product(*packed)),4)):
        worst = [None]*7
        count = 0
        for values in series:
            count += 1
            for i,z in enumerate(values):
                if worst[i] is None or z < worst[i]:
                    worst[i] = z
        unit = 36*scale*weight
        print(label,'combinations',count,*(f'{z/unit:+.8f}' for z in worst))


if __name__ == '__main__':
    data = arrays(*map(Path,sys.argv[1:]))
    for sample in data:
        print('selection sizes', *map(len,sample))
        for values in panel(sample):
            print('v w r L H rho (0 if unneeded)',*(f'{float(x):+.8f}' for x in
                  (*values,*scalar(*values))))
    choices = [pair_cov(rows) for rows in data[0]]
    all_deletions(choices)
    def numerator(x):
        return 10*x[2]-3*x[0]-3*x[1]
    worst = mix(*(min(z,key=numerator) for z in choices))
    print('pooled worst before clipping', f'{float(numerator(worst)/36):+.8f}')
