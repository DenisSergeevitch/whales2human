"""Exact flips and insertions, then a certified lower bound with deletions."""
from fractions import Fraction as Q
from itertools import pairwise, product
from math import ceil
import sys
import numpy as np
from independent import R, INF, changes, panel, solve
from examples import brute, groups


def expand(group):
    raw = []
    for i,(h,w) in enumerate(group):
        if i:
            raw.extend([None]*h)
        raw.extend(w)
    return raw


def trace(raw,e):
    # Minimum switches by last corrected role, exact flips and corrected ones.
    last = np.full((2,e+1,1),10000,dtype=np.int16)
    last[:,0,0]=0
    yield last
    for i,v in enumerate(raw):
        new = np.full((2,e+1,i+2),10000,dtype=np.int16)
        for x in (0,1):
            charge = int(v is not None and x!=v)
            cost = np.minimum(last[x],last[1-x]+1)
            new[x,charge:,x:x+i+1] = cost[:e+1-charge]
        last = new
        yield last


def bonus(n,max_free):
    # For q ones after compulsory labels, extra free labels move the
    # absolute imbalance toward zero. Parity is fixed by final size.
    f = np.arange(max_free+1,dtype=np.int64)
    t = n+f
    d = abs(2*np.arange(n+1,dtype=np.int64)[:,None]-n)
    final = np.maximum(d-f,t%2)
    assert (n+max_free)**2*R//2<2**63
    gain = (((t*t-final*final)//2)*R)//t
    gain[[0,-1]] = np.maximum(0,gain[[0,-1]]-R)
    return gain


def table(group,E,M):
    h = sum(k for k,_ in group[1:])
    raw = expand(group)
    n = len(raw)
    for state in trace(raw,min(E,n-h)):
        pass
    switches = state.min(axis=0).astype(np.int64)
    gain = bonus(n,M-h)
    scores = (R*switches[:,:,None]-gain).min(axis=1)
    return h,scores


def pareto(values):
    lower = np.minimum.accumulate(np.minimum.accumulate(values,axis=1),axis=0)
    useful = (values==lower)
    useful[1:] &= lower[1:]<lower[:-1]
    useful[:,1:] &= lower[:,1:]<lower[:,:-1]
    i,j = np.nonzero(useful)
    return [(int(e),int(m),int(values[e,m])) for e,m in zip(i,j)]


def certificate(group,e,m,target):
    # Reconstruct a word. Keep the aggregate score and counts only.
    raw = expand(group)
    n = len(raw)
    h = sum(k for k,_ in group[1:])
    f = m-h
    history = list(trace(raw,e))
    gain = bonus(n,f)[:,-1]
    candidates = history[-1][:,e,:].astype(np.int64)*R-gain
    x,q = map(int,np.unravel_index(candidates.argmin(),candidates.shape))
    assert candidates[x,q]==target
    label = []
    r = e
    for i in range(n,0,-1):
        label.append(x)
        charge = int(raw[i-1] is not None and raw[i-1]!=x)
        old = history[i-1][:,r-charge,q-x]
        assert history[i][x,r,q] == min(old[x],old[1-x]+1)
        r-=charge
        q-=x
        if old[x]>old[1-x]+1:
            x=1-x
    assert (r,q)==(0,0)
    label.reverse()
    assert sum(v!=x for v,x in zip(raw,label) if v is not None)==e
    ones = sum(label)
    add = min(f,max(0,(n+f)//2-ones))
    if ones in (0,n) and gain[ones]==0:
        add = int(ones>0)*f
    for role,number in ((0,f-add),(1,add)):
        i = label.index(role) if role in label else len(label)
        label[i:i]=[role]*number
    value = changes(label)-Q(2*sum(label)*label.count(0),len(label))
    assert ceil(value*R)==target
    return value


def optimum(blocks,E,M):
    # Use upper budgets in the prefix DP. Local candidates use exact budgets.
    prefix = [np.zeros((E+1,M+1),dtype=np.int64)]
    for end in range(1,len(blocks)+1):
        best = np.full_like(prefix[-1],INF)
        for start,h,group in segments(blocks,end,M):
            _,scores = table(group,E,M)
            for e,f,score in pareto(scores):
                m = h+f
                part = best[e:,m:]
                np.minimum(part,prefix[start][:E+1-e,:M+1-m]+score,out=part)
        assert np.all(best<=INF//2)
        prefix.append(best)
    last = prefix[-1]
    assert (last[1:]<=last[:-1]).all() and (last[:,1:]<=last[:,:-1]).all()

    def undo(end,e,m):
        for start,h,grp in segments(blocks,end,m):
            _,values = table(grp,e,m)
            for i,j,price in pareto(values):
                if price+prefix[start][e-i,m-j-h]==prefix[end][e,m]:
                    actual = certificate(grp,i,j+h,price)
                    return start,i,j+h,h,actual
        raise AssertionError('No matching segment')

    def recover(e,m):
        end = len(blocks)
        total = Q(0)
        counts = [0]*5
        while end:
            start,i,j,paid,val = undo(end,e,m)
            entries = (i,j,end-start-1,paid,int(i+j>0))
            counts = [a+b for a,b in zip(counts,entries)]
            e-=i
            m-=j
            total+=val
            end=start
        return total,counts
    return last,recover


def segments(blocks,end,m):
    h = 0
    for start in range(end-1,-1,-1):
        if start<end-1:
            k = blocks[start+1][0]
            if k is None:
                break
            h+=k
        if h>m:
            break
        yield start,h,blocks[start:end]


def report(blocks,E,M):
    print('Blocks',len(blocks),'row budget',E,'initial omission budget',M)
    last,recover = optimum(blocks,E,M)
    pure,_ = solve(blocks,M,'full')
    assert np.array_equal(last[0],pure)
    failures = np.flatnonzero(last[E]<=0)
    if not len(failures):
        return False
    first = int(failures[0])
    assert first and last[E,first-1]>len(blocks)
    # A restoration can add at most two switches. The shuffled
    # expectation cannot decrease when blocks are combined.
    bound = last[::-1,:]-2*R*np.arange(E+1,dtype=np.int64)[:,None]
    safe = np.flatnonzero(bound.min(axis=0)>len(blocks))
    print('First by flips',first,'protected including deletions',int(safe[-1]))
    for m in (first-1,first):
        val,counts = recover(E,m)
        assert 0<=last[E,m]-val*R<len(blocks)
        d = int(bound[:,m].argmin())
        print('  omissions',m, 'attained score %.10f'%val,
              'restoration bound %.10f'%(bound[d,m]/R),'d',d,
              'd>0 bound %.10f'%(bound[1:,m].min()/R),
              'edits misses joins paid changed-groups',*counts)
    return True


def synthetic():
    count = 0
    for n in range(1,5):
        for word in product((0,1),repeat=n):
            for costs in product((0,1,2),repeat=n-1):
                if sum(costs)>3:
                    continue
                want,num = brute(word,costs,3,'full',True)
                h,values=table(groups(word,costs),n,3)
                assert all(ceil(v*R)==values[e,m-h] for (e,m),v in want.items())
                count += num
    print('Local mixed allocations verified',count)

    def partition(trace):
        groups = []
        prev = None
        for t,x in trace:
            if prev is None or t-prev>10:
                groups.append([])
            groups[-1].append(x)
            prev = t
        return groups

    def total(groups):
        return sum(changes(g)-Q(2*g.count(0)*g.count(1),len(g)) for g in groups)

    total_cases = split = 0
    for n in range(1,5):
        for lengths in product((5,10,11,20),repeat=n-1):
            times = [sum(lengths[:i]) for i in range(n)]
            for bits in product((0,1),repeat=n):
                raw = list(zip(times,bits))
                baseline = partition(raw)
                for drop in product((0,1),repeat=n):
                    if not any(drop):
                        continue
                    kept = partition([x for x,taken in zip(raw,drop) if not taken])
                    assert total(baseline)-total(kept)<=2*sum(drop)
                    split += int(len(kept)>len(baseline))
                    total_cases += 1
    print('Deletion checks',total_cases,'including splits',split)
    assert split


if __name__=='__main__':
    synthetic()
    for data,E,M,stop in zip(panel(*sys.argv[1:]),(28,16),(135,77),(211,120)):
        if not report(data,E,M):
            assert report(data,E,stop)
