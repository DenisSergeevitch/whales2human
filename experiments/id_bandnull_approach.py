"""Early-only support check on two separate BLE instruments, without track IDs."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from itertools import combinations
import csv
import gzip
import sys
import duckdb
import numpy as np

root = Path(sys.argv[1])
A,B = 'BLE2018-384','BLE2019-705'
pins = """ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  experiments/whale-minutes/recordings/BLE2018-384.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  experiments/whale-minutes/recordings/BLE2019-705.csv.gz
25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4  clicks/BLE2018-384.parquet
52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8  clicks/BLE2019-705.parquet"""
for line in pins.splitlines():
    digest,name = line.split()
    assert sha256((root/Path(name).name).read_bytes()).hexdigest()==digest

S = 1000000
near,apart,split = np.cos(np.radians([3,6,15]))
db = duckdb.connect(':memory:')
db.execute("SET threads=1")


def recordings(device,correction):
    out = {}
    with gzip.open(root/(device+'.csv.gz'),'rt') as f:
        for r in csv.DictReader(f):
            stamp = r['recording']
            if '20191028'<=stamp<'20191117':
                dt = datetime.strptime(stamp,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
                out[stamp] = (int(dt.timestamp())-correction,int(r['seconds']))
    return out


def windows():
    bfiles = recordings(B,0)
    for a,(t,n) in sorted(recordings(A,51).items()):
        for start in range(t,t+n-59,60):
            b = [(f,start-u) for f,(u,dur) in bfiles.items() if u<=start and start+60<=u+dur]
            if len(b)==1:
                yield start,a,start-t,*b[0]


def early(device,stamp,begin):
    # Only the first half enters the SQL result. No track / echo / aggregate flags.
    rows = db.execute('''select "second", x, y, up from read_parquet(?)
        where recording=? and "second">=? and "second"<? and loud>11.8
        and alike>0.4 and khz<4.6 order by "second", x,y,up''',
        [str(root/(device+'.parquet')),stamp,begin,begin+30]).fetchall()
    z = np.asarray(rows,float).reshape(-1,4)
    t = np.rint(z[:,0]*S).astype('i8')-begin*S
    norm = np.linalg.norm(z[:,1:],axis=1)
    keep = (abs(norm-1)<.12)&(t>=0)&(t<30*S)
    return t[keep],z[keep,1:]/norm[keep,None]


def groups(t,u):
    result = []
    seed = np.ones(len(t),bool)
    free = seed.copy()
    while seed.any():
        ids = np.flatnonzero(seed)
        counts = (u[ids]@u[free].T>near).sum(axis=1)
        if counts.max()<6:
            break
        k = ids[counts.argmax()]
        g = np.median(u[free & (u@u[k]>near)],axis=0)
        g /= np.linalg.norm(g)
        seed[u@g>apart] = False
        seed[k] = False
        ix = free & (u@g>near)
        q = t[ix]
        if len(q)<6:
            continue
        q = q[np.r_[True,np.diff(q)>120000]]
        gaps = np.diff(q)
        good = (gaps>350000)&(gaps<2000000)
        if (good[1:] & good[:-1] & (abs(np.diff(gaps))*5<gaps[1:])).sum()>=5:
            free[ix] = False
            result.append((g,q))
    return result


def link(x,y):
    d = (x[:,None]-y[None]).ravel()
    d = np.sort(d[np.abs(d)<2*S])
    if len(d)<6:
        return None
    n = np.searchsorted(d,d+30000)-np.arange(len(d))
    i = n.argmax()
    lo = d[i]
    if n[i]<6 or n[i]<2*n[abs(d-lo)>100000].max(initial=0):
        return None
    j=k=0
    hits = []
    while j<len(x) and k<len(y):
        lag = x[j]-y[k]
        if lag<lo:
            j+=1
        elif lag>=lo+30000:
            k+=1
        else:
            hits.append((x[j],lag))
            j+=1
            k+=1
    if len(hits)>=6:
        return {t//(10*S) for t,_ in hits},np.median([d for _,d in hits])


def audit():
    totals = defaultdict(Counter)
    ready = []
    for start,a,x,b,y in windows():
        date = datetime.fromtimestamp(start,timezone.utc).date().isoformat()
        c = totals[date]
        c['covered']+=1
        first = groups(*early(A,a,x))
        if len(first)<2:
            continue
        c['two_A']+=1
        candidates = [(i,j) for i,j in combinations(range(len(first)),2)
                      if first[i][0]@first[j][0]<=split]
        if not candidates:
            continue
        def weight(ij):
            sizes = [len(first[i][1]) for i in ij]
            return min(sizes),sum(sizes)
        pair = max(candidates,key=weight)
        c['A_separated']+=1
        second = groups(*early(B,b,y))
        if len(second)<2:
            continue
        c['two_B']+=1
        c['any_close_B']+=int(any(u@v>split for (u,_),(v,_) in combinations(second,2)))
        edges = {(i,j):hit for i,(_,s) in enumerate(first) for j,(_,t) in enumerate(second)
                 if (hit:=link(s,t)) is not None}
        left,right = [Counter(p[k] for p in edges) for k in (0,1)]
        partners = {i:j for i,j in edges if left[i]==right[j]==1}
        c['one_link']+=int(any(i in partners for i in pair))
        if not all(i in partners for i in pair):
            continue
        c['both_links']+=1
        i,j = pair
        l,r = partners[i],partners[j]
        if not edges[i,l][0] & edges[j,r][0]:
            continue
        c['common_bin']+=1
        if second[l][0]@second[r][0]<=split:
            continue
        c['close_linked']+=1
        ready.append((date,a,b,x,y,pair,(l,r),edges[i,l][1],edges[j,r][1]))
    return totals,ready


if __name__=='__main__':
    counts,ready = audit()
    fields = 'covered two_A A_separated two_B any_close_B one_link both_links common_bin close_linked'.split()
    with Path(__file__).with_name('id-bandnull-approach.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['utc',*fields])
        for d,c in sorted(counts.items()):
            out.writerow([d,*(c[k] for k in fields)])
    print(dict(sum(counts.values(),Counter())))
    print('eligible early links',len(ready),'dates',len({r[0] for r in ready}),
          'recording pairs',len({r[1:3] for r in ready}))
