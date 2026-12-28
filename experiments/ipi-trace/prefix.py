"""Three-click event retrieval. Catalogue construction already saw all clicks."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import trace


def elapsed(row):
    try:
        x,y = (Decimal(row['ICI'+str(k)]) for k in (1,2))
    except InvalidOperation:
        return None
    if all(t.is_finite() and t>0 for t in (x,y)):
        return x,x+y


def rosters(path):
    raw = trace.read(path,trace.PINS[0])
    times = {i:elapsed(r) for i,r in enumerate(raw,2)}
    groups = defaultdict(list)
    for a,b,i,j,x,y in trace.links(path):
        groups[a,b].append((i,j,x,y))
        groups[b,a].append((j,i,y,x))
    for (a,b),rows in sorted(groups.items()):
        assert len({j for _,j,_,_ in rows})==len(rows)
        for i,j,x,_ in rows:
            pool = {}
            for _,k,_,z in rows:
                if times[i] and times[k]:
                    diff = [0]+[u-v for u,v in zip(times[i],times[k])]
                    width = max(diff)-min(diff)
                    if width<=Decimal('0.005'):
                        pool[k] = (width,sum(abs(u-v) for u,v in zip(x[:3],z[:3])))
            yield a,b,i,j,pool


def decide(pool,cuts=(None,None)):
    picks = []
    for c,cut in enumerate(cuts):
        v = min(d[c] for d in pool.values())
        ids = [k for k,d in pool.items() if d[c]==v]
        picks.append(ids[0] if len(ids)==1 and (cut is None or v<cut) else None)
    return (*picks,picks[0] if picks[0]==picks[1] else None)


def without(pool,target):
    return {k:d for k,d in pool.items() if k!=target}


def thresholds(data,g):
    train = [without(pool,j) for a,b,i,j,pool in data if a[:-1]!=g]
    return tuple(sorted(min(v[c] for v in p.values()) for p in train)[(len(train)-1)//20]
                 if train else 0 for c in (0,1))


def main(path):
    offered = list(rosters(path))
    data = [r for r in offered if len(r[-1])>=2]
    dates = sorted({a[:-1] for a,*_ in offered})
    counts,results = [],[]
    for g in dates:
        rows = [r for r in offered if r[0][:-1]==g]
        amb = [r for r in rows if len(r[-1])>=2]
        cuts = thresholds(data,g)
        counts.append(dict(group=g,queries=len(rows),empty=sum(not p for *_,p in rows),
                           single=sum(len(p)==1 for *_,p in rows),
                           missed=sum(j not in p for _,_,_,j,p in rows),
                           ambiguous=len(amb),ambiguous_missed=sum(j not in p for _,_,_,j,p in amb),
                           timing_cut=cuts[0],pulse_cut=cuts[1]))
        for gate,bounds in [('none',(None,None)),('trained',cuts)]:
            decisions = [(j,decide(p,bounds),decide(without(p,j),bounds)) for _,_,_,j,p in amb]
            for k,name in enumerate(('timing','pulse','agree')):
                correct = sum(f[k]==j for j,f,_ in decisions)
                hold = sum(f[k] is None for j,f,_ in decisions)
                results.append(dict(group=g,gate=gate,method=name,n=len(amb),correct=correct,
                    wrong=len(amb)-correct-hold,hold=hold,
                    substitutes=sum(d[k] is not None for j,f,d in decisions),
                    gain_vs_time=sum(f[k]==j!=f[0] for j,f,_ in decisions),
                    loss_vs_time=sum(f[0]==j!=f[k] for j,f,_ in decisions)))
    trace.write('prefix-support.csv',counts)
    trace.write('prefix.csv',results)
    for gate in ('none','trained'):
        for method in ('timing','pulse','agree'):
            rows = [r for r in results if r['gate']==gate and r['method']==method]
            print(gate,method,[sum(r[k] for r in rows) for k in list(rows[0])[3:]])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
