"""Recount sw14_119 timing support. Aggregate output only."""
from collections import Counter
import csv
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import cKDTree


def read(path):
    tags = {b'"sw14_119a"': [], b'"sw14_119b"': []}
    with path.open('rb') as f:
        assert file_digest(f, 'sha256').hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
        f.seek(0)
        next(f)
        for line in f:
            if b'sw14_119' in line:
                _, time, tag, _ = line.split()
                if tag in tags:
                    tags[tag].append(float(time))
    for raw in tags.values():
        u = np.unique(raw)
        print('raw, unique, duplicates', len(raw), len(u), len(raw)-len(u))
        yield u


def valid(t):
    d = np.diff(t, axis=-1)
    return (d.min(axis=-1)>=.1) & (d.max(axis=-1)<=2) & (d.std(axis=-1)>.025)


def windows(t, n):
    w = np.lib.stride_tricks.sliding_window_view(t,n)
    i = np.flatnonzero(valid(w))
    return i, w[i,1:]-w[i,:1]


def nearby(a,b,tol):
    i,x = a
    j,y = b
    tree = cKDTree(y)
    return {(int(i[k]),int(j[r])) for k,ids in enumerate(tree.query_ball_point(x,tol,p=np.inf))
            for r in ids}


def skips(x8,y7):
    starts, elapsed = x8
    for omit in range(6):
        yield from nearby((starts,np.delete(elapsed,omit,axis=1)),y7,.002)


def extended(x8,y):
    idx, target = x8
    tree = cKDTree(target[:,:3])
    def finish(times, path):
        k = len(path)
        if k == 8:
            return valid(y[path])
        for j in range(path[-1]+1,min(path[-1]+4,len(y))):
            if .1 <= y[j]-y[path[-1]] <= 2 and abs(y[j]-y[path[0]]-times[k-1]) <= .002:
                if finish(times,path+[j]):
                    return True
        return False
    for steps in product((1,2,3), repeat=3):
        prefix = np.cumsum([0,*steps])
        paths = np.arange(len(y)-prefix[-1])[:,None]+prefix
        d = np.diff(y[paths],axis=1)
        p = paths[((d>=.1)&(d<=2)).all(axis=1)]
        for path, hits in zip(p,tree.query_ball_point(y[p[:,1:]]-y[p[:,:1]],.002,p=np.inf)):
            for h in hits:
                if finish(target[h],path.tolist()):
                    yield int(idx[h]),int(path[0])


def peak(origins,a,b):
    points = [(a[i]-b[j],int(a[i]//60)) for i,j in origins]
    scores = []
    for edge,_ in points:
        mins = sorted({m for lag,m in points if lag-edge>=0 and lag-edge<=2})
        kept = []
        for m in mins:
            if not kept or m>=kept[-1]+2:
                kept.append(m)
        scores.append((len(kept),-edge))
    n, neg = max(scores)
    print('origins, separated minutes, edge s',len(origins),n,float(-neg))


def components(origins):
    pool = set(origins)
    while pool:
        block = {min(pool)}
        pool -= block
        while more := {p for p in pool if any(abs(p[0]-i)<8 or abs(p[1]-j)<8 for i,j in block)}:
            pool -= more
            block.update(more)
        yield block


def audit(a,b,origins):
    pairs = Counter((i+k,j+k) for i,j in origins for k in range(8))
    left,right = ({p[s] for p in pairs} for s in (0,1))
    print('pair uses, distinct pairs, unique A, B, maximum reuse',
          sum(pairs.values()),len(pairs),len(left),len(right),max(pairs.values()))
    print('multiple partners',*[sum(n>1 for n in Counter(p[s] for p in pairs).values()) for s in (0,1)])
    print('distinct A minutes',len({int(a[i]//60) for i,j in origins}))
    delta = np.array([[(a[i+k]-a[i])-(b[j+k]-b[j]) for k in range(8)] for i,j in origins])*1000
    for d in (delta,delta[:,1:]):
        print('relative absolute ms N, median, mean, max',d.size,*map(float,(np.median(abs(d)),np.mean(abs(d)),abs(d).max())))
    all_next = []
    for number,block in enumerate(components(origins),1):
        ids = {(i+k,j+k) for i,j in block for k in range(8)}
        lags = np.array([a[i]-b[j] for i,j in ids])
        lag = np.median(lags)
        i,j = (max(p[k] for p in ids) for k in (0,1))
        following = []
        for h in range(1,9):
            if i+h in left or j+h in right or i+h>=len(a) or j+h>=len(b):
                break
            following.append(abs(a[i+h]-b[j+h]-lag)*1000)
        all_next.extend(following)
        yield [number,len(block),len(ids),f'{lag:.7f}',f'{np.ptp(lags)*1000:.5f}',
               f'{np.median(abs(lags-lag))*1000:.5f}',len(following),sum(x<=2 for x in following),
               f'{np.median(following):.5f}' if following else '',
               f'{max(following):.5f}' if following else '']
    print('outside N, within 2 ms, absolute median, max ms',len(all_next),
          sum(x<=2 for x in all_next),np.median(all_next),max(all_next))


if __name__ == '__main__':
    a,b = read(Path(sys.argv[1]))
    x,y = windows(a,8),windows(b,8)
    exact = nearby(x,y,.002)
    print('1/2/4 ms',len(nearby(x,y,.001)),len(exact),len(nearby(x,y,.004)))
    base = exact | set(skips(x,windows(b,7))) | {(j,i) for i,j in skips(y,windows(a,7))}
    extra = base | set(extended(x,b)) | {(j,i) for i,j in extended(y,a)}
    for origins in (exact,base,extra):
        peak(origins,a,b)
    with Path(__file__).with_name('id-clocklag.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('component origins pairs median_s span_ms mad_ms outside pass2 median_abs_ms max_abs_ms'.split())
        out.writerows(audit(a,b,exact))
