"""One fixed repeat per unit and catalogue pair. Standard library."""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import csv
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from id_verification import load

groups = load(Path(sys.argv[1]))
names = defaultdict(list)
for (k,d,n) in groups:
    names[k,d].append(n)
days = defaultdict(lambda: defaultdict(set))
for (k,d), ids in names.items():
    for a,b in combinations(sorted(ids),2):
        days[k[0],a,b][d].add(k)

tests = defaultdict(list)
for pair, calendar in sorted(days.items()):
    options = defaultdict(list)
    for end in sorted(calendar):
        for start in sorted(calendar):
            if start>end:
                continue
            for y,x in product(sorted(calendar[end]), sorted(calendar[start])):
                if start==end:
                    if x<y:
                        options['type'].append((start,end,x,y))
                elif x==y:
                    options['day'].append((start,end,x,y))
                else:
                    options['both'].append((start,end,x,y))
                    if y in calendar[start]:
                        options['matched_cross'].append((start,end,x,y))
                        options['matched_same'].append((start,end,y,y))
    for label, rows in options.items():
        tests[label].append((*pair,*rows[0]))
print('pairs with any shared cell',len(days))
for label,rows in tests.items():
    print(label,'pairs',len(rows),'target days',len({r[4] for r in rows}),
          'days',len({d for r in rows for d in r[3:5]}),'units',sorted(set(r[0] for r in rows)))
if '--support' in sys.argv:
    raise SystemExit

scores = []
for label,rows in tests.items():
    values = []
    for unit,a,b,t,d,x,y in rows:
        series = [groups[k,z,n] for k,z in [(x,t),(y,d)] for n in (a,b)]
        ma,mb,na,nb = [mean(v[-1] for v in obs) for obs in series]
        diff = (ma-mb)*(na-nb)
        sign = int(diff>0)-int(diff<0)
        values.append((a,b,t,d,sign))
        scores.append(dict(test=label,unit=unit,a=a,b=b,early=t,late=d,x=x[1],nx=x[2],y=y[1],ny=y[2],
                           counts=' '.join(str(len(s)) for s in series),early_a=ma,early_b=mb,
                           late_a=na,late_b=nb,agreement=(1+sign)/2))
    days = sorted({z for a,b,t,d,s in values for z in (t,d)})
    names = sorted({z for a,b,t,d,s in values for z in (a,b)})
    total = sum(v[-1] for v in values)
    print(label,'credit',(len(values)+total)/2,'/',len(values))
    if label!='type':
        tails = 0
        for flips in product([-1,1],repeat=len(days)):
            f = dict(zip(days,flips))
            tails += sum(f[t]*f[d]*s for a,b,t,d,s in values)>=total
        print('date flip upper tail',tails,2**len(days),tails/2**len(days))
    for group in (days,names):
        drop = [mean((v[-1]+1)/2 for v in values if z not in v[:4]) for z in group]
        print('omit',group[0], 'through',group[-1], 'range', min(drop),max(drop))
with (here/'id-pacerevisit-trials.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=scores[0],lineterminator='\n')
    w.writeheader()
    w.writerows(scores)
