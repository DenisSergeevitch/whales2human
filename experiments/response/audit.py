"""Recount May announcements from source sheets and check suspected release."""
import sys
from pathlib import Path
from statistics import mean
from collections import defaultdict
import xlrd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dialogue import records, openings, evaluate
from recipient_turn import RELEASE

root = Path(sys.argv[1])
dev, _ = records(root)
kept = []
for r in openings(dev):
    limit = (RELEASE.get(r[1][2:6], float('inf'))-30)*1e6
    if all(c.us[-1]<limit for c in r[-1]):
        kept.append(r)
    else:
        print('after cutoff',r[-1][-1].key)
evaluate(kept, 'position', None)
by = defaultdict(list)
for line in Path(sys.argv[2]).read_text().splitlines():
    if not line.startswith('case sw'):
        continue
    ids = line.split()[1:5]
    names = {x.split(':')[0] for x in ids}
    assert len(names)==1
    name = names.pop()
    sh = xlrd.open_workbook(str(root/'S04'/(name+'.xls'))).sheet_by_index(0)
    times = [sh.row_values(int(x.split(':')[1])-1) for x in ids]
    assert [v[1] for v in times]==[1,1,0,1]
    a,b,c,y = [(v[5]-v[4])/(v[6]-v[4]) for v in times]
    mid = (a+b)/2
    pred = [b,mid,mid if (a-b)*(.5-mid)>0 else b,mid if (a-b)*(c-mid)>0 else b]
    if pred[-2]!=pred[-1]:
        print('different', ids)
    by[name[2:5]].append([(x-y)**2 for x in pred])
for day, rows in by.items():
    print(day,len(rows),list(map(mean,zip(*rows))))
