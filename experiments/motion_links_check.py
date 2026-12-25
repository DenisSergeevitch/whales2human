"""T-966. Direct marks, circular differences, absolute-time windows and held-out predictions."""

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
import motion_links as study


def derive(ticks):
    x = [dist(u[0],v[0]) for u,v in pairwise(ticks)]
    diffs = [x]
    for k in range(1,5):
        delta = [b[k]-a[k] for a,b in pairwise(ticks)]
        if k>1:
            delta = [remainder(v,tau) for v in delta]
        diffs.append(delta)
    totals,weights = [],[]
    for delta in diffs:
        path = list(map(abs,delta))
        total = fsum(path)
        totals.append(log1p(total))
        weights.append([fsum(path[j:j+10])/total if total else 1/6 for j in range(0,60,10)])
    answers = []
    xw = weights[0]
    for yw in weights[1:]:
        signs = []
        for i in range(6):
            for j in range(i):
                product = (xw[j]-xw[i])*(yw[j]-yw[i])
                signs.append(int(product>0)-int(product<0))
        answers.extend([1-fsum(abs(a-b) for a,b in zip(xw,yw))/2,
                        fsum((j+1)*(yw[j]-xw[j]) for j in range(6)),
                        sum(signs)/15,max(a*b for a,b in zip(xw,yw))])
    history = []
    for i,g in enumerate(diffs[1:],1):
        z = ticks[-1][i]
        history.extend([sin(z),cos(z)] if i==4 else [degrees(z) if i>1 else z])
        history.extend([degrees(fsum(g)),degrees(fsum(map(abs,g)))] if i>1
                       else [fsum(g),fsum(map(abs,g))])
    return answers,history,log1p(max(x)),totals


def rebuild(args):
    with (args.data/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        source = dict(enumerate(csv.DictReader(f),2))
    data,stats = [],Counter()
    last = None
    ids = set()
    overlap = through = flat = 0
    largest = 0.
    for case in study.cases(args.data,args.manifest):
        day,p,a,raw,acc = case
        valid = study.make(*case,maximum=not args.omit_maximum)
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
                    for i in range(start,start+61)]
        prior,context,maximum,totals = derive(window(j-60))
        target,_,_,future = derive(window(j+1))
        flat += (totals+future).count(0.)
        ratios = [log(b/u) for b,u in zip(now,old)]
        u,v,w = ratios
        cue = [min(ratios)-max(ratios),log(now[2]*old[0]/(old[2]*now[0])),
               -abs((v-u)-(w-v)),((v-u)+(v-w))/2]*4
        hist = list(map(log,[s-t,sum(old),sum(now)]+old+now))+context
        if not args.omit_maximum:
            hist.append(maximum)
        row = day,(p.row,a.row),hist+totals,cue,target,prior
        for x,y in zip(row[2:],valid[2:]):
            error = float(max(abs(np.subtract(x,y))))
            assert error<1e-9,(row[1],error)
            largest = max(largest,error)
        data.append((row,valid))
        stats[current["REC"]]+=1
    print("windows",2*len(data),"recordings",len(stats),"feature discrepancy",largest)
    print("wearer IDs",len(ids),"P at A onset",overlap,"P at cutoff",through,"flat channels",flat)
    return data


def audit(items,key,j,thin):
    days = [r[0] for r,_ in items]
    # Independently use the shared controls plus just X and the current Y travel.
    raw = [r[2][:-4]+[r[2][j//4-4],r[5][j],r[3][j]] for r,_ in items]
    y = [r[4][j] for r,_ in items]
    n = []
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
        mid = median(y0)
        for z,i in enumerate(idx):
            v = [1]+raw[i]
            first,last = v[:-1]@before,v@after
            shifts = [(v[:-1]+[raw[k][-1]])@after for k in idx if k!=i]
            alt = [abs(first-y[i]),abs(last-y[i]),abs(mid-y[i]),abs(items[i][0][5][j]-y[i]),
                   fsum(abs(b-y[i]) for b in shifts)/len(shifts)]
            actual = [baseline[z],added[z],*swapped[z],*scores[z]]
            expected = [first,last,*shifts,*alt]
            diff = max(abs(np.subtract(actual,expected)))
            assert diff<1e-8,(day,key,i,diff)
            n.append((diff,len(shifts)))
    with redirect_stdout(StringIO()):
        study.evaluate([r for _,r in items],key,j,thin,audit=compare)
    return n


def main():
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
