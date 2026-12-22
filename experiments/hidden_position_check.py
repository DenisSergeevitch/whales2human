"""Independent scalar scores using clock deletion and midpoint insertion."""
from collections import Counter
import csv
from datetime import date
from decimal import Decimal
from itertools import accumulate, pairwise
from math import fsum, isclose, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hidden_position as main


def rows(key,path):
    result, exclude = [], set()
    with path.open(encoding="utf-8-sig",newline="") as source:
        reader = csv.reader(source)
        next(reader)
        for i,row in enumerate(reader,2):
            try:
                if key=="S01":
                    day = date(*reversed(list(map(int,row[1].replace("-","/").split("/")))))
                    n, gaps = int(row[2]),row[4:10]
                else:
                    day = date.fromisoformat(row[6])
                    if row[4].strip() in ("","GAL"):
                        exclude.add(day.isoformat())
                    n, gaps = int(row[10]),row[12:18]
                if n>=7:
                    v = list(map(Decimal,gaps))
                    if min(v)>0:
                        result.append((day.isoformat(),i,v))
            except ValueError:
                continue
    sizes = Counter(r[0] for r in result)
    return [r for r in result if sizes[r[0]]>=2],exclude


def losses(t):
    v = [float((b-a)/t[-1]) for a,b in pairwise(t)]
    out = []
    for x in (v,list(map(log,v))):
        delta = [b-a for a,b in pairwise(x)]
        for changes in (delta,[b-a for a,b in pairwise(delta)]):
            out.extend([fsum(map(abs,changes)),fsum(y*y for y in changes),max(map(abs,changes))])
        skip = [abs(a-b) for a,b in zip(x,x[2:])]
        out.extend([fsum(skip),fsum(y*y for y in skip)])
    out.append(fsum(abs(b-a)/(a+b) for a,b in pairwise(v)))
    return out


def choose(t):
    options = []
    for i,(a,b) in enumerate(pairwise(t),1):
        trial = t[:i]+[(a+b)/2]+t[i:]
        options.append([-float((b-a)/t[-1]),*losses(trial)])
    for costs in zip(*options):
        optimum = min(costs)
        winners = [isclose(x,optimum,abs_tol=1e-14,rel_tol=1e-12) for x in costs]
        yield [int(w)/sum(winners) for w in winners]


def verify(key,path):
    d, lines, g, omit = main.read(key,path)
    data, excluded = rows(key,path)
    assert excluded==omit
    assert [(day,line) for day,line,_ in data]==list(zip(d,lines))
    assert np.array_equal([[float(u) for u in gap] for _,_,gap in data],g)
    clocks = [list(accumulate(v,initial=Decimal(0))) for _,_,v in data]
    checked = []
    for j in range(1,6):
        choices = [list(choose(t[:j]+t[j+1:])) for t in clocks]
        truth = np.array(choices).transpose(0,2,1)
        np.testing.assert_array_equal(truth,main.choose(main.erase(g,j-1)))
        checked.append(truth[:,j-1,:])
    correct = np.transpose(checked,(1,0,2))
    labels = (key,"noGAL") if key=="S02" else (key,)
    for label in labels:
        days = sorted(set(d)-(excluded if label=="noGAL" else set()))
        use = np.isin(d,days)
        table = np.array([correct[d==day].mean(0) for day in days])
        expected = main.summarize(label,d[use],lines[use],correct[use])
        delta = table[:,:,1:]-table[:,:,:1]
        gains = delta.mean(1)
        samples = np.random.default_rng(4751).choice(len(days),(19999,len(days)))
        weights = np.array([np.bincount(row,minlength=len(days)) for row in samples])
        bounds = np.quantile((weights@gains)/len(days),.05/34,axis=0)
        omitted = np.stack([np.delete(gains,j,0).mean(0) for j in range(len(days))])
        got = gains.mean(0),bounds,omitted.min(0),delta[:,1:4].mean((0,1))
        np.testing.assert_allclose(got,expected,atol=1e-13,rtol=0)
        print("checked",label,len(days),int(use.sum()),"days and calls")
    return len(d)*5*18


if __name__=="__main__":
    count = sum(verify(key,path) for key,path in zip(main.FILES,main.arguments()))
    print("checked choices",count)
