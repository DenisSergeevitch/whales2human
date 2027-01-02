"""Reproduce the 60 kHz two-tag link gate in the earlier local distance experiment."""
from bisect import bisect_left, bisect_right
from collections import Counter
import math
import numpy as np

FS = 60000
LOW, HIGH = 1080, 12000


def corr(x, template):
    """Absolute Pearson coefficient per full window."""
    n = len(template)
    y = template-template.mean()
    c = np.cumsum(np.r_[0.,x])
    q = np.cumsum(np.r_[0.,x*x])
    energy = q[n:]-q[:-n]-(c[n:]-c[:-n])**2/n
    scale = np.sqrt(np.maximum(0.,energy)*(y@y))
    dot = np.abs(np.correlate(x,y,'valid'))
    return np.minimum(1.,np.divide(dot,scale,out=np.zeros_like(dot),where=scale>1e-14))


def compare(x, a, y, b):
    curve = corr(y[b-38:b+39],x[a-30:a+31])
    k = int(curve.argmax())
    return k-8,float(curve[k])


def diff(raw):
    if raw.ndim!=1 or not len(raw) or not np.isfinite(raw).all():
        raise ValueError('Expected finite mono samples')
    return np.diff(raw,prepend=raw[:1])


def peaks(raw,x):
    points = []
    for left in range(0,len(x),FS):
        start = max(0,left-180)
        end = min(left+FS,len(x))
        amp = abs(x[start:end+180])
        a,b = left-start,end-start
        floor = 12*np.median(amp[a:b])
        stop = a+(b-a)//120*120
        bins = amp[a:stop].reshape(-1,120)
        candidates = np.arange(a,stop,120)+bins.argmax(axis=1)
        if b>stop:
            candidates = np.append(candidates,stop+amp[stop:b].argmax())
        for pos in candidates:
            t = int(pos)
            lo = max(0,t-180)
            if t<38 or t+38>=len(amp) or amp[t]<=0 or amp[t]<floor:
                continue
            if lo+amp[lo:t+181].argmax()!=t:
                continue
            m = t+start
            if m>=45 and m+45<len(raw) and max(abs(raw[m-45:m+46]))<.999:
                points.append(m)
    return points


def links(raw,offset):
    if not math.isfinite(offset):
        raise ValueError('Invalid offset')
    x,y = signals = tuple(diff(v) for v in raw)
    ta,tb = (peaks(v,z) for v,z in zip(raw,signals))
    pairs = []
    for a in ta:
        for b in tb[bisect_left(tb,a-offset-1208):bisect_right(tb,a-offset+1208)]:
            delta, score = compare(x,a,y,b)
            if score>=.70 and abs(b+delta+offset-a)<=1200:
                pairs.append((a,b,b+delta))
    ca,cb = Counter(p[0] for p in pairs),Counter(p[1] for p in pairs)
    events = [(a,m) for a,b,m in pairs if ca[a]==cb[b]==1]
    starts = [p[0] for p in events]
    edges = []
    for i,(a,b) in enumerate(events):
        if min(a,b)<38 or a+38>=len(x) or b+38>=len(y):
            continue
        for j in range(i+1,bisect_right(starts,a+HIGH)):
            u,v = events[j]
            if not (LOW<=u-a<=HIGH and LOW<=v-b<=HIGH and u+38<len(x) and v+38<len(y)):
                continue
            da,ra = compare(x,a,x,u)
            db,rb = compare(y,b,y,v)
            if min(ra,rb)>=.75 and LOW<=u-a+da<=HIGH and LOW<=v-b+db<=HIGH:
                edges.append((i,j,(a,b),(u-a+da,v-b+db)))
    degree = Counter(k for i,j,_,_ in edges for k in (i,j))
    selected = [(t,d) for i,j,t,d in edges if degree[i]==degree[j]==1]
    return signals,selected,dict(events=len(events),possible=len(edges),isolated=len(selected))
