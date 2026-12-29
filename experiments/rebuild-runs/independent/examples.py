"""Exhaustive short repairs and exact local certificates. No observation inputs."""
from fractions import Fraction as Q
from itertools import combinations, pairwise, product
from math import ceil
from independent import R, changes, local


def groups(word,costs):
    group = [[None,word[:1]]]
    for charge,v in zip(costs,word[1:]):
        if charge:
            group.append([charge,(v,)])
        else:
            group[-1][1] += (v,)
    return group


def brute(word, costs, budget, mode, flips=False):
    """Enumerate all words and all embeddings of the recorded positions."""
    n = len(word)
    minimum = [1 if mode=='cheap' and c else c for c in costs]
    values = {}
    counter = 0
    for m in range(sum(minimum),budget+1):
        for kept in combinations(range(n+m),n):
            fills = [j-i-1 for i,j in pairwise(kept)]
            if any(f<c or (mode=='cap' and c and f!=1) for c,f in zip(minimum,fills)):
                continue
            for w in product((0,1),repeat=n+m):
                e = sum(w[i]!=v for i,v in zip(kept,word))
                if e and not flips:
                    continue
                score = sum(x!=y for x,y in pairwise(w))-Q(2*w.count(0)*w.count(1),n+m)
                values[e,m] = min(values.get((e,m),n+m),score)
                counter += 1
    return values, counter


def pure():
    for gap,cost in ((Q(10),0),(Q(10001,1000),1),(Q(20),1),(Q(20001,1000),2),(Q(30),2)):
        assert ceil(gap/10)-1==cost
    cases = totals = 0
    for n in range(1,5):
        for word in product((0,1),repeat=n):
            for costs in product((0,1,2),repeat=n-1):
                group = groups(word,costs)
                for mode in ('full','cap','cheap'):
                    if (mode=='cap' and max(costs,default=0)>1) or (mode!='cheap' and sum(costs)>4):
                        continue
                    want,num = brute(word,costs,4,mode)
                    h, score = local(group,mode,4)
                    assert all(ceil(v*R)==score[m-h] for (_,m),v in want.items())
                    assert len(want)==5-h
                    totals+=num
                    cases+=1
    print('Local pure groups and allocations verified', cases,totals)


def exact(group,mode,m):
    """Separate recurrence over cost of assigning labels to every occupied gap."""
    combined = tuple(v for _,w in group for v in w)
    # For each possible total of mandatory ones, directly evaluate the least
    # switch count. Track whether an extra zero or one can attach for free.
    available = {combined[0],combined[-1]}
    for _,w in group:
        if len(w)>1:
            available.update(w)
    if mode!='cap':
        available.update(combined)
    initial = sum(changes(w) for _,w in group)
    d = {(0,tuple(sorted(available))):initial}
    used = 0
    for (_,u),(h,v) in pairwise(group):
        h = 1 if mode=='cheap' else h
        used += h
        current = {}
        for (r,labels),count in d.items():
            for j in range(h+1):
                if u[-1]!=v[0]:
                    add = 1
                else:
                    add = 2*int(j!=u[-1]*h)
                new = set(labels)
                if mode!='cap':
                    if j<h:
                        new.add(0)
                    if j:
                        new.add(1)
                key = (r+j,tuple(sorted(new)))
                current[key] = min(current.get(key,len(combined)+m),count+add)
        d = current
    free = m-used
    assert free>=0
    value = len(combined)+m
    for (r,labels),count in d.items():
        for q in range(free+1):
            ones = sum(combined)+r+q
            lost = int((q>0 and 1 not in labels) or (q<free and 0 not in labels))
            s = count+lost-Q(2*ones*(len(combined)+m-ones),len(combined)+m)
            value = min(value,s)
    return value


if __name__=='__main__':
    pure()
