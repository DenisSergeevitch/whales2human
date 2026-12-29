"""Omit links with truncated interval chains and refit the affected groups."""
from pathlib import Path
import runpy
import sys
import csv

m = runpy.run_path(str(Path(__file__).with_name('id_ranktransfer.py')))
root = Path(sys.argv[1])
with (root/'S19A/dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig') as f:
    rows = dict(enumerate(csv.DictReader(f),2))


def complete(i):
    return len(list(m['views']['marks'](rows[i])))==int(rows[i]['nClicks'])


def evaluate(bout):
    targets = m['models']['evaluate'](bout)[1]
    result = {}
    for (r,*_),s in zip(targets,m['score'](bout),strict=True):
        result[r.a] = (s['a'],s['b'],s['a2'] and s['b2'])
    print('scored, errors, stable, stable errors',len(result),
          sum(x!=y for x,y,_ in result.values()),sum(k for _,_,k in result.values()),
          sum(x!=y and k for x,y,k in result.values()))
    return result


for gid,day,_,bout in m['groups'](root):
    kept = [r for r in bout if complete(r.a) and complete(r.b)]
    if len(kept)==len(bout):
        continue
    print(day,gid,'excluded',len(bout)-len(kept))
    old,new = evaluate(bout),evaluate(kept)
    common = set(old)&set(new)
    print('common, changed',len(common),sum(old[k]!=new[k] for k in common))
