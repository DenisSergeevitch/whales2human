"""A lower bound from one named role, certified by complete role witnesses."""
from array import array
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('adjacent_gap_solver.py')
    digest = '2045cffb125722e4c1a3571e640353277afc3667ff8b7dfdea7c457cf3bd24b8'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check solver and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


solver = reader()
r = solver.r
INF = 10**16


def tighten(b,disjoint,sign):
    n = len(b)
    t = [c.t for c in b]
    g = [0]+[v-u for u,v in zip(t,t[1:])]
    release = [bisect_left(t,c.end,j+1) if disjoint else j+1 for j,c in enumerate(b)]
    k = sum(e.same for e in r.transitions([b]))
    supply = Counter(c.role for c in b)
    names = [name for name,count in supply.most_common()]
    m = supply[names[0]]
    width = k+1
    cache = {}
    room = [sum(g[j]>0 and release[j-1]<=j for j in range(max(1,i),n))
            for i in range(n+1)]

    def bound(i,left,need,prev,until):
        # prev denotes a dominant predecessor. until is its next available index.
        if left<0 or left>n-i or need<0 or need>room[i]:
            return INF
        if i==n:
            return 0
        # Indexed buffers keep the largest exact relaxation small.
        key = (i,prev,until)
        if key not in cache:
            cache[key] = array('q',[INF+1])*((min(n-i,m)+1)*width)
        arr = cache[key]
        idx = left*width+need
        if arr[idx]!=INF+1:
            return arr[idx]
        cost = INF
        if left>0 and until<=i:
            sc = int(prev and g[i]>0)
            tail = bound(i+1,left-1,need-sc,True,release[i])
            if tail<INF:
                cost = tail+sign*sc*g[i]
        if left<n-i:
            after = max(i+1,until)
            cost = min(cost,bound(i+1,left,need,False,after))
            if i and not prev and g[i] and release[i-1]<=i:
                tail = bound(i+1,left,need-1,False,after)
                if tail<INF:
                    cost = min(cost,tail+sign*g[i])
        arr[idx] = cost
        return cost

    outer = bound(0,m,k,False,0)
    assert outer<INF
    trace,seen = [],set()

    def recover(i,left,free,prev,need,paid):
        if i==n:
            assert need==0 and paid==outer and not any(left)
            return True
        key = (i,tuple(left),tuple(free),prev,need)
        if key in seen or len(seen)>=150000:
            return False
        seen.add(key)
        used = set()
        for j in sorted(range(len(names)),key=lambda k:-left[k]):
            if not left[j] or free[j]>i:
                continue
            sc = int(prev==j and g[i]>0)
            group = (j==0,left[j],sc)
            if group in used:
                continue
            used.add(group)
            price = paid+sign*sc*g[i]
            unlock = [max(i+1,v) for v in free]
            unlock[j] = release[i]
            if price+bound(i+1,left[0]-int(j==0),need-sc,j==0,unlock[0])!=outer:
                continue
            trace.append(names[j])
            left[j] -= 1
            if recover(i+1,left,unlock,j,need-sc,price):
                return True
            left[j] += 1
            trace.pop()
        return False

    found = recover(0,[supply[z] for z in names],[0]*len(names),-1,k,0)
    if found:
        assert solver.check(b,trace,disjoint)==sign*outer
    size = sum(len(v) for v in cache.values())
    cache.clear()
    print('tight',b[0].i,disjoint,sign,sign*outer,'attained',found,'cells',size,'states',len(seen),flush=True)
    return sign*outer,found


if __name__=='__main__':
    bouts = r.read(Path(sys.argv[1]))
    for line,disjoint,sign in [(778,False,1),(892,True,1),(892,True,-1),(892,False,1)]:
        b, = [v for v in bouts if v[0].i==line]
        tighten(b,disjoint,sign)
