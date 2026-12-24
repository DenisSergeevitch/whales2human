"""Rebuild primary cases with scalar clocks and pressure, then refit by least squares."""
import argparse
import csv
import math
import os
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from runpy import run_path
from statistics import mean

for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[variable] = '1'

import numpy as np

SOURCE = run_path(str(Path(__file__).resolve().parents[1]/'incoming'/'score.py'))
DEV, LATER = SOURCE['DEV'], SOURCE['LATER']
D = Decimal


def reference(root):
    calls, ids, disputed = SOURCE['calls_by_tag'](root, DEV+LATER)
    for tag in DEV+LATER:
        fs, sensors = SOURCE['sensors'](root, tag)
        depth, pitch = sensors[:, 0], sensors[:, 2]
        limit = len(depth)
        if tag in LATER:
            limit = next((i+1 for i in range(len(depth)-1, -1, -1) if depth[i] > 5), 0)
        queue = sorted(calls[tag], key=lambda c: (c.t, c.row))
        marks = defaultdict(list)
        for call in queue:
            at = call.t
            marks[call.row].append(at)
            for gap in call.gaps[:call.n-1]:
                if gap <= 0:
                    break
                at += gap
                marks[call.row].append(at)

        def finite(series, a, b):
            return all(math.isfinite(float(sample)) for sample in series[int(a*fs):int(b*fs)+1])

        def speed(a, b):
            readings = depth[int(a*fs):int(b*fs)+1].tolist()
            n = len(readings)
            center = mean(readings)
            return sum(i*(value-center) for i, value in enumerate(readings)) * float(fs) * 12/(n*(n*n-1))
        ready = D('-Infinity')
        for call in queue:
            t = call.t
            q = t+1
            if (not call.other or call.row in disputed or len(marks[call.row]) < 3
                    or min(call.gaps[0], call.gaps[1]) < D('.015') or marks[call.row][2] > q):
                continue
            if any(other.row != call.row and any(t-D('.1') <= a <= q for a in marks[other.row])
                   for other in queue if other.t <= q):
                continue
            if (t < 15 or int(q*fs) >= limit or not finite(depth, t-15, q)
                    or not finite(pitch, t-15, q)):
                continue
            v0 = speed(t-D('2.1'), t-D('.1'))
            if abs(v0) < .1 or t < ready:
                continue
            ready = q+5
            if int(ready*fs) >= limit or not finite(depth, q, ready):
                continue
            s = -1 if v0 < 0 else 1
            four = [s*speed(q-k-2, q-k) for k in (0, 2, 4)] + [s*speed(q-8, q)]
            p = pitch[int(q*fs)]
            x = [s, depth[int(q*fs)], p, *four, abs(v0),
                 s*(p-pitch[int((q-2)*fs)]), s*(p-pitch[int((q-8)*fs)])]
            earlier = [c for c in queue if c.t < t and c.row not in disputed]
            for flag in (False, True):
                prior = [c.t for c in earlier if c.other == flag and c.t >= t-10]
                x.extend([len(prior), float(t-prior[-1]) if prior else 10.])
            same_rec = [c.t for c in earlier if c.rec == call.rec]
            x.extend([math.log1p(float(t-same_rec[0]) if same_rec else 0.), math.log1p(len(same_rec))])
            span = float(marks[call.row][2]-t)
            yield (tag, call.row), ids[tag], x, span, s, abs(v0), s*speed(q+1, q+5), four[0]


def check(root, path):
    with path.open(newline='', encoding='utf-8') as handle:
        scores = list(csv.DictReader(handle))
    cases = list(reference(root))
    assert [r[0] for r in cases] == [(s['tag'], int(s['row'])) for s in scores]
    keys, ids, features, spans, signs, before, observed, repeat = zip(*cases)
    for field, actual in [('span', spans), ('sign', signs), ('before', before),
                          ('observed', observed), ('repeat', repeat)]:
        np.testing.assert_allclose(actual, [float(r[field]) for r in scores], atol=1e-10, rtol=0)

    def regress(x, train, test):
        x = np.asarray(x)
        active = x[train].max(axis=0) != x[train].min(axis=0)
        z = x[:, active]
        z = (z-z[train].mean(axis=0))/z[train].std(axis=0)
        response = np.asarray(observed)[train]
        design = np.concatenate([z[train], np.sqrt(10)*np.eye(z.shape[1])])
        target = np.concatenate([response-response.mean(), np.zeros(z.shape[1])])
        slope = np.linalg.lstsq(design, target, rcond=None)[0]
        return response.mean() + z[test]@slope

    models = {'history': features, 'sound': [x+[math.log(span)] for x, span in zip(features, spans)]}
    summary = defaultdict(list)
    for tag in DEV+LATER:
        test = np.asarray([key[0] == tag for key in keys])
        if not test.any():
            continue
        test_id = np.asarray(ids)[test][0]
        train = np.asarray([key[0] in DEV and key[0] != tag and who != test_id
                            for key, who in zip(keys, ids)])
        values = np.asarray(observed)[test]
        losses = []
        for field, x in models.items():
            estimates = regress(x, train, test)
            np.testing.assert_allclose(estimates, [float(r[field]) for r in scores if r['tag'] == tag],
                                       atol=1e-10, rtol=0)
            losses.append(mean(((estimates-values)**2).tolist()))
        summary[tag in LATER].append(losses)
        print(tag, sum(test), *losses)
    print('verified rows', len(cases))
    for later, rows in sorted(summary.items()):
        h, s = map(mean, zip(*rows))
        print('later' if later else 'earlier', 'history/sound MSE', h, s, 'percent saved', 100*(h-s)/h)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('scores', type=Path)
    args = parser.parse_args()
    check(args.root, args.scores)
