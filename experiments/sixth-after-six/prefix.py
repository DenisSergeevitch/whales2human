"""T-3148. Challenge the fifth-click decision and replay the four rosters."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from math import log
from pathlib import Path
from statistics import mean

reader = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'omnibus_form.py'))
records = {k: v for k, v in reader['read'](sys.argv[1]).items() if k[0] in reader['DEV']}
reader['mark_disputed'](records)
days = sorted(set(reader['DEV'].values()))
alternatives = ((), (.100,), (.200,))
peers = defaultdict(list)
for (tag, rec), calls in records.items():
    for call in calls:
        if call['focal']:
            peers[call['date']].append((tag, call))


def replace_gaps(b, gaps):
    return dict(b, n=len(gaps)+1, ici=gaps, dur=sum(gaps), end=b['start']+sum(gaps))


def visible(c, cutoff):
    gaps = []
    for gap in c['ici']:
        if gap <= 0 or c['start'] + sum(gaps + [gap]) > cutoff:
            break
        gaps.append(gap)
    return replace_gaps(c, gaps)


def decision(calls, b):
    previous = [c for c in calls if c['focal'] and
                (c['start'], c['row']) < (b['start'], b['row'])]
    if not previous:
        return 'first'
    p = max(previous, key=lambda c: (c['start'], c['row']))
    gap = b['start'] - p['end']
    if not 0 < gap <= 30:
        return 'gap'
    a = max((c for c in calls if not c['focal'] and
             p['end'] < c['start'] and c['end'] < b['start']),
            key=lambda c: (c['end'], c['row']), default=None)
    if not a:
        return 'no_A'
    x = tuple(map(log, b['ici'][:4]+[gap])) + (p['n'] >= 6,)
    return p['row'], a['row'], x, int(a['n'] >= 6), b['start']-a['end']


def local(calls, b, t):
    stream = [visible(c, t) for c in calls if c['start'] <= t and c['row'] != b['row']]
    return decision(stream, visible(b, t))


def dispute(tag, b):
    # Apply the parent function to the target and the fixed other-tag references.
    test = {(tag, ''): [b.copy()]}
    for other, c in peers[b['date']]:
        if other != tag:
            test.setdefault((other, ''), []).append(c.copy())
    reader['mark_disputed'](test)
    return test[tag, ''][0]['disputed']


def decimal_check(ids):
    # Rebuild the four target flags from source text, independently of the reader.
    rows = {}
    with open(sys.argv[1], encoding='utf-8') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r['Tag'] in reader['DEV'] and r['Focal'] == '1.0':
                n = int(float(r['nClicks']))
                rows[i] = r['Tag'], n, tuple(Decimal(r[f'ICI{k}']) for k in range(1, min(n, 41)))
    for i, flags in ids.items():
        tag, n, gaps = rows[i]
        options = [gaps, gaps[:4], gaps[:4]+(Decimal('.1'),), gaps[:4]+(Decimal('.2'),)]
        other = [(count, g) for u, count, g in rows.values() if u != tag and u[:5] == tag[:5]]
        assert flags == [any(count == length and len(g) == len(h) and
                             max(abs(a-b) for a, b in zip(g, h)) < Decimal('.002')
                             for count, h in other) for length, g in zip((n, 5, 6, 6), options)], i


def build():
    flags = {}
    totals = Counter()
    rosters = {name: [] for name in ('parent', 'P_only', 'neither', 'local')}
    marked = {c['row'] for calls in records.values() for c in calls if c['disputed']}
    for group, calls in records.items():
        for b in calls:
            if not b['focal']:
                continue
            if len(b['ici']) < 4 or min(b['ici'][:4]) <= 0:
                totals['short'] += 1
                continue
            t = b['start'] + sum(b['ici'][:4])
            raw = decision(calls, b)
            cut = local(calls, b, t)
            variants = [replace_gaps(b, b['ici'][:4]+list(s)) for s in alternatives]
            fake = [dict(b, start=start, focal=focal, row=-j, ici=[.1, .1], n=3)
                    for j, (start, focal) in enumerate(((t, True), (t+.05, True),
                                                       (t+.05, False)), 1)]
            for v in variants:
                assert local(calls+fake, v, t) == cut
                assert decision(calls, v) == raw  # all inputs to both fixed fits
            totals['tested'] += 1
            base = dict(day=b['date'], group=group, row=b['row'], y=int(b['n'] >= 6))
            for name, result in [('local', cut), ('neither', raw)]:
                if isinstance(result, str):
                    totals[name, result] += 1
                    continue
                p, a, x, cue, margin = result
                case = dict(base, p=p, a=a, x=x, cue=cue, margin=margin)
                rosters[name].append(case)
                if name == 'local':
                    continue
                f = [b['disputed']] + [dispute(group[0], v) for v in variants]
                flags[b['row']] = f
                if len(set(f)) > 1:
                    print('flag', b['row'], f)
                if p not in marked:
                    for tag, ref in peers[b['date']]:
                        if tag != group[0] and ref['n'] >= 5 and all(
                            abs(x-y) < .002 for x, y in zip(b['ici'][:4], ref['ici'])
                        ):
                            print('possible', b['row'], ref['row'])
                keep = [int(p not in marked and not bad) for bad in f]
                totals[b['date'], cue, 'candidate'] += 1
                if p not in marked:
                    rosters['P_only'].append(case)
                if keep[0]:
                    rosters['parent'].append(case)
                else:
                    totals[cue, 'P' if p in marked else 'B'] += 1
                if len(set(keep)) > 1:
                    totals[b['date'], cue, 'flip'] += 1
                    print('flip', b['date'], p, a, b['row'], cue, base['y'], *keep)
    decimal_check(flags)
    print('checks', totals)
    return rosters


def rotate(cases, margin):
    last = {}
    rows = [c.copy() for c in cases if c['margin'] >= margin]
    for c in rows:
        last[c['group']] = c['cue']
    for c in rows:
        c['shift'] = last[c['group']]
        last[c['group']] = c['cue']
    return rows


def predict(b, pool):
    train = [(sum((x-z)**2 for x, z in zip(b['x'], u['x'])), u)
             for u in pool if u['day'] != b['day']]
    probs = [0]
    for key in (None, 'cue', 'shift'):
        order = sorted((d + (key is not None and b[key] != u[key]), u['row'], u['y'])
                       for d, u in train)
        probs.append(mean(y for _, _, y in order[:15]))
    return probs


def score(rows, pool, name=None):
    losses = defaultdict(list)
    misses = Counter()
    for b in rows:
        probs = predict(b, pool)
        losses[b['day']].append([(p-b['y'])**2 for p in probs])
        misses.update(i for i, p in enumerate(probs) if (p >= .5) != b['y'])
        if name and '--rows' in sys.argv:
            print(name, b['day'], b['row'], b['a'], b['cue'], b['shift'], b['y'],
                  *probs, 'miss' if (probs[2] >= .5) != b['y'] else 'hit')
    dates = {d: list(map(mean, zip(*v))) for d, v in sorted(losses.items())}
    avg = list(map(mean, zip(*dates.values())))
    if name:
        for day, values in dates.items():
            print(name, day, len(losses[day]), *map(fmt, values))
        print(name, len(rows), Counter((b['cue'], b['y']) for b in rows),
              'rotated', sum(b['cue'] != b['shift'] for b in rows),
              'misses', misses, 'mean', *map(fmt, avg))
    return avg[1]-avg[2]


def fmt(x):
    return f'{x:.9f}'



def extend(rows):
    for delay in (.3, .4, .5):
        counts = Counter()
        for row in rows:
            calls = records[row['group']]
            by_id = {c['row']: c for c in calls}
            a, b = by_id[row['a']], by_id[row['row']]
            t = b['start'] + sum(b['ici'][:4])
            if not 3 <= a['n'] <= 39 or min(a['ici']) <= 0 or a['end']+delay <= t:
                continue
            changed = [replace_gaps(c, c['ici']+[delay]) if c is a else c for c in calls]
            assert local(calls, b, t) == local(changed, b, t)
            result = decision(changed, b)
            counts['tested'] += 1
            if result == 'no_A':
                counts['lost'] += 1
            else:
                p, alt, x, bit, margin = result
                assert alt != row['a'] and x == row['x']
                counts['replaced'] += 1
                counts['bit'] += bit != row['cue']
                old = predict(row, rows)
                new = predict(dict(row, cue=bit), rows)
                assert old[1] == new[1]
                counts['probability'] += old[2] != new[2]
            print('extended', delay, row['row'], row['a'], row['cue'],
                  fmt(a['end']+delay-t), '-' if result == 'no_A' else alt)
        print('stress', delay, counts)


def sensitivity(rosters):
    calls = {c['row']: c for group in records.values() for c in group}
    for drop in (2229, 2516):
        rows = rotate([r for r in rosters['neither'] if r['row'] != drop], 0)
        print('drop', drop, fmt(score(rows, rows)))
    cases = [r for r in rosters['local'] if not any(
        calls[r[k]]['disputed'] for k in ('p', 'row'))]
    for step in ('flags', 'three', 'restore'):
        if step == 'three':
            def enough(r):
                b = calls[r['row']]
                return visible(calls[r['a']], b['start']+sum(b['ici'][:4]))['n'] >= 3
            cases = [r for r in cases if enough(r)]
        if step == 'restore':
            cases = [dict(r, cue=1) if r['a'] == 1802 else r for r in cases]
        rows = rotate(cases, 0)
        print('sensitivity', step, len(rows), fmt(score(rows, rows)))


rosters = build()
extend(rotate(rosters['parent'], 0))
sensitivity(rosters)
original = {}
for label, cases in rosters.items():
    for m in (0, .5):
        rows = rotate(cases, m)
        if label == 'parent':
            original[m] = rows
        gain = score(rows, rows, label+str(m))
        print('gain', fmt(gain), 'fixed', fmt(score(rows, original[m])))
        for d in days:
            rest = [r for r in rows if r['day'] != d]
            print('omit', d, fmt(score(rest, rest)))
