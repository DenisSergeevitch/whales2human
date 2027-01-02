"""Independent check from the mixed-switches plan. No individual fits printed.

Use the S19A CSV and the encounter register. Python 3.12 and NumPy.
Integer grids cover every budget pair up to the two pure-error endpoints.
"""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np


DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
SCALE = 10**12
INF = 10**5


def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as h:
        yield from csv.DictReader(h)


def read(source, register):
    if sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('S19A version mismatch')
    data = defaultdict(list)
    for r in rows(source):
        data[r['Tag']].append((Decimal(r['TsTo']),r['REC'],r['Focal']))
    dates = defaultdict(list)
    for encounter in rows(register):
        first = next((v.split(':',1)[1] for v in encounter['views'].split()
                      if v.startswith('S19A:')), None)
        if first is None:
            continue
        tag, = [v for v in data if v.endswith(first)]
        group = dates[encounter['date']]
        picked = data[tag]
        times = Counter(t for t,_,_ in picked)
        block = []
        prev = None
        for t,rec,value in sorted(picked):
            valid = times[t]==1 and value and Decimal(value) in (0,1)
            if block and (not valid or t-prev[0]>10 or rec!=prev[1]):
                group.append(tuple(block))
                block = []
            if valid:
                block.append(int(Decimal(value)))
                prev = (t,rec)
        if block:
            group.append(tuple(block))
    assert len(dates)==14
    dates = sorted(dates.values(),key=lambda g: sum(map(len,g)),reverse=True)
    total = sum(dates,[])
    assert len(total)==221 and sum(map(len,total))==2888
    assert sum(changes(b) for b in total)==1278
    assert sum(map(len,dates[0])) > sum(map(len,dates[1]))
    return total,sum(dates[1:],[])


def changes(word):
    return sum(a!=b for a,b in zip(word,word[1:]))


def matrix(word):
    # For each (flipped zero count, flipped one count) retain minimum
    # change in number of switch edges at each possible end flag.
    n = len(word)
    shape = n-sum(word)+1,sum(word)+1
    same = np.full(shape, INF, dtype=np.int32)
    flipped = same.copy()
    same[0,0] = 0
    flipped[1-word[0],word[0]] = 0
    for old, bit in zip(word,word[1:]):
        toggle = 1 if old==bit else -1
        g = np.minimum(same,flipped+toggle)
        h = np.minimum(flipped,same+toggle)
        flipped.fill(INF)
        if bit:
            flipped[:,1:] = h[:,:-1]
        else:
            flipped[1:] = h[:-1]
        same = g
    return changes(word) + np.minimum(same,flipped)


def options(word,E,M):
    n = len(word)
    all_flips = matrix(word)
    assert all_flips.min() == 0
    total = n+np.arange(M+1, dtype=np.int64)
    result = np.full((min(n,E)+1,M+1), -(2**55), dtype=np.int64)
    for (f0,f1), edges in np.ndenumerate(all_flips):
        e = f0+f1
        if e > E:
            continue
        ones = sum(word)+f0-f1
        highest = np.maximum(np.maximum(ones,n-ones), (total+1)//2)
        value = (2*SCALE*highest*(total-highest))//total
        if edges:
            value -= SCALE*int(edges)
        else:
            assert ones in (0,n)
            value = np.maximum(0,value-SCALE)
        np.maximum(result[e],value,out=result[e])
    return np.maximum.accumulate(result,axis=0)


def undominated(v):
    keep = np.ones_like(v,dtype=bool)
    keep[1:] &= v[1:]>v[:-1]
    keep[:,1:] &= v[:,1:]>v[:,:-1]
    keep[0,0] = False
    return np.nonzero(keep)


def fold(choices, E, M):
    base = np.zeros((E+1,M+1),dtype=np.int64)
    cache = np.empty_like(base)
    for tile in choices:
        v = tile[:E+1,:M+1]
        new = base + v[0,0]
        for x,y in zip(*undominated(v)):
            sl = np.s_[x:, y:]
            np.add(base[:E+1-x,:M+1-y],v[x,y],out=cache[sl])
            np.maximum(cache[sl],new[sl],out=new[sl])
        base = new
    assert np.all(np.diff(base,axis=0)>=0) and np.all(np.diff(base,axis=1)>=0)
    return base


def boundary(row, count):
    # For B blocks, true maximum of the negative score lies in
    # [scaled/S, (scaled+B)/S). Require strict separation at every grid point.
    valid = np.flatnonzero(row>=0)
    assert len(valid) and np.all((row>=0)|(row+count<=0))
    return int(valid[0])


def report(words, name):
    n = sum(map(len,words))
    b = len(words)
    assert n <= 3000 and max(map(len,words))<=200
    choices = [options(word,len(word),300) for word in words]
    E = boundary(fold(choices,160,0)[:,0],b)
    M = boundary(fold(choices,0,300)[0],b)
    table = fold(choices,E,M)
    lower = [boundary(table[e],b) for e in range(E+1)]
    assert lower[0]==M and lower[-1]==0
    assert all(x>=y for x,y in zip(lower, lower[1:]))
    errors = [e*M+m*E-E*M for e,m in enumerate(lower)]
    first = errors.index(min(errors))
    print(name,n,b,'pure budgets',E,M,'first pair at largest gap',first,lower[first])
    print('M by E starting at zero',*lower)
    e = n//100
    for i,j in [(0,0),(e,n//20),(e,lower[e]-1),(e,lower[e])]:
        v = int(-table[i,j])
        print(i,j,'(lower,upper]',Decimal(v-b)/SCALE,Decimal(v)/SCALE)
    audit(list(enumerate(lower)),n,b)


@lru_cache(maxsize=250000)
def slot(y,m,d,cap):
    # q=1/d. Return an exact numerator and denominator for the slot miss bound.
    k,r=divmod(m,cap)
    num=((1000-y)*d**cap+y)**k
    if r:
        num*=((1000-y)*d**r+y)
    return num, 1000**(k+int(r>0))*d**m


def score(x,y,e,m,d,cap):
    a,b=slot(y,m,d,cap)
    return F(a*(1000-x)**e,b*1000**e)


def check(pairs,x,y,d,cap):
    for e,m in pairs:
        a,b=slot(y,m,d,cap)
        if 20*(1000-x)**e*a>1000**e*b:
            return False
    return True


def solve(pairs,n,b,d,cap):
    # Feasible y is a suffix. Its first value cannot increase as x increases.
    low=1001
    best=None
    for x in range(1001):
        while low and check(pairs,x,low-1,d,cap):
            low-=1
        if low<=1000:
            assert check(pairs,x,low,d,cap)
            if low:
                assert not check(pairs,x,low-1,d,cap)
            value=(n*x+(n+b)*low,x,low)
            if best is None or value<best:
                best=value
    return best


def maxrisk(pairs,x,y,d,cap):
    risk,e,m=max((score(x,y,e,m,d,cap),e,m) for e,m in pairs)
    return f'{float(risk):.10f}',e,m


def audit(pairs,n,b):
    ends = [pairs[0],pairs[-1]]
    print('denominator cap x y cost risk endpoint-x endpoint-y endpoint-risk')
    for d in (4,2,1):
        for label,cap in (('1',1),('3',3),('none',pairs[0][1])):
            slot.cache_clear()
            total = solve(pairs,n,b,d,cap)
            base = solve(ends,n,b,d,cap)
            if d==1:
                assert total is None and base is None
            else:
                print(d,label,*total[1:],Decimal(total[0])/1000,
                      maxrisk(pairs,*total[1:],d,cap)[0],
                      *base[1:],maxrisk(pairs,*base[1:],d,cap)[0])
    print('q=1 infeasible for all three caps')


if __name__ == '__main__':
    complete,reduced = read(Path(sys.argv[1]),Path(sys.argv[2]))
    report(complete,'complete')
    report(reduced,'largest day omitted')
