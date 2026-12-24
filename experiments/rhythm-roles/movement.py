"""Secondary check of joint pitch change by five-click type on development dates."""
import csv
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from runpy import run_path

exp = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(exp))
from recount_quiet import flags, select

root = Path(sys.argv[1]).resolve()
if root.is_relative_to(exp.parent):
    raise ValueError('Use an external data directory')
table, folder = root/'roles.csv', root/'S06'
cues = [r for r in select(table) if r[0] in ('2014119', '2015078', '2015090')]
with table.open(encoding='utf-8-sig') as f:
    rows = dict(enumerate(csv.DictReader(f), 2))
jobs = run_path(str(exp/'frame-qc'/'get_inputs.py'))
tags = {tag for r in cues for tag in r[1:3]}
with ThreadPoolExecutor(3) as pool:
    list(pool.map(jobs['obtain'], (j for j in jobs['jobs'](folder) if j[0].name[5:9] in tags)))

blocks = defaultdict(list)
for day, left, right, t, u, i, j in cues:
    typ = rows[i]['guy_coda_type']
    if (rows[i]['nClicks'] != '5' or rows[j]['guy_coda_type'] != typ
            or typ not in ('1+1+3', '5R1', '5R2', '5R3', '2+3')):
        continue
    a, b = flags(folder, left, t), flags(folder, right, u)
    if a is None or b is None:
        print('unscored', i, j)
        continue
    blocks[day, typ == '1+1+3'].append((a, b))
    print('pitch', day, i, j, typ, int(a[0, 0] and b[0, 0]))
for (day, cue), events in sorted(blocks.items()):
    def both(offset, x=0, y=0):
        return sum(a[offset, x] and b[offset, y] for a, b in events)
    shifts = [both(0, x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]
    print('day', day, cue, len(events), both(0), both(-12), both(12), both(-4), min(shifts), max(shifts))
