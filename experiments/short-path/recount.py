"""Re-read verified inputs independently after audit.py, including post hoc checks."""
import sys
from itertools import combinations
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile
import xlrd

# Extremes of a linear residual envelope can change only at a crossing.
# Evaluate endpoints and all such crossings, using integer arithmetic.
def paths(source, target, tolerance=120):
    for x in combinations(source, len(target)):
        y = [t-s for s, t in zip(x, target)]
        if min(y) < 300 or max(y) > 48000:
            continue
        slopes = [(-1, 80), (1, 80)]
        for i, j in combinations(range(len(x)), 2):
            u, v = y[j]-y[i], x[j]-x[i]
            if v > 0 and 80*abs(u) <= v:
                slopes.append((u, v))
        for u, v in slopes:
            z = [v*b-u*a for a, b in zip(x, y)]
            if max(z)-min(z) <= 2*tolerance*v:
                yield x
                break


def pair_score(x, y, audio, marks):
    # For two marks the double-centred RMS is half the standard
    # deviation across bins of the change in log spectral ratio.
    spectra = []
    for t in x + y:
        window = audio[t-120:t+120]
        if (len(window) != 240 or max(abs(window)) >= .999
                or sum(abs(m-t) <= 240 for m in marks) != 1):
            return float('inf')
        amp = abs(np.fft.fft(window*np.hanning(240)))[8:81]
        spectra.append(np.log(np.clip(amp, .01*max(amp), None)))
    a, b, c, d = spectra
    return np.std((a-b)-(c-d))/2


def forecast(rows, i, guard):
    role, b = rows[i]
    own = cue = None
    for j in sorted(rows, key=lambda j: (-rows[j][1][0], j)):
        f, a = rows[j]
        if not (len(a) >= 2 and a[1] < b[0]-guard):
            continue
        if f == role and b[0]-a[0] <= 1800000 and own is None:
            own = a[1]-a[0]
        if f != role and b[0]-a[0] <= 120000 and cue is None:
            last = max(n for n, t in enumerate(a) if t < b[0]-guard)
            cue = j, a[last]-a[last-1]
    return cue, own


def run(folder, day, clips):
    counts = [0]*6
    errors, flags = [], []
    for clip in clips:
        path = folder / ('sw' + clip + '.xls')
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        audio = soundfile.read(path.with_suffix('.flac'))[0]
        rows = {}
        for j in range(1, sheet.nrows):
            clicks = tuple(round(v*60000) for v in sheet.row_values(j, 4) if v != '')
            assert clicks == tuple(sorted(clicks)) and len(clicks) == sheet.cell_value(j, 0)
            rows[j+1] = int(sheet.cell_value(j, 1)), clicks
        marks = [t for _, m in rows.values() for t in m]
        counts[0] += len(rows)
        counts[1] += len(marks)
        for i, (role, b) in rows.items():
            cue, own = forecast(rows, i, 0)
            if len(b) == 3:
                rivals = [a for f, a in rows.values() if f != role and a[0] < b[0] and len(a) >= 4]
                print('triple', clip, i, 'issued', cue is not None, 'earlier sources',
                      len(rivals), 'fitting', sum(any(paths(a, b)) for a in rivals))
            if cue is None:
                continue
            j, gap = cue
            a = rows[j][1]
            assert len(a) >= 4 and 0 < b[1]-b[0] <= 60000
            counts[2] += 1
            counts[3] += (cue, own) != forecast(rows, i, 120)
            two = list(paths(a, b[:2]))
            three = list(paths(a, b[:3]))
            counts[4] += bool(two)
            counts[5] += bool(three)
            flag = any(pair_score(x, b[:2], audio, marks) <= .35 for x in two)
            if len(b) == 3 or three or flag:
                for k, fits in [(2, two), (3, three), (3, [x for x in paths(a, b[:3], 240) if x not in three])]:
                    for x in fits:
                        print(clip, i, 'A', j, 'indices', [a.index(t)+1 for t in x],
                              'lags ms', [round((t-s)/60, 2) for t, s in zip(b, x)],
                              'wide only' if k == 3 and x not in three else 'primary')
            if flag:
                flags.append((clip, i, len(three)))
            if own is not None:
                truth = b[1]-b[0]
                active = any(f == role and m[0] < b[0] <= m[-1] for f, m in rows.values())
                errors.append([abs(own-truth)/60, abs(own+gap-2*truth)/120,
                               len(b) == 3, flag, bool(two), active])
    print(day, 'rows marks issued changed two three', counts, 'flags with extensions', flags)
    for name, col, value in [('all', None, None), ('short', 2, True), ('unflagged', 3, False),
                             ('no fit', 4, False), ('no active', 5, False)]:
        keep = [r for r in errors if col is None or r[col] == value]
        print(name, len(keep), [round(mean(r[z] for r in keep), 3) for z in range(2)] if keep else [])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    run(root, 20, ['140a_Coda_'+str(i) for i in [2, 3, 15, 16]]
        + ['140b_Coda_'+str(i) for i in [11, 12, 13, 14, 25]])
    run(root, 23, ['143a_Coda_'+str(i) for i in [1, 2, 3, 4, 5, 6, 7, 9]])
