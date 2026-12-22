"""Post-score cascade and clock sensitivities. Same recordings."""
import csv
import sys
from statistics import fmean
from collections import defaultdict
from math import dist
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study import cat, tag, mean, avg, features, timing, evaluate, show, fit

root = Path(sys.argv[1])
_, old, _ = cat['read'](root/'DominicaCodas.csv')
rows = {n:old[str(n)+'i',n] for n in (7,8,9)}


def cascade(drop):
    groups = defaultdict(lambda:defaultdict(list))
    for n, pool in rows.items():
        available = [c for c in pool if c.day!=drop]
        names = cat['roster'](available)
        for c in available:
            if c.name in names:
                groups[n,c.name][c.day].append(c)
    profiles = {key:{d:avg(features(c) for c in calls) for d,calls in days.items()}
                for key,days in groups.items()}
    results = defaultdict(list)
    raw = []
    for (n,w),days in groups.items():
        daily = []
        for d,calls in days.items():
            templates = defaultdict(dict)
            for (k,u),values in profiles.items():
                templates[k][u] = avg(v for date,v in values.items() if date!=d)
            assert len(templates)==3
            counts = {k:avg(bank.values()) for k,bank in templates.items()}
            credits = []
            for c in calls:
                x = list(features(c))
                scores = []
                for a,b in [(0,3),(0,1),(2,3),(2,1)]:
                    choice = cat['pick']({k:dist(x[a],v[a]) for k,v in counts.items()})
                    joint, ident = 0,0
                    for k in choice:
                        winners = cat['pick']({u:dist(x[b],v[b]) for u,v in templates[k].items()})
                        h = (w in winners)/len(winners)/len(choice)
                        ident += h
                        joint += (n==k)*h
                    scores.extend([joint,ident])
                credits.append(scores+[1/(3*len(templates[n]))])
                raw.append(scores)
                if not drop:
                    show(f'joint {c.line} {n} {w}',scores)
            daily.append(mean(credits))
        results[n].append(mean(daily))
    if not drop:
        print('raw',list(map(sum,zip(*raw))))
        for n,v in sorted(results.items()):
            show(f'class {n}',mean(v))
    show(f'cascade {drop} {len(raw)}',mean(mean(v) for v in results.values()))


cascade(None)
for day in sorted({c.day for pool in rows.values() for c in pool if c.name in cat['roster'](pool)}):
    cascade(day)

path = root/'roles.csv'
data = tag['read'](path,tag['DEV'],retagged=True,collapse_zeros=True)
with path.open(encoding='utf-8-sig') as f:
    meta = dict(enumerate(csv.DictReader(f),2))
for rec in ('sw061b002_14375','sw085a001_1109','sw085a002_9376'):
    del data[rec]
cases,_ = timing(data,meta,0)
clean = []
for r in cases:
    rec,i,*_ = r[4]
    a,x = data[rec][i]
    if not any(abs(t-z)<=2*tag['MS'] for b,v in data[rec].values() if b!=a
               for z in v for t in (x[0],x[-1])):
        clean.append(r)
evaluate('shape-clean',clean)
# Hold the two dates together for fitting, keep equal weight per date for scoring.
for sample in [cases,clean]:
    scores = []
    for day in sorted({r[0] for r in sample}):
        exclude = {'078','085'} if day in ('078','085') else {day}
        train = [r for r in sample if r[0] not in exclude]
        test = [r for r in sample if r[0]==day]
        scores.append([fmean(abs(r[1]-p) for r,p in zip(test,fit(train,test,k,8)))
                       for k in range(3)])
    show(f'FORK together {len(sample)}',mean(scores))
