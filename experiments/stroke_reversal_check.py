"""T-414 independent replay. Use the same arguments as stroke_reversal.py."""
import argparse
import gzip
import hashlib
import math
import re
import struct
from pathlib import Path

import numpy as np


def parse(folder):
    """Fixed XDR locations in the hashed release, independent of R attribute parsing."""
    for line in Path(__file__).with_name('stroke-reversal.sha256').read_text().splitlines():
        digest, name = line.split()
        with (folder / name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
    with gzip.open(folder / 'Supplementary_data.Rdata', 'rb') as f:
        raw = f.read()
    levels = re.findall(rb'sw19_([0-9]{3}[a-z])', raw[212732:213047])
    names = re.findall(rb'[a-zA-Z_][a-zA-Z_0-9]+', raw[2480253:2480570])
    assert names[:2] == [b'datetime', b'ind']
    assert names[6:8] == [b'BUZZ_pres', b'fluken'] and names[10] == b'depth_first'

    def vector(offset, fmt='d'):
        assert struct.unpack_from('>I', raw, offset-4)[0] == 17710
        return struct.unpack_from('>17710' + fmt, raw, offset)

    series = {k.decode(): [] for k in levels}
    for tag, seconds, strokes, depth, flag, mask in zip(
            vector(141854, 'i'), vector(64), vector(921495), vector(1275856),
            vector(779807), vector(2551523, 'i'), strict=True):
        group = series[levels[tag-1].decode()]
        tick = round(seconds*10)
        assert not group or tick == group[-1][0] + 600
        fresh = mask == 1 and math.isfinite(strokes) and math.isfinite(depth) and flag in (0, 1)
        group.append((tick, strokes, depth, flag, fresh))
    return series


def reconstruct(series):
    records, segments, keep, counts = [], [], [], []
    directions = '241a 241b 244a 245a 255b 255c 259a 259b'.split()
    for direction, name in enumerate(directions):
        a, b = series[name], series[directions[direction ^ 1]]
        covered = changed = 0
        last = -2
        for i in range(2, len(b)):
            tick = b[i][0]
            j = (tick - a[0][0]) // 600 - 2
            future = (tick - a[0][0]) // 600 + 1
            if j < 2 or future >= len(a):
                continue
            if not all(v[4] for v in b[i-2:i+1] + a[j-2:future+1]):
                continue
            if last != i-1:
                segments.append([])
            last = i
            segments[-1].append([a[j][3], a[j+1][3], a[future][3]])
            covered += 1
            _, first, d0, f0, _ = b[i-2]
            _, second, d1, f1, _ = b[i-1]
            keep.append(first != second)
            if first == second:
                continue
            changed += 1
            third = b[i][1]
            reversal = int(first < second > third or first > second < third)
            _, s, u, h, _ = a[j-2]
            _, r, v, g, _ = a[j-1]
            lag = tick - a[j][0] - 600
            assert 600 <= lag < 1200 and a[future][0] > tick
            records.append([direction//2, direction, tick, a[j][0], third, reversal,
                            first, second, second-first, abs(first-second), 1 if second > first else -1,
                            d1, d1-d0, f0, f1, s, r, int(r > 0), v, v-u, h, g, lag/10])
        counts.append([len(b), covered, changed])
    sizes = list(map(len, segments))
    raw = np.array([entry for part in segments for entry in part])
    random = np.random.default_rng(20261221)
    controls = list(raw.T)
    for _ in range(499):
        source = []
        for segment in segments:
            offset = int(random.integers(1, len(segment)))
            source.extend(row[0] for row in segment[-offset:] + segment[:-offset])
        controls.append(source)
    return np.array(records), np.array(controls)[:, keep], counts, sizes


def newton(train, test, response):
    center = np.mean(train, axis=0)
    scale = np.sqrt(np.mean((train-center)**2, axis=0))
    scale[scale == 0] = 1
    z = np.column_stack([(train-center)/scale, np.ones(len(train))])
    w = np.zeros(z.shape[1])
    penalty = np.eye(len(w))
    penalty[-1, -1] = 0
    for _ in range(50):
        prob = 1 / (1 + np.exp(-(z @ w)))
        rhs = z.T @ (response-prob) - penalty @ w
        curvature = (z.T * (prob * (1-prob))) @ z + penalty
        step = np.linalg.solve(curvature, rhs)
        w += step
        if np.linalg.norm(step) < 1e-11:
            return 1 / (1 + np.exp(-((test-center)/scale @ w[:-1] + w[-1])))
    raise RuntimeError('Newton iteration failed')


def replay(table, cues):
    """Refit every draw. Do not consult the saved audit during reconstruction."""
    pair, direction = table.T[:2]
    y = table[:, 5]
    masks = [pair == k for k in range(4)] + [direction == k for k in range(8)] + [pair >= 0]
    rates = []
    for m in masks:
        on = m & (cues[0] > 0)
        off = m & ~on
        rates.append([sum(m), sum(on), sum(y[on])/sum(on), sum(off), sum(y[off])/sum(off)])
    pred = np.empty((len(cues), 4, len(table)))
    for test in masks[:4]:
        train = ~test
        for k, x in enumerate(cues):
            for up in (True, False):
                same = (table[:, 7] > table[:, 6]) == up
                p = np.mean(y[train & same])
                pred[k, 0, test & same] = p
                for bit in (0, 1):
                    group = same & (x == bit)
                    sample = y[train & group]
                    pred[k, 1, test & group] = np.mean(sample) if sample.size else p
            for idx, z in enumerate([table[:, 6:], np.c_[table[:, 6:], x]], 2):
                pred[k, idx, test] = newton(z[train], z[test], y[train])
    scores = np.empty((len(cues), len(masks), 4, 2))
    for g, mask in enumerate(masks):
        residual = np.abs(pred[:, :, mask] - y[mask])
        scores[:, g, :, 0] = (residual * residual).mean(axis=2)
        scores[:, g, :, 1] = -np.log1p(-residual.clip(1e-12, 1-1e-12)).mean(axis=2)
    gains = np.stack([scores[:, :, i] - scores[:, :, -1] for i in (0, 2)], axis=2)
    groups = gains[:, :4]
    avg = np.sum(groups, axis=1) * .25
    loo = np.stack([np.delete(groups, i, axis=1).mean(1) for i in range(4)], axis=1)
    width = 3.182446305284263 * np.sqrt(((groups[0]-avg[0])**2).sum(0)/12)
    ci = [avg[0]-width, avg[0]+width]
    sign = [[sum(math.comb(4, k) for k in range(sum(groups[0, :, i, j] > 0), 5))/16
             for j in range(2)] for i in range(2)]
    sorted_null = np.sort(avg[3:, :, 0], axis=0)
    lower, remainder = divmod(95 * (len(sorted_null)-1), 100)
    q95 = sorted_null[lower] + (sorted_null[lower+1] - sorted_null[lower]) * (remainder/100)
    control = [q95,
               (1 + np.sum(sorted_null >= avg[0, :, 0], axis=0))/500]
    misses = sorted(np.flatnonzero(cues[0]), key=lambda i: -abs(pred[0, 3, i] - y[i]))[:3]
    return dict(rates=rates, pred=pred, scores=scores, gains=gains, avg=avg,
                loo=loo, ci=ci, sign=sign, control=control, misses=misses)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('audit', type=Path)
    args = p.parse_args()
    data, cues, counts, runs = reconstruct(parse(args.source))
    computed = dict(data=data, cues=cues, counts=counts, runs=runs, **replay(data, cues))
    with np.load(args.audit, allow_pickle=False) as saved:
        if set(saved.files) != set(computed):
            raise ValueError('Inconsistent audit contents')
        for key, values in computed.items():
            expected = saved[key]
            if np.shape(values) != expected.shape:
                raise ValueError(key)
            error = np.max(abs(expected-values))
            print(key, expected.shape, 'max absolute difference', error)
            if not error < 1e-6:
                raise ArithmeticError(key)
    print('Independent replay passed')
