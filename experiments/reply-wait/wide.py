"""Post-result common clock. See wide-plan.md. Times in seconds."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import library
from replay import read
from score import bounds, close, order, ratios, score, verdict

TARGET = np.array([421/2193, 144/291.8, 144/287.261, 130/192.237, 133/189.345])


def shared(lib, rng, blocks=200):
    spacing, durations, choices = lib
    # One clock per block. Neither whale sees the other's participation.
    slots = rng.integers(len(spacing), size=(blocks, 32))
    clock = np.cumsum(spacing[slots], axis=1) - spacing[slots]
    clock += rng.uniform(0, 10, (blocks, 1))
    shape = (2, blocks, 32)
    time = clock + rng.uniform(-.8, .8, shape)
    dur = durations[rng.integers(choices[slots], size=shape)]
    take = np.where(rng.random(shape) < .4)
    role, block, _ = take
    return order(np.column_stack((block, time[take], dur[take], role)))


def overlaps(rows):
    last_end = {}
    total = 0
    for block, t, d, role in rows:
        key = block, role
        end = last_end.get(key, -np.inf)
        total += t < end
        last_end[key] = max(end, t+d)
    return total


def joint(x):
    x = x[np.isfinite(x).all(axis=1)]
    dif = np.vstack((x, TARGET)) - x.mean(axis=0)
    metric = np.linalg.pinv(np.cov(x.T), hermitian=True)
    dist = np.einsum('ij,jk,ik->i', dif, metric, dif)
    panels, recorded = dist[:-1], dist[-1]
    # Same distances from projections on the centered panel space.
    z = x - x.mean(axis=0)
    weights = np.linalg.lstsq(z.T, dif.T, rcond=None)[0]
    assert np.allclose(dist, (len(x)-1)*np.sum(weights**2, axis=0))
    limit = np.sort(panels)[int(np.ceil(.95 * len(x))) - 1]
    print('joint squared distance %.4f, panel 95th %.4f, panels <= recorded %d/%d'
          % (recorded, limit, (panels <= recorded).sum(), len(x)))

    # Chosen after seeing the joint distance. Explain the discrepancy.
    change = (x[:, 3:] - x[:, 1:3]).mean(axis=1)
    obs = (TARGET[3:] - TARGET[1:3]).mean()
    print('post hoc mean rise, panels %.4f to %.4f, recorded %.4f, at least as high %d/%d'
          % (*bounds(change), obs, (change >= obs).sum(), len(x)))


def simulate(tags, margin, seed, per_day=4, panels=200):
    assert panels % 5 == 0
    ndays = [[], []]
    lib = library(tags, margin)
    gen, shuf, boot = map(np.random.default_rng, seed.spawn(3))
    day = np.arange(50*per_day)//per_day
    near, before, after = [], [], []
    n = violations = 0
    for _ in range(panels//5):
        x = shared(lib, gen, len(day))
        violations += overlaps(x)
        n += len(x)
        cut = close(x)
        dates = day[x[:, 0].astype(int)]
        for rows, target in ((x, before), (x[~cut], after)):
            counts = score(rows, day, 50, shuf, 32)
            if target is before:
                eligible = (counts[:, 0] >= 10).all(axis=1)[dates]
                panel = dates[eligible]//10
                hits = np.bincount(panel, weights=cut[eligible], minlength=5)
                others = np.bincount(panel, weights=x[eligible, 3], minlength=5)
                near.extend(hits / others)
            for table in np.split(counts, 5):
                ndays[int(target is after)].append((table[:, 0] >= 10).all(axis=1).sum())
                target.append(verdict(table, boot))
    return near, before, after, n, violations, ndays


def run(tags, margin, seed):
    near, before, after, n, violations, _ = simulate(tags, margin, seed)
    print('starts before own previous end %d/%d' % (violations, n))
    if margin >= 1.6:
        assert not violations
    print('mean close share %.4f' % np.mean(near))
    cols = [near]
    for label, panels in [('raw', before), ('cut', after)]:
        counts, log_ok, passed = zip(*panels)
        r = ratios(np.array(counts))
        print('%s pooled W %.4f N %.4f, scored %d log %d A %d/200' %
              (label, *ratios(np.sum(counts, axis=0)), np.isfinite(r).all(axis=1).sum(),
               sum(log_ok), sum(passed)))
        cols.extend(r.T)
    for label, val, obs in zip(['close', 'raw W', 'raw N', 'cut W', 'cut N'], cols, TARGET):
        lo, hi = bounds(np.array(val))
        print('%5s %.4f to %.4f, observed %.4f %s' %
              (label, lo, hi, obs, 'in' if lo <= obs <= hi else 'out'))
    joint(np.column_stack(cols))


if __name__ == '__main__':
    tags = read(sys.argv[1])[0]
    for margin, seed in zip((.5, 1.6), np.random.SeedSequence(124800).spawn(2)):
        run(tags, margin, seed)
