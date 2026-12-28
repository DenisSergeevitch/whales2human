"""Nested day calibration of the angular cutoff. See id-landcal-plan.md."""
import csv
import json
from pathlib import Path
import runpy
import sys

here = Path(__file__).parent
beam = runpy.run_path(str(here / 'id_landbeam.py'))
data = Path(sys.argv[1]).read_bytes()
assert beam['check_roster'](data) == beam['DIGEST']
rows = json.loads(data)
outer = beam['score'](rows)
days = sorted({r['day'] for r in outer})
daily = {}
for d in days:
    excluded = {r[k] for r in rows if r['day'] == d for k in ('a', 'b')}
    train = [r for r in rows if excluded.isdisjoint([r['a'], r['b']])]
    inner = beam['score'](train)
    assert {r['day'] for r in inner} == set(days) - {d}
    assert not any(r['unsupported'] or r['hidden_tied'] or r['tied'] for r in inner + outer)
    dist = sorted(r['backup_deg'] for r in inner)
    budget = len(dist) // 10
    threshold = max((x for x in dist if x < dist[budget]), default=0.)
    assert sum(x <= threshold for x in dist) <= budget
    tests = [r for r in outer if r['day'] == d]
    issued = [r for r in tests if r['min_deg'] <= threshold]
    correct = sum(r['ranked'] for r in issued)
    false = sum(int(r['backup_deg'] <= threshold) for r in tests)
    daily[d] = [len(inner), budget, round(float(threshold), 6), len(tests), correct,
                len(issued)-correct, len(tests)-len(issued), false]


def aggregate(out, name, group):
    totals = [sum(v) for v in zip(*(daily[d][3:] for d in group))]
    rates = [round(sum(daily[d][i]/daily[d][3] for d in group)/len(group), 6) for i in (4, 7)]
    out.writerow([name, '', '', '', *totals, *rates])


with (here/'id-landcal.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow('day inner budget cutoff_deg queries correct wrong held substitute macro_correct macro_substitute'.split())
    for d in days:
        out.writerow([d, *daily[d], '', ''])
    aggregate(out, 'all', days)
    for d in days:
        aggregate(out, 'omit-'+d, [x for x in days if x != d])
