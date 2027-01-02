"""Independent exact-count check for rebuild-runs. Only aggregate outputs."""
import csv
from fractions import Fraction as Q
import hashlib
from itertools import chain, groupby, pairwise
from math import ceil
from pathlib import Path
import sys
import numpy as np


DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
R = 10**12
INF = 10**17


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def panel(path, register):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Check S19A version')
    rows = read(path)
    views = {}
    for entry in read(register):
        tokens = [s.split(':')[1] for s in entry['views'].split() if s.startswith('S19A:')]
        if tokens:
            assert entry['date'] not in views
            views[entry['date']] = 'sw'+tokens[0]
    dates = []
    for tag in views.values():
        trace = sorted((Q(r['TsTo']),r['REC'],r['Focal']) for r in rows if r['Tag']==tag)
        blocks = []
        prev = None
        for t, batch in groupby(trace, key=lambda a:a[0]):
            same = list(batch)
            _,rec,role = same[0]
            if len(same)!=1 or not role or Q(role) not in (0,1):
                prev = None
                continue
            if prev is None or rec!=prev[1]:
                blocks.append([None,[]])
            elif t-prev[0]>10:
                blocks.append([ceil((t-prev[0])/10)-1,[]])
            blocks[-1][1].append(int(Q(role)))
            prev = (t,rec)
        dates.append([(cost,tuple(word)) for cost,word in blocks])
    words = [w for day in dates for _,w in day]
    assert (len(dates),len(words),sum(map(len,words)),sum(map(changes,words)))==(14,221,2888,1278)
    largest = max(range(len(dates)),key=lambda i:sum(len(w) for _,w in dates[i]))
    return list(chain.from_iterable(dates)),list(chain.from_iterable(d for i,d in enumerate(dates) if i!=largest))


def changes(w):
    return sum(a!=b for a,b in pairwise(w))


def bridge_cost(same):
    """Least excess switches to convert m forced labels in equal-end gaps."""
    costs = [0]
    for j,length in enumerate(sorted(same,reverse=True),1):
        costs.extend([2*j]*length)
    return costs


def model(group, mode):
    first,*other = group
    word = first[1]
    compulsory = 0
    same = {0:[],1:[]}
    for size, w in other:
        n = 1 if mode=='cheap' else size
        compulsory += n
        if w[0]==word[-1]:
            same[w[0]].append(n)
        word += w
    slots = set(word)
    if mode=='cap':
        slots = {word[0],word[-1]}
        for _,w in group:
            if len(w)>1:
                slots.update(w)
    return word, compulsory, same, slots


def local(group,mode,budget,relax=False):
    """Upper rounded minimum for all budgets paying the compulsory bridges."""
    w, h, same, slots = model(group,mode)
    f = np.arange(budget-h+1,dtype=np.int64)
    t = len(w)+h+f
    k = np.arange(h+1,dtype=np.int64)[:,None]
    need_one,need_zero = sum(same[1]),sum(same[0])
    penalty = np.zeros_like(k)
    if not relax:
        fee1,fee0 = bridge_cost(same[1]),bridge_cost(same[0])
        for r in range(h+1):
            penalty[r,0] = fee1[max(0,need_one-r)]+fee0[max(0,need_zero-h+r)]
    ones = sum(w)+k
    def score(a):
        return (changes(w)+penalty)*R - ((2*a*(t-a))*R)//t
    unrestricted = np.clip(t//2,ones,ones+f)
    best = score(unrestricted)
    if len(slots)==1:
        # Without a spare position next to the opposite label, using it
        # freely requires an endpoint switch. An already converted
        # unlimited compulsory gap can take more of its new label.
        direct = score(ones+next(iter(slots))*f)
        extra = ((penalty==0) | (mode=='cap')).astype(np.int64)
        best = np.minimum(direct,best+R*extra)
    return h,best.min(axis=0)


def solve(blocks,limit,mode,relax=False):
    width = 2 if mode=='single' else 1
    dp = np.full((len(blocks)+1,width,limit+1),INF,dtype=np.int64)
    dp[0,:,:] = 0  # budget is an upper bound
    parents = np.zeros((len(blocks)+1,width,limit+1,2),dtype=np.int32)
    for end in range(1,len(blocks)+1):
        paid = 0
        for start in range(end-1,-1,-1):
            joins = end-1-start
            if joins:
                cost = blocks[start+1][0]
                if (cost is None or mode=='fixed' or (mode=='single' and joins>1)
                    or (mode=='cap' and cost>1)):
                    break
                paid += 1 if mode=='cheap' else cost
            if paid>limit:
                break
            h,values = local(blocks[start:end],mode,limit,relax)
            assert h==paid
            for state in range(width):
                prev = state-joins if mode=='single' else 0
                if prev<0:
                    continue
                work = dp[start,prev]
                table = np.lib.stride_tricks.sliding_window_view(
                    np.r_[np.full(limit,INF,dtype=np.int64),work],limit+1)[:,::-1]
                candidate = table[:,h:]+values
                arg = candidate.argmin(axis=1)
                best = candidate[np.arange(limit+1),arg]
                use = best<dp[end,state]
                dp[end,state,use] = best[use]
                parents[end,state,use,0]=start
                parents[end,state,use,1]=arg[use]+h
    result = dp[-1,-1]
    assert (result[1:]<=result[:-1]).all()

    def recover(budget):
        index,state = len(blocks),width-1
        groups = []
        while index:
            start,m = map(int,parents[index,state,budget])
            group = blocks[start:index]
            groups.append((group,m))
            if mode=='single':
                state -= len(group)-1
            index = start
            budget -= m
        return groups[::-1]
    return result,recover


def check(blocks,limit,bad):
    from examples import exact
    for mode in ('fixed','full','single','cheap','cap'):
        for relax in ([False] if mode=='fixed' else [False,True]):
            scores,readback = solve(blocks,limit,mode,relax)
            first = int(np.flatnonzero(scores<=0)[0])
            assert scores[first-1]>len(blocks)
            assert scores[first] < 0
            counts = readback(first)
            total = sum(m for _,m in counts)
            links = sum(len(g)-1 for g,m in counts)
            mandatory = sum(model(g,mode)[1] for g,m in counts)
            assert total==first
            if not relax:
                # Direct recurrence on assigned bridges, no conversion fees.
                for m in (first-1,first):
                    val = sum(exact(group,mode,q) for group,q in readback(m))
                    assert 0<=scores[m]-R*val<len(blocks)
            if mode=='fixed':
                assert first==limit
            print(mode, 'relaxed' if relax else 'exact', first,
                  f'{scores[first-1]/R:.9f}', f'{scores[first]/R:.9f}', 'joins',links,
                  'paid',mandatory,'blocks taking additions',sum(m>0 for _,m in counts))
            if mode=='full' and not relax:
                safe = np.flatnonzero(scores > 4*bad*R+len(blocks))
                print('guaranteed at',bad,'bad rows',int(safe[-1]))


if __name__=='__main__':
    all_days,small = panel(*sys.argv[1:])
    for blocks,limit,bad in ((all_days,211,28),(small,120,16)):
        print('blocks',len(blocks))
        check(blocks,limit,bad)
