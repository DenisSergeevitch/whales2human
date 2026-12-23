"""T-1636: distinguish a short endpoint from never reaching a depth band."""
import sys
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path

import numpy as np
import rdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from layer_pass_check import read


def reaches(sign, level, depths):
    return any(sign * (z - level) >= -10 for z in depths)


@dataclass(frozen=True)
class Window:
    b: str
    time: int  # integer tenths of seconds
    sign: int
    level: float
    depths: tuple
    mark: int
    endpoint: int


def construct(windows, flag, budget):
    # Constant absolute speed on each minute, possibly a single reversal.
    # First install all sampled segments, then edit each at most once.
    segments = {}
    for w in windows:
        for k in (0, 1):
            key = w.b, w.time + 600 * k
            direct = w.depths[k:k+2]
            if segments.setdefault(key, direct) != direct:
                raise ValueError('Inconsistent shared depth segment')
    assert len({(w.b, w.time) for w in windows}) == len(windows)
    bends = 0
    for w in windows:
        if w.mark != flag or w.endpoint or reaches(w.sign, w.level, w.depths):
            continue
        turn = w.level - 9 * w.sign
        x, y, _ = w.depths
        if abs(x - turn) + abs(turn - y) <= budget:
            segments[w.b, w.time] = (x, turn, y)
            bends += 1
    labels = []
    for w in windows:
        first = segments[w.b, w.time]
        last = segments[w.b, w.time + 600]
        assert (first[0], first[-1], last[-1]) == w.depths and last[0] == first[-1]
        for segment in (first, last):
            assert sum(abs(y - x) for x, y in pairwise(segment)) <= budget
        hit = reaches(w.sign, w.level, first + last)
        labels.append(2 if w.endpoint == 2 else int(hit))
    return labels, bends


def score(rows, probs, q, labels):
    recoded = [replace(r, y=y) for r, y in zip(rows, labels, strict=True)]
    w = run.weights(rows)
    h, c, f = run.loss(recoded, probs[:3]) @ w
    # Short -> middle changes log2(F/C) by log2 of the odds multiplier.
    original = run.loss(rows, probs[:3])
    shift = [r.mark - qi if r.y == 0 and y == 1 else 0
             for r, qi, y in zip(rows, q, labels, strict=True)]
    assert abs((c - f) - w @ (original[1] - original[2] + shift)) < 1e-12
    return h, c, f, c - f


def counts(windows, mark):
    short = [w for w in windows if w.mark == mark and w.endpoint == 0]
    start = sum(reaches(w.sign, w.level, w.depths[:1]) for w in short)
    minute = sum(reaches(w.sign, w.level, w.depths[1:2]) for w in short)
    past = sum(w.sign * (w.depths[1] - w.level) >= 10 for w in short)
    either = sum(reaches(w.sign, w.level, w.depths[:2]) for w in short)
    return len(short), start, minute, int(past), either


def window(row, tracks):
    b = tracks[row.b]
    (a,) = [v for k, v in tracks.items() if k != row.b]
    (i,) = np.flatnonzero(b.rows == row.b_row)
    (j,) = np.flatnonzero(a.rows == row.a_row)
    level = a.depth[j + 1]
    z = tuple(b.depth[i:i+3])
    assert run.classify(row.x[1], level, z[-1]) == row.y
    return Window(row.b, row.time, row.x[1], level, z, row.mark, row.y)


def verify(root, rows, labels, observed):
    # Independent clock join; look up the intermediate depth by tag and UTC.
    data, _, _ = read(root, True)  # checks the S160W pin
    table = rdata.read_rda(root / 'S160W/Supplementary_data.Rdata')['mtab']
    lookup = {(str(tag), round(10 * t)): z for tag, t, z in
              table[['ind', 'datetime', 'depth_first']].itertuples(index=False, name=None)}
    ref = {}
    totals = {(g, m): np.zeros(5, dtype=int) for g in [*data.group.unique(), 'all'] for m in (0, 1)}
    for s in data.itertuples():
        key = (s.group, s.name_b, s.recipient_b, int(s.row_a))
        mid = lookup['sw19_' + s.name_b, s.time_b + 600]
        assert np.isfinite(mid)
        if s.d0_a > s.d0_b:
            edge, far = s.d0_a - 10, s.d0_a + 10
            short, past = s.later < edge, s.later >= far
            start, minute, beyond = s.d0_b >= edge, mid >= edge, mid >= far
        else:
            edge, far = s.d0_a + 10, s.d0_a - 10
            short, past = s.later > edge, s.later <= far
            start, minute, beyond = s.d0_b <= edge, mid <= edge, mid <= far
        if short:
            for group in (s.group, 'all'):
                totals[group, s.f1_a] += (1, start, minute, beyond, start or minute)
        visited = start or minute or not short
        ref[key] = (s.f1_a, 2 if past else int(visited))
    assert len(ref) == len(data) == len(rows) == len({r.key for r in rows})
    assert ref == {r.key: (r.mark, y) for r, y in zip(rows, labels, strict=True)}
    assert totals.keys() == observed.keys()
    for key, values in totals.items():
        assert tuple(values) == observed[key], (key, tuple(values), observed[key])
    print('independent keys, flags and visible labels', len(ref))


def main(root):
    if not __debug__:
        raise RuntimeError('Run without -O: audit checks require assertions')
    splits = [[], []]
    for later, group, tracks in run.records(root):
        splits[later].append((group, tracks))
    train, rows = map(run.collect, splits)
    assert len(train) == 171 and len(rows) == 241
    assert run.summarize(rows) == [[38, 6, 87], [64, 7, 39]]
    probs, q = run.forecast(train, rows)
    pairs = dict(splits[1])
    windows = [window(r, pairs[r.pair]) for r in rows]
    budget = max(abs(y - x) for w in windows for x, y in pairwise(w.depths))
    print(f'cap {budget:.6f} m/min = {budget / 60:.6f} m/s')
    print('short / at cut / at 60 / past at 60 / either, unmarked then marked')
    observed = {}
    for group in [*pairs, 'all']:
        sub = [w for w, r in zip(windows, rows) if group in ('all', r.pair)]
        for mark in (0, 1):
            observed[group, mark] = counts(sub, mark)
        print(group, observed[group, 0], observed[group, 1])
    visible, _ = construct(windows, None, budget)
    verify(root, rows, visible, observed)
    for r, w, y in zip(rows, windows, visible):
        if r.y == 0 and y == 1:
            print('visible return B, B row, A row, mark, class at 60:', r.b, r.b_row,
                  r.a_row, r.mark, run.classify(w.sign, w.level, w.depths[1]))

    report_scores(rows, windows, pairs, probs, q, budget)


def report_scores(rows, windows, pairs, probs, q, budget):
    print('H C F C-F in bits; order', *pairs)
    bend_gains = []
    for name, flag in [('endpoint', None), ('linear', None), ('bend-marked', 1), ('bend-unmarked', 0)]:
        labels, bends = construct(windows, flag, budget)
        if name == 'endpoint':
            labels = [r.y for r in rows]
        changed = [sum(r.mark == m and r.y == 0 and y == 1 for r, y in zip(rows, labels))
                   for m in (0, 1)]
        print(name, 'bends', bends, 'short to visit by flag', changed)
        pooled = score(rows, probs, q, labels)
        per_pair = []
        for g in pairs:
            idx = [i for i, r in enumerate(rows) if r.pair == g]
            v = score([rows[i] for i in idx], probs[:, idx], q[idx], [labels[i] for i in idx])
            per_pair.append(v)
            print(g, *(f'{x:.7f}' for x in v))
        assert np.all(np.abs(np.mean(per_pair, axis=0) - pooled) < 1e-12)
        print('all', *(f'{x:.7f}' for x in pooled))
        drops = [np.delete(per_pair, i, axis=0).mean(axis=0) for i in range(len(pairs))]
        for metric, values in zip(('H', 'C', 'F', 'C-F'), zip(*drops), strict=True):
            print('omit each', metric, *(f'{x:.7f}' for x in values))
        if flag is not None:
            bend_gains.append(pooled[-1])
    print('opposite signs on visits:', bool(min(bend_gains) < 0 < max(bend_gains)))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
