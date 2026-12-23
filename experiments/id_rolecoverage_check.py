"""Recount all nearest hits with scalar distances, report level pairs."""
from collections import Counter
import csv
from pathlib import Path
import sys

here = Path(__file__).parent
with open(sys.argv[1]) as f:
    data = {(r['second'],r['channel']):r for r in csv.DictReader(f)}
summary = Counter()
with (here/'id-rolecoverage-decisions.csv').open() as f:
    for r in csv.DictReader(f):
        src = data[r['second'],r['channel']]
        t = list(map(int,src['targets'].split()))
        k = len(t) if r['method']=='given' else int(src['gap'])
        credits = [0.]*len(t)
        for p in list(map(int,src['picks'].split()))[:k]:
            dist = [abs(p-v) for v in t]
            if min(dist)<=240:
                for i,d in enumerate(dist):
                    if d==min(dist):
                        credits[i] += 1/dist.count(d)
        assert credits==list(map(float,r['credits'].split()))
        if r['pair1']:
            pair = tuple(credits[t.index(int(r[key]))] for key in ('pair1','pair0'))
            summary[r['channel'],r['method'],pair]+=1
print(summary)
