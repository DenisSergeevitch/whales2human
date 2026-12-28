"""Descriptive within-panel ordering after observing coverage drift."""
from pathlib import Path
import runpy
import sys
import numpy as np

replay = runpy.run_path(str(Path(__file__).with_name('replay.py')))
rows = []
miss = 0
for clan, train, _, test, first in replay['groups'](Path(sys.argv[1])):
    if not first:
        continue
    known = {t for d, t, v in train}
    _, scores = replay['distances'](train, [v for d, t, v in test])
    familiar = scores[[t in known for d, t, v in test]]
    if not len(familiar):
        miss += len(first)
        continue
    for name, day in first.items():
        debut = scores[[t == name and d == day for d, t, v in test]]
        delta = debut[:, None, :] - familiar
        rows.append((day.year, ((delta > 0) + .5 * (delta == 0)).mean(axis=(0, 1))))

print('events compared, omitted', len(rows), miss)
print('raw, scaled', *np.mean([s for y, s in rows], axis=0))
diff = [np.mean([s[1]-s[0] for y, s in rows if y != held])
        for held in sorted({y for y, s in rows})]
print('scaled minus raw dropping each year', min(diff), max(diff))
