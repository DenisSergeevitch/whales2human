"""Recount from decimal clocks, use integer dynamic programming for the bound."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from math import lcm
from pathlib import Path
import csv
import sys

import xlrd

UNIT = 8_000_000  # eighths of a nanosecond per ms
TAGS = '061b 078a 085a 090a 106a 114b 119b'.split()
ROOT, LOG = map(Path, sys.argv[1:3])
out = LOG.read_text().splitlines()


def tick(x):
    return int(round(Decimal(str(x))*10**9))


def opening(t):
    return t[1]-t[0], t[2]-t[1]


def median(v):
    s = sorted(v)
    return (s[len(s)//2]+s[(len(s)-1)//2])/2


def model(exclude):
    groups = defaultdict(list)
    with (ROOT/'S01/sperm-whale-dialogues.csv').open(encoding='utf-8-sig') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            groups[row['REC'][:6]].append((i, row))
    cases = []
    for t in TAGS:
        if t[:3] == exclude:
            continue
        choices = sorted(k for k in groups if k[2:5] == t[:3])
        use = max(choices, key=lambda k: len(groups[k]))
        for line, row in groups[use]:
            if int(float(row['nClicks'])) >= 5:
                a, b, c, d = (tick(row['ICI'+str(j)]) for j in (1, 2, 3, 4))
                assert min(a, b, c, d) > 0
                cases.append((a, b, line, (c+d)*4, t))
    days = Counter(row[-1] for row in cases)
    total = 0
    for _, _, _, cap, d in sorted(cases, key=lambda z: z[3]):
        total += Fraction(1, days[d])
        if total*2 >= len(days):
            break

    def predict(t):
        i, j = opening(t)
        ranked = sorted((abs(i-u)+abs(j-v), line, q) for u, v, line, q, _ in cases)
        return sorted(z[2] for z in ranked[:25])[12]
    return predict, cap


def records():
    m = defaultdict(dict)
    with next(ROOT.glob('dswp-2014-2016-retagged-maor-2025.csv')).open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r['Focal']:
                times = [tick(r['TsTo'])]
                for n in range(1, min(int(r['nClicks']), 41)):
                    dt = tick(r['ICI'+str(n)])
                    if dt <= 0:
                        break
                    times.append(times[-1]+dt)
                pulses = [Decimal(r[f'IPI{k}']) for k in [1, 2, 3]] if len(times)>=3 else []
                spacing = median(pulses) if pulses and all(0<x<65535 for x in pulses) else 0
                m[r['REC']][i] = (times, r['Focal']=='1.0', float(spacing))
    if '--later' in sys.argv:
        hashes = Path(__file__).with_name('inputs.sha256').read_text().splitlines()
        for row in hashes:
            path = ROOT/row.split()[-1]
            if path.suffix != '.xls' or path.parent.name != 'S04':
                continue
            if path.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
                continue
            ws = xlrd.open_workbook(str(path)).sheets()[0]
            vals = [ws.row_values(k) for k in range(1, ws.nrows)]
            if all(r[1] in (0, 1) for r in vals):
                for i, r in enumerate(vals, 2):
                    m[path.stem][i] = ([tick(x) for x in r[4:] if x != ''], bool(r[1]), float(r[3] or 0))
    return m


def decisions():
    recs = records()
    days = sorted(set(k[2:5] for k in recs))
    for day in days:
        dev = next((t for t in TAGS if t.startswith(day)), None)
        may = day in {'140', '143'}
        if not dev and '--later' not in sys.argv:
            continue
        group = {k: v for k, v in recs.items() if k[2:5] == day}
        tag = dev or min(k[2:6] for k, v in group.items() if any(r[1] for r in v.values()))
        predict, cap = model(day)
        for key, seq in group.items():
            if not may and key[2:6] != tag:
                continue
            rivals = [opening(t) for k, v in group.items() if k[:6] != key[:6]
                      for t, w, _ in v.values() if w and len(t) >= 3]
            times = {i: z[0] for i, z in seq.items()}
            is_b = {i for i in seq if seq[i][1]}
            for i in is_b:
                t = times[i]
                if len(t) < 3:
                    continue
                issue = t[2]
                prefix = {r: [u for u in times[r] if u <= issue] for r in times}

                def ok(r, n):
                    q = prefix[r][:n]
                    if len(q) < n:
                        return False
                    if r in is_b and any(max(abs(x-y) for x, y in zip(opening(q), rv)) <= 2_000_000
                                         for rv in rivals):
                        return False
                    return all(abs(u-v)>2_000_000 for k in prefix if k != r
                               for v in prefix[k] for u in q)

                if not ok(i, 3) or any(t[0] <= u for r in is_b-{i} for u in prefix[r]):
                    continue
                cues = [r for r in times if r not in is_b and 0 < t[0]-times[r][0] <= 5*10**9]
                if not cues:
                    continue
                a = max(cues, key=lambda r: times[r][0])
                if not ok(a, 5) or issue-times[a][4] < 10**8:
                    continue
                if len(t) < 5:
                    yield day, None
                    continue
                prior = [r for r in is_b if 0 < t[0]-times[r][0] <= 30*10**9
                         and ok(r, 5) and times[r][4] < t[0]]
                p = max(prior, key=lambda r: times[r][0], default=0)

                def outcome(r):
                    return (times[r][4]-times[r][2])*4

                k = predict(t)
                own = outcome(p)-predict(times[p]) if p else 0
                cue = outcome(a)-predict(times[a])
                b = max(20*UNIT, k+adjust(own))
                col = int(any(abs(u-v) <= 2_000_000 for j in times if j != i
                              for v in times[j] for u in t[3:5]))
                pulse = [seq[r][2] for r in (a, i)]
                diff = abs(pulse[0]-pulse[1]) if min(pulse)>0 else -1
                last = opening(t)[1]*8
                yield day, ((day, key, i, a, p, col), diff, (last, min(cap, last), k, own, b, cue, outcome(i)))


def adjust(x):
    return min(max(x//4, -20*UNIT), 20*UNIT)


def exact(data, sign):
    # Minimize weighted L1 on all knots. A transition permits any
    # nondecreasing step, with ties in cue size forced to use one step.
    days = Counter(row[0] for row in data)
    common = lcm(*days.values())
    saved = 0
    for direction in [-1, 1]:
        grouped = defaultdict(list)
        for day, y, x in data:
            if x*sign*direction > 0:
                grouped[abs(x)].append((direction*y, common//days[day]))
        knots = sorted({0, 20*UNIT} | {y for group in grouped.values() for y, _ in group if 0<y<20*UNIT})
        value = [0]*len(knots)
        for key in sorted(grouped):
            value = [v+sum((abs(y)-abs(y-q))*w for y, w in grouped[key])
                     for q, v in zip(knots, accumulate(value, max))]
        saved += max(value)
    return float(Fraction(saved, common*len(days)*UNIT))


cases = {}
score = defaultdict(list)
unknown = Counter()
for line in out:
    if line.startswith('case '):
        f = line.split()
        cases[f[2], f[3], int(f[4])] = f
for day, trial in decisions():
    if trial is None:
        unknown[day] += 1
        continue
    idx, diff, expected = trial
    row = cases.pop(idx[:3])
    assert tuple(map(int, row[5:8])) == idx[3:]
    assert abs(float(row[8])-diff) < 1e-8
    assert all(abs(float(v)*UNIT-u) < .001 for v, u in zip(row[9:], expected))
    base, cue, truth = expected[-3:]
    score[row[1]].append((day, truth-base, cue))
assert not cases
for panel, data in score.items():
    line = next(r for r in out if r.startswith('score '+panel+' ')).split()
    other = next(r for r in out if r.startswith('reverse '+panel+' ')).split()
    groups = Counter(d for d, _, _ in data)
    assert len(data) == int(line[2])
    for s, low, high in ((1, line[-2], line[-1]), (-1, other[2], other[3])):
        gain = sum(Fraction(abs(y)-abs(y-s*adjust(x)), groups[d]*len(groups)*UNIT) for d, y, x in data)
        best = exact(data, s)
        print('checked', panel, s, len(data), float(gain), best)
        assert abs(float(gain)-float(low))<1e-7 and abs(best-float(high))<1e-7
print('unresolved', dict(unknown))
