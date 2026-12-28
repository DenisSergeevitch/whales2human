"""Sensitivity on intact and rival-owner deletion trials."""
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import sys

GRID = (1, 10, 50, 100, 250, 500)


def residual(edge, anchors, time):
    a, b = edge
    near = sorted(anchors - {edge}, key=lambda z: (abs(time[z[0]]-time[a]), time[z[0]]))
    if len(near) < 3:
        return None
    predicted = sorted(time[y]-time[x] for x, y in near[:3])[1]
    return 1000 * abs(time[b]-time[a]-predicted)


def show(day, kind, trials, values):
    valid = [x for x in values if x is not None]
    limits = [format(f(valid), '.3f') for f in (min, max)] if valid else ['NA', 'NA']
    print(day, kind, trials, len(values), len(valid), *limits,
          *(sum(x <= cut for x in valid) for cut in GRID))


parent = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            'coda-sequence-links/four_marks.py'))
with redirect_stdout(None):
    rows, ledger, _, _ = parent['panel'].rebuild(Path(sys.argv[1]))
time = {i: row.start for i, row in rows.items()}
print('day class trials forced measured min_ms max_ms', *GRID)
for day in parent['DAYS']:
    graphs, ref, _ = parent['gates'](rows, ledger, day)
    edges = set(graphs['four'])
    forced = parent['ordered'](edges, time).forced
    for kind, pool in [('reference', ref), ('unlisted', edges - ref)]:
        show(day, kind, len(pool), [residual(e, forced, time) for e in forced & pool])
    for side in (0, 1):
        lookup = {e[side]: e[1-side] for e in ref}
        owners = {v: k for k, v in lookup.items()}
        trials, values = 0, []
        for e in edges - ref:
            query, rival = e[side], e[1-side]
            if query not in lookup or rival not in owners:
                continue
            trials += 1
            deleted = {lookup[query], owners[rival]}
            remaining = {p for p in edges if deleted.isdisjoint(p)}
            compulsory = parent['ordered'](remaining, time).forced
            if e in compulsory:
                values.append(residual(e, compulsory, time))
        show(day, 'AB'[side], trials, values)
