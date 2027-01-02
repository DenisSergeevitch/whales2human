"""Separate pressure reader, explicit shifts and a direct set of possible flags."""
import csv
import hashlib
import sys
from collections import defaultdict
from math import ceil
from itertools import accumulate, combinations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'rise-clock'
ROOT = HERE.parents[1]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def load(folder):
    for root, name in [(folder, 'inputs'), (ROOT, 'repo')]:
        for item in (HERE/(name+'.sha256')).read_text().splitlines():
            pin, rel = item.split()
            assert hashlib.sha256((root/rel).read_bytes()).hexdigest() == pin
    sys.path.insert(0, str(PARENT))
    import audit as reader  # Pinned, separate T-5480 audit.py, not score.py.

    source = reader.records(folder)
    ticks = sorted(source)
    tags = np.array([t for t, _ in ticks])
    days = np.array([t[:-1] for t in tags])
    x = np.array([source[t][0] for t in ticks], float)
    y = np.array([int(source[t][1] == 1) for t in ticks])
    motion = np.empty(len(y))
    for d in np.unique(days):
        motion[days == d] = reader.solve(x[:, :11], y, days != d, tags)
    b = reader.refit(x, y, tags, days)[:, 0]
    published = {(s[1], int(s[2])): s for s in map(str.split, (PARENT/'results.txt').read_text().splitlines())
                 if s[:1] == ['case'] and s[1].startswith('sw')}
    assert set(ticks) == set(published)
    for j, t in enumerate(ticks):
        assert source[t][1] == int(published[t][4]) and x[j, 14] == int(published[t][3])
        assert abs(float(published[t][7])-b[j]) < 2e-7
    return ticks, tags, days, x, y, np.array([float(published[k][7]) for k in ticks]), motion.round(7)


def rotation(p, y, rows, flags):
    if not rows:
        return []
    return np.mean([((1-.2*np.roll(flags[rows], i))*p[rows]-y[rows])**2
                    for i in range(len(rows))], axis=0)


def average(tags, v):
    groups = defaultdict(list)
    for tag in sorted(set(tags)):
        groups[tag[:-1]].append(v[tags == tag].mean())
    return np.mean([np.mean(r) for r in groups.values()])


def scores(ticks, tags, x, y, p):
    o = x[:, 14].astype(bool)
    u = o | x[:, 13].astype(bool)
    true_loss = ((1-.2*o)*p-y)**2
    any_loss = ((1-.2*u)*p-y)**2
    r, k = [(p-y)**2 for _ in range(2)]
    mixes = []
    i = 0
    while i < len(ticks):
        j = i+1
        while j < len(ticks) and tags[j] == tags[i] and ticks[j][1] == ticks[j-1][1]+1:
            j += 1
        full = list(range(i, j))
        used = [s for s in full if u[s]]
        if len(set(o[used])) == 2:
            mixes.append((tags[i], len(used)))
        r[full] = rotation(p, y, full, o)
        k[used] = rotation(p, y, used, o)
        i = j
    vals = [average(tags, v) for v in (r, k, any_loss, true_loss, k-true_loss, any_loss-true_loss)]
    return [int(u.sum()), int(o.sum()), len(mixes), len({t[:-1] for t, _ in mixes}),
            sum(n for _, n in mixes)], vals


def check_five(raw, a, b):
    # Post-score provenance check for the eight already selected pairs.
    # Look only at equal ordinals, unlike the original full matching search.
    def clicks(line):
        row = raw[line-2]
        assert float(row['nClicks']) == 5
        return accumulate([float(row['TsTo']), *(float(row[f'ICI{k}']) for k in range(1, 5))])

    offsets = [y-x for x, y in zip(clicks(a), clicks(b), strict=True)]
    width = max(len(s) for n in range(1, 6) for s in combinations(offsets, n)
                if max(s)-min(s) <= .005)
    return width


def assignment_sets(folder, ticks, y, p, output):
    raw = read(folder/'S19A/dswp-2014-2016-retagged-maor-2025.csv')
    bad = {int(r['line']) for r in read(HERE.parent/'s19a-rows/rows.csv')}
    links = read(ROOT/'tools/coda-pairs.csv')
    pairs = []
    where, other = {}, set()
    for i, r in enumerate(raw, 2):
        if (i in bad or r['Tag'] not in ('sw090a', 'sw090b') or not r['Focal']
                or float(r['nClicks']) < 3):
            continue
        where[i] = 'sw15_'+r['Tag'][2:], ceil((float(r['TsTo'])+float(r['Duration']))/10)
        if not float(r['Focal']):
            other.add(i)
    for r in links:
        a, b = int(r['line']), int(r['other_line'])
        if r['table'] == 'S19A' and not int(r['part']) and a in where and b in where:
            pairs.append((a, b))
    linked = {i for pair in pairs for i in pair}
    assert len(linked) == 2*len(pairs)
    late = {('sw15_090'+s, start+k) for s, start in [('a', 2922), ('b', 2778)] for k in range(7)}
    touch = [(a, b) for a, b in pairs if where[a] in late or where[b] in late]
    assert all(a in other and b in other for a, b in touch)
    assert {i for i in where if where[i] in late} <= linked
    print('late views, linked calls touching, linked calls inside',
          sum(v in late for v in where.values()), len(touch),
          sum(where[a] in late and where[b] in late for a, b in touch))

    print('matching click ordinals within 5 ms of one another in offset',
          *(check_five(raw, a, b) for a, b in sorted(touch)))
    for name in ('March31', 'two-runs'):
        keys = [k for k in ticks if k[0].startswith('sw15_090') and (name == 'March31' or k in late)]
        ids = {k: 1 << j for j, k in enumerate(keys)}
        bit = {i: ids.get(v, 0) for i, v in where.items()}
        fixed = 0
        for i in other-linked:
            fixed |= bit[i]
        # Each call adds at most two flags. OR the flags into every feasible
        # earlier schedule and collapse duplicate schedules after each call.
        possibilities = {fixed}
        for a, b in pairs:
            possibilities = {s | q for s in possibilities for q in (bit[a], bit[b], bit[a] | bit[b])}
        idx = [ticks.index(k) for k in keys]
        weights = np.array([.5/sum(a == t for a, j in keys) for t, _ in keys])
        step = weights*(((.8*p[idx]-y[idx])**2)-(p[idx]-y[idx])**2)
        occupied = set(where.values())
        scores = {}
        for mask in possibilities:
            off = tuple(t+'/'+str(k) for t, k in keys if (t, k) in occupied and not (mask & ids[t, k]))
            scores[off] = sum(v for key, v in zip(keys, step) if key in occupied and not (mask & ids[key]))
        print(name, 'distinct schedules', len(scores), f'{min(scores.values()):.8f}', f'{max(scores.values()):.8f}')
        for side, target in [('min', min(scores.values())), ('max', max(scores.values()))]:
            witness, = [r for r in output if r[:2] == [side, name]]
            assert abs(float(witness[2])-target) < 2e-7
            assert abs(scores[tuple(witness[4:])]-target) < 2e-7


def main(folder, saved):
    ticks, tags, days, x, y, b, a = load(folder)
    output = [r.split() for r in saved.read_text().splitlines()]
    print('model sample U O mixed_runs mixed_dates mixed_occupied R K U_loss O_loss K-O U-O')
    for name, p in [('B', b), ('A', a)]:
        for day in ['all']+sorted(set(days)):
            use = days != day
            label = 'all' if day == 'all' else 'omit-'+day
            counts, vals = scores([t for t, take in zip(ticks, use) if take], tags[use], x[use], y[use], p[use])
            row, = [r for r in output if r[:3] == ['loss', name, label]]
            np.testing.assert_allclose(vals, [float(row[i]) for i in (8, 9, 6, 7, 12, 13)], atol=2e-7, rtol=0)
            print(name, label, *counts, *(f'{v:.7f}' for v in vals))
    assignment_sets(folder, ticks, y, a, output)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
