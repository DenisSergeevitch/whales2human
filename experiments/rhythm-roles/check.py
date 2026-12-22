"""Rebuild primary scores from decimal source values without the main scorer."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import fmean

import numpy as np

folder = Path(sys.argv[1])


def source(file, sha):
    p = folder/file
    assert hashlib.sha256(p.read_bytes()).hexdigest() == sha
    with p.open(encoding='utf-8-sig') as f:
        yield from enumerate(csv.DictReader(f), 2)


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def report(label, rows):
    print(label, *np.round(average(rows), 6))


def times(r):
    return tuple(Decimal(r[f'ICI{j}']) for j in range(1, int(r['nClicks'])))


# Construct independent day templates.
copies, raw = defaultdict(list), defaultdict(list)
for i, r in source('DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'):
    if int(r['Date'][-4:]) <= 2010:
        copies[r['Date'], times(r)].append((i, r))
for (day, gaps), items in copies.items():
    i, r = items[0]
    typ, w = r['CodaType'], r['IDN']
    if (len(items) == 1 and typ in {'6i', '7i', '8i', '9i'} and min(gaps) > 0
            and len(w) == 4 and w.isdigit() and int(w) and len(r['Unit']) == 1):
        raw[typ].append((i, day, w, np.log(np.array(gaps, float))))


def length(omit=None):
    totals, decisions = {}, {}
    for typ, rows in sorted(raw.items()):
        groups = defaultdict(lambda: defaultdict(list))
        for i, d, w, x in rows:
            if w != omit:
                groups[w][d].append(x)
        ids = [w for w, days in groups.items() if len(days) >= 2]
        if len(ids) < 2:
            continue
        credit = defaultdict(lambda: defaultdict(list))
        for i, d, w, x in rows:
            if w not in ids:
                continue
            profiles = np.array([np.mean([np.mean(v, axis=0) for date, v in groups[k].items()
                                          if date != d], axis=0) for k in ids])
            cost = (profiles-x)**2
            chosen = [ids[a.argmin()] for a in
                      (cost[:, :4].sum(1), cost.sum(1), cost[:, -4:].sum(1))]
            decisions[i] = (*chosen[:2], int(chosen[2] == w))
            credit[w][d].append([int(k == w) for k in chosen])
        totals[typ] = average(average(average(v) for v in days.values()) for days in credit.values())
    return totals, decisions


totals, decisions = length()
report('first full tail', totals.values())
for typ in totals:
    report('omit '+typ, [v for t, v in totals.items() if t != typ])
for w in sorted({w for rows in raw.values() for i, _, w, _ in rows if i in decisions}):
    report('omit '+w, length(w)[0].values())

excerpts = defaultdict(dict)
for i, r in source('roles.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
    rec = r['REC']
    if (rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or
            rec in {'sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'}):
        continue
    xs = tuple(accumulate([Decimal(r['TsTo'])]+[x for x in times(r) if x > 0]))
    excerpts[rec][i] = (xs[0], xs[-1], int(r['Whale']), r['guy_coda_type'], len(xs))

trials, entries = {}, defaultdict(dict)
for rec, rows in excerpts.items():
    counts = Counter(r[0] for r in rows.values())
    for i, (s, end, a, typ, n) in rows.items():
        five = n == 5 and typ in {'1+1+3', '2+3', '5R1', '5R2', '5R3'}
        other = [v for v, _, b, *_ in rows.values() if b != a and s-8 <= v < s]
        earlier = [v for v, _, b, *_ in rows.values() if b == a and v < s]
        if counts[s] == 1 and other:
            stage = 'first' if not earlier else ('return' if s-max(earlier) > 8 else 'continue')
            for mode in ('primary', 'all', 'two others'):
                if mode != 'all' and not five:
                    continue
                if mode == 'two others' and (stage == 'return' or len(other) < 2):
                    continue
                entries[mode][i] = (rec, a, stage, int(five and typ == '5R1'))

        t = s+2
        if not five or end >= t:
            continue
        recent = sorted((v, j, b) for j, (v, _, b, *_) in rows.items() if t-16 <= v <= t)
        bside = [k for k in recent if k[2] != a and k[0] >= t-8]
        if not bside:
            continue
        u, j, b = bside[-1]
        tracks = [[k for k in recent if k[2] == z] for z in (a, b)]
        if min(map(len, tracks)) < 2 or tracks[0][-1][1] != i:
            continue
        if any(counts[z[0]] > 1 for v in tracks for z in v[-2:]):
            continue
        if any(r in (a, b) and v <= t < e for v, e, r, *_ in rows.values()):
            continue
        future = [sorted((v, l) for l, (v, _, r, *_) in rows.items() if r == z and t < v <= t+8)
                  for z in (a, b)]
        if any(not f or len(f) > 1 and f[0][0] == f[1][0] for f in future):
            continue
        (v, l), (w, m) = [f[0] for f in future]
        (p, h, _), (q, k, _) = [track[-2] for track in tracks]
        x = [s-p, u-q, t-u, abs(s-u), end-s, sum(r[0] >= t-8 for r in tracks[0]),
             len(bside), int(u > s), int(typ == '1+1+3')]
        trials[i] = (rec[2:5], x, int(abs(v-w) <= Decimal('.5')), l, m)

with open(sys.argv[2]) as f:
    lines = [line.split() for line in f if line.startswith(('id ', 'entry ', 'joint '))]
assert decisions == {int(r[2]): (*r[6:8], float(r[10])) for r in lines if r[0] == 'id'}
selected = [r for r in lines if len(r) > 2 and r[1] in excerpts]
assert entries['primary'] == {int(r[3]): (r[1], int(r[2]), r[4], int(r[5] == '5R1'))
                              for r in selected if r[0] == 'entry'}
assert {i: (l, m, y) for i, (_, _, y, l, m) in trials.items()} == {
    int(r[3]): (int(r[8]), int(r[9]), int(r[11])) for r in selected if r[0] == 'joint'}
print('matched', len(decisions), len(trials), len(entries['primary']))

expected = {int(r[3]): list(map(float, r[12:14])) for r in selected if r[0] == 'joint'}
days = sorted({r[0] for r in trials.values()})
scores, rates = [], []
for d in days:
    x, y, test = (np.array(v, float) for v in zip(*[(x, y, day == d) for day, x, y, *_ in trials.values()]))
    test = test.astype(bool)
    a, b = [y[test & (x[:, -1] == flag)] for flag in (1, 0)]
    if len(a) and len(b):
        rates.append((a.mean(), b.mean()))
    losses = []
    for width in (8, 9):
        train = x[~test, :width]
        z = (x[:, :width]-train.mean(0))/train.std(0)
        offset = y[~test].mean()
        beta = np.linalg.lstsq(np.vstack([z[~test], np.eye(width)*np.sqrt(10)]),
                               np.r_[y[~test]-offset, np.zeros(width)], rcond=None)[0]
        predicted = np.clip(offset+z[test]@beta, 0, 1)
        reference = [expected[i][width-8] for i, row in trials.items() if row[0] == d]
        np.testing.assert_allclose(predicted, reference, rtol=0, atol=1e-9)
        losses.append(np.mean((predicted-y[test])**2))
    scores.append(losses)
report('alignment', rates)
report('Brier', scores)

for mode, records in entries.items():
    raw_rates, paired, n = [], [], 0
    for d in days:
        rows = [r for r in records.values() if r[0][2:5] == d]
        controls = [(rec, a, f) for rec, a, s, f in rows if s == 'continue']
        cases = [(rec, a, f) for rec, a, s, f in rows if s != 'continue']
        if controls and cases:
            raw_rates.append((fmean(r[2] for r in cases), fmean(r[2] for r in controls)))
        matched = []
        for rec, a, f in cases:
            peers = [g for name, b, g in controls if (rec, a) == (name, b)]
            if peers:
                matched.append((f, fmean(peers)))
        if matched:
            n += len(matched)
            paired.append(average(matched))
    report(mode+' raw', raw_rates)
    report(f'{mode} matched {n}', paired)
