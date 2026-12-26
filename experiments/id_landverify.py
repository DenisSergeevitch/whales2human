"""Independent quaternion check on the local id_landroster.py output."""
from collections import Counter
import csv
import json
import runpy
from pathlib import Path
import sys
import numpy as np


def unit(x):
    return np.array(x) / np.linalg.norm(x)


def rotation(train):
    weights = Counter((r['a'], r['b']) for r in train)
    # Quadratic form of y dot R(q)x in scalar-first unit quaternion q.
    k = np.zeros((4, 4))
    h = np.zeros((3, 3))
    for r in train:
        w = 1 / weights[r['a'], r['b']]
        x, y = unit(r['x']), unit(r['ys'][r['j']])
        h += w * np.outer(x, y)
        k[0, 0] += w * (x @ y)
        k[1:, 0] += w * np.cross(x, y)
    k[0, 1:] = k[1:, 0]
    k[1:, 1:] = h + h.T - np.eye(3) * np.trace(h)
    if np.linalg.svd(h, compute_uv=False)[1] <= 1e-12:
        return None
    return np.linalg.eigh(k)[1][:, -1]


def rank(q, r):
    if q is None:
        return None, np.inf, np.inf
    s, v = q[0], q[1:]
    x = unit(r['x'])
    z = x + 2 * np.cross(v, s * x + np.cross(v, x))
    angles = np.degrees(np.arccos(np.clip([z @ unit(y) for y in r['ys']], -1, 1)))

    def nearest(ids):
        order = sorted(ids, key=angles.__getitem__)
        if len(order) > 1 and angles[order[1]] - angles[order[0]] <= 1e-10:
            return None, np.inf
        return order[0], angles[order[0]]

    winner, distance = nearest(range(len(angles)))
    _, backup = nearest(set(range(len(angles))) - {r['j']})
    return winner, distance, backup


def replay(rows):
    for day in sorted({r['day'] for r in rows}):
        held = [r for r in rows if r['day'] == day]
        a, b = ({r[k] for r in held} for k in ('a', 'b'))
        q = rotation([r for r in rows if r['a'] not in a and r['b'] not in b])
        seen = set()
        for r in sorted(held, key=lambda x: (x['t'], x['i'])):
            pair = r['a'], r['b']
            if pair in seen or len(r['ys']) < 2:
                continue
            seen.add(pair)
            yield r, *rank(q, r)


def summary(label, data):
    n = len(data)
    good = sorted(d for r, k, d, _ in data if k == r['j'])
    sub = sorted(b for _, _, _, b in data if np.isfinite(b))
    budget, half = n // 10, (n + 1) // 2
    best = sum(x < sub[budget] for x in good) if len(sub) > budget else len(good)
    minimum = sum(y <= good[half-1] for y in sub) if len(good) >= half else None
    sweep = [(sum(d <= t for d in good), sum(d <= t for d in sub))
             for t in set(good + sub + [-1])]
    assert best == max(a for a, b in sweep if b <= budget)
    assert minimum == min((b for a, b in sweep if a >= half), default=None)
    issued = sum(d <= 15 for _, _, d, _ in data)
    hits = sum(d <= 15 for d in good)
    chance = sum(1 / len(r['ys']) for r, *_ in data)
    return [label, n, len(good), f'{chance:.6f}', hits, issued-hits, n-issued,
            sum(b <= 15 for b in sub), budget, best, half, minimum]


if __name__ == '__main__':
    rows = json.loads(Path(sys.argv[1]).read_text())
    predictions = list(replay(rows))
    if len(sys.argv) > 2:
        reference = runpy.run_path(sys.argv[2])['score'](rows)
        lookup = {(r['a'], r['b']): r for r in reference}
        assert len(lookup) == len(reference) == len(predictions)
        delta = []
        for r, k, d, b in predictions:
            other = lookup.pop((r['a'], r['b']))
            assert all(other[f] == r[f] for f in ('day', 't', 'i', 'j'))
            assert k == other['top'] and (d <= 15) == other['issued']
            assert (b <= 15) == other['substitute']
            delta.extend([abs(d - other['min_deg']), abs(b - other['backup_deg'])])
        print(len(reference), 'queries agree, maximum absolute angle difference', max(delta))
    days = sorted({r['day'] for r, *_ in predictions})
    with Path(__file__).with_name('id-landverify.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(('subset n top uniform_expected correct15 wrong15 hold15 '
                      'substitute15 budget max_correct half min_substitutes').split())
        out.writerow(summary('all', predictions))
        for omit in (False, True):
            for day in days:
                part = [p for p in predictions if (p[0]['day'] == day) != omit]
                out.writerow(summary(('omit-' if omit else '') + day, part))
