"""Cross-check the primary outage using sums across deleted gaps."""
from bisect import bisect_left, insort
from csv import reader
from hashlib import sha256
from pathlib import Path
import sys
from statistics import median
from itertools import combinations

import numpy as np


def nearest_ns(value):
    # Parse the printed decimal before rounding. Binary float can change a
    # half-nanosecond tie at a boundary.
    number,_,exponent = value.lower().partition('e')
    whole,_,fraction = number.partition('.')
    places = len(fraction)-9-int(exponent or 0)
    digits = int(whole+fraction)
    if places <= 0:
        return digits*10**(-places)
    step = 10**places
    q,r = divmod(digits,step)
    return q+int(2*r>step or (2*r==step and q%2))


def additional(v,good):
    # All lengths. For a fixed left edge, start with the largest deletion.
    # Grow the retained suffix while maintaining its sorted union with the prefix.
    minimum = (len(v)-1)//2
    hit = 0
    for a in range(1,len(v)-minimum):
        z = sorted(v[:a])
        bridge = sum(v[a:])
        for b in range(len(v),a+minimum,-1):
            insort(z,bridge)
            if good((z[len(z)//2]+z[-1-len(z)//2])/2):
                hit = 1
                break
            z.pop(bisect_left(z,bridge))
            bridge -= v[b-1]
            insort(z,v[b-1])
        if hit:
            break
    singles = sum(good(median(v[:a]+[v[a]+v[a+1]]+v[a+2:]))
                  for a in range(1,len(v)-1))
    return hit,singles


def load(f,g):
    assert sha256(f.read_bytes()).hexdigest()=='6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
    digest = sha256()
    with g.open('rb') as fp:
        for block in iter(lambda:fp.read(1024*1024),b''):
            digest.update(block)
    assert digest.hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    with f.open() as fp:
        table = reader(fp)
        header = next(table)
        names = ['ind','sfromtot','duration','label','ClickN','ICI_first','ICI_med']
        fields = [header.index(k) for k in names]
        unique = {}
        for cells in table:
            tag,t,d,k,n,x,m = [cells[i] for i in fields]
            if any(u in ('','NA') for u in (n,x,m)) or int(n)<2:
                continue
            key = tag,round(float(t)*1e9),round(float(d)*1e9),k,int(n),float(x),float(m)
            if key[1]>=0 and key[2]>0:
                unique.setdefault(key,int(cells[0]))
    tags = {key[0]:[] for key in unique}
    with g.open() as fp:
        next(fp)
        for line in fp:
            fields = line.replace('"','').split()
            if fields[2] in tags:
                tags[fields[2]].append(nearest_ns(fields[1]))
    for tag,values in sorted(tags.items()):
        z = np.unique(values)
        if not len(z):
            continue
        gaps = np.diff(z)
        for (who,s,d,kind,n,x,m),row in unique.items():
            if who!=tag:
                continue
            i,j = z.searchsorted([s,s+d+1])
            if not (i>0 and j<len(z) and j==i+n):
                continue
            v = gaps[i:j-1].tolist()

            def good(value):
                return abs(value*.00012-m*120000)<=1

            if abs(v[0]*.00012-x*120000)>1 or not good(median(v)):
                continue
            print('extra',tag,row,*additional(v,good))
            if not 8<=n<=128:
                continue
            # Reduce a whole block of gaps to their sum, in-place rank by sorting.
            best,offset = 0,-1
            for a in range(1,len(v)-1):
                for b in range(len(v),a+1+best,-1):
                    if good(median(v[:a]+[sum(v[a:b])]+v[b:])):
                        best,offset = b-a-1,a+1
                        break
            # A triple can only help if a bracketed value passes. Search pairs
            # directly, then try every pair of remaining elements for a triple.
            cert = 4
            if good(v[0]):
                cert = 1
            elif any(good((v[0]+w)/2) for w in v[1:]):
                cert = 2
            elif any(good(median((v[0],p,q))) for p,q in combinations(v[1:],2)):
                cert = 3
            print('case',tag,row,kind,n,best,offset,cert)


if __name__=='__main__':
    load(*map(Path,sys.argv[1:]))
