"""T-976. Direct marks, circular differences, absolute-time windows and held-out predictions."""

from collections import Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from io import StringIO
from itertools import pairwise
from math import cos, degrees, dist, fsum, log, log1p, remainder, sin, tau
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parent))
import path_rivals as study


def derive(ticks):
    # Independently rebuild paths by summing changes from each cutoff.
    # Pressure is in the recorded unit, angles in degrees.
    prior, target, history, totals = [], [], [], []
    steps = [dist(u[0],v[0]) for u,v in pairwise(ticks[60:121])]
    totals.append(log1p(fsum(steps)))
    for k in range(1,5):
        delta = [b[k]-a[k] for a,b in pairwise(ticks)]
        if k>1:
            delta = [remainder(v,tau) for v in delta]
        totals.append(log1p(fsum(map(abs,delta[60:120]))))
        if k>1:
            delta = list(map(degrees,delta))
        z = ticks[120][k]
        history.extend([sin(z),cos(z)] if k==4 else [degrees(z) if k>1 else z])
        history.extend([fsum(delta[60:120]),fsum(map(abs,delta[60:120]))])
        for j,out in [(60,prior),(120,target)]:
            past = delta[j-60:j]
            nxt = delta[j:j+60]
            full, short = fsum(past)/60, fsum(past[-10:])/10
            rows = []
            for h in range(1,61):
                true = fsum(nxt[:h])
                offsets = [h*full,fsum(past[:h]),-fsum(past[-h:]),h*short]
                rows.append([abs(true)-abs(true-a) for a in offsets])
            out.extend(fsum(column)/60 for column in zip(*rows))
    return prior,target,history,log1p(max(steps)),totals


def rebuild(args):
    with (args.data/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        source = dict(enumerate(csv.DictReader(f),2))
    data,stats = [],Counter()
    last = None
    ids = set()
    overlap = through = 0
    largest = 0.
    for case in study.cases(args.data,args.manifest):
        day,p,a,raw,acc = case
        valid = study.make(*case)
        ids.add(p.identity)
        overlap += p.end>=a.start
        through += p.end>=a.start+sum(a.gaps[:3])
        current = source[a.row]
        tag = current["Tag"]
        assert source[p.row]["REC"]==current["REC"]
        if tag!=last:
            path = args.data/"S06"/f"sw{day[2:4]}_{tag[2:]}prh10.mat"
            chans = loadmat(path,squeeze_me=True,variable_names=["A","p","pitch","roll","head"])
            last = tag
        def marks(index):
            r = source[index]
            return [Decimal(r[k]).quantize(Decimal(".0000001")) for k in ("TsTo","ICI1","ICI2","ICI3")]
        t,*old = marks(p.row)
        s,*now = marks(a.row)
        j = int(10*(s+sum(now)))
        def window(start):
            return [(list(map(float,chans["A"][i])),*(float(chans[k][i]) for k in ("p","pitch","roll","head")))
                    for i in range(start,start+181)]
        prior,target,context,maximum,totals = derive(window(j-120))
        u,v,w = [log(b/o) for b,o in zip(now,old)]
        split = (now[0]<old[0] and now[2]>old[2]) or (now[0]>old[0] and now[2]<old[2])
        first = abs(log(now[0]*old[1]/(old[0]*now[1])))
        last = abs(log(now[1]*old[2]/(old[1]*now[2])))
        change = abs(log(now[2]*old[0]/(old[2]*now[0])))
        cue = [min(u,v,w,-u,-v,-w),-change,change*split,first-last]*4
        hist = list(map(log,[s-t,sum(old),sum(now)]+old+now))+context+[maximum]
        row = day,(p.row,a.row),hist+totals,cue,target,prior
        for x,y in zip(row[2:],valid[2:]):
            error = float(max(abs(np.subtract(x,y))))
            assert error<1e-9,(row[1],error)
            largest = max(largest,error)
        data.append((row,valid))
        stats[current["REC"]]+=1
    print("windows",2*len(data),"recordings",len(stats),"feature discrepancy",largest)
    print("wearer IDs",len(ids),"P at A onset",overlap,"P at cutoff",through)
    return data


def audit(items,key,j,thin):
    days = [r[0] for r,_ in items]
    # Independently use the shared controls plus just acceleration and current channel travel.
    raw = [r[2][:-4]+[r[2][j//4-4],r[5][j],r[3][j]] for r,_ in items]
    y = [r[4][j] for r,_ in items]
    n, dates, slopes = [], [], []
    def compare(day,idx,baseline,added,swapped,scores):
        train = [i for i,d in enumerate(days) if d!=day]
        y0 = [y[i] for i in train]
        def refit(k):
            x = np.array([raw[i][:k] for i in train])
            scale = x.std(0)
            scale[scale<1e-12] = 1
            penalty = np.diag(np.r_[0,np.sqrt(10)*scale])
            lhs = np.vstack((np.c_[np.ones(len(x)),x],penalty))
            rhs = np.r_[y0,np.zeros(len(penalty))]
            q,r = np.linalg.qr(lhs)
            return np.linalg.solve(r,q.T@rhs)
        before,after = refit(-1),refit(None)
        slopes.append(after[-1]*np.std([raw[i][-1] for i in train]))
        mid = median(y0)
        daily = []
        for z,i in enumerate(idx):
            v = [1]+raw[i]
            first,last = v[:-1]@before,v@after
            shifts = [(v[:-1]+[raw[k][-1]])@after for k in idx if k!=i]
            alt = [abs(first-y[i]),abs(last-y[i]),abs(mid-y[i]),abs(items[i][0][5][j]-y[i]),
                   abs(y[i]),fsum(abs(b-y[i]) for b in shifts)/len(shifts)]
            daily.append(alt)
            actual = [baseline[z],added[z],*swapped[z],*scores[z]]
            expected = [first,last,*shifts,*alt]
            diff = max(abs(np.subtract(actual,expected)))
            assert diff<1e-8,(day,key,i,diff)
            n.append((diff,len(shifts)))
        dates.append([fsum(col)/len(idx) for col in zip(*daily)])
    with redirect_stdout(StringIO()):
        got = study.evaluate([r for _,r in items],key,j,thin,audit=compare)
    # Verify signs, losses and decision bounds by resampling date counts.
    m = len(dates)
    gains = np.array([[row[k]-row[1] for k in (0,2,3,4,5)] for row in dates])
    draws = np.random.default_rng(45966).integers(m,size=(9999,m))
    weights = np.column_stack([(draws==j).sum(1) for j in range(m)])/m
    lower = np.percentile(weights@gains,2.5,axis=0).min()
    omission = min(np.delete(gains,j,axis=0).mean(0).min() for j in range(m))
    losses = [fsum(col)/m for col in zip(*dates)]
    slope = fsum(slopes)/m
    want = [*losses,slope,sum(gains[:,0]>0),lower,omission]
    np.testing.assert_allclose(want,got[3:-1],atol=1e-8,rtol=0)
    assert got[-1]=="fail" and (slope<=0 or min(gains.mean(0))<=0)
    return n


def main():
    # Exact linear path across the heading wrap. Retracing doubles error.
    path = np.arange(121.)-60
    angles = np.radians((path+179+180)%360-180)
    got = study.gains(np.vstack([path,angles,angles,angles]))
    np.testing.assert_allclose(got,[30.5,30.5,-30.5,30.5]*4,atol=1e-10,rtol=0)
    data = rebuild(study.arguments())
    for thin in (False,True):
        # Work backwards, keeping the earliest window for each P.
        chosen = {}
        for i in reversed(range(len(data))):
            earlier,intervening = data[i][0][1]
            chosen[earlier if thin else intervening] = i
        days = Counter(data[i][0][0] for i in chosen.values())
        rows = [data[i] for i in sorted(chosen.values()) if days[data[i][0][0]]>=2]
        assert [v for _,v in rows]==study.select([v for _,v in data],thin)
        checks = [out for j,k in enumerate(study.KEYS) for out in audit(rows,k,j,thin)]
        print("thin",thin,"observations",len(checks),"substitutions",sum(n for _,n in checks),
              "max discrepancy",max(d for d,_ in checks))


if __name__=="__main__":
    main()
