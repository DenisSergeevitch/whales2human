"""T-1588. Verify the five-clock test using the T-1550 forward scan."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from hashlib import file_digest
from math import log,isfinite
from statistics import median
import sys
import numpy as np

T = 10**9
names = {'14_119':('ab',('0','1870.17')),
         '15_061':('bc',('0','3833.84')),
         '15_090':('ab',('0','1449.72')),
         '17_182':('ab',('60953','62236')),
         '17_186':('ab',('61431','83338')),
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
        if not all(map(isfinite,z[i:j+1])):
            continue
        values = [cue(q-k*T+s*(T//2)) for k in (2,32) for s in range(-2,3)]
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
        yield (q,v,values,event)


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


def check(rows,label,limits):
    dates = np.array([r[0] for r in rows])
    eligible = np.array([d.startswith('17') and (d not in limits or t<limits[d]*T)
                         for d,ab,t,*_ in rows])
    new = np.array([not d.startswith('17') for d in dates])
    b = np.array([r[3] for r in rows])
    y = np.array([r[5] for r in rows])
    cues = np.array([r[4] for r in rows])
    flags = np.isfinite(cues[:,:5]).all(axis=1)

    def predict(train):
        p = fit(b,y,train)(b)
        def arm(k):
            base = np.c_[b,cues[:,k+2]]
            joint = fit(base,y,train & np.isfinite(base[:,-1]))
            a = np.vstack([joint(np.c_[b,cues[:,z]]) for z in range(k,k+5)])
            return np.where(np.isnan(a),p,a).T
        return p,arm(0),arm(5)
    weights = {}
    for flag in (0,1):
        totals = []
        for d in sorted(set(dates[eligible])):
            sel = eligible & (dates==d) & (flags==flag)
            if sel.any():
                p,a,_ = predict(eligible & (dates!=d))
                err = np.array([np.mean(((1-w/10)*p[sel,None]+w/10*a[sel]-y[sel,None])**2,axis=0)
                                for w in range(11)])
                totals.append(err)
        best = 0
        if totals:
            e = sum(totals)/len(totals)
            best = min(range(11),key=lambda w:max(e[w]-e.min(axis=0)))
        print('weight',label,flag,sum(eligible & (flags==flag)),best)
        weights[flag] = best/10
    p,a,earlier = predict(eligible)
    byday = defaultdict(list)
    for k in np.flatnonzero(new):
        d,ab,t = rows[k][:3]
        w = weights[int(flags[k])]
        recipe = [p[k]+(j/10)*(a[k]-p[k]) for j in range(11)]
        now = (1-w)*p[k]+w*a[k]
        old = (1-w)*p[k]+w*earlier[k]
        byday[d].append((np.array(recipe+[now,old])-y[k])**2)
        print('case',label,d,ab,t,y[k],int(flags[k]),
              *[format(v,'.7f') for v in (p[k],*a[k],*now,*old)])
    if label=='full':
        for z,tag,arm in [(0,'near',a),(5,'older',earlier)]:
            q = fit(b,y,eligible & np.isfinite(cues[:,z+2]))(b)
            results = []
            for day in byday:
                idx = dates==day
                diff = []
                for j in range(5):
                    v = np.where(np.isfinite(cues[:,j+z]),q,p)
                    w = np.array([weights[f] for f in flags])
                    original = (1-w)*p+w*arm[:,j]
                    ref = (1-w)*p+w*v
                    diff.append(np.mean((original[idx]-y[idx])**2)-np.mean((ref[idx]-y[idx])**2))
                print('masked',tag,day,*[format(v,'.8f') for v in diff])
                results.append(diff)
            print('masked',tag,'all',*[format(v,'.8f') for v in np.mean(results,axis=0)])
    tables = {}
    for day,v in byday.items():
        idx = dates==day
        if len(v)>=20 and 0<sum(y[idx])<len(v):
            tables[day] = sum(v)/len(v)

    def show(key,a):
        ref = a[:11].min(axis=0)
        cols = [11,0,5,10,12]
        print('loss',label,key,*[format(v,'.8f') for v in
              [a[j,2] for j in cols]+[max(a[j]-ref) for j in cols]])
    for day,v in tables.items():
        show(day,v)
    show('all',sum(tables.values())/len(tables))
    for omit in tables:
        show('omit-'+omit,sum(v for k,v in tables.items() if k!=omit)/(len(tables)-1))


streams = read(sys.argv[1])
rows = []
for d,(tags,_) in names.items():
    for a,b in (tags,tags[::-1]):
        rows.extend((d,a+b,*r) for r in sample(streams[d+a][0],streams[d+b]))
# Independently enumerated seconds since midnight from S299R UTC timestamps.
check(rows,'full',{})
check(rows,'early',{'17_182':80562,'17_186':101679})
check(rows,'active',{'17_182':89693,'17_186':117172})
