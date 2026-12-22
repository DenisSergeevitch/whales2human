"""Independent B-only reconstruction for T-1491. Compare sorted case lines."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from hashlib import file_digest
from math import log,isfinite
from statistics import median
import sys
import numpy as np

T = 10**9
names = {'05_199':('abc',('11:05:47','12:43:15','14:57:12')),
         '17_182':('ab',('16:55:53','17:17:16')),
         '17_186':('ab',('17:03:51','23:08:58')),
         '19_241':('ab',('08:32:44','09:43:14')),
         '19_255':('bc',('07:11:41','08:03:13')),
         '19_259':('ab',('09:25:21','10:28:45'))}


def read(path):
    clocks = {}
    for day,(letters,stamps) in names.items():
        for k,hms in zip(letters,stamps):
            h,m,s = map(int,hms.split(':'))
            clocks['sw'+day+k] = (3600*h+60*m+s)*T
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


def build(a,b,offset):
    x,_,_ = a
    orig,z,first = b
    y = [v+offset*T for v in orig]
    lower,upper = max(x[0],y[0]),min(x[-1],y[-1])
    for i in range(bisect_left(x,lower)+1,len(x)-4):
        if x[i]-x[i-1]<=1500000000:
            continue
        gaps = [x[h+1]-x[h] for h in range(i,i+4)]
        if not all(map(regular,gaps)):
            continue
        t = x[i+4]
        end = t+30*T
        if end>upper:
            break
        early = bisect_right(y,x[i])
        late = bisect_right(y,t)
        if early<5 or y[early-5]<lower or not all(regular(y[h]-y[h-1]) for h in range(early-4,late)):
            continue
        tail = y[late-5:late]
        if t-tail[-1]>1500000000 or not all(map(isfinite,z[late-5:late])):
            continue
        target = 0
        for j in range(late,len(y)):
            if regular(y[j]-y[j-1]):
                if y[j]>end:
                    break
                continue
            target = int(y[j]<=end or y[j-1]+1500000000<=end)
            break
        pace = [v-u for u,v in zip(tail,tail[1:])]
        yield t, target, [(t-lower)/(upper-lower),(t-y[first[late-1]])/T,z[late-1],
                          (z[late-1]-z[late-5])/((tail[-1]-tail[0])/T),median(pace)/T,
                          (t-tail[-1])/T,sum(gaps)/T,median(gaps)/T,log((x[i]-x[i-1])/T)]


def compare(offset):
    rows = []
    for day,(letters,_) in names.items():
        for a in letters:
            for b in letters:
                if a==b:
                    continue
                seq = list(build(series[day+a],series[day+b],offset))
                for j,(t,y,feat) in enumerate(seq):
                    rot = seq[j-len(seq)//2][2][-1]
                    rows.append((day,a+b,t,y,feat+[rot]))
    fit = np.array([d[:2]=='17' for d,*_ in rows])
    features = np.array([r[-1] for r in rows])
    labels = np.array([r[3] for r in rows])
    mu = labels[fit].mean()
    risks = []
    for cols in [[],list(range(6)),list(range(8)),list(range(9)),[*range(8),9]]:
        p = mu
        if cols:
            x = features[:,cols]
            sd = x[fit].std(0)
            x = (x-x[fit].mean(0))/np.where(sd==0,1,sd)
            aug = np.r_[x[fit],np.sqrt(10)*np.eye(len(cols))]
            rhs = np.r_[labels[fit]-mu,np.zeros(len(cols))]
            p = np.clip(mu+x@np.linalg.lstsq(aug,rhs,rcond=None)[0],0,1)
        risks.append(2*(p-labels)**2)
    for (d,pair,t,y,_),loss in zip(rows,zip(*risks)):
        if d[:2]!='17':
            print('case',offset,d,pair,t,y,*[format(v,'.8f') for v in loss])


series = read(sys.argv[1])
for delta in (0,-1,1,-5,5):
    compare(delta)
