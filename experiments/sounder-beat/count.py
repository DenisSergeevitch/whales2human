"""python3 count.py list.csv heard.csv: the three questions of plan.md."""
import csv, sys
import numpy as np

H = {r['recording']: r for r in csv.DictReader(open(sys.argv[2]))}
R = [dict(r, **H[f"{r['recorder']}_{r['stamp']}"]) for r in csv.DictReader(open(sys.argv[1])) if f"{r['recorder']}_{r['stamp']}" in H]
heard = lambda r: float(r['strength']) >= 25
print(len(R), 'recordings; wrong clocks reach 25 in', sum(float(r['strength_wrong_clock']) >= 25 for r in R))
for c in ('beat', 'short', 'none'):
    q = [r for r in R if r['class'] == c]; print(f"class {c}: beat heard in {sum(map(heard, q))} of {len(q)}")
off = []
for k in sorted({r['recorder'] for r in R}):
    q = [r for r in R if r['recorder'] == k]; b = [r for r in q if r['class'] == 'beat']; h = [r for r in b if heard(r)]
    d = [float(r['last_ping']) - float(r['due']) for r in h]; off += d
    print(f"  {k}: beat {len(h)} of {len(b)}, short {sum(heard(r) for r in q if r['class'] == 'short')} of {sum(r['class'] == 'short' for r in q)}, none {sum(heard(r) for r in q if r['class'] == 'none')} of {sum(r['class'] == 'none' for r in q)}", 'last ping less due, s:', ' '.join(f'{x:+.0f}' for x in d))
off = np.array(off); print(f"last ping within 30 s of the time due: {(abs(off) <= 30).sum()} of {len(off)}, middle {np.median(off):+.1f} s, farthest {off[np.argmax(abs(off))]:+.1f} s")
print('\nheard, or in the classes beat and short')
for r in R:
    if heard(r) or r['class'] != 'none': print(r['recording'], r['class'], 'strength', r['strength'], 'due', r['due'], 'last ping', r['last_ping'], 'share', r['share_before'], r['share_after'], 'period', r['period'], 'gap', r['gap'], 'wrong clock', r['strength_wrong_clock'])
