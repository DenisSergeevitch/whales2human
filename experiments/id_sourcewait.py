"""Elapsed coda-end span required by the retrospective 128 IPI gate."""
import csv
from decimal import Decimal
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from shortlist import select, csv_rows, INPUT

root = Path(sys.argv[1])
calls = csv_rows(root, "S19A/retagged.csv", INPUT["S19A/retagged.csv"])
_, tracks, sources, _ = select(root)
with (here/'id-sourceverify-sessions.csv').open() as f:
    sessions = [r for r in csv.DictReader(f) if r['mode'] == 'full']
assert len(sessions) == 20
rows = []
for r in sessions:
    tag = r['tag']
    n = len(tracks[tag])
    assert n == int(r['valid'])
    lines = [i for i, _, _ in sources[tag][:128]]
    records = [calls[i-2] for i in lines]
    assert all(x['Tag'] == tag for x in records)
    times = [Decimal(x['TsTo']) for x in records]
    assert times == sorted(times)
    ends = [t + Decimal(x['Duration']) for t, x in zip(times, records)]
    changes = [i for i in range(16, len(records))
               if records[i]['REC'] != records[i-1]['REC']]
    gaps = [times[i]-max(ends[:i]) for i in changes]
    a = max(ends[:16]) if n >= 16 else None
    b = max(ends) if n >= 128 else None
    rows.append(dict(tag=tag, day=r['date'], label=r['label'], status=r['status'],
                     valid=n, line16=lines[15] if n >= 16 else '',
                     line128=lines[127] if n >= 128 else '',
                     end16=a, end128=b, extra_s=b-a if b is not None else None,
                     rec_changes=len(changes), max_rec_gap_s=max(gaps, default=None),
                     hit=int(r['size']=='1' and r['retained']=='1'),
                     wrong=int(r['wrong_singleton'])))
with (here/'id-sourcewait-sessions.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

for mode in ('at16', 60, 600, 3600, 'ever'):
    use = [r for r in rows if r['valid'] >= 16 and (mode=='at16' or
           (r['extra_s'] is not None and (mode=='ever' or r['extra_s'] <= mode)))]
    print(mode, len(use), sum(r['status']=='return' for r in use),
          sum(r['hit'] for r in use), sum(r['wrong'] for r in use))
