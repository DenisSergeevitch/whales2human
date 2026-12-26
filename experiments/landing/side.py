"""T-1636: audit the frozen scores using one more depth available at issue."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from layer_pass_check import read


def state(depth, j, lag, b):
    # Lag in 0.1 s ticks; j is the end of A's cue minute, not its start.
    if not 600 <= lag < 1200:
        raise ValueError('Reference outside the frozen lag interval')
    if j + 1 >= len(depth) or not np.isfinite(depth[j + 1]):
        return 'unavailable'
    distance = np.sign(depth[j] - b) * (depth[j + 1] - b)
    return 'ahead' if distance > 0 else 'behind' if distance < 0 else 'level'


def compare(y, h, c, f, residual, states):
    gated = np.where((states == 'ahead')[:, None], f, c)
    scores = -np.log2(np.stack([h, c, f, gated])[:, np.arange(len(y)), y])
    near = c[:, 1] / c[:, :2].sum(axis=1)
    derivative = (y != 2) * residual * ((y == 1) - near)

    def gain(b):
        update = np.exp2(b * residual)
        return np.where(y == 2, 0., np.log2(np.where(y == 1, update, 1.) /
                                            (1 - near + near * update)))

    np.testing.assert_allclose(gain(1.), scores[1] - scores[2], atol=1e-10, rtol=0)
    step = 1e-5
    numeric = (gain(step) - gain(-step)) / (2 * step)
    np.testing.assert_allclose(numeric, derivative, atol=1e-7, rtol=0)
    return scores, derivative


def split(states, w, gain, derivative):
    parts = {}
    for name in ('ahead', 'behind', 'level', 'unavailable'):
        weight = w * (states == name)
        parts[name] = weight.sum(), weight @ gain, weight @ derivative
    np.testing.assert_allclose(np.sum(list(parts.values()), axis=0),
                               [1., w @ gain, w @ derivative], rtol=0, atol=1e-12)
    return parts


def main(root, path):
    if not __debug__:
        raise RuntimeError('Run without -O for source checks')
    data = {g: tracks for later, g, tracks in run.records(root) if later}
    rows = run.collect(list(data.items()))
    csv = pd.read_csv(path, dtype={'group': str})  # previously checked by check.py
    assert len(rows) == len(csv) == 241
    states = []
    for r, entry in zip(rows, csv.itertuples(index=False), strict=True):
        assert (*r.key, r.mark, r.y) == entry[:6]
        (a,) = [v for k, v in data[r.pair].items() if k != r.b]
        (start,) = np.flatnonzero(a.rows == r.a_row)
        j = start + 1
        states.append(state(a.depth, j, r.time - a.ticks[j], r.x[0]))
    states = np.array(states)

    # T-629's other join plus a direct UTC lookup, without A row offsets.
    ref, _, _ = read(root, True)
    z = {(tag, t): d for tracks in data.values() for tag, a in tracks.items()
         for t, d in zip(a.ticks, a.depth)}
    alternate = {}
    for s in ref.itertuples():
        t = s.time_b - (s.time_b - s.time_a) % 600
        new = z.get((s.name_a, t), np.nan)
        key = (s.group, s.name_b, s.recipient_b, int(s.row_a))
        if not np.isfinite(new):
            alternate[key] = 'unavailable'
        elif new == s.d0_b:
            alternate[key] = 'level'
        else:
            same = (s.d0_a > s.d0_b) == (new > s.d0_b)
            alternate[key] = 'ahead' if same else 'behind'
    assert len(ref) == len(alternate) == len(rows)
    assert alternate == {r.key: v for r, v in zip(rows, states)}
    print('matched keys and sides', len(rows))

    y, residual = csv.y.to_numpy(), (csv.mark - csv.q).to_numpy()
    h, c, f = [csv.loc[:, m + '_short':m + '_past'].to_numpy() for m in 'HCF']
    loss, slope = compare(y, h, c, f, residual, states)
    w, gain = run.weights(rows), loss[1] - loss[2]
    parts = split(states, w, gain, slope)
    print('unmarked/marked [short, near, past], weight, C-F contribution, slope')
    for name, stats in parts.items():
        sub = [r for r, v in zip(rows, states) if v == name]
        print(name, run.summarize(sub), *(f'{x:.8f}' for x in stats))
    print('H C F gated C-gated; ahead counts by flag on individual pairs')
    ahead = states == 'ahead'
    supported, omissions = 0, []
    masks = {g: csv.group.eq(g).to_numpy() for g in data}
    masks.update({'omit ' + g: ~masks[g] for g in data})
    masks['all'] = np.ones(len(rows), bool)
    for name, mask in masks.items():
        scores = loss[:, mask] @ (w[mask] / w[mask].sum())
        change = scores[1] - scores[3]
        counts = ''
        if name in data:
            sub = [r for r, keep in zip(rows, mask & ahead) if keep]
            supported += len({r.mark for r in sub if r.y != 2}) == 2
            counts = run.summarize(sub)
        elif name != 'all':
            omissions.append(change)
        print(name, *(f'{x:.8f}' for x in (*scores, change)), *([counts] if counts else []))
    h0, c0, f0, gated = loss @ w
    assert abs(c0 - gated - parts['ahead'][1]) < 1e-12
    if ahead.any():
        i = np.argmin(np.where(ahead, gain, np.inf))
        print('worst ahead', *rows[i].key, rows[i].mark, y[i], c[i, y[i]], f[i, y[i]], gain[i])
    lead = gated < min(h0, c0, f0) and min(omissions) > 0
    if supported < 3:
        verdict = 'insufficient'
    elif gated >= c0:
        verdict = 'failed'
    else:
        verdict = 'lead' if lead else 'mixed'
    print('supported pairs', supported, 'rescue', verdict)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
