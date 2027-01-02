"""Brute-force the frozen small-cluster assignments independently."""
from collections import Counter, defaultdict
import csv
from itertools import permutations, product
from pathlib import Path

here = Path(__file__).parent
with (here/'id-tagtime-scores.csv').open() as f:
    rows = list(csv.DictReader(f))
with (here/'id-tagtime-permutations.csv').open() as f:
    expected = list(csv.DictReader(f))
for c in ('1','2'):
    for key in ('selected','later'):
        groups = defaultdict(list)
        for r in rows:
            if r['channel']==c and r['chosen']=='1' and (key=='selected' or int(r['k'])>2):
                groups[r['cluster']].append(r)
        counts = []
        for sub in groups.values():
            assignments = set(permutations(int(r['k']) for r in sub))
            counts.append([sum(int(r['b'+str(k)]) for r,k in zip(sub,order)) for order in assignments])
        exact = Counter(map(sum,product(*counts)))
        assert exact=={int(r['hits']):int(r['assignments']) for r in expected
                       if r['channel']==c and r['group']==key}
        print(c,key,sum(exact.values()),'assignments checked')
