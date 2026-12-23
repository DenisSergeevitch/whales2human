"""T-1548. Keep both detection lists, hide their split and reconstruct it."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path
import sys

NS = 10**9
MS = 10**6


def ns(s):
    return round(Decimal(s)*NS)


def verify(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path.name)


def load(a,b):
    verify(a,'6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    verify(b,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    rows,seen = defaultdict(list),set()
    counts,tagrows = Counter(),Counter()
    with a.open(newline='') as f:
        for raw in csv.DictReader(f):
            counts['all']+=1
            tag = raw['ind']
            keys = ['ClickN','ICI_first','ICI_med']
            if any(raw[k] in ('','NA') for k in keys) or int(raw['ClickN'])<2:
                counts['missing or sparse']+=1
                continue
            n = int(raw['ClickN'])
            first,mid = [Decimal(raw[k]) for k in keys[1:]]
            start,dur = ns(raw['sfromtot']),ns(raw['duration'])
            if start<0 or dur<=0:
                counts['bounds']+=1
                continue
            key = (tag,start,dur,raw['label'],n,first,mid)
            if key in seen:
                counts['repeat']+=1
                continue
            seen.add(key)
            rows[tag].append((int(raw['']),*key[1:]))
    print('rows',dict(counts),len(seen))
    by_tag = {k.encode():k for k in rows}
    times = defaultdict(set)
    with b.open('rb') as f:
        next(f)
        for line in f:
            _,t,animal,_ = line.split()
            tag = by_tag.get(animal.strip(b'"'))
            if tag:
                times[tag].add(ns(t.decode()))
                tagrows[tag]+=1
    for tag,v in sorted(rows.items()):
        print('support',tag,len(v),tagrows[tag],len(times[tag]))
        if times[tag]:
            yield tag,v,sorted(times[tag])


def pairs(a,b):
    flow = Counter()
    for tag,records,z in load(a,b):
        prev = None
        end = -1
        for row,s,d,label,n,_,_ in sorted(records,key=lambda v:(v[1],v[0])):
            i,j = bisect_left(z,s),bisect_right(z,s+d)
            if j-i != n:
                ok = 'count'
            elif i == 0 or j == len(z):
                ok = 'edge'
            elif n < 5:
                ok = 'short'
            else:
                ok = 'usable'
            flow[ok] += 1
            if prev is not None:
                p,k,h,status = prev
                if status!='usable' or ok!='usable':
                    flow['broken'] += 1
                elif end>=s:
                    flow['overlap'] += 1
                else:
                    flow['pairs'] += 1
                    flow['with skipped marks'] += i>h
                    yield tag,p,row,i-h,z[k:h],z[i:j]
            prev = (row,i,j,ok)
            end = s+d
    print('flow',dict(flow))


def rounded(v):
    return (v+NS//2)//NS


def summaries(g):
    """Quartiles in quarter-ns before rounding. No floating point."""
    v = sorted(g)
    m = len(v)-1
    def linear(k):
        i,r = divmod(k*m,4)
        return (4-r)*v[i]+r*v[i+1]
    def nearest(k):
        return 4*v[(k*len(v)-1)//4]
    return tuple(tuple((fn(k)+2*w)//(4*w) for k in (1,3))
                 for fn,w in [(linear,MS),(linear,10*MS),(nearest,MS)])


def score(left,right,bridge):
    cut = len(left)
    t = left+[u-right[0]+left[-1]+bridge for u in right]
    g = [b-a for a,b in pairwise(t)]
    assert min(g)>0
    # For boundary k, t[k-1] is the last mark in the left train.
    # Its exact span is strictly increasing in k.
    exact = [k for k in range(5,len(t)-4) if t[k-1]-t[0]==left[-1]-left[0]]
    if exact!=[cut]:
        raise ValueError('exact span')
    a = rounded(left[-1]-left[0])
    b = rounded(right[-1]-right[0])
    keep = [k for k in range(5,len(t)-4)
            if rounded(t[k-1]-t[0])==a and rounded(t[-1]-t[k])==b]
    if cut not in keep:
        raise ValueError('span')
    # Largest among gaps with at least five marks on each side.
    v = g[4:-4]
    peak = max(v)
    longest = -1 if v.count(peak)>1 else int(peak==bridge)
    choices = [[cut] for _ in range(3)]
    if len(keep)>1:
        def signatures(k):
            return list(zip(summaries(g[:k-1]),summaries(g[k:])))
        truth = signatures(cut)
        for k in keep:
            if k==cut:
                continue
            for r,test in enumerate(signatures(k)):
                if test==truth[r]:
                    choices[r].append(k)
    return [len(keep),*[len(v) for v in choices],longest,
            choices[0][1] if len(choices[0])>1 else 0]


def report(groups):
    for setting,dates in sorted(groups.items()):
        full = Counter()
        for d,c in sorted(dates.items()):
            full.update(c)
        for d,c in [('all',full),*sorted(dates.items())]:
            print('score',setting,d,*(c[k] for k in ('pairs','ambiguous','1ms','10ms',
                  'rank','largest','ties','largest-ambiguous')))
        leave = [(full['1ms']-c['1ms'])/(full['ambiguous']-c['ambiguous'])
                 for c in dates.values() if c['ambiguous']<full['ambiguous']]
        if leave:
            print('omit',setting,min(leave),max(leave))


def main(train,clicks):
    groups = defaultdict(lambda:defaultdict(Counter))
    for tag,p,row,skip,x,y in pairs(train,clicks):
        for setting,bridge in [('short',NS//4),('observed',y[0]-x[-1])]:
            v = score(x,y,bridge)
            print('case',setting,tag,p,row,len(x),len(y),skip,*v)
            span,fine,coarse,rank,hit,alt = v
            rows = Counter(pairs=1,ambiguous=span>1,largest=hit==1,ties=hit<0)
            if span>1:
                rows.update({'1ms':fine==1,'10ms':coarse==1,'rank':rank==1,
                             'largest-ambiguous':hit==1})
            groups[setting][tag[:8]].update(rows)
            if setting=='observed' and bridge<=NS:
                groups['observed<=1s'][tag[:8]].update(rows)
            if not skip:
                groups[setting+'-no-skip'][tag[:8]].update(rows)
    if not groups["observed<=1s"]:
        print("no observed bridge at most 1 s")
    report(groups)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
