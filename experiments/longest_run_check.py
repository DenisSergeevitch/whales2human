"""T-793 independent input, gap counts, expected run lengths and ridge fits."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import pairwise
from math import fsum, log, isfinite
from pathlib import Path
from statistics import fmean, median
import sys

import numpy as np
from scipy.io import loadmat


def checked(root, name, digest):
    path = root/name
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(name)
    return path


def training(root):
    clicks = checked(root, "data/dswp/buzz_clicks.csv",
                     "1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75")
    events = checked(root, "data/dswp/buzz_events.csv",
                     "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a")
    stamps = defaultdict(dict)
    with clicks.open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for event, number, stamp in rows:
            if int(number) in stamps[event]:
                raise ValueError("duplicate mark")
            stamps[event][int(number)] = float(stamp)
    with events.open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        next(rows)
        for r in rows:
            entries = stamps.pop(r[0])
            times = [entries[k] for k in range(1,len(entries)+1)]
            if len(times)!=int(r[14]):
                raise ValueError("DSWP count")
            yield (r[2],r[1],r[3]),int(r[5]),times,float(r[13])
    if stamps:
        raise ValueError("unused DSWP marks")


def external(root):
    mat = checked(root,"sw17_196a_data.mat",
                  "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    dives = loadmat(mat, struct_as_record=False, squeeze_me=True, variable_names=["whale"])["whale"]
    for dive in dives:
        if not isfinite(dive.buzz_no):
            continue
        samples = [dive.CLbuzz] if dive.buzz_no==1 else list(dive.CLbuzz)
        if len(samples)!=int(dive.buzz_no):
            raise ValueError("event count")
        nums = np.atleast_1d(dive.buzz_no_cl)
        lengths = np.atleast_1d(dive.buzz_dur_sec)
        for j,(t,n,s) in enumerate(zip(samples,nums,lengths,strict=True),1):
            times = list(map(float,np.ravel(t)))
            if len(times)!=int(n):
                raise ValueError("Azores count")
            yield int(dive.dive_no),j,times,float(s)


from math import comb
from functools import lru_cache


@lru_cache(None)
def null_length(n,k):
    # Number of weak compositions with a maximum at most b,
    # using coefficients of (1-x**(b+1))**slots / (1-x)**slots.
    slots = n-k+1
    total = comb(n,k)
    # Sum the integer CDFs, grouping contributions by total removed degree.
    mult = [0]*(k+1)
    for r in range(1,min(k,slots)+1):
        c = comb(slots,r) * (-1 if r%2 else 1)
        for power in range(r,k+1,r):
            mult[power] += c
    cdfsum = k*total
    ways = total
    for degree in range(1,k+1):
        ways = ways*(k-degree+1)//(n-degree+1)
        cdfsum += ways*mult[degree]
    return (total*k-cdfsum)/total


def rebuild(source,holdout=False):
    dives = defaultdict(dict)
    for key,j,t,duration in source:
        dt = [b-a for a,b in pairwise(t)]
        if len(dt)<9 or min(dt)<=0 or not all(map(isfinite,t)):
            continue
        mid = median(dt)
        run = best = count = 0
        for gap in dt:
            good = abs(gap/mid-1)<=.1
            count += good
            run = run+1 if good else 0
            best = max(best,run)
        y = (best-null_length(len(dt),count))/len(dt)
        span = t[-1]-t[0]
        assert abs(span-duration)<1e-7
        x = [j,log(span),log(mid),log(len(t)),y,count/len(dt),fsum(dt[:9])/span]
        dives[key][j] = x
    return [(('external' if holdout else key[0]),key,seq[j],seq[j+1][4])
            for key,seq in dives.items() for j in sorted(seq) if j+1 in seq]


def check(rows,person,detail=None):
    x = np.array([r[2] for r in rows])
    y = np.array([r[3] for r in rows])
    test = np.array([r[0]==person for r in rows])
    train = x[~test]
    z = (x-train.mean(0))/train.std(0)
    results = []
    for d in (6,7):
        u,s,v = np.linalg.svd(z[~test,:d],full_matrices=False)
        a = y[~test].mean()
        coef = v.T@((u.T@(y[~test]-a))*s/(1+s*s))
        results.append(z[:,:d]@coef+a)
    by = defaultdict(list)
    for i in np.flatnonzero(test):
        _,key,info,target = rows[i]
        h,p = [r[i] for r in results]
        by[key].append([abs(h-target),abs(p-target)])
        if detail is not None:
            original = detail.pop((str(key),str(info[0])))
            assert np.allclose(original,[target,h,p],rtol=0,atol=1e-10)
    a,b = np.mean([np.mean(v,axis=0) for v in by.values()],axis=0)
    return a,b,a-b


if __name__=='__main__':
    root = Path(sys.argv[1])
    with open(sys.argv[2]) as f:
        details = {(row[0],row[1]):list(map(float,row[2:5])) for row in csv.reader(f,delimiter='\t')}
    ref = rebuild(training(root))
    test = rebuild(external(root),True)
    print('checked external',len(ref),len(test), *check(ref+test,'external',details))
    assert not details
    gains = [check(ref,w)[2] for w in sorted({r[0] for r in ref})]
    print('checked individuals',len(gains),sum(g>0 for g in gains),fmean(gains))
