"""Reproduce the conditional means by cycling truth vectors through each stratum."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

data = [r for r in read(Path(sys.argv[1])) if r['pool']=='between' and r['oracle']=='0']
summary = read(Path(__file__).with_name('id-pcmalignment-summary.csv'))
for row in summary:
    if row['scope']!='total':
        continue
    chosen = [r for r in data if (row['panel']=='all' or r['clip']==r['component'])
              and (row['rule']=='forced' or r['accepted']=='1')]
    groups = defaultdict(lambda:defaultdict(list))
    for r in chosen:
        key = (r['a'],)
        if row['joint']=='1':
            key = tuple(sorted(t['a'] for t in chosen if t['clip']==r['clip']))
        groups[r['b'],key][r['clip']].append(r)
    means = []
    for method in ('raw','adjusted'):
        total = 0
        for group in groups.values():
            vectors = list(group.values())
            n = len(vectors)
            total += sum(r[method+'_name']==vectors[(i+shift)%n][0]['actual']
                         for shift in range(n) for i,v in enumerate(vectors) for r in v)/n
        assert abs(float(row[method+'_expected'])-total)<1e-6
        means.append(round(total,6))
    print(row['panel'],row['rule'],row['joint'],*means)
