"""Natural calls compete across membership classes. Masked calls ranked separately."""
import csv
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_lagconflict import HERE, load


def rank(rows, key, budget):
    if not budget:
        return [Fraction(0)]*len(rows)
    limit = sorted(key(r) for r in rows)[budget-1]
    weight = Fraction(budget-sum(key(r)<limit for r in rows), sum(key(r)==limit for r in rows))
    return [weight if key(r)==limit else Fraction(int(key(r)<limit)) for r in rows]


rows = load()
days = sorted({r['date'] for r in rows})
for day in days:
    for mask in (False,True):
        calls = [r for r in rows if r['date']==day and r['called'] and (r['category']=='mask')==mask]
        for r in calls:
            r['mutual'] = int(not r['tie'] and r['residual'] < r['rival'])
        budget = sum(r['mutual'] for r in calls)
        for method,key in [('near',lambda r:r['residual']),('margin',lambda r:-r['gap']),('random',lambda r:0)]:
            weights = rank(calls,key,budget)
            if sum(weights)!=budget:
                raise ValueError(day)
            for r,w in zip(calls,weights):
                r[method] = w
        if not mask:
            unique = {(r['file'],r['block'],r['event']) for r in calls if r['mutual']}
            if len(unique)!=budget:
                raise ValueError('reused B')


def report(label, selected):
    for method in ('called','mutual','near','margin','random'):
        count = [sum(r.get(method,0) for r in selected if r['category']==cat)
                 for cat in ('hit','wrong','outside','mask')]
        print(label,method,*(round(float(x),4) for x in [sum(count[:3])]+count))


print('selection rule natural_calls hits wrong_known outsider_calls masked_calls')
report('all',rows)
for day in days:
    report(day,[r for r in rows if r['date']==day])
    report('omit_'+day,[r for r in rows if r['date']!=day])
for name in sorted({r['file'] for r in rows}):
    report(name,[r for r in rows if r['file']==name])
with (HERE/'id-lagconflict-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=max(rows,key=len), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
