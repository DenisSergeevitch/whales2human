"""Retrospective bounds conditional on a fixed field and the estimated forward axis."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import angles as g

STAYS = g.OLD.parent/'nose-axis'/'stays.csv'


def axes():
    g.prev.verify(STAYS, '3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82')
    out = defaultdict(list)
    with STAYS.open() as f:
        for r in csv.DictReader(f):
            v = np.array([float(r['forward_'+k]) for k in 'xyz'])
            out[r['tag']].append((float(r['from_s']), float(r['to_s']), g.unit(v)))
    return out


def bound(field, forward):
    # field is windows x samples x 3. Use angles before averaging, so a roll
    # within a window cannot change the measured angle to a fixed axis.
    projection = g.unit(field) @ forward
    means = np.degrees(np.arccos(projection.clip(-1, 1))).mean(axis=1)
    return max(abs(means[1:]-means[0]))


def readings(vec, stays, key, times):
    ends = np.floor(10*np.array(times)).astype(int)
    valid = [f for lo, hi, f in stays[key] if lo*10 <= ends[0]-49 and ends[-1] < hi*10]
    if len(valid) != 1:
        return None
    data = vec[key][ends[:, None]+np.arange(-49, 1), 0]
    primary = bound(data, valid[0])
    flipped = bound(data*[-1, 1, 1], valid[0]) if key == 'sw14_119b' else primary
    return (min(primary, flipped), primary, flipped)


def periods(r):
    for role, name, end in [('A', r.a_name, r.u), ('B', r.b_name, r.v)]:
        last = end-r.lag
        yield role+'-before', name, [last+k for k in range(-30, 1, 5)]
        yield role+'-wait', name, [last+k for k in range(0, 65, 5) if last+k < end]+[end]
    yield 'B-after', r.b_name, [r.v+k for k in range(0, 31, 5)]


def run(tags, vec):
    v = np.array([[0., 1., 0.], [0., 0., 1.]])
    assert bound(np.repeat(v[:, None], 50, axis=1), np.array([1., 0., 0.])) == 0
    print('roll about x, field y to z, sensor change 90, bound 0')
    stays = axes()
    rows, _ = g.collect(tags, vec)
    groups = defaultdict(list)
    print("B issue A-before A-wait B-before B-wait B-after, smaller bound in degrees")
    for r in rows:
        if not r.gap and r.target is None:
            continue
        vals = []
        for label, key, times in periods(r):
            if not r.gap and label != 'B-after':
                continue
            if not r.gap:
                label = 'controls'
            obs = readings(vec, stays, key, times)
            groups[label].append((key, obs))
            vals.append('-' if obs is None else f'{obs[0]:.2f}')
        if r.gap:
            print(r.b, r.tick, *vals)
    print('group measured missing count >=20 at e=0/5/10/20, e=0 original flipped,'
          ' excluding 119b n and e=0/5/10/20')
    def counts(arr):
        return [sum(x[0] >= 20+2*e for x in arr) for e in (0, 5, 10, 20)]
    for key in ('A-before','A-wait','B-before','B-wait','B-after','controls'):
        g1 = [v for k, v in groups[key] if v is not None]
        g2 = [v for k, v in groups[key] if v is not None and k != 'sw14_119b']
        print(key, len(g1), len(groups[key])-len(g1), *counts(g1),
              *(sum(x[i] >= 20 for x in g1) for i in [1, 2]), len(g2), *counts(g2))


if __name__ == '__main__':
    run(*g.read(Path(sys.argv[1])))
