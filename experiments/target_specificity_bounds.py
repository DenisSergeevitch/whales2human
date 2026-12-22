"""Bounds on the number, and timing, of returns under an exact switch schedule."""
from bisect import bisect_left
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations,pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('target_specificity.py')
    digest = '4b58bf982760a37a47fd2e3f8a840b350f500ea9b6541e86300daaa58afbcec1'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check reader and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


r = reader()
INF = 10**17


def check(g,labels,mode,disjoint):
    # Test the uncompressed sequence directly without relying on search states.
    assert Counter(labels)==Counter(x.role for x in g)
    assert all((u==1)==(x.role==1) for u,x in zip(labels,g))
    for j in range(len(g)-1):
        a,b = g[j:j+2]
        if mode!='free':
            assert (labels[j]==labels[j+1])==(a.role==b.role)
        if mode=='pin' and min(a.role,b.role)>1:
            assert labels[j]==a.role and labels[j+1]==b.role
    if disjoint:
        for i,j in combinations(range(len(g)),2):
            assert labels[i]!=labels[j] or g[i].end<=g[j].time
    hit = [j for j in r.positions(g) if labels[j-1]==labels[j+1]]
    out = sum(g[j+1].time-g[j].time for j in hit)
    before = sum(g[j].time-g[j-1].time for j in hit)
    return len(hit),out,out-before


def solve(g,objective,sign,mode='full',disjoint=True,limit=150000,only=None):
    """Minimize sign times the selected score. Hold count fixed for timing."""
    original = tuple(x.role for x in g)
    actual = check(g,original,mode,disjoint)
    if only is not None:
        assert not objective and sign==1 and only in r.positions(g)
        actual = (int(original[only-1]==original[only+1]),)
    if objective and actual[0] in (0,len(r.positions(g))):
        return sign*actual[objective],sign*actual[objective],original,0
    positions = set(r.positions(g))
    nodes = []
    for j,x in enumerate(g):
        if x.role==1:
            continue
        if mode!='free' and j and g[j-1].role==x.role:
            nodes[-1].append(j)
        else:
            nodes.append([j])
    n = len(nodes)
    counts = Counter(k for k in original if k!=1)
    names = sorted(counts,key=counts.get,reverse=True)
    full = tuple(counts[k] for k in names)
    d = len(names)
    weights = [len(v) for v in nodes]
    suffix = [sum(weights[i:]) for i in range(n+1)]
    starts = [g[v[0]].time for v in nodes]
    until = [bisect_left(starts,g[v[-1]].end,j+1) if disjoint else j+1
             for j,v in enumerate(nodes)]
    fixed,ban,hit,cost = [],[],[],[]
    for i,seq in enumerate(nodes):
        touch = any(0<=a<len(g) and g[a].role!=1 for j in seq for a in (j-1,j+1))
        fixed.append(names.index(g[seq[0]].role) if mode=='pin' and touch else None)
        ban.append(bool(i and mode!='free' and nodes[i-1][-1]+1==seq[0]))
        j = seq[0]-1
        bridge = j in positions
        hit.append(bridge)
        if bridge:
            out = g[j+1].time-g[j].time
            before = g[j].time-g[j-1].time
            cost.append(sign*(int(only is None or j==only),out,out-before)[objective])
        else:
            cost.append(0)
    assert sum(hit)==len(positions)
    remaining = [sum(hit[i:]) for i in range(n+1)]
    goal = actual[0] if objective else 0
    # Lower bound. Keep the largest label's exact supply. Merge all others,
    # relaxing their equality and occupancy constraints unless only one remains.
    @cache
    def bound(i,left,prev,mainfree,need):
        if left<0 or left>suffix[i] or need<0 or need>remaining[i]:
            return INF
        if i==n:
            return 0
        best = INF
        if left>=weights[i] and mainfree<=i and fixed[i] in (0,None) and not (prev and ban[i]):
            same = hit[i] and prev
            v = bound(i+1,left-weights[i],True,until[i],need-int(objective and same))
            if v<INF:
                best = v+(cost[i] if same else 0)
        if left<=suffix[i+1] and fixed[i]!=0:
            may_repeat = i and not prev and not ban[i] and until[i-1]<=i
            force_other = i and not prev and d==2
            if (not force_other or may_repeat) and (not force_other or not hit[i]):
                best = min(best,bound(i+1,left,False,max(i+1,mainfree),need))
            if hit[i] and may_repeat:
                v = bound(i+1,left,False,max(i+1,mainfree),need-int(bool(objective)))
                if v<INF:
                    best = min(best,v+cost[i])
        return best

    lower = bound(0,full[0],False,0,goal)
    incumbent = sign*actual[objective]
    assert lower<=incumbent
    champion = original
    path = []
    seen = {}
    exhausted = False

    def search(i,left,free,last,need,total):
        nonlocal incumbent,champion,exhausted
        if i==n:
            assert not any(left) and not need and total<incumbent
            rec = list(original)
            for block,k in zip(nodes,path,strict=True):
                for j in block:
                    rec[j] = names[k]
            incumbent,champion = total,tuple(rec)
            return
        if mode=='pin':
            state = (i,left,free,last,need)
        else:
            # Non-dominant names with equal remaining count and release status
            # are interchangeable except for equality to the predecessor.
            previous = (left[last],free[last]) if last>=1 else last
            rest = tuple(sorted(zip(left[1:],free[1:])))
            state = (i,left[0],free[0],rest,previous,need)
        if seen.get(state,INF)<=total:
            return
        if len(seen)>=limit:
            exhausted = True
            return
        seen[state] = total
        options = []
        for j,k in enumerate(left):
            if k<weights[i] or free[j]>i or (j==last and ban[i]) or fixed[i] not in (None,j):
                continue
            same = hit[i] and j==last
            value = total+(cost[i] if same else 0)
            missing = need-int(objective and same)
            rest = left[:j]+(k-weights[i],)+left[j+1:]
            ready = tuple(max(i+1,until[i] if z==j else f) for z,f in enumerate(free))
            f = bound(i+1,rest[0],j==0,ready[0],missing)
            if f<INF and value+f<incumbent:
                options.append((value+f,-k,j,rest,ready,missing,value))
        for lo,_,j,rest,ready,missing,value in sorted(options):
            if lo>=incumbent or exhausted:
                break
            path.append(j)
            search(i+1,rest,ready,j,missing,value)
            path.pop()

    if lower<incumbent:
        search(0,full,(0,)*d,-1,goal,0)
    score = check(g,champion,mode,disjoint)
    if only is not None:
        assert incumbent==int(champion[only-1]==champion[only+1])
    else:
        assert score[objective]*sign==incumbent and (not objective or score[0]==goal)
    bound.cache_clear()
    return (lower if exhausted else incumbent),incumbent,champion,len(seen)


def brute(g):
    # Enumerate on raw outside slots. Keep every distinct string when the
    # multinomial is small. This check uses no run or occupancy compression.
    from math import factorial,prod
    labels = [x.role for x in g]
    places = [i for i,k in enumerate(labels) if k!=1]
    pool = Counter(labels[i] for i in places)
    if factorial(len(places))//prod(map(factorial,pool.values()))>50000:
        return
    original = tuple(labels)
    pos = r.positions(g)
    count = sum(labels[j-1]==labels[j+1] for j in pos)
    occ = [(i,j) for i,j in combinations(places,2) if g[i].end>g[j].time]
    neighbours = [(j,j+1) for j in places if j+1 in places]
    trials = {key:[] for key in goals()}
    forced = set(pos)

    def visit(i):
        if i<len(places):
            for k in pool:
                if pool[k]:
                    labels[places[i]] = k
                    pool[k] -= 1
                    visit(i+1)
                    pool[k] += 1
            return
        strict = all(labels[a]!=labels[b] for a,b in occ)
        schedule = all((labels[a]==labels[b])==(original[a]==original[b]) for a,b in neighbours)
        pinned = all(labels[a]==original[a] and labels[b]==original[b] for a,b in neighbours)
        winners = {j for j in pos if labels[j-1]==labels[j+1]}
        if strict and schedule:
            forced.intersection_update(winners)
        after = sum(g[j+1].time-g[j].time for j in winners)
        diff = sum(g[j+1].time+g[j-1].time-2*g[j].time for j in winners)
        for key in trials:
            obj,sign,mode,disjoint = key
            if (not disjoint or strict) and (mode=='free' or schedule) and (mode!='pin' or pinned):
                if not obj or len(winners)==count:
                    trials[key].append(sign*(len(winners),after,diff)[obj])

    visit(0)
    return {k:min(values) for k,values in trials.items()},len(forced)


def goals():
    for obj in range(3):
        for sign in (1,-1):
            yield obj,sign,'full',True
    for mode in ('full','free','pin'):
        for occ in (True,False):
            if mode!='full' or not occ:
                yield 0,1,mode,occ


def solve_group(g):
    values = {}
    for key in goals():
        lower,best,_,_ = solve(g,*key)
        if lower!=best:
            raise ValueError(f'Search incomplete on {g[0].row}, {key}, outer {lower}, feasible {best}')
        values[key] = best
    forced = 0
    for i in r.positions(g):
        lower,best,_,_ = solve(g,0,1,only=i)
        assert lower==best
        forced += best
    small = brute(g)
    if small:
        assert small==(values,forced)
    terms = [v*k[1] for k,v in values.items()]
    return g,forced,terms,bool(small)


def summary(label,rows):
    triples = r.cases([g for g,_,_,_ in rows])
    n,h,raw,_,direction = r.estimate(triples)
    isolated = sum(x[1] for x in rows)
    first,last,amin,amax,dmin,dmax,ignore,free,free0,pin,pin0 = map(sum,zip(*(x[2] for x in rows)))
    assert isolated<=first<=h<=last<=n
    assert free0<=free<=first<=pin<=h and ignore<=first and pin0<=pin
    out = sum(y.time-z.time for x,z,y in triples)
    diff = sum(y.time+x.time-2*z.time for x,z,y in triples)
    timing = [r.contrast(n,h,out,amax),raw,r.contrast(n,h,out,amin),
              r.contrast(n,h,diff,dmax),direction,r.contrast(n,h,diff,dmin)]
    if h and h<n:
        for i in (0,3):
            assert timing[i]-1e-8<=timing[i+1]<=timing[i+2]+1e-8
    print(label,n,isolated,first,h,last,ignore,free,free0,pin,pin0,
          ' '.join(f'{v:.7f}' for v in timing))


def main(groups):
    rows = [solve_group(g) for g in groups if g[0].row!=3508 and r.multiple(g) and r.positions(g)]
    print('groups, checked by enumeration',len(rows),sum(x[3] for x in rows))
    print('cases single-case minimum observed maximum no-overlap-rule free free0 pin pin0',
          'then outgoing and directional differences as minimum observed maximum')
    summary('pooled',rows)
    for row in rows:
        summary('bout '+str(row[0][0].row),[row])
    dates = sorted({g[0].date for g,_,_,_ in rows})
    for d in dates:
        summary('day '+d,[x for x in rows if x[0][0].date==d])
        summary('omit '+d,[x for x in rows if x[0][0].date!=d])


if __name__=='__main__':
    main(r.read(Path(sys.argv[1])))
