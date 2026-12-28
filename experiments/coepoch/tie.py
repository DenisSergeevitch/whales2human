"""Residual tie breaking on artificial, unfiltered click streams."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import lagdrift as drift

S, MS, TOL = drift.SCALE, drift.MS, drift.TOL
SLOPES = [-825,-350,175,725]


def residual(x,y,lag):
    j = count = cost = 0
    for t in x:
        q = t + lag*MS
        while j<len(y) and y[j]<q-TOL:
            j += 1
        if j==len(y):
            break
        if y[j]<=q+TOL:
            cost += abs(q-y[j])
            count += 1
            j += 1
    return count,cost


def fit(a,b,end,exclude=None):
    old = new = None
    for slope in drift.SLOPES:
        x = drift.project(a,end,slope)
        # Each pair contributes a closed integer lag interval. Its count
        # bounds the size of any one-to-one matching from above.
        changes = defaultdict(int)
        for t in x:
            lo = drift.bisect_left(b,t-1005*MS)
            hi = drift.bisect_right(b,t+1005*MS)
            for u in b[lo:hi]:
                changes[max(-1000,-((t+TOL-u)//MS))] += 1
                changes[min(1000,(u-t+TOL)//MS)+1] -= 1
        order = sorted(changes)
        count = 0
        for l,r in zip(order,order[1:]):
            count += changes[l]
            if count == 0 or (old and count < old[0]):
                continue
            for lag in range(l,r):
                if exclude is not None and abs(lag-exclude)<100:
                    continue
                hits,cost = residual(x,b,lag)
                tie = (-abs(slope),-slope,-abs(lag),-lag)
                old = max(old or (), (hits,*tie))
                new = max(new or (), (hits,-cost,*tie))
    return {name:(v[0],-v[-3],-v[-1]) if v else (0,0,0)
            for name,v in [('old',old),('new',new)]}


def evaluate(a,b,end,early):
    train,held = [([t for t in a if (2*t<end)==first],
                   [t for t,is_early in zip(b,early) if is_early==first])
                  for first in (True,False)]
    if not min(*map(len,train),*map(len,held)):
        raise ValueError('empty half')
    out = {}
    for method,(hits,slope,lag) in fit(*train,end).items():
        x = drift.project(held[0],end,slope)
        y = held[1]
        width = end*S//2
        n = drift.match(x,y,lag)
        null = max(drift.match(x,sorted(width+(t-width+k*width//20)%width for t in y),lag)
                   for k in range(1,20))
        flag = 2*hits>=min(map(len,train)) and 2*n>=min(map(len,held)) and n>null
        out[method] = dict(train_hits=hits,slope=slope,lag=lag,held_hits=n,max_rotation=null,flag=flag)
    return out


def score(a,b,end):
    """Integer microseconds, own-time halves, recording starts at zero."""
    return evaluate(a,[t*S for t in b],end,[2*t<end for t in b])


def streams(i):
    rng = random.Random(73190+i)
    a = []
    t = 0
    for _ in range(120):
        t += rng.randint(550000,1150000)
        a.append(t)
    end = t+1000000
    lag,slope = [-317,183,409][i%3],SLOPES[i%4]
    early = [2*t<end for t in a]
    exact = [v+lag*MS for v in drift.project(a,end,slope)]
    jitter = [v+rng.randint(-2500,2500)*S for v in exact]
    gaps = [y-x for x,y in zip(a,a[1:])]
    rng.shuffle(gaps)
    foil = [a[0]]
    for gap in gaps:
        foil.append(foil[-1]+gap)
    thin = lambda seq:[x for j,x in enumerate(seq) if j%4]
    arms = dict(exact=(exact,early),jitter=(jitter,early),thin=(thin(jitter),thin(early)),
                foil=([x*S for x in foil],[2*x<end for x in foil]))
    return a,end,lag,slope,arms


def main():
    rows,summary = [],defaultdict(list)
    for i in range(24):
        a,end,lag,slope,arms = streams(i)
        for arm,(b,early) in arms.items():
            for method,r in evaluate(a,b,end,early).items():
                error = (r['lag']-lag)*MS
                worst = max(abs(error),abs(error+(r['slope']-slope)*end))
                ok = arm!='foil' and r['flag'] and worst<=TOL
                rows.append((i,arm,method,r['train_hits'],r['slope'],r['lag'],r['held_hits'],
                             r['max_rotation'],int(r['flag']),int(ok)))
                for label in ('all',slope):
                    summary[arm,method,label].append((r['flag'],ok))
    blob = ''.join(','.join(map(str,row))+'\n' for row in sorted(rows))
    print(sha256(blob.encode()).hexdigest())
    with (HERE/'tie.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['arm','method','slope','trials','flags','correct'])
        for key,v in summary.items():
            out.writerow([*key,len(v),sum(x for x,_ in v),sum(y for _,y in v)])


if __name__ == '__main__':
    main()
