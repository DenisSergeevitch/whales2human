"""Recount from decimal clocks and augmented least squares, then audit the May alerts."""
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
from itertools import accumulate
from math import log, log1p
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf
import xlrd

D = Path(sys.argv[1])
N = 10**9
train = {'061', '078', '085', '090', '106', '114', '119'}


def ns(x):
    return round(Decimal(str(x))*N)


def examples():
    # Build records separately from the scoring script. Keys are (REC, source line).
    data, blocked, candidates = {}, set(), defaultdict(list)
    with next((D/'retagged').glob('dswp-*.csv')).open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            k = row['REC'], i
            dt = [ns(row[f'ICI{j}']) for j in range(1, 41)]
            n = int(row['nClicks'])
            gaps = [v for v in dt if v > 0][:n-1]
            if len(gaps) != n-1 or abs(sum(gaps)-ns(row['Duration'])) > 100 or not row['Focal']:
                blocked.add(k)
            data[k] = row['Whale'] == '1', list(accumulate(gaps, initial=ns(row['TsTo'])))
            if data[k][0]:
                candidates[row['Tag'][2:5]].append(row['Tag'])
    pins = Path(__file__).with_name('inputs.sha256').read_text().splitlines()
    for line in pins:
        if 'S04/' not in line:
            continue
        p = D/line.split()[1]
        table = xlrd.open_workbook(str(p)).sheet_by_index(0)
        if p.stem in ('sw143a_Coda_8', 'sw140b_Coda_27'):
            continue
        if any(table.cell_value(i, 1) not in [0, 1] for i in range(1, table.nrows)):
            continue
        for i in range(1, table.nrows):
            v = table.row_values(i)
            t = [ns(x) for x in v[4:] if x != '']
            data[p.stem, i+1] = v[1] == 1, t
            if len(t) < 2 or sorted(set(t)) != t:
                blocked.add((p.stem, i+1))
    seen = defaultdict(list)
    by = defaultdict(list)
    for k, (b, t) in data.items():
        rec = k[0]
        if b:
            dt = np.diff(t)
            for tag, a, g in seen[rec[2:5]]:
                if tag == rec[:6]:
                    continue
                full = len(dt) == len(g) and np.all(abs(dt-g) <= 2000000)
                first = min(len(dt), len(g)) >= 3 and np.all(abs(dt[:3]-g[:3]) <= 1000000)
                if full or first:
                    blocked.update((a, k))
            seen[rec[2:5]].append((rec[:6], k, dt))
        if rec[2:5] not in candidates or rec[:6] == min(candidates[rec[2:5]]):
            by[rec].append(k)

    for rec, keys in by.items():
        keys.sort(key=lambda k: (data[k][1][0], k[1]))
        for k in keys:
            wearer, t = data[k]
            if k in blocked or not wearer:
                continue
            start = t[0]
            prev = [j for j in keys if start-30*N <= data[j][1][0] <= start and j != k]
            if blocked.intersection(prev):
                continue
            if any(start-2000000 <= u <= start for j in prev for u in data[j][1]):
                continue
            bs = [data[j][1] for j in prev if data[j][0]]
            aa = [data[j][1] for j in prev if not data[j][0]]
            if not bs or any(q[-1] >= v[0] for q, v in zip(bs, bs[1:]+[t])):
                continue
            ages = [(start-u, rank, a) for a in aa for rank, u in enumerate(a) if u < start]
            latest = [a for age, rank, a in ages if age <= N//2]
            cue = len(latest) == 1 and start-latest[0][0] <= N//2
            after = cue and latest[0][1] <= t[1]
            gaps = [log((b[1]-b[0])/N) for b in bs]
            other = [log((a[1]-a[0])/N) for a in aa if a[1] < start]
            feat = [gaps[-1], median(gaps[-3:]), log1p((start-bs[-1][0])/N)]
            for group in (bs, aa, [[start-v] for v, _, _ in ages]):
                for width in (30, 5):
                    feat.append(log1p(sum(start-a[0] <= width*N for a in group)))
            feat += [log1p(len(latest)), log1p(min((v for v, _, _ in ages), default=30*N)/N),
                     other[-1] if other else log(.2), float(not other)]
            yield k, feat, log((t[1]-start)/N), cue, after


def decoys(keys, y, pred, flag):
    """Diagnose Shared's bias using only the preceding Median to define pace."""
    rec = np.array([k[0] for k in keys])
    slow = pred[:, 1] > log(.4)
    residual = y-pred[:, 3]
    gain = .06*residual-.0009
    observed = gain[flag].sum()/len(y)
    n = flag.sum()
    print('observed', n, len(y), observed)
    for band in [slow, ~slow]:
        for mask in [band & flag, band & ~flag]:
            print('bias', mask.sum(), (gain[mask] > 0).sum(), residual[mask].mean(),
                  median(np.exp(y[mask]))*1000)
    # First reproduce the all-slow decoy. Then preserve the 16/2 mix,
    # and finally the number of alerts in each clip and pace class.
    all_rows = np.ones(len(y), dtype=bool)
    for label, blocks in [('slow', [(all_rows, slow)]),
                          ('mix', [(g, g) for g in (slow, ~slow)]),
                          ('clip', [(g, g) for r in sorted(set(rec))
                                    for g in [(rec == r) & b for b in (slow, ~slow)]])]:
        expected = 0.
        rng = np.random.default_rng(439)
        draws = np.zeros(20000)
        picked = 0
        for origin, target in blocks:
            size = int((flag & origin).sum())
            if not size:
                continue
            pool = gain[target & ~flag]
            assert len(pool) >= size
            expected += size*pool.mean()
            picked += size
            # Uniform subset without replacement within a draw.
            ranks = rng.random((len(draws), len(pool)))
            ids = np.argpartition(ranks, size-1, axis=1)[:, :size]
            draws += pool[ids].sum(1)
        assert picked == n
        print('decoy', label, expected/len(y), np.mean(draws/len(y) >= observed))


def audio(keys):
    pins = {Path(p).stem: h for h, p in (l.split() for l in
            Path(__file__).with_name('may-audio.sha256').read_text().splitlines())}
    results = []
    for rec in sorted({k[0] for k in keys}):
        f = D/'S04'/rec
        p = f.with_suffix('.flac')
        assert hashlib.sha256(p.read_bytes()).hexdigest() == pins[rec]
        wave, fs = sf.read(p)
        assert fs == 60000 and wave.ndim == 1
        slope = abs(np.diff(wave))
        w = xlrd.open_workbook(str(f.with_suffix('.xls'))).sheet_by_index(0)

        def sharp(t):
            def peak(j):
                i = round(t*fs)+j*1200
                assert 120 <= i < len(slope)-120
                return slope[i-120:i+121].max()
            return peak(0) > max(peak(j) for j in (-3, -2, -1, 1, 2, 3))

        for r, line in keys:
            if rec != r:
                continue
            b = w.row_values(line-1)
            a, = [w.row_values(j) for j in range(1, w.nrows)
                  if w.cell_value(j, 1) == 0 and 0 < b[4]-w.cell_value(j, 4) <= .5]
            hits = [sharp(x) for x in (a[4], b[4], b[5])]
            sep = abs(Decimal(str(a[3]))-Decimal(str(b[3]))) >= Decimal('.2')
            print('pulse', rec, line, abs(Decimal(str(a[3]))-Decimal(str(b[3]))))
            results.append([*hits, all(hits), sep, all(hits) and sep])
            print('wave', rec, line, *map(int, results[-1]))
    print('total', len(results), *np.sum(results, axis=0))


if __name__ == '__main__':
    check = {}
    for line in Path(sys.argv[2]).read_text().splitlines():
        if line.startswith('case ') and not line.startswith('case day'):
            _, d, r, i, flag, *v = line.split()
            check[r, int(i)] = [int(flag)] + list(map(float, v[-6:]))
    keys, x, y, flag, after = zip(*examples())
    assert len(keys) == len(check) and set(keys) == set(check)
    x, y, flag = map(np.array, (x, y, flag))
    d = np.array([k[0][2:5] for k in keys])
    pred = np.zeros((len(keys), 4))
    pred[:, :2] = x[:, :2]
    for day in set(d):
        fit = np.array([a in train and a != day for a in d])
        for col, size in enumerate((5, 13), 2):
            a = x[fit, :size]
            scale = np.std(a, 0)
            scale[np.ptp(a, axis=0) == 0] = 1
            aug = np.vstack([np.column_stack([np.ones(len(a)), a]),
                             np.diag([0, *scale]) * (.1*len(a))**.5])
            w = np.linalg.lstsq(aug, np.r_[y[fit], np.zeros(size+1)], rcond=None)[0]
            pred[d == day, col] = w[0]+x[d == day, :size]@w[1:]
    actual = np.column_stack([flag, y, pred, pred[:, 3]+.03*flag])
    assert np.allclose(actual, [check[k] for k in keys], atol=1e-10, rtol=0)
    print('verified', len(keys))
    for label, days in [('early', train), ('later', set(d)-train-{'140', '143'}),
                        ('May', {'140', '143'})]:
        m = np.isin(d, list(days))
        g = flag & m
        error = y[g, None]-pred[g]
        print(label, m.sum(), g.sum(), (g & after).sum())
        print('savings', *(.06*error-.0009).sum(0)/m.sum())
        print('ceiling', *(np.maximum(error.mean(0), 0)**2*g.sum()/m.sum()))
    m = np.isin(d, ["140", "143"])
    decoys([k for k, keep in zip(keys, m) if keep], y[m], pred[m], flag[m])
    audio([k for k, hit in zip(keys, flag) if hit and k[0][2:5] in {"140", "143"}])
