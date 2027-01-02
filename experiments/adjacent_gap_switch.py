"""Find and verify counterexamples when each bout may change its switch count.

The search is heuristic. The final checks on each complete string are exact.
See adjacent-gap-sensitivity.md. No raw or reassigned labels need publication.
"""
from bisect import bisect_left
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def reader():
    name = Path(__file__).with_name('adjacent_gap_bounds.py')
    digest = 'b3b053b98fc561a6ef294447d653d06c415fbb2081f536bdb04075320d5c5761'
    if not __debug__ or name.is_symlink() or sha256(name.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check reader and flags')
    return SimpleNamespace(**runpy.run_path(str(name)))


r = reader()


def candidates(b,prices,width=64):
    """Retain the least same-gap sum found at each attained repeat count."""
    n = len(b)
    starts = [x.t for x in b]
    gaps = [0]+[y-x for x,y in pairwise(starts)]
    release = [bisect_left(starts,x.end,i+1) for i,x in enumerate(b)]
    actual = bytes(x.role for x in b)
    counts = Counter(actual)
    names = sorted(counts,key=counts.get,reverse=True)
    full = tuple(counts[z] for z in names)
    d = len(names)
    best = {}

    def add(seq):
        paid = [gaps[j] for j in range(1,n) if seq[j]==seq[j-1] and gaps[j]]
        v = (sum(paid),seq)
        if len(paid) not in best or v<best[len(paid)]:
            best[len(paid)] = v

    add(actual)
    if d==1 or r.collision(b):
        return best
    for price in prices:
        # Project the remaining cost with just the most frequent label fixed.
        # With two labels both are enforced. With more, allow any other-label
        # switch, and allow a repeat if the preceding mark has finished.
        @cache
        def tail(i,left,prev,main_free,other_free):
            if i==n:
                return 0
            value = 10**20
            if left and i>=main_free:
                cost = gaps[i]-price if prev and gaps[i] else 0
                value = cost+tail(i+1,left-1,True,release[i],max(i+1,other_free))
            if left<n-i and (d>2 or i>=other_free):
                cost = 0
                if not prev and gaps[i] and i>=other_free:
                    cost = gaps[i]-price if d==2 else min(0,gaps[i]-price)
                value = min(value,cost+tail(i+1,left,False,max(i+1,main_free),release[i]))
            return value

        # Track the exact remaining counts and availability of every role.
        # The projection orders partial strings. Discarding some can miss solutions.
        layer = {(full,(0,)*d,-1):(0,b'')}
        for i in range(n):
            new = {}
            for (left,free,last),(paid,path) in layer.items():
                for j,rem in enumerate(left):
                    if not rem or free[j]>i:
                        continue
                    supply = left[:j]+(rem-1,)+left[j+1:]
                    ready = tuple(max(i+1,release[i] if z==j else f) for z,f in enumerate(free))
                    state = (supply,ready,j)
                    cost = gaps[i]-price if j==last and gaps[i] else 0
                    data = (paid+cost,path+bytes([names[j]]))
                    if state not in new or data<new[state]:
                        new[state] = data

            def project(item):
                (left,free,last),(paid,_) = item
                other = free[1] if d==2 else (free[last] if last else i+1)
                return paid+tail(i+1,left[0],last==0,free[0],other)

            layer = dict(sorted(new.items(),key=project)[:width])
        for _,path in layer.values():
            add(path)
        tail.cache_clear()
    return best


def witnesses(bouts):
    """Return both assignments in reader order, one byte per local role."""
    gaps = [e.gap for e in r.transitions(bouts)]
    n,total = len(gaps),sum(gaps)
    # The first price targets the sign. The higher one encourages more repeats.
    prices = (total//n,36*r.UNIT//10)
    pools = [candidates(b,prices) for b in bouts]
    free = [min((n*v-total*s,q) for s,(v,q) in p.items())[1] for p in pools]
    # Minimum sum at 1,379 repeats over the retained candidates only.
    states = {0:(0,())}
    for p in pools:
        after = {}
        for m,(cost,seq) in states.items():
            for s,(v,q) in p.items():
                if m+s<=1379 and (m+s not in after or cost+v<after[m+s][0]):
                    after[m+s] = cost+v,seq+(q,)
        states = after
    return free,states[1379][1]


def verify(bouts,strings,pooled):
    # Score the actual labels directly. Check every possible collision without
    # using the release indices, the search states or the reader's overlap rule.
    sums = [[0,0],[0,0]]
    locked = []
    moved = []
    for bout,seq in zip(bouts,strings,strict=True):
        orig = [x.role for x in bout]
        assert Counter(seq)==Counter(orig)
        incompatible = [(i,j) for i,j in combinations(range(len(bout)),2)
                        if bout[j].t<bout[i].end]
        exception = any(orig[i]==orig[j] for i,j in incompatible)
        if exception:
            assert list(seq)==orig
            locked.append(bout[0].i)
        else:
            assert all(seq[i]!=seq[j] for i,j in incompatible)
        change = 0
        for j in range(1,len(seq)):
            lag = bout[j].t-bout[j-1].t
            assert 0<=lag<=30*r.UNIT
            if lag:
                same = seq[j]==seq[j-1]
                change += same-(orig[j]==orig[j-1])
                for bucket in sums[:1 if exception else 2]:
                    bucket[0] += same
                    bucket[1] += same*lag
        moved.append(change)
    assert locked==[3508]
    print('bouts changing S, S added, S removed',sum(v!=0 for v in moved),
          sum(max(v,0) for v in moved),sum(max(-v,0) for v in moved))
    print('concatenated roles SHA256',sha256(b''.join(strings)).hexdigest())
    for i,(s,a) in enumerate(sums):
        selected = [b for b in bouts if not i or b[0].i not in locked]
        all_lags = [y.t-x.t for b in selected for x,y in pairwise(b) if y.t>x.t]
        d,z = len(all_lags)-s,sum(all_lags)-a
        assert min(s,d,a,z)>0 and a*d<s*z
        if pooled:
            assert (s,d)==((1368,2216) if i else (1379,2225))
        print('omitting conflict' if i else 'all','S D ticks(S) ticks(D) R',s,d,a,z,f'{a*d/(s*z):.10f}')


if __name__=='__main__':
    data = r.read(Path(sys.argv[1]))
    for fixed,assignment in enumerate(witnesses(data)):
        print('pooled switches fixed' if fixed else 'pooled switches free')
        verify(data,assignment,fixed)
