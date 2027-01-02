"""Recount issued rows from the recorded forward and reverse maxima."""
import csv
from collections import defaultdict
from pathlib import Path

folds = defaultdict(list)
with Path(__file__).with_name('id-pcmhub-decisions.csv').open() as f:
    for r in csv.DictReader(f):
        folds[r['schedule'],r['panel'],r['hidden'],r['a'],r['b']].append(r)
totals = defaultdict(list)
for key,rows in folds.items():
    fwd = [r for r in rows if float(r['score'])>=.80 and float(r['score'])>float(r['prior'])]
    assert fwd==[r for r in rows if r['forward']=='1']
    mutual = [r for r in fwd if r['score']==r['reverse'] and r['reverse_ties']=='1']
    assert mutual==[r for r in rows if r['mutual']=='1']
    top = sorted(fwd,key=lambda r:(-float(r['score']),int(r['clip'])))[:len(mutual)]
    assert {r['clip'] for r in top}=={r['clip'] for r in rows if r['matched']=='1'}
    totals[key[:2]].append((len(rows),len(mutual),sum(r['actual']==r['label'] for r in mutual),
                            sum(r['actual']==r['label'] for r in top)))
for key,counts in sorted(totals.items()):
    print(*key,len(counts),sum(k==0 for n,k,a,b in counts),*map(sum,zip(*counts)))
