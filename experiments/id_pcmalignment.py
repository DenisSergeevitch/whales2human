"""Fixed-margin accounting for frozen #2503 catalogue predictions."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import linear_sum_assignment

here = Path(__file__).resolve().parent


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key, rows):
    with (here/f'id-pcmalignment-{key}.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


features = read(here/'id-pooledlag-features.csv','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')
edges = read(Path(sys.argv[1]),'2a9a0c14138c52f5b766816dad8da01102d04c45bfc88bea74ec0f5bfbd84aae')
source = read(Path(sys.argv[2]),'cb720c00d4e467889870b3df759f63d69d67694d9243555dcd886ec5b0a8b5d5')
clips = {r['clip']:r for r in features}
blocks = {c:{c} for c in clips}
for edge in edges:
    merged = blocks[edge['a']]|blocks[edge['b']]
    for c in merged:
        blocks[c] = merged
data = [r for r in source if r['pool']=='between' and r['oracle']=='0']
assert len(data)==len({(r['a'],r['clip']) for r in data})==236
assert sum(int(r['accepted']) for r in data)==85
for r in data:
    c = r['clip']
    assert min(map(int,blocks[c]))==int(r['component'])
    assert {clips[t]['day'] for t in blocks[c]}=={r['b']}
    assert clips[c]['label']==r['actual']
    for k in ('raw','adjusted'):
        assert (clips[r[k]]['day'],clips[r[k]]['label'])==(r['a'],r[k+'_name'])


def group(rows, fields):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[f] for f in fields)].append(r)
    return groups


def strata(rows, joint):
    if not joint:
        return list(group(rows,['a','b']).values())
    byclip = group(rows,['clip'])
    groups = defaultdict(list)
    for g in byclip.values():
        groups[g[0]['b'],tuple(sorted(r['a'] for r in g))].extend(g)
    return list(groups.values())


def analyze(rows, joint):
    totals = Counter()
    for g in strata(rows,joint):
        vectors = list(group(g,['clip']).values())
        truths = [v[0]['actual'] for v in vectors]
        n = len(vectors)
        counts = Counter(truths)
        assert all(len(v)*n==len(g) for v in vectors)
        totals['strata'] += 1
        totals['variable_truth'] += len(counts)>1
        for method in ('raw','adjusted'):
            field = method+'_name'
            for r in g:
                p = r[field]
                hit = int(p==r['actual'])
                expected = Fraction(counts[p],n)
                totals[method+'_hits'] += hit
                totals[method+'_expected'] += expected
                totals[method+'_excess'] += hit-expected
                if p=='5560':
                    totals[method+'_5560'] += hit-expected
        def gain(v,t):
            return sum(int(r['adjusted_name']==t)-int(r['raw_name']==t) for r in v)
        m = np.array([[gain(v,t) for t in truths] for v in vectors])
        totals['trace'] += int(m.trace())
        totals['mean'] += Fraction(int(m.sum()),n)
        lo,hi = [int(m[linear_sum_assignment(m,maximize=b)].sum()) for b in (False,True)]
        totals['minimum'] += lo
        totals['maximum'] += hi
        totals['variable_gain'] += lo!=hi
    totals['gain'] = totals['adjusted_hits']-totals['raw_hits']
    totals['expected_gain'] = totals['adjusted_expected']-totals['raw_expected']
    totals['excess_gain'] = totals['gain']-totals['expected_gain']
    assert totals['gain']==totals['trace'] and totals['expected_gain']==totals['mean']
    if not rows:
        return {}
    fields = ['strata','variable_truth','variable_gain','raw_hits','raw_expected','raw_excess',
              'adjusted_hits','adjusted_expected','adjusted_excess','gain','expected_gain',
              'excess_gain','minimum','maximum','raw_5560','adjusted_5560']
    return {f:round(float(totals[f]),6) if isinstance(totals[f],Fraction) else totals[f] for f in fields}


summary = []
for panel in ('all','one'):
    chosen = [r for r in data if panel=='all' or r['clip']==r['component']]
    for rule in ('forced','gate'):
        rows = [r for r in chosen if rule=='forced' or r['accepted']=='1']
        groups = {'total':rows,'noFeb1':[r for r in rows if r['a']!='2005-02-01']}
        for b in sorted({r['b'] for r in data}):
            groups['b='+b] = [r for r in rows if r['b']==b]
            groups['drop='+b] = [r for r in rows if r['b']!=b]
        for (a,b),g in group(chosen,['a','b']).items():
            groups[a+'/'+b] = [r for r in g if rule=='forced' or r['accepted']=='1']
        for joint in (0,1):
            for scope,g in groups.items():
                summary.append(dict(panel=panel,rule=rule,joint=joint,scope=scope,n=len(g),
                                    clips=len({r['clip'] for r in g}),blocks=len({r['component'] for r in g}),
                                    **analyze(g,joint)))
write('summary',summary)
