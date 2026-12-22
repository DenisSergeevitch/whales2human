"""Recount with a direct-form filter and a search over candidate microphone lags."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
import ast
import csv
import sys

import numpy as np
from scipy.signal import butter, lfilter
import soundfile as sf


def detect(file):
    x, rate = sf.read(file)
    assert rate == (43900 if file.stem == '90039002' else 40000)
    y = lfilter(*butter(4, .1, btype='highpass'), x)
    del x
    power = lfilter(np.ones(20), [1.], y*y)
    del y
    # Compare each local candidate with all 400 samples on each side.
    weak, strong = [], []
    for left in range(80000, len(power), 80000):
        before = np.median(power[left-80000:left])
        block = power[left:left+80000]
        cand = np.flatnonzero(block > 9*before)+left
        if not len(cand):
            continue
        cand = cand[(power[cand] >= power[cand-1])
                    & (power[cand] >= power[(cand+1).clip(max=len(power)-1)])]
        for k in cand.tolist():
            if power[k] == power[k-400:k+401].max():
                weak.append(k)
                if power[k] > 36*before:
                    strong.append(k)
    return len(power), strong, weak


def table(streams):
    return {i: [[v-i for v in s[bisect_left(s, i-3000):bisect_right(s, i+3000)]]
                for s in streams[1:]] for i in streams[0]}


def near(lags, expected):
    return all(any(abs(h-d) <= 80 for h in values) for values, d in zip(lags, expected))


def build(lags):
    possible = [t for t, cols in lags.items() if all(cols)]
    found = defaultdict(list)
    shifted = defaultdict(Counter)
    for j in possible:
        for i in possible[bisect_left(possible, j-18000):bisect_right(possible, j-2400)]:
            for k in possible[bisect_left(possible, j+2400):bisect_right(possible, j+18000)]:
                paths, events = [], [{i, j, k}]
                # Enumerate lag triples relative to the reference.
                for left, middle, right in zip(lags[i], lags[j], lags[k]):
                    ok = [(x, y, z) for x in left for y in middle if abs(x-y) <= 80
                          for z in right if abs(y-z) <= 80 and abs(x-z) <= 80]
                    if len(ok) != 1:
                        break
                    paths.append(sorted(ok[0])[1])
                    x, y, z = ok[0]
                    events.append({i+x, j+y, k+z})
                if len(paths) == 3 and not any(
                        near(lags[p], paths) for p in possible[bisect_right(possible, i):bisect_left(possible, k)]
                        if p != j):
                    found[k].append(((i, j, k), paths, events))
    return [found[k][0] for k in sorted(found) if len(found[k]) == 1]


def verify(streams, weak, n, rows, counts):
    lags, soft = table(streams), table(weak)
    triples = build(lags)
    seen = [set(), set()]
    outcomes = [[], []]
    for prior in (0, 1):
        if counts is not None:
            assert len(triples) == counts[prior]
        for ix, (b, v, marks) in enumerate(triples):
            k = b[-1]
            for a, u, prev in reversed(triples[:ix]):
                if prior:
                    valid = 800 <= b[0]-a[-1] <= 320000
                else:
                    valid = b[0] < a[-1] <= k-800
                if (valid and sum(abs(x-y) >= 320 for x, y in zip(v, u)) >= 2
                        and not any(s & t for s, t in zip(marks, prev))):
                    break
            else:
                continue
            if k+21400 >= n:
                continue
            t = next((p for p in streams[0][bisect_right(streams[0], k):bisect_right(streams[0], k+18000)]
                      if near(lags[p], v)), k)
            if t-k <= 3400:
                continue
            last = [[t+h for h in col if abs(h-d) <= 80] for col, d in zip(lags[t], v)]
            if any(len(z) != 1 or z[0] in s for z, s in zip(last, prev[1:])):
                continue
            if rows is None:
                outcomes[prior].append(t)
                continue
            refs = set(a+b+(t,))
            disjoint = seen[prior].isdisjoint(refs)
            if disjoint:
                seen[prior].update(refs)
            shifted = [0]+[x-y for x, y in zip(u, v)]
            width = min(max(p)-min(p) for p in combinations(shifted, 3))
            missed = any(near(soft[w], v) for w in weak[0][bisect_right(weak[0], k):bisect_left(weak[0], t)])
            flags = [min(map(abs, shifted[1:])) >= 320,
                     max(abs(a[j]-a[j-1]-b[j]+b[j-1]) for j in (1, 2)) > 80,
                     max(map(max, prev)) < min(map(min if prior else max, marks)),
                     disjoint, min(map(min, last)) > k+3400, not missed, width >= 80, width >= 320]
            assert rows.pop((prior, k)) == [*a, *b, t, *u, *v, *map(int, flags)]
            # Exact units of 1/320 ms, including the forecast floor.
            hold = 4*(k-b[0])
            combined = 3*(k-b[0])+a[2]-a[0]
            target = 8*(t-k)
            errors = [abs(max(r, 27200)-target)/320 for r in (hold, combined)]
            outcomes[prior].append((a, *errors, width))
    assert not rows
    return outcomes


def read_log(log):
    cases = defaultdict(dict)
    counts, dates = defaultdict(dict), {}
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'flow':
            c = Counter(ast.literal_eval('{'+line.split('{')[1].strip()))
            counts[p[3]][int(p[1])] = c['peaks']-c['no_triple']-c['ambiguous']
        if p[0] == 'case':
            key = int(p[1]), int(p[9])
            assert key not in cases[p[3]]
            cases[p[3]][key] = list(map(int, p[4:]))
        if p[0] == 'mode':
            prior = int(p[1] == 'prior')
        if p[0] == 'date':
            dates[prior, p[1]] = int(p[2]), list(map(float, p[5:7]))
    return cases, counts, dates


def report(log):
    # Aggregate held-date losses among dates with >=3 original comparisons.
    tests = defaultdict(Counter)
    variants = defaultdict(list)
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'mode':
            prior = int(p[1] == 'prior')
        if p[0] == 'date':
            count = int(p[2])
        if p[0] in ('flow', 'reference') and p[2] not in ('clock', '2-Apr-1990', '14-OCT-90'):
            groups = [Counter(ast.literal_eval('{'+r.strip())) for r in line.split('{')[1:]]
            out = tests[int(p[1])]
            if p[0] == 'flow':
                out.update(groups[0])
                out['displaced'] += groups[1]['score']
            else:
                out['reference'] += groups[0]['score']
        if (p[0] == 'check' and p[1] not in ('clock', '2-Apr-1990', '14-OCT-90')
                and count >= 3):
            variants[prior, p[2]].append([float(v) for v in p[3:]])
    for j, counts in tests.items():
        print('held', j, dict(counts))
    for (j, label), rows in variants.items():
        print('screen', j, label, len(rows), int(sum(r[0] for r in rows)), *np.mean(rows, 0)[1:])


def clock(rows, names, n):
    def seconds(text):
        value = 0.
        for component in text.split(':'):
            value = value*60+float(component)
        return value
    row = rows[names[0][:8]]
    left, right = map(seconds, row['CU'].split('-'))
    if abs(right-left-n/40000) > .002 or abs(seconds(row['CS'])-n/40000) > .002:
        print('duration', names[0], n/40000, right-left, seconds(row['CS']))
    for f in names:
        if rows[f[:8]]['SR'] != '40000':
            print('metadata_rate', f, rows[f[:8]]['SR'])
    return left, right


def main(root, logs):
    files = [line.split()[1] for line in Path(__file__).with_name('four-channel.sha256').read_text().splitlines()]
    with (root/files[0]).open() as fp:
        rows = {r['RN']: r for r in csv.DictReader(fp)}
    ends = Counter()
    for mux, offset in [('90039001', 3), ('90007006', 4)]:
        data, _ = sf.read(root/(mux+'.flac'), dtype='int16')
        start = files.index(mux[:-1]+str(int(mux[-1])+1)+'.flac')
        for j in range(4):
            single, _ = sf.read(root/files[start+j], dtype='int16')
            assert np.array_equal(single, data[offset+j::4][:len(single)])
        print('multiplex', mux, len(single))
    for log in logs:
        print('log', log.name)
        report(log)
    tests = [read_log(log) for log in logs]
    found = defaultdict(list)
    shifted = defaultdict(Counter)
    for i in range(3, len(files), 4):
        label = files[i][:8]
        day = 'clock' if label == '90039002' else rows[label]['OD'].split()[0]
        ns, strong, weak = zip(*(detect(root/f) for f in files[i:i+4]))
        assert len(set(ns)) == 1
        left, right = clock(rows, files[i:i+4], ns[0])
        overlap = ends[label[:5]]-left
        if overlap > 0:
            print('cut_overlap', label, overlap)
        assert overlap < 2
        ends[label[:5]] = right
        for seq, f in zip(strong, files[i:i+4]):
            # Post hoc check for intense periodic interference around 60 Hz.
            cycles = abs(3*np.diff(seq)-2000) <= 60
            print('period', day, f, len(cycles), int(cycles.sum()))
        if day in ('6-Aug-1972', '19-OCT-90', '27-Apr-1995') and '--shifts' in sys.argv:
            for ms in (-3043, -2021, -1007, 1007, 2021, 3043):
                moved = [sorted((p+40*ms) % ns[0] for p in strong[0]), *strong[1:]]
                z = verify(moved, moved, ns[0], None, None)
                for j, r in enumerate(z):
                    shifted[day, j][ms] += len(r)
        for threshold, streams, (cases, counts, _) in zip([6, 3], [strong, weak], tests):
            for prior, group in enumerate(verify(streams, weak, ns[0], cases[label], counts.pop(label))):
                for a, x, y, width in group:
                    found[threshold, prior, day].append(((label, a), x, y, width))
        print('verified', label, flush=True)
    for (threshold, prior, day), group in sorted(found.items()):
        dates = tests[0 if threshold == 6 else 1][2]
        n, expected = dates.pop((prior, day))
        obs = np.mean([[x, y] for _, x, y, _ in group], axis=0)
        assert n == len(group) and np.allclose(obs, expected, rtol=0, atol=1e-8)
        print('recount', threshold, prior, day, n, len({r[0] for r in group}), *obs,
              sum(r[-1] >= 320 for r in group))
    for key, result in shifted.items():
        print('shift', *key, *result.values())
    for cases, counts, dates in tests:
        assert not counts and not dates and not any(cases.values())


if __name__ == '__main__':
    main(Path(sys.argv[1]), [Path(s) for s in sys.argv[2:4]])
