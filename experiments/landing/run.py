"""T-1636: score near versus short without moving pass probability."""
import argparse
import csv
import sys
from collections import Counter
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from layer_pass import Track, records, weights

LN2 = np.log(2.)


def classify(sign, level, final):
    d = sign * (final - level)
    return 0 if d < -10 else 1 if d < 10 else 2


@dataclass(frozen=True)
class Case:
    pair: str
    b: str
    time: int
    b_row: int
    a_row: int
    x: tuple
    mark: int
    y: int = -1
    future: int = -1  # decoy only, never a predictor

    @property
    def key(self):
        return self.pair, self.b, self.b_row, self.a_row


def truncate(track, k):
    # A boundary depth is instantaneous; its new minute's mark is not.
    return Track(track.ticks[:k+1], track.rows[:k+1], track.depth[:k+1], track.marks[:k])


def issue(pair, who, b, a, i, j):
    if min(i, j) < 3 or not 600 <= b.ticks[i] - a.ticks[j] < 1200:
        return 'edge'
    z, d = b.depth[i-3:i+1], a.depth[j-3:j+1]
    f, h = b.marks[i-3:i], a.marks[j-3:j]
    if not np.isfinite(np.concatenate((z, d, f, h))).all():
        return 'history'
    gap, sign = abs(d[-1] - z[-1]), np.sign(d[-1] - z[-1])
    if min(z[-1], d[-1]) < 30 or not 10 <= gap <= 150:
        return 'geometry'
    vb = sign * np.diff(z[1:])
    if vb[-1] < 10:
        return 'approach'
    lag = (b.ticks[i] - a.ticks[j]) / 10
    own = (z[-1], sign, gap, *vb, abs(2 * vb[-1] - gap), *f)
    x = (*own, lag, *(sign * np.diff(d[1:])), *h[:2])
    return Case(pair, who, b.ticks[i], b.rows[i], a.rows[j-1], x, int(h[-1]))


def cases(pair, who, b, a, why, space=False):
    align = np.searchsorted(a.ticks, b.ticks - 600, side='right') - 1
    rows, last = [], -np.inf
    for i, j in enumerate(align):
        row = issue(pair, who, b, a, i, j)
        early = truncate(a, j)
        k = np.searchsorted(early.ticks, b.ticks[i] - 600, side='right') - 1
        assert k == j
        assert issue(pair, who, truncate(b, i), early, i, k) == row
        if isinstance(row, str):
            why[row] += 1
            continue
        if space and row.time - last < 1200:
            why['spaced'] += 1
            continue
        last = row.time
        if i + 2 >= len(b.depth) or not np.isfinite(b.depth[i+1:i+3]).all():
            why['lost' + str(row.mark)] += 1
            continue
        y = classify(row.x[1], a.depth[j], b.depth[i+2])
        decoy = -1
        if j + 4 < len(a.marks) and np.isfinite(a.marks[j+4]):
            assert a.ticks[j+4] > b.ticks[i+2]
            decoy = int(a.marks[j+4])
        rows.append(replace(row, y=y, future=decoy))
        why['scored'] += 1
    return rows


def logistic(train, test, width, label):
    w = weights(train)
    x = np.asarray([r.x[:width] for r in train])
    mu = w @ x
    scale = np.sqrt(w @ (x - mu)**2)
    scale[np.ptp(x, axis=0) == 0] = 1

    def design(rows):
        features = (np.array([r.x[:width] for r in rows]) - mu) / scale
        return np.column_stack((np.ones(len(rows)), features))

    v = design(train)
    y = np.array([label(r) for r in train], float)
    penalty = np.diag([0.] + [.1] * width)
    beta = np.zeros(width + 1)
    for _ in range(50):
        p = expit(v @ beta)
        grad = v.T @ (w * (p - y)) + penalty @ beta
        if max(abs(grad)) < 1e-12:
            return design(test) @ beta
        hess = v.T @ ((w * p * (1 - p))[:, None] * v) + penalty
        beta -= np.linalg.solve(hess, grad)
    raise ValueError('Logistic fit did not converge')


def joint(past, logit):
    near = expit(logit)
    return np.column_stack(((1 - past) * (1 - near), (1 - past) * near, past))


def forecast(train, test):
    rest = [r for r in train if r.y != 2]
    q = expit(logistic(train, test, 14, lambda r: r.mark))
    probs = []
    for width in (9, 14):
        past = expit(logistic(train, test, width, lambda r: r.y == 2))
        z = logistic(rest, test, width, lambda r: r.y == 1)
        probs.append(joint(past, z))
    delta = LN2 * (np.array([r.mark for r in test]) - q)
    probs.extend([joint(past, z + delta), joint(past, z + LN2 / 2)])
    return np.array(probs), q


def loss(rows, probs):
    return -np.log2(probs[:, np.arange(len(rows)), [r.y for r in rows]])


def challenge(rows, c, q):
    w = weights(rows)
    mark = np.array([r.mark for r in rows])
    future = np.array([r.future for r in rows])
    y = np.array([r.y for r in rows])
    z = np.log(c[:, 1] / c[:, 0])

    def gain(m, size=LN2):
        shift = size * (m - q)
        # Conditional log gain, exactly zero on passes.
        return (y != 2) * ((y == 1) * shift + np.logaddexp(0, z)
                           - np.logaddexp(0, z + shift)) / LN2

    def slope(size):
        return (w * (y != 2) * (mark - q)) @ ((y == 1) - expit(z + size * (mark - q))) / LN2

    lo, hi = 0., LN2
    for _ in range(60):
        mid = (lo + hi) / 2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    ceiling = max(0., w @ gain(mark, lo))
    rng = np.random.default_rng(629)
    null = np.zeros(9999)
    movable = 0
    effects = np.stack([gain(m) * w for m in (0, 1)])
    for who in sorted({r.b for r in rows}):
        idx = [i for i, r in enumerate(rows) if r.b == who]
        for start in range(0, len(idx), 12):
            block = idx[start:start+12]
            flags = mark[block]
            movable += len(block) if np.ptp(flags) else 0
            rolls = [effects[np.roll(flags, j), block].sum() for j in range(len(block))]
            null += rng.choice(rolls, len(null))
    tail = (1 + np.count_nonzero(null >= w @ gain(mark) - 1e-12)) / (len(null) + 1)
    valid = future >= 0
    sub = [r for r in rows if r.future >= 0]
    sw = weights(sub)
    return {
        'slope': slope(0.), 'best_size': lo, 'ceiling': ceiling, 'movable': movable,
        'tail': tail, 'common': len(sub), 'groups': len({r.pair for r in sub}),
        'real': sw @ gain(mark)[valid], 'decoy': sw @ gain(future)[valid],
    }


def verdict(support, saved, checks):
    if not support:
        return 'inconclusive'
    if saved <= 0:
        return 'retire'
    return 'candidate' if saved >= .001 and checks else 'inconclusive'


def summarize(rows):
    return [[sum(r.mark == m and r.y == y for r in rows) for y in range(3)] for m in (0, 1)]


def collect(data, shift=0, space=False, verbose=False):
    why, rows = Counter(), []
    for pair, tracks in data:
        for who, other in (tuple(tracks), tuple(reversed(tracks))):
            b, a = tracks[who], tracks[other]
            if verbose:
                dates = [datetime.fromtimestamp(t / 10, UTC).isoformat()
                         for t in b.ticks[[0, -1]]]
                print(who, *dates, 'boundaries', len(b.ticks))
            a = a._replace(ticks=a.ticks + 10 * shift)
            rows.extend(cases(pair, who, b, a, why, space))
    if verbose:
        print('cutoff checks', sum(why.values()), dict(why))
        print('unmarked / marked [short, near, past]', summarize(rows))
    return rows


def movement(rows, data):
    # Descriptive only: one full B minute ending before A's cue could begin.
    tags = {name: track for _, pair in data for name, track in pair.items()}
    for m in (0, 1):
        stats = Counter()
        last = {}
        for r in rows:
            new = r.time - last.get(r.b, -np.inf) > 600
            last[r.b] = r.time
            if r.mark != m:
                continue
            stats['n'] += 1
            stats['run starts'] += int(new)
            stats['last move smaller'] += int(r.x[4] < r.x[3])
            b = tags[r.b]
            i = np.searchsorted(b.ticks, r.time)
            if i >= 4 and np.isfinite(b.depth[i-4]):
                stats['prior depth known'] += 1
                stats['prior oriented move >=10'] += int(r.x[1] * (b.depth[i-3] - b.depth[i-4]) >= 10)
            if i >= 4 and np.isfinite(b.marks[i-4]):
                stats['prior mark known'] += 1
                stats['prior start'] += int(b.marks[i-4])
        print('B movement by A flag', m, dict(stats))


def export(path, rows, probs, q):
    with path.open('x', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['group', 'b', 'b_row', 'a_row', 'mark', 'y', 'q'] +
                        [model + '_' + y for model in 'HCFK' for y in ('short', 'near', 'past')])
        for i, r in enumerate(rows):
            writer.writerow([*r.key, r.mark, r.y, q[i], *probs[:, i].flatten()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--csv', type=Path, help='new file outside checkout')
    args = parser.parse_args()
    data = [[], []]
    for later, group, tracks in records(args.root):
        data[later].append((group, tracks))
    train, test = [collect(split, verbose=True) for split in data]
    assert (len(train), len(test)) == (171, 241)
    assert [(sum(row), row[2]) for row in summarize(test)] == [(131, 87), (110, 39)]
    probs, q = forecast(train, test)
    if args.csv:
        export(args.csv, test, probs, q)
    losses = loss(test, probs)
    h, c, f, k = losses @ weights(test)
    saved = c - f
    print('bits H C F constant', *(f'{s:.7f}' for s in (h, c, f, k)), f'C-F {saved:.7f}')
    expected = weights(test) @ np.sum(probs[2] * np.log2(probs[2] / probs[1]), axis=1)
    print(f'expected C-F under F {expected:.7f}')
    groups = sorted({r.pair for r in test})
    both, gains = 0, []
    for g in groups:
        idx = [i for i, r in enumerate(test) if r.pair == g]
        sub = [test[i] for i in idx]
        both += len({r.mark for r in sub if r.y != 2}) == 2
        scores = losses[:, idx] @ weights(sub)
        gains.append(scores[1] - scores[2])
        print(g, summarize(sub), *(f'{s:.7f}' for s in (*scores, gains[-1])))
    drops = [np.mean(np.delete(gains, i)) for i in range(len(groups))]
    print('both flags on non-passes', both, 'C-F omitting each', *(f'{v:.7f}' for v in drops))
    print('F better/tied/worse', *(int(v) for v in (sum(losses[1] > losses[2]),
          sum(losses[1] == losses[2]), sum(losses[1] < losses[2]))))
    for i in (np.argmin(losses[1] - losses[2]), np.argmax(losses[1] - losses[2])):
        r = test[i]
        print('example B,A', r.b, r.b_row, r.a_row, 'mark', r.mark, 'class', r.y,
              'C,F', *(f'{p:.6f}' for p in probs[1:3, i, r.y]), f'gain {losses[1, i] - losses[2, i]:.6f}')
    movement(test, data[1])
    check = challenge(test, probs[1], q)
    print('checks', ' '.join(f'{key}={v}' if isinstance(v, int) else f'{key}={v:.7f}'
                             for key, v in check.items()))
    stress = []
    original = {r.key for r in test}
    for shift, space in [(-20, False), (20, False), (0, True)]:
        sub = collect(data[1], shift, space)
        a, b, d, _ = loss(sub, forecast(train, sub)[0]) @ weights(sub)
        stress.append(b - d)
        print('shift', shift, 'spaced', space, 'n', len(sub), 'shared', len(original & {r.key for r in sub}),
              'groups', len({r.pair for r in sub}), f'H-F {a - d:.7f} C-F {b - d:.7f}')
    enough = len(groups) == 4 and both >= 3 and all(
        sum(r.y == y for r in split) >= 10 for split in (train, test) for y in (0, 1))
    checks = (f < min(h, k) and sum(g > 0 for g in gains) >= 3 and min(drops + stress) > 0
              and check['tail'] <= .05 and check['real'] > check['decoy'])
    print('support', enough, 'decision', verdict(enough, saved, checks))


if __name__ == '__main__':
    main()
