"""LADC minute counts. Python 3.14 and NumPy 2.5.5."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import hashlib
import sys
import zipfile

import numpy as np

SHA = dict(N='5077009a35a2f10d28ea5b6b89d1344fa2ba03707583a8e0f7c0abccaa7f0323',
           S='caf05306009199719f931359a34bb4f55faa958b492a40ce9b1e2959d4260ac5',
           W='4deb4d883791d056f9ee037a94c9baeee4a8dd3dee2bec560956ab8b97dbcb19')


def blocks(z, station):
    data = z.read('Daily_activity_2015_'+station+'.csv')
    if hashlib.sha256(data).hexdigest() != SHA[station]:
        raise ValueError(station)
    times = defaultdict(list)
    bad = 0
    for line in data.decode().splitlines():
        count, stamp = line.split(',')
        if not ('20150626' <= stamp[:8] <= '20150731' or '20150901' <= stamp[:8] <= '20151025'):
            continue
        try:
            t = datetime.strptime(stamp, '%Y%m%d%H%M')
            assert len(stamp) == 12
        except (ValueError, AssertionError):
            bad += 1
            continue
        times[t].append(float(count))
    bins = defaultdict(list)
    for t, values in times.items():
        if len(values) == 1 and np.isfinite(values[0]) and values[0] >= 0:
            bins[t.date(), (60*t.hour+t.minute)//10].append(values[0])
    out = {k: sum(v) for k, v in bins.items() if len(v) == 10}
    print(station, 'invalid time, distinct minutes, rejected minutes, blocks',
          bad, len(times), len(times)-sum(map(len, bins.values())), len(out))
    return out


def surge(a, b):
    return int(b > 100 and b > 2*a)


def trials(tables):
    n, s, w = tables
    rows, counts = [], Counter()
    for start, length in [('20150626', 36), ('20150901', 55)]:
        for i in range(length):
            day = datetime.strptime(start, '%Y%m%d').date()+timedelta(days=i)
            for k in range(2, 143):
                keys = [(day, j) for j in range(k-2, k+1)]
                if any(t not in q for t in keys for q in tables):
                    counts[start, 'history'] += 1
                    continue
                a, b, c = [[q[t] for t in keys] for q in tables]
                if max(b[1:]) > 10:
                    counts[start, 'active'] += 1
                    continue
                angle = 2*np.pi*(k+1)/144
                x = [*np.log1p(b+c+a[:2]), np.sin(angle), np.cos(angle)]
                feats = [surge(*a[1:]), surge(*a[:2])]
                target = day, k+1
                if any(target not in q for q in tables):
                    counts[start, 'unknown', feats[0]] += 1
                    continue
                rows.append((day, k+1, x, feats, int(s[target] > 10), b[-1] > b[-2]))
                counts[start, 'scored'] += 1
    print(counts)
    return rows


def run(rows):
    train = [r for r in rows if r[0].month <= 7]
    x = np.array([r[2] for r in train])
    cues = np.array([r[3] for r in train])
    y = np.array([r[4] for r in train])
    results = defaultdict(list)
    for day, k, row, flags, outcome, rise in rows[len(train):]:
        d = ((x-row)**2).sum(axis=1)
        cutoff = np.partition(d, 49)[49]
        idx = np.flatnonzero(d <= cutoff)
        idx = idx[np.argsort(d[idx], kind='stable')[:50]]
        p = y[idx].mean()
        q, old = np.clip(p+.10*(flags-cues[idx].mean(axis=0)), 0, 1)
        no, yes = np.clip(p+.10*(np.arange(2)-cues[idx, 0].mean()), 0, 1)
        results[day].append((flags[0], outcome, rise, p, q, old, no, yes))
        if '--rows' in sys.argv:
            print('issue', day, 10*k, *flags, outcome, p, q, old, (q-outcome)**2)
    return results


def report(results):
    scores, weeks = [], []
    all_rows = np.vstack(list(results.values()))
    for flag in (0, 1):
        sel = all_rows[all_rows[:, 0] == flag]
        print('cue, n, events, rising, missed at .5', flag, len(sel), *sel[:, 1:3].sum(0),
              int(((sel[:, 4] >= .5) != sel[:, 1]).sum()))
    print('mixed days', sum(len(set(a[0] for a in v)) == 2 for v in results.values()))
    for day, rows in results.items():
        f, y, _, p, q, old, no, yes = np.array(rows).T
        mix = (sum(f)-f)/(len(f)-1) if len(f) > 1 else f
        rotated = (1-mix)*(y-no)**2 + mix*(y-yes)**2
        scores.append([((y-p)**2).mean(), ((y-q)**2).mean(), rotated.mean(), ((y-old)**2).mean()])
        weeks.append(day.isocalendar().week)
        print(day, len(y), int(sum(f)), int(sum(y)), *np.round(scores[-1], 6))
    print('mean history, north, rotated, old', np.mean(scores, axis=0))
    left = [np.mean(np.array(scores)[np.array(weeks) != w], axis=0) for w in set(weeks)]
    dif = np.array(left)[:, [0, 2, 3]] - np.array(left)[:, [1]]
    print('leave ISO week out savings', dif.min(0), dif.max(0))


if __name__ == '__main__':
    with zipfile.ZipFile(sys.argv[1]) as archive:
        report(run(trials([blocks(archive, key) for key in 'NSW'])))
