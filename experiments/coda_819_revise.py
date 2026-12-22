"""22 December 2026. Sensitivity of click allocation to count support and duplicate credit."""
import csv
import io
import math
import runpy
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import mean,median

here = Path(__file__).resolve()
public = here.stem.startswith("coda_")
with redirect_stdout(io.StringIO()):
    source = runpy.run_path(str(here.with_name("coda_819.py" if public else "main.py")))
    other = runpy.run_path(str(here.with_name("coda_819_check.py" if public else "check.py")))
    original = list(source['excerpts']())
    assert original==list(other['excerpts']())


def disputed():
    # T-71 same-date tag alignment from all rows, before looking at both Focal labels.
    dates = defaultdict(lambda:defaultdict(list))
    with Path(sys.argv[1]).open(newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            n = int(r['nClicks'])
            if not 3<=n<=41:
                continue
            gaps = tuple(F(r[f'ICI{k}'] or 0) for k in range(1,n))
            dates[r['Date'].replace('מרץ','03').replace('מאי','05')][r['Tag']].append((i,F(r['TsTo']),gaps,r['REC'],r['Focal']))
    bad,loose = set(),set()
    total = 0
    for groups in dates.values():
        for u,v in combinations(sorted(groups),2):
            candidates = []
            for a,b in product(groups[u],groups[v]):
                if len(a[2])!=len(b[2]):
                    continue
                delta = max(abs(x-y) for x,y in zip(a[2],b[2]))
                if 500*delta<1:
                    if a[-1]==b[-1]=='1.0':
                        loose.update([a[3],b[3]])
                    candidates.append((b[1]-a[1],delta,a,b))
            offsets = sorted(t[0] for t in candidates)
            band = max(([x for x in offsets if left<=x<=left+2] for left in offsets),
                       key=len,default=[])
            if len(band)<5:
                continue
            center = median(band)
            used = set()
            for gap,err,a,b in sorted(candidates,key=lambda e:(e[1],abs(e[0]-center))):
                if abs(gap-center)>1 or a[0] in used or b[0] in used:
                    continue
                used.update((a[0],b[0]))
                if a[-1]==b[-1]=='1.0':
                    total += 1
                    bad.update([a[3],b[3]])
    print('double credit link count',total)
    return bad,loose


def movable(rows):
    # H1 all reachable terminal differences under reassignment.
    a,b = [[n for w,n,d in rows if w==r] for r in (0,1)]
    total = sum(a+b)
    sums = [{0}]+[set() for _ in a]
    for n in a+b:
        for j in range(len(a),0,-1):
            sums[j] |= {s+n for s in sums[j-1]}
    h1 = {abs(total-2*s) for s in sums[-1]}
    # H2 variation in the loss itself under all legal rotations.
    h2 = set()
    for i,j in product(range(len(a)),range(len(b))):
        order = [iter(a[i:]+a[:i]),iter(b[j:]+b[:j])]
        diff = score = 0
        for r,_,_ in rows[:-1]:
            diff += (1-2*r)*next(order[r])
            score += abs(diff)
        h2.add(F(score,len(rows)-1))
    return [h1,h2],abs(len(a)-len(b))*mean(a+b)


def fmt(x):
    return ' '.join(f'{v:.7f}' for v in x)


aligned,bad = disputed()
groups = defaultdict(lambda:defaultdict(list))
for day,rec,near,rows in original:
    if rec in bad:
        print('flag',rec,rec in aligned)
    panel = 'dev' if day<'2015-04-01' else 'later'
    mixed = len({n for _,n,_ in rows})>1
    varies,baseline = movable(rows)
    print('support',panel,day,rec,int(mixed),int(rec in bad),*[len(s) for s in varies])
    main,check = list(source['scores'](rows)),list(other['scores'](rows))
    assert len(main)==len(check)
    for (j,x,y),(k,u,v) in zip(main,check):
        assert j==k and abs(x-u)<1e-8 and abs(y-v)<1e-8
        gain = (x-y)*(1 if j>2 else -1)
        print('case',panel,day,rec,j,fmt([x,y,gain]))
        modes = ['all']
        if rec not in aligned:
            modes.append('aligned')
        if rec not in bad:
            modes.append('clear')
        if mixed:
            modes.append('mixed')
        if j<=2 and len(varies[j-1])>1:
            modes.append('variable')
            if rec not in bad:
                modes.append('variableClear')
        for mode in modes:
            fields = [x,y,gain]
            if j==1:
                fields.extend([baseline,min(varies[0])])
            if j==2:
                fields.append(float(min(varies[1])))
            groups[panel,mode,j][day].append(fields)
for (panel,mode,j),days in sorted(groups.items()):
    data = {d:list(map(mean,zip(*v))) for d,v in sorted(days.items())}
    scores = list(map(mean,zip(*data.values())))
    omitted = []
    for d,v in data.items():
        print('date',panel,mode,j,d,len(days[d]),fmt(v))
        if len(days)>1:
            diff = mean(a[2] for key,a in data.items() if key!=d)
            omitted.append(diff)
            print('omit',panel,mode,j,d,fmt([diff]))
    print(panel,mode,j,sum(map(len,days.values())),len(days),fmt(scores),'range',
          fmt([min(omitted),max(omitted)]) if omitted else 'NA')

# Paired date bootstrap for H2, added after the second review.
# Use observed minus rotated, opposite to the improvement column above.
for panel in ('dev', 'later'):
    days = groups[panel, 'all', 2]
    differences = [mean(float(row[0] - row[1]) for row in rows)
                   for day, rows in sorted(days.items())]
    n = len(differences)
    distribution = sorted(sum(draw) / n for draw in product(differences, repeat=n))
    lo, hi = [distribution[math.ceil(p * len(distribution)) - 1] for p in (.025, .975)]
    print('H2 date bootstrap', panel, n, len(distribution), fmt([mean(differences), lo, hi]))
