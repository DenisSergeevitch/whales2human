"""Recount decisions from individual rows without summary code."""
import csv
from pathlib import Path

with Path(__file__).with_name('id-pcmnext-decisions.csv').open() as f:
    data = list(csv.DictReader(f))
main = [r for r in data if r['mode']=='natural' and r['method']=='primary']
assert len(main)==11 and all(float(r['score'])>max(.80,float(r['prior_max'])) for r in main)
assert {r['reference'] for r in main}=={'196'}
assert len({r['query_block'] for r in main})==9
assert sum(r['actual']==r['label'] for r in main)==4
for mode in ('natural','masked'):
    for method in sorted({r['method'] for r in data if r['mode']==mode}):
        rows = [r for r in data if r['method']==method and r['mode']==mode]
        t = [r for r in rows if r['target']==r['actual']]
        print(mode,method,len(t),sum(bool(r['label']) for r in t),
              sum(r['actual']==r['label'] for r in t),
              sum(r['actual']!=r['target']==r['label'] for r in rows))
