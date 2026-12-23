"""How much of a train can disappear under a joint first and median match?"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from itertools import combinations, product
from math import ceil, floor

from pathlib import Path
import sys

import numpy as np


NS = 10**9
RATE = 120000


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


def join(a,b):
    counts = Counter()
    for tag,records,z in load(a,b):
        for row,s,d,label,n,first,mid in records:
            i,j = bisect_left(z,s),bisect_right(z,s+d)
            if j-i != n:
                counts['more' if j-i>n else 'fewer'] += 1
            elif i == 0 or j == len(z):
                counts['edge'] += 1
            else:
                counts['joined'] += 1
                yield tag,row,label,first,mid,np.array(z[i:j])
    print('input',dict(counts))


def bounds(mid,tolerance):
    # Median in doubled ns is an integer, even with two central elements.
    dx = Decimal(tolerance)/RATE
    return ceil(2*NS*(mid-dx)),floor(2*NS*(mid+dx))


def fits(gaps,low,high):
    m = np.median(gaps,axis=-1)*2
    return (m >= low) & (m <= high)


def certificate(g,low,high):
    """Smallest subsequence of gaps including the first, without bridging."""
    if low <= 2*g[0] <= high:
        return 1
    if ((low <= g[0]+g[1:]) & (g[0]+g[1:] <= high)).any():
        return 2
    # For a triple the median must be a single value bracketed on both sides.
    z = np.sort(g)
    if ((low <= 2*z[1:-1]) & (2*z[1:-1] <= high)).any():
        return 3
    # An initially matching median must now use two central values.
    # Keep them, the first gap and an element beyond the opposite rank.
    return 4


def blocks(t,extra,low,high):
    """Every deletion starts after the first two times and ends before the last."""
    k = len(t)-3
    h = (k+1)//2
    maximum,offset = 0,-1
    for size in range(k,0,-1):
        begins = np.arange(2,len(t)-size)[:,None]
        idx = np.arange(len(t)-size)
        gaps = np.diff(t[idx + size*(idx >= begins)],axis=1)
        if extra:
            gaps = np.column_stack((gaps,np.full(len(gaps),extra)))
        ok = fits(gaps,low,high)
        if size == h:
            uniform = ok.mean()
        if not maximum and ok.any():
            maximum,offset = size,int(begins[ok.argmax(),0])
        # No smaller block can beat the maximum once half has been scored.
        if maximum and size <= h:
            break
    return maximum,offset,uniform


def survives(t,low,high):
    """Post hoc check for long trains. Rule out blocks by central ranks first."""
    g = np.diff(t)
    below = np.r_[0,np.cumsum(2*g<low)]
    above = np.r_[0,np.cumsum(2*g>high)]
    for count in range(len(t)-3,(len(t)-2)//2-1,-1):
        a = np.arange(1,len(t)-count-1)
        b = a+count+1
        limit = (len(g)-count)//2
        bridge = t[b]-t[a]
        # Even counts can require averaging, so verify all surviving candidates.
        take = ((below[a]+below[-1]-below[b]+(2*bridge<low) <= limit) &
                (above[a]+above[-1]-above[b]+(2*bridge>high) <= limit))
        for i,j in zip(a[take],b[take]):
            if fits(np.r_[g[:i],t[j]-t[i],g[j:]],low,high):
                return True
    return False


def one_missing(t,low,high):
    # Post hoc comparison. Enumerate the positions of one missing detection.
    g = np.diff(t)
    i = np.arange(1,len(g)-1)
    bridge = g[i]+g[i+1]
    masks = [2*g<low,2*g>high]
    keep = np.ones(len(i),dtype=bool)
    for side,mask in zip((2*bridge<low,2*bridge>high),masks):
        keep &= (mask.sum()-mask[i]-mask[i+1]+side <= (len(g)-1)//2)
    return sum(fits(np.r_[g[:k],g[k]+g[k+1],g[k+2:]],low,high) for k in i[keep])


def score(data,variant):
    stats = Counter()
    groups = defaultdict(list)
    for tag,row,label,first,mid,t in data:
        tol = '0.1' if variant == 'strict' else '1'
        low,high = bounds(mid,tol)
        g = np.diff(t)
        extra = int(g.max()+10*NS) if variant == 'high' else 0
        v = np.append(g,extra) if extra else g
        if not (abs(Decimal(int(g[0]))/NS-first)*RATE <= Decimal(tol)
                and fits(v,low,high)):
            stats['mismatch'] += 1
            continue
        n = len(t)
        if variant == 'uncapped':
            hit = int(survives(t,low,high))
            possible = one_missing(t,low,high)
            print('extra',tag,row,hit,possible)
            for key in ['all',tag[:8],label]:
                groups[key].append([hit,int(possible>0),possible/(n-3)])
            stats['eligible'] += 1
            continue
        if not 8 <= n <= 128:
            stats['short' if n < 8 else 'long'] += 1
            continue
        stats['eligible'] += 1
        maximum,offset,uniform = blocks(t,extra,low,high)
        k = n-3
        hit = int(maximum*2 >= k)
        fields = [hit,maximum/k,uniform]
        if variant == 'internal':
            if survives(t,low,high) != bool(hit):
                raise ValueError(row)
            cert = certificate(g,low,high)
            if n <= 10:
                best = next(m for m in range(1,n)
                            if any(fits(g[[0,*c]],low,high)
                                   for c in combinations(range(1,n-1),m-1)))
                if best != cert:
                    raise ValueError((row,cert,best))
                stats['subsets checked'] += 1
            stats['cert'+str(cert)] += 1
            r = np.random.default_rng(1511000+row)
            order = r.random((100,k)).argsort(axis=1)
            keep = np.sort(order[:,:k//2]+2,axis=1)
            samples = np.column_stack((np.tile(t[:2],(100,1)),t[keep],np.full(100,t[-1])))
            scattered = fits(np.diff(samples,axis=1),low,high).mean()
            alternating = fits(np.diff(np.delete(t,np.arange(2,n-1,2))),low,high)
            fields += [scattered,alternating,cert/(n-1)]
            print('case',tag,row,label,n,maximum,offset,cert)
        for key in ['all',tag[:8],label,tag[:8]+'-'+label]:
            groups[key].append(fields)
    print('filter',variant,dict(stats))
    dates = {}
    for key,records in sorted(groups.items()):
        means = np.mean(records,axis=0)
        hits = sum(r[0] for r in records)
        print('score',variant,key,len(records),hits,*means.round(6))
        if key.startswith('sw') and '-' not in key:
            dates[key] = (hits,len(records))
    a,b = np.sum(list(dates.values()),axis=0)
    ratios = [(a-u)/(b-v) for u,v in dates.values()]
    print('omit',variant,min(ratios),max(ratios))


if __name__ == '__main__':
    # No primary train has 8 to 10 detections. Check short synthetic gap
    # sequences independently at exact agreement, including ties.
    count = 0
    for seq in product((1,2,3),repeat=7):
        med = int(2*np.median(seq))
        expected = next(m for m in range(1,8)
                        if any(2*np.median([seq[0],*c]) == med
                               for c in combinations(seq[1:],m-1)))
        if certificate(np.array(seq),med,med) != expected:
            raise ValueError(seq)
        count += 1
    print('synthetic',count)
    data = list(join(*map(Path,sys.argv[1:])))
    for variant in ['internal','strict','high','uncapped']:
        score(data,variant)
