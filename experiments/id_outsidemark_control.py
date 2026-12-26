"""Count opportunities in the already scored 14 peaks. No acoustic re-ranking."""
import csv
from pathlib import Path


here = Path(__file__).resolve().parent
with (here/'id-outsidemark-decisions.csv').open() as f:
    data = list(csv.DictReader(f))
modes = {'strongest':(0,7),'before':range(7),'after':range(7,14),'both':range(14),
         'uniform':range(14),'one_linked':(0,7,1,8,2,9,3,10,4,11,5,12,6,13)}


def counts(rows,key,mode):
    calls = verified = substitutions = 0
    for r in rows:
        positions = r['picked'].split()
        assert positions == [str(i) for i in range(1,15)]
        selected = [positions[i] for i in modes[mode]]
        confirmed = set(r[key+'_picks'].split())
        linked = set(r['linked'].split())
        assert (confirmed | linked).issubset(positions)
        if mode=='one_linked':
            selected = [s for s in selected if s in linked][:1]
        ok = confirmed.intersection(selected)
        def value(group):
            return len(group)/14 if mode=='uniform' else int(bool(group))
        if r['kind']=='natural':
            calls += value(ok)
            verified += value(ok & linked)
        else:
            substitutions += value(ok)
    return [round(x,5) for x in (calls,verified,substitutions)]


print('panel subset n_natural n_substitutions mode [retained verified substitutes] for radius then nearest')
for panel in ('Remote','S04'):
    rows = [r for r in data if r['panel']==panel]
    for fields in ((),('active',),('internal',),('active','internal')):
        sub = [r for r in rows if all(int(r[k]) for k in fields)]
        n = sum(r['kind']=='natural' for r in sub)
        for mode in modes:
            print(panel,'+'.join(fields) or 'all',n,len(sub)-n,mode,
                  *counts(sub,'spectrum',mode),*counts(sub,'nearest',mode))
