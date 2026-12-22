"""Independent S782M overlap calculation by counting placements in file slots."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, groupby
from math import comb
from statistics import mean


def events(source, censor):
    with open(source,'rb') as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71':
        raise ValueError('wrong S782M file')
    known = defaultdict(list)
    with open(source, encoding='utf-8-sig') as f:
        for row in list(csv.reader(f))[1:]:
            if row[3] != 'HEL' or not row[19] or row[19] in {'PylosVeneti','Zakpylos'} or 'UNK' in row[19]:
                continue
            day = tuple(map(int,row[15:18]))
            clicks = int(row[4])
            if clicks not in range(3,11):
                continue
            vector = list(map(Q,row[6:5+clicks]))
            if any(x<=0 for x in vector):
                continue
            if censor and any(all(abs(a-b)<Q(1,500) for a,b in zip(vector,y))
                              for y in known[day,clicks]):
                continue
            known[day,clicks].append(vector)
            yield day, row[19], row[1], (clicks,row[22])


@lru_cache(None)
def placements(shared, caps, a, b):
    # At a fixed length the two colours compete for slots. At different
    # lengths they occupy disjoint pools even in the same file.
    # Return total arrangements, sum of overlaps, sum of squares.
    if a == b == 0:
        return 1,0,0
    if not caps:
        return 0,0,0
    i,j = caps[0]
    tail = caps[1:]
    total = first = second = 0
    for x in range(min(i,a)+1):
        free = j-x if shared else j
        for y in range(min(free,b)+1):
            w = comb(i,x)*comb(free,y)
            n,m,v = placements(shared,tail,a-x,b-y)
            hit = int(x>0 and y>0)
            total += w*n
            first += w*(m+hit*n)
            second += w*(v+hit*(2*m+n))
    return total, first, second


def table(files):
    full = sum(files.values(), Counter())
    counts = [Counter(t[0] for t in f.elements()) for f in files.values()]
    for a,b in combinations(sorted(full),2):
        i,j = a[0],b[0]
        caps = tuple(sorted((f[i],f[j]) for f in counts if f[i] or f[j]))
        n,s,q = placements(i==j,caps,full[a],full[b])
        ni,nj = map(sum,zip(*caps))
        assert n == comb(ni,full[a])*comb(nj-(full[a] if i==j else 0),full[b])
        if n*q == s*s:
            continue
        actual = sum(a in f and b in f for f in files.values())
        yield (i,j), (a,b), actual-Q(s,n)


def average(rows):
    return tuple(map(mean,zip(*rows)))


def tally(data, threshold):
    counts = Counter()
    history = defaultdict(set)
    # One table per past unit/date. Newly read date enters only after
    # the comparisons against the complete, strictly earlier archive.
    past = {}
    uses = Counter()
    cases = links = 0
    results = defaultdict(list)
    covered = [set() for _ in range(4)]
    for day,part in groupby(sorted(data),key=lambda x:x[0]):
        today = defaultdict(lambda:defaultdict(Counter))
        for _,u,f,t in part:
            today[u][f][t] += 1
        limit = Q(sum(counts.values()),20)
        for u,files in today.items():
            if uses[u] < threshold:
                continue
            new = set().union(*files.values())-history[u]
            if len(new)<2:
                continue
            comparisons = []
            for (v,d),entries in past.items():
                if v == u or uses[v] < threshold:
                    continue
                strata = defaultdict(lambda:([],[]))
                for lengths, pair, residual in entries:
                    if max(counts[p] for p in pair)>limit or history[u].intersection(pair):
                        continue
                    strata[lengths][new.issuperset(pair)].append(residual)
                matched = []
                for control,case in strata.values():
                    if case and control:
                        baseline = mean(control)
                        links += len(control)*len(case)
                        cases += len(case)
                        matched.extend((x,x-baseline) for x in case)
                if matched:
                    comparisons.append(average(matched))
                    for group,item in zip(covered,(u,day,v,d)):
                        group.add(item)
            if comparisons:
                results[u].append(average(comparisons))
        for u,files in today.items():
            uses[u] += 1
            for f in files.values():
                history[u].update(f)
                counts.update(f)
            if len(files)>1:
                past[u,day] = list(table(files))
    print('target units, days, earlier units, days',*(len(x) for x in covered))
    print('cases',cases,'links',links)
    print('means',*(f'{float(x):.9f}' for x in average(average(v) for v in results.values())))


if __name__ == '__main__':
    for remove in [False,True]:
        rows = list(events(sys.argv[1],remove))
        for minimum in [1,2]:
            print('trim',remove,'previous dates',minimum,'calls',len(rows))
            tally(rows, minimum)
