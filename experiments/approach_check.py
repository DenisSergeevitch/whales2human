"""Rebuild transfer choices by direct searches and apply the archived coefficients."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import math
import sys
import numpy as np
import soundfile
import xlrd


def ticks(v):
    return round(Fraction(str(v))*10**9)


def read(folder):
    pins = {}
    for file in ('inputs.sha256', 'may-audio.sha256', 'paired-opening.sha256'):
        for line in Path(__file__).with_name(file).read_text().splitlines():
            if line and not line.startswith('#'):
                h, f = line.split()
                pins[f] = h

    def get(f):
        p = folder/f
        assert sha256(p.read_bytes()).hexdigest() == pins[f]
        return p

    records, pulses = defaultdict(dict), {}
    with get('S05/Haifa_annotations.csv').open() as fp:
        for i, v in enumerate(list(csv.reader(fp))[1:], 2):
            dt = [ticks(z) for z in v[4:43]]
            t = [ticks(v[3])]
            for g in dt:
                if g > 0:
                    t.append(t[-1]+g)
            records['birth', v[0]][i] = None, t, i in {898, 1625, 3123, 3546}
    for path in sorted(pins):
        if not path.endswith('.xls') or not path.startswith(('S04/', 'Remote/')):
            continue
        name = Path(path).stem
        rows = xlrd.open_workbook(str(get(path))).sheet_by_index(0)
        may = name.startswith('sw')
        if may and (name in ('sw140b_Coda_27', 'sw143a_Coda_8') or
                    not all(x in (0, 1) for x in rows.col_values(1, start_rowx=1))):
            continue
        group = records['May' if may else name[:6], name]
        for n in range(1 if may else 0, rows.nrows):
            v = rows.row_values(n)
            t = [ticks(x) for x in (v[4:] if may else v) if x != '']
            assert all(i < j for i, j in zip(t, t[1:]))
            if may:
                pulses[name, n+1] = Decimal(str(v[3]))
            group[n+1] = int(v[1]) if may else None, t, False
    return records, pulses, get


def near_copy(u, v):
    return len(u) == len(v) >= 2 and all(abs((b-a)-(y-x)) <= 2000000
                                         for a, b, x, y in zip(u, u[1:], v, v[1:]))


def eligible(group):
    for line, (own, t, bad) in group.items():
        if bad or own == 0:
            continue
        for k in range(1, len(t)-1):
            now = t[k]
            past = [(i, f, u, err) for i, (f, u, err) in group.items()
                    if i != line and 0 <= now-u[0] <= 10**10]
            if any(err or (f == 1 and u[-1] >= now) for i, f, u, err in past):
                continue
            if own is None and any(abs(u[0]-t[0]) <= 10**9 and near_copy(t, u)
                                   for _, _, u, _ in past):
                continue
            w = now-t[k-1]
            candidates = []
            for i, f, u, _ in past:
                if f:
                    continue
                pre = [v for v in u if v <= now]
                if len(pre) < 2:
                    continue
                eta = pre[-1]*2-pre[-2]
                if eta > now:
                    candidates.append((abs(eta-now-w), i, pre, eta-now-w))
            _, ref, pre, d = min(candidates, default=(0, 0, [], 0))
            if any(y-x <= 10**6 for a in (pre, t[:k+1]) for x, y in zip(a, a[1:])):
                continue
            if sum(min(abs(v-u) for u in t[:k+1]) <= 10**6 for v in pre) >= 2:
                continue
            close = max(0, 1-abs(d)/25000000) if ref else 0
            x = close*((d < 0)-(d > 0))
            dr = 0 if k == 1 else math.log(w)-math.log(t[k-1]-t[k-2])
            z = (1, math.log(w*1e-9), dr, int(k == 1), math.log(k), int(ref != 0), close, x)
            yield line, k, ref, len(pre), z, (t[k+1]-now-w)*1e-6


def peaks(signal, times):
    def peak(i):
        assert 120 <= i < len(signal)-120
        return signal[i-120:i+121].max()
    for t in times:
        k = round(t*60000/1e9)
        if peak(k) <= max(peak(k+d*1200) for d in (-3, -2, -1, 1, 2, 3)):
            return False
    return True


def main(root, logs):
    records, pulses, get = read(root)
    book = Path(__file__).with_name('approach-click-plan.md').read_text()
    weights = [list(map(float, s.split()[3:])) for s in book.splitlines() if s.startswith('model ')]
    expected = {}
    for file in logs:
        for s in file.read_text().splitlines():
            p = s.split()
            if p[0] == 'case':
                key = p[1], int(p[2]), int(p[3])
                assert key not in expected
                expected[key] = p
    # Verify the zero May cross-tag and echo counts by a second method.
    may = [(name, f, t) for (panel, name), g in records.items() if panel == 'May'
           for f, t, _ in g.values()]
    for a, f, t in may:
        if f == 1:
            assert not any(near_copy(t, u) for b, flag, u in may if
                           (a[:5] == b[:5] and a[:6] != b[:6]) or
                           (a == b and not flag and abs(t[0]-u[0]) <= 10**9))
    scores, flags = defaultdict(list), defaultdict(list)
    influence = []
    for (panel, name), group in records.items():
        wave = None
        for i, k, j, m, z, y in eligible(group):
            p = expected.pop((name, i, k))
            assert [j, m] == list(map(int, p[4:6]))
            preds = [sum(a*b for a, b in zip(z, w)) for w in weights]
            assert max(abs(u-float(v)) for u, v in zip([*z[1:], y, *preds], p[6:])) < 1e-8
            obs = min(40, max(-40, y))
            loss = [(obs-a)**2 for a in preds+[preds[1]-weights[1][-1]*z[-1]]]
            scores[panel].append(loss)
            if panel == 'May':
                influence.append((name, i, k, bool(z[-1]), loss[0], loss[0]-loss[1]))
            if not z[-1]:
                continue
            t, u = group[i][1], group[j][1]
            target = t[k+1]
            clash = any(abs(v-target) <= 2000000 for l, (_, other, _) in group.items()
                        if l != i for v in other)
            available = m < len(u)
            tests = [available and abs(u[m]-v) <= 25000000 for v in
                     (2*u[m-1]-u[m-2], 2*t[k]-t[k-1], target)]
            flags[panel].append([available, *tests, clash])
            scores[panel+'-cue'].append(loss)
            if panel == 'May':
                if wave is None:
                    a, rate = soundfile.read(get('S04/'+name+'.flac'))
                    assert rate == 60000 and a.ndim == 1
                    wave = np.abs(np.diff(a))
                valid = peaks(wave, u[m-2:m]+t[k-1:k+2])
                spaced = abs(pulses[name, i]-pulses[name, j]) >= Decimal('.2')
                for ok, label in [(valid, 'sharp'), (spaced, 'IPI'), (not clash, 'clear'),
                                  (valid and spaced and not clash, 'all')]:
                    if ok:
                        scores[label].append(loss)
                print('wave', name, i, k, j, int(valid), int(spaced), int(clash),
                      y, preds[0], preds[1], loss[0]-loss[1])
    assert not expected
    for panel, rows in sorted(scores.items()):
        avg = np.mean(rows, axis=0)
        print('independent', panel, len(rows), *avg, 'gain', avg[0]-avg[1],
              'refit', avg[0]-avg[-1], 'signed', avg[-1]-avg[1])
    for label, rows in [('all', influence), ('cue', [r for r in influence if r[3]])]:
        value = sum(r[-1] for r in rows)
        for column in (-2, -1):
            biggest = max(rows, key=lambda r: r[column])
            print('influence', label, column, *biggest[:3], value, biggest[-1],
                  (value-biggest[-1])/(len(rows)-1))
    for panel, rows in sorted(flags.items()):
        print('future', panel, len(rows), *np.sum(rows, axis=0))


if __name__ == '__main__':
    main(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
