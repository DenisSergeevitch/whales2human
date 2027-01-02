"""Partial identification of wrong-name risk under unknown S24G links."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from math import dist
from pathlib import Path

here = Path(__file__).resolve().parent
base = Path(sys.argv[1])
ref = runpy.run_path(str(here / 'caller-by-type/run.py'))
_, named, _ = ref['read'](base / 'S01/DominicaCodas.csv')
pair = {'6070', '6068'}
adult = set('5722 5560 5561 5130 5563 5978 5979 5981 5987 5562 6058 5151'.split())
rows = []
copies = Counter()
with (base / 'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        day = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date()
        if day.year not in (2005, 2007, 2008, 2009, 2010):
            continue
        n = int(r['nClicks'])
        gaps = tuple(float(r[f'ICI{i}']) for i in range(1, n))
        c = ref['Call'](line, day.isoformat(), r['Unit'], r['IDN'], gaps)
        copies[c.day, gaps] += 1
        rows.append((c, r['CodaType'], n, float(r['Duration'])))
visible = {(c.day,k,n) for c,k,n,d in rows if c.name=='6070/6068'}
assert all(not pair.intersection(c.name for c in v) for v in named.values())


def gallery(day, k, n):
    train = [c for c in named[k,n] if c.day < day]
    ids = ref['roster'](train)
    daily = defaultdict(list)
    for c in train:
        if c.name in ids:
            daily[c.name,c.day].append(ref['features'](c)[0])
    centers = {i: ref['mean']([ref['mean'](v) for (a,d),v in daily.items() if a==i])
               for i in ids}
    return centers, Counter(c.name for c in train if c.name in ids)


def score(c, k, n, duration):
    centers, freq = gallery(c.day,k,n)
    out = dict(day=c.day, kind=k, clicks=n, gallery='|'.join(sorted(centers)))
    good = (len(c.unit)==1 and c.unit.isalpha() and k and 'NOISE' not in k and
            3 <= n <= 10 and min(c.gaps)>0 and duration>0 and copies[c.day,c.gaps]==1)
    rhythm = majority = ()
    if good and len(centers)>=2:
        x = ref['features'](c)[0]
        rhythm = ref['pick']({i:dist(x,v) for i,v in centers.items()})
        majority = ref['pick']({i:-v for i,v in freq.items()})
    out.update(eligible=int(bool(good)), issued=int(bool(rhythm)))
    for mode, pred in [('rhythm',rhythm), ('majority',majority)]:
        out[mode] = '|'.join(pred)
        out[mode+'_adult_error'] = Fraction(len((set(pred)&adult)-{c.name}),len(pred) or 1)
    assert not pair.intersection(rhythm + majority)
    return out


def write(label, records):
    with (here/f'id-calfset-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


zero, known = [], []
for c,k,n,d in rows:
    if c.name=='0':
        zero.append((c.unit, k, score(c,k,n,d)))
    elif c.name=='6070/6068' or ((c.day,k,n) in visible and c in named[k,n]):
        known.append(dict(line=c.line, truth=c.name, **score(c,k,n,d)))
assert sum(r['truth']=='6070/6068' for r in known)==14
write('visible', known)
for day,k,n in sorted(visible):
    for pooled in (True,False):
        subset = [r for r in known if (r['day'],r['kind'],r['clicks'])==(day,k,n)
                  and (r['truth']=='6070/6068')==pooled]
        print(day, k, 'pooled' if pooled else 'named', len(subset),
              *(sum(r[key] for r in subset) for key in
                ('eligible','issued','rhythm_adult_error','majority_adult_error')))

bounds = []
unit_f = [(k,r) for u,k,r in zero if u=='F']
for assumption, groups in [
        ('all', [(146,[r for u,k,r in zero])]),
        ('F', [(146,[r for k,r in unit_f])]),
        ('F_counts', [(128,[r for k,r in unit_f if k and 'NOISE' not in k]),
                      (18,[r for k,r in unit_f if not k or 'NOISE' in k])])]:
    for metric in ('issued','rhythm_adult_error','majority_adult_error','paired_difference'):
        lo = hi = 0
        for size, pool in groups:
            assert len(pool)>=size
            vals = sorted(r['rhythm_adult_error']-r['majority_adult_error']
                          if metric=='paired_difference' else r[metric] for r in pool)
            lo += sum(vals[:size])
            hi += sum(vals[-size:])
        bounds.append(dict(group=assumption,sizes='|'.join(str(len(v)) for s,v in groups),
                           metric=metric,low=lo,high=hi))
write('bounds', bounds)
