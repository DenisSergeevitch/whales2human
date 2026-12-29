"""Aggregate depth target tests. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import assignment
import inputs
import windows


def means(results,key,index):
    bydate = [F(getattr(r,key)[index],1000*max(1,r.n)) for r in results]
    total = sum(bydate)
    m = len(bydate)
    return (total/m,(total-max(bydate))/(m-1),(total-min(bydate))/(m-1))


def fmt(v):
    return ' '.join(f'{float(x):+.6f}' for x in v)


def summary(name,results):
    print(name,'varying',sum(r.varying for r in results),
          'dates meeting first three, all four',sum(r.support() for r in results),
          sum(r.support(4) for r in results))
    for j,key in enumerate(('later','less prior','less own','less shared')):
        low = means(results,'lower',j)
        high = means(results,'upper',j)
        observed = means(results,'observed',j)
        print(key,'observed',fmt(observed),'smallest',fmt(low),'largest',fmt(high))


def flags(rows):
    counts = [0,0]
    for w in rows:
        for i,(a,b) in enumerate((w.before,w.after)):
            s = (w.target>a)-(w.target<a)
            counts[i] += s*(b-a)!=abs(a-w.target)-abs(b-w.target)
    return counts


def report(collection):
    counters = [Counter(),Counter()]
    pairs = []
    for tags,off,sound in collection:
        pair = windows.groups(tags,off)
        counters[sound].update(c.read(0)[0] for arm in pair for c in arm)
        pairs.append(pair)
    panel = [windows.fixed(p) for p in pairs]
    for name,c in zip(['camera','sound'],counters):
        print(name,'Focal',sum(c.values()),sorted(c.items()))
    print('eligibility by date, sorted',sorted(sum(map(len,b)) for b in panel))
    print('disjoint windows within direction',sum(windows.disjoint(arm) for p in panel for arm in p))
    print('projection differences prior and later',*flags(w for b in panel for arm in b for w in arm))
    for name,options in [('primary',{}),('history',dict(strict=True)),
                         ('ideal',dict(ideal=True)),('ideal history',dict(strict=True,ideal=True)),
                         ('projection',dict(signed=True)),('zero guard',dict(guard=False))]:
        summary(name,[assignment.day(b,**options) for b in panel])
    return pairs


if __name__ == '__main__':
    report(inputs.load(*map(Path,sys.argv[1:])))
