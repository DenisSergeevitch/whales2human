"""Study 1. Compare only positions preceding a second marked series."""
from decimal import Decimal
from itertools import accumulate

import numpy as np

import spectral_entry as entry
from spectral_change import MS, rows


def prefix(root, cues, edges):
    rec = cues[1683].rec
    data, _ = entry.inputs(root)
    series = data['085a', rec]
    marks = {c.row: tuple(accumulate(c.gaps, initial=c.start)) for c in series}
    # Independent CSV reconstruction in decimal seconds, including the other role.
    direct = {}
    for i, r in enumerate(rows(root, entry.TIMES), 2):
        if r['REC'] == rec:
            gaps = (Decimal(r[f'ICI{k}']) for k in range(1, int(float(r['nClicks']))))
            direct[i] = tuple(accumulate(gaps, initial=Decimal(r['TsTo'])))
    assert set(direct) == set(marks)
    for i, seq in direct.items():
        assert len(seq) == len(marks[i])
        assert all(abs(float(v)*1e9-t) < 10 for v, t in zip(seq, marks[i]))
    for i in (1683, 1717):
        other = min(c.start for c in series if not c.focal and c.start > marks[i][0])
        print('row, ms before other start', i, [(other-t)/MS for t in marks[i]])

    def safe(i, margin):
        start = marks[i][0]
        if any(s[0] <= start <= s[-1] for j, s in marks.items() if j != i):
            return set()
        stop = min((c.start for c in series if not c.focal and c.start > start),
                   default=float('inf'))
        return {k for k, t in enumerate(marks[i]) if t+margin*MS <= stop
                and all(abs(v-t) > margin*MS for j, s in marks.items() if j != i for v in s)}

    controls = [(e['left'], e['right']) for e in edges if e['labels'] in ('aa', 'ii')
                and cues[e['left']].rec == rec and e['rhythm'] == '1+1+3'
                and e['gap'] <= 10 and e['dur'] <= 20 and e['pitch'] <= 15 and e['depth'] <= 5]
    print('same-label potential', controls)
    for margin in (5, 20, 50, 100):
        pos = sorted(safe(1683, margin) & safe(1717, margin))
        if not pos:
            print(margin, 'no common position')
            continue
        assert max(pos) < 3  # from fourth click on, the other series has already begun

        def rms(i, j):
            return float(np.sqrt(np.mean((cues[i].spectrum[pos]-cues[j].spectrum[pos])**2)))

        baseline = {(i, j): rms(i, j) for i, j in controls
                    if set(pos) <= safe(i, margin) & safe(j, margin)}
        leave = []
        for row in {x for p in baseline for x in p}:
            rest = [v for p, v in baseline.items() if row not in p]
            if rest:
                leave.append(max(rest))
        print('prefix', margin, 'positions', [k+1 for k in pos], 'distance', rms(1683, 1717),
              'controls', baseline, 'omit max range', (min(leave), max(leave)) if leave else None)
