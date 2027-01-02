"""Supplementary influence audit. Hold the time index fixed."""
import runpy
import sys
from pathlib import Path

lib = runpy.run_path(str(Path(__file__).with_name('score.py')))
_, groups = lib['blocks'](Path(sys.argv[1]))
for number, rows in enumerate((v for k, v in sorted(groups.items())), 1):
    if number not in (4, 9, 28, 35, 38):
        continue
    pts = sorted(rows, key=lambda p: (p[0], *p[2:]))
    out = {k: [] for k in ['remove', 'mask', 'one']}
    repairs = []
    for i, (t, y, a, b) in enumerate(pts):
        remaining = pts[:i]+pts[i+1:]
        good = all(z <= 2 for z in lib['distances'](remaining, 6).values())
        if good:
            out['one'].append((a, b))
        if all(z <= 2 for (j,k), z in lib['distances'](remaining, 6).items()
               if (j-k) % 2 == 0):
            out['remove'].append((a, b))
        if any(z > 2 for (j,k), z in lib['distances'](pts, 6).items()
               if i not in (j,k) and (j-k) % 2 == 0):
            continue
        out['mask'].append((a, b))
        others = [(x, 2+6*abs(t-u)) for j, (u, x, *_) in enumerate(pts)
                  if j != i and (j-i) % 2 == 0]
        lo = max((x-d for x, d in others), default=y)
        hi = min((x+d for x, d in others), default=y)
        assert lo <= hi
        shift = min(max(y, lo), hi)-y
        repairs.append((abs(shift), i, (a,b), shift))
        fixed = pts.copy()
        fixed[i] = t, y+shift, a, b
        assert lib['evaluate'](fixed)[0] == 0
    print('block', number)
    for k, ok in out.items():
        print(k, len(ok), *('%d/%d' % x for x in ok))
    if repairs:
        _, i, pair, delta = min(repairs)
        print('best', '%d/%d' % pair, f'{float(delta):+.6f} ms')
    else:
        print('no single delay suffices')
