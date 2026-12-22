"""T-1521. Separate forward scan, with the clock reader from T-1491."""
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


def events(a,b,dt,veto):
    x = [v+dt*T for v in a[0]]
    y,z,start = b
    low,high = max(x[0],y[0]),min(x[-1],y[-1])
    fast = []
    block = 0
    for j in range(1,len(y)):
        t = y[j]
        gap = t-y[j-1]
        if gap>120*T:
            block+=1
        if gap>=T//5:
            continue
        fast.append(t)
        if j<9 or start[j-1]>j-9 or y[j-9]<low or t-60*T<low or t+12*T>high:
            continue
        if not (isfinite(z[j-9]) and isfinite(z[j])):
            continue
        window = x[bisect_left(x,t-60*T):bisect_right(x,t)]
        if len(window)<2:
            continue
        if veto and any(abs(v-w)<=2000000 for v in y[j-9:j+1] for w in window):
            continue
        runs = [(y[k]-y[k-1])/T for k in range(j-8,j)]
        span = (y[j-1]-y[start[j-1]])/T
        slope = (z[j]-z[j-9])/((t-y[j-9])/T)
        long = max(v-u for u,v in zip(window,window[1:]))
        feat = [span,median(runs),gap/T,z[j],slope,len(fast)-bisect_left(fast,t-60*T),
                len(window),(t-window[-1])/T,log(long/T)]
        end = bisect_right(y,t+12*T)
        h = j+1
        while h<end and regular(y[h]-y[h-1]):
            h+=1
        if h<end and y[h]-y[h-1]<T//5:
            kind = 'short'
        elif y[h-1]+1500000000<=t+12*T:
            kind = 'long'
        else:
            kind = 'timeout'
        yield t,block,np.sign(slope),kind,h-j-1,feat


def test(data,dt,veto):
    rows = []
    by_group = defaultdict(list)
    for d,(letters,_) in names.items():
        for a in letters:
            for b in letters:
                if a==b:
                    continue
                for t,g,sgn,label,n,x in events(data[d+a],data[d+b],dt,veto):
                    by_group[d,a,b,g,sgn].append(x)
                    rows.append((d,a+b,t,label,n,x))
    for group in by_group.values():
        repl = [v[-1] for v in group]
        for i,feat in enumerate(group):
            feat.append(repl[i-len(group)//2])
    learn = np.array([d.startswith('17') for d,*_ in rows])
    mat = np.array([r[-1] for r in rows])
    y = np.array([[int(r[3]=='short' and r[4]<=k) for k in range(13)] for r in rows])
    intercept = y[learn].mean(axis=0)
    risks = []
    for cols in [[],list(range(6)),list(range(8)),list(range(9)),[*range(8),9]]:
        p = intercept
        if cols:
            x = mat[:,cols]
            scale = x[learn].std(0)
            x = (x-x[learn].mean(0))/np.where(scale==0,1,scale)
            a = np.vstack((x[learn],np.sqrt(10)*np.eye(len(cols))))
            b = np.vstack((y[learn]-intercept,np.zeros((len(cols),13))))
            p = np.clip(intercept+x@np.linalg.lstsq(a,b,rcond=None)[0],0,1)
        risks.append(((y-p)**2).mean(axis=1))
    for (d,ab,t,label,n,_),v in zip(rows,zip(*risks)):
        if not d.startswith('17'):
            print('case',dt,veto,d,ab,t,label,n,*[format(u,'.8f') for u in v])


series = read(sys.argv[1])
for shift,veto in ((0,0),(0,1),(-1,0),(1,0)):
    test(series,shift,veto)
