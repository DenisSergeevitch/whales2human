"""Recount equal-volume selections and concentration by history and label."""
import csv
from collections import defaultdict
from pathlib import Path

folds = defaultdict(list)
with Path(__file__).with_name('id-pcmcenter-decisions.csv').open() as f:
    for r in csv.DictReader(f):
        folds[tuple(r[k] for k in ('schedule','hidden','panel','a','b','method'))].append(r)
for key,g in folds.items():
    k = sum(int(r['same']) for r in g)
    order = sorted(g,key=lambda r:(-float(r['logit']),int(r['clip'])))
    assert all(int(r['budget'])==(i<k) for i,r in enumerate(order))
    assert all(int(r['outside'])==sum(t['query_block']!=r['query_block'] for t in g) for r in g)
for field,value in [('all',''),('a','2005-02-01'),('actual','5560')]:
    for method in ('raw','center'):
        chosen = [r for key,g in folds.items() if key[0]==key[2]=='all' and key[-1]==method
                  for r in g if r['budget']=='1' and (field=='all' or r[field]!=value)]
        print('exclude',field if value else 'none',value,method,len(chosen),
              sum(r['actual']==r['label'] for r in chosen),sum(int(r['missing']) for r in chosen))
