"""Recount all nearest hits and level pairs from the verified worksheet."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import accumulate
from math import isclose, log10
from pathlib import Path
import sys

here = Path(__file__).parent
root, saved = map(Path, sys.argv[1:])


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


sheet = checked(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
marks = defaultdict(list)
for row in sheet:
    if row['Tag']!='sw061b':
        continue
    flag = int(float(row['Focal']))
    assert flag in (0,1) and flag==int(row['Whale']=='1')
    gaps = []
    for j in range(1,min(41,int(float(row['nClicks'])))):
        gap = float(row[f'ICI{j}'] or 0)
        if gap<=0:
            break
        gaps.append(gap)
    for t in accumulate(gaps,initial=float(row['TsTo'])):
        sec,offset = divmod(round(t*120000),120000)
        marks[str(sec)].append((offset,flag))

data = checked(saved,'1c375bf3ce9d492f7e9a1ec9b11d13033c71fff367db6aac6145b3b2dade3c1d')
lookup = {(r['second'],r['channel']):r for r in data}
assert len(data)==len(lookup)==278
expected = {(s,c,m) for s,c in lookup for m in ('gap','given')
            if len({role for _,role in marks[s]})==2}
assert len(expected)==264
summary = Counter()
for r in checked(here/'id-rolecoverage-decisions.csv',
                 '9bfea43140abce2d9d4658ac2adea713e3d44b3d8edda4ee9cc4906098280cb0'):
    s,c,m = r['second'],r['channel'],r['method']
    expected.remove((s,c,m))
    src = lookup[s,c]
    t,roles = zip(*sorted(marks[s],key=lambda pair:pair[0]))
    assert len(t)==int(src['entries'])
    k = len(t) if m=='given' else int(src['gap'])
    credits = [0.]*len(t)
    for p in list(map(int,src['picks'].split()))[:k]:
        dist = [abs(p-v) for v in t]
        if min(dist)<=240:
            for i,d in enumerate(dist):
                if d==min(dist):
                    credits[i] += 1/dist.count(d)
    assert credits==list(map(float,r['credits'].split()))
    for flag in (0,1):
        assert roles.count(flag)==int(r[f'n{flag}'])
        assert sum(v for v,f in zip(credits,roles) if f==flag)==float(r[f'hit{flag}'])
    levels = list(map(float,r['rms'].split()))
    assert len(levels)==len(t)
    isolated = [i for i,v in enumerate(t) if levels[i]>0 and sum(abs(w-v)<=1200 for w in t)==1]
    matches = [(abs(20*log10(levels[a]/levels[b])),a,b)
               for a in isolated if roles[a] for b in isolated if not roles[b]]
    db,a,b = min(matches,default=(float('inf'),None,None))
    assert bool(r['pair_db'])==(db<=3)
    if db<=3:
        assert isclose(db,float(r['pair_db']),abs_tol=1e-12)
        assert credits[a]-credits[b]==float(r['pair_diff'])
        summary[c,m,(credits[a],credits[b])] += 1
assert not expected
print(summary)
