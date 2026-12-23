"""T-1550. Check class stability at all event and expiry changes."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from hashlib import file_digest
from math import log,isfinite
from statistics import median
import sys
import numpy as np

T = 10**9
names = {'05_199':('abc',('39947','45795','53832')),
         '19_241':('ab',('30764','34994')),
         '19_255':('bc',('25901','28993')),
         '19_259':('ab',('33921','37725')),
         '14_119':('ab',('0','1870.17')),
         '15_061':('bc',('0','3833.84')),
         '15_090':('ab',('0','1449.72')),
         '17_182':('ab',('0','1283')),
         '17_186':('ab',('0','21907')),
         '18_140':('ab',('0','2093.46')),
         '21_215':('ab',('0','13570.05'))}


def read(path):
    clocks = {}
    for day,(letters,stamps) in names.items():
        for k,offset in zip(letters,stamps):
            clocks['sw'+day+k] = round(float(offset)*T)
    with open(path,'rb') as f:
        assert file_digest(f,'sha256').hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    arrivals = defaultdict(dict)
    with open(path) as f:
        next(f)
        for r in f:
            _,s,k,z = r.split()
            tag = k.strip('"')
            if tag in clocks:
                t = round(float(s)*T)+clocks[tag]
                v = float('nan') if z=='NA' else float(z)
                a = arrivals[tag[2:]]
                if a.get(t,v)!=v:
                    v = float('nan')
                a[t] = v
    result = {}
    for tag,data in arrivals.items():
        t = sorted(data)
        starts = [0]
        for i in range(1,len(t)):
            starts.append(starts[-1] if regular(t[i]-t[i-1]) else i)
        result[tag] = t,[data[x] for x in t],starts
    assert len(result)==len(clocks)
    return result


def regular(dt):
    return 200000000<=dt<=1500000000


def sample(x,b):
    t,z,first = b
    def cue(q):
        u = bisect_left(x,q-15*T)
        v = bisect_right(x,q)
        return log((x[v-1]-x[v-2])/T) if v-u>=2 else np.nan
    for j,q in enumerate(t):
        i = j-4
        if i<1 or first[j]!=i:
            continue
        if q<max(t[0]+60*T,x[0]+61*T) or q+30*T>t[-1]:
            continue
        if not all(map(isfinite,z[i:j+1])) or not isfinite(cue(q)):
            continue
        # Candidate cutoffs where a mark enters on the right or expires
        # on the left. Probe exact boundaries and each open interval.
        points = {q-T,q+T}
        for delta in [0,15*T]:
            for v in x[bisect_left(x,q-T-delta):bisect_right(x,q+T-delta)]:
                points.add(v+delta)
        ordered = sorted(points)
        values = [cue(u) for u in ordered]
        for left,right in zip(ordered,ordered[1:]):
            # Count marks throughout the open interval, even between
            # consecutive ns. The lower edge is open after an expiry.
            lo = bisect_right(x,left-15*T)
            hi = bisect_right(x,left)
            values.append(log((x[hi-1]-x[hi-2])/T) if hi-lo>=2 else np.nan)
        times = [(t[k]-t[k-1])/T for k in range(i+1,j+1)]
        age = sum(times)
        v = [z[j],(z[j]-z[i])/age,median(times),max(times)-min(times),age,
             log((t[i]-t[i-1])/T),j+1-bisect_left(t,q-60*T)]
        event = 0
        for k in range(j+1,len(t)):
            if not regular(t[k]-t[k-1]):
                event = int(min(t[k],t[k-1]+1500000000)<=q+30*T)
                break
            if t[k]>q+30*T:
                break
        yield (q,v,cue(q),cue(q-30*T),values,event,(int(z[j]//100),(q-t[i])//T))


def fit(a,y,train):
    avg = y[train].mean()
    m = a[train].mean(axis=0)
    sd = a[train].std(axis=0)
    sig = np.where(sd==0,1,sd)
    p = a.shape[1]
    design = np.vstack(((a[train]-m)/sig,np.sqrt(10)*np.eye(p)))
    b = np.r_[y[train]-avg,np.zeros(p)]
    coef = np.linalg.lstsq(design,b,rcond=None)[0]
    return lambda x: np.clip(avg+((x-m)/sig)@coef,0,1)


def verify(streams):
    rows = []
    for day,(letters,_) in names.items():
        for a in letters:
            for b in letters:
                if a!=b:
                    rows.extend((day,a+b,*r) for r in sample(streams[day+a][0],streams[day+b]))
    learn = np.array([r[0][:2]=='17' for r in rows])
    x = np.array([r[3] for r in rows])
    cue,lag = [np.array([r[h] for r in rows]) for h in (4,5)]
    y = np.array([r[7] for r in rows])
    bp = fit(x,y,learn)(x)
    full = fit(np.c_[x,cue],y,learn)
    later = np.c_[x,lag]
    masked = fit(later,y,learn & np.isfinite(lag))(later)
    buckets = defaultdict(list)
    output = {}
    for k,(day,ab,q,vec,nom,_,interval,outcome,binid) in enumerate(rows):
        if learn[k]:
            continue
        est = full(np.array([vec+[g] for g in interval]))
        lo,hi = est.min(),est.max()
        if not np.isfinite(est).all():
            lo,hi = np.nan,np.nan
        keep = int(lo>=.5 or hi<.5)
        buckets[day,ab,binid].append(k)
        output[k] = [day,ab,q,outcome,keep,0,lo,hi,full(np.array(vec+[nom])),bp[k],masked[k]]
    for members in buckets.values():
        top = sum(output[k][4] for k in members)
        for k in sorted(members,key=lambda k:-abs(bp[k]-.5))[:top]:
            output[k][5] = 1
    for row in output.values():
        print('case',*row[:6],*[format(v,'.8f') for v in row[6:]])


verify(read(sys.argv[1]))
