"""Stress tests of the interpretation of T-124. See plan.md."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import read, qual
from score import close, order, ratios, score, bounds, verdict


def reference(tags, rng):
    names = sorted(tags)
    dates = sorted({tags[k][0]['date'] for k in names})
    days = np.array([dates.index(tags[k][0]['date']) for k in names])
    rows = np.array([(i, x['s'], x['d'], x['spk'] == 'O')
                     for i, k in enumerate(names) for x in tags[k]])
    mask = close(rows)
    both = []
    for x in [rows, rows[~mask]]:
        table = score(x, days, len(dates), rng, 1000)
        keep = (table[:, 0] >= 10).all(axis=1)
        sums = table[keep].sum(axis=0)
        print('own shuffle', keep.sum(), 'dates, turns', sums[1], 'expected', sums[2],
              'ratios', ratios(sums))
        if not both:
            assert [d for d, ok in zip(dates, keep) if ok] == qual(tags)
            incl = keep[days[rows[:, 0].astype(int)]]
            near = mask[incl].sum()
            other = rows[incl, 3].sum()
            assert (near, other, mask.sum()) == (421, 2193, 446)
            h = near/other
        both.append(sums)
    assert np.array_equal(np.array(both)[:, 1], [[144, 144], [130, 133]])
    return h


def library(tags, margin):
    dates = qual(tags)
    data = []
    for rows in tags.values():
        if rows[0]['date'] in dates:
            w = [x for x in rows if x['spk'] == 'W']
            for x, y in zip(w, w[1:]):
                dt = y['s']-x['s']
                if x['d'] + margin <= dt <= 30:
                    data.append((dt, x['d']))
    spacing, length = np.array(data).T
    length.sort()
    # Use the same inclusive test as above, even at a floating-point tie.
    n = np.searchsorted(length+margin, spacing, side='right')
    assert n.min() > 0
    print('margin', margin, 'library', len(spacing), 'median spacing %.3f s' % np.median(spacing))
    return spacing, length, n


def schedules(lib, share, q, rng):
    spacing, duration, eligible = lib
    n = len(share)
    shape = (2, n, 32)
    offsets = rng.uniform(0, 10, size=(2, n, 1))
    slots = rng.integers(len(spacing), size=shape)
    offsets[1, share] = offsets[0, share]
    slots[1, share] = slots[0, share]
    dt = spacing[slots]
    t = offsets + np.cumsum(dt, axis=2) - dt + rng.uniform(-.25, .25, shape)
    d = duration[rng.integers(eligible[slots])]
    assert (np.diff(t, axis=2) >= d[:, :, :-1] - 1e-10).all()
    role, block, pos = np.where(rng.random(shape) < q)
    idx = role, block, pos
    return order(np.column_stack((block, t[idx], d[idx], role)))


def calibrate(lib, q, target, rng):
    ends = []
    for shared in (False, True):
        x = schedules(lib, np.full(4000, shared), q, rng)
        ends.append(close(x).sum()/x[:, 3].sum())
    a, b = ends
    f = (target-a)/(b-a)
    print('q %.2f close independent %.5f shared %.5f target %.5f f %.5f' %
          (q, a, b, target, f), 'clipped' if not 0 <= f <= 1 else 'in range')
    return f.clip(0, 1)


def bands(label, x, real):
    lo, hi = bounds(x)
    print(' %s %.4f to %.4f %s' % (label, lo, hi, 'in' if lo <= real <= hi else 'out'), end='')
    return lo <= real <= hi


def panels(lib, name, q, f, seed):
    gen, shuff, boot = (np.random.default_rng(s) for s in seed.spawn(3))
    rates = []
    results = [[], []]
    # Batch five panels. Use a distinct block ID and date key for each.
    for _ in range(40):
        days = np.arange(200)//4
        shared = (np.arange(200) % 4 < 4*f if name != 'calibrated'
                  else gen.random(200) < f)
        x = schedules(lib, shared, q, gen)
        cut = close(x)
        which = days[x[:, 0].astype(int)]
        for j, rows in enumerate((x, x[~cut])):
            a = score(rows, days, 50, shuff, 32)
            if j == 0:
                keep = (a[:, 0] >= 10).all(axis=1)[which]
                idx = which[keep]//10
                near = np.bincount(idx, weights=cut[keep], minlength=5)
                other = np.bincount(idx, weights=x[keep, 3], minlength=5)
                rates.extend(near / other)
            for table in np.split(a, 5):
                results[j].append(verdict(table, boot))

    print('%s q %.2f f %.5f' % (name, q, f), end='')
    match = bands('close', np.array(rates), 421/2193)
    print()
    for label, res, actual in zip(['raw', 'cut'], results, [(144/291.8, 144/287.261),
                                                           (130/192.237, 133/189.345)]):
        a, valid, passed = zip(*res)
        table = np.array(a)
        r = ratios(table)
        print(' %s ratios %.4f %.4f' % (label, *ratios(table.sum(axis=0))), end='')
        for d, col, real in zip('WN', r.T, actual):
            match &= bands(d, col, real)
        print(' scored %d log %d A %d/200' % (np.isfinite(r).all(axis=1).sum(), sum(valid), sum(passed)))
    print(' all five compatible:', bool(match), flush=True)


def main(path):
    root = np.random.SeedSequence(124465)
    original, natural, long = root.spawn(3)
    tags, _, _ = read(path)
    h = reference(tags, np.random.default_rng(original))
    for gap, seed in [(0.5, natural), (2.5, long)]:
        lib = library(tags, gap)
        cal, *runs = seed.spawn(6)
        cases = [('independent', 1, 0.), ('half', 1, .5), ('shared', 1, 1.)]
        for q, stream in zip((1., .5), cal.spawn(2)):
            cases.append(('calibrated', q, calibrate(lib, q, h, np.random.default_rng(stream))))
        for params, child in zip(cases, runs):
            panels(lib, *params, child)


if __name__ == '__main__':
    main(sys.argv[1])
