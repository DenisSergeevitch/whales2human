"""Cross-check on the same extracted tags and control roster."""
from collections import defaultdict
from math import dist, floor, fsum
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import angles as g
import roll
import timing


def separation(x, y):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(x, y), axis=-1),
                                 (x*y).sum(axis=-1)))


def change(vec, t):
    j = floor(10*t)
    sums = vec[j-349:j+1].reshape(7, 50, 2, 3).sum(1)
    return separation(sums[0], sums[1:]).max(axis=0)


def test_roll(v, axis, times, mirror):
    def value(t):
        j = floor(10*t)
        return separation(axis, v[j-49:j+1, 0]).mean()
    changes = []
    for sign in ([1, -1] if mirror else [1]):
        axis = axis*[sign, 1, 1]
        angles = list(map(value, times))
        changes.append(max(abs(y-angles[0]) for y in angles[1:]))
    return min(changes)


def check(tags, vec):
    rows, _ = g.collect(tags, vec)
    g.prev.verify(g.OLD/"check.txt", "f2eeca8b61460e874eed4112c2118285ebff3c9262713eca4227d103a392c16f")
    recorded = {tuple([x[0], int(x[1])]) for line in (g.OLD/'check.txt').read_text().splitlines()
                if 'age/left' in line for x in [line.split()]}
    assert {r.key for r in rows if r.gap} == recorded and len(recorded) == 10
    inputs, future = {}, {}
    axes = roll.axes()
    for r in rows:
        basic, moves = [], []
        for name, end in [(r.a_name, r.u), (r.b_name, r.v)]:
            p, marks = tags[name].p, np.array(tags[name].marks)
            j = floor(10*end)
            z = [fsum(p[j-k-9:j-k+1])/10 for k in (0, 300, 600, 1800)]
            n = np.count_nonzero((marks > end-60) & (marks <= end-30))
            basic.extend([z[0]/150, (z[1]-z[0])/30, (z[2]-z[0])/60, (z[3]-z[0])/180, n/30])
            moves.extend([*change(vec[name], end-30), *change(vec[name], end)])
        n2 = np.count_nonzero((marks > r.v-30) & (marks <= r.v))
        basic.extend([n2/30, (r.tick-(r.start or r.tick))/600, float(r.start is None)])
        inputs[r.key] = [*basic, *np.divide(moves, 30)]
        assert np.allclose(inputs[r.key], [*r.basic, *r.turns], atol=1e-8, rtol=0)
        if r.target is not None:
            v = change(vec[r.b_name], r.v+30)
            assert np.allclose(v, r.target, atol=1e-8, rtol=0)
            future[r.key] = v[0]
        if r.gap:
            for label, key, times in roll.periods(r):
                axis, = [a for lo, hi, a in axes[key] if lo <= times[0]-4.9 and times[-1] < hi]
                alt = test_roll(vec[key], axis, times, key.endswith('119b'))
                assert abs(alt-roll.readings(vec, axes, key, times)[0]) < 1e-9
            for side, key, t in [('A', r.a_name, r.u), ('B', r.b_name, r.v)]:
                pre, during, _ = timing.audit(r, vec, side)
                assert np.allclose(pre, change(vec[key], t-r.lag), atol=1e-8, rtol=0)
                def total(u):
                    j = floor(u*10)
                    return vec[key][j-49:j+1].sum(axis=0)
                start = t-r.lag
                ends = list(np.arange(start+5, t, 5))+[t]
                alt = np.max([separation(total(start), total(u)) for u in ends], axis=0)
                assert np.allclose(during, alt, atol=1e-8, rtol=0)
    print("verified historical warning keys", len(recorded), "features", len(inputs),
          "targets", len(future), "roll comparisons", 5*len(recorded))
    # Nearest within each control dive first, then choose the best five dives.
    losses = defaultdict(list)
    for r in rows:
        if not r.gap:
            continue
        pools = defaultdict(list)
        for q in rows:
            if q.day == r.day or q.gap or q.key not in future:
                continue
            pools[q.b, q.start].append((dist(inputs[r.key], inputs[q.key]), q.day, q.key))
        nearest = sorted(min(dive) for dive in pools.values())[:5]
        assert [x[2] for x in nearest] == [q.key for q, _ in g.matches(r, rows)]
        error = future[r.key]-fsum(future[x[2]] for x in nearest)/5
        losses[r.day].append([error**2, (error-10)**2])
    mse = np.mean([np.mean(group, axis=0) for group in losses.values()], axis=0)
    reported = g.evaluate(rows)[1]
    assert np.allclose(mse, np.mean(list(reported.values()), axis=0)[2:], rtol=0, atol=1e-7)
    print("verified 50 control assignments, MSE", *(f'{x:.5f}' for x in mse))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(*g.read(Path(sys.argv[1])))
